from __future__ import annotations

import hashlib
import secrets
import uuid
from datetime import UTC, datetime
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.auth.session import (
    AccountContext,
    CurrentIdentity,
    encode_session_subject,
    get_current_account_context,
    get_current_identity,
)
from app.config import Settings, get_settings
from app.db.session import get_db_session
from app.integrations.identity import (
    IdentityProviderUnavailableError,
    ManagedIdentityProvider,
    provider_unavailable_response,
)

router = APIRouter(prefix="/api/v1", tags=["identity"])
_OIDC_STATE_COOKIE = "pulse_fit_oidc_state"
_OIDC_NONCE_COOKIE = "pulse_fit_oidc_nonce"
_OIDC_COOKIE_MAX_AGE_SECONDS = 600


class MeResponse(BaseModel):
    account_id: str
    account_type: Literal["member", "staff"]
    member: dict[str, str] | None = None
    staff: dict[str, str | list[str] | bool] | None = None


class InvitationAcceptanceRequest(BaseModel):
    verified_contact_proof: str = Field(min_length=12, max_length=512)


class InvitationAcceptanceResponse(BaseModel):
    account_id: str
    account_type: Literal["member", "staff"]
    status: Literal["active"]


def _hash_secret(value: str) -> str:
    normalized = value.strip().lower()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def _safe_redirect(path: str) -> str:
    if not path.startswith("/") or path.startswith("//"):
        return "/"
    return path


def _provider(settings: Settings) -> ManagedIdentityProvider:
    return ManagedIdentityProvider(settings)


def _set_oidc_cookie(
    response: RedirectResponse,
    *,
    name: str,
    value: str,
    settings: Settings,
) -> None:
    response.set_cookie(
        name,
        value,
        max_age=_OIDC_COOKIE_MAX_AGE_SECONDS,
        httponly=True,
        secure=settings.require_tls,
        samesite="lax",
    )


def _delete_oidc_cookies(response: RedirectResponse, settings: Settings) -> None:
    response.delete_cookie(_OIDC_STATE_COOKIE, secure=settings.require_tls, samesite="lax")
    response.delete_cookie(_OIDC_NONCE_COOKIE, secure=settings.require_tls, samesite="lax")


def _new_oidc_token() -> str:
    return secrets.token_urlsafe(32)


def _identity_redirect(
    settings: Settings,
    *,
    flow: Literal["sign-in", "recovery"],
) -> RedirectResponse:
    state = _new_oidc_token()
    nonce = _new_oidc_token()
    sign_in_url = _provider(settings).sign_in_url(flow=flow, state=state, nonce=nonce)
    response = RedirectResponse(sign_in_url)
    _set_oidc_cookie(response, name=_OIDC_STATE_COOKIE, value=state, settings=settings)
    _set_oidc_cookie(response, name=_OIDC_NONCE_COOKIE, value=nonce, settings=settings)
    return response


@router.get("/auth/sign-in")
async def sign_in(settings: Annotated[Settings, Depends(get_settings)]) -> RedirectResponse:
    try:
        return _identity_redirect(settings, flow="sign-in")
    except IdentityProviderUnavailableError as exc:
        raise provider_unavailable_response() from exc


@router.get("/auth/recovery")
async def recovery(settings: Annotated[Settings, Depends(get_settings)]) -> RedirectResponse:
    try:
        return _identity_redirect(settings, flow="recovery")
    except IdentityProviderUnavailableError as exc:
        raise provider_unavailable_response() from exc


@router.get("/auth/callback")
async def callback(
    request: Request,
    code: Annotated[str, Query(min_length=1)],
    state: Annotated[str, Query(min_length=16)],
    settings: Annotated[Settings, Depends(get_settings)],
    next_path: Annotated[str, Query(alias="next")] = "/",
) -> RedirectResponse:
    cookie_state = request.cookies.get(_OIDC_STATE_COOKIE)
    nonce = request.cookies.get(_OIDC_NONCE_COOKIE)
    if (
        cookie_state is None
        or nonce is None
        or not secrets.compare_digest(cookie_state, state)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Managed identity callback could not be verified.",
        )

    try:
        claims = await _provider(settings).exchange_callback(code=code, nonce=nonce)
    except IdentityProviderUnavailableError as exc:
        raise provider_unavailable_response() from exc

    redirect = RedirectResponse(_safe_redirect(next_path))
    _delete_oidc_cookies(redirect, settings)
    redirect.set_cookie(
        settings.session_cookie_name,
        encode_session_subject(claims.subject, settings, mfa_verified=claims.mfa_verified),
        httponly=True,
        secure=settings.require_tls,
        samesite="lax",
    )
    return redirect


@router.get("/me", response_model=MeResponse)
async def me(
    context: Annotated[AccountContext, Depends(get_current_account_context)],
) -> MeResponse:
    member = None
    staff = None
    if context.member is not None:
        member = {
            "member_id": context.member.member_id,
            "display_name": context.member.display_name,
            "home_branch_id": context.member.home_branch_id,
        }
    if context.staff is not None:
        staff = {
            "staff_id": context.staff.staff_id,
            "display_name": context.staff.display_name,
            "role": context.staff.role,
            "branch_ids": list(context.staff.branch_ids),
            "mfa_verified": context.staff.mfa_verified,
        }
    return MeResponse(
        account_id=context.account_id,
        account_type=context.account_type,  # type: ignore[arg-type]
        member=member,
        staff=staff,
    )


@router.post(
    "/auth/invitations/{token}/accept",
    response_model=InvitationAcceptanceResponse,
)
async def accept_invitation(
    token: str,
    payload: InvitationAcceptanceRequest,
    identity: Annotated[CurrentIdentity, Depends(get_current_identity)],
    session: Annotated[Session, Depends(get_db_session)],
) -> InvitationAcceptanceResponse:
    invitation = session.execute(
        text(
            """
            SELECT id, intended_account_type, intended_account_id, verified_contact_hash,
                   status, expires_at, accepted_at
            FROM account_invitations
            WHERE token_hash = :token_hash
            """
        ),
        {"token_hash": _hash_secret(token)},
    ).mappings().one_or_none()
    if invitation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invitation was not found.",
        )
    if invitation["status"] != "pending" or invitation["accepted_at"] is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Invitation was already used.",
        )

    expires_at = datetime.fromisoformat(str(invitation["expires_at"]))
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=UTC)
    if expires_at <= datetime.now(tz=UTC):
        session.execute(
            text("UPDATE account_invitations SET status = 'expired' WHERE id = :id"),
            {"id": invitation["id"]},
        )
        session.commit()
        raise HTTPException(status_code=status.HTTP_410_GONE, detail="Invitation has expired.")

    if _hash_secret(payload.verified_contact_proof) != invitation["verified_contact_hash"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Verified contact proof is required.",
        )
    if invitation["intended_account_type"] == "staff" and not identity.mfa_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Staff MFA is required.",
        )

    duplicate = session.execute(
        text(
            """
            SELECT id
            FROM application_accounts
            WHERE identity_subject = :subject AND id != :account_id
            """
        ),
        {"subject": identity.subject, "account_id": invitation["intended_account_id"]},
    ).mappings().first()
    if duplicate is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Identity is already linked.",
        )

    ambiguous = session.execute(
        text(
            """
            SELECT id
            FROM account_invitations
            WHERE verified_contact_hash = :contact_hash
              AND status = 'pending'
              AND id != :invitation_id
              AND expires_at > :now
            LIMIT 1
            """
        ),
        {
            "contact_hash": invitation["verified_contact_hash"],
            "invitation_id": invitation["id"],
            "now": datetime.now(tz=UTC).isoformat(),
        },
    ).mappings().first()
    if ambiguous is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Invitation binding is ambiguous.",
        )

    account = session.execute(
        text(
            """
            SELECT id, account_type, identity_subject, status
            FROM application_accounts
            WHERE id = :account_id AND account_type = :account_type
            """
        ),
        {
            "account_id": invitation["intended_account_id"],
            "account_type": invitation["intended_account_type"],
        },
    ).mappings().one_or_none()
    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account was not found.",
        )
    if account["identity_subject"] not in (None, identity.subject):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Account is already linked.",
        )

    session.execute(
        text(
            """
            UPDATE application_accounts
            SET identity_subject = :subject, status = 'active', updated_at = :updated_at
            WHERE id = :account_id
            """
        ),
        {
            "subject": identity.subject,
            "updated_at": datetime.now(tz=UTC).isoformat(),
            "account_id": account["id"],
        },
    )
    session.execute(
        text(
            """
            UPDATE account_invitations
            SET status = 'accepted', accepted_at = :accepted_at
            WHERE id = :id
            """
        ),
        {"accepted_at": datetime.now(tz=UTC).isoformat(), "id": invitation["id"]},
    )
    session.commit()

    return InvitationAcceptanceResponse(
        account_id=str(account["id"]),
        account_type=account["account_type"],  # type: ignore[arg-type]
        status="active",
    )


def new_invitation_id() -> str:
    return str(uuid.uuid4())
