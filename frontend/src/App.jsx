import { useCallback, useEffect, useMemo, useRef, useState } from 'react';

import {
  AdapterUnavailableError,
  areDevFixturesEnabled,
  clearDevFixture,
  fetchCurrentSession,
  getStoredDevFixture,
  signIn,
  storeDevFixture,
} from './api/client.js';
import { Workspace, resolveWorkspace } from './ui/Workspace.jsx';

const syntheticSignInOptions = [
  {
    id: 'member',
    label: 'Member sign in',
    audience: 'member',
    fixture: 'member',
  },
  {
    id: 'staff',
    label: 'Staff sign in',
    audience: 'staff',
    fixture: 'staff',
  },
  {
    id: 'manager',
    label: 'Manager sign in',
    audience: 'staff',
    fixture: 'manager',
  },
];

const productionSignInOptions = [
  {
    id: 'default',
    label: 'Sign in',
    audience: 'staff',
    fixture: null,
  },
];

function getSignInOptions() {
  return areDevFixturesEnabled() ? syntheticSignInOptions : productionSignInOptions;
}

function getReturnPath() {
  const path = window.location.pathname || '/';
  const search = window.location.search || '';
  return `${path}${search}`.startsWith('/auth') ? '/' : `${path}${search}`;
}

export function normalizeError(error) {
  if (error instanceof AdapterUnavailableError) {
    return {
      kind: 'unavailable',
      message: error.message,
      retry: true,
    };
  }
  if (error?.status === 401) {
    return {
      kind: 'signed-out',
      message: 'Sign in to continue to Pulse Fit.',
      retry: false,
    };
  }
  return {
    kind: 'unavailable',
    message: 'Pulse Fit is unavailable right now.',
    retry: true,
  };
}

export function SignInScreen({ error, isBusy, onSignIn, onRetry, lastOptionId }) {
  return (
    <main className="auth-shell" id="main-content">
      <section className="auth-panel" aria-labelledby="auth-title">
        <p className="eyebrow">Pulse Fit</p>
        <h1 id="auth-title">Sign in to your workspace</h1>
        <p className="lede">
          Continue with the workspace assigned by your account. Pulse Fit uses the
          server session to open member, staff, and manager areas.
        </p>
        {error ? (
          <div
            className={`notice notice-${error.kind}`}
            role={error.retry ? 'alert' : 'status'}
            aria-live="polite"
          >
            <strong>{error.retry ? 'Connection issue' : 'Signed out'}</strong>
            <span>{error.message}</span>
            {error.retry ? (
              <button className="button button-secondary" type="button" onClick={onRetry}>
                Retry
              </button>
            ) : null}
          </div>
        ) : null}
        <div className="signin-actions" aria-live="polite">
          {getSignInOptions().map((option) => (
            <button
              className="button button-primary"
              disabled={isBusy}
              key={option.id}
              onClick={() => onSignIn(option)}
              type="button"
            >
              {isBusy && lastOptionId === option.id ? 'Connecting' : option.label}
            </button>
          ))}
        </div>
        {areDevFixturesEnabled() ? (
          <p className="form-hint">
            The local preview buttons use isolated synthetic sessions; production
            sign-in is created by the backend identity adapter.
          </p>
        ) : null}
      </section>
    </main>
  );
}

export default function App() {
  const [session, setSession] = useState(null);
  const [status, setStatus] = useState('loading');
  const [error, setError] = useState(null);
  const [lastOption, setLastOption] = useState(null);
  const previousSubject = useRef(null);

  const loadSession = useCallback(async () => {
    setStatus('loading');
    setError(null);
    try {
      const nextSession = await fetchCurrentSession();
      setSession(nextSession);
      setStatus('signed-in');
    } catch (caughtError) {
      setSession(null);
      setStatus(caughtError?.status === 401 ? 'signed-out' : 'unavailable');
      setError(normalizeError(caughtError));
    }
  }, []);

  useEffect(() => {
    loadSession();
  }, [loadSession]);

  useEffect(() => {
    if (!session) {
      previousSubject.current = null;
      return;
    }
    if (previousSubject.current && previousSubject.current !== session.subject) {
      window.dispatchEvent(new CustomEvent('pulsefit:clear-private-state'));
    }
    previousSubject.current = session.subject;
  }, [session]);

  useEffect(() => {
    if (!session) {
      return;
    }
    const workspace = resolveWorkspace(session);
    if (window.location.pathname !== workspace.route) {
      window.history.replaceState({}, '', workspace.route);
    }
  }, [session]);

  const handleSignIn = useCallback(
    async (option) => {
      setStatus('signing-in');
      setError(null);
      setLastOption(option);
      clearDevFixture();
      try {
        const startedSession = await signIn({
          audience: option.audience,
          returnPath: getReturnPath(),
        });
        if (areDevFixturesEnabled() && option.fixture) {
          storeDevFixture(option.fixture);
          await loadSession();
          return;
        }
        window.location.assign(startedSession.authorization_url);
      } catch (caughtError) {
        clearDevFixture();
        setStatus('unavailable');
        setError(normalizeError(caughtError));
      }
    },
    [loadSession],
  );

  const handleRetry = useCallback(async () => {
    const fixture = getStoredDevFixture();
    if (lastOption || fixture) {
      await handleSignIn(
        lastOption ||
          getSignInOptions().find((option) => option.fixture === fixture) ||
          getSignInOptions()[0],
      );
      return;
    }
    await loadSession();
  }, [handleSignIn, lastOption, loadSession]);

  const appState = useMemo(
    () => ({
      isBusy: status === 'loading' || status === 'signing-in',
      status,
    }),
    [status],
  );

  if (session) {
    return <Workspace appState={appState} onSignOut={clearDevFixture} session={session} />;
  }

  return (
    <>
      <a className="skip-link" href="#main-content">
        Skip to workspace
      </a>
      <SignInScreen
        error={error}
        isBusy={appState.isBusy}
        lastOptionId={lastOption?.id}
        onRetry={handleRetry}
        onSignIn={handleSignIn}
      />
    </>
  );
}
