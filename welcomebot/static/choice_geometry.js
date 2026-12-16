/**Arm-angle sectors for the left-facing choice gauge.

Angle 0 is the horizon (arm straight out to the side). Positive is up,
negative is down, in degrees, clamped to the left semicircle [-90, 90].
The valid cone is the central 120°; the 30° caps are rest.
*/

export const HORIZON_LIMIT_DEG = 90;
export const VALID_HALF_DEG = 60;

/**
 * @param {number} angleDeg
 * @param {number} count 2, 3, or 4
 * @returns {number} 1-based zone, or 0 when the arm is in a rest cap
 */
export function zoneForAngle(angleDeg, count) {
  if (angleDeg > VALID_HALF_DEG || angleDeg < -VALID_HALF_DEG) {
    return 0;
  }
  const span = (VALID_HALF_DEG * 2) / count;
  const fromTop = VALID_HALF_DEG - angleDeg;
  let index = Math.floor(fromTop / span);
  if (index >= count) {
    index = count - 1;
  }
  if (index < 0) {
    index = 0;
  }
  return index + 1;
}

/**
 * @param {number} zone 1-based
 * @param {number} count
 * @returns {number} mid-sector angle, positive up
 */
export function sectorMidAngle(zone, count) {
  const span = (VALID_HALF_DEG * 2) / count;
  return VALID_HALF_DEG - (zone - 0.5) * span;
}

/**
 * @param {number} zone 1-based
 * @param {number} count
 * @returns {{ start: number, end: number }} start is the upper edge
 */
export function sectorEdges(zone, count) {
  const span = (VALID_HALF_DEG * 2) / count;
  const start = VALID_HALF_DEG - (zone - 1) * span;
  return { start, end: start - span };
}
