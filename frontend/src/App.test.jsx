import '@testing-library/jest-dom';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';

import { AdapterUnavailableError } from './api/client.js';
import App, { normalizeError, SignInScreen } from './App.jsx';

function jsonResponse(payload, options = {}) {
  return {
    headers: new Headers({ 'content-type': 'application/json' }),
    json: async () => payload,
    ok: options.ok ?? true,
    status: options.status ?? 200,
  };
}

beforeEach(() => {
  global.fetch = jest.fn();
  window.history.pushState({}, '', '/');
});

afterEach(() => {
  delete global.fetch;
});

test('TASK-002 AC-002 presents Retry on adapter unavailable sign in errors', () => {
  /**
   * feature_id: REQ-003
   * run_id: 3c91fd5b2b7a40c3bdab29db554e793b
   * task_id: TASK-002
   * acceptance: AC-002
   * verifies: Adapter errors are distinguished from signed-out state and render Retry.
   */
  const error = normalizeError(new AdapterUnavailableError());
  render(
    <SignInScreen
      error={error}
      isBusy={false}
      lastOptionId={null}
      onRetry={() => undefined}
      onSignIn={() => undefined}
    />,
  );

  expect(screen.getByRole('alert')).toHaveTextContent('Connection issue');
  expect(screen.getByRole('button', { name: /retry/i })).toBeEnabled();
  expect(screen.queryByText('Signed out')).not.toBeInTheDocument();
});

test('TASK-002 AC-002 distinguishes signed-out state without retry control', () => {
  /**
   * feature_id: REQ-003
   * run_id: 3c91fd5b2b7a40c3bdab29db554e793b
   * task_id: TASK-002
   * acceptance: AC-002
   * verifies: Signed-out sessions are presented separately from unavailable adapter errors.
   */
  const error = normalizeError({ status: 401 });
  render(
    <SignInScreen
      error={error}
      isBusy={false}
      lastOptionId={null}
      onRetry={() => undefined}
      onSignIn={() => undefined}
    />,
  );

  expect(screen.getByRole('status')).toHaveTextContent('Signed out');
  expect(screen.queryByRole('button', { name: /retry/i })).not.toBeInTheDocument();
  expect(screen.getByRole('button', { name: /^sign in$/i })).toBeEnabled();
});

test('TASK-002 AC-002 opens the manager shell from the API session', async () => {
  /**
   * feature_id: REQ-002
   * run_id: 3c91fd5b2b7a40c3bdab29db554e793b
   * task_id: TASK-002
   * acceptance: AC-002
   * verifies: Server-derived manager sessions land in the manager portal shell.
   */
  global.fetch.mockResolvedValue(
    jsonResponse({
      subject: 'manager-morgan-chen',
      roles: ['branch_manager', 'ops'],
      branch_ids: ['br-north-loop'],
    }),
  );

  render(<App />);

  expect(
    await screen.findByRole('heading', { level: 1, name: 'Manager portal' }),
  ).toBeInTheDocument();
  expect(screen.getByRole('status')).toHaveTextContent('Signed in');
  expect(window.location.pathname).toBe('/portal');
});

test('TASK-002 AC-002 retries unavailable session loading into signed-in shell', async () => {
  /**
   * feature_id: REQ-003
   * run_id: 3c91fd5b2b7a40c3bdab29db554e793b
   * task_id: TASK-002
   * acceptance: AC-002
   * verifies: Unavailable session loading presents Retry and recovers to the API session shell.
   */
  global.fetch
    .mockResolvedValueOnce(
      jsonResponse(
        {
          detail: {
            type: 'identity_provider_unavailable',
            message: 'Identity provider is unavailable. Try again later.',
          },
        },
        { ok: false, status: 503 },
      ),
    )
    .mockResolvedValueOnce(
      jsonResponse({
        subject: 'staff-jordan-lee',
        roles: ['front_desk'],
        branch_ids: ['br-north-loop'],
      }),
    );

  render(<App />);

  fireEvent.click(await screen.findByRole('button', { name: /retry/i }));

  expect(
    await screen.findByRole('heading', { level: 1, name: 'Staff console' }),
  ).toBeInTheDocument();
  expect(global.fetch).toHaveBeenCalledWith('/api/v1/session', expect.any(Object));
});

test('TASK-002 AC-002 posts sign in and presents retry on adapter failure', async () => {
  /**
   * feature_id: REQ-001
   * run_id: 3c91fd5b2b7a40c3bdab29db554e793b
   * task_id: TASK-002
   * acceptance: AC-002
   * verifies: Sign in uses the relative route and renders Retry when the adapter is unavailable.
   */
  window.history.pushState({}, '', '/auth/callback?code=abc');
  global.fetch
    .mockResolvedValueOnce(
      jsonResponse({ detail: { message: 'Sign in required.' } }, { ok: false, status: 401 }),
    )
    .mockResolvedValueOnce(
      jsonResponse(
        {
          detail: {
            type: 'identity_provider_unavailable',
            message: 'Identity provider is unavailable. Try again later.',
          },
        },
        { ok: false, status: 503 },
      ),
    );

  render(<App />);

  await screen.findByText('Signed out');
  const signInButton = screen.getByRole('button', { name: /^sign in$/i });
  expect(signInButton).toBeEnabled();
  fireEvent.click(signInButton);

  await waitFor(() => {
    expect(global.fetch).toHaveBeenLastCalledWith(
      '/api/v1/session/sign-in',
      expect.objectContaining({
        body: JSON.stringify({ audience: 'staff', return_path: '/' }),
        credentials: 'same-origin',
        method: 'POST',
      }),
    );
  });
  expect(await screen.findByRole('button', { name: /retry/i })).toBeEnabled();
});
