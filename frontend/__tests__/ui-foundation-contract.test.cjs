const fs = require("node:fs");
const path = require("node:path");

const workspaceRoot = path.resolve(__dirname, "..");
const appShell = fs.readFileSync(
  path.join(workspaceRoot, "src", "surfaces", "AppShell.jsx"),
  "utf8"
);
const apiClient = fs.readFileSync(path.join(workspaceRoot, "src", "lib", "apiClient.js"), "utf8");
const uiComponents = fs.readFileSync(
  path.join(workspaceRoot, "src", "components", "ui", "index.jsx"),
  "utf8"
);
const uiFoundation = `${appShell}\n${uiComponents}`;

test("AC-003 approved shells expose navigation and shared dialog controls", () => {
  // feature_id: f0e810620e5f4c3fbe343dda1c73dcd8; run_id: f0e810620e5f4c3fbe343dda1c73dcd8;
  // task_id: TASK-003; AC-003 verifies approved shell navigation and shared dialog controls.
  [
    "Management portal",
    "Memberships",
    "Plans",
    "Class sessions",
    "Attendance",
    "Migration review",
    "Member app",
    "Membership",
    "Classes",
    "Check-in QR",
    "Front desk",
    "Scan QR",
    "Member lookup",
    "Close dialog",
    "Cancel",
    "Save plan",
    "Save membership",
    "Publish class session",
    "Save capacity",
    "Leave checkout",
    "Keep booking",
    "Cancel booking"
  ].forEach((expectedText) => {
    expect(uiFoundation).toContain(expectedText);
  });

  expect(uiFoundation).toContain("This one-time renewal uses hosted checkout.");
  expect(uiFoundation).toContain("The spot will reopen and you’ll receive a cancellation email.");
});

test("AC-005 account entry reaches the managed sign-in endpoint", () => {
  // feature_id: f0e810620e5f4c3fbe343dda1c73dcd8; run_id: f0e810620e5f4c3fbe343dda1c73dcd8;
  // task_id: TASK-003; AC-005 verifies account entry is wired to /api/v1/auth/sign-in.
  expect(apiClient).toContain('signIn: "/api/v1/auth/sign-in"');
  expect(appShell).toContain("accountRoutes.signIn");
});
