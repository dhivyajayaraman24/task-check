import { useEffect, useMemo, useRef, useState } from 'react';

const workspaceCopy = {
  member: {
    title: 'Member app',
    route: '/member',
    rail: ['Today', 'Plan', 'Renewal', 'Messages'],
    summary: [
      { label: 'Next class', value: 'Strength Circuit', tone: 'ready' },
      { label: 'Membership', value: 'Active', tone: 'success' },
      { label: 'Check-ins', value: '9 this month', tone: 'neutral' },
    ],
    rows: [
      ['Mon', '7:30 AM', 'Strength Circuit', 'Booked'],
      ['Wed', '6:00 PM', 'Mobility Reset', 'Waitlist open'],
      ['Sat', '9:00 AM', 'Endurance Build', 'Booked'],
    ],
  },
  staff: {
    title: 'Staff console',
    route: '/staff',
    rail: ['Front desk', 'Classes', 'Members', 'Tasks'],
    summary: [
      { label: 'Arrivals', value: '34 expected', tone: 'ready' },
      { label: 'Open tasks', value: '6', tone: 'warning' },
      { label: 'Branch', value: 'North Loop', tone: 'neutral' },
    ],
    rows: [
      ['8:00 AM', 'Front desk handoff', 'Jordan Lee', 'Ready'],
      ['10:30 AM', 'Equipment check', 'Avery Patel', 'Open'],
      ['2:00 PM', 'Renewal follow-up', 'Riley Stone', 'Due today'],
    ],
  },
  portal: {
    title: 'Manager portal',
    route: '/portal',
    rail: ['Overview', 'Branches', 'Reconciliation', 'Audit log'],
    summary: [
      { label: 'Branches', value: '3 active', tone: 'ready' },
      { label: 'Reconciliation', value: 'On track', tone: 'success' },
      { label: 'Exceptions', value: '4 to review', tone: 'warning' },
    ],
    rows: [
      ['North Loop', 'Renewals', '2 exceptions', 'Review'],
      ['West Market', 'Class capacity', 'Stable', 'Monitor'],
      ['Lakeview', 'Inventory sync', '1 exception', 'Review'],
    ],
  },
};

const managerRoles = new Set(['branch_manager', 'head_office', 'finance', 'ops']);
const staffRoles = new Set(['front_desk', 'trainer']);

export function resolveWorkspace(session) {
  const roles = new Set(session?.roles || []);
  if ([...roles].some((role) => managerRoles.has(role))) {
    return {
      key: 'portal',
      ...workspaceCopy.portal,
    };
  }
  if ([...roles].some((role) => staffRoles.has(role))) {
    return {
      key: 'staff',
      ...workspaceCopy.staff,
    };
  }
  return {
    key: 'member',
    ...workspaceCopy.member,
  };
}

function formatRole(role) {
  return role
    .split('_')
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(' ');
}

function AccountDialog({ onClose, session, workspace }) {
  const closeButtonRef = useRef(null);

  useEffect(() => {
    closeButtonRef.current?.focus();
    const handleKeyDown = (event) => {
      if (event.key === 'Escape') {
        onClose();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [onClose]);

  return (
    <div className="dialog-backdrop" role="presentation">
      <section
        aria-labelledby="account-dialog-title"
        aria-modal="true"
        className="dialog-panel"
        role="dialog"
      >
        <div>
          <p className="eyebrow">Session</p>
          <h2 id="account-dialog-title">Workspace access</h2>
        </div>
        <dl className="session-list">
          <div>
            <dt>Signed in as</dt>
            <dd>{session.subject}</dd>
          </div>
          <div>
            <dt>Workspace</dt>
            <dd>{workspace.title}</dd>
          </div>
          <div>
            <dt>Roles</dt>
            <dd>{session.roles.map(formatRole).join(', ')}</dd>
          </div>
        </dl>
        <button
          className="button button-primary"
          onClick={onClose}
          ref={closeButtonRef}
          type="button"
        >
          Close
        </button>
      </section>
    </div>
  );
}

export function Workspace({ appState, onSignOut, session }) {
  const [activeNav, setActiveNav] = useState(0);
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const accountButtonRef = useRef(null);
  const workspace = useMemo(() => resolveWorkspace(session), [session]);

  useEffect(() => {
    const clearPrivateState = () => {
      setActiveNav(0);
      setIsDialogOpen(false);
    };
    window.addEventListener('pulsefit:clear-private-state', clearPrivateState);
    return () => window.removeEventListener('pulsefit:clear-private-state', clearPrivateState);
  }, []);

  const handleDialogClose = () => {
    setIsDialogOpen(false);
    accountButtonRef.current?.focus();
  };

  const handleSignOut = () => {
    onSignOut();
    window.location.assign('/');
  };

  return (
    <>
      <a className="skip-link" href="#main-content">
        Skip to workspace
      </a>
      <div className={`app-shell theme-${workspace.key}`}>
        <header className="brand-header">
          <div>
            <p className="eyebrow">Pulse Fit</p>
            <h1>{workspace.title}</h1>
          </div>
          <div className="header-actions">
            <span className="status-badge status-ready" role="status">
              {appState.status === 'signed-in' ? 'Signed in' : 'Connecting'}
            </span>
            <button
              className="button button-secondary"
              onClick={() => setIsDialogOpen(true)}
              ref={accountButtonRef}
              type="button"
            >
              Account
            </button>
            <button className="button button-secondary" onClick={handleSignOut} type="button">
              Sign out
            </button>
          </div>
        </header>
        <div className="workspace-layout">
          <aside className="workspace-rail">
            <nav aria-label={`${workspace.title} navigation`} className="rail-nav">
              {workspace.rail.map((item, index) => (
                <button
                  aria-current={activeNav === index ? 'page' : undefined}
                  className="rail-link"
                  key={item}
                  onClick={() => setActiveNav(index)}
                  type="button"
                >
                  {item}
                </button>
              ))}
            </nav>
          </aside>
          <main className="workspace-main" id="main-content">
            <section className="workspace-panel" aria-labelledby="home-title">
              <div className="section-heading">
                <div>
                  <p className="eyebrow">Home</p>
                  <h2 id="home-title">{workspace.rail[activeNav]}</h2>
                </div>
                <span className="status-badge status-neutral">
                  {session.branch_ids.length || 1} branch access
                </span>
              </div>
              <div className="summary-grid">
                {workspace.summary.map((item) => (
                  <article className="metric-card" key={item.label}>
                    <span className={`status-dot status-${item.tone}`}>{item.tone}</span>
                    <h3>{item.label}</h3>
                    <p>{item.value}</p>
                  </article>
                ))}
              </div>
              <div className="table-panel" tabIndex="0">
                <table>
                  <caption>{workspace.title} activity</caption>
                  <thead>
                    <tr>
                      <th scope="col">Area</th>
                      <th scope="col">Time</th>
                      <th scope="col">Focus</th>
                      <th scope="col">Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {workspace.rows.map((row) => (
                      <tr key={row.join('-')}>
                        {row.map((cell) => (
                          <td key={cell}>{cell}</td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          </main>
        </div>
      </div>
      {isDialogOpen ? (
        <AccountDialog onClose={handleDialogClose} session={session} workspace={workspace} />
      ) : null}
    </>
  );
}
