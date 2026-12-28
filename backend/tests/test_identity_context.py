from __future__ import annotations

import hashlib
from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy import text

from api.main import create_app
from app.config import get_settings
from app.db.session import close_engine, get_session_factory


def _hash_secret(value: str) -> str:
    return hashlib.sha256(value.strip().lower().encode("utf-8")).hexdigest()


def _reset_database(monkeypatch, tmp_path) -> None:
    close_engine()
    get_settings.cache_clear()
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'identity.sqlite3'}")
    monkeypatch.setenv("APP_ENV", "test")


def _insert_member_account(session, *, account_id: str, subject: str | None = None) -> None:
    session.execute(
        text(
            """
            INSERT INTO application_accounts
                (id, identity_subject, account_type, status)
            VALUES
                (:account_id, :subject, 'member', 'inactive')
            """
        ),
        {"account_id": account_id, "subject": subject},
    )
    session.execute(
        text(
            """
            INSERT INTO member_profiles
                (account_id, member_id, display_name, home_branch_id)
            VALUES
                (:account_id, :member_id, :display_name, 'harbor')
            """
        ),
        {
            "account_id": account_id,
            "member_id": f"M-{account_id[-1]}",
            "display_name": f"Member {account_id[-1]}",
        },
    )


def _insert_invitation(
    session,
    *,
    invitation_id: str,
    invite_code: str,
    account_id: str,
    proof: str,
    expires_at: str,
) -> None:
    session.execute(
        text(
            """
            INSERT INTO account_invitations
                (
                    id,
                    token_hash,
                    intended_account_type,
                    intended_account_id,
                    verified_contact_hash,
                    expires_at
                )
            VALUES
                (
                    :invitation_id,
                    :token_hash,
                    'member',
                    :account_id,
                    :contact_hash,
                    :expires_at
                )
            """
        ),
        {
            "invitation_id": invitation_id,
            "token_hash": _hash_secret(invite_code),
            "account_id": account_id,
            "contact_hash": _hash_secret(proof),
            "expires_at": expires_at,
        },
    )


def test_ac_002_linked_sign_in_loads_member_context(monkeypatch, tmp_path) -> None:
    # feature_id: REQ-003/REQ-004; run_id: f0e810620e5f4c3fbe343dda1c73dcd8;
    # task_id: TASK-002; AC-002 verifies a linked sign-in loads its
    # minimal owned member context through GET /api/v1/me.
    _reset_database(monkeypatch, tmp_path)
    app = create_app()

    with TestClient(app) as client:
        session = get_session_factory()()
        try:
            session.execute(
                text(
                    """
                    INSERT INTO application_accounts
                        (id, identity_subject, account_type, status)
                    VALUES
                        ('acct-member-1', 'identity-subject-member', 'member', 'active')
                    """
                )
            )
            session.execute(
                text(
                    """
                    INSERT INTO member_profiles
                        (account_id, member_id, display_name, home_branch_id)
                    VALUES
                        ('acct-member-1', 'M-2108', 'Avery Stone', 'harbor')
                    """
                )
            )
            session.commit()
        finally:
            session.close()

        response = client.get(
            "/api/v1/me",
            headers={"x-pulse-identity-subject": "identity-subject-member"},
        )

    assert response.status_code == 200
    assert response.json() == {
        "account_id": "acct-member-1",
        "account_type": "member",
        "member": {
            "member_id": "M-2108",
            "display_name": "Avery Stone",
            "home_branch_id": "harbor",
        },
        "staff": None,
    }


def test_ac_002_expired_invitation_leaves_account_inactive(monkeypatch, tmp_path) -> None:
    # feature_id: REQ-003/REQ-004; run_id: f0e810620e5f4c3fbe343dda1c73dcd8;
    # task_id: TASK-002; AC-002 verifies accepting an expired invitation
    # rejects the binding and keeps the intended account inactive.
    _reset_database(monkeypatch, tmp_path)
    app = create_app()
    invite_code = "expired-binding-code"
    proof = "verified-contact-proof"
    expired_at = (datetime.now(tz=UTC) - timedelta(days=1)).isoformat()

    with TestClient(app) as client:
        session = get_session_factory()()
        try:
            session.execute(
                text(
                    """
                    INSERT INTO application_accounts
                        (id, account_type, status)
                    VALUES
                        ('acct-staff-1', 'staff', 'inactive')
                    """
                )
            )
            session.execute(
                text(
                    """
                    INSERT INTO staff_profiles
                        (account_id, staff_id, display_name, role, mfa_verified)
                    VALUES
                        ('acct-staff-1', 'S-0814', 'Morgan Hale', 'front_desk', 1)
                    """
                )
            )
            session.execute(
                text(
                    """
                    INSERT INTO account_invitations
                        (
                            id,
                            token_hash,
                            intended_account_type,
                            intended_account_id,
                            verified_contact_hash,
                            expires_at
                        )
                    VALUES
                        (
                            'invite-expired-1',
                            :token_hash,
                            'staff',
                            'acct-staff-1',
                            :contact_hash,
                            :expires_at
                        )
                    """
                ),
                {
                    "token_hash": _hash_secret(invite_code),
                    "contact_hash": _hash_secret(proof),
                    "expires_at": expired_at,
                },
            )
            session.commit()
        finally:
            session.close()

        response = client.post(
            f"/api/v1/auth/invitations/{invite_code}/accept",
            json={"verified_contact_proof": proof},
            headers={"x-pulse-identity-subject": "identity-subject-staff"},
        )

        verification = get_session_factory()()
        try:
            account = verification.execute(
                text(
                    """
                    SELECT status, identity_subject
                    FROM application_accounts
                    WHERE id = 'acct-staff-1'
                    """
                )
            ).mappings().one()
            invitation = verification.execute(
                text(
                    """
                    SELECT status, accepted_at
                    FROM account_invitations
                    WHERE id = 'invite-expired-1'
                    """
                )
            ).mappings().one()
        finally:
            verification.close()

    assert response.status_code == 410
    assert account["status"] == "inactive"
    assert account["identity_subject"] is None
    assert invitation["status"] == "expired"
    assert invitation["accepted_at"] is None


def test_ac_002_rejects_unauthorized_identity_requests(monkeypatch, tmp_path) -> None:
    # feature_id: REQ-003/REQ-004; run_id: f0e810620e5f4c3fbe343dda1c73dcd8;
    # task_id: TASK-002; AC-002 verifies identity context and invitation
    # endpoints reject callers without an authenticated managed identity.
    _reset_database(monkeypatch, tmp_path)
    app = create_app()

    with TestClient(app) as client:
        me_response = client.get("/api/v1/me")
        invitation_response = client.post(
            "/api/v1/auth/invitations/missing-code/accept",
            json={"verified_contact_proof": "verified-contact-proof"},
        )

    assert me_response.status_code == 401
    assert invitation_response.status_code == 401


def test_ac_002_rejects_invalid_invitation_input(monkeypatch, tmp_path) -> None:
    # feature_id: REQ-003/REQ-004; run_id: f0e810620e5f4c3fbe343dda1c73dcd8;
    # task_id: TASK-002; AC-002 verifies invitation acceptance rejects
    # malformed request bodies and mismatched verified-contact proof.
    _reset_database(monkeypatch, tmp_path)
    app = create_app()
    invite_code = "invalid-input-code"
    proof = "verified-contact-proof"
    expires_at = (datetime.now(tz=UTC) + timedelta(days=1)).isoformat()

    with TestClient(app) as client:
        session = get_session_factory()()
        try:
            _insert_member_account(session, account_id="acct-member-2")
            _insert_invitation(
                session,
                invitation_id="invite-invalid-1",
                invite_code=invite_code,
                account_id="acct-member-2",
                proof=proof,
                expires_at=expires_at,
            )
            session.commit()
        finally:
            session.close()

        invalid_body = client.post(
            f"/api/v1/auth/invitations/{invite_code}/accept",
            json={"verified_contact_proof": "short"},
            headers={"x-pulse-identity-subject": "identity-subject-new"},
        )
        mismatched_proof = client.post(
            f"/api/v1/auth/invitations/{invite_code}/accept",
            json={"verified_contact_proof": "different-contact-proof"},
            headers={"x-pulse-identity-subject": "identity-subject-new"},
        )

    assert invalid_body.status_code == 422
    assert mismatched_proof.status_code == 403


def test_ac_002_rejects_duplicate_identity_binding(monkeypatch, tmp_path) -> None:
    # feature_id: REQ-003/REQ-004; run_id: f0e810620e5f4c3fbe343dda1c73dcd8;
    # task_id: TASK-002; AC-002 verifies a managed identity already linked
    # to one account cannot claim a different invitation.
    _reset_database(monkeypatch, tmp_path)
    app = create_app()
    invite_code = "duplicate-binding-code"
    proof = "verified-contact-proof"
    expires_at = (datetime.now(tz=UTC) + timedelta(days=1)).isoformat()

    with TestClient(app) as client:
        session = get_session_factory()()
        try:
            _insert_member_account(
                session,
                account_id="acct-member-3",
                subject="identity-subject-existing",
            )
            _insert_member_account(session, account_id="acct-member-4")
            _insert_invitation(
                session,
                invitation_id="invite-duplicate-1",
                invite_code=invite_code,
                account_id="acct-member-4",
                proof=proof,
                expires_at=expires_at,
            )
            session.commit()
        finally:
            session.close()

        response = client.post(
            f"/api/v1/auth/invitations/{invite_code}/accept",
            json={"verified_contact_proof": proof},
            headers={"x-pulse-identity-subject": "identity-subject-existing"},
        )

    assert response.status_code == 409


def test_ac_002_rejects_ambiguous_invitation_binding(monkeypatch, tmp_path) -> None:
    # feature_id: REQ-003/REQ-004; run_id: f0e810620e5f4c3fbe343dda1c73dcd8;
    # task_id: TASK-002; AC-002 verifies shared contact proof across pending
    # invitations is ambiguous and cannot activate an account.
    _reset_database(monkeypatch, tmp_path)
    app = create_app()
    invite_code = "ambiguous-binding-code"
    proof = "verified-contact-proof"
    expires_at = (datetime.now(tz=UTC) + timedelta(days=1)).isoformat()

    with TestClient(app) as client:
        session = get_session_factory()()
        try:
            _insert_member_account(session, account_id="acct-member-5")
            _insert_member_account(session, account_id="acct-member-6")
            _insert_invitation(
                session,
                invitation_id="invite-ambiguous-1",
                invite_code=invite_code,
                account_id="acct-member-5",
                proof=proof,
                expires_at=expires_at,
            )
            _insert_invitation(
                session,
                invitation_id="invite-ambiguous-2",
                invite_code="other-ambiguous-code",
                account_id="acct-member-6",
                proof=proof,
                expires_at=expires_at,
            )
            session.commit()
        finally:
            session.close()

        response = client.post(
            f"/api/v1/auth/invitations/{invite_code}/accept",
            json={"verified_contact_proof": proof},
            headers={"x-pulse-identity-subject": "identity-subject-new"},
        )

    assert response.status_code == 409
