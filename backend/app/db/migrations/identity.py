from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.engine import Engine

from app.db.session import get_engine


def run_identity_migrations(engine: Engine | None = None) -> None:
    """Create the identity/account tables required for application context."""

    active_engine = engine or get_engine()
    statements = [
        """
        CREATE TABLE IF NOT EXISTS application_accounts (
            id TEXT PRIMARY KEY,
            identity_subject TEXT UNIQUE,
            account_type TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'inactive',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            CHECK (account_type IN ('member', 'staff')),
            CHECK (status IN ('active', 'inactive'))
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS member_profiles (
            account_id TEXT PRIMARY KEY,
            member_id TEXT NOT NULL UNIQUE,
            display_name TEXT NOT NULL,
            home_branch_id TEXT NOT NULL,
            FOREIGN KEY (account_id) REFERENCES application_accounts(id)
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS staff_profiles (
            account_id TEXT PRIMARY KEY,
            staff_id TEXT NOT NULL UNIQUE,
            display_name TEXT NOT NULL,
            role TEXT NOT NULL,
            mfa_verified INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (account_id) REFERENCES application_accounts(id)
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS staff_branch_assignments (
            account_id TEXT NOT NULL,
            branch_id TEXT NOT NULL,
            PRIMARY KEY (account_id, branch_id),
            FOREIGN KEY (account_id) REFERENCES application_accounts(id)
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS account_invitations (
            id TEXT PRIMARY KEY,
            token_hash TEXT NOT NULL UNIQUE,
            intended_account_type TEXT NOT NULL,
            intended_account_id TEXT NOT NULL,
            verified_contact_hash TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            expires_at TEXT NOT NULL,
            accepted_at TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            CHECK (intended_account_type IN ('member', 'staff')),
            CHECK (status IN ('pending', 'accepted', 'expired', 'revoked'))
        )
        """,
    ]

    with active_engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))
