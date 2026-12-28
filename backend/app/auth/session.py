from __future__ import annotations

import base64
import hashlib
import hmac
import secrets
from dataclasses import dataclass
from typing import NamedTuple

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.db.session import get_db_session


@dataclass(frozen=True)
class CurrentIdentity:
    subject: str
    mfa_verified: bool = False


class DecodedSession(NamedTuple):
    subject: str
    mfa_verified: bool


@dataclass(frozen=True)
class MemberContext:
    account_id: str
    member_id: str
    display_name: str
    home_branch_id: str


@dataclass(frozen=True)
class StaffContext:
    account_id: str
    staff_id: str
    display_name: str
    role: str
    branch_ids: tuple[str, ...]
    mfa_verified: bool


@dataclass(frozen=True)
class AccountContext:
    subject: str
    mfa_verified: bool
    account_id: str
    account_type: str
    status: str
    member: MemberContext | None = None
    staff: StaffContext | None = None

    @property
    def is_active(self) -> bool:
        return self.status == "active"


def _session_key(settings: Settings) -> bytes:
    key = settings.session_signing_key
    if not key and settings.app_env == "production":
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Session signing is not configured.",
        )
    return (key or settings.app_name).encode("utf-8")


def encode_session_subject(
    subject: str,
    settings: Settings,
    *,
    mfa_verified: bool = False,
) -> str:
    nonce = secrets.token_urlsafe(12)
    mfa_marker = "1" if mfa_verified else "0"
    body = f"{subject}.{mfa_marker}.{nonce}"
    signature = hmac.new(_session_key(settings), body.encode("utf-8"), hashlib.sha256).digest()
    encoded_signature = base64.urlsafe_b64encode(signature).decode("ascii").rstrip("=")
    return f"{body}.{encoded_signature}"


def _verify_session_body(body: str, signature: str, settings: Settings) -> bool:
    expected = hmac.new(_session_key(settings), body.encode("utf-8"), hashlib.sha256).digest()
    expected_signature = base64.urlsafe_b64encode(expected).decode("ascii").rstrip("=")
    return hmac.compare_digest(signature, expected_signature)


def decode_session_subject(value: str, settings: Settings) -> DecodedSession | None:
    parts = value.split(".")
    if len(parts) < 3:
        return None

    if len(parts) >= 4 and parts[-3] in {"0", "1"}:
        subject = ".".join(parts[:-3])
        mfa_marker = parts[-3]
        nonce = parts[-2]
        signature = parts[-1]
        body = f"{subject}.{mfa_marker}.{nonce}"
        if not _verify_session_body(body, signature, settings):
            return None
        return DecodedSession(subject=subject, mfa_verified=mfa_marker == "1")

    subject = ".".join(parts[:-2])
    nonce = parts[-2]
    signature = parts[-1]
    body = f"{subject}.{nonce}"
    if not _verify_session_body(body, signature, settings):
        return None
    return DecodedSession(subject=subject, mfa_verified=False)


_SETTINGS_DEPENDENCY = Depends(get_settings)
_DB_SESSION_DEPENDENCY = Depends(get_db_session)


def get_current_identity(
    request: Request,
    settings: Settings = _SETTINGS_DEPENDENCY,
) -> CurrentIdentity:
    header_subject = request.headers.get(settings.trusted_identity_header)
    if header_subject and settings.app_env != "production":
        header_mfa = request.headers.get("x-pulse-identity-mfa", "").lower()
        return CurrentIdentity(
            subject=header_subject.strip(),
            mfa_verified=header_mfa in {"1", "true", "yes"},
        )

    session_cookie = request.cookies.get(settings.session_cookie_name)
    if session_cookie:
        identity = decode_session_subject(session_cookie, settings)
        if identity:
            return CurrentIdentity(
                subject=identity.subject,
                mfa_verified=identity.mfa_verified,
            )

    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required.")


_IDENTITY_DEPENDENCY = Depends(get_current_identity)


def load_account_context(
    session: Session,
    subject: str,
    *,
    mfa_verified: bool = False,
) -> AccountContext | None:
    account = session.execute(
        text(
            """
            SELECT id, identity_subject, account_type, status
            FROM application_accounts
            WHERE identity_subject = :subject
            """
        ),
        {"subject": subject},
    ).mappings().one_or_none()
    if account is None:
        return None

    member: MemberContext | None = None
    staff: StaffContext | None = None
    if account["account_type"] == "member":
        row = session.execute(
            text(
                """
                SELECT account_id, member_id, display_name, home_branch_id
                FROM member_profiles
                WHERE account_id = :account_id
                """
            ),
            {"account_id": account["id"]},
        ).mappings().one_or_none()
        if row is not None:
            member = MemberContext(
                account_id=str(row["account_id"]),
                member_id=str(row["member_id"]),
                display_name=str(row["display_name"]),
                home_branch_id=str(row["home_branch_id"]),
            )
    elif account["account_type"] == "staff":
        row = session.execute(
            text(
                """
                SELECT account_id, staff_id, display_name, role, mfa_verified
                FROM staff_profiles
                WHERE account_id = :account_id
                """
            ),
            {"account_id": account["id"]},
        ).mappings().one_or_none()
        branch_rows = session.execute(
            text(
                """
                SELECT branch_id
                FROM staff_branch_assignments
                WHERE account_id = :account_id
                ORDER BY branch_id
                """
            ),
            {"account_id": account["id"]},
        ).mappings().all()
        if row is not None:
            staff = StaffContext(
                account_id=str(row["account_id"]),
                staff_id=str(row["staff_id"]),
                display_name=str(row["display_name"]),
                role=str(row["role"]),
                branch_ids=tuple(str(branch["branch_id"]) for branch in branch_rows),
                mfa_verified=bool(row["mfa_verified"]) and mfa_verified,
            )

    return AccountContext(
        subject=subject,
        mfa_verified=mfa_verified,
        account_id=str(account["id"]),
        account_type=str(account["account_type"]),
        status=str(account["status"]),
        member=member,
        staff=staff,
    )


def get_current_account_context(
    identity: CurrentIdentity = _IDENTITY_DEPENDENCY,
    session: Session = _DB_SESSION_DEPENDENCY,
) -> AccountContext:
    context = load_account_context(session, identity.subject, mfa_verified=identity.mfa_verified)
    if context is None or not context.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is not active.")
    if (
        context.account_type == "staff"
        and (context.staff is None or not context.staff.mfa_verified)
    ):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Staff MFA is required.")
    return context
