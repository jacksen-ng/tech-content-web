"""Authentication mode selection for the metered chat endpoint.

Spec 042 selects strict application JWT verification behind the Next.js
bridge in better-auth mode. The remaining functions implement the
preparation-stage Supabase verifier, selected exclusively in legacy mode.

The frontend signs in through Supabase Auth (email magic link) and sends
the resulting access token as `Authorization: Bearer <token>`. This
module verifies that token against the project's public JWKS endpoint,
so no Supabase secret ever enters this repo -- asymmetric verification
needs public keys only.

This dependency is the security boundary. The frontend route gate is UX:
CORS constrains browsers, not curl, so an unauthenticated request must
be refused here or not at all (spec 038).

Signature, expiry and issuer are always verified. The audience claim is
verified only when SUPABASE_JWT_AUDIENCE is set; it ships empty until a
real token's `aud` has been observed, so a wrong guess cannot reject
every legitimate user. The first successful verification logs the claim
names it saw plus the `aud` value, which is the evidence the operator
needs to turn that check on.

A JWKS fetch failure is an outage on our side, not a bad credential, and
is reported as 503 rather than being folded into the 401 path.
"""

import logging
from dataclasses import dataclass

import jwt
from fastapi import Header, HTTPException
from jwt import PyJWKClient
from jwt.exceptions import PyJWKClientConnectionError

from core.config import settings

log = logging.getLogger(__name__)

UNAUTHENTICATED_MESSAGE = "ログインが必要です。"
SERVICE_UNAVAILABLE_MESSAGE = "一時的に利用できません。しばらくしてからお試しください。"

ALLOWED_ALGORITHMS = ["ES256", "RS256"]
JWKS_LIFESPAN_SECONDS = 300

_jwk_client: PyJWKClient | None = None
_claims_logged = False


@dataclass(frozen=True)
class AuthenticatedUser:
    user_id: str
    email: str | None


def _issuer() -> str:
    return f"{settings.SUPABASE_PROJECT_URL.rstrip('/')}/auth/v1"


def _get_jwk_client() -> PyJWKClient:
    """Lazily build the JWKS client, caching the key set for its lifespan.

    This is the retained legacy cache. The new application-token verifier
    has its own explicit unknown-key refresh cooldown.
    """
    global _jwk_client
    if _jwk_client is None:
        _jwk_client = PyJWKClient(
            f"{_issuer()}/.well-known/jwks.json",
            cache_jwk_set=True,
            lifespan=JWKS_LIFESPAN_SECONDS,
        )
    return _jwk_client


def _mask(token: str) -> str:
    return f"...{token[-4:]}" if len(token) >= 4 else "..."


def _log_claims_once(claims: dict) -> None:
    """Record the shape of a real token once per process.

    `aud` is logged by value because it is the one datum the operator
    needs in order to enable SUPABASE_JWT_AUDIENCE; it is a fixed role
    string, not a secret. Everything else is logged by name only.
    """
    global _claims_logged
    if _claims_logged:
        return
    _claims_logged = True
    log.info(
        f"first verified token: claims={sorted(claims.keys())} aud={claims.get('aud')!r}"
    )


def require_user(
    authorization: str | None = Header(default=None),
    x_auth_bridge: str | None = Header(default=None),
) -> AuthenticatedUser:
    if settings.AUTH_ADMISSIONS_PAUSED:
        raise HTTPException(status_code=503, detail=SERVICE_UNAVAILABLE_MESSAGE)
    if settings.AUTH_MODE == "better-auth":
        from api.better_auth import verify_application_user

        return verify_application_user(authorization, x_auth_bridge)
    if not settings.SUPABASE_PROJECT_URL:
        log.error("SUPABASE_PROJECT_URL is unset; refusing to serve an unauthenticated endpoint")
        raise HTTPException(status_code=503, detail=SERVICE_UNAVAILABLE_MESSAGE)

    scheme, _, token = (authorization or "").partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status_code=401, detail=UNAUTHENTICATED_MESSAGE)

    verify_audience = bool(settings.SUPABASE_JWT_AUDIENCE)
    try:
        signing_key = _get_jwk_client().get_signing_key_from_jwt(token)
        claims = jwt.decode(
            token,
            signing_key.key,
            algorithms=ALLOWED_ALGORITHMS,
            issuer=_issuer(),
            audience=settings.SUPABASE_JWT_AUDIENCE or None,
            options={
                "verify_signature": True,
                "verify_exp": True,
                "verify_iss": True,
                "verify_aud": verify_audience,
                "require": ["exp", "iss", "sub"],
            },
        )
    except PyJWKClientConnectionError as exc:
        log.error(f"JWKS endpoint unreachable: {exc}")
        raise HTTPException(status_code=503, detail=SERVICE_UNAVAILABLE_MESSAGE) from exc
    except jwt.PyJWTError as exc:
        log.warning(f"token rejected ({type(exc).__name__}) for bearer {_mask(token)}")
        raise HTTPException(status_code=401, detail=UNAUTHENTICATED_MESSAGE) from exc

    user_id = claims.get("sub")
    if not user_id:
        log.warning(f"token without sub rejected for bearer {_mask(token)}")
        raise HTTPException(status_code=401, detail=UNAUTHENTICATED_MESSAGE)

    _log_claims_once(claims)
    return AuthenticatedUser(user_id=user_id, email=claims.get("email"))
