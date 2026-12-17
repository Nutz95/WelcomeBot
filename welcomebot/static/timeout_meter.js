/**Thin countdown bar for the reading time and the auto-restart.*/

export class TimeoutMeter {
  /**Bind the meter placed under the camera previews.*/

  constructor() {
    this._root = document.getElementById("session-timeout");
    this._label = document.getElementById("session-timeout-label");
    this._fill = document.getElementById("session-timeout-fill");
    this._key = "";
  }

  /**Draw the active countdown; hide the meter when none runs.*/
  render(snapshot) {
    const active = snapshot.timeout_kind !== "" && snapshot.timeout_total_sec > 0;
    this._root.hidden = !active;
    if (!active) {
      this._key = "";
      return;
    }
    const percent = Math.max(
      0,
      Math.min(100, Math.round((snapshot.timeout_remaining_sec / snapshot.timeout_total_sec) * 100)),
    );
    const label = snapshot.timeout_kind === "reading"
      ? snapshot.timeout_reading_label
      : snapshot.timeout_idle_label;
    const key = `${snapshot.timeout_kind}:${percent}:${label}`;
    if (key === this._key) {
      return;
    }
    this._key = key;
    this._label.textContent = label;
    this._fill.style.width = `${percent}%`;
    this._fill.classList.toggle("session-timeout__fill--reading", snapshot.timeout_kind === "reading");
  }
}
