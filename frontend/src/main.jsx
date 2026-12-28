import { StrictMode, createElement } from "react";
import { createRoot } from "react-dom/client";

import App from "./App.jsx";
import "./styles/tokens.css";
import "./styles/components.css";
import "./styles/app.css";

if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("/service-worker.js").catch(() => {});
  });
}

createRoot(document.getElementById("root")).render(
  createElement(StrictMode, null, createElement(App))
);
