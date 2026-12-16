/**Shared /api/gesture poller for the attract page.*/

export class GesturePoll {
  /**Fan one pose payload out to every subscriber.*/

  constructor(intervalMs = 100) {
    this._intervalMs = intervalMs;
    this._listeners = new Set();
    this._timer = 0;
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
    this._timer = window.setInterval(() => {
      this._tick();
    }, this._intervalMs);
  }

  async _tick() {
    try {
      const response = await fetch("/api/gesture", { cache: "no-store" });
      if (!response.ok) {
        return;
      }
      const payload = await response.json();
      for (const listener of this._listeners) {
        listener(payload);
      }
    } catch (_error) {
      // Camera MQTT can drop for a moment; keep the last payload.
    }
  }
}
