<!-- sha256:bdb8912df3af7944b0212d210837b51279311a50c81b6b4fdc83737abfb44847 -->

## Navigation
- Management portal: Memberships, Plans, Class sessions, Attendance, Migration review
- Member app: Membership, Classes, Check-in QR
- Front desk: Scan QR, Member lookup

## Screen: Plans (`plans`)
- heading: Plans
- heading: Flex Access
- heading: Home Access
- heading: All Access
- action: Edit plan
- dialogs: edit-plan
- personas: Central Management

## Screen: Memberships (`memberships`)
- heading: Memberships
- field: Branch (select): All branches, Harbor, Riverside
- action: View record
- table: Membership records: Member, Home branch, Plan, Term ends, Status, Action
- statuses: Active, Expired
- personas: Central Management, Branch Manager

## Screen: Class sessions (`class-sessions`)
- heading: Class sessions
- field: Branch (select): All branches, Harbor, Riverside
- action: Publish class session
- action: View session
- table: Class sessions: Class, Branch, Starts, Booked / capacity, Action
- dialogs: publish-class
- personas: Central Management, Branch Manager

## Screen: Attendance (`attendance`)
- heading: Attendance
- field: Branch (select): All branches, Harbor, Riverside
- table: Attendance records: Member, Branch, Checked in, Method
- personas: Central Management, Branch Manager

## Screen: Migration review (`migration-review`)
- heading: Migration review
- heading: Rehearsal reconciliation
- field: Branch (select): All branches, Harbor, Riverside
- table: Rehearsal records: Source record, Branch, Result, Term and access check
- statuses: Matched, Review needed, Excluded
- personas: Central Management, Branch Manager

## Screen: Membership record (`membership-detail`)
- heading: Jordan Lee
- heading: Current membership
- action: Back to memberships
- action: Edit membership
- statuses: Active
- dialogs: edit-membership
- personas: Central Management, Branch Manager

## Screen: Class session (`session-detail`)
- heading: Strength Circuit
- heading: Session information
- heading: Confirmed bookings
- action: Back to class sessions
- action: Edit capacity
- table: Confirmed bookings: Member, Status
- statuses: Confirmed
- dialogs: edit-capacity
- personas: Central Management, Branch Manager

## Screen: Membership (`membership`)
- heading: Your membership
- heading: Flex Access
- heading: Membership term
- heading: Manual renewal
- heading: Check in with your QR
- heading: Where you can train
- action: Renew membership
- action: Show check-in QR
- statuses: Active, Harbor, Riverside
- dialogs: hosted-checkout
- personas: Member

## Screen: Classes (`classes`)
- heading: Classes
- heading: Strength Circuit
- heading: Mobility Flow
- heading: Indoor Cycling
- heading: Mat Pilates
- action: View class
- action: Manage booking
- statuses: 4 spots left, Booked, 1 spot left, Full
- personas: Member

## Screen: Check-in QR (`check-in-qr`)
- heading: Check-in QR
- heading: Jordan Lee
- heading: Can’t scan the code?
- personas: Member

## Screen: Class details (`class-detail`)
- heading: Strength Circuit
- action: Back to classes
- action: Book class
- statuses: 4 spots left
- dialogs: cancel-booking
- personas: Member

## Screen: Scan QR (`scan-qr`)
- heading: Scan QR
- heading: Scan member code
- heading: Ready to verify
- action: Scan QR
- action: Look up member
- personas: Front-Desk Staff

## Screen: Member lookup (`member-lookup`)
- heading: Member lookup
- heading: Find a member
- heading: Verify before recording
- field: Member name or ID (text, required)
- action: Find member
- action: Back to scan
- personas: Front-Desk Staff

## Dialog: Edit plan (`edit-plan`)
- screen: plans
- heading: Edit plan
- field: Branch access (select, required): Home branch, Selected branches, All branches
- field: Harbor (checkbox)
- field: Riverside (checkbox)
- action: Close dialog
- action: Cancel
- action: Save plan
- footer: Cancel, Save plan
- personas: Central Management

## Dialog: Edit membership (`edit-membership`)
- screen: membership-detail
- heading: Edit membership
- field: Member name (text, required)
- field: Plan (select, required): Flex Access, Home Access, All Access
- field: Term starts (date, required)
- field: Term ends (date, required)
- action: Close dialog
- action: Cancel
- action: Save membership
- footer: Cancel, Save membership
- personas: Central Management, Branch Manager

## Dialog: Publish class session (`publish-class`)
- screen: class-sessions
- heading: Publish class session
- field: Class name (text, required)
- field: Branch (select, required): Harbor, Riverside
- field: Start date and time (UTC) (datetime-local, required)
- field: Capacity (number, required)
- action: Close dialog
- action: Cancel
- action: Publish class session
- footer: Cancel, Publish class session
- personas: Central Management, Branch Manager

## Dialog: Edit capacity (`edit-capacity`)
- screen: session-detail
- heading: Edit capacity
- field: Capacity (number, required)
- action: Close dialog
- action: Cancel
- action: Save capacity
- footer: Cancel, Save capacity
- personas: Central Management, Branch Manager

## Dialog: Hosted checkout (`hosted-checkout`)
- screen: membership
- heading: Hosted checkout
- action: Close dialog
- action: Leave checkout
- footer: Leave checkout
- personas: Member

## Dialog: Cancel booking (`cancel-booking`)
- screen: class-detail
- heading: Cancel booking
- action: Close dialog
- action: Keep booking
- action: Cancel booking
- footer: Keep booking, Cancel booking
- personas: Member

## Formats
- date: "2026-01-04" -> Jan 4, 2026
- date: "2027-01-04" -> Jan 4, 2027
- dateTime: 1799055000000 -> Jan 4, 2027, 9:30 AM UTC
- period: [2027, 1] -> Q1 2027

## Prototype only, never build
- persona-switcher: Switches between the four documented personas for review
- checkout-scenario: Simulates hosted provider confirmation, delay, duplicate confirmation, or decline without collecting card data
- sample-scans: Supplies sample QR scans, including an unreadable code, without accessing a camera
- offline-simulation: Simulates unavailable online eligibility verification
- last-spot-simulation: Simulates another eligible member taking the last class spot before confirmation
