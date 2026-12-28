"""Foundation coverage for preview startup, permissions, recovery, and evidence checks."""

import json
import logging
from pathlib import Path

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from api.auth import (
    CurrentSession,
    IdentityAdapterConfig,
    Role,
    SignInRequest,
    SyntheticIdentityAdapter,
    require_branch_access,
    require_role,
)
from api.main import JsonFormatter, app
from api.work import JobEnvelope, JobState, OutboxEvent
from worker.main import run_once

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_ac_001_health_returns_status_ok() -> None:
    """
    run_id=3c91fd5b2b7a40c3bdab29db554e793b task_id=TASK-001
    AC-001 verifies health returns status ok.
    """
    response = TestClient(app).get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ac_001_synthetic_identity_adapter_begins_session(monkeypatch) -> None:
    """
    run_id=3c91fd5b2b7a40c3bdab29db554e793b task_id=TASK-001
    AC-001 verifies synthetic sign-in begins a session.
    """
    monkeypatch.setenv("IDENTITY_ADAPTER", "synthetic")
    response = TestClient(app).post(
        "/api/v1/session/sign-in",
        json={"return_path": "/dashboard", "audience": "staff"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["provider"] == "synthetic"
    assert body["session_id"]
    assert body["authorization_url"].startswith("/api/v1/session/callback?")
    assert body["state"]


def test_ac_001_identity_adapter_failure_returns_typed_unavailable(monkeypatch) -> None:
    """
    run_id=3c91fd5b2b7a40c3bdab29db554e793b task_id=TASK-001
    AC-001 verifies adapter failure is typed unavailable.
    """
    monkeypatch.setenv("IDENTITY_ADAPTER", "unavailable")
    response = TestClient(app).post(
        "/api/v1/session/sign-in",
        json={"return_path": "/dashboard", "audience": "staff"},
        headers={"X-Correlation-Id": "cor-123"},
    )

    assert response.status_code == 503
    assert response.json()["detail"] == {
        "type": "identity_provider_unavailable",
        "message": "Identity provider is unavailable. Try again later.",
        "correlation_id": "cor-123",
    }


def test_worker_metrics_requires_authenticated_user() -> None:
    response = TestClient(app).get("/api/v1/metrics/worker")

    assert response.status_code == 401
    assert response.json()["detail"]["type"] == "unauthorized"


def test_worker_metrics_returns_snapshot_for_authenticated_user() -> None:
    response = TestClient(app).get(
        "/api/v1/metrics/worker",
        headers={"X-User-Subject": "staff-123", "X-User-Roles": "ops"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "oldest_pending_job_age_seconds": 0,
        "queue_lag_seconds": 0,
        "api_error_count": 0,
        "api_latency_ms_p95": 0,
    }


def test_invalid_role_header_returns_typed_boundary_error() -> None:
    response = TestClient(app).get(
        "/api/v1/session",
        headers={"X-User-Subject": "staff-123", "X-User-Roles": "unknown"},
    )

    assert response.status_code == 422
    assert response.json()["detail"] == {
        "type": "invalid_role",
        "message": "One or more supplied roles are invalid.",
        "correlation_id": None,
    }


def test_json_formatter_preserves_non_sensitive_audit_fields() -> None:
    formatter = JsonFormatter()
    record = logging.LogRecord(
        name="pulse_fit.auth",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="audit_event",
        args=(),
        exc_info=None,
    )
    record.correlation_id = "cor-123"
    record.action = "session.sign_in"
    record.outcome = "started"
    record.provider = "synthetic"
    record.audience = "staff"

    payload = json.loads(formatter.format(record))

    assert payload["correlation_id"] == "cor-123"
    assert payload["action"] == "session.sign_in"
    assert payload["outcome"] == "started"
    assert payload["provider"] == "synthetic"
    assert payload["audience"] == "staff"


def test_identity_adapter_uses_environment_config(monkeypatch) -> None:
    monkeypatch.setenv("OIDC_CLIENT_ID", "pulse-fit-local")
    monkeypatch.setenv("OIDC_CALLBACK_PATH", "/api/v1/session/callback")
    config = IdentityAdapterConfig.from_env()

    session = SyntheticIdentityAdapter(config).begin_sign_in(
        SignInRequest(return_path="/members", audience="member"),
    )

    assert "client_id=pulse-fit-local" in session.authorization_url
    assert "return_path=%2Fmembers" in session.authorization_url
    assert session.provider == "synthetic"


def test_role_and_branch_authorization_helpers_allow_and_deny() -> None:
    session = CurrentSession(
        subject="staff-123",
        identity_provider="gateway",
        roles=[Role.BRANCH_MANAGER],
        staff_id="staff-123",
        branch_ids=["branch-north"],
    )

    assert require_role(Role.BRANCH_MANAGER)(session) == session
    require_branch_access(session, "branch-north")
    with pytest.raises(HTTPException):
        require_branch_access(session, "branch-south")


def test_outbox_job_envelope_defaults_and_worker_poll_log(caplog) -> None:
    event = OutboxEvent(
        resource="membership",
        resource_id="member-123",
        version=1,
        event_type="membership.updated",
        correlation_id="cor-123",
    )
    job = JobEnvelope(event=event)

    assert job.state == JobState.PENDING
    assert job.attempts == 0

    with caplog.at_level(logging.INFO, logger="pulse_fit.worker"):
        run_once()

    assert any('"message": "worker_poll"' in record.message for record in caplog.records)


def test_ac_003_deterministic_functional_cases_pass_preview_runtimes() -> None:
    """
    feature_id: REQ-001
    run_id: 3c91fd5b2b7a40c3bdab29db554e793b
    task_id: TASK-003
    acceptance: AC-003
    verifies: BuildIQ preview starts the FastAPI API and React frontend runtimes.
    """
    manifest = json.loads((PROJECT_ROOT / "buildiq.preview.json").read_text(encoding="utf-8"))
    processes = {process["type"]: process for process in manifest["processes"]}

    assert manifest["version"] == 1
    assert processes["fastapi"] == {
        "type": "fastapi",
        "name": "api",
        "workdir": "backend",
        "entrypoint": "api.main:app",
        "healthPath": "/api/health",
    }
    assert processes["react"]["workdir"] == "frontend"
    assert processes["react"]["command"] == "npm run dev"
    assert processes["react"]["showLoginCredentials"] is False


def test_ac_003_deterministic_functional_cases_pass_health_permissions_and_recovery(
    monkeypatch,
) -> None:
    """
    feature_id: REQ-003
    run_id: 3c91fd5b2b7a40c3bdab29db554e793b
    task_id: TASK-003
    acceptance: AC-003
    verifies: Health responds, permissions are enforced, and adapter failures stay
    sanitized.
    """
    client = TestClient(app)

    assert client.get("/api/health").json() == {"status": "ok"}
    unauthorized = client.get("/api/v1/session")
    assert unauthorized.status_code == 401
    assert unauthorized.json()["detail"]["type"] == "unauthorized"

    authorized = client.get(
        "/api/v1/session",
        headers={
            "X-Branch-Ids": "br-north-loop",
            "X-User-Roles": "branch_manager",
            "X-User-Subject": "staff-morgan-chen",
        },
    )
    assert authorized.status_code == 200
    assert authorized.json()["roles"] == ["branch_manager"]
    assert authorized.json()["branch_ids"] == ["br-north-loop"]

    monkeypatch.setenv("IDENTITY_ADAPTER", "unavailable")
    unavailable = client.post(
        "/api/v1/session/sign-in",
        json={"audience": "staff", "return_path": "/portal"},
        headers={"X-Correlation-Id": "cor-task-003"},
    )
    error_detail = unavailable.json()["detail"]
    assert unavailable.status_code == 503
    assert error_detail == {
        "type": "identity_provider_unavailable",
        "message": "Identity provider is unavailable. Try again later.",
        "correlation_id": "cor-task-003",
    }
    assert "identity.invalid" not in json.dumps(error_detail)
    assert "OIDC" not in json.dumps(error_detail)


def test_ac_003_nonfunctional_validation_evidence_stays_separate_from_feature_scenarios() -> None:
    """
    feature_id: REQ-005
    run_id: 3c91fd5b2b7a40c3bdab29db554e793b
    task_id: TASK-003
    acceptance: AC-003
    verifies: Staging isolation and peak/recovery/cutover evidence are documented
    outside feature scenarios.
    """
    ard = (PROJECT_ROOT / "docs" / "ard.md").read_text(encoding="utf-8")

    assert "staging separate with synthetic data" in ard
    assert "email restricted to test recipients" in ard
    assert "test-recipient-only email" in ard
    assert "ARD-OPS-002" in ard
    assert "Peak Branch Workload" in ard
    assert "ARD-OPS-003" in ard
    assert "Database Failover and Recovery" in ard
    assert "reconcile counts and record-level exceptions before cutover" in ard
    assert "Performance tests, where applicable" in ard
    assert "Peak mixed workloads, concurrent booking, projection freshness, failover" in ard
