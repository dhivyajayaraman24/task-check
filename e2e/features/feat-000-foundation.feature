Feature: FEAT-000 Project and UI Foundation

  @FEAT-000 @FAC-001
  Scenario: Preview shell starts with a healthy API
    Given the Pulse Fit preview is opened from the management portal
    When the application shell finishes loading
    And the service health is requested
    Then the management portal surface is visible
    And the API reports a healthy response

  @FEAT-000 @FAC-002
  Scenario: Approved surfaces expose their navigation
    Given a central management staff member is signed in
    When the management portal is opened
    Then the navigation shows Memberships, Plans, Class sessions, Attendance, and Migration review
    When the member app is opened for a linked member
    Then the navigation shows Membership, Classes, and Check-in QR
    When the front desk is opened for a front-desk staff member
    Then the navigation shows Scan QR and Member lookup

  @FEAT-000 @FAC-002
  Scenario: Shared dialogs close and display formats remain approved
    Given approved examples for dates, date times, and periods are available
    When an editable plan dialog is opened
    Then Close dialog dismisses the dialog
    When the same dialog is opened again
    Then Cancel dismisses the dialog
    And the date example renders as Jan 4, 2026
    And the renewal date example renders as Jan 4, 2027
    And the class time example renders as Jan 4, 2027, 9:30 AM UTC
    And the billing period example renders as Q1 2027

  @FEAT-000 @FAC-003
  Scenario: Account entry links active invitations and rejects expired invitations
    Given distinct invited accounts exist for a member, front-desk staff, branch manager, and central management
    When account entry is started from the app header
    Then the browser reaches the same-origin sign-in route
    When each active invitation is accepted by its matching signed-in identity
    Then the member sign-in loads the linked member context
    And each staff sign-in loads the corresponding staff context
    When an expired invitation is accepted
    Then no account is activated from that invitation
