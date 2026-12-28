"""Identity, authorization, and audit helpers for the API scaffold."""

from __future__ import annotations

import logging
import os
import secrets
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from enum import StrEnum
from typing import Annotated, Any
from urllib.parse import urlencode

from fastapi import Depends, Header, HTTPException, Request, status
from pydantic import BaseModel, Field, field_validator

LOGGER = logging.getLogger("pulse_fit.auth")


class Role(StrEnum):
    """Application roles used for server-side authorization decisions."""

    MEMBER = "member"
    FRONT_DESK = "front_desk"
    TRAINER = "trainer"
    BRANCH_MANAGER = "branch_manager"
    HEAD_OFFICE = "head_office"
    FINANCE = "finance"
    OPS = "ops"


class TypedError(BaseModel):
    """Sanitized typed error response."""

    type: str
    message: str
    correlation_id: str | None = None


class SignInRequest(BaseModel):
    """Request to begin an OIDC sign-in session."""

    return_path: str = Field(default="/", min_length=1, max_length=512)
    audience: str = Field(default="staff", pattern="^(member|staff)$")

    @field_validator("return_path")
    @classmethod
    def require_relative_return_path(cls, value: str) -> str:
        """Allow only in-app relative redirects."""
        if not value.startswith("/") or value.startswith("//") or "://" in value:
            raise ValueError("return_path must be a relative application path")
        return value


class SignInSession(BaseModel):
    """Backend-created sign-in session metadata."""

    session_id: str
    authorization_url: str
    expires_at: datetime
    provider: str
    state: str


class CurrentSession(BaseModel):
    """Server-derived identity and grants for the current request."""

    subject: str
    identity_provider: str
    roles: list[Role]
    member_id: str | None = None
    staff_id: str | None = None
    branch_ids: list[str] = Field(default_factory=list)


@dataclass(frozen=True)
class IdentityAdapterConfig:
    """Environment-driven identity adapter configuration."""

    adapter: str
    issuer_url: str
    client_id: str
    callback_path: str
    timeout_seconds: float

    @classmethod
    def from_env(cls) -> IdentityAdapterConfig:
        return cls(
            adapter=os.getenv("IDENTITY_ADAPTER", "synthetic"),
            issuer_url=os.getenv("OIDC_ISSUER_URL", "https://identity.invalid"),
            client_id=os.getenv("OIDC_CLIENT_ID", "pulse-fit"),
            callback_path=os.getenv("OIDC_CALLBACK_PATH", "/api/v1/session/callback"),
            timeout_seconds=float(os.getenv("OIDC_TIMEOUT_SECONDS", "5")),
        )


class IdentityProviderUnavailable(RuntimeError):
    """Raised when an identity adapter cannot begin a session."""


class IdentityAdapter:
    """Interface for identity session initiation."""

    provider_name = "base"

    def begin_sign_in(self, request: SignInRequest) -> SignInSession:
        raise NotImplementedError


class SyntheticIdentityAdapter(IdentityAdapter):
    """Network-free OIDC-like adapter for local preview and tests."""

    provider_name = "synthetic"

    def __init__(self, config: IdentityAdapterConfig) -> None:
        self._config = config

    def begin_sign_in(self, request: SignInRequest) -> SignInSession:
        state = secrets.token_urlsafe(24)
        session_id = secrets.token_urlsafe(18)
        query = urlencode(
            {
                "client_id": self._config.client_id,
                "redirect_uri": self._config.callback_path,
                "response_type": "code",
                "scope": "openid profile email",
                "state": state,
                "return_path": request.return_path,
                "audience": request.audience,
            },
        )
        return SignInSession(
            session_id=session_id,
            authorization_url=f"/api/v1/session/callback?{query}",
            expires_at=(datetime.now(UTC) + timedelta(minutes=10)).replace(microsecond=0),
            provider=self.provider_name,
            state=state,
        )


class UnavailableIdentityAdapter(IdentityAdapter):
    """Adapter used to exercise typed unavailable responses."""

    provider_name = "unavailable"

    def begin_sign_in(self, request: SignInRequest) -> SignInSession:
        raise IdentityProviderUnavailable("identity adapter unavailable")


def get_identity_adapter() -> IdentityAdapter:
    """Build the configured identity adapter without exposing credentials."""
    config = IdentityAdapterConfig.from_env()
    if config.adapter == "synthetic":
        return SyntheticIdentityAdapter(config)
    if config.adapter == "unavailable":
        return UnavailableIdentityAdapter()
    LOGGER.warning(
        "unsupported_identity_adapter",
        extra={"adapter": config.adapter, "configured_timeout": config.timeout_seconds},
    )
    return UnavailableIdentityAdapter()


def extract_correlation_id(request: Request) -> str:
    """Get a request correlation ID that can be reflected safely."""
    return request.headers.get("x-correlation-id") or secrets.token_urlsafe(12)


def audit_event(action: str, outcome: str, **fields: Any) -> None:
    """Log a structured non-sensitive audit event."""
    LOGGER.info(
        "audit_event",
        extra={
            "action": action,
            "outcome": outcome,
            "occurred_at": datetime.now(UTC).isoformat(),
            **fields,
        },
    )


def unavailable_error(correlation_id: str) -> HTTPException:
    """Return a typed unavailable error without provider details."""
    return HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail=TypedError(
            type="identity_provider_unavailable",
            message="Identity provider is unavailable. Try again later.",
            correlation_id=correlation_id,
        ).model_dump(),
    )


def require_user(
    x_user_subject: Annotated[str | None, Header(alias="X-User-Subject")] = None,
    x_user_roles: Annotated[str | None, Header(alias="X-User-Roles")] = None,
    x_branch_ids: Annotated[str | None, Header(alias="X-Branch-Ids")] = None,
) -> CurrentSession:
    """Shared dependency that derives identity from trusted gateway headers."""
    if not x_user_subject:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=TypedError(
                type="unauthorized",
                message="Authentication required.",
            ).model_dump(),
        )
    role_values = [role.strip() for role in (x_user_roles or "member").split(",") if role.strip()]
    try:
        roles = [Role(role) for role in role_values]
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=TypedError(
                type="invalid_role",
                message="One or more supplied roles are invalid.",
            ).model_dump(),
        ) from exc
    return CurrentSession(
        subject=x_user_subject,
        identity_provider="gateway",
        roles=roles,
        member_id=x_user_subject if Role.MEMBER in roles else None,
        staff_id=x_user_subject if Role.MEMBER not in roles else None,
        branch_ids=[branch.strip() for branch in (x_branch_ids or "").split(",") if branch.strip()],
    )


def require_role(*allowed_roles: Role):
    """Create a reusable role authorization dependency."""

    def dependency(session: Annotated[CurrentSession, Depends(require_user)]) -> CurrentSession:
        if not set(session.roles).intersection(allowed_roles):
            audit_event(
                "authorize",
                "denied",
                subject=session.subject,
                required_roles=list(allowed_roles),
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=TypedError(type="forbidden", message="Insufficient role.").model_dump(),
            )
        return session

    return dependency


def require_branch_access(session: CurrentSession, branch_id: str) -> None:
    """Check branch-scoped staff access on the server."""
    if Role.HEAD_OFFICE in session.roles or branch_id in session.branch_ids:
        return
    audit_event("branch_access", "denied", subject=session.subject, branch_id=branch_id)
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail=TypedError(type="branch_forbidden", message="Branch access denied.").model_dump(),
    )
