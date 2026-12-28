# Pulse Fit Backend

FastAPI exposes the API from `api.main:app`. The preview liveness endpoint is `GET /api/health`, and OpenAPI is published at `/api/v1/openapi.json` with docs at `/api/v1/docs`.

## Run API

```bash
pip install -r requirements.txt
uvicorn api.main:app --host 0.0.0.0 --port 8000
```

## Run Worker

```bash
PYTHONPATH=. python -m worker.main
```

Set `WORKER_RUN_FOREVER=true` for a polling loop. The worker scaffold documents the transactional outbox and job envelope used for reconciliation, reporting, and notification work.

## Configuration

Settings come from environment variables only. Do not commit real values.

| Name | Purpose | Default |
|---|---|---|
| `DATABASE_URL` | PostgreSQL connection URL for future persistence. | unset |
| `IDENTITY_ADAPTER` | `synthetic` for preview or `unavailable` to test typed failures. | `synthetic` |
| `OIDC_ISSUER_URL` | Managed identity issuer URL. | `https://identity.invalid` |
| `OIDC_CLIENT_ID` | Backend OIDC client identifier. | `pulse-fit` |
| `OIDC_CALLBACK_PATH` | Backend callback route. | `/api/v1/session/callback` |
| `OIDC_TIMEOUT_SECONDS` | Adapter request timeout when a network provider is added. | `5` |
| `WORKER_POLL_INTERVAL_SECONDS` | Worker loop delay. | `30` |

Provider tokens, API keys, bearer tokens, and client secrets must stay in backend environment variables or a vault-backed runtime secret store. Frontend code must call same-origin `/api/...` routes only.

## Identity And Authorization

`POST /api/v1/session/sign-in` starts a backend-managed sign-in session through the configured identity adapter. `GET /api/v1/session` returns the current server-derived identity and role/branch grants from trusted gateway headers. Route handlers should use `require_user`, `require_role`, and `require_branch_access` from `api.auth` so ownership and branch rules remain on the backend.

## Operations

Structured logs record non-sensitive outcomes only. `/api/v1/metrics/worker` exposes placeholder worker lag and latency fields for preview until database-backed metrics are connected. Jobs that cannot be completed automatically should move to `needs_attention` rather than being retried forever.
