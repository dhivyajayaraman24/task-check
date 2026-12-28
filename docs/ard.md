# Architecture Requirements Document (ARD)

## Document Metadata

- **Product/Application:** Multi-Branch Gym Management Platform
- **Version:** 1.3
- **Requirements Baseline:** Approved Product Requirements Document v1.1. Pre-expiry reminders were requested separately and are tracked as ARD-DEC-010; their release phase, schedule ownership, and eligible audience remain open.

---

## 1. Architecture Summary

Three React clients share a modular Python backend using FastAPI and a managed PostgreSQL database in a dedicated public-cloud environment. The Member Mobile App is packaged for app stores; the Front-Desk/Trainer App is an installable web app validated on supported branch devices; the Management Portal is a browser app. The backend enforces role and branch access and holds the authoritative operational records. Separate Python workers handle settlement reconciliation, reporting projections, and email so those workloads do not run in booking and check-in request paths.

The pilot launches in selected branches in one jurisdiction. It includes a personalized dashboard in the Member Mobile App, shared memberships and branch policies, payments and renewals, bookings, booked-class attendance marking and corrections, QR check-ins with manual outage capture, trainer scheduling, transactional email, reconciliation, and management reporting with completed-class attendance metrics. Under Product Requirements v1.2, ARD-DEC-010 now includes pilot pre-expiry email reminders for members who still need to renew manually, using a head-office schedule with approved branch exceptions. Commissions, lead management, reporting and automation extensions, and private member feedback follow before wider rollout. Expansion requires both acceptance of the later-phase requirements and the approved 25% average reduction in weekly reconciliation and duplicate-entry time across pilot branches.

## 2. Architecture Drivers

- PRD-FR-001, PRD-FR-002 — Share membership records and apply head-office defaults with approved branch exceptions. Check-ins and bookings are home-branch only unless the plan grants other branch access.
- PRD-FR-003, PRD-FR-004, PRD-FR-005 — Apply confirmed payments once, support eligible opt-in automatic renewal, follow up on failed charges, and route unclear settlement matches to central finance.
- PRD-FR-006, PRD-FR-007, PRD-FR-008 — Protect booking capacity under concurrency, retain manual check-ins through outages, and show current trainer assignments.
- PRD-FR-009, PRD-NFR-001 — Show recorded operational changes, including attendance marks and corrections for completed classes, in the pilot portal within five minutes; settlement delivery is separate.
- PRD-FR-010, PRD-FR-011, PRD-FR-012 — Add commissions, lead management, and agreed automations before wider rollout.
- PRD-FR-013, PRD-FR-014 — Qualify private member ratings using the Attended outcome on a class booking, recorded personal training attendance, or a recorded branch check-in, as applicable.
- PRD-NFR-002, PRD-NFR-003 — Enforce role and branch boundaries and validate applicable privacy, recurring-payment, and notification obligations before launch.
- CON-001 through CON-004 — Protect pilot scope; validate migration and integrations before setting date and budget; operate in one pilot jurisdiction; retain the existing provider only if it qualifies; exclude provider delivery and unsynced check-ins from the five-minute target.
- KPI-001 — Measure reduction in branch reconciliation and duplicate-entry time against the pre-pilot baseline.
- PRD-FR-015, KPI-002 — Email eligible manual-renewal members before expiry using configurable schedules. Compare on-time manual renewals with a pre-pilot baseline as a directional measure, not an expansion gate.
- PRD-FR-016 — Let authorized front-desk staff and trainers record and correct one current attendance outcome per class booking. Leave bookings Unmarked until explicitly marked.
- PRD-FR-017 — Show the signed-in member's current membership status and expiry date, upcoming class bookings, latest membership payment attempt and its status, and relevant actions that open the existing renewal and payment-update workflows.

## 3. Architecture Principles

1. Keep authoritative business state in PostgreSQL. Treat queues, caches, and reporting projections as delivery or read mechanisms, not as alternative systems of record.
2. Authorize sensitive operations on the server, and design retried or replayed operations to avoid duplicating business effects.
3. Reuse established repository and platform patterns where appropriate.
4. Keep presentation, orchestration, domain, integration, and persistence concerns separated.

## 4. System Context

### 4.1 Actors

- **Members** — Use a personalized dashboard to review membership status and expiry, upcoming class bookings, and the latest membership payment attempt, and to open the existing renewal or payment-update workflow when the relevant action is shown. Renew and pay, book eligible classes, present a QR code, receive email, and later submit private ratings.
- **Front-desk staff and trainers** — Verify check-ins, use the approved manual fallback where authorized, view trainer assignments, mark and correct booked-class attendance in the pilot, and later record personal training attendance within their permissions.
- **Branch managers and head office** — Inspect authorized branch activity, including completed-class attendance metrics in the pilot; head office sets shared defaults and approves exceptions. Authorized managers and head-office staff later review private feedback.
- **Central finance** — Reviews settlement exceptions and records decisions without conflating provider settlement and payment confirmation.
- **Designated audit reviewers and platform operations** — Review scoped audit history or monitor platform health and route incidents and business exceptions.

### 4.2 External Systems

| ID | System | Purpose | Interface | Owner |
|---|---|---|---|---|
| EXT-001 | Payment provider | Payment collection, automatic renewal, status updates, and settlement data | Hosted or tokenized payment flow, API, authenticated events, settlement API or file; exact contract TBD (ARC-OQ-002) | Provider operates the service; Finance and Engineering own qualification and integration |
| EXT-002 | Managed identity provider | Member authentication and staff authentication or federation | OIDC; federation protocol and vendor TBD (ARC-OQ-003) | Identity provider operates the service; operator IT owns access policy |
| EXT-003 | Operator workforce directory, where available | Staff sign-in and account lifecycle | Federated connection through EXT-002; capabilities TBD (ARC-OQ-003) | Operator IT |
| EXT-004 | Email provider | Transactional email, failed-renewal follow-up, and pilot pre-expiry reminders | Provider API; delivery and bounce feedback where supported | Provider operates delivery; Platform Operations owns integration (vendor TBD, ARC-OQ-004) |
| EXT-005 | Legacy tools | Export active records and retain access to historical records | Controlled file export/import or supported API; source contracts TBD (ARC-OQ-005) | Operator Operations and legacy system owners |
| EXT-006 | Mobile app stores | Distribute Member Mobile App packages | Store submission and distribution | Store operators distribute; Product Engineering owns packaging |

## 5. Technology Stack

| Layer | Technology | Version/Constraint | Rationale |
|---|---|---|---|
| Frontend | React | Use the repository-supported React stack. Member app packaging and supported device matrix TBD (ARC-OQ-001). | Standard frontend stack for generated applications. |
| Backend | Python with FastAPI | Use the repository-supported Python and FastAPI stack. Deploy the API separately from background workers. | Standard backend API stack; separates interactive and asynchronous workloads. |
| Data | Shared PostgreSQL | Managed in-region HA and point-in-time recovery; engine version TBD (ARC-OQ-001). | Relational integrity, transactional writes, and shared multi-branch records. |
| Hosting | Managed public cloud | New dedicated environment in the approved region; provider and region TBD (ARC-OQ-001). | Isolates pilot workloads and supports managed operation and recovery. |
| Asynchronous processing | Durable work dispatch and separate Python workers | Proposed transactional outbox; scheduler and queue implementation TBD (ARC-OQ-006). | Keeps reconciliation, email, and reporting work off interactive paths and supports recovery from failures. |

## 6. Logical Architecture

### 6.1 Components

Repository paths are TBD (ARC-OQ-001).

#### COMP-001 — Member Mobile App

- **Responsibility:** Member self-service, personalized pilot dashboard with entry points to the existing online renewal and payment-method update workflows, QR presentation, and later eligible rating submission.
- **Inputs:** Member actions, sign-in result, dashboard state, membership and booking data, and renewal links.
- **Outputs:** Authenticated dashboard reads and membership, payment, booking, and rating requests; member-facing confirmations and errors.
- **Dependencies:** COMP-004, EXT-002, EXT-006.
- **Repository Area:** `TBD` (ARC-OQ-001).

#### COMP-002 — Front-Desk/Trainer App

- **Responsibility:** Branch operations, QR scanning, manual outage capture and sync, trainer schedules, pilot class rosters with booked-class attendance marking and correction, and later personal training attendance marking.
- **Inputs:** Staff session, scanned QR, manual fallback record, trainer assignment, class roster, and attendance actions.
- **Outputs:** Access decisions, schedule and booking views, saved attendance outcomes on class rosters, and local or synced check-in status.
- **Dependencies:** COMP-004, EXT-002, supported device camera and local storage.
- **Repository Area:** `TBD` (ARC-OQ-001).

#### COMP-003 — Management Portal

- **Responsibility:** Policy administration, expiry reminder schedule configuration and branch exception approval, reporting including completed-class attendance metrics, central finance queue, and audit review. Later hosts agreed commission, lead, automation, and private feedback views.
- **Inputs:** Staff session, authorized filters, policy changes, reminder schedule changes, and finance decisions.
- **Outputs:** Branch and cross-branch views including completed-class attendance counts and rates, policy and reminder schedule status, exception status, and scoped audit history.
- **Dependencies:** COMP-004, EXT-002.
- **Repository Area:** `TBD` (ARC-OQ-001).

#### COMP-004 — Modular API and Domain Logic

- **Responsibility:** Authenticate and authorize requests; enforce membership, branch policy, booking, booked-class attendance, check-in, finance, and downstream feature rules; assemble the signed-in member's dashboard and derive its available actions; validate provider events.
- **Inputs:** Client commands and queries, checkout results via provider confirmation, and authenticated integration events.
- **Outputs:** Authorized responses, committed state changes, durable work records, and audit events.
- **Dependencies:** COMP-006, EXT-001, EXT-002.
- **Repository Area:** `TBD` (ARC-OQ-001).

#### COMP-005 — Workers and Integration Adapters

- **Responsibility:** Process payment events and settlement data, maintain reporting views including completed-class attendance metrics, dispatch email, and run approved scheduled or event-triggered automation.
- **Inputs:** Durable work, schedules, provider status events, and settlement records.
- **Outputs:** Payment and reconciliation outcomes, report updates, email delivery outcomes, and actionable failures.
- **Dependencies:** COMP-004 domain rules, COMP-006, EXT-001, EXT-004; runtime mechanism TBD (ARC-OQ-006).
- **Repository Area:** `TBD` (ARC-OQ-001).

#### COMP-006 — Operational Persistence

- **Responsibility:** Store authoritative operational records, audit history, and proposed durable event and job state. Hold derived reporting views separately from authoritative records.
- **Inputs:** Authorized API and worker reads and writes, and controlled migration data.
- **Outputs:** Committed state, work and audit records, and reporting read models.
- **Dependencies:** Managed PostgreSQL and cloud backup and recovery services.
- **Repository Area:** `TBD` (ARC-OQ-001).

### 6.2 Data Flow

1. The clients authenticate through EXT-002; staff federation uses EXT-003 where available. COMP-004 validates identity and checks current role, ownership, and branch scope for each operation.
2. COMP-004 applies approved policy and commits membership, booking, and online check-in changes to COMP-006. Booking eligibility and capacity are enforced at commit. COMP-005 makes recorded changes visible to COMP-003 within the reporting freshness target.
3. If online QR verification is unavailable, authorized staff follow the branch's manual process. COMP-002 stores a minimal local record, indicates it is pending, and submits it when connectivity returns. COMP-004 reauthorizes the sync and deduplicates it. A rejected record remains actionable; it is not silently marked synced. The reporting freshness clock starts at server recording.
4. EXT-001 collects payment and reports authoritative payment outcomes. COMP-004 validates and durably records provider events; COMP-005 applies a confirmed renewal once. Workers independently ingest settlement records, match clear cases, and send ambiguous cases to central finance. A failed automatic renewal triggers email follow-up without marking the charge paid. The existing payment-method update workflow records verified success separately from any payment outcome.
5. During the pilot, authorized head-office users configure the shared expiry reminder schedule and approve branch exceptions in COMP-003. COMP-004 validates the positive whole-day offsets and stores the schedules in COMP-006. Workers use the approved schedule for the applicable branch, or the shared schedule if no approved exception exists, to queue candidate emails for manual-renewal memberships. Immediately before dispatch, a worker re-reads authoritative membership and active schedule state and suppresses candidates that are no longer due, including memberships already renewed or set to renew automatically.
6. During the pilot, authorized front-desk staff and trainers open class rosters in COMP-002 and save Attended or No-show against an individual booking. COMP-004 checks the same booking-level permission for an initial mark and a correction and commits the current outcome to COMP-006. A correction replaces the prior outcome; a booking without an explicit outcome remains Unmarked regardless of branch check-in or class completion. COMP-005 refreshes the affected reporting view when booking, class completion, or attendance data changes. The projection uses the latest outcome per booking so retries or out-of-order work cannot double-count or restore a superseded outcome. COMP-003 shows completed-class metrics for the authorized branch scope; marks and corrections for completed classes are visible within five minutes of server recording.
7. After the pilot, staff record personal training attendance against a specific member and session. COMP-004 verifies an Attended outcome on the member's class booking for class ratings, recorded personal training attendance for personal training ratings, and a recorded branch check-in for facility ratings. No-show and Unmarked do not qualify, and no separate class attendance entry is required. It enforces one submission per qualifying event. Only authorized management reviews submissions. Commission, lead, report, and automation extensions reuse scoped API and worker patterns.
8. During the pilot, COMP-001 requests the dashboard on open and refreshes it after returning from a renewal or payment-method update workflow. COMP-004 derives the member from the authenticated session and reads current membership, booking, payment attempt, payment-method update, and applicable reminder schedule state from COMP-006. It computes the available actions under ARD-DEC-011 without consulting email delivery or settlement. COMP-001 renders the returned actions and opens the existing workflow when selected; that workflow retains its own authorization and business checks.

## 7. Architecture Decisions

### ARD-DEC-001 — Dedicated Managed Cloud and Shared PostgreSQL

- **Status:** Accepted
- **Related Requirements:** PRD-FR-001, PRD-FR-002, PRD-NFR-002, PRD-NFR-003

**Decision**

Run the pilot in a new dedicated managed public-cloud environment with shared PostgreSQL. Enforce branch access in the backend; select the region after confirming applicable rules.

**Rationale**

Shared policies, cross-branch entitlements, and reporting benefit from one transactional authority.

**Consequences**

- Application authorization and database availability affect all branches and must be verified explicitly.

**Alternatives Considered**

- Operator-managed infrastructure and separate branch databases were not selected; they would add operating or synchronization overhead for the pilot.

### ARD-DEC-002 — Three React Clients With Distinct Delivery Models

- **Status:** Accepted
- **Related Requirements:** PRD-FR-001, PRD-FR-007, PRD-FR-008, PRD-FR-009, PRD-FR-014

**Decision**

Package the member app for stores, deliver the staff app as an installable web app, and deliver the management portal in the browser. Validate scanning and manual offline capture on supported branch devices.

**Rationale**

Member distribution and branch-device deployment have different needs.

**Consequences**

- Staff acceptance must cover camera permission, persistent local capture, reconnection, and sync on the actual device and browser combinations.

**Alternatives Considered**

- Packaging both mobile-facing apps and delivering both as installable web apps were not selected.

### ARD-DEC-003 — Modular FastAPI Backend With Separate Workers

- **Status:** Accepted
- **Related Requirements:** PRD-FR-004, PRD-FR-005, PRD-FR-006, PRD-FR-009, PRD-FR-012, PRD-FR-016, PRD-NFR-001

**Decision**

Use one modular Python backend with FastAPI and independently operated Python worker processes. A transactional outbox and idempotent worker handlers are proposed (assumption; ARC-OQ-006). Keep module boundaries around membership and policy, sessions and bookings including booked-class attendance, check-in, payments, reporting, and later features.

**Rationale**

This preserves transactional consistency without running batch or scheduled work in branch request paths.

**Consequences**

- Monitor worker backlog, job age, replay outcomes, and database contention; separate processes do not eliminate shared database load.

**Alternatives Considered**

- Service-per-domain and a managed workflow service as the primary job runtime were not selected for the pilot.

### ARD-DEC-004 — Managed Identity and Server-Side Branch Authorization

- **Status:** Accepted
- **Related Requirements:** PRD-FR-002, PRD-FR-007, PRD-FR-009, PRD-FR-014, PRD-FR-016, PRD-NFR-002

**Decision**

Use a managed identity provider for members and connect staff to the operator workforce directory where available. Keep application branch grants and resource ownership checks authoritative on the backend.

**Rationale**

Authentication establishes identity; it does not establish entitlement to branch, finance, or feedback data.

**Consequences**

- Directory availability, staff provisioning and revocation, and fallback sign-in design require validation (ARC-OQ-003).

**Alternatives Considered**

- A separate managed staff account pool without directory integration was not selected as the default; staff fallback is still open.

### ARD-DEC-005 — Conditional Provider Retention and Separate Settlement State

- **Status:** Accepted
- **Related Requirements:** PRD-FR-003, PRD-FR-004, PRD-FR-005, PRD-FR-009, PRD-NFR-003

**Decision**

Retain the existing payment provider only if it supports online renewals, payment status updates, and settlement data; switch otherwise. Use validated provider confirmation to apply renewals, keep settlement state separate, automatically match only clear cases, and route exceptions to central finance.

**Rationale**

A confirmed payment and a settled transaction are different facts with different timing and failure modes.

**Consequences**

- Use stable provider references and idempotency controls; validate credential portability, refunds, disputes, matching rules, and finance resolution states before committing the pilot plan.

**Alternatives Considered**

- Unconditional provider replacement and accepting a provider that cannot support the agreed reconciliation scope were not selected.

### ARD-DEC-006 — Manual Outage Capture Without Offline Entitlement Validation

- **Status:** Accepted
- **Related Requirements:** PRD-FR-007, PRD-FR-009, PRD-NFR-001, PRD-NFR-002

**Decision**

Use the approved branch verification process and a device-local pending record during an outage. Do not validate QR codes or memberships offline. Reauthorize submission on reconnect and keep manual provenance on the shared record.

**Rationale**

Staff can maintain check-in records without relying on stale offline entitlements.

**Consequences**

- Validate local storage isolation, duplicate sync handling, staff session behavior during outages, and recovery on supported devices (ARC-OQ-008).

**Alternatives Considered**

- Online-only logging and client-side offline entitlement validation do not meet the agreed fallback design.

### ARD-DEC-007 — In-Region Recovery and Isolated Staging

- **Status:** Accepted
- **Related Requirements:** PRD-FR-003, PRD-FR-007, PRD-NFR-001, PRD-NFR-003

**Decision**

Use in-region managed PostgreSQL high availability, point-in-time recovery, and a tested restore. Keep staging separate with synthetic data, provider sandboxes where available, and email restricted to test recipients.

**Rationale**

The shared store needs recoverability, and realistic integration tests must not modify live member records or contact members.

**Consequences**

- Restore performance must be demonstrated against operator-approved targets. This design does not provide a secondary-region standby.

**Alternatives Considered**

- Single-instance recovery, a second-region standby, and staging with copied legacy records were not selected.

### ARD-DEC-008 — Operations Ownership and Scoped Audit Review

- **Status:** Accepted
- **Related Requirements:** PRD-FR-002, PRD-FR-005, PRD-FR-007, PRD-FR-009, PRD-NFR-002

**Decision**

Platform Operations monitors a shared dashboard and triages platform alerts, routing business exceptions to central finance or branch operations. Designated head-office reviewers can review audit history across branches. Authorized branch managers can review only their own branch's operational audit entries.

**Rationale**

Platform diagnostics and business resolution need clear ownership; audit access must not expand operational permissions.

**Consequences**

- Classify audit entries by scope and preserve attribution for policy approvals, permission changes, manual check-ins, and finance decisions.

**Alternatives Considered**

- Branch-only platform monitoring and head-office-only review of all operational audit history were not selected.

### ARD-DEC-009 — Phased Extensions and Verified Private Feedback

- **Status:** Accepted
- **Related Requirements:** PRD-FR-010, PRD-FR-011, PRD-FR-012, PRD-FR-013, PRD-FR-014, PRD-FR-016

**Decision**

Keep later features out of pilot entry criteria. Record personal training attendance after the pilot through authorized front-desk and trainer workflows. For class feedback, reuse the pilot booking's Attended outcome rather than collecting a separate record. Verify session or visit eligibility on the server and enforce per-member, per-event rating uniqueness. Do not expose submissions or aggregate ratings to other members.

**Rationale**

Bookings alone do not prove attendance; private review and release boundaries are explicit requirements.

**Consequences**

- Personal training session and participant records are a dependency. Commission, lead, and automation business rules must be approved before their corresponding extensions are implemented.

**Alternatives Considered**

- Booking-only or unrestricted feedback eligibility and member-visible ratings were not selected.

### ARD-DEC-010 — Email-First Delivery and Pre-Expiry Revalidation

- **Status:** Accepted
- **Related Requirements:** PRD-FR-003, PRD-FR-004, PRD-FR-015, PRD-NFR-003; KPI-002

**Decision**

Start with email behind a channel adapter. During the selected-branch pilot, send pre-expiry reminders only for memberships that still need manual renewal. Authorized head-office users set the shared schedule and approve branch-specific exceptions. Each schedule supports one or more positive whole-day offsets before expiry. An approved exception applies only to its designated branch; otherwise use the shared schedule. Recheck authoritative membership and active schedule state immediately before dispatch. Suppress a queued email if it is no longer due or eligible. Keep this flow distinct from failed automatic renewal follow-up.

**Rationale**

A queued job can become stale after renewal or a schedule change. Email-first delivery also leaves room for later channels without making them pilot dependencies.

**Consequences**

- The proposed worker tracks dispatch by membership term and configured reminder occurrence (assumption; ARC-OQ-004). A message already accepted by the email provider cannot be recalled.

**Alternatives Considered**

- Queuing without a send-time check and applying schedule changes only to newly queued reminders were not selected; neither would reliably suppress stale queued emails.

### ARD-DEC-011 — Member Dashboard From Authoritative Records

- **Status:** Accepted
- **Related Requirements:** PRD-FR-001, PRD-FR-003, PRD-FR-004, PRD-FR-006, PRD-FR-015, PRD-FR-017, PRD-NFR-002

**Decision**

Compose the dashboard in COMP-004 from the signed-in member's authoritative records, not management reporting projections. Select the latest membership payment attempt by attempt order regardless of status and return its current recorded payment status without waiting for settlement. Show **Renew membership** from the first reminder due time for the term under the applicable schedule while the term still needs manual renewal. Use the same schedule and due-time rules as ARD-DEC-010, independent of email queueing, delivery, or suppression. Once renewal is recorded, stop showing the action for that term. Show **Update payment method** after an automatic renewal charge fails until a verified successful payment-method update after that failure or a confirmed payment for the same renewal, whichever occurs first. A payment-method update does not change the failed attempt's payment status. Each action opens its existing workflow.

**Rationale**

The dashboard must reflect current member state even when notifications are not delivered or settlement has not arrived. Payment status and whether the member still needs to update a payment method are separate facts.

**Consequences**

- Reuse server-side reminder schedule evaluation for both the dashboard and email, without making the dashboard depend on the scheduler or delivery provider. Preserve attempt order and persist verified payment-method update success separately from payment outcomes.

**Alternatives Considered**

- Client-side action derivation and using email delivery or settlement as action triggers were not selected.

## 8. API and Integration Architecture

Operation families below are proposed contracts (assumption); final payloads, paths, and provider bindings are tracked in ARC-OQ-002, ARC-OQ-003, ARC-OQ-004, and ARC-OQ-006.

### ARD-API-001 — Client Business API

- **Type:** REST
- **Operation/Topic:** `/api/v1` resource operations for memberships, policies, reminder schedules and branch exception approvals, class bookings and rosters, booked-class attendance marks and corrections, schedules, checkout, finance exceptions, and later personal training attendance, ratings, leads, commissions, and automation.
- **Provider:** COMP-004
- **Consumers:** COMP-001, COMP-002, COMP-003
- **Authentication:** Managed identity access token with server-side role, ownership, and branch authorization.
- **Versioning:** Versioned API prefix and published OpenAPI contract.

**Request/Input Contract**

Resource identifiers and action payloads; staff commands carry the relevant branch or resource context. The API derives the actor from identity, not a caller-supplied actor field. Retriable create commands use a stable request identity where applicable. Reminder schedule changes carry one or more positive whole-day offsets; an exception identifies its designated branch and does not take effect without authorized head-office approval (PRD-FR-015). Class roster reads identify the class; an attendance write identifies the roster booking and supplies Attended or No-show. The API verifies that the booking belongs to the class and applies the same authorization check for an initial mark and a correction (PRD-FR-016).

**Response/Output Contract**

Authorized resource state or typed rejection reason. Payment responses distinguish pending, failed, and confirmed payment from settlement status. Ratings accept an integer from 1 to 5 and an optional comment, tied to a qualifying session or visit. Roster responses return the current outcome for each booking in scope, or Unmarked when no outcome has been recorded; attendance writes return the saved outcome for the target booking.

**Error Handling**

Distinguish authorization, validation, business conflict, and transient failures. Booking conflicts cannot exceed capacity; rating retries cannot create duplicate submissions. Reject unauthorized attendance writes or invalid class and booking combinations without changing any outcome.

### ARD-API-002 — Check-In and Manual Sync

- **Type:** REST
- **Operation/Topic:** `/api/v1/check-ins` online verification and manual sync operations.
- **Provider:** COMP-004
- **Consumers:** COMP-002
- **Authentication:** Staff access token with check-in permission; manual records require the separate fallback permission and permitted branch scope.
- **Versioning:** Versioned client API contract.

**Request/Input Contract**

Online: QR reference and branch context. Manual: stable local event ID, minimal member reference, branch, capture time, and fallback provenance. The specific offline identity and credential rules are TBD (ARC-OQ-008).

**Response/Output Contract**

Online acceptance or denial with a user-facing reason. Sync returns recorded, already recorded, or rejected/review-required for each event.

**Error Handling**

Keep unsynced records across transient failures. Retry with the original event ID. Do not silently discard rejected records or represent manual capture as online verification.

### ARD-API-003 — Payment and Settlement Adapter

- **Type:** Event, with REST payment operations and settlement API or file where required by the provider.
- **Operation/Topic:** Provider checkout and renewal operations, verified outcomes from the existing payment-method update workflow, authenticated payment status events, and settlement import; vendor bindings TBD (ARC-OQ-002).
- **Provider:** EXT-001 for payment operations, events, and settlement data; COMP-004 for inbound event acknowledgement.
- **Consumers:** COMP-004, COMP-005
- **Authentication:** Provider-scoped credentials, authenticated event verification, and authenticated settlement retrieval.
- **Versioning:** Pin and contract-test the provider version; normalize vendor fields into a versioned internal schema.

**Request/Input Contract**

Payment intent or tokenized method reference, membership renewal reference, amount and currency, stable provider transaction and event identifiers, and settlement records needed for matching. Correlate the verified payment-method update result with the authorized member and the affected payment method.

**Response/Output Contract**

Durable event acknowledgement, normalized confirmed or failed payment outcome, and a settlement match or finance exception record. A verified payment-method update outcome is recorded separately; it does not confirm a payment.

**Error Handling**

Reject unverified events, deduplicate deliveries, and reconcile ambiguous or out-of-order statuses with the provider before changing membership state. Use provider idempotency for retried charge initiation where supported; investigate unknown charge outcomes before retrying. Unclear settlement records go to central finance instead of being forced into matches.

### ARD-API-004 — Background Work and Email Delivery

- **Type:** Queue, with REST delivery through EXT-004.
- **Operation/Topic:** Versioned job types for reporting, payments, settlement, transactional email, pre-expiry reminders, and approved later automation.
- **Provider:** COMP-004 or the worker scheduler for durable work; EXT-004 for email delivery.
- **Consumers:** COMP-005
- **Authentication:** Service identities with scoped access and managed provider credentials.
- **Versioning:** Versioned job envelopes and an adapter for the provider contract.

**Request/Input Contract**

Job ID, type, event or resource reference, timing, and correlation ID. Reminder candidates carry a membership-term and reminder occurrence reference; workers load current eligibility and permitted delivery data at dispatch. Attendance reporting work references the affected class and, for an attendance change, the affected booking.

**Response/Output Contract**

Completed, suppressed, retryable failure, or needs-attention status with correlation and provider delivery reference where available.

**Error Handling**

Retry transient failures using a stable dispatch identity. On uncertain provider acknowledgement, reconcile delivery status or send to investigation rather than blindly retrying. Revalidate reminder eligibility on every attempted dispatch. Route terminal failures for operations review.

### ARD-API-005 — Management Read API

- **Type:** REST
- **Operation/Topic:** `/api/v1` scoped operational reporting and audit query operations.
- **Provider:** COMP-004
- **Consumers:** COMP-003
- **Authentication:** Staff token plus access checks for requested branches and data category; audit and feedback use distinct permissions.
- **Versioning:** Versioned API with documented report definitions.

**Request/Input Contract**

Report or audit type, authorized branch filters, period, and pagination. Access rules apply even if a caller omits a branch filter.

**Response/Output Contract**

Scoped rows or aggregates with data freshness context. Settlement results are shown separately from operational activity. Attendance metrics use only completed classes in the selected authorized branch scope. Return Attended, No-show, and Unmarked booking counts and calculate the rate as Attended divided by Attended plus No-show, using the counts for the selected scope rather than averaging rates. Exclude canceled bookings from counts and the rate; return the counts but indicate that the rate is not applicable when no bookings have a marked outcome (assumption; ARC-OQ-012).

**Error Handling**

Reject unauthorized filters and protect source records in direct queries and aggregations. Report staleness as such, not as an empty result.

### ARD-API-006 — Member Dashboard Read API

- **Type:** REST
- **Operation/Topic:** `GET /api/v1/me/dashboard` for the personalized Member Mobile App dashboard.
- **Provider:** COMP-004
- **Consumers:** COMP-001
- **Authentication:** Member access token; derive the member from the authenticated identity and enforce ownership for each data source.
- **Versioning:** Versioned API prefix and published OpenAPI contract.

**Request/Input Contract**

No caller-supplied member identifier. Evaluate upcoming bookings and reminder due time on the server.

**Response/Output Contract**

Return the current membership status and expiry date, upcoming class bookings excluding past and canceled bookings, the latest membership payment attempt with its current pending, failed, or confirmed payment status, and the available workflow actions under ARD-DEC-011. Return only member-facing payment information, without settlement details or payment credentials.

**Error Handling**

Reject unauthorized reads. Distinguish unavailable data from successfully loaded data with no expiry date, upcoming bookings, or recorded payment attempts. Member-facing presentation is TBD (ARC-OQ-013).

## 9. Data Architecture

Classifications below are proposed (assumption). Retention and deletion rules are TBD with Compliance and data owners (ARC-OQ-007); do not assume indefinite retention.

### DATA-001 — Members, Memberships, Branches, and Policies

- **Purpose:** Authoritative member and membership status, home branch, entitlements, pricing and booking defaults, and approved exceptions.
- **System of Record:** COMP-006; EXT-002 remains authoritative for authentication identities.
- **Classification:** Confidential.
- **Retention:** TBD (ARC-OQ-007).
- **Key Relationships:** Member to membership and identity; membership to plan and home branch; plan to permitted branches; branch override to approval.

### DATA-002 — Payments, Consent, Settlements, and Exceptions

- **Purpose:** Record platform membership payment attempts and their current statuses, renewal outcomes, verified successful payment-method updates separately from payment outcomes, auto-renewal opt-in evidence, settlement matching, and finance decisions.
- **System of Record:** COMP-006 for platform records and application of renewals; EXT-001 for provider processing and original settlement records.
- **Classification:** Restricted.
- **Retention:** TBD (ARC-OQ-007).
- **Key Relationships:** Payment to member, membership term, provider reference, and settlement; exception to related records and finance decision; consent to member and eligible plan. Each attempt has a stable identity and initiation order independent of status updates or settlement. Link automatic renewal attempts and confirmed renewal payments to the same renewal obligation, and record member, affected payment-method association, and effective time for verified successful updates so an update can be evaluated against the relevant failure.

### DATA-003 — Sessions, Bookings, Trainer Assignments, Attendance, and Visits

- **Purpose:** Manage session capacity, scheduling, and check-ins; store current booked-class attendance outcomes for pilot reporting and later class feedback eligibility; later record personal training attendance to verify rating eligibility.
- **System of Record:** COMP-006. Device-local pending check-ins are transport records, not authoritative.
- **Classification:** Confidential.
- **Retention:** TBD, including local queue expiry and purge (ARC-OQ-007, ARC-OQ-008).
- **Key Relationships:** Session to branch and trainer; booking to member and class; one current Attended or No-show outcome per booking, with no outcome represented as Unmarked; personal training attendance to member and session; visit to member and branch; manual visit to capture event and staff actor. A correction replaces the current booking outcome. Completed-class reporting derives from class completion, booking status, and current outcomes (ARC-OQ-012).

### DATA-004 — Notifications, Reminder Schedules, Audit, and Reporting State

- **Purpose:** Track configured messages, dispatch outcomes, reviewer-attributable decisions, and portal read models.
- **System of Record:** COMP-006 for active schedules, platform dispatch state, and audit. Reports are derived; EXT-004 provides provider delivery outcomes.
- **Classification:** Confidential.
- **Retention:** TBD by record category (ARC-OQ-007).
- **Key Relationships:** Reminder schedule to one or more positive whole-day offsets; branch schedule exception to designated branch and head-office approval (PRD-FR-015); dispatch to occurrence and membership term or triggering event; audit to actor, resource, action, and scope; projection to source event.

### DATA-005 — Private Ratings and Feedback

- **Purpose:** Store a 1–5 star rating and optional comment without member-visible publication.
- **System of Record:** COMP-006.
- **Classification:** Restricted.
- **Retention:** TBD (ARC-OQ-007, ARC-OQ-010).
- **Key Relationships:** One rating per member and qualifying session or facility visit; eligibility links to an Attended class booking, a personal training attendance record, or a recorded branch check-in. Branch scope follows the qualifying activity.

### DATA-006 — Leads, Commissions, and Later Automation

- **Purpose:** Track lead lifecycle, commission calculations and source activity, and agreed later automation executions.
- **System of Record:** COMP-006 for platform-managed records.
- **Classification:** Confidential; field-specific restrictions TBD (ARC-OQ-007, ARC-OQ-010).
- **Retention:** TBD (ARC-OQ-007).
- **Key Relationships:** Lead to owner and branch; commission to eligible activity, trainer, and calculation rule; automation run to triggering event and outcome.

### Data Migration

- **Required:** Yes.
- **Approach:** Rehearse and validate imports of active member records, current memberships, and upcoming bookings. Map stable source IDs and branch references; reconcile counts and record-level exceptions before cutover. Confirm that authorized staff retain historical access in legacy tools; do not migrate historical membership, booking, or payment records for the pilot. Handle payment credentials and auto-renewal consent separately and only if supported and permitted. Source contracts, cutover ownership, and acceptance tolerances are TBD (ARC-OQ-002, ARC-OQ-005).

## 10. Security Architecture

### ARD-SEC-001 — Identity, Resource Authorization, and Device Boundaries

- **Related Requirements:** PRD-FR-002, PRD-FR-007, PRD-FR-009, PRD-FR-013, PRD-FR-014, PRD-FR-015, PRD-FR-016, PRD-FR-017, PRD-NFR-002

The implementation must:

- Validate token issuer, audience, validity, and identity, and enforce actor, resource, branch, and action permissions in the API, including background actions performed on behalf of users.
- Limit manual check-in storage to the data necessary to sync, isolate pending records on supported devices, and test account changes, lost or shared devices, and revoked access on reconnect (ARC-OQ-008).
- Enforce finance, policy approval, attendance marking, private feedback, and audit permissions independently of general staff access.
- Restrict shared reminder schedule changes and branch exception approvals to authorized head-office users.
- Scope class roster reads to authorized staff and enforce the same permission for marking and correcting an individual booking's attendance. Reject unauthorized writes without altering saved state. Apply branch authorization before aggregating completed-class metrics (ARC-OQ-012).
- Scope all dashboard reads and derived actions to the authenticated member. Do not share cached dashboard responses between members. Reauthorize renewal and payment-method updates in their existing workflows rather than treating action visibility as permission.

The implementation must not:

- Trust client-supplied roles, membership eligibility, or branch grants. Do not treat cached device data as offline verification or expose ratings to members or staff who lack review permission.

### ARD-SEC-002 — Payment, Privacy, and Notification Compliance

- **Related Requirements:** PRD-FR-003, PRD-FR-004, PRD-FR-005, PRD-FR-015, PRD-NFR-003

The implementation must:

- Confirm the selected jurisdiction's applicable privacy, recurring-payment, and notification rules before launch. Document each platform obligation and demonstrate acceptance evidence, including auto-renewal opt-in and approved messaging rules.
- Use provider-managed collection and token references so raw card credentials do not enter platform storage. Authenticate provider events and restrict integration credentials.
- Confirm which rules apply to pre-expiry emails before enabling them, including messaging permissions and delivery restrictions. Apply those rules at dispatch.

The implementation must not:

- Initiate automatic renewal without eligible plan status and valid opt-in, treat a payment-method update as payment confirmation, or log raw credentials, payment tokens, or private message content.

### ARD-SEC-003 — Audit Attribution and Scoped Review

- **Related Requirements:** PRD-FR-002, PRD-FR-005, PRD-FR-007, PRD-NFR-002

The implementation must:

- Attribute policy approvals, permission changes, manual check-ins, and finance exception decisions to actor, action, resource, time, and scope. Protect audit entries against alteration by ordinary application users.
- Provide designated head-office reviewers cross-branch access and restrict authorized branch managers to operational entries for their own branch.

The implementation must not:

- Expose central permission or finance audit entries to branch managers merely because an underlying record refers to their branch.

### Security Controls

- **Authentication:** Managed identity; workforce federation where available. Staff provisioning, fallback, and authentication policy details TBD (ARC-OQ-003).
- **Authorization:** Backend role, ownership, and branch checks on every protected action; separate service and reviewer permissions.
- **Secrets Management:** Managed secret storage and scoped runtime identities (proposed); credential rotation and ownership TBD (ARC-OQ-007). No secrets in frontend bundles or source configuration.
- **Encryption:** TLS in transit and managed encryption at rest for PostgreSQL and backups. Device-local protection and key-management specifics TBD (ARC-OQ-007, ARC-OQ-008).
- **Audit Logging:** Attributable, protected events separate from diagnostic logs; scoped review under ARD-SEC-003.
- **Dependency/CVE Scanning:** Enforced by BuildIQ's build checks
- **SBOM:** Not in scope for now

## 11. Reliability, Performance, and Scalability

### ARD-OPS-001 — Operational Report Freshness

- **Target:** Recorded pilot bookings, check-ins, membership changes, and attendance marks and corrections for completed classes are visible in the Management Portal within five minutes of server recording. For manual offline entries the clock starts when sync records the event. Provider settlement delivery is excluded.
- **Validation Method:** Measure server recording to portal visibility for each event type under the approved pilot load, including delayed settlement delivery and outage sync. For a completed class, verify that both an initial mark and a correction update the counts and rate within five minutes of recording the respective change.

### ARD-OPS-002 — Peak Branch Workload

- **Target:** Support the workload derived from measured branch peaks, with booking and check-in latency and error limits TBD and approved before testing (ARC-OQ-009). Do not oversell when requests compete for the final place.
- **Validation Method:** Run a mixed peak-load scenario with branch operations, reporting, and asynchronous settlement or notification work. Compare measured throughput, latency, errors, and booking integrity with approved targets.

### ARD-OPS-003 — Database Failover and Recovery

- **Target:** Meet Operations-approved maximum downtime and acceptable data loss (RTO and RPO values TBD, ARC-OQ-009) using managed in-region HA and point-in-time recovery.
- **Validation Method:** Exercise failover and isolated restore. Measure time to restore usable workflows and the gap between latest committed and recovered records; verify idempotent reprocessing after recovery.

### ARD-OPS-004 — Correctness Under Retry and Replay

- **Target:** Repeated delivery of the same payment confirmation, manual check-in sync, or eligible rating submission produces no duplicate renewal, check-in, or rating. Attendance projection replay must not double-count a booking or restore an outcome superseded by a correction. A queued expiry email is not dispatched if the membership has renewed, is set to renew automatically, or the reminder is no longer due at the final eligibility check (PRD-FR-015).
- **Validation Method:** Replay duplicates and out-of-order events, including attendance reporting work after a correction, interrupt workers and sync, and change membership and schedule state after queueing a reminder. Verify authoritative records, completed-class counts and rates, and dispatch outcomes.

### ARD-OPS-005 — Pilot Expansion Evidence

- **Target:** At least 25% average reduction across pilot branches in weekly staff time on reconciliation and duplicate entry. This is a product outcome, not an infrastructure service objective.
- **Validation Method:** Compare pilot and pre-pilot time records using the same task definitions and the approved aggregation method. The proposed equal-weight branch calculation is an assumption; confirm baseline windows and treatment of missing or zero baselines (ARC-OQ-009).

### ARD-OPS-006 — Directional Manual-Renewal Evidence

- **Target:** Assess directional improvement in the share of manual-renewal membership terms renewed by expiry (KPI-002). This is not an expansion gate or proof that the reminders caused the change.
- **Validation Method:** Compare pre-pilot and pilot rates using the same cohort definitions and the agreed data sources and measurement windows (ARC-OQ-011). Access approved historical sources as needed without expanding the pilot migration scope.

## 12. Observability

- **Logging:** Structured API, worker, settlement, sync, and notification outcomes with correlation IDs, event time, status, and non-sensitive resource references. Keep access-controlled audit records separate from diagnostic logs.
- **Metrics:** API latency and errors, booking and check-in outcomes, projection lag including completed-class attendance updates, job age and backlog, payment event processing delay, settlement exceptions, manual sync outcomes, and email delivery and suppression outcomes.
- **Tracing:** Correlate client request, durable work, worker execution, and downstream provider outcome when available. Distinguish provider delivery time from internal processing time.
- **Alerting:** Platform Operations owns the shared dashboard and triage for stale reports, delayed payment processing, and failed notification jobs. Route finance and branch business exceptions to the relevant teams. Alert thresholds and escalation details are TBD (ARC-OQ-009).
- **Sensitive Data Restrictions:** Exclude raw QR values, credentials, access tokens, payment credentials, email bodies, and private feedback text from logs, metrics, traces, and alert payloads. Restrict access to operational telemetry.

## 13. Deployment Architecture

- **Environments:** Development and test topology TBD (ARC-OQ-001); separate staging uses synthetic records, provider sandboxes where available, and test-recipient-only email. Production is the dedicated managed-cloud pilot environment in the approved region.
- **Deployment Model:** React client delivery as specified in ARD-DEC-002; independently operated Python runtimes for the FastAPI API and background workers; managed in-region HA PostgreSQL. Keep staging and production data, identities, and integration credentials separate.
- **Configuration Management:** Environment-specific configuration and cloud-managed secrets. Store approved branch policies, schedules, and rules as scoped application data; do not put them in build artifacts. Vendor and runtime bindings are TBD (ARC-OQ-001, ARC-OQ-006, ARC-OQ-007).
- **Rollback:** Not in scope for now
- **Infrastructure as Code:** Not in scope for now

## 14. Testing Architecture

Required test levels:

- **Unit tests:** Entitlements, branch overrides, renewal and settlement state transitions, reminder offset validation, schedule evaluation and suppression, dashboard booking filters, payment attempt ordering and action eligibility, booked-class attendance transitions and completed-class counts and rate, feedback eligibility, and later rule calculations.
- **Integration tests:** Database concurrency, provider event replay, settlement imports and exception routing, persistent manual check-ins and sync, worker retries, attendance projection updates under replay and out-of-order work, and email recipient isolation.
- **Contract tests:** Client OpenAPI contracts, versioned work records, provider payment and settlement interfaces, identity federation, and email adapters. Use provider sandboxes where available.
- **End-to-end tests:** Exercise all three pilot surfaces, device scanning and offline capture, renewal and failed-charge recovery, finance review, and management freshness. For PRD-FR-015, test multiple offsets on the shared schedule, an approved branch override, an unapproved override, and suppression after renewal or a schedule change. Verify automatic-renewal memberships are excluded from pre-expiry reminders and still receive the separate failed-charge follow-up when applicable. For PRD-FR-016, test both authorized staff roles opening rosters, saving either outcome, reopening to verify persistence for the target booking only, and correcting outcomes in both directions. Verify that check-in and class completion leave unmarked bookings Unmarked. For PRD-FR-009, verify completed-class reporting for a single branch and across authorized branches, excluding incomplete classes; confirm that three Attended, one No-show, and two Unmarked produce 75%, and correcting the No-show produces four Attended, zero No-show, two Unmarked, and 100% without duplicate counting. Check initial mark and correction freshness under ARD-OPS-001. Test canceled-booking exclusion and the not-applicable rate with no marked outcomes (assumption; ARC-OQ-012). For PRD-FR-017, verify current membership status and expiry and exclude past and canceled bookings from the dashboard. Verify that a later pending or failed attempt is shown instead of an earlier confirmed attempt and that the later attempt shows as confirmed upon payment confirmation without settlement. Check that **Renew membership** is absent before the first applicable reminder is due, appears when due even without email delivery, opens online renewal, and clears for the term once renewal is recorded. After a failed automatic charge, check that **Update payment method** opens the existing update workflow and clears after a verified successful update while the failed payment remains unpaid; in a separate case, confirm it clears when the renewal payment is confirmed before any method update. Verify the agreed presentation for missing and unavailable data (ARC-OQ-013). Before wider rollout, exercise scoped personal training attendance, reuse of the member's Attended class booking without another attendance entry, rejection of No-show and Unmarked for class feedback, one-rating enforcement, private review, and the agreed later workflows.
- **Security tests:** Member ownership, dashboard isolation between members including after an account switch, unauthorized branch access, permission changes and revocation, unauthorized roster reads and attendance marks and corrections with no saved state change, branch isolation in attendance reports, unauthorized reminder schedule changes and approvals, audit scope, forged provider event rejection, and private feedback isolation. Validate jurisdiction obligations with documented evidence.
- **Performance tests, where applicable:** Peak mixed workloads, concurrent booking, projection freshness, failover, and point-in-time restore as defined in Section 11.

Minimum quality expectations:

- **Coverage Threshold:** Enforced by BuildIQ's build checks
- **Blocking Security Severity:** Enforced by BuildIQ's build checks
- **Required Build/Lint Checks:** Enforced by BuildIQ's build checks

## 15. Architecture Constraints

- **ARC-CON-001** — The implementation must follow the mandated technology stack in Section 5: React for all three clients, Python with FastAPI for the backend API, and Python for background workers.
- **ARC-CON-002** — Protect the agreed pilot scope, including the personalized member dashboard, booked-class attendance and completed-class reporting. Set the date and budget only after integration and migration validation (CON-001).
- **ARC-CON-003** — Pilot in selected branches in one jurisdiction. Confirm applicable privacy, recurring-payment, and notification obligations before launch. Approve region and data handling, including backup and external-provider processing, against those rules (CON-002, PRD-NFR-003).
- **ARC-CON-004** — Keep the existing payment provider only if online renewal, payment status updates, and usable settlement data are validated (CON-003).
- **ARC-CON-005** — The five-minute freshness target covers recorded operational events, including attendance marks and corrections for completed classes, not settlement data awaiting provider delivery or unsynced device records (CON-004).
- **ARC-CON-006** — Migrate only active member records, current memberships, and upcoming bookings for the pilot. Keep historical records accessible in legacy tools. Do not perform offline QR or membership verification.
- **ARC-CON-007** — Expand only after KPI-001 is met and the agreed later-phase requirements are accepted. Pre-expiry reminders are a pilot requirement (PRD-FR-015); KPI-002 is directional and is not an expansion gate.

## 16. Risks and Trade-offs

| ID | Risk/Trade-off | Impact | Mitigation |
|---|---|---|---|
| ARC-RISK-001 | The shared database increases the impact of failure or contention. | Bookings, check-ins, renewals, and reporting can be affected together. | Use in-region HA, tested restore, mixed-workload validation, and worker backlog monitoring. |
| ARC-RISK-002 | Existing provider renewal, consent portability, or settlement data may not support the pilot. | Schedule or migration may change; manual work may persist. | Prove the integration before setting date and budget; switch if qualification fails. Do not imply consent or payment-method portability. |
| ARC-RISK-003 | Installable staff app camera access or local persistence may vary by device. | Scanning or pending manual check-in records may fail on unsupported devices. | Validate the supported device matrix and exercise storage, permission, outage, and reconnection behavior before pilot launch. |
| ARC-RISK-004 | Authorization errors in shared data access could disclose branch, finance, or feedback records. | Privacy and financial exposure across branches. | Centralize checks; test direct reads, aggregations, exports where present, and worker access. |
| ARC-RISK-005 | Provider deliveries and job retries can arrive late or repeat; reminder candidates can become stale. | Duplicate business effects, delayed reports, or confusing expiry messages. | Use durable event and dispatch identities, freshness monitoring, replay tests, and final reminder revalidation. |
| ARC-RISK-006 | Legacy data quality or inconsistent manual-work measurement could undermine pilot results. | Incorrect migrated entitlements or an unreliable expansion decision. | Rehearse imports, reconcile discrepancies, agree measurement rules before collecting the baseline, and collect branch-level evidence. |
| ARC-RISK-007 | The source of individual personal training sessions and participant records is not yet confirmed. | Staff cannot reliably mark attendance or enable eligible feedback. | Confirm the source, session identity, participant linkage, and correction rules before building feedback. |

## 17. Open Architecture Questions

| ID | Question | Owner | Status | Decision/Due Date |
|---|---|---|---|---|
| ARC-OQ-001 | Which branches, jurisdiction, cloud provider and approved region, PostgreSQL version, dev/test layout, repository paths, member packaging tool, and supported devices and accessibility requirements apply? | Product, Engineering, Platform Operations, Compliance | Open | TBD; cloud and branch choices before provisioning, device matrix before acceptance testing |
| ARC-OQ-002 | Does the current provider qualify? What are the exact payment and settlement contracts, provider idempotency guarantees, consent and credential portability rules, matching rules, and refund, dispute, and exception actions? How does the existing payment-method update workflow verify and correlate a successful update for PRD-FR-017? | Finance, Engineering, Compliance | Open | TBD; qualify integration before pilot date and budget |
| ARC-OQ-003 | Which identity provider and federation configuration apply? Is a workforce directory available, and what staff fallback, lifecycle, token contract, and session policies apply? | Operator IT, Security | Open | TBD; before identity integration |
| ARC-OQ-004 | What launch offsets, applicable branch and time zone, and send window apply to PRD-FR-015? Confirm the due-time rules shared with PRD-FR-017, independently of email delivery. Confirm handling for newly due or missed reminders, missing addresses, permitted delivery conditions, templates, provider and delivery feedback, and dispatch identity. Email-first and final revalidation are settled; the proposed occurrence-based identity is an assumption. | Product, Branch Operations, Compliance, Engineering | Open | TBD; before pilot reminder and dashboard acceptance testing |
| ARC-OQ-005 | Which legacy systems and schemas supply active records? Who owns rehearsal, discrepancy resolution, cutover acceptance, and ongoing historical access? | Operations, Engineering | Open | TBD; validate migration before pilot date and budget |
| ARC-OQ-006 | Which runtime implements durable work, scheduling, and internal contracts? Confirm the proposed transactional outbox, retry and failed-job handling, report projection strategy, and final client API contracts. | Platform Engineering | Open | TBD; before implementing asynchronous processing |
| ARC-OQ-007 | Confirm data classifications, jurisdiction-specific obligations, retention and deletion by category, approved external processing, encryption key ownership, and credential rotation procedures. | Compliance, Security, data owners | Open | TBD; confirm pilot obligations before launch and later data rules before feature activation |
| ARC-OQ-008 | What approved membership, booking, and scheduling rules are applied? Which manual verification steps, offline identity rules, local queue limits and expiry, and lost-device or rejected-sync processes apply? | Branch Operations, Security, Engineering | Open | TBD; before pilot acceptance testing |
| ARC-OQ-009 | What peak measurements and latency, error, RTO, and RPO targets will Operations approve? Confirm alert thresholds, support escalation, pilot baseline windows, aggregation and missing-baseline rules, and the date and budget after validation. | Platform Operations, Branch Operations, Product | Open | TBD; approve workload and recovery targets before validation and measurement rules before baseline collection |
| ARC-OQ-010 | What rules govern commissions, leads, reporting and automation extensions? For feedback, confirm personal training session and participant sourcing, who can correct personal training attendance, what happens to an existing rating if its qualifying attendance or check-in is corrected, rating edit or withdrawal, submission windows, reviewer identity visibility, and feature retention. | Head Office, Finance, Branch Operations, Product, Compliance | Open | TBD; before implementing the affected later-phase features |
| ARC-OQ-011 | Which pre-pilot and pilot measurement windows, data sources, and cohort definitions support the KPI-002 comparison without expanding migration scope (OQ-014)? | Product and Operations | Open | Before pilot measurement |
| ARC-OQ-012 | What determines class completion for reporting? Confirm class roster permission boundaries, any time limits on marks or corrections, and the proposed exclusion of canceled bookings and not-applicable rate when no outcomes are marked (ASM-003, OQ-015). | Branch Operations and Product | Open | Before pilot attendance acceptance testing |
| ARC-OQ-013 | What should the dashboard show when a member has no expiry date, no upcoming bookings, or no recorded payment attempts, and how should it distinguish those cases from data that could not be loaded (OQ-016)? | Product | Open | Before pilot dashboard acceptance testing |

## 18. Feature Mapping

| Feature | Relevant Components | Decision IDs | Interface IDs | Security IDs |
|---|---|---|---|---|
| FEAT-001 | COMP-001, COMP-002, COMP-003, COMP-004, COMP-006 | ARD-DEC-001, ARD-DEC-004, ARD-DEC-008 | ARD-API-001, ARD-API-005 | ARD-SEC-001, ARD-SEC-003 |
| FEAT-002 | COMP-001, COMP-003, COMP-004, COMP-005, COMP-006 | ARD-DEC-003, ARD-DEC-005, ARD-DEC-007, ARD-DEC-010 | ARD-API-001, ARD-API-003, ARD-API-004 | ARD-SEC-001, ARD-SEC-002, ARD-SEC-003 |
| FEAT-003 | COMP-001, COMP-002, COMP-003, COMP-004, COMP-005, COMP-006 | ARD-DEC-001, ARD-DEC-002, ARD-DEC-003, ARD-DEC-004 | ARD-API-001, ARD-API-004 | ARD-SEC-001 |
| FEAT-004 | COMP-001, COMP-002, COMP-004, COMP-006 | ARD-DEC-002, ARD-DEC-004, ARD-DEC-006, ARD-DEC-008 | ARD-API-002 | ARD-SEC-001, ARD-SEC-003 |
| FEAT-005 | COMP-003, COMP-004, COMP-005, COMP-006 | ARD-DEC-001, ARD-DEC-003, ARD-DEC-005, ARD-DEC-008, ARD-DEC-009 | ARD-API-004, ARD-API-005 | ARD-SEC-001, ARD-SEC-003 |
| FEAT-006 | COMP-003, COMP-004, COMP-005, COMP-006 | ARD-DEC-003, ARD-DEC-009 | ARD-API-001, ARD-API-004 | ARD-SEC-001 |
| FEAT-007 | COMP-003, COMP-004, COMP-006 | ARD-DEC-004, ARD-DEC-009 | ARD-API-001 | ARD-SEC-001 |
| FEAT-008 | COMP-003, COMP-004, COMP-005, COMP-006 | ARD-DEC-003, ARD-DEC-009 | ARD-API-001, ARD-API-004 | ARD-SEC-001, ARD-SEC-002 |
| FEAT-009 | COMP-001, COMP-002, COMP-003, COMP-004, COMP-006 | ARD-DEC-004, ARD-DEC-009 | ARD-API-001, ARD-API-002 | ARD-SEC-001 |
| FEAT-010 | COMP-001, COMP-004, COMP-006 | ARD-DEC-004, ARD-DEC-005, ARD-DEC-010, ARD-DEC-011 | ARD-API-001, ARD-API-003, ARD-API-006 | ARD-SEC-001, ARD-SEC-002 |
