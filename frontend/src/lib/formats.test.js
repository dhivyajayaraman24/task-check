import { describe, expect, test } from "@jest/globals";

import { date, dateTime, period } from "./formats.js";

describe("shared formats", () => {
  test("AC-004 date formats 2026-01-04 as Jan 4, 2026", () => {
    // run_id: f0e810620e5f4c3fbe343dda1c73dcd8; task_id: TASK-003;
    // AC-004 verifies date-only formatting for a 2026 membership date.
    expect(date("2026-01-04")).toBe("Jan 4, 2026");
  });

  test("AC-004 date formats 2027-01-04 as Jan 4, 2027", () => {
    // run_id: f0e810620e5f4c3fbe343dda1c73dcd8; task_id: TASK-003;
    // AC-004 verifies date-only formatting for a 2027 membership date.
    expect(date("2027-01-04")).toBe("Jan 4, 2027");
  });

  test("AC-004 dateTime formats UTC explicitly without timezone drift", () => {
    // run_id: f0e810620e5f4c3fbe343dda1c73dcd8; task_id: TASK-003;
    // AC-004 verifies UTC date-time formatting for hosted checkout and class times.
    expect(dateTime(1799055000000)).toBe("Jan 4, 2027, 9:30 AM UTC");
  });

  test("AC-004 period formats quarter and year", () => {
    // run_id: f0e810620e5f4c3fbe343dda1c73dcd8; task_id: TASK-003;
    // AC-004 verifies quarterly reporting period formatting.
    expect(period([2027, 1])).toBe("Q1 2027");
  });
});
