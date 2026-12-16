import assert from "node:assert/strict";
import test from "node:test";

import { ChoiceHold } from "./choice_hold.js";

test("a zone locks after the hold and a change resets the bar", () => {
  const hold = new ChoiceHold({ holdMs: 3000, idleMs: 5000 });
  assert.equal(hold.note(1, 0).progress, 0);
  assert.equal(hold.note(1, 1500).progress, 0.5);
  const switched = hold.note(2, 1600);
  assert.equal(switched.progress, 0);
  assert.equal(switched.lockedZone, 0);
  const done = hold.note(2, 4600);
  assert.equal(done.justLocked, true);
  assert.equal(done.lockedZone, 2);
  assert.equal(done.progress, 1);
});

test("rest does not lock, and five seconds without an arm restarts", () => {
  const hold = new ChoiceHold({ holdMs: 3000, idleMs: 5000 });
  hold.note(1, 0);
  assert.equal(hold.note(1, 3000).lockedZone, 1);
  const left = hold.note(0, 3100);
  assert.equal(left.progress, 0);
  assert.equal(left.lockedZone, 1);
  assert.equal(left.restarted, false);
  const restart = hold.note(0, 8100);
  assert.equal(restart.restarted, true);
  assert.equal(restart.lockedZone, 0);
  assert.equal(hold.note(0, 8200).restarted, false);
});
