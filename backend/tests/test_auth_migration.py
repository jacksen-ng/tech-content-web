"""Spec 042 signed identity and real isolated Redis ownership checks."""

import json
import os
import socket
import subprocess
import sys
import time
import unittest
import uuid
from types import SimpleNamespace
from unittest.mock import Mock, patch

import jwt
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from api.auth import AuthenticatedUser, require_user
from api.better_auth import BoundedJWKClient, verify_application_user
from chat.session_store import SessionStore
from core.config import settings


class ApplicationJwtTests(unittest.TestCase):
    def setUp(self):
        self.key = ec.generate_private_key(ec.SECP256R1())
        self.bridge = "test-bridge-secret-with-more-than-thirty-two-characters"
        self.configuration = patch.multiple(
            settings,
            AUTH_MODE="better-auth",
            AUTH_ADMISSIONS_PAUSED=False,
            AUTH_JWT_ISSUER="https://app.example",
            AUTH_JWT_AUDIENCE="test-backend",
            AUTH_JWKS_URL="https://app.example/api/auth/jwks",
            AUTH_BRIDGE_SECRET=self.bridge,
        )
        self.configuration.start()
        self.addCleanup(self.configuration.stop)
        self.jwks = Mock()
        self.jwks.get_signing_key_from_jwt.return_value = SimpleNamespace(key=self.key.public_key())
        self.client_patch = patch("api.better_auth._get_client", return_value=self.jwks)
        self.client_patch.start()
        self.addCleanup(self.client_patch.stop)

    def token(self, **overrides):
        now = int(time.time())
        claims = {"iss": settings.AUTH_JWT_ISSUER, "aud": settings.AUTH_JWT_AUDIENCE, "sub": "preserved-uuid", "iat": now, "exp": now + 60}
        claims.update(overrides)
        return jwt.encode(claims, self.key, algorithm="ES256", headers={"kid": "proof-key"})

    def rejected(self, token, bridge, status=401):
        with self.assertRaises(HTTPException) as error:
            verify_application_user(f"Bearer {token}", bridge)
        self.assertEqual(error.exception.status_code, status)

    def test_valid_signed_subject_preserved(self):
        user = verify_application_user(f"Bearer {self.token()}", self.bridge)
        self.assertEqual(user.user_id, "preserved-uuid")

    def test_bridge_required_before_key_lookup(self):
        for bridge in (None, "forged"):
            self.rejected(self.token(), bridge)
        self.jwks.get_signing_key_from_jwt.assert_not_called()

    def test_wrong_claims_rejected(self):
        now = int(time.time())
        cases = [
            {"iss": "https://old.supabase.co/auth/v1"},
            {"aud": "other-service"},
            {"aud": ["test-backend", "other-service"]},
            {"sub": ""},
            {"sub": " "},
            {"sub": 123},
            {"exp": now - 60, "iat": now - 120},
            {"iat": now + 60, "exp": now + 120},
            {"exp": now + 600},
            {"iat": str(now)},
        ]
        for case in cases:
            with self.subTest(case=case):
                self.rejected(self.token(**case), self.bridge)

    def test_wrong_algorithm_and_signature_rejected(self):
        self.rejected(jwt.encode({"sub": "forged"}, "untrusted-test-key-with-at-least-thirty-two-bytes", algorithm="HS256", headers={"kid": "proof-key"}), self.bridge)
        token = self.token()
        self.jwks.get_signing_key_from_jwt.return_value = SimpleNamespace(key=ec.generate_private_key(ec.SECP256R1()).public_key())
        self.rejected(token, self.bridge)

    def test_missing_configuration_and_jwks_outage_are_unavailable(self):
        from jwt.exceptions import PyJWKClientConnectionError

        self.jwks.get_signing_key_from_jwt.side_effect = PyJWKClientConnectionError("Injected outage")
        self.rejected(self.token(), self.bridge, 503)
        with patch.object(settings, "AUTH_JWT_AUDIENCE", ""):
            self.rejected(self.token(), self.bridge, 503)

    def test_pause_does_not_fall_back_to_legacy(self):
        with patch.object(settings, "AUTH_ADMISSIONS_PAUSED", True):
            with self.assertRaises(HTTPException) as error:
                require_user(f"Bearer {self.token()}", self.bridge)
            self.assertEqual(error.exception.status_code, 503)

    def test_unknown_key_refresh_is_bounded(self):
        client = BoundedJWKClient("https://app.example/api/auth/jwks")
        with patch("jwt.PyJWKClient.fetch_data", return_value={"keys": []}) as fetch:
            for _ in range(10):
                self.assertEqual(client.fetch_data(), {"keys": []})
            self.assertEqual(fetch.call_count, 1)

    def test_rotation_refreshes_after_cooldown_without_extending_stale_keys(self):
        first = json.loads(jwt.algorithms.ECAlgorithm.to_jwk(self.key.public_key()))
        first["kid"] = "first"
        rotated = ec.generate_private_key(ec.SECP256R1())
        second = json.loads(jwt.algorithms.ECAlgorithm.to_jwk(rotated.public_key()))
        second["kid"] = "second"
        client = BoundedJWKClient("https://app.example/api/auth/jwks")
        with patch("api.better_auth.time.monotonic", return_value=100) as clock, patch("jwt.PyJWKClient.fetch_data", side_effect=[{"keys": [first]}, {"keys": [first, second]}]) as fetch:
            self.assertEqual(client.get_signing_key("first").key_id, "first")
            with self.assertRaises(jwt.PyJWKClientError):
                client.get_signing_key("second")
            self.assertEqual(fetch.call_count, 1)
            clock.return_value = 111
            self.assertEqual(client.get_signing_key("second").key_id, "second")
            self.assertEqual(fetch.call_count, 2)
            clock.return_value = 172
            fetch.side_effect = jwt.PyJWKClientConnectionError("Injected outage")
            with self.assertRaises(jwt.PyJWKClientConnectionError):
                client.get_signing_key("first")
            clock.return_value = 173
            with self.assertRaises(jwt.PyJWKClientConnectionError):
                client.get_signing_key("first")
            self.assertEqual(fetch.call_count, 3)

    def test_http_identity_headers_cannot_bypass_both_credentials(self):
        from api.deps import session_store_dep
        from api.routes import chat

        app = FastAPI()
        app.include_router(chat.router)
        store = Mock()
        app.dependency_overrides[session_store_dep] = lambda: store
        client = TestClient(app)
        cases = [
            {"x-user-id": "preserved-uuid", "x-tcw-session-user": "preserved-uuid"},
            {"x-auth-bridge": self.bridge, "x-user-id": "preserved-uuid"},
            {"authorization": f"Bearer {self.token()}", "x-user-id": "preserved-uuid"},
            {"authorization": f"Bearer {self.token(aud='foreign')}", "x-auth-bridge": self.bridge},
        ]
        with patch.object(chat.rate_limit, "check_and_increment") as count, patch.object(chat, "main_agent_dep") as agent:
            for headers in cases:
                response = client.post("/chat/stream", json={"message": "untrusted"}, headers=headers)
                self.assertEqual(response.status_code, 401)
            count.assert_not_called()
            agent.assert_not_called()
            store.get_or_create.assert_not_called()


class IsolatedRedis:
    """Minimal RESP client for tests without adding a production dependency."""

    def command(self, *parts):
        if os.environ.get("AUTH_TEST_REDIS_HOST") != "tcw-auth042-redis":
            raise RuntimeError("Ownership tests require the isolated Redis container")
        encoded = [str(part).encode() for part in parts]
        data = f"*{len(encoded)}\r\n".encode()
        for part in encoded:
            data += f"${len(part)}\r\n".encode() + part + b"\r\n"
        with socket.create_connection(("tcw-auth042-redis", 6379), timeout=3) as connection:
            connection.sendall(data)
            stream = connection.makefile("rb")
            return self._read(stream)

    def _read(self, stream):
        kind = stream.read(1)
        value = stream.readline().rstrip(b"\r\n")
        if kind == b"+":
            return value.decode()
        if kind == b"-":
            raise RuntimeError(value.decode())
        if kind == b":":
            return int(value)
        if kind == b"$":
            size = int(value)
            if size == -1:
                return None
            result = stream.read(size)
            stream.read(2)
            return result.decode()
        if kind == b"*":
            return [self._read(stream) for _ in range(int(value))]
        raise RuntimeError("Unexpected Redis response")

    def set(self, key, value, ex=None, nx=None):
        args = ["SET", key, value]
        if ex is not None:
            args += ["EX", ex]
        if nx:
            args.append("NX")
        return self.command(*args)

    def eval(self, script, keys=None, args=None):
        return self.command("EVAL", script, len(keys or []), *(keys or []), *(args or []))


@unittest.skipUnless(os.environ.get("AUTH_TEST_REDIS_HOST") == "tcw-auth042-redis", "isolated Redis required")
class ConversationOwnershipTests(unittest.TestCase):
    def setUp(self):
        self.redis = IsolatedRedis()
        self.store = SessionStore.__new__(SessionStore)
        self.store._redis = self.redis
        self.owner = f"owner-{uuid.uuid4()}"
        self.session = self.store.get_or_create(None, self.owner)
        self.key = f"chat:v2:{self.session.session_id}"

    def test_second_instance_reads_owned_history(self):
        self.session.append("user", "private text")
        second = SessionStore.__new__(SessionStore)
        second._redis = IsolatedRedis()
        loaded = second.get_or_create(self.session.session_id, self.owner)
        self.assertEqual(loaded.messages[0].content, "private text")

    def test_fresh_process_reads_owned_history(self):
        self.session.append("user", "cross-process private text")
        script = "\n".join([
            "import sys",
            "sys.path.insert(0, 'tests')",
            "from test_auth_migration import IsolatedRedis, SessionStore",
            "store = SessionStore.__new__(SessionStore)",
            "store._redis = IsolatedRedis()",
            "session = store.get_or_create(sys.argv[1], sys.argv[2])",
            "assert session.messages[0].content == 'cross-process private text'",
            "print('owned history restored')",
        ])
        output = subprocess.check_output([sys.executable, "-c", script, self.session.session_id, self.owner], text=True, timeout=15)
        self.assertEqual(output.strip(), "owned history restored")

    def test_other_user_cannot_read_refresh_or_save(self):
        self.session.append("user", "private text")
        original = self.redis.command("GET", self.key)
        self.redis.command("EXPIRE", self.key, 30)
        with self.assertRaises(HTTPException) as error:
            self.store.get_or_create(self.session.session_id, "other-user")
        self.assertEqual(error.exception.status_code, 404)
        self.assertLessEqual(self.redis.command("TTL", self.key), 30)
        self.session.owner_user_id = "other-user"
        for save in (lambda: self.session.append("user", "forged"), lambda: self.store.save(self.session)):
            with self.assertRaises(HTTPException) as error:
                save()
            self.assertEqual(error.exception.status_code, 404)
        self.assertEqual(self.redis.command("GET", self.key), original)

    def test_unknown_and_ownerless_ids_never_claim_existing_keys(self):
        unknown = uuid.uuid4().hex
        self.redis.set(f"session:{unknown}", json.dumps({"messages": [{"role": "user", "content": "legacy"}]}), ex=60)
        fresh = self.store.get_or_create(unknown, self.owner)
        self.assertNotEqual(fresh.session_id, unknown)
        self.assertEqual(fresh.messages, [])
        self.assertIsNone(self.redis.command("GET", f"chat:v2:{unknown}"))

    def test_read_outage_never_overwrites_existing_id(self):
        with patch.object(self.redis, "eval", side_effect=ConnectionError("Injected read failure")), patch.object(self.redis, "set") as write:
            with self.assertRaises(HTTPException) as error:
                self.store.get_or_create(self.session.session_id, "other-user")
            self.assertEqual(error.exception.status_code, 503)
            write.assert_not_called()

    def test_corrupt_records_fail_closed_without_replacing_stored_bytes(self):
        original = json.loads(self.redis.command("GET", self.key))
        cases = ["not-json", "[]", json.dumps({**original, "messages": "invalid"}), json.dumps({**original, "turn_count": True})]
        for missing in ("messages", "turn_count", "conversation_mode"):
            cases.append(json.dumps({key: value for key, value in original.items() if key != missing}))
        for raw in cases:
            with self.subTest(raw=raw):
                self.redis.set(self.key, raw, ex=60)
                with patch.object(self.redis, "set", wraps=self.redis.set) as create:
                    with self.assertRaises(HTTPException) as error:
                        self.store.get_or_create(self.session.session_id, self.owner)
                    self.assertEqual(error.exception.status_code, 503)
                    create.assert_not_called()
                self.assertEqual(self.redis.command("GET", self.key), raw)

    def test_write_outage_preserves_persisted_history(self):
        original = self.redis.command("GET", self.key)
        with patch.object(self.redis, "eval", side_effect=ConnectionError("Injected write failure")):
            for save in (lambda: self.session.append("user", "not persisted"), lambda: self.store.save(self.session)):
                with self.assertRaises(HTTPException) as error:
                    save()
                self.assertEqual(error.exception.status_code, 503)
        self.assertEqual(self.redis.command("GET", self.key), original)

    def test_owner_changed_after_read_prevents_stale_save(self):
        payload = json.loads(self.redis.command("GET", self.key))
        payload["owner_user_id"] = "replacement-owner"
        raw = json.dumps(payload)
        self.redis.set(self.key, raw, ex=30)
        with self.assertRaises(HTTPException) as error:
            self.store.save(self.session)
        self.assertEqual(error.exception.status_code, 404)
        self.assertEqual(self.redis.command("GET", self.key), raw)
        self.assertLessEqual(self.redis.command("TTL", self.key), 30)

    def test_ownership_rejection_does_not_count_or_initialize_agent(self):
        from api.deps import session_store_dep
        from api.routes import chat

        app = FastAPI()
        app.include_router(chat.router)
        app.dependency_overrides[require_user] = lambda: AuthenticatedUser("other-user", None)
        app.dependency_overrides[session_store_dep] = lambda: self.store
        with patch.object(chat.rate_limit, "check_and_increment") as count, patch.object(chat, "main_agent_dep") as agent:
            response = TestClient(app).post("/chat/stream", json={"message": "hello", "session_id": self.session.session_id})
            self.assertEqual(response.status_code, 404)
            count.assert_not_called()
            agent.assert_not_called()


if __name__ == "__main__":
    unittest.main()
