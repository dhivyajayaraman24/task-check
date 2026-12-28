import { useEffect, useState } from "react";

import previewContract from "./preview-contract.cjs";

const { getHealthRequestOptions, getHealthState, statusText } = previewContract;

function App() {
  const [health, setHealth] = useState({ state: "idle", correlationId: "" });

  useEffect(() => {
    let isMounted = true;

    async function loadHealth() {
      try {
        const response = await fetch("/api/health", getHealthRequestOptions());
        const payload = await response.json();

        if (!isMounted) {
          return;
        }

        setHealth({
          state: getHealthState(response.ok, payload),
          correlationId: response.headers.get("x-correlation-id") ?? ""
        });
      } catch {
        if (isMounted) {
          setHealth({ state: "error", correlationId: "" });
        }
      }
    }

    loadHealth();

    return () => {
      isMounted = false;
    };
  }, []);

  return (
    <main className="app-shell">
      <section className="status-panel" aria-labelledby="preview-title">
        <p className="eyebrow">Pulse Fit</p>
        <h1 id="preview-title">Preview runtime</h1>
        <p className="summary">
          React is running through Vite and checking the same-origin API route.
        </p>
        <dl className="runtime-list">
          <div>
            <dt>API health</dt>
            <dd>{statusText[health.state]}</dd>
          </div>
          <div>
            <dt>Route</dt>
            <dd>/api/health</dd>
          </div>
          <div>
            <dt>Correlation ID</dt>
            <dd>{health.correlationId || "Pending"}</dd>
          </div>
        </dl>
      </section>
    </main>
  );
}

export default App;
