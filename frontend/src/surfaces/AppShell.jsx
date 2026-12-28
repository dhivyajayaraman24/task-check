/* eslint-disable no-unused-vars -- The pinned ESLint config does not count JSX component references. */
import { useEffect, useMemo, useState } from "react";

import { accountRoutes, getMe } from "../lib/apiClient.js";
import { date, dateTime, period } from "../lib/formats.js";
import {
  Button,
  Dialog,
  EmptyState,
  ErrorMessage,
  FiltersBar,
  Icon,
  MetricCard,
  Notice,
  Panel,
  Table,
  Tabs,
  Tag
} from "../components/ui/index.jsx";

const managementNav = [
  { label: "Memberships", path: "/portal/memberships" },
  { label: "Plans", path: "/portal/plans", centralOnly: true },
  { label: "Class sessions", path: "/portal/class-sessions" },
  { label: "Attendance", path: "/portal/attendance" },
  { label: "Migration review", path: "/portal/migration-review" }
];

const memberNav = [
  { label: "Membership", path: "/member/membership" },
  { label: "Classes", path: "/member/classes" },
  { label: "Check-in QR", path: "/member/check-in-qr" }
];

const deskNav = [
  { label: "Scan QR", path: "/desk/scan-qr" },
  { label: "Member lookup", path: "/desk/member-lookup" }
];

const dialogs = {
  "cancel-booking": {
    actions: ["Keep booking"],
    body:
      "Cancel your booking for Mobility Flow at Harbor on Jan 6, 2027, 7:30 AM UTC? The spot will reopen and you’ll receive a cancellation email.",
    fields: [],
    primary: "Cancel booking",
    title: "Cancel booking"
  },
  "edit-capacity": {
    actions: ["Cancel"],
    fields: [{ id: "capacity", label: "Capacity", type: "number" }],
    primary: "Save capacity",
    title: "Edit capacity"
  },
  "edit-membership": {
    actions: ["Cancel"],
    fields: [
      { id: "member-name", label: "Member name", type: "text" },
      {
        id: "member-plan",
        label: "Plan",
        options: ["Flex Access", "Home Access", "All Access"],
        type: "select"
      },
      { id: "term-start", label: "Term starts", type: "date" },
      { id: "term-end", label: "Term ends", type: "date" }
    ],
    primary: "Save membership",
    title: "Edit membership"
  },
  "edit-plan": {
    actions: ["Cancel"],
    fields: [
      {
        id: "access-rule",
        label: "Branch access",
        options: ["Home branch", "Selected branches", "All branches"],
        type: "select"
      },
      { id: "allow-harbor", label: "Harbor", type: "checkbox" },
      { id: "allow-riverside", label: "Riverside", type: "checkbox" }
    ],
    primary: "Save plan",
    title: "Edit plan"
  },
  "hosted-checkout": {
    actions: ["Leave checkout"],
    body: "This one-time renewal uses hosted checkout. The gym does not collect or store card details.",
    fields: [],
    primary: null,
    title: "Hosted checkout"
  },
  "publish-class": {
    actions: ["Cancel"],
    fields: [
      { id: "class-name", label: "Class name", type: "text" },
      { id: "class-branch", label: "Branch", options: ["Harbor", "Riverside"], type: "select" },
      { id: "start-time", label: "Start date and time (UTC)", type: "datetime-local" },
      { id: "capacity", label: "Capacity", type: "number" }
    ],
    primary: "Publish class session",
    title: "Publish class session"
  }
};

function areaForPath(pathname) {
  if (pathname.startsWith("/member")) {
    return "member";
  }
  if (pathname.startsWith("/desk")) {
    return "desk";
  }
  return "portal";
}

function normalizePath(pathname) {
  if (pathname === "/" || pathname === "") {
    return "/portal/memberships";
  }
  return pathname;
}

function currentRole(me) {
  return me?.staff?.role ?? "";
}

function canSeeCentralOnly(me) {
  const role = currentRole(me);
  return role === "" || role === "central" || role === "central_management";
}

function ShellIcon() {
  return (
    <Icon>
      <path d="M12 3v18M5 8h14M7 16h10" />
    </Icon>
  );
}

function AreaIcon({ area }) {
  if (area === "member") {
    return (
      <Icon>
        <path d="M20 13c0 5-3.5 7-8 9-4.5-2-8-4-8-9V5l8-3 8 3z" />
        <path d="m9 12 2 2 4-4" />
      </Icon>
    );
  }
  if (area === "desk") {
    return (
      <Icon>
        <path d="M4 7V5a1 1 0 0 1 1-1h2m10 0h2a1 1 0 0 1 1 1v2m0 10v2a1 1 0 0 1-1 1h-2m-10 0H5a1 1 0 0 1-1-1v-2M7 12h10" />
      </Icon>
    );
  }
  return <ShellIcon />;
}

function routeTitle(pathname) {
  const item = [...managementNav, ...memberNav, ...deskNav].find((nav) => nav.path === pathname);
  return item?.label ?? "Memberships";
}

function AppLink({ activePath, children, onNavigate, to }) {
  const isActive = activePath === to;
  return (
    <a
      aria-current={isActive ? "page" : undefined}
      className="btn btn-ghost"
      href={to}
      onClick={(event) => {
        event.preventDefault();
        onNavigate(to);
      }}
    >
      {children}
    </a>
  );
}

function TopBar({ accountState, area }) {
  const contextLabel =
    accountState.me?.member?.display_name ??
    accountState.me?.staff?.display_name ??
    (accountState.status === "error" ? "Sign in" : "Account");

  return (
    <header className="nav topbar">
      <a className="skip" href="#main">
        Skip to content
      </a>
      <div className="brand">
        <span className="brand-mark">
          <AreaIcon area={area} />
        </span>
        <div className="brand-copy">
          <strong>Pulse Fit</strong>
          <small>{area === "member" ? "Member app" : area === "desk" ? "Front desk" : "Management portal"}</small>
        </div>
      </div>
      <div className="top-controls">
        <a className="btn btn-secondary" href={accountRoutes.recovery}>
          Recovery
        </a>
        <a className="btn btn-primary" href={accountRoutes.signIn}>
          {contextLabel}
        </a>
        <button aria-label="Theme" className="btn btn-secondary btn-icon" type="button">
          <ShellIcon />
        </button>
      </div>
    </header>
  );
}

function Sidebar({ accountState, activePath, area, onNavigate }) {
  const nav =
    area === "member" ? memberNav : area === "desk" ? deskNav : managementNav;
  const visibleNav = nav.filter((item) => !item.centralOnly || canSeeCentralOnly(accountState.me));
  const label =
    area === "member" ? "Member app" : area === "desk" ? "Front desk" : "Management portal";

  return (
    <aside className="sidebar">
      <p className="rail-label">{label}</p>
      <nav className="nav" aria-label={label}>
        {visibleNav.map((item) => (
          <AppLink activePath={activePath} key={item.path} onNavigate={onNavigate} to={item.path}>
            {item.label}
          </AppLink>
        ))}
      </nav>
      <div className="rail-foot">
        <AreaIcon area={area} />
        <span>{label}</span>
      </div>
    </aside>
  );
}

function DialogFields({ fields }) {
  return fields.map((field) => {
    if (field.type === "checkbox") {
      return (
        <label className="check" htmlFor={field.id} key={field.id}>
          <input id={field.id} type="checkbox" />
          {field.label}
        </label>
      );
    }

    if (field.type === "select") {
      return (
        <div className="field" key={field.id}>
          <label htmlFor={field.id}>{field.label}</label>
          <select className="input" id={field.id} required>
            {field.options.map((option) => (
              <option key={option}>{option}</option>
            ))}
          </select>
        </div>
      );
    }

    return (
      <div className="field" key={field.id}>
        <label htmlFor={field.id}>{field.label}</label>
        <input className="input" id={field.id} required type={field.type} />
      </div>
    );
  });
}

function SharedDialog({ dialogKey, onClose }) {
  const dialog = dialogs[dialogKey];
  if (!dialog) {
    return null;
  }

  return (
    <Dialog
      actions={dialog.actions.map((label) => ({ label }))}
      onClose={onClose}
      open={Boolean(dialogKey)}
      primaryAction={dialog.primary ? { label: dialog.primary, onClick: onClose } : null}
      title={dialog.title}
    >
      {dialog.fields.length > 0 ? (
        <form className="stack" onSubmit={(event) => event.preventDefault()}>
          <DialogFields fields={dialog.fields} />
          <p className="field-error" role="alert" />
        </form>
      ) : (
        <p className="dialog-body no-margin">{dialog.body}</p>
      )}
    </Dialog>
  );
}

function PageHead({ eyebrow, title, children }) {
  return (
    <header className="page-head">
      <div>
        <p className="eyebrow">{eyebrow}</p>
        <h1 id="screen-title" tabIndex="-1">
          {title}
        </h1>
        {children}
      </div>
    </header>
  );
}

function MembershipsSlot({ onOpenDialog }) {
  return (
    <section className="workspace stack gap-section" data-screen="memberships" aria-labelledby="screen-title">
      <PageHead eyebrow="Management portal" title="Memberships">
        <p>Review member records and maintain current membership terms.</p>
      </PageHead>
      <FiltersBar>
        <div className="field branch-field">
          <label htmlFor="branch">Branch</label>
          <select className="input" id="branch">
            <option>All branches</option>
            <option>Harbor</option>
            <option>Riverside</option>
          </select>
        </div>
        <Button onClick={() => onOpenDialog("edit-membership")} tone="secondary">
          Edit membership
        </Button>
      </FiltersBar>
      <Table
        columns={["Member", "Home branch", "Plan", "Term ends", "Status", "Action"]}
        label="Membership records"
      >
        <tr>
          <td colSpan="6">
            <EmptyState title="Membership records">Use the API-backed records in this slot.</EmptyState>
          </td>
        </tr>
      </Table>
    </section>
  );
}

function MembershipSlot({ onOpenDialog }) {
  return (
    <section className="workspace stack gap-section" data-screen="membership" aria-labelledby="screen-title">
      <PageHead eyebrow="Member app" title="Your membership">
        <p>Review your plan, check where you can train, and renew when you're ready.</p>
      </PageHead>
      <Notice tone="success">Active</Notice>
      <div className="cols">
        <Panel>
          <p className="card-kicker">Current membership</p>
          <div className="row between wrap">
            <h2>Flex Access</h2>
            <Tag tone="success">Active</Tag>
          </div>
          <h3 className="section-heading">Membership term</h3>
          <dl className="facts">
            <div>
              <dt>Term starts</dt>
              <dd>{date("2026-01-04")}</dd>
            </div>
            <div>
              <dt>Term ends</dt>
              <dd>{date("2027-01-04")}</dd>
            </div>
            <div>
              <dt>Period</dt>
              <dd>{period([2027, 1])}</dd>
            </div>
          </dl>
          <div className="row between wrap">
            <div>
              <h4 className="card-title">Manual renewal</h4>
              <p className="card-body">One-time payment. No automatic charges.</p>
            </div>
            <Button onClick={() => onOpenDialog("hosted-checkout")} tone="primary">
              Renew membership
            </Button>
          </div>
        </Panel>
        <aside className="quick-box stack">
          <Panel>
            <h2 className="card-title">Check in with your QR</h2>
            <Button tone="secondary">Show check-in QR</Button>
          </Panel>
          <Panel>
            <h2 className="card-title">Where you can train</h2>
            <div className="row wrap">
              <Tag tone="accent">Harbor</Tag>
              <Tag tone="accent">Riverside</Tag>
            </div>
          </Panel>
        </aside>
      </div>
    </section>
  );
}

function ScanQrSlot() {
  return (
    <section className="workspace stack gap-section" data-screen="scan-qr" aria-labelledby="screen-title">
      <PageHead eyebrow="Front desk" title="Scan QR">
        <p>Scan a member's code to verify access and record arrival.</p>
      </PageHead>
      <div className="cols">
        <Panel className="quick-box">
          <p className="card-kicker">QR check-in</p>
          <h2 className="card-title">Scan member code</h2>
          <div className="scan-frame">
            <Icon>
              <path d="M4 7V5a1 1 0 0 1 1-1h2m10 0h2a1 1 0 0 1 1 1v2m0 10v2a1 1 0 0 1-1 1h-2m-10 0H5a1 1 0 0 1-1-1v-2M7 12h10" />
            </Icon>
          </div>
          <div className="actions">
            <Button tone="primary">Scan QR</Button>
            <Button tone="secondary">Look up member</Button>
          </div>
        </Panel>
        <Panel>
          <h2 className="card-title">Ready to verify</h2>
          <p className="card-body">The eligibility result and check-in confirmation appear here after a scan.</p>
        </Panel>
      </div>
    </section>
  );
}

function RouteSlot({ onOpenDialog, pathname }) {
  if (pathname === "/portal/memberships") {
    return <MembershipsSlot onOpenDialog={onOpenDialog} />;
  }
  if (pathname === "/member/membership") {
    return <MembershipSlot onOpenDialog={onOpenDialog} />;
  }
  if (pathname === "/desk/scan-qr") {
    return <ScanQrSlot />;
  }
  if (pathname === "/portal/plans") {
    return (
      <GenericSlot
        actions={[{ label: "Edit plan", key: "edit-plan" }]}
        eyebrow="Management portal"
        onOpenDialog={onOpenDialog}
        title="Plans"
      />
    );
  }
  if (pathname === "/portal/class-sessions") {
    return (
      <GenericSlot
        actions={[
          { label: "Publish class session", key: "publish-class" },
          { label: "Edit capacity", key: "edit-capacity" }
        ]}
        eyebrow="Management portal"
        onOpenDialog={onOpenDialog}
        title="Class sessions"
      />
    );
  }
  if (pathname === "/member/classes") {
    return (
      <GenericSlot
        actions={[{ label: "Cancel booking", key: "cancel-booking" }]}
        eyebrow="Member app"
        onOpenDialog={onOpenDialog}
        title="Classes"
      />
    );
  }

  return <GenericSlot eyebrow={areaForPath(pathname) === "desk" ? "Front desk" : "Management portal"} title={routeTitle(pathname)} />;
}

function GenericSlot({ actions = [], eyebrow, onOpenDialog = () => {}, title }) {
  return (
    <section className="workspace stack gap-section" aria-labelledby="screen-title">
      <PageHead eyebrow={eyebrow} title={title}>
        <p>Route slot</p>
      </PageHead>
      <Panel>
        <Tabs tabs={["Overview", "Activity"]} />
        <div className="cards three">
          <MetricCard label="Status" value="Ready" />
          <MetricCard label="Date" value={dateTime(1799055000000)} />
          <MetricCard label="Period" value={period([2027, 1])} />
        </div>
        <div className="actions">
          {actions.map((action) => (
            <Button key={action.key} onClick={() => onOpenDialog(action.key)} tone="primary">
              {action.label}
            </Button>
          ))}
        </div>
      </Panel>
    </section>
  );
}

export default function AppShell() {
  const [pathname, setPathname] = useState(() => normalizePath(window.location.pathname));
  const [dialogKey, setDialogKey] = useState("");
  const [accountState, setAccountState] = useState({ me: null, status: "loading" });

  useEffect(() => {
    const controller = new AbortController();
    getMe({ signal: controller.signal })
      .then((me) => setAccountState({ me, status: "ready" }))
      .catch(() => setAccountState({ me: null, status: "error" }));
    return () => controller.abort();
  }, []);

  useEffect(() => {
    const onPopState = () => setPathname(normalizePath(window.location.pathname));
    window.addEventListener("popstate", onPopState);
    return () => window.removeEventListener("popstate", onPopState);
  }, []);

  const area = useMemo(() => areaForPath(pathname), [pathname]);

  function navigate(to) {
    window.history.pushState({}, "", to);
    setPathname(to);
  }

  return (
    <>
      <TopBar accountState={accountState} area={area} />
      <div className="app">
        <Sidebar accountState={accountState} activePath={pathname} area={area} onNavigate={navigate} />
        <main id="main">
          {accountState.status === "error" ? (
            <div className="workspace">
              <ErrorMessage>Account context is unavailable.</ErrorMessage>
            </div>
          ) : null}
          <RouteSlot onOpenDialog={setDialogKey} pathname={pathname} />
        </main>
      </div>
      <SharedDialog dialogKey={dialogKey} onClose={() => setDialogKey("")} />
    </>
  );
}
