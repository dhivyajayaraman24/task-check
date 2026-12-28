# Architecture Requirements Document (ARD)

## Document Metadata

- **Product/Application:** Gym Management Platform
- **Version:** 1.0

---

## 1. Architecture Summary

Deliver three React surfaces for the single-branch pilot: an installable Member Mobile App, an installable Front-Desk/Trainer App with browser-camera QR scanning, and a web Management Portal. A modular FastAPI API and a separate background worker run from the same codebase on a managed container platform. One managed PostgreSQL database is the system of record for gym operations and holds durable background work. The design is cloud-provider-neutral until cost, service availability, and data residency are reviewed.

The API makes all membership eligibility and authorization decisions. One managed identity provider handles sign-in and recovery, one hosted payment provider handles checkout and card data, and an email delivery service sends pilot notifications. The architecture supports multiple configured branches from the start, but only one serves live pilot members. Expansion depends on accepted core workflows and the agreed improvement in median peak-hour check-in time.

## 2. Architecture Drivers

- PRD-FR-001 — Maintain current membership terms and home-branch, selected-branches, and all-branches plans.
- PRD-FR-002 and PRD-NFR-003 — Apply member-initiated renewals once, only after confirmed hosted payment, without handling card data or scheduling charges.
- PRD-FR-003 and PRD-NFR-001 — Provide fast, online QR check-in and an eligible staff-assisted fallback; validate results against the pre-launch baseline.
- PRD-FR-004 — Use plan-based branch eligibility for class booking and prevent overbooking even when requests arrive concurrently.
- PRD-FR-005 — Send payment receipts, expiry reminders, and booking and cancellation confirmations by email.
- PRD-FR-006 and PRD-NFR-002 — Give central management cross-branch oversight and enforce local staff role and branch scope on the server.
- PRD-FR-007 — Migrate active member records and current terms only, preserving branch entitlements.
- CON-001 through CON-005 — Pilot all three surfaces at one branch, keep eligibility verification online, and resolve device, delivery, and compliance obligations before the relevant release gates.

## 3. Architecture Principles

1. Keep eligibility, authorization, and business rules server-side so all clients use the same authoritative rules.
2. Keep business changes atomic and background work durable. Add infrastructure only where it solves a demonstrated problem.
3. Reuse established repository and platform patterns where appropriate.
4. Keep presentation, orchestration, domain, integration, and persistence concerns separated.

## 4. System Context

### 4.1 Actors

- **Member** — Views their membership, starts hosted renewal checkout, books or cancels classes, and presents a check-in QR code.
- **Front-desk staff** — Scans QR codes or looks up members and checks them in at an assigned branch. Uses the existing branch downtime procedure when digital verification is unavailable.
- **Branch manager** — Uses the portal for authorized actions and records at assigned branches.
- **Central management** — Oversees and manages operations across branches, subject to action permissions.
- **Technical support contact** — Responds to platform alerts and coordinates recovery; the branch lead handles front-desk downtime procedures.

### 4.2 External Systems

| ID | System | Purpose | Interface | Owner |
|---|---|---|---|---|
| EXT-001 | Managed identity provider | Sign-in, recovery, verified-contact invitations, and staff MFA | Federated sign-in using OpenID Connect (assumption); provider administration API | Identity provider operates the service; gym administrator manages policies and invitations (assumption; selection TBD, ARC-OQ-002) |
| EXT-002 | Single hosted payment provider | Checkout, authenticated payment events, and payment status for reconciliation | Hosted HTTPS redirect, webhook events, and provider status API | Provider operates checkout; central management owns the merchant relationship (selection TBD, ARC-OQ-003) |
| EXT-003 | Email delivery service | Sends receipts, expiry reminders, and booking and cancellation confirmations | Provider HTTPS API (assumption) | Email provider operates delivery; gym operations owns sender identity and policies (selection TBD, ARC-OQ-006) |
| EXT-004 | Existing member records source | Supplies active member records and current membership terms for cutover | Protected file exchange (assumption; format TBD, ARC-OQ-005) | Gym operations lead |
| EXT-005 | Managed cloud monitoring | Collects operational telemetry and routes alerts | Cloud telemetry and notifications | Cloud provider operates the service; designated technical support contact responds (TBD, ARC-OQ-009) |

## 5. Technology Stack

| Layer | Technology | Version/Constraint | Rationale |
|---|---|---|---|
| Frontend | React | Use the repository-supported React stack. Member and front-desk apps are installable web apps; the front desk uses the browser camera over HTTPS. | Standard frontend stack for generated applications; no app-store distribution is required for the pilot. |
| Backend | FastAPI | Use the repository-supported FastAPI stack. Deploy the API and worker separately from the same codebase. | Standard backend stack for generated applications; keeps domain rules and integration adapters together. |
| Data | Managed PostgreSQL | One database per cloud environment for core workflows and durable work; supported major version TBD (ARC-OQ-001). | Transactions and constraints protect renewal, capacity, and work-item consistency. |
| Hosting | Managed public-cloud containers and managed database | Provider and region TBD (ARC-OQ-001); cloud staging and production are separate. | Managed services limit operational overhead without splitting the core workflows into networked services. |

## 6. Logical Architecture

### 6.1 Components

All repository areas are TBD; the technical lead maps these boundaries to the repository in ARC-OQ-010.

#### COMP-001 — Member Mobile App

- **Responsibility:** Present membership, checkout, classes, bookings, and a short-lived check-in QR code.
- **Inputs:** Member actions, sign-in result, and API responses.
- **Outputs:** Authenticated API requests, checkout navigation, and a QR code for visual presentation.
- **Dependencies:** COMP-004, EXT-001, EXT-002.
- **Repository Area:** `TBD` (ARC-OQ-010).

#### COMP-002 — Front-Desk/Trainer App

- **Responsibility:** Scan QR codes in the browser, support manual lookup, and clearly distinguish eligible, ineligible, and verification-unavailable outcomes. No trainer workflows in the pilot.
- **Inputs:** Camera scans, staff actions, API results, and the selected branch context.
- **Outputs:** Lookup and check-in requests and staff-facing results. Never records provisional offline attendance.
- **Dependencies:** COMP-004, EXT-001, supported camera-capable browsers.
- **Repository Area:** `TBD` (ARC-OQ-010).

#### COMP-003 — Management Portal

- **Responsibility:** Maintain membership and class records and support central or branch-scoped operations and authorized staff administration. Exact role actions and views are TBD (ARC-OQ-007).
- **Inputs:** Staff actions, sign-in result, and API responses.
- **Outputs:** Authorized management requests and branch-scoped or cross-branch views.
- **Dependencies:** COMP-004, EXT-001.
- **Repository Area:** `TBD` (ARC-OQ-010).

#### COMP-004 — Modular FastAPI API

- **Responsibility:** Enforce access policies; own the membership, booking, attendance, renewal, and management workflows; accept authenticated payment events.
- **Inputs:** Authenticated client requests and provider events.
- **Outputs:** Domain results, audit records, committed state changes, and durable work items.
- **Dependencies:** COMP-006, EXT-001, EXT-002.
- **Repository Area:** `TBD` (ARC-OQ-010).

#### COMP-005 — Background Worker

- **Responsibility:** Process PostgreSQL work items, schedule due reminders, reconcile pending payments, and send email. Reuse the API's domain logic for payment application.
- **Inputs:** Due work, pending renewals, current term data, and provider responses.
- **Outputs:** Delivery status, retries, escalations for exhausted work, and reconciled payments and membership terms.
- **Dependencies:** COMP-006, EXT-002, EXT-003.
- **Repository Area:** `TBD` (ARC-OQ-010).

#### COMP-006 — Managed PostgreSQL and Persistence Layer

- **Responsibility:** Store authoritative operational records, app identity mappings, audit events, and durable work; enforce data integrity and support managed point-in-time recovery.
- **Inputs:** Authorized API, worker, and controlled import transactions.
- **Outputs:** Committed records, due work, and recovery points.
- **Dependencies:** Managed cloud database service and managed secrets.
- **Repository Area:** `TBD` (ARC-OQ-010).

#### COMP-007 — Controlled Migration Utility

- **Responsibility:** Validate, rehearse, and run the active-record import and produce reconciliation results.
- **Inputs:** Approved source extract and member, plan, branch, and term mappings.
- **Outputs:** Imported records and a report of accepted, rejected, duplicate, and unmatched rows.
- **Dependencies:** EXT-004, COMP-006, approved cutover plan (ARC-OQ-005).
- **Repository Area:** `TBD` (ARC-OQ-010).

### 6.2 Data Flow

1. **Sign-in and onboarding:** The identity provider authenticates invited users. The API maps the authenticated identity to the preassigned member record or staff account and checks current role and branch assignments. Email alone is not proof that an identity can claim an imported record.
2. **Check-in:** The Member Mobile App refreshes an opaque short-lived QR code. The Front-Desk/Trainer App submits the scanned code or a manual member selection to the API. The API verifies staff branch scope, the QR code if present, and current membership eligibility before writing attendance. A verification outage stops the digital flow; no cached or provisional check-in is accepted.
3. **Renewal:** The API creates a pending renewal and obtains a hosted checkout URL. The browser return is not proof of payment. An authenticated webhook or the worker's authenticated status check feeds the same confirmation routine. One database transaction applies a confirmed payment once, updates the term, and records receipt work.
4. **Booking:** The API checks current eligibility. It serializes capacity-affecting changes for the same session in PostgreSQL, including concurrent requests for the last spot. Booking or cancellation and its email work commit together. Cancellation releases the spot.
5. **Operations and migration:** The portal reads and modifies records via scoped API operations. Before cutover, the migration utility validates the active extract and reconciles imported terms and entitlements. Send account invitations only after links and contact verification have been approved.

## 7. Architecture Decisions

### ARD-DEC-001 — React Installable Web Apps and Web Portal

- **Status:** Accepted
- **Related Requirements:** PRD-FR-001, PRD-FR-003, PRD-FR-004, PRD-FR-006

**Decision**

Use React for all surfaces. Deliver the member and front-desk apps as installable web apps and use the staff device's browser camera for QR scanning. Keep eligibility and attendance online-only.

**Rationale**

The pilot can distribute both apps without app stores while preserving the required member and desk workflows.

**Consequences**

- Validate installation, camera permissions, scanning, hosted checkout return, and manual lookup on the approved device matrix.
- Service workers may cache static app assets, not protected API data or pending check-ins.

**Alternatives Considered**

- App-store delivery for one or both apps — not selected for the pilot.

### ARD-DEC-002 — Managed Modular Backend and Transactional Work

- **Status:** Accepted
- **Related Requirements:** PRD-FR-002, PRD-FR-004, PRD-FR-005, PRD-NFR-001

**Decision**

Run a modular FastAPI API and a separate worker on managed containers. Use one managed PostgreSQL database per environment; persist transaction-triggered work in the transaction that changes business state. The worker claims work with recoverable leases, retries transient failures, and exposes exhausted work for review.

**Rationale**

A shared transaction protects business invariants and prevents committed email work from being lost on process restart, without requiring a second queue service.

**Consequences**

- Worker execution can repeat; business effects are idempotent. Use stable delivery keys where the email provider supports them; do not promise exactly-once email delivery after ambiguous provider responses.
- Bound worker concurrency and database connections so background work does not crowd out check-in traffic.

**Alternatives Considered**

- Separate domain services or a separate managed queue — not selected; they add distributed coordination for pilot workflows that share data and transactions.

### ARD-DEC-003 — Managed Identity and Invitation-Based Access

- **Status:** Accepted
- **Related Requirements:** PRD-FR-001, PRD-FR-006, PRD-FR-007, PRD-NFR-002

**Decision**

Use one managed identity provider for member and staff accounts, separate sign-in policies, and mandatory staff MFA. Invite members through verified contact addresses and link identities to imported member records. Authorized administrators invite staff and assign branches; application permissions reside in PostgreSQL.

**Rationale**

Managed sign-in and recovery reduce credential-handling responsibility. Application-owned assignments keep identity proof separate from business authorization.

**Consequences**

- Unverified or ambiguous member links require review before invitation. Provider recovery must not bypass the approved app-account linkage.
- Staff reassignment or revocation is enforced using current app permissions, not solely from an existing token.

**Alternatives Considered**

- Self-registration with staff approval, split identity providers, or app-managed credentials — not selected for the pilot.

### ARD-DEC-004 — Hosted Payment Confirmation and Reconciliation

- **Status:** Accepted
- **Related Requirements:** PRD-FR-002, PRD-FR-005, PRD-NFR-003

**Decision**

Use one hosted checkout provider for all branches. Authenticate webhooks and use scheduled provider status checks to reconcile pending payments. Route both through the same transactional, idempotent confirmation workflow.

**Rationale**

A delayed or missing webhook need not leave a paid renewal pending indefinitely. A repeated event or race between reconciliation and event delivery must not extend a term twice.

**Consequences**

- Verify provider account, checkout/payment references, payment state, amount, and currency against the pending renewal before application. Mismatches go to review without updating the term.
- Provider must support authenticated events and status lookup. Reconciliation reads payment status; it never initiates a charge.

**Alternatives Considered**

- Webhooks with only manual reconciliation, or polling without webhook delivery — not selected.

### ARD-DEC-005 — Short-Lived Online QR Verification

- **Status:** Accepted
- **Related Requirements:** PRD-FR-003, PRD-NFR-001, PRD-NFR-002

**Decision**

Display a refreshed, short-lived opaque QR code without personal details. The server verifies it at each scan. QR and manual entry use the same current eligibility rules; no digital bypass or offline verification.

**Rationale**

Short-lived codes limit exposure compared with fixed identifiers, while current server-side eligibility prevents stale access decisions.

**Consequences**

- Code lifetime, refresh behavior, and treatment of repeated scans are TBD (ARC-OQ-008). A short lifetime alone does not guarantee that a code cannot be replayed during its validity window.
- Where a scan or response fails, the staff app distinguishes a failed verification from an unavailable verification and does not claim attendance was recorded without confirmation.

**Alternatives Considered**

- Fixed QR codes or member-requested single-use codes — not selected.

### ARD-DEC-006 — Provider-Neutral Environments and Recovery

- **Status:** Accepted
- **Related Requirements:** PRD-FR-003, PRD-FR-007, PRD-NFR-001, PRD-NFR-002, PRD-NFR-003

**Decision**

Use local development and separate cloud staging and production. Staging uses synthetic data and test provider accounts. Use managed PostgreSQL point-in-time recovery and rehearse an isolated restore. Route managed monitoring alerts to a designated technical support contact.

**Rationale**

Isolation supports realistic integration tests without live data or charges. Managed recovery avoids self-operating backup infrastructure; provider neutrality leaves room for cost and residency review.

**Consequences**

- Agree recovery point and recovery time objectives before the pilot; no automatic failover commitment is assumed.
- Select cloud provider, region, and service capabilities before provisioning production.

**Alternatives Considered**

- Production-only cloud testing, selection of a cloud before residency review, and snapshot-only recovery — not selected.

### ARD-DEC-007 — Dedicated Audit and Category-Level Retention

- **Status:** Accepted
- **Related Requirements:** PRD-FR-002, PRD-FR-003, PRD-FR-006, PRD-NFR-002, PRD-NFR-003

**Decision**

Keep the agreed security and operational audit events separate from diagnostic logs. Configure retention independently for member records, payment references, audit events, and diagnostic logs. Approve periods before any live member data is used.

**Rationale**

Audit evidence needs controlled access and a clear lifecycle; diagnostic telemetry and operational data have different purposes and exposure.

**Consequences**

- Retention review must include backup expiry and what happens to protected data restored from backups (ARC-OQ-009).
- Record event metadata without embedding lookup terms, credentials, full provider payloads, or card data.

**Alternatives Considered**

- Diagnostic logs as the only audit record, or one retention period for every category — not selected.

## 8. API and Integration Architecture

Paths and topic names are proposed contract names (assumption). Publish the client REST contract in OpenAPI under `/api/v1`. Use consistent machine-readable errors and correlation IDs. External provider schemas are TBD (ARC-OQ-002, ARC-OQ-003, ARC-OQ-006).

### ARD-API-001 — Identity and Account Provisioning

- **Type:** REST
- **Operation/Topic:** `/api/v1/me`, `/api/v1/admin/invitations`, and managed identity sign-in and recovery endpoints
- **Provider:** COMP-004 and EXT-001, each for its own endpoints
- **Consumers:** COMP-001, COMP-002, COMP-003
- **Authentication:** Managed identity session; staff MFA and action authorization for staff provisioning. Invitation acceptance uses provider proof and a binding to the intended account.
- **Versioning:** App `/api/v1`; provider-managed identity contract.

**Request/Input Contract**

App identity proof; authorized provisioning submits the intended member or staff record, approved contact, and staff role and branch assignments where applicable.

**Response/Output Contract**

Current app identity and authorized role or member context, or invitation state. Browser surfaces do not receive provider administrative credentials.

**Error Handling**

Reject expired invitations, invalid proof, duplicate or ambiguous bindings, and unauthorized assignments. Staff resolve ambiguous member mappings; retry must not create a second account binding.

### ARD-API-002 — Membership and Renewal Checkout

- **Type:** REST
- **Operation/Topic:** `GET /api/v1/me/membership`, `POST /api/v1/renewals`, `GET /api/v1/renewals/{id}`
- **Provider:** COMP-004; EXT-002 serves hosted checkout and accepts server-to-server checkout requests.
- **Consumers:** COMP-001; COMP-004 consumes provider checkout creation.
- **Authentication:** Member session and ownership check; provider credentials stay server-side.
- **Versioning:** App `/api/v1`; pin provider API version where supported.

**Request/Input Contract**

Member initiates a renewal using an operation key for retries. The server resolves the applicable price, currency, and terms under approved business rules; the client does not supply authoritative pricing.

**Response/Output Contract**

Current membership, renewal reference, hosted checkout URL if applicable, or renewal status. Pending is distinct from confirmed.

**Error Handling**

Retry an interrupted initiation using the same operation key; do not create duplicate checkout work for that operation. Declined, abandoned, or unconfirmed payment leaves the term unchanged. Never accept card data.

### ARD-API-003 — Payment Events and Status Reconciliation

- **Type:** Event for provider confirmation; REST for provider status lookup
- **Operation/Topic:** `POST /api/v1/integrations/payments/events`; provider payment status operation TBD (ARC-OQ-003)
- **Provider:** COMP-004 receives events; EXT-002 provides status.
- **Consumers:** EXT-002 delivers events; COMP-005 queries status.
- **Authentication:** Provider-authenticated webhooks, with signature and freshness checks where supported; scoped server credentials for status queries.
- **Versioning:** App `/api/v1`; supported provider event and API versions pinned where available.

**Request/Input Contract**

Provider event or authenticated status response with provider reference, payment state, merchant account, amount, and currency. Match these to the stored renewal intent before applying payment.

**Response/Output Contract**

Acknowledge valid events after the relevant processing result is durable. A matching paid confirmation commits the renewal, term update, and receipt work once.

**Error Handling**

Reject unauthenticated events. Repeated events and overlapping status polls must not repeat a business effect. Retry transient failures; surface mismatches or unresolved payments for review. Keep the member status pending while confirmation is unresolved.

### ARD-API-004 — QR, Manual Lookup, and Attendance

- **Type:** REST
- **Operation/Topic:** `GET /api/v1/me/check-in-code`, `POST /api/v1/check-ins`, `POST /api/v1/check-in/member-lookup`
- **Provider:** COMP-004
- **Consumers:** COMP-001 obtains its own code; COMP-002 looks up members and submits check-ins.
- **Authentication:** Member session for code issuance; staff session, MFA, authorized branch, and action permission for lookup and attendance.
- **Versioning:** `/api/v1`; opaque code format is controlled by the server.

**Request/Input Contract**

Submit branch context and either the scanned code or an approved lookup selection for the check-in action. Lookup requires branch context and approved search input. No personal details are embedded in QR codes.

**Response/Output Contract**

Return a code and expiry for issuance, minimum approved member details for lookup, and recorded attendance or an eligibility outcome for check-in. Clients distinguish verification unavailable from ineligible.

**Error Handling**

Reject invalid or expired codes and unauthorized branch requests without recording successful attendance. Use a request operation key for transport retries so a lost response does not cause a second write for the same operation (assumption); the business rule for separate repeated scans is TBD (ARC-OQ-008).

### ARD-API-005 — Class Sessions and Bookings

- **Type:** REST
- **Operation/Topic:** `GET /api/v1/classes`, `POST /api/v1/bookings`, `DELETE /api/v1/bookings/{id}`, and `/api/v1/admin/classes`
- **Provider:** COMP-004
- **Consumers:** COMP-001 and COMP-003
- **Authentication:** Member identity and booking ownership; authorized staff role and branch for session management.
- **Versioning:** `/api/v1`.

**Request/Input Contract**

Member requests a session or an owned booking. Authorized management provides branch, schedule, and capacity for a class session. Booking and cancellation policy details are TBD (ARC-OQ-006).

**Response/Output Contract**

Class availability, confirmed booking, or cancellation result. The commit is authoritative, not the capacity shown in a previously loaded class listing.

**Error Handling**

Return explicit outcomes for full or ineligible requests. Prevent duplicate active bookings for the same member and session (assumption). Retry a completed cancellation without releasing a second spot or creating a second cancellation notification.

### ARD-API-006 — Branch Operations and Plans

- **Type:** REST
- **Operation/Topic:** `/api/v1/admin/branches`, `/api/v1/admin/members`, `/api/v1/admin/plans`, and branch-scoped operational views
- **Provider:** COMP-004
- **Consumers:** COMP-003
- **Authentication:** Staff session with MFA and server-side role, action, and branch checks.
- **Versioning:** `/api/v1`; final views and allowed fields TBD (ARC-OQ-007).

**Request/Input Contract**

Branch filters and action-specific fields for approved records, such as current terms and plan access mode and branch associations.

**Response/Output Contract**

Authorized records and action outcomes. Central management can view records across branches without switching accounts; local staff receive only records and actions within their assignments.

**Error Handling**

Reject out-of-scope requests without revealing protected records or changing them. Validate plan and branch references before committing changes and audit the configured actions.

### ARD-API-007 — Durable Jobs and Email Delivery

- **Type:** Queue for persisted work; REST for email dispatch (assumption)
- **Operation/Topic:** PostgreSQL work types `payment-receipt`, `expiry-reminder`, `booking-confirmation`, `booking-cancellation`, and `payment-reconciliation`; provider send operation TBD (ARC-OQ-006)
- **Provider:** COMP-006 stores work; COMP-005 dispatches; EXT-003 provides email delivery.
- **Consumers:** COMP-005 claims work; members receive the resulting email.
- **Authentication:** Restricted database role for worker claims and updates; scoped server credentials for email dispatch.
- **Versioning:** Explicit work payload version; provider contract TBD (ARC-OQ-006).

**Request/Input Contract**

Work type, business reference, due time, and deduplication key. Resolve required template fields and recipient contact from approved records at dispatch; verify that expiry reminders are still due.

**Response/Output Contract**

Persisted work outcome, attempt state, and provider message reference when available. Provider acceptance is distinct from inbox delivery.

**Error Handling**

Recover expired claims and retry transient errors with bounded backoff. Surface terminal failures to support; use a stable send key where the provider supports it. Email errors never undo a committed booking, cancellation, or paid renewal.

### ARD-API-008 — Active Member Import

- **Type:** File
- **Operation/Topic:** Protected active-member and current-term extract (transfer and format TBD, ARC-OQ-005)
- **Provider:** EXT-004
- **Consumers:** COMP-007
- **Authentication:** Authorized operators and restricted storage or transfer access.
- **Versioning:** Approved mapping and extract schema recorded for each rehearsal and cutover.

**Request/Input Contract**

Source references, active member records, current term dates, and data needed to determine the plan and branch eligibility. No historical payments, bookings, or attendance.

**Response/Output Contract**

Imported identifiers, reconciliation counts, and a protected exception report. Dry run produces findings without altering live records.

**Error Handling**

Reject or quarantine invalid and ambiguous rows without silently granting access. Use stable source identifiers to prevent duplicate imports on replay. Resolve discrepancies before releasing invitations or opening the pilot.

## 9. Data Architecture

Classifications below are proposed (assumption), subject to the compliance and retention review in ARC-OQ-009. Operational data uses PostgreSQL; identity credentials and full card data stay with their respective providers.

### DATA-001 — Member, Membership Term, Plan, and Branch

- **Purpose:** Store current membership, home branch, plan access mode, and selected-branch associations where applicable.
- **System of Record:** PostgreSQL after cutover.
- **Classification:** Confidential.
- **Retention:** Member-record policy configured separately; exact period and deletion rules TBD (ARC-OQ-009).
- **Key Relationships:** Member to current terms and home branch; term to plan; selected-branches plan to allowed branches.

### DATA-002 — Identities and Staff Assignments

- **Purpose:** Link authenticated identities to the intended member or staff record, and store staff roles and branch assignments.
- **System of Record:** EXT-001 for credentials and authentication factors; PostgreSQL for app bindings and permissions.
- **Classification:** Restricted.
- **Retention:** Account and invitation lifecycle TBD (ARC-OQ-002, ARC-OQ-009).
- **Key Relationships:** Stable identity-provider subject to member or staff record; staff to roles and authorized branches.

### DATA-003 — Check-In Codes and Attendance

- **Purpose:** Verify ephemeral QR codes online and record successful branch attendance.
- **System of Record:** PostgreSQL for attendance; server-issued QR state is temporary (storage and lifecycle TBD, ARC-OQ-008).
- **Classification:** Confidential attendance; Restricted live QR tokens.
- **Retention:** Codes expire under the approved short-lived policy; duration and attendance retention TBD (ARC-OQ-008, ARC-OQ-009).
- **Key Relationships:** Code to member; attendance to member, branch, staff actor, and check-in method.

### DATA-004 — Class Sessions and Bookings

- **Purpose:** Track published sessions, capacity, and member booking state.
- **System of Record:** PostgreSQL.
- **Classification:** Confidential for booking records; Internal for session configuration.
- **Retention:** Session and booking policies TBD (ARC-OQ-009).
- **Key Relationships:** Session to branch; booking to member and session. All capacity-affecting writes use the same session transaction boundary.

### DATA-005 — Renewal and Payment References

- **Purpose:** Record renewal intent, expected amount and currency, provider references and confirmed application state.
- **System of Record:** PostgreSQL for renewal and entitlement changes; EXT-002 for provider transaction status and card processing.
- **Classification:** Restricted.
- **Retention:** Separate payment-reference policy, exact period TBD (ARC-OQ-009).
- **Key Relationships:** Renewal to member and term; provider payment reference to at most one applied renewal. No full card numbers or security codes.

### DATA-006 — Audit and Diagnostic Evidence

- **Purpose:** Track accountable staff and system actions separately from operational troubleshooting telemetry.
- **System of Record:** Restricted PostgreSQL audit store; EXT-005 for diagnostic telemetry.
- **Classification:** Restricted audit records; Internal diagnostic telemetry after redaction.
- **Retention:** Separate configured audit and diagnostic retention policies, exact periods TBD (ARC-OQ-009).
- **Key Relationships:** Audit event to actor or system, branch where applicable, timestamp, action, and outcome. Diagnostics use correlation identifiers, not raw member data.

### DATA-007 — Work Items and Delivery State

- **Purpose:** Recover due work across process restarts and track retries, provider references, and unresolved failures.
- **System of Record:** PostgreSQL for execution records; EXT-003 for provider-side email status.
- **Classification:** Confidential; minimize payloads to references and execution metadata.
- **Retention:** Work completion and failure record policy TBD (ARC-OQ-009).
- **Key Relationships:** Work item to a payment, term, booking, or scheduled reconciliation run and its stable deduplication key.

### Data Migration

- **Required:** Yes.
- **Approach:** Map active members and current terms to canonical member, plan, and branch records. Rehearse with synthetic fixtures in cloud staging; handle live source files only through an approved restricted cutover process after retention and access controls are approved. Reconcile eligible counts, review unmatched or duplicate records, and sample term dates and branch eligibility. Freeze the source or capture a final delta under the approved procedure, then reconcile again before inviting members. Do not import inactive-only records or historic payments, attendance, or bookings. Source format, mapping rules, and cutover method are TBD (ARC-OQ-005).

## 10. Security Architecture

### ARD-SEC-001 — Identity and Branch-Scoped Authorization

- **Related Requirements:** PRD-FR-001, PRD-FR-003, PRD-FR-006, PRD-NFR-002

The implementation must:

- Require managed sign-in, mandatory staff MFA, verified-contact invitations, and explicit app-account binding.
- Enforce member ownership and staff role, action, and branch scope on every protected operation. Allow visitor verification only through the assigned-branch lookup and check-in workflow, with the minimum approved member details.

The implementation must not:

- Use client-controlled roles or a branch filter as authorization. Visitor eligibility does not grant access to the visitor's home-branch management records.

### ARD-SEC-002 — Provider Payment Boundary

- **Related Requirements:** PRD-FR-002, PRD-NFR-003

The implementation must:

- Use hosted checkout and validate authenticated payment evidence against the server-side renewal intent before updating a term. Keep provider credentials server-side.

The implementation must not:

- Receive, store, or log full card numbers or card security codes, trust the browser return as proof of payment, or initiate scheduled charges.

### ARD-SEC-003 — Online Check-In and QR Data Minimization

- **Related Requirements:** PRD-FR-003, PRD-NFR-002

The implementation must:

- Use short-lived opaque QR codes and verify current plan, term, and branch access server-side. Require the same eligibility decision for QR and manual check-ins.

The implementation must not:

- Embed personal details in the QR code, log raw codes, cache eligibility for offline access, or queue provisional attendance.

### ARD-SEC-004 — Audit, Retention, and Compliance Review

- **Related Requirements:** PRD-FR-003, PRD-FR-006, PRD-FR-007, PRD-NFR-002, PRD-NFR-003

The implementation must:

- Record staff and branch permission changes, membership and plan changes, visitor lookups, check-in actions, and payment reconciliation actions with actor or system, applicable branch, timestamp, and outcome. Restrict audit access and prevent normal application roles from editing audit history.
- Approve category-specific retention and verify applicable privacy, payment, accessibility, retention, and data residency obligations before the corresponding live-data and release gates (ARC-OQ-009). No jurisdiction or specific compliance standard is assumed.

The implementation must not:

- Put raw visitor search terms, passwords, recovery secrets, session tokens, raw QR codes, or card details in audit events or diagnostic logs.

### Security Controls

- **Authentication:** Managed identity with separate member and staff policies; validate provider session or token and required staff MFA context server-side. Provider, session mechanism, recovery, and link-verification procedures TBD (ARC-OQ-002).
- **Authorization:** Deny by default; enforce action, ownership, and branch scope in API and data-access operations. Restrict database and provider permissions by runtime and environment.
- **Secrets Management:** Use cloud-managed secrets for database, identity, payment, and email credentials. Restrict access to the runtime identities that need them; document rotation and revocation before production (ARC-OQ-001, ARC-OQ-010).
- **Encryption:** Require HTTPS/TLS for client and provider traffic and encrypted database connections; use managed encryption at rest for database, backups, protected import storage, and diagnostic stores. Key policy TBD (ARC-OQ-001, ARC-OQ-009).
- **Audit Logging:** Separate restricted audit storage under ARD-SEC-004 with category-specific retention; restrict access and retention administration.
- **Dependency/CVE Scanning:** Enforced by BuildIQ's build checks
- **SBOM:** Not in scope for now

## 11. Reliability, Performance, and Scalability

### ARD-OPS-001 — Peak-Hour Check-In Performance

- **Target:** Pilot median peak-hour check-in time meets the approved KPI-001 improvement versus the same branch's comparable pre-launch periods. Numeric target, timing boundaries, and workload profile TBD (ARC-OQ-008); agree the target after capturing the baseline and before starting the pilot.
- **Validation Method:** Use the same timing method for baseline and pilot, include staff-assisted check-ins, and predefine treatment of queueing, failed attempts, and downtime. Collect API timing separately to diagnose backend delay; it is not a substitute for the end-to-end measure. Exercise the approved peak workload with concurrent booking and background work.

### ARD-OPS-002 — Recovery

- **Target:** Restore to a point within the approved recovery point objective and return the required workflows within the approved recovery time objective. Both values are TBD before the pilot (ARC-OQ-009).
- **Validation Method:** Run an isolated managed point-in-time restore before live operations, measure data loss and elapsed recovery time, and verify membership, booking, attendance, and pending payment state. Prevent restored workers or configurations from issuing live emails or provider actions during the rehearsal.

### ARD-OPS-003 — Renewal and Booking Integrity

- **Target:** A confirmed provider payment updates a term no more than once; unconfirmed payments cause no term updates; bookings never exceed session capacity; verification outages never create successful digital check-ins.
- **Validation Method:** Run duplicate and overlapping webhook/poll scenarios, invalid and pending payment scenarios, parallel requests for the last class spot, and disconnected desk scenarios. Verify resulting records and user-facing status, not just HTTP responses.

### ARD-OPS-004 — Durable Work and Operational Escalation

- **Target:** Committed jobs survive worker restarts, recover expired claims, and reach completion or a visible terminal failure. Maximum pending payment age, job age, and failure alert thresholds are TBD (ARC-OQ-003, ARC-OQ-009).
- **Validation Method:** Restart workers before and after job claims, simulate provider timeouts and recovery, and verify work resumes or escalates. Trigger each managed alert in staging and verify routing to the designated support contact.

## 12. Observability

- **Logging:** Structured API and worker logs with environment, operation, correlation ID, outcome, and duration. Keep dedicated audit events separate as specified in ARD-SEC-004.
- **Metrics:** Check-in latency and outcomes by scan or manual flow, verification unavailability, API and database saturation, pending payment age, job age and retry count, and email errors. Keep business ineligibility distinct from technical failures.
- **Tracing:** Propagate correlation across API, worker, and provider adapters where supported; correlate asynchronous work by opaque internal references without recording payloads.
- **Alerting:** Managed monitoring alerts for check-in failures, delayed payment confirmations, and stalled background jobs go to the designated technical support contact. The branch lead handles the front-desk downtime procedure. Thresholds, coverage, and escalation details are TBD (ARC-OQ-009).
- **Sensitive Data Restrictions:** Exclude personal details, raw lookup input, credentials, tokens, QR payloads, full provider payloads, and card details from telemetry. Apply diagnostic retention separately from audit retention.

## 13. Deployment Architecture

- **Environments:** Local development; separate cloud staging and production with independent databases, secrets, provider accounts or test credentials, and access boundaries. Staging uses synthetic data and test provider accounts.
- **Deployment Model:** HTTPS delivery for all React surfaces; separately running managed containers for the FastAPI API and worker. PostgreSQL is reachable only through authorized application and operator paths. The payment webhook is an externally reachable authenticated integration endpoint. Configure multiple branches to validate isolation; activate one for live pilot service.
- **Configuration Management:** Keep non-secret settings environment-specific; store integration and database secrets in managed secret storage. Configure provider endpoints, reminder timing, alert routing, and approved retention separately per environment. Provider, region, and repository mapping are TBD (ARC-OQ-001, ARC-OQ-010).
- **Rollback:** Not in scope for now
- **Infrastructure as Code:** Not in scope for now

## 14. Testing Architecture

Required test levels:

- **Unit tests:** Shared membership eligibility for all access modes, role and ownership decisions, payment transitions, and work-item state transitions.
- **Integration tests:** PostgreSQL constraints and transaction behavior, concurrent last-seat bookings, repeat payment processing, audit writes, and worker recovery after restart.
- **Contract tests:** React consumers against the versioned API; identity, hosted checkout, authenticated webhook, provider status lookup, and email interfaces against provider test accounts or fixtures.
- **End-to-end tests:** Invite and sign in a member, renew via hosted checkout, book and cancel a class, scan and use manual fallback, observe emails, and verify management operations across configured branches. Exercise camera permission and connectivity outcomes on approved devices. Rehearse active-only import and reconciliation.
- **Security tests:** Verify MFA and account binding; assert protected reads and writes are denied outside the assigned scope; verify least-detail visitor lookup, QR expiry, authenticated payment evidence, and absence of card data in platform requests, storage, and logs.
- **Performance tests, where applicable:** Validate check-in under agreed peak demand and concurrent background work. Use the pre-launch and pilot timing study for KPI-001, and rehearse isolated point-in-time recovery against ARD-OPS-002.

Minimum quality expectations:

- **Coverage Threshold:** Enforced by BuildIQ's build checks
- **Blocking Security Severity:** Enforced by BuildIQ's build checks
- **Required Build/Lint Checks:** Enforced by BuildIQ's build checks

## 15. Architecture Constraints

- ARC-CON-001 — The implementation must follow the mandated technology stack in Section 5: React for the frontend and FastAPI for the backend.
- ARC-CON-002 — Pilot all three surfaces at one live branch; validate multi-branch authorization with multiple configured branches. Expand only after the check-in target and core workflow acceptance criteria are met (CON-001).
- ARC-CON-003 — Use one hosted payment provider for all branches; no scheduled charges or card data collection by the platform (CON-002, PRD-NFR-003).
- ARC-CON-004 — Check-in requires online eligibility verification. No offline cache, provisional digital check-in, or eligibility override; use the branch's existing downtime procedure (CON-003).
- ARC-CON-005 — Import only active members and current membership terms. Exclude historical payments, attendance, and bookings (CON-004).
- ARC-CON-006 — Approve category-specific retention before using live member data. Confirm applicable privacy, payment, retention, accessibility, and data residency obligations before the corresponding environment and release decisions; specific obligations remain TBD (CON-005, ARC-OQ-009).
- ARC-CON-007 — Use separate cloud staging and production environments, with synthetic data and provider test accounts in staging (ARD-DEC-006).
- ARC-CON-008 — The pilot excludes trainer scheduling and commissions, lead management, advanced real-time reporting, broader automation, class waitlists, and capacity overrides. Scheduled payment reconciliation and specified emails support pilot workflows; they do not authorize recurring billing.

## 16. Risks and Trade-offs

| ID | Risk/Trade-off | Impact | Mitigation |
|---|---|---|---|
| ARC-RISK-001 | Browser camera or install behavior varies by staff device | Slower check-ins or failed QR scans | Confirm the device matrix; test HTTPS camera access and train staff on eligible manual lookup. |
| ARC-RISK-002 | Online verification depends on branch internet and API availability | Digital check-in stops during outages | Rehearse the existing downtime procedure, alert technical support on technical failures, and avoid presenting an unconfirmed write as success. |
| ARC-RISK-003 | API and worker share PostgreSQL | Background retries or class activity can delay peak check-ins | Bound connections and concurrency, monitor database saturation and work age, and test a mixed peak workload. |
| ARC-RISK-004 | Delayed, duplicate, or contradictory provider callbacks | Paid renewals may appear pending or be applied incorrectly | Authenticate and match evidence, reconcile pending payments, use transaction-level idempotency, and surface anomalies. |
| ARC-RISK-005 | Broad visitor lookup or stale branch assignments expose member data | Cross-branch privacy breach | Restrict visitor fields, enforce current server-side assignments, audit lookups, and run multi-branch authorization tests. |
| ARC-RISK-006 | Incorrect source plan mapping or unverified contact information | Eligible members may be denied entry or linked to the wrong account | Rehearse and reconcile import, verify entitlements and contacts, and review ambiguous account links before invitations. |
| ARC-RISK-007 | Recovery and latency goals remain unquantified | Pilot readiness cannot be judged objectively | Set recovery targets before rehearsal and the check-in target after baseline collection, before pilot start. |
| ARC-RISK-008 | Regional service or data handling constraints are unresolved | Provider selection or pilot release may need to change | Review cost, residency, applicable obligations, and managed service capabilities before production selection. |

## 17. Open Architecture Questions

Owners are proposed by role (assumption). Calendar dates are TBD; gates indicate when each decision is needed.

| ID | Question | Owner | Status | Decision/Due Date |
|---|---|---|---|---|
| ARC-OQ-001 | Which cloud provider, region, managed container services, PostgreSQL major version, network placement, and key or secret services satisfy cost, availability, and residency needs? | Technical lead and central management | Open | Before provisioning cloud environments |
| ARC-OQ-002 | Which identity provider supports separate policies, staff MFA, secure account binding, and invitations? Finalize protocol, session and recovery handling, verified-contact evidence, invitation expiry, and provisioning ownership. | Technical lead and gym administrator | Open | Before identity integration |
| ARC-OQ-003 | Which hosted provider, merchant setup, currency, settlement rules, webhook authentication and event schema, status API, reconciliation cadence, and pending age thresholds apply? | Central management and technical lead | Open | Before payment integration |
| ARC-OQ-004 | What prices, early and expired renewal rules, term effective dates, refund and reversal policies, reconciliation ownership, and other membership edits must be supported? | Central management | Open | Before renewal acceptance testing |
| ARC-OQ-005 | What source schema, secure transfer, duplicate rules, member and plan mappings, and final cutover or delta procedure apply? | Gym operations lead | Open | Before migration rehearsal |
| ARC-OQ-006 | What booking and cancellation windows, post-booking eligibility changes, or session change rules apply? Which email service, sender, reminder timing, templates, and delivery failure handling are approved? | Gym operations lead and technical lead | Open | Before booking and notification acceptance testing |
| ARC-OQ-007 | Which portal actions, operational views, role assignments, plan edit permissions, and minimum visitor lookup fields apply to each role? | Central management | Open | Before portal and branch authorization acceptance testing |
| ARC-OQ-008 | Which device, OS, and browser matrix is supported? What QR storage, expiry, refresh, and reuse rules apply? What peak load, baseline sampling, KPI target, and treatment of queues, failed attempts, and downtime will be used? | Technical lead and gym operations lead | Open | Define timing method before baseline; agree target and device and QR policies before pilot |
| ARC-OQ-009 | What obligations apply to privacy, payment, accessibility, retention, and residency? Approve data classifications, retention and deletion periods, backup expiry, RPO, RTO, alert thresholds and contacts, pilot branch and downtime procedure, budget, schedule, support coverage, and expansion sign-off. | Central management, gym operations lead, and technical lead | Open | Review obligations before region and release commitments; approve retention before live data; settle recovery and operational readiness before pilot |
| ARC-OQ-010 | Which repository areas host each component, and who owns environment configuration and credential rotation? | Technical lead | Open | Before implementation and production configuration |

## 18. Feature Mapping

| Feature | Relevant Components | Decision IDs | Interface IDs | Security IDs |
|---|---|---|---|---|
| FEAT-001 | COMP-001, COMP-003, COMP-004, COMP-005, COMP-006, COMP-007 | ARD-DEC-002, ARD-DEC-003, ARD-DEC-004, ARD-DEC-007 | ARD-API-001, ARD-API-002, ARD-API-003, ARD-API-006, ARD-API-008 | ARD-SEC-001, ARD-SEC-002, ARD-SEC-004 |
| FEAT-002 | COMP-001, COMP-002, COMP-004, COMP-006 | ARD-DEC-001, ARD-DEC-003, ARD-DEC-005, ARD-DEC-006, ARD-DEC-007 | ARD-API-001, ARD-API-004 | ARD-SEC-001, ARD-SEC-003, ARD-SEC-004 |
| FEAT-003 | COMP-001, COMP-003, COMP-004, COMP-006 | ARD-DEC-001, ARD-DEC-002, ARD-DEC-003 | ARD-API-005 | ARD-SEC-001 |
| FEAT-004 | COMP-004, COMP-005, COMP-006 | ARD-DEC-002, ARD-DEC-004, ARD-DEC-007 | ARD-API-003, ARD-API-005, ARD-API-007 | ARD-SEC-002, ARD-SEC-004 |
| FEAT-005 | COMP-002, COMP-003, COMP-004, COMP-006 | ARD-DEC-002, ARD-DEC-003, ARD-DEC-007 | ARD-API-001, ARD-API-004, ARD-API-005, ARD-API-006 | ARD-SEC-001, ARD-SEC-004 |