# Restore Gating

Restored environments must set `RESTORE_MODE=true` before the API or worker starts.
In restore mode, the worker verifies database connectivity but does not dispatch live
provider actions. Provider URLs, credentials, bearer tokens and client secrets remain
backend-only environment variables and must not be copied into frontend source,
browser storage or Vite variables.

Operational telemetry uses request paths, status codes and correlation IDs. Audit
events for protected actions must be recorded separately by the business module that
owns the action, with protected inputs redacted before logging.
