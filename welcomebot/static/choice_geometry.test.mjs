import assert from "node:assert/strict";
import test from "node:test";

import { sectorMidAngle, zoneForAngle } from "./choice_geometry.js";

test("rest caps are outside the 120 degree cone", () => {
  assert.equal(zoneForAngle(90, 4), 0);
  assert.equal(zoneForAngle(61, 4), 0);
  assert.equal(zoneForAngle(-61, 3), 0);
  assert.equal(zoneForAngle(-90, 2), 0);
});

test("four equal zones run from the top of the cone", () => {
  assert.equal(zoneForAngle(60, 4), 1);
  assert.equal(zoneForAngle(45, 4), 1);
  assert.equal(zoneForAngle(15, 4), 2);
  assert.equal(zoneForAngle(-15, 4), 3);
  assert.equal(zoneForAngle(-60, 4), 4);
});

test("two zones split the cone for a yes or no", () => {
  assert.equal(zoneForAngle(40, 2), 1);
  assert.equal(zoneForAngle(-40, 2), 2);
});

test("three zones stay inside the cone", () => {
  assert.equal(zoneForAngle(50, 3), 1);
  assert.equal(zoneForAngle(0, 3), 2);
  assert.equal(zoneForAngle(-50, 3), 3);
});

test("sector mids sit inside their zone", () => {
  for (const count of [2, 3, 4]) {
    for (let zone = 1; zone <= count; zone += 1) {
      assert.equal(zoneForAngle(sectorMidAngle(zone, count), count), zone);
    }
  }
});
