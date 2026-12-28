from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app


def test_ac_001_preview_manifest_starts_both_processes_and_health_is_reachable() -> None:
    # run_id: f0e810620e5f4c3fbe343dda1c73dcd8; task_id: TASK-001;
    # AC-001 verifies manifest processes and GET /api/health returns 200
    # {"status":"ok"} with a correlation ID.
    workspace_path = Path(__file__).resolve().parents[2]
    manifest = json.loads((workspace_path / "buildiq.preview.json").read_text())

    assert manifest == {
        "version": 1,
        "showLoginCredentials": False,
        "processes": [
            {
                "type": "fastapi",
                "workdir": "backend",
                "entrypoint": "api.main:app",
                "healthPath": "/api/health",
            },
            {"type": "react", "workdir": "frontend"},
        ],
    }

    with TestClient(app) as client:
        response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert response.headers["x-correlation-id"]
