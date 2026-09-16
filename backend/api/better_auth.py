"""Verify short-lived application tokens behind the private Next.js bridge."""

import hmac
import threading
import time
from urllib.parse import urlparse

import jwt
from fastapi import HTTPException
from jwt import PyJWKClient
from jwt.exceptions import PyJWKClientConnectionError

from api.auth import AuthenticatedUser, SERVICE_UNAVAILABLE_MESSAGE, UNAUTHENTICATED_MESSAGE
from core.config import settings


class BoundedJWKClient(PyJWKClient):
    """Bound unknown-key refreshes without extending stale key-set lifetimes."""

    def __init__(self, url: str) -> None:
        super().__init__(url, cache_jwk_set=True, lifespan=60, timeout=5)
        self._refresh_lock = threading.Lock()
        self._last_attempt = float("-inf")
        self._last_success = float("-inf")
        self._last_payload = None

    def fetch_data(self):
        with self._refresh_lock:
            now = time.monotonic()
            if now - self._last_attempt < 10:
                if self._last_payload is not None and now - self._last_success < 60:
                    return self._last_payload
                raise PyJWKClientConnectionError("JWKS temporarily unavailable")
            self._last_attempt = now
            payload = super().fetch_data()
            self._last_payload = payload
            self._last_success = time.monotonic()
            return payload


_client: BoundedJWKClient | None = None
_client_url = ""
_client_lock = threading.Lock()


def _get_client() -> BoundedJWKClient:
    global _client, _client_url
    with _client_lock:
        if _client is None or _client_url != settings.AUTH_JWKS_URL:
            _client_url = settings.AUTH_JWKS_URL
            _client = BoundedJWKClient(_client_url)
        return _client


def verify_application_user(authorization: str | None, bridge: str | None) -> AuthenticatedUser:
    issuer = urlparse(settings.AUTH_JWT_ISSUER)
    jwks = urlparse(settings.AUTH_JWKS_URL)
    allowed_issuer = issuer.scheme == "https" or (issuer.scheme == "http" and issuer.hostname == "localhost")
    allowed_jwks = jwks.scheme == "https" or (jwks.scheme == "http" and jwks.hostname in {"localhost", "127.0.0.1", "frontend"})
    if not all([
        allowed_issuer,
        allowed_jwks,
        issuer.netloc,
        jwks.netloc,
        settings.AUTH_JWT_AUDIENCE,
        len(settings.AUTH_BRIDGE_SECRET) >= 32,
    ]):
        raise HTTPException(status_code=503, detail=SERVICE_UNAVAILABLE_MESSAGE)
    if not bridge or not hmac.compare_digest(bridge.encode(), settings.AUTH_BRIDGE_SECRET.encode()):
        raise HTTPException(status_code=401, detail=UNAUTHENTICATED_MESSAGE)
    scheme, _, token = (authorization or "").partition(" ")
    if scheme.lower() != "bearer" or not token or len(token) > 8192:
        raise HTTPException(status_code=401, detail=UNAUTHENTICATED_MESSAGE)
    try:
        header = jwt.get_unverified_header(token)
        if header.get("alg") != "ES256" or not isinstance(header.get("kid"), str) or not header["kid"]:
            raise jwt.InvalidTokenError("Invalid signing header")
        key = _get_client().get_signing_key_from_jwt(token)
        claims = jwt.decode(
            token,
            key.key,
            algorithms=["ES256"],
            issuer=settings.AUTH_JWT_ISSUER,
            audience=settings.AUTH_JWT_AUDIENCE,
            leeway=5,
            options={"require": ["exp", "iat", "iss", "aud", "sub"], "strict_aud": True},
        )
        subject = claims["sub"]
        issued, expires = claims["iat"], claims["exp"]
        if not isinstance(subject, str) or not subject.strip() or len(subject) > 128:
            raise jwt.InvalidTokenError("Invalid subject")
        if type(issued) is not int or type(expires) is not int or not 0 < expires - issued <= 60:
            raise jwt.InvalidTokenError("Invalid lifetime")
    except PyJWKClientConnectionError as exc:
        raise HTTPException(status_code=503, detail=SERVICE_UNAVAILABLE_MESSAGE) from exc
    except (jwt.PyJWTError, ValueError, TypeError, KeyError) as exc:
        raise HTTPException(status_code=401, detail=UNAUTHENTICATED_MESSAGE) from exc
    return AuthenticatedUser(user_id=subject, email=None)
