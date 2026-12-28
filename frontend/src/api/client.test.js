import {
  AdapterUnavailableError,
  ApiError,
  apiRoutes,
  clearDevFixture,
  fetchCurrentSession,
  getDevFixtureHeaders,
  getStoredDevFixture,
  signIn,
  storeDevFixture,
} from './client.js';

beforeEach(() => {
  global.fetch = jest.fn();
  window.sessionStorage.clear();
});

afterEach(() => {
  delete global.fetch;
  delete global.__PULSEFIT_DEV_FIXTURES__;
});

test('TASK-002 AC-002 posts sign in to the relative same-origin route', async () => {
  /**
   * feature_id: REQ-001
   * run_id: 3c91fd5b2b7a40c3bdab29db554e793b
   * task_id: TASK-002
   * acceptance: AC-002
   * verifies: Sign in uses the relative /api/v1/session/sign-in route.
   */
  global.fetch.mockResolvedValue({
    headers: new Headers({ 'content-type': 'application/json' }),
    ok: true,
    json: async () => ({ session_id: 'session-1' }),
  });

  await signIn({ audience: 'staff', returnPath: '/staff' });

  expect(global.fetch).toHaveBeenCalledWith(
    apiRoutes.signIn,
    expect.objectContaining({
      body: JSON.stringify({ audience: 'staff', return_path: '/staff' }),
      credentials: 'same-origin',
      method: 'POST',
    }),
  );
});

test('TASK-002 AC-002 exposes retryable adapter unavailable errors', async () => {
  /**
   * feature_id: REQ-003
   * run_id: 3c91fd5b2b7a40c3bdab29db554e793b
   * task_id: TASK-002
   * acceptance: AC-002
   * verifies: Adapter unavailable responses are surfaced as retryable errors.
   */
  global.fetch.mockResolvedValue({
    headers: new Headers({ 'content-type': 'application/json' }),
    ok: false,
    status: 503,
    json: async () => ({
      detail: {
        type: 'identity_provider_unavailable',
        message: 'Identity provider is unavailable. Try again later.',
      },
    }),
  });

  await expect(signIn({ audience: 'member', returnPath: '/member' })).rejects.toMatchObject({
    name: 'AdapterUnavailableError',
    retryable: true,
  });
  await expect(signIn({ audience: 'member', returnPath: '/member' })).rejects.toBeInstanceOf(
    AdapterUnavailableError,
  );
});

test('TASK-002 AC-002 keeps development fixture sessions isolated in headers', () => {
  /**
   * feature_id: REQ-002
   * run_id: 3c91fd5b2b7a40c3bdab29db554e793b
   * task_id: TASK-002
   * acceptance: AC-002
   * verifies: Synthetic identities remain isolated as local session fixtures.
   */
  global.__PULSEFIT_DEV_FIXTURES__ = true;

  storeDevFixture('manager');

  expect(getStoredDevFixture()).toBe('manager');
  expect(getDevFixtureHeaders()).toEqual({
    'X-Branch-Ids': 'br-north-loop,br-west-market,br-lakeview',
    'X-User-Roles': 'branch_manager,ops',
    'X-User-Subject': 'manager-morgan-chen',
  });

  clearDevFixture();
  expect(getStoredDevFixture()).toBeNull();
  expect(getDevFixtureHeaders()).toEqual({});
});

test('TASK-002 AC-002 ignores fixture storage when local fixtures are disabled', () => {
  /**
   * feature_id: REQ-002
   * run_id: 3c91fd5b2b7a40c3bdab29db554e793b
   * task_id: TASK-002
   * acceptance: AC-002
   * verifies: Synthetic fixture state is unavailable unless preview fixtures are enabled.
   */
  storeDevFixture('member');

  expect(getStoredDevFixture()).toBeNull();
  expect(getDevFixtureHeaders()).toEqual({});
});

test('TASK-002 AC-002 reads the current session from the relative route', async () => {
  /**
   * feature_id: REQ-001
   * run_id: 3c91fd5b2b7a40c3bdab29db554e793b
   * task_id: TASK-002
   * acceptance: AC-002
   * verifies: Session loading uses the relative same-origin API route.
   */
  global.fetch.mockResolvedValue({
    headers: new Headers({ 'content-type': 'text/plain' }),
    ok: true,
    status: 204,
  });

  await expect(fetchCurrentSession()).resolves.toEqual({});
  expect(global.fetch).toHaveBeenCalledWith(
    apiRoutes.session,
    expect.objectContaining({
      credentials: 'same-origin',
      headers: expect.objectContaining({ Accept: 'application/json' }),
    }),
  );
});

test('TASK-002 AC-002 surfaces retryable API failures without provider details', async () => {
  /**
   * feature_id: REQ-003
   * run_id: 3c91fd5b2b7a40c3bdab29db554e793b
   * task_id: TASK-002
   * acceptance: AC-002
   * verifies: Generic server failures become retryable sanitized API errors.
   */
  global.fetch.mockResolvedValue({
    headers: new Headers({ 'content-type': 'application/json' }),
    json: async () => ({}),
    ok: false,
    status: 500,
  });

  await expect(fetchCurrentSession()).rejects.toMatchObject({
    message: 'Request failed.',
    name: 'ApiError',
    retryable: true,
    status: 500,
  });
  await expect(fetchCurrentSession()).rejects.toBeInstanceOf(ApiError);
});
