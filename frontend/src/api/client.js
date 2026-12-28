const SESSION_ENDPOINT = '/api/v1/session';
const SIGN_IN_ENDPOINT = '/api/v1/session/sign-in';
const DEV_FIXTURE_KEY = 'pulsefit.syntheticSession';

const devFixtures = {
  member: {
    subject: 'member-ash-rivera',
    roles: 'member',
    branches: 'br-north-loop',
  },
  staff: {
    subject: 'staff-jordan-lee',
    roles: 'front_desk,trainer',
    branches: 'br-north-loop,br-west-market',
  },
  manager: {
    subject: 'manager-morgan-chen',
    roles: 'branch_manager,ops',
    branches: 'br-north-loop,br-west-market,br-lakeview',
  },
};

export class ApiError extends Error {
  constructor(message, options = {}) {
    super(message);
    this.name = 'ApiError';
    this.status = options.status;
    this.type = options.type;
    this.retryable = Boolean(options.retryable);
  }
}

export class AdapterUnavailableError extends ApiError {
  constructor(message = 'Identity provider is unavailable. Try again later.') {
    super(message, {
      status: 503,
      type: 'identity_provider_unavailable',
      retryable: true,
    });
    this.name = 'AdapterUnavailableError';
  }
}

export function areDevFixturesEnabled() {
  return (
    typeof __PULSEFIT_DEV_FIXTURES__ !== 'undefined' &&
    Boolean(__PULSEFIT_DEV_FIXTURES__)
  );
}

function safeSessionStorage() {
  if (typeof window === 'undefined') {
    return null;
  }
  try {
    return window.sessionStorage;
  } catch (_error) {
    return null;
  }
}

export function storeDevFixture(fixtureName) {
  if (!areDevFixturesEnabled() || !devFixtures[fixtureName]) {
    return;
  }
  safeSessionStorage()?.setItem(DEV_FIXTURE_KEY, fixtureName);
}

export function getStoredDevFixture() {
  if (!areDevFixturesEnabled()) {
    return null;
  }
  const fixtureName = safeSessionStorage()?.getItem(DEV_FIXTURE_KEY);
  return devFixtures[fixtureName] ? fixtureName : null;
}

export function clearDevFixture() {
  safeSessionStorage()?.removeItem(DEV_FIXTURE_KEY);
}

export function getDevFixtureHeaders() {
  const fixtureName = getStoredDevFixture();
  if (!fixtureName) {
    return {};
  }
  const fixture = devFixtures[fixtureName];
  return {
    'X-User-Subject': fixture.subject,
    'X-User-Roles': fixture.roles,
    'X-Branch-Ids': fixture.branches,
  };
}

async function readJsonResponse(response) {
  const contentType = response.headers.get('content-type') || '';
  if (!contentType.includes('application/json')) {
    return {};
  }
  return response.json();
}

function normalizeApiError(response, payload) {
  const detail = payload?.detail || payload || {};
  if (response.status === 503 || detail.type === 'identity_provider_unavailable') {
    return new AdapterUnavailableError(detail.message);
  }
  return new ApiError(detail.message || 'Request failed.', {
    status: response.status,
    type: detail.type,
    retryable: response.status >= 500,
  });
}

export async function apiRequest(path, options = {}) {
  const response = await fetch(path, {
    credentials: 'same-origin',
    ...options,
    headers: {
      Accept: 'application/json',
      ...(options.body ? { 'Content-Type': 'application/json' } : {}),
      ...getDevFixtureHeaders(),
      ...options.headers,
    },
  });
  const payload = await readJsonResponse(response);
  if (!response.ok) {
    throw normalizeApiError(response, payload);
  }
  return payload;
}

export function fetchCurrentSession() {
  return apiRequest(SESSION_ENDPOINT);
}

export function signIn({ audience, returnPath = '/' }) {
  return apiRequest(SIGN_IN_ENDPOINT, {
    body: JSON.stringify({
      audience,
      return_path: returnPath,
    }),
    method: 'POST',
  });
}

export const apiRoutes = {
  session: SESSION_ENDPOINT,
  signIn: SIGN_IN_ENDPOINT,
};
