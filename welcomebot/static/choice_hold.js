/**Dwell timer for a valid gauge zone, plus an idle reset.*/

export class ChoiceHold {
  /**
   * @param {{ holdMs: number, idleMs: number }} timing
   */
  constructor(timing) {
    this._holdMs = timing.holdMs;
    this._idleMs = timing.idleMs;
    this._activeZone = 0;
    this._startedAt = 0;
    this._lockedZone = 0;
    this._idleSince = null;
  }

  /**Drop the current dwell and any locked choice.*/
  reset() {
    this._activeZone = 0;
    this._startedAt = 0;
    this._lockedZone = 0;
    this._idleSince = null;
  }

  /**
   * @param {number} zone 0 when the arm is in rest or missing
   * @param {number} nowMs
   */
  note(zone, nowMs) {
    if (zone <= 0) {
      return this._noteIdle(nowMs);
    }
    return this._noteZone(zone, nowMs);
  }

  _noteIdle(nowMs) {
    this._activeZone = 0;
    this._startedAt = 0;
    if (this._idleSince == null) {
      this._idleSince = nowMs;
    }
    const idleFor = nowMs - this._idleSince;
    let restarted = false;
    if (idleFor >= this._idleMs && this._lockedZone !== 0) {
      this._lockedZone = 0;
      this._idleSince = nowMs;
      restarted = true;
    }
    return {
      progress: 0,
      holdingZone: 0,
      lockedZone: this._lockedZone,
      justLocked: false,
      restarted,
    };
  }

  _noteZone(zone, nowMs) {
    this._idleSince = null;
    if (zone !== this._activeZone) {
      this._activeZone = zone;
      this._startedAt = nowMs;
      if (this._lockedZone !== 0 && this._lockedZone !== zone) {
        this._lockedZone = 0;
      }
    }
    const elapsed = nowMs - this._startedAt;
    const progress = Math.min(1, elapsed / this._holdMs);
    let justLocked = false;
    if (progress >= 1 && this._lockedZone !== zone) {
      this._lockedZone = zone;
      justLocked = true;
    }
    const shown = this._lockedZone === zone ? 1 : progress;
    return {
      progress: shown,
      holdingZone: zone,
      lockedZone: this._lockedZone,
      justLocked,
      restarted: false,
    };
  }
}
