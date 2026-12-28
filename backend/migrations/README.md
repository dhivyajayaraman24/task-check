# Migration Lifecycle

Pulse Fit uses PostgreSQL as the operational system of record. Migrations should be generated and rehearsed against a restored copy before pilot rollout, then applied through the release process with a recorded migration identifier.

## Lifecycle

1. Prepare schema changes in a transactional migration where PostgreSQL supports it.
2. Rehearse on a current restored backup and record duration, locks, and rollback notes.
3. Preserve stable legacy identifiers on imported active records so reconciliation can compare source and target records.
4. Apply forward-only production migrations during an approved change window.
5. Reconcile counts and key references after migration.

Historical records are not imported for the pilot. Legacy tools remain the source for historical lookup.

## Proposed Outbox Tables

Outbox events should include `event_id`, `resource`, `resource_id`, `version`, `event_type`, `correlation_id`, `occurred_at`, and payload metadata. Jobs should include retry state, lock ownership, next attempt time, and a `needs_attention` state for records that require operator action.
