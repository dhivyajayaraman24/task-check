const fs = require("node:fs");
const path = require("node:path");

const {
  getHealthRequestOptions,
  getHealthState,
  statusText
} = require("../src/preview-contract.cjs");

describe("Preview contract", () => {
  test("AC-001 The preview manifest starts both processes and proxies /api/health", () => {
    // run_id: f0e810620e5f4c3fbe343dda1c73dcd8; task_id: TASK-001;
    // AC-001 verifies manifest process entries and same-origin API proxy configuration.
    const workspacePath = path.resolve(__dirname, "..", "..");
    const manifest = JSON.parse(
      fs.readFileSync(path.join(workspacePath, "buildiq.preview.json"), "utf8")
    );
    const packageJson = JSON.parse(
      fs.readFileSync(path.join(workspacePath, "frontend", "package.json"), "utf8")
    );
    const viteConfig = fs.readFileSync(
      path.join(workspacePath, "frontend", "vite.config.js"),
      "utf8"
    );

    expect(manifest).toEqual({
      version: 1,
      showLoginCredentials: false,
      processes: [
        {
          type: "fastapi",
          workdir: "backend",
          entrypoint: "api.main:app",
          healthPath: "/api/health"
        },
        {
          type: "react",
          workdir: "frontend"
        }
      ]
    });
    expect(packageJson.scripts.dev).toContain("vite");
    expect(viteConfig).toContain('"/api"');
    expect(viteConfig).toContain("API_PROXY_TARGET");
  });

  test("AC-001 The frontend health runtime uses same-origin /api semantics", () => {
    // run_id: f0e810620e5f4c3fbe343dda1c73dcd8; task_id: TASK-001;
    // AC-001 verifies the React runtime maps /api/health responses into preview status.
    expect(getHealthRequestOptions()).toEqual({
      headers: {
        Accept: "application/json"
      }
    });
    expect(getHealthState(true, { status: "ok" })).toBe("ok");
    expect(getHealthState(true, { status: "degraded" })).toBe("error");
    expect(statusText.ok).toBe("API ready");
  });
});
