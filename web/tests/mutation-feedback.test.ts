import assert from "node:assert/strict";
import test from "node:test";

import { saveThenRefresh } from "../lib/mutation-feedback.ts";

test("successful mutation stays successful when the follow-up refresh fails", async () => {
  const saved = { id: "application-1", status: "applied" };
  let successNotice: string | null = null;
  let refreshCalls = 0;

  const outcome = await saveThenRefresh(
    async () => saved,
    (result) => { successNotice = `Application ${result.id} saved`; },
    async () => {
      refreshCalls += 1;
      throw new Error("Dashboard temporarily unavailable");
    },
  );

  assert.deepEqual(outcome, { result: saved, refreshed: false });
  assert.equal(successNotice, "Application application-1 saved");
  assert.equal(refreshCalls, 1);
});

test("failed mutation does not run refresh or show a saved notice", async () => {
  let successNotice: string | null = null;
  let refreshCalls = 0;

  await assert.rejects(
    saveThenRefresh(
      async () => { throw new Error("Application rejected"); },
      () => { successNotice = "Saved"; },
      async () => { refreshCalls += 1; },
    ),
    /Application rejected/,
  );

  assert.equal(successNotice, null);
  assert.equal(refreshCalls, 0);
});
