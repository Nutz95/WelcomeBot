/**Shared /api/gesture poller for the attract page.*/

export class GesturePoll {
  /**Fan one pose payload out to every subscriber without stacking fetches.*/

  constructor(intervalMs = 200) {
    this._intervalMs = Math.max(50, intervalMs);
    this._listeners = new Set();
    this._timer = 0;
    this._inflight = false;
    this._sinceFrame = 0;
  }

  /**Register a listener; returns an unsubscribe function.*/
  subscribe(listener) {
    this._listeners.add(listener);
    return () => this._listeners.delete(listener);
  }

  /**Start the interval poll loop.*/
  start() {
    if (this._timer) {
      return;
    }
    this._tick();
    this._timer = window.setInterval(() => {
      this._tick();
    }, this._intervalMs);
  }

  async _tick() {
    if (this._inflight) {
      return;
    }
    this._inflight = true;
    try {
      const response = await fetch(
        `/api/gesture?since_frame=${this._sinceFrame}`,
        { cache: "no-store" },
      );
      if (!response.ok) {
        return;
      }
      const payload = await response.json();
      if (typeof payload.frame_id === "number" && payload.frame_id > 0) {
        this._sinceFrame = payload.frame_id;
      }
      for (const listener of this._listeners) {
        listener(payload);
      }
    } catch (_error) {
      // Camera MQTT can drop for a moment; keep the last payload.
    } finally {
      this._inflight = false;
    }
  }
}
