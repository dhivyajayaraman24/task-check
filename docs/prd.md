# Product Requirements Document (PRD)

## Document Metadata

- **Product/Application:** Multi-Branch Gym Management Platform
- **Version:** 1.4

---

## 1. Executive Summary

A mid-market gym operator needs a single platform for memberships, payments, bookings, check-ins, and branch operations. The platform consists of a Member Mobile App for self-service, a Front-Desk/Trainer App for branch operations, and a Management Portal for head office, branch management, and finance.

The pilot launches all three apps at selected branches with core workflows, a personalized member dashboard, booked-class attendance and reporting, payment reconciliation, automated failed-renewal follow-up, and configurable pre-expiry email reminders for members who renew manually. Trainer commissions, lead management, member ratings and feedback, and additional reporting and automation follow before wider rollout. The primary expansion gate is at least a 25% average reduction across pilot branches in weekly staff time spent on reconciliation and duplicate entry.

## 2. Problem Statement

Branch teams spend too much time reconciling records and repeating manual work. The operator needs member and staff actions to update shared records so that branch teams do not have to enter the same information again and finance can focus on payment exceptions rather than routine matching. The amount of time currently spent on this work has not yet been measured for the pilot.

## 3. Product Vision

Members renew, pay, book classes, and check in without routinely needing staff assistance. Front-desk staff and trainers work from the same membership, booking, and schedule information. Head office manages policies centrally, approves branch exceptions, and sees operational activity across locations. Finance can distinguish confirmed payments, settled transactions, and exceptions without reconciling every transaction by hand.

## 4. Goals and Success Measures

### 4.1 Goals

- Reduce manual reconciliation and duplicate entry at branches.
- Enable member self-service and give branch staff a shared operational record.
- Give head office centralized policy control and timely reporting across branches.
- Deliver commission management, lead management, member ratings and feedback, and additional automation before wider rollout.
- Improve on-time manual renewals by reminding members before their memberships expire.

### 4.2 Success Measures

| ID | Measure | Baseline | Target | Measurement Method |
|---|---|---:|---:|---|
| KPI-001 | Weekly staff time spent on reconciliation and duplicate entry per pilot branch | TBD — measure before pilot (OQ-001) | At least 25% average reduction across pilot branches | Track time for the same activities before and during the pilot. Compare each branch's pilot weekly average with its own baseline, then average the branch-level percentage reductions (assumption; confirm in OQ-001). |
| KPI-002 | Share of manual-renewal memberships renewed by expiry | TBD — establish pre-pilot baseline (OQ-014) | Directional improvement; not an expansion gate | Compare the share of manual-renewal membership terms renewed on or before their scheduled expiry during the pilot with the pre-pilot share, using the same cohort definitions. Treat the comparison as directional, not as proof that reminders caused the change. |

## 5. Scope

### 5.1 In Scope

- **Pilot:** All three apps at selected branches in one jurisdiction; a personalized dashboard in the Member Mobile App; memberships, member-initiated and eligible opt-in automatic renewals, online payments, class bookings and booked-class attendance recording, QR check-ins with a manual outage fallback, basic trainer scheduling, transactional notifications, central policy management, and a shared management view with metrics for completed classes.
- **Pilot finance and automation:** Automatic matching of clear payment records to provider settlements, a central finance exception queue, automated failed-renewal follow-up, and scheduled pre-expiry email reminders for manual renewals.
- **Before wider rollout:** Trainer commission management, lead management, and additional real-time reporting and business automation. Confirm the detailed rules and workflows in OQ-007 through OQ-009.
- **After the pilot, before wider rollout:** Member ratings and optional written feedback for attended classes, attended personal training sessions, and facilities visited; staff attendance recording for personal training and reuse of recorded class attendance for feedback eligibility; and private review by authorized branch managers and head-office staff.

### 5.2 Out of Scope

- Migrating historical membership, booking, and payment records for the pilot; those records remain accessible in legacy tools.
- Offline QR or membership validation in the pilot; authorized staff use the branch fallback process instead.
- An all-branch launch at pilot start, or a pilot spanning multiple jurisdictions.

## 6. Personas and Users

### PERSONA-001 — Member

- **Description:** Gym customer using the Member Mobile App.
- **Primary Need:** See current membership status and expiry, upcoming class bookings, the latest membership payment attempt status, and relevant pending actions together on a dashboard. Renew and pay, book eligible classes, and present a QR code at check-in. Receive a reminder before membership expiry when manual renewal is needed. After the pilot, rate attended classes and personal training sessions and facilities visited, with the option to leave a written comment.
- **Key Pain Point:** Needs a clear next step when access is denied or payment fails.

### PERSONA-002 — Front-Desk Staff

- **Description:** Branch employee using the Front-Desk/Trainer App to support members and record arrivals.
- **Primary Need:** Verify membership and branch access, see bookings, and record check-ins even when online verification is unavailable. During the pilot, authorized staff mark and correct booked-class attendance. After the pilot, they also record personal training attendance.
- **Key Pain Point:** Repeated data entry and manual reconciliation across tools.

### PERSONA-003 — Trainer

- **Description:** Trainer using the Front-Desk/Trainer App to view assigned sessions.
- **Primary Need:** See a current schedule and have eligible activity reflected in commission records once that capability launches. During the pilot, authorized trainers mark and correct booked-class attendance. After the pilot, they also record personal training attendance.
- **Key Pain Point:** Needs to know which schedule and activity records are current.

### PERSONA-004 — Branch and Head-Office Management

- **Description:** Branch managers oversee local operations; head-office managers control shared policy and oversee multiple branches.
- **Primary Need:** See branch activity, including completed-class attendance metrics in the pilot, manage schedules and plan rules, and control branch-specific exceptions centrally. Head office sets the shared expiry reminder schedule and approves branch-specific exceptions. After the pilot, authorized users can privately review ratings and written feedback for branches they are permitted to access.
- **Key Pain Point:** Reconciliation and duplicate entry make it harder to trust branch-level figures.

### PERSONA-005 — Central Finance

- **Description:** Head-office staff responsible for payment settlement reconciliation and exceptions.
- **Primary Need:** See what matched automatically and resolve records that require review.
- **Key Pain Point:** Routine matching consumes time that could be spent investigating discrepancies.

## 7. Assumptions and Dependencies

### Assumptions

- ASM-001 — Pilot branches have comparable time records or can collect them before launch; the proposed calculation gives each branch equal weight (assumption; OQ-001).
- ASM-002 — Initial role assignments place schedule management with authorized staff and schedule viewing with trainers. The owner of lead operations and the commission approval roles remain open (assumption; OQ-005, OQ-007, OQ-008).
- ASM-003 — Canceled bookings are excluded from the attendance counts and rate, and the rate displays as not applicable when no bookings have a marked outcome (assumption; confirm in OQ-015).

### Dependencies

- DEP-001 — Validate that the existing payment provider supports online renewals, payment status updates, and settlement data. Retain it if it meets those needs; otherwise switch providers.
- DEP-002 — Validate export and import of active member records, current memberships, and upcoming bookings, and verify staff can still access historical records in legacy tools.
- DEP-003 — Select pilot branches in one jurisdiction, confirm applicable rules, and establish each branch's manual check-in fallback process.
- DEP-004 — Select and validate delivery channels for transactional messages and failed-renewal follow-up; confirm how eligible members can update their payment method.
- DEP-005 — Confirm how individual personal training sessions and their participants are identified in the Front-Desk/Trainer App so staff can record attendance against the correct session (OQ-011).
- DEP-006 — Validate pilot email delivery for expiry reminders and confirm the applicable notification rules before sending to members (OQ-013).

## 8. Functional Requirements

All functional requirements are Must for their stated release phase. Later-phase Musts do not block pilot entry.

### PRD-FR-001 — Shared Membership Records

- **Priority:** Must — pilot
- **Feature:** FEAT-001
- **Persona:** PERSONA-001

**Requirement**

The system shall let authorized staff manage member and membership records, including plan, home branch, and current status. Members shall be able to view their own membership and renewal status in the Member Mobile App.

**Business Rationale**

A shared record eliminates the need to re-enter membership changes across tools.

**Acceptance Criteria**

1. When authorized staff update a membership, the Member Mobile App and authorized staff views show the change without separate entry.
2. A member viewing their account sees their plan, home branch, and membership status.

---

### PRD-FR-002 — Central Branch Policy and Access

- **Priority:** Must — pilot
- **Feature:** FEAT-001
- **Persona:** PERSONA-004

**Requirement**

The system shall let head office set shared membership, pricing, and booking defaults and approve branch-specific exceptions. Memberships shall grant access only to the home branch unless the plan explicitly includes other branches.

**Acceptance Criteria**

1. A branch without an approved exception uses the shared default. An approved exception takes effect only at its designated branch; an unapproved exception has no effect.
2. A member whose plan does not include a second branch cannot book or complete a standard online check-in there. A member whose plan includes that branch can proceed if the other applicable eligibility rules are met.

### PRD-FR-003 — Online Payments and Renewals

- **Priority:** Must — pilot
- **Feature:** FEAT-002
- **Persona:** PERSONA-001

**Requirement**

The system shall support online membership payments and member-initiated renewals. It shall offer automatic renewal only for eligible plans and only when the member opts in. It shall update transaction and membership records from confirmed payment outcomes.

**Acceptance Criteria**

1. When a member completes an online renewal and the provider confirms payment, the platform displays the successful payment and applies the corresponding membership extension without staff re-entry.
2. An eligible member who opts in can renew automatically. The platform does not initiate automatic renewal for a member who did not opt in or whose plan is ineligible.
3. A pending or failed payment is not shown as paid. Repeated confirmation of the same payment does not create another payment record or apply the renewal again.

### PRD-FR-004 — Transactional Notifications and Failed-Renewal Follow-up

- **Priority:** Must — pilot
- **Feature:** FEAT-002
- **Persona:** PERSONA-001

**Requirement**

The system shall send notifications for configured pilot events. When an automatic renewal charge fails, it shall notify the member and offer a way to update the payment method without requiring staff to initiate the follow-up.

**Acceptance Criteria**

1. When a configured pilot event occurs, the platform sends the corresponding notification through the approved channel.
2. A failed automatic charge triggers a notification with a usable payment-update path. Updating the payment method alone does not mark the failed charge paid.

### PRD-FR-005 — Payment Settlement Reconciliation

- **Priority:** Must — pilot
- **Feature:** FEAT-002
- **Persona:** PERSONA-005

**Requirement**

The system shall use available provider settlement data to automatically match clear transactions and route unmatched or conflicting records to a central finance queue.

**Acceptance Criteria**

1. A settlement record that meets the agreed matching rules appears as matched without manual approval.
2. An unmatched or conflicting record appears in the central finance queue with the available transaction and settlement details; the platform does not mark it as matched automatically.
3. Central finance can review an exception and see its current status. Provider settlement status is distinguishable from payment confirmation.

### PRD-FR-006 — Class Bookings

- **Priority:** Must — pilot
- **Feature:** FEAT-003
- **Persona:** PERSONA-001

**Requirement**

The system shall let members view upcoming classes and book sessions subject to membership access, availability, and approved branch booking rules. Staff shall be able to see bookings for their branch.

**Acceptance Criteria**

1. An eligible member who books an available class sees a confirmation, and authorized staff see the same booking without duplicate entry.
2. When a class is full or the member is ineligible, the app does not create a booking and displays the reason.
3. When concurrent requests compete for the final available place, no more than one is confirmed.

### PRD-FR-007 — QR Check-In and Connectivity Fallback

- **Priority:** Must — pilot
- **Feature:** FEAT-004
- **Persona:** PERSONA-002

**Requirement**

The system shall let members present a QR code and front-desk staff scan it to verify access and record check-in. When online verification is unavailable, authorized staff shall be able to record a manual check-in after verifying the member through the branch's fallback process, then sync the record when service returns.

**Acceptance Criteria**

1. Scanning a valid QR code for an eligible member online records a check-in at the scanning branch. If the code is invalid or the member is ineligible, the app shows the reason and does not record a successful QR check-in.
2. During a connectivity outage, authorized staff can capture a manual check-in after fallback verification. The record is distinguishable from an online-verified check-in and appears once in the shared view after sync, even if sync is retried.
3. A user without manual check-in permission cannot use the fallback workflow.

### PRD-FR-008 — Basic Trainer Scheduling

- **Priority:** Must — pilot
- **Feature:** FEAT-003
- **Persona:** PERSONA-003

**Requirement**

The system shall let authorized staff manage trainer assignments to scheduled sessions and let trainers view their assignments in the Front-Desk/Trainer App.

**Acceptance Criteria**

1. When authorized staff assign or reschedule a trainer's session, the trainer sees the current branch, date, and time in the app.
2. After reassignment, the session no longer appears as assigned to the original trainer.

### PRD-FR-009 — Central Management View and Reporting

- **Priority:** Must — pilot for the shared operational view; reporting extensions before wider rollout
- **Feature:** FEAT-005
- **Persona:** PERSONA-004

**Requirement**

The system shall provide a Management Portal view of membership changes, bookings, and check-ins by branch and across authorized branches. For completed classes, the portal shall report counts of Attended, No-show, and Unmarked bookings and an attendance rate calculated as Attended divided by all bookings with a marked outcome (Attended plus No-show). It shall distinguish provider settlement data from live operational activity and support the additional reports agreed before wider rollout.

**Acceptance Criteria**

1. An authorized head-office user can view activity from multiple pilot branches together or filter to an individual branch. A branch-scoped user cannot view records from an unauthorized branch. Attendance counts and rates use only completed classes in the authorized branch scope selected for the report.
2. A recorded booking, check-in, membership change, class attendance mark, or class attendance correction appears in the management view within the limit in PRD-NFR-001. The view identifies settlement data separately so users do not infer it has the same freshness.
3. Before wider rollout, the agreed reports can be reconciled against the underlying records for their selected branches and reporting periods (OQ-009).
4. For a completed class with three Attended, one No-show, and two Unmarked bookings, the report shows those counts and a 75% attendance rate. If an authorized user corrects the No-show to Attended, the report shows four Attended, zero No-show, two Unmarked, and a 100% rate without counting the corrected booking twice.
5. A canceled booking contributes to none of the attendance counts or rate. If there are no marked outcomes, the report still shows the counts and displays the rate as not applicable (assumption; OQ-015).

### PRD-FR-010 — Trainer Commission Management

- **Priority:** Must — before wider rollout
- **Feature:** FEAT-006
- **Persona:** PERSONA-004

**Requirement**

The system shall track and calculate trainer commissions using the agreed eligibility and calculation rules, and allow authorized users to review the underlying activity and resulting amounts.

**Acceptance Criteria**

1. Given activity that qualifies under an approved rule, the platform calculates the expected commission and identifies the activity that produced it.
2. Ineligible activity is excluded, and authorized users can verify the resulting totals against approved test cases (OQ-007).

### PRD-FR-011 — Lead Management

- **Priority:** Must — before wider rollout
- **Feature:** FEAT-007
- **Persona:** PERSONA-004

**Requirement**

The system shall let authorized users record and manage leads across branches using the agreed lead ownership and lifecycle rules.

**Acceptance Criteria**

1. An authorized user can create a lead, see its assigned branch or owner, and update its status through an approved transition.
2. The updated status is visible to authorized users without entering the lead again in another branch record (OQ-008).

### PRD-FR-012 — Additional Business Automation

- **Priority:** Must — before wider rollout
- **Feature:** FEAT-008
- **Persona:** PERSONA-004

**Requirement**

The system shall execute the additional operational workflows agreed for wider rollout when their configured triggers and conditions are met.

**Acceptance Criteria**

1. For each approved workflow, a qualifying test event produces the expected action without manual initiation, and a nonqualifying event does not trigger it.
2. An authorized operator can distinguish completed actions from actions that failed and require attention (OQ-009).

### PRD-FR-013 — Session Attendance for Feedback Eligibility

- **Priority:** Must — after the pilot, before wider rollout
- **Feature:** FEAT-009
- **Personas:** PERSONA-002, PERSONA-003

**Requirement**

The Front-Desk/Trainer App shall let authorized front-desk staff and trainers mark a member as attended for an individual personal training session. The attendance record shall identify the member and the specific session for feedback eligibility. For classes, feedback eligibility shall use the Attended outcome recorded under PRD-FR-016 without requiring a separate attendance entry.

**Acceptance Criteria**

1. Authorized front-desk staff and trainers can mark a member as attended for an individual personal training session within their permissions.
2. After staff mark a member as attended, the saved record applies to that member and session only. It does not make another member or another session eligible for feedback.
3. A user without attendance-marking permission cannot create an attendance record.
4. For class feedback, an Attended outcome on the member's booking satisfies the attendance check. No-show and Unmarked do not qualify, and staff do not have to record attendance again for an Attended booking.

### PRD-FR-014 — Member Ratings and Private Feedback

- **Priority:** Must — after the pilot, before wider rollout
- **Feature:** FEAT-009
- **Personas:** PERSONA-001, PERSONA-004

**Requirement**

The Member Mobile App shall let a member submit one 1–5 star rating with an optional written comment per attended class, attended personal training session, or facility visit. Session ratings require an attendance record for that member and session; facility ratings require a recorded branch check-in for that member and visit. The Management Portal shall make submitted ratings and comments available for private review only to authorized branch managers and head-office staff within their branch permissions.

**Acceptance Criteria**

1. A member with recorded attendance can submit a rating for that class or personal training session. A booking or branch check-in without the corresponding session attendance does not qualify.
2. A member with a recorded branch check-in can submit a rating for the facility visited. Without a recorded check-in for that visit, the submission is not accepted.
3. The app accepts a whole-star rating from 1 to 5 with or without a written comment. It does not accept a comment without a rating or a rating outside that range.
4. A second submission for the same member and session or facility visit does not create a second rating. A separate qualifying session or visit remains eligible for its own rating.
5. An authorized branch manager or head-office user can review a submitted rating and its comment, if present, for a branch they are permitted to access. The platform does not show submitted ratings, comments, or aggregate ratings to other members, and staff without feedback access cannot retrieve submissions.

### PRD-FR-015 — Configurable Pre-Expiry Membership Reminders

- **Priority:** Must — pilot
- **Feature:** FEAT-002
- **Personas:** PERSONA-001, PERSONA-004

**Requirement**

The system shall automatically email eligible members before membership expiry when they need to renew manually and have not already renewed. Authorized head-office users shall be able to set a shared reminder schedule and approve branch-specific exceptions in the Management Portal. Each schedule shall support one or more positive whole-day offsets before expiry. Immediately before sending, the system shall recheck the membership and active schedule and suppress any queued reminder that is no longer due. Failed automatic renewals shall continue to follow PRD-FR-004 separately.

**Acceptance Criteria**

1. With an active schedule configured for 7 days and 1 day before expiry, a manual-renewal member who remains eligible receives an email at each configured offset without staff initiating either send. A fractional offset or an offset that is not before expiry is not accepted.
2. A branch without an approved exception follows the shared schedule. An approved branch-specific schedule applies only to its designated branch. An unapproved exception has no effect on when emails are sent.
3. A membership that is already renewed or set to renew automatically does not receive a pre-expiry reminder. An automatic charge failure still triggers the separate follow-up under PRD-FR-004.
4. If renewal is recorded or the active schedule changes after an email is queued, a reminder that is no longer due at the final check is not sent. A queued reminder that is still due and eligible can be sent.

### PRD-FR-016 — Booked-Class Attendance

- **Priority:** Must — pilot
- **Feature:** FEAT-003
- **Personas:** PERSONA-002, PERSONA-003

**Requirement**

The Front-Desk/Trainer App shall let authorized trainers and front-desk staff mark individual bookings on a class roster as Attended or No-show. A booking shall remain Unmarked until an authorized user records an outcome. Authorized trainers and front-desk staff shall be able to correct saved outcomes within the same permissions they use to mark attendance.

**Acceptance Criteria**

1. An authorized trainer and an authorized front-desk user can each open a class roster within their permissions and save either Attended or No-show for a booked member. Reopening the roster shows the saved outcome for that booking only.
2. A booking with no recorded outcome shows Unmarked. Neither a branch check-in nor completion of the class automatically sets an attendance outcome.
3. A user authorized to mark attendance for a booking can change a saved Attended outcome to No-show or vice versa. The correction replaces the current outcome for reporting; it does not add a second outcome to the counts.
4. A user without permission for the booking cannot mark or correct its attendance outcome, and the saved state remains unchanged.

### PRD-FR-017 — Personalized Member Dashboard

- **Priority:** Must — pilot
- **Feature:** FEAT-010
- **Persona:** PERSONA-001

**Requirement**

The Member Mobile App shall provide a dashboard that displays the signed-in member's current membership status and expiry date, upcoming class bookings, and the latest membership payment attempt and its current status. The dashboard shall show **Renew membership** for a member who still needs to renew manually starting when the first reminder for that term is due under the applicable schedule, regardless of email delivery. After an automatic renewal charge fails, the dashboard shall show **Update payment method** until the member successfully updates the payment method or the renewal payment is confirmed, whichever occurs first. The actions shall open the existing renewal and payment-update workflows.

**Acceptance Criteria**

1. When a member opens the dashboard, it shows their current membership status and expiry date and their upcoming class bookings, not past or canceled bookings. It does not display another member's records.
2. If the latest membership payment attempt is pending or failed after an earlier confirmed payment, the dashboard shows the later attempt and its pending or failed status. Once that attempt is confirmed, the dashboard shows it as confirmed without waiting for settlement.
3. For a member who still needs to renew manually, **Renew membership** is absent before the first applicable reminder becomes due and is available when it becomes due, even if the email is not delivered. Selecting it opens the existing online renewal workflow. Once renewal is recorded, the dashboard no longer shows the action for that term.
4. After an automatic renewal charge fails, selecting **Update payment method** opens the existing payment-update workflow. The action clears after a successful payment-method update even if the charge is still unpaid. In a separate case, the action also clears if the renewal payment is confirmed before the member updates the payment method. The update alone does not change the failed payment to confirmed.

## 9. Non-Functional Requirements

### PRD-NFR-001 — Operational Reporting Freshness

- **Category:** Performance
- **Priority:** Must

**Requirement**

The system shall reflect bookings, check-ins, membership changes, and attendance marks and corrections for completed classes in the pilot Management Portal within five minutes of the platform recording them. For manual offline check-ins, the timer starts when the platform records the synced event. Provider settlement data follows the provider's delivery schedule.

**Acceptance Criteria**

1. For each covered activity, the elapsed time from recording in the platform to visibility in the management view is no more than five minutes in pilot acceptance testing. For a completed class, test this limit for both an initial attendance mark and a correction by checking the updated counts and rate.
2. Delaying provider settlement delivery does not prevent covered operational events from meeting the five-minute target.

### PRD-NFR-002 — Role and Branch Access Controls

- **Category:** Security
- **Priority:** Must

**Requirement**

The system shall enforce role and branch permissions for member records, branch operations, policy approvals, and finance work. Members shall only access their own private account records.

**Acceptance Criteria**

1. Access tests verify that a member cannot read another member's private records, a branch-scoped user cannot access an unauthorized branch's records, and staff without approval rights cannot activate a branch policy exception.
2. Access tests verify that unauthorized staff cannot resolve central finance exceptions or record a manual fallback check-in.

### PRD-NFR-003 — Pilot Jurisdiction Compliance

- **Category:** Compliance
- **Priority:** Must

**Requirement**

The system shall meet the confirmed privacy, recurring payment, and customer notification obligations applicable in the selected pilot jurisdiction before launch.

**Acceptance Criteria**

1. The applicable obligations are documented and reviewed before launch; each platform obligation has corresponding acceptance evidence.
2. Pilot review demonstrates how the platform captures automatic renewal opt-in and applies the approved notification and privacy rules (OQ-003, OQ-006).

## 10. User Journeys

### JOURNEY-001 — Renew a Membership and Recover a Failed Charge

1. A member renews online or opts in to automatic renewal on an eligible plan.
2. A confirmed payment updates membership status. A failed automatic charge triggers a notification that lets the member update their payment method.
3. The provider supplies settlement data. Clear transactions match automatically, while exceptions go to central finance.

**Related Requirements:** PRD-FR-001, PRD-FR-003, PRD-FR-004, PRD-FR-005, PRD-NFR-003

### JOURNEY-002 — Book a Class and Check In

1. A member books an available class at a branch included in their plan and receives confirmation.
2. Front-desk staff scan the member's QR code. If online verification is unavailable, authorized staff use the branch fallback process and record a manual check-in.
3. The check-in appears in the management view after the platform records it, including after sync for an offline entry.

**Related Requirements:** PRD-FR-002, PRD-FR-006, PRD-FR-007, PRD-FR-009, PRD-NFR-001

### JOURNEY-003 — Manage Branch Policies and Trainer Schedules

1. Head office sets shared defaults and approves an exception for a branch; other branches continue to use the default.
2. Authorized staff assign or reschedule a trainer session. The trainer sees the updated assignment in the app.
3. Management reviews current branch and cross-branch activity in the portal.

**Related Requirements:** PRD-FR-002, PRD-FR-008, PRD-FR-009, PRD-NFR-002

### JOURNEY-004 — Submit and Review Private Feedback

1. For class feedback, the platform uses the Attended outcome recorded on the member's booking. For personal training feedback, an authorized front-desk staff member or trainer records the member's attendance for the session. For facility feedback, the platform uses the member's recorded branch check-in instead.
2. The member submits a 1–5 star rating and optionally adds a written comment in the Member Mobile App.
3. An authorized branch manager or head-office user reviews the submission privately in the Management Portal.

**Related Requirements:** PRD-FR-007, PRD-FR-013, PRD-FR-014, PRD-FR-016, PRD-NFR-002

### JOURNEY-005 — Receive a Reminder and Renew Before Expiry

1. Head office sets the shared reminder schedule and approves any branch-specific exceptions.
2. When a reminder is due, the platform rechecks the membership and active schedule and emails an eligible member who still needs to renew manually.
3. The member renews online. Any later reminder for the renewed term is suppressed.

**Related Requirements:** PRD-FR-003, PRD-FR-015, PRD-NFR-003

### JOURNEY-006 — Record and Review Class Attendance

1. An authorized trainer or front-desk staff member opens the class booking roster and marks individual bookings as Attended or No-show. Bookings without an outcome remain Unmarked.
2. If an outcome was recorded incorrectly, a trainer or front-desk staff member with the same marking permission corrects it in the roster.
3. An authorized manager reviews the Attended, No-show, and Unmarked counts and the attendance rate for completed classes. Initial marks and corrections are reflected within five minutes of being recorded.

**Related Requirements:** PRD-FR-006, PRD-FR-009, PRD-FR-016, PRD-NFR-001, PRD-NFR-002

### JOURNEY-007 — Review Membership and Take Action From the Dashboard

1. A member opens the dashboard to see their membership status and expiry date, upcoming class bookings, and the status of their latest membership payment attempt.
2. If manual renewal is due, the member can open the renewal workflow from the dashboard without relying on an email. If an automatic renewal charge fails, the member can open the payment-update workflow instead.
3. When the member renews, the renewal action clears for that term. For a failed automatic charge, the payment-update action clears after a successful payment-method update or confirmed renewal payment, whichever comes first.

**Related Requirements:** PRD-FR-001, PRD-FR-003, PRD-FR-004, PRD-FR-006, PRD-FR-015, PRD-FR-017, PRD-NFR-002

## 11. Feature Breakdown

### FEAT-001 — Memberships and Branch Policies

- **Summary:** Shared membership records, central defaults, approved branch exceptions, and plan-based branch access.
- **Priority:** Must — pilot
- **Related Requirements:** PRD-FR-001, PRD-FR-002, PRD-NFR-002

### FEAT-002 — Payments, Renewals, and Notifications

- **Summary:** Online payments, opt-in automatic renewal, transactional notifications, configurable pre-expiry email reminders for manual renewals, failed-renewal follow-up, and settlement reconciliation.
- **Priority:** Must — pilot
- **Related Requirements:** PRD-FR-003, PRD-FR-004, PRD-FR-005, PRD-FR-015, PRD-NFR-003

### FEAT-003 — Bookings and Trainer Scheduling

- **Summary:** Policy-aware class booking, staff booking visibility, booked-class attendance marking and corrections, and trainer assignments.
- **Priority:** Must — pilot
- **Related Requirements:** PRD-FR-006, PRD-FR-008, PRD-FR-016

### FEAT-004 — Check-In

- **Summary:** QR verification with authorized manual capture and sync during an outage.
- **Priority:** Must — pilot
- **Related Requirements:** PRD-FR-007, PRD-NFR-002

### FEAT-005 — Multi-Branch Reporting

- **Summary:** Near-real-time pilot operational view including completed-class attendance metrics, separate settlement visibility, and reporting extensions before wider rollout.
- **Priority:** Must — phased
- **Related Requirements:** PRD-FR-009, PRD-FR-016, PRD-NFR-001, PRD-NFR-002

### FEAT-006 — Trainer Commissions

- **Summary:** Track eligible activity and calculate reviewable commission amounts.
- **Priority:** Must — before wider rollout
- **Related Requirements:** PRD-FR-010

### FEAT-007 — Lead Management

- **Summary:** Capture leads and manage ownership and status across branches.
- **Priority:** Must — before wider rollout
- **Related Requirements:** PRD-FR-011, PRD-NFR-002

### FEAT-008 — Additional Business Automation

- **Summary:** Automate the agreed operational workflows beyond pilot reconciliation and renewal follow-up.
- **Priority:** Must — before wider rollout
- **Related Requirements:** PRD-FR-012

### FEAT-009 — Member Ratings and Feedback

- **Summary:** Record personal training attendance, use recorded class attendance, personal training attendance, or branch check-ins to verify eligibility, and accept one star rating with an optional comment per eligible session or visit for private management review.
- **Priority:** Must — after the pilot, before wider rollout
- **Related Requirements:** PRD-FR-007, PRD-FR-013, PRD-FR-014, PRD-FR-016, PRD-NFR-002

### FEAT-010 — Personalized Member Dashboard

- **Summary:** Show the member's current membership status and expiry date, upcoming class bookings, and latest membership payment attempt status. Surface renewal and payment-update actions when relevant.
- **Priority:** Must — pilot
- **Related Requirements:** PRD-FR-001, PRD-FR-003, PRD-FR-004, PRD-FR-006, PRD-FR-015, PRD-FR-017, PRD-NFR-002

## 12. Constraints

- CON-001 — Protect the agreed pilot scope. Set the pilot date and budget after validating integrations and migration.
- CON-002 — Pilot at selected branches in one jurisdiction; confirm applicable privacy, recurring payment, and notification rules before launch.
- CON-003 — Keep the existing payment provider only if the required online renewal, payment status, and settlement capabilities are validated.
- CON-004 — The five-minute pilot reporting target applies to operational events recorded by the platform, not to provider settlement delivery or unsynced offline check-ins.

## 13. Risks

Impact and likelihood ratings are planning assumptions, not measured estimates.

| ID | Risk | Impact | Likelihood | Mitigation |
|---|---|---|---|---|
| RISK-001 | The existing provider cannot support renewal or provide usable settlement data. | High | Medium | Validate renewal, payment status, and settlement scenarios before setting the pilot date and budget; switch providers if necessary. |
| RISK-002 | Migrated records contain conflicts or omit active memberships or upcoming bookings. | High | Medium | Rehearse migration, reconcile source and target records, and resolve discrepancies before cutover. |
| RISK-003 | Pilot branches measure manual work inconsistently, making the expansion gate unreliable. | High | Medium | Agree on activity definitions, measurement windows, and treatment of missing or zero baselines before pilot entry. |
| RISK-004 | Connectivity outages prevent online check-in or result in duplicate records after sync. | Medium | Medium | Rehearse authorized fallback verification and validate sync behavior during simulated outages. |
| RISK-005 | Jurisdiction-specific obligations change renewal, consent, or messaging behavior. | High | Medium | Confirm obligations before launch and test affected workflows against the approved rules. |

## 14. Open Questions

Owners below are proposed roles (assumption).

| ID | Question | Owner | Status | Decision/Due Date |
|---|---|---|---|---|
| OQ-001 | What is each pilot branch's weekly baseline? Who logs time, what windows are compared, how are zero or missing baselines handled, and is the expansion metric an equal-weight average of branch-level reductions? | Operations | Open | Before pilot measurement |
| OQ-002 | Which payment provider passes validation, can existing payment credentials or renewal consent carry over where permitted, and how should matching, exceptions, refunds, and disputes be handled? | Finance and Engineering | Open | Before pilot date and budget are set |
| OQ-003 | Which branches and jurisdiction are in the pilot, and what local obligations govern privacy, recurring payments, and notifications? | Operations and Compliance | Open | Before pilot launch |
| OQ-004 | Which legacy systems supply the active records, how will cutover discrepancies and rollback be handled, and who approves the migration result? | Operations and Engineering | Open | Before pilot date and budget are set |
| OQ-005 | What membership and booking rules apply at pilot branches, including cancellations, late arrivals, and expired or unpaid memberships? What staff permissions, scheduling conflict rules, and manual check-in procedures apply? | Branch Operations | Open | Before pilot acceptance testing |
| OQ-006 | Which plans permit automatic renewal? What are the consent, retry, grace-period, notification-channel, and follow-up rules? | Operations, Finance, and Compliance | Open | Before pilot acceptance testing |
| OQ-007 | Which events earn commissions, how are rates and adjustments calculated, who can view or approve them, and is payroll export required? | Finance and Management | Open | Before commission implementation |
| OQ-008 | Which sources, stages, assignments, duplicate-handling rules, and conversion steps are required for lead management? | Management | Open | Before lead management implementation |
| OQ-009 | Which additional reports and automation workflows are required for wider rollout? What freshness, triggers, actions, and failure-handling rules apply? | Head Office | Open | Before later-phase implementation |
| OQ-010 | What pilot date and budget follow from integration and migration validation? What device, accessibility, and support requirements must the pilot meet? | Product and Operations | Open | Before pilot launch |
| OQ-011 | How are individual personal training sessions and their participants made available for attendance marking? Who can correct personal training attendance, and what happens to an existing rating if its qualifying attendance or check-in is corrected? | Branch Operations | Open | Before feedback implementation |
| OQ-012 | Is there a submission deadline? Can members edit or withdraw a submission? Should authorized reviewers see the submitter's identity, and what retention rules apply? | Product and Compliance | Open | Before feedback implementation |
| OQ-013 | What offsets will head office configure for launch, which branch and time zone determine when a reminder is due, and what send window applies? Confirm email content and permissions, and how to handle newly due or missed reminders, missing addresses, and delivery failures. | Head Office, Operations, and Compliance | Open | Before pilot reminder acceptance testing |
| OQ-014 | Which pre-pilot and pilot windows, data sources, and cohort definitions will be used to compare on-time manual renewal rates? | Product and Operations | Open | Before pilot measurement |
| OQ-015 | What determines when a class is completed for reporting? Confirm class roster permission boundaries, any time limits on marking or correcting outcomes, and the proposed handling of canceled bookings and classes with no marked outcomes (ASM-003). | Branch Operations and Product | Open | Before pilot attendance acceptance testing |
| OQ-016 | What should the dashboard show when a member has no expiry date, no upcoming bookings, or no recorded payment attempts, and how should it distinguish those cases from data that could not be loaded? | Product | Open | Before pilot dashboard acceptance testing |

## 15. Release and Rollout Considerations

- **Target Release:** Selected-branch pilot; date and budget TBD pending integration and migration validation (OQ-002, OQ-004, OQ-010).
- **Rollout Approach:** Launch all three apps at selected branches in one jurisdiction after pilot Musts, including booked-class attendance and reporting, pass acceptance testing and compliance obligations are confirmed. Add commissions, lead management, member ratings and feedback with personal training attendance recording and reuse of class attendance, and agreed reporting and automation extensions before wider rollout. Expand only after KPI-001 meets its target and the wider-rollout Musts are accepted.
- **Migration Considerations:** Import active member records, current memberships, and upcoming bookings. Reconcile imported records against the source before cutover. Preserve access to historical records in legacy tools.
- **Training/Support Considerations:** Prepare front-desk staff for QR verification and outage fallback, trainers for schedule changes, authorized staff and trainers for class attendance marking and corrections, finance for exception handling, and management for policy approvals and reporting. Confirm support ownership and escalation paths before launch (OQ-010).

## 16. Definition of Product Success

The product is successful when:

- Pilot branches achieve an average reduction of at least 25% in weekly staff time spent on reconciliation and duplicate entry relative to their pre-pilot baselines.
- Members, branch staff, trainers, management, and finance complete their pilot workflows using shared records without routinely re-entering the same information.
- The agreed commission, lead management, member ratings and feedback, reporting, and automation capabilities are available before wider rollout.
- All Must-priority requirements are accepted for their applicable release phase.
- Required quality, security, and compliance outcomes are evidenced.