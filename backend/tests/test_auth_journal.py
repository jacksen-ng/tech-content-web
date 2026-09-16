"""Exercise the journal HTTP boundary without cloud credentials or mutations."""

import io
import unittest
from unittest.mock import patch

from botocore.exceptions import ClientError
from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.routes import auth_journal
from core.config import settings


class Store:
    def __init__(self):
        self.objects = {}
        self.fail = False

    def put_object(self, **kwargs):
        if self.fail:
            raise RuntimeError("Injected secret-bearing provider failure")
        assert kwargs["IfNoneMatch"] == "*"
        key = kwargs["Key"]
        if key in self.objects:
            raise ClientError({"Error": {"Code": "PreconditionFailed"}}, "PutObject")
        self.objects[key] = kwargs["Body"]

    def get_object(self, **kwargs):
        if kwargs["Key"] not in self.objects:
            raise ClientError({"Error": {"Code": "NoSuchKey"}}, "GetObject")
        value = self.objects[kwargs["Key"]]
        return {"Body": io.BytesIO(value), "ContentLength": len(value)}

    def get_paginator(self, name):
        assert name == "list_objects_v2"
        return self

    def paginate(self, **kwargs):
        yield {"Contents": [{"Key": key} for key in self.objects if key.startswith(kwargs["Prefix"])]}

    def list_objects_v2(self, **kwargs):
        assert kwargs["MaxKeys"] == 2
        return {"Contents": [{"Key": key} for key in sorted(self.objects) if key.startswith(kwargs["Prefix"])][:2]}


class JournalBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()
        self.secret = "fixture-journal-secret-longer-than-thirty-two"
        config = patch.multiple(settings, AUTH_JOURNAL_TRANSPORT_SECRET=self.secret, AUTH_JOURNAL_ENVIRONMENT="test", AUTH_JWT_ISSUER="https://journal.example")
        config.start()
        self.addCleanup(config.stop)
        client = patch.object(auth_journal, "get_client", return_value=self.store)
        client.start()
        self.addCleanup(client.stop)
        app = FastAPI()
        app.include_router(auth_journal.router)
        self.client = TestClient(app)
        self.headers = {"authorization": f"Bearer {self.secret}", "content-type": "application/octet-stream"}
        self.path = "/internal/auth-journal/000000000001-intent.json"

    def test_authentication_and_missing_configuration_fail_closed(self):
        self.assertEqual(self.client.get("/internal/auth-journal").status_code, 401)
        with patch.object(settings, "AUTH_JOURNAL_TRANSPORT_SECRET", ""):
            self.assertEqual(self.client.get("/internal/auth-journal", headers=self.headers).status_code, 503)
        self.assertEqual(self.store.objects, {})

    def test_immutable_idempotent_write_and_fixed_prefix(self):
        first = self.client.post(self.path, headers=self.headers, content=b"encrypted-fixture")
        self.assertEqual(first.status_code, 204)
        self.assertEqual(first.headers["cache-control"], "no-store")
        self.assertEqual(self.client.post(self.path, headers=self.headers, content=b"encrypted-fixture").status_code, 204)
        self.assertEqual(self.client.post(self.path, headers=self.headers, content=b"different").status_code, 409)
        self.assertEqual(self.client.get(self.path, headers=self.headers).content, b"encrypted-fixture")
        self.assertTrue(next(iter(self.store.objects)).startswith("auth-recovery/v1/test/"))
        self.assertEqual(self.client.get("/internal/auth-journal", headers=self.headers).json(), {"keys": ["000000000001-intent.json"]})
        self.assertEqual(self.client.get("/internal/auth-journal?head=true", headers=self.headers).json(), {"keys": ["000000000001-intent.json"]})
        self.assertEqual(self.client.delete(self.path, headers=self.headers).status_code, 405)

    def test_path_content_and_size_are_bounded(self):
        self.assertEqual(self.client.post("/internal/auth-journal/arbitrary.json", headers=self.headers, content=b"x").status_code, 400)
        self.assertEqual(self.client.post(self.path, headers={**self.headers, "content-type": "application/json"}, content=b"{}").status_code, 400)
        self.assertEqual(self.client.post(self.path, headers=self.headers, content=b"x" * (auth_journal.MAX_BYTES + 1)).status_code, 413)
        self.assertEqual(self.store.objects, {})

    def test_cloud_error_is_sanitized_and_missing_is_explicit(self):
        self.assertEqual(self.client.get(self.path, headers=self.headers).status_code, 404)
        self.store.fail = True
        response = self.client.post(self.path, headers=self.headers, content=b"x")
        self.assertEqual(response.status_code, 503)
        self.assertNotIn("secret-bearing", response.text)


if __name__ == "__main__":
    unittest.main()
