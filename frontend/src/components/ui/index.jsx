import { useEffect, useRef } from "react";

export function Icon({ children }) {
  return (
    <svg className="icon" viewBox="0 0 24 24" aria-hidden="true">
      {children}
    </svg>
  );
}

export function Button({
  children,
  tone = "secondary",
  icon = null,
  className = "",
  ...props
}) {
  const classes = ["btn", `btn-${tone}`, icon ? "btn-icon" : "", className]
    .filter(Boolean)
    .join(" ");

  return (
    <button className={classes} type="button" {...props}>
      {icon}
      {!icon ? children : null}
    </button>
  );
}

export function Tag({ children, tone = "neutral" }) {
  return <span className={`tag tag-${tone}`}>{children}</span>;
}

export function Panel({ children, className = "" }) {
  return <section className={`surface inset stack ${className}`.trim()}>{children}</section>;
}

export function FiltersBar({ children }) {
  return <div className="filters row wrap">{children}</div>;
}

export function Tabs({ tabs }) {
  return (
    <div className="tabs" role="tablist" aria-label="Section views">
      {tabs.map((tab, index) => (
        <button
          aria-selected={index === 0}
          className="btn btn-ghost"
          key={tab}
          role="tab"
          type="button"
        >
          {tab}
        </button>
      ))}
    </div>
  );
}

export function MetricCard({ label, value }) {
  return (
    <section className="card metric-card">
      <p className="card-kicker">{label}</p>
      <p className="metric-value">{value}</p>
    </section>
  );
}

export function Notice({ children, tone = "info" }) {
  const toneClass = tone === "info" ? "" : tone;
  return (
    <div className={`notice ${toneClass}`.trim()} role="status">
      {children}
    </div>
  );
}

export function ErrorMessage({ children }) {
  return (
    <div className="notice error" role="alert">
      {children}
    </div>
  );
}

export function EmptyState({ title, children }) {
  return (
    <section className="empty-state card">
      <h2 className="card-title">{title}</h2>
      <p className="card-body">{children}</p>
    </section>
  );
}

export function Table({ label, columns, children }) {
  return (
    <div className="table-wrap" tabIndex="0" role="region" aria-label={label}>
      <table className="table" aria-label={label}>
        <thead>
          <tr>
            {columns.map((column) => (
              <th key={column} scope="col">
                {column}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>{children}</tbody>
      </table>
    </div>
  );
}

export function Dialog({
  actions = [],
  children = null,
  onClose,
  open,
  primaryAction = null,
  title
}) {
  const dialogRef = useRef(null);

  useEffect(() => {
    const dialog = dialogRef.current;
    if (!dialog) {
      return;
    }

    if (open && !dialog.open) {
      dialog.showModal();
    }

    if (!open && dialog.open) {
      dialog.close();
    }
  }, [open]);

  return (
    <dialog
      aria-labelledby="dialog-title"
      className="dialog"
      onCancel={onClose}
      onClose={onClose}
      ref={dialogRef}
    >
      <div className="stack">
        <div className="row between">
          <h2 className="dialog-title no-margin" id="dialog-title" tabIndex="-1">
            {title}
          </h2>
          <Button
            aria-label="Close dialog"
            icon={
              <Icon>
                <path d="m18 6-12 12M6 6l12 12" />
              </Icon>
            }
            onClick={onClose}
            tone="secondary"
          >
            Close dialog
          </Button>
        </div>
        {children}
        <div className="dialog-actions">
          {actions.map((action) => (
            <Button key={action.label} onClick={action.onClick ?? onClose} tone="secondary">
              {action.label}
            </Button>
          ))}
          {primaryAction ? (
            <Button onClick={primaryAction.onClick} tone="primary">
              {primaryAction.label}
            </Button>
          ) : null}
        </div>
      </div>
    </dialog>
  );
}
