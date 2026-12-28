Feature: FEAT-000 Platform Foundation

  @FEAT-000 @FAC-001
  Scenario: Health endpoint reports the API is ready for use
    Given the platform API is running with healthy foundation services
    When a client requests GET /api/health
    Then the API responds successfully
    And the response reports status ok

  @FEAT-000 @FAC-001
  Scenario: Signed-in member lands in the Member app
    Given the Member persona is signed in
    When the current session is loaded by the app
    Then the persona lands in the Member app workspace
    And the workspace shows the account as signed in

  @FEAT-000 @FAC-001
  Scenario: Signed-in staff user lands in the Staff console
    Given the Staff persona is signed in
    When the current session is loaded by the app
    Then the persona lands in the Staff console workspace
    And the workspace shows the account as signed in

  @FEAT-000 @FAC-001
  Scenario: Signed-in manager lands in the Manager portal
    Given the Manager persona is signed in
    When the current session is loaded by the app
    Then the persona lands in the Manager portal workspace
    And the workspace shows the account as signed in

  @FEAT-000 @FAC-002
  Scenario: Sign in starts the configured identity flow
    Given the identity adapter is available
    And the visitor is on the sign-in screen
    When the visitor selects Sign in
    Then the app sends a session start request to the relative backend endpoint
    And the backend responds with an authorization URL for the configured identity flow

  @FEAT-000 @FAC-002
  Scenario: Identity provider unavailability can be retried
    Given the identity adapter is unavailable
    And the visitor is on the sign-in screen
    When the visitor selects Sign in
    Then the backend responds with a sanitized unavailable message
    And the sign-in screen offers Retry
