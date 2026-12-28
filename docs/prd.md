# Product Requirements Document (PRD)

## Document Metadata

- **Product/Application:** Gym Management Platform
- **Version:** 1.1

---

## 1. Executive Summary

Build a gym management platform for a small business with three product surfaces: a Member Mobile App, a Front-Desk/Trainer App, and a Management Portal. The first production release lets members renew and pay online, book classes, and present a QR code at arrival. Staff verify access and handle check-in exceptions, while management oversees branch operations from one portal.

Pilot at one branch before expanding. The primary release measure is median peak-hour check-in time compared with the same pre-launch periods. Trainer scheduling and commissions, lead management, advanced real-time reporting, and broader automation remain part of the product vision but are not required for the pilot.

## 2. Problem Statement

Manual front-desk work, particularly processing check-ins and membership renewals, is the main reason to build the platform now. Staff spend time handling routine transactions, and arriving members can face queues. The business has identified this as its most evident operational pain; the check-in timing baseline has not yet been measured.

## 3. Product Vision

Give members one place to manage their gym visits and memberships, staff one place to run the front desk and eventually coordinate trainer work, and management one view of operations across branches. Over time, the same platform will also support trainer commissions, lead follow-up, real-time reporting, and repeatable business workflows.

## 4. Goals and Success Measures

### 4.1 Goals

- Reduce routine front-desk work, starting with faster peak-hour check-ins.
- Let members self-serve manual renewals, online payments, and class bookings.
- Apply the same plan-based branch rules to check-in and class booking, while keeping staff access limited to their assigned branches.
- Validate the three product surfaces and their core workflows at one branch before expanding.

### 4.2 Success Measures

| ID | Measure | Baseline | Target | Measurement Method |
|---|---|---:|---:|---|
| KPI-001 | Median peak-hour time to complete a check-in | TBD — measure at the pilot branch before launch (OQ-001) | TBD — agree after measuring the baseline and before starting the pilot (OQ-001) | Time completed check-ins during comparable peak periods at the same branch before and during the pilot. Use the same start and completion points in both samples and include staff-assisted check-ins. Define how to handle queue time and failed attempts before collecting the baseline. |

## 5. Scope

### 5.1 In Scope

- **Member Mobile App:** View current membership, initiate and pay for a renewal, browse and book eligible classes, cancel a booking, and present a QR code for check-in. Submit ratings and optional comments for eligible class sessions and branch facilities.
- **Front-Desk/Trainer App:** Scan member QR codes, see the eligibility result, look up members, and record eligible manual check-ins. The first release covers front-desk workflows only.
- **Management Portal:** Manage memberships, define plan-based branch access, maintain branch class offerings and capacities, and oversee core records across branches according to staff permissions. The exact operational views are open in OQ-007. Authorized managers can review feedback within their branch permissions without seeing the submitting member’s identity.
- **Shared launch capabilities:** One hosted payment provider for all branches; email payment receipts, membership expiry reminders, and class booking and cancellation confirmations; migration of active member records and current membership terms only.

### 5.2 Out of Scope

- Automatic renewals or scheduled membership charges.
- Class waitlists, bookings beyond capacity, and check-in overrides that bypass membership eligibility.
- Offline digital verification, cached eligibility, and provisional offline check-ins.
- Historical payment, attendance, and booking imports.
- Trainer schedules and commissions, lead management, advanced real-time reporting, and automation beyond the specified pilot emails. Trainers are not a distinct workflow persona in the first release.
- Personal training feedback and ratings until the platform tracks personal training sessions.
- Publishing feedback, comments, or aggregate ratings to members or the public.

## 6. Personas and Users

### PERSONA-001 — Member

- **Description:** A gym customer who uses the mobile app to manage their membership and visits.
- **Primary Need:** Renew, book classes, and check in without relying on front-desk staff for routine transactions.
- **Key Pain Point:** Waiting for staff to complete routine check-ins or renewals.

### PERSONA-002 — Front-Desk Staff

- **Description:** Staff who handle member arrivals and exceptions at assigned branches.
- **Primary Need:** Verify branch eligibility quickly and record a check-in even when a member cannot present a scannable QR code.
- **Key Pain Point:** Routine check-ins and renewals require manual work, particularly at peak times.

### PERSONA-003 — Branch Manager

- **Description:** A manager responsible for operations at assigned branches.
- **Primary Need:** Manage branch operations and review the relevant records without access to unassigned branches.
- **Key Pain Point:** Needs a consistent view of membership, attendance, and class activity at the branches they oversee.

### PERSONA-004 — Central Management

- **Description:** Management responsible for the business across all branches.
- **Primary Need:** Manage and review branch operations centrally while preserving branch boundaries for local staff.
- **Key Pain Point:** Needs to see branch activity together rather than review each branch separately.

## 7. Assumptions and Dependencies

### Assumptions

- **ASM-001 —** (assumption) The Management Portal is where authorized staff configure class sessions and capacities for the member booking flow. The detailed ownership and permissions are open in OQ-007.

### Dependencies

- **DEP-001 —** Select and configure one provider that can offer hosted checkout and payment confirmation for all branches (OQ-002).
- **DEP-002 —** Obtain and validate an extract of active member records and current membership terms, including the information needed to apply branch eligibility (OQ-004).
- **DEP-003 —** Confirm the pilot branch, its existing downtime procedure, and the baseline measurement plan before the pilot (OQ-001, OQ-010).
- **DEP-004 —** Configure an email delivery service and verify sending from the approved business identity (OQ-006).

## 8. Functional Requirements

### PRD-FR-001 — Membership Records and Plans

- **Priority:** Must
- **Feature:** FEAT-001
- **Persona:** PERSONA-001, PERSONA-003, PERSONA-004

**Requirement**

The system shall let authorized management maintain member records and current membership terms, configure plans for home-branch, selected-branches, or all-branches access, and show each member their current membership in the Member Mobile App.

**Business Rationale**

Staff and members need a common record for renewals and branch eligibility.

**Acceptance Criteria**

1. An authorized manager can save each of the three access configurations and retrieve the saved configuration for the corresponding plan.
2. A signed-in member can see their current plan and term after an authorized update; they cannot see another member’s membership record.

---

### PRD-FR-002 — Manual Renewal and Hosted Payment

- **Priority:** Must
- **Feature:** FEAT-001
- **Persona:** PERSONA-001

**Requirement**

The system shall let a member initiate a renewal through one provider’s hosted checkout and apply the resulting renewal once, only after the provider confirms payment. It shall not initiate scheduled charges.

**Business Rationale**

Members can handle routine renewals without a front-desk transaction or a recurring billing commitment.

**Acceptance Criteria**

1. On confirmed payment, the member sees a successful renewal and the membership reflects the new term under the approved renewal rules (OQ-003).
2. A declined or abandoned checkout leaves the current term unchanged. If confirmation is pending, the app does not show the renewal as paid.
3. Processing the same confirmed payment more than once results in one recorded renewal and one term update.
4. Reaching a membership expiry date does not initiate a payment without member action.

### PRD-FR-003 — QR Check-In and Staff Fallback

- **Priority:** Must
- **Feature:** FEAT-002
- **Persona:** PERSONA-001, PERSONA-002

**Requirement**

The system shall display a member QR code in the mobile app and let front-desk staff scan it or look up the member manually. Both routes shall verify that the membership is active and that the plan permits access at the check-in branch before recording attendance.

**Business Rationale**

A fast normal path reduces front-desk work; manual lookup keeps an unreadable or missing QR code from blocking an eligible member.

**Acceptance Criteria**

1. An active member’s successful scan records a check-in at an allowed branch. A test covering home-branch, selected-branches, and all-branches plans returns the expected result at each test branch.
2. A scan or manual lookup for an expired membership or a branch outside the plan returns an ineligible result and records no successful check-in.
3. When a member cannot present a scannable code, staff can find the member and record a check-in only if the same eligibility check passes.
4. When connectivity prevents verification, the app does not report a successful digital check-in or collect a provisional one. Staff follow the branch’s existing downtime procedure.

### PRD-FR-004 — Class Schedule and Booking

- **Priority:** Must
- **Feature:** FEAT-003
- **Persona:** PERSONA-001, PERSONA-003, PERSONA-004

**Requirement**

The system shall provide class sessions with a branch and capacity, and let active members book and cancel at branches allowed by their membership plan. It shall stop taking bookings at capacity and reopen a spot when a booking is cancelled.

**Business Rationale**

Members can book without calling the desk, and staff do not have to resolve overbooked sessions.

**Acceptance Criteria**

1. An authorized user can publish a class session with a branch and capacity, and an eligible member can see and book it while space is available.
2. An expired member or a member whose plan excludes the class branch cannot confirm a booking.
3. If two eligible members request the last spot at the same time, only one booking is confirmed and the class does not exceed capacity.
4. A full session offers no waitlist booking. Cancelling a confirmed booking makes the freed spot available to another eligible member.

### PRD-FR-005 — Member Email Notifications

- **Priority:** Must
- **Feature:** FEAT-004
- **Persona:** PERSONA-001

**Requirement**

The system shall email members a receipt for confirmed online payments, a membership expiry reminder, and confirmations for class bookings and cancellations.

**Business Rationale**

Members receive a record of completed actions and an opportunity to renew before expiry without staff follow-up.

**Acceptance Criteria**

1. A confirmed payment generates a receipt email to the member; a declined payment does not generate a paid receipt.
2. A membership meeting the approved reminder rule generates an expiry email at the configured time (OQ-006).
3. Confirming a booking and then cancelling it generates a separate email for each action; a rejected booking does not generate a confirmation.

### PRD-FR-006 — Central and Branch-Level Operations

- **Priority:** Must
- **Feature:** FEAT-005
- **Persona:** PERSONA-002, PERSONA-003, PERSONA-004

**Requirement**

The system shall let central management view and manage records across all branches and restrict branch managers and front-desk staff to authorized workflows at their assigned branches. Staff branch assignments shall not change member eligibility under the member’s plan.

**Business Rationale**

Management needs centralized oversight without granting local staff unrestricted access to other branches’ records.

**Acceptance Criteria**

1. With two configured branches, central management can view each branch’s operational records without switching accounts and can manage records in each branch where the role permits the action.
2. A branch manager and a front-desk user assigned only to one branch can perform their permitted actions there but cannot view or modify the other branch’s records outside the approved member lookup workflow (OQ-007).
3. A front-desk user can verify and record an eligible visiting member’s check-in at the assigned branch without gaining management access to the member’s home branch.

### PRD-FR-007 — Active Membership Migration

- **Priority:** Must
- **Feature:** FEAT-001
- **Persona:** PERSONA-003, PERSONA-004

**Requirement**

The launch migration shall carry over only active member records and current membership terms, preserving the information required to apply current membership and branch-access rules.

**Business Rationale**

Existing active members need continuity on launch day without moving unnecessary historical data.

**Acceptance Criteria**

1. A migration rehearsal reconciles eligible source records to imported records and identifies unmatched or invalid records for review before cutover.
2. A reconciliation sample matches source membership terms and expected branch eligibility after import.
3. A source extract containing inactive-only records or historical payment, attendance, and booking records does not create those records in the destination.

### PRD-FR-008 — Member Feedback and Ratings

- **Priority:** Must
- **Feature:** FEAT-006
- **Persona:** PERSONA-001, PERSONA-003, PERSONA-004

**Requirement**

The system shall let signed-in members submit a required 1–5 star rating and an optional written comment for a class session or a branch facility in the Member Mobile App. Class feedback requires a confirmed, uncancelled booking for that session and is accepted only after the session ends. Facility feedback requires a recorded successful check-in by the member at that branch. Only authorized managers may review submissions in the Management Portal, within their branch permissions and without seeing the submitting member’s identity.

**Business Rationale**

Members can share feedback about classes they booked and facilities they visited, and management can review it without seeing who submitted it.

**Acceptance Criteria**

1. After a class session ends, a member with a confirmed, uncancelled booking can submit feedback for that session without a class attendance record. A request before the session ends, without a confirmed booking for that session, or with a cancelled booking is rejected and creates no feedback record.
2. A member with a recorded successful check-in at a branch can submit facility feedback for that branch. A member without a successful check-in at that branch cannot submit feedback for it, even if their plan allows access or they checked in at another branch.
3. An eligible member can submit a whole-star rating from 1 through 5 with or without a written comment and sees confirmation when it is saved. A missing rating or a rating outside that scale is rejected without saving the submission.
4. An authorized branch manager can read ratings and submitted comments for assigned branches but cannot retrieve submissions for unassigned branches. Authorized central management can review feedback across branches. Feedback responses do not expose the submitter’s name, contact information, or member identifier. Front-desk staff and other members cannot retrieve submissions, and no ratings or comments are published to members or the public.

## 9. Non-Functional Requirements

### PRD-NFR-001 — Check-In Performance

- **Category:** Performance
- **Priority:** Must

**Requirement**

The delivered check-in workflow shall meet the agreed KPI-001 target at the pilot branch under comparable peak-hour conditions.

**Acceptance Criteria**

1. The pilot comparison records the baseline median, agreed target, observed pilot median, and pass/fail result using the measurement method agreed before the pilot (OQ-001).

### PRD-NFR-002 — Branch Access Enforcement

- **Category:** Security
- **Priority:** Must

**Requirement**

The system shall enforce staff role and branch restrictions when processing data requests, not only when displaying screens.

**Acceptance Criteria**

1. Requests from a branch-scoped account to read or modify operational records at an unassigned branch are rejected without returning protected data or changing the record; equivalent authorized requests succeed. Eligible visiting-member verification at the assigned branch remains available.

### PRD-NFR-003 — Hosted Payment Data Boundary

- **Category:** Privacy
- **Priority:** Must

**Requirement**

The platform shall leave card entry and collection to the hosted checkout provider and shall not receive or store full card numbers or card security codes.

**Acceptance Criteria**

1. A test renewal collects card details only on the provider’s checkout. The gym platform’s requests, stored payment records, and logs contain neither full card numbers nor card security codes.

## 10. User Journeys

### JOURNEY-001 — Arrive and Check In

1. The member opens their QR code in the mobile app and presents it at the front desk.
2. Staff scan it at their assigned branch. If the code is missing or unreadable, staff look up the member and apply the same eligibility check.
3. The system records attendance only after a positive eligibility result. If connectivity prevents verification, digital check-in pauses and staff follow the existing downtime procedure.

**Related Requirements:** PRD-FR-003, PRD-FR-006, PRD-NFR-001, PRD-NFR-002

### JOURNEY-002 — Renew and Pay Online

1. The member reviews their current membership and initiates a renewal.
2. The member pays through hosted checkout. A pending or unsuccessful payment does not update the term.
3. Provider confirmation updates the term once and triggers a receipt email.

**Related Requirements:** PRD-FR-001, PRD-FR-002, PRD-FR-005, PRD-NFR-003

### JOURNEY-003 — Book or Cancel a Class

1. The member selects a class at a branch allowed by their plan.
2. The platform confirms the booking only if the membership is active and a spot is available, then sends an email confirmation.
3. If the member cancels, the platform reopens the spot and sends a cancellation confirmation.

**Related Requirements:** PRD-FR-004, PRD-FR-005

### JOURNEY-004 — Oversee Branch Operations

1. Central management signs in and reviews operational records for the pilot branch or another configured branch.
2. A branch manager signs in and sees only records and actions authorized for assigned branches.
3. Both roles work from the same membership, booking, and attendance records within their respective permissions.

**Related Requirements:** PRD-FR-001, PRD-FR-004, PRD-FR-006, PRD-NFR-002

### JOURNEY-005 — Submit and Review Feedback

1. The member selects an ended class session they had a confirmed, uncancelled booking for, or a branch facility where they have a recorded successful check-in.
2. The member submits a 1–5 star rating and optionally adds a comment. The app confirms the submission after it is saved.
3. An authorized manager reviews the rating and any comment for a branch within their permissions. The portal does not show who submitted it.

**Related Requirements:** PRD-FR-003, PRD-FR-004, PRD-FR-006, PRD-FR-008, PRD-NFR-002

## 11. Feature Breakdown

### FEAT-001 — Membership, Renewal, and Payments

- **Summary:** Current memberships, branch-access plans, member-initiated renewals, hosted payments, and active-record migration.
- **Priority:** Must
- **Related Requirements:** PRD-FR-001, PRD-FR-002, PRD-FR-007, PRD-NFR-003

### FEAT-002 — Check-In

- **Summary:** QR scanning, plan-based eligibility, manual lookup, and a clear stop when digital verification is unavailable.
- **Priority:** Must
- **Related Requirements:** PRD-FR-003, PRD-NFR-001

### FEAT-003 — Class Booking

- **Summary:** Branch class sessions, capacity limits, eligible bookings, and cancellation.
- **Priority:** Must
- **Related Requirements:** PRD-FR-004

### FEAT-004 — Member Emails

- **Summary:** Payment receipts, expiry reminders, and class booking and cancellation confirmations.
- **Priority:** Must
- **Related Requirements:** PRD-FR-005

### FEAT-005 — Multi-Branch Management

- **Summary:** Central oversight with role- and branch-scoped access for local staff.
- **Priority:** Must
- **Related Requirements:** PRD-FR-006, PRD-NFR-002

### FEAT-006 — Member Feedback and Ratings

- **Summary:** Class and facility ratings with optional comments in the pilot, with branch-scoped management review that hides the submitter’s identity. Personal training feedback follows once the platform tracks personal training sessions.
- **Priority:** Must for pilot class and facility feedback
- **Related Requirements:** PRD-FR-003, PRD-FR-004, PRD-FR-006, PRD-FR-008, PRD-NFR-002

## 12. Constraints

- **CON-001 —** Pilot all three product surfaces at one branch before expanding. The pilot app for front-desk staff does not require trainer-specific workflows.
- **CON-002 —** Use one hosted payment provider across branches; no automatic or scheduled membership charges.
- **CON-003 —** Digital check-in requires online eligibility verification. The branch uses its existing downtime procedure when verification is unavailable.
- **CON-004 —** Import only active member records and current membership terms.
- **CON-005 —** Budget, calendar milestones, supported devices, and applicable privacy, payment, accessibility, and retention obligations are not yet confirmed (OQ-008, OQ-009).

## 13. Risks

| ID | Risk | Impact | Likelihood | Mitigation |
|---|---|---|---|---|
| RISK-001 | Missing or incorrect source terms cause eligible members to be denied access | High | Not assessed | Rehearse the import, reconcile active records and terms, and verify representative branch entitlements before cutover. |
| RISK-002 | Network interruptions during peak hours halt digital check-in | High | Not assessed | Train staff on the existing downtime procedure and rehearse the transition before the pilot. |
| RISK-003 | Delayed or repeated payment confirmations produce inconsistent terms | High | Not assessed | Update terms only on confirmed payment, apply each payment once, and test delayed and repeated confirmations. |
| RISK-004 | Branch-scoped staff can access records beyond their assignments | High | Not assessed | Test role and branch restrictions with multiple configured branches before pilot acceptance. |
| RISK-005 | Different timing methods make the pre-launch and pilot results incomparable | High | Not assessed | Agree on the measurement boundaries and comparable peak periods before collecting the baseline. |

## 14. Open Questions

Owners are proposed by role (assumption).

| ID | Question | Owner | Status | Decision/Due Date |
|---|---|---|---|---|
| OQ-001 | What pilot-branch peak periods, timing boundaries, and sample method will establish the baseline? How will queue time, denied attempts, and downtime be treated? What improvement target will be approved after baseline collection? | Gym operations lead | Open | Agree on method before baseline collection; set target before pilot |
| OQ-002 | Which hosted payment provider will serve all branches, and what currency, settlement, and receipt requirements apply? | Central management | Open | Before payment integration |
| OQ-003 | What rules govern early and expired renewals, pricing, effective dates, refunds, reversals, and payment reconciliation? What membership changes beyond term and plan management are required at launch? | Central management | Open | Before renewal acceptance testing |
| OQ-004 | What is the source export format, how do records map to members and plans, and how will duplicates or changes between export and cutover be handled? | Gym operations lead | Open | Before migration rehearsal |
| OQ-005 | What booking and cancellation windows apply, and what happens if eligibility changes after booking or a branch changes or cancels a class? | Gym operations lead | Open | Before booking acceptance testing |
| OQ-006 | Which email service, sender identity, reminder schedule, and delivery-failure handling apply? | Gym operations lead | Open | Before notification acceptance testing |
| OQ-007 | Which actions and operational views are required for each staff role at launch? What member details may staff see when verifying a visitor from another branch? | Central management | Open | Before portal and access-control acceptance testing |
| OQ-008 | Which device and OS versions, account provisioning and recovery flows, and QR expiry or reuse behaviors must the pilot support? | Technical lead | Open | Before pilot readiness review |
| OQ-009 | What budget and delivery milestones apply, and what jurisdiction-specific privacy, payment, retention, and accessibility obligations must be verified? | Central management | Open | Before committing the release plan |
| OQ-010 | Which branch will pilot the product, what is its downtime procedure, and who signs off on pilot length, support coverage, and expansion readiness? | Central management | Open | Before pilot kickoff |
| OQ-011 | What submission windows or limits apply per class session or branch facility, and does membership expiry affect submission after an eligible booking or check-in? Can a member edit or withdraw feedback after submission? | Gym operations lead | Open | Before feedback acceptance testing |
| OQ-012 | What feedback retention and comment handling rules apply, including how to handle comments that identify the submitter? | Central management | Open | Before pilot feedback is collected |

## 15. Release and Rollout Considerations

- **Target Release:** First production release, deployed as a single-branch pilot across the Member Mobile App, Front-Desk/Trainer App, and Management Portal.
- **Rollout Approach:** Capture the baseline and approve the performance target before launch. Validate branch controls using multiple configured branches, even though only one branch serves live pilot members. Expand only after the pilot meets the check-in target and core workflows pass acceptance.
- **Migration Considerations:** Rehearse the active-record import, review discrepancies, and verify current membership terms and branch eligibility before opening the pilot to members. Do not import historical payments, attendance, or bookings.
- **Training/Support Considerations:** Walk front-desk staff through scanning, manual lookup, ineligible outcomes, and downtime handling. Show managers how to verify branch records and permissions. Tell pilot members how to renew, book, and present a QR code, and confirm where staff should escalate problems.

## 16. Definition of Product Success

The product is successful when:

- Median peak-hour check-in time at the pilot branch meets the target set from the pre-launch baseline.
- Members can complete manual online renewals, book or cancel eligible classes, and check in by QR; staff can complete an eligible manual fallback without bypassing branch rules.
- Central management can oversee branch operations, and tests show that local staff cannot access unassigned branch records outside the approved visitor-verification workflow.
- All Must-priority requirements are accepted.
- Required quality, security, and compliance outcomes are evidenced before expansion.