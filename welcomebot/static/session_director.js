import { FinishPanel } from "./finish_panel.js";
import { HistoryStrip } from "./history_strip.js";
import { LlmLampView } from "./llm_lamp.js";
import { StageCopy } from "./stage_copy.js";
import { TimeoutMeter } from "./timeout_meter.js";
import { WaitScreen } from "./wait_screen.js";

/**Poll the visit and push arm locks back to the host.*/

export class SessionDirector {
  /**Wire the gauge board to /api/session.*/

  constructor(board) {
    const root = document.documentElement;
    this._board = board;
    this._intervalMs = Number(root.dataset.sessionPollMs);
    this._stage = new StageCopy(
      document.getElementById("prompt-eyebrow"),
      document.getElementById("prompt-title"),
      document.getElementById("prompt-hints"),
    );
    this._history = new HistoryStrip(
      document.getElementById("talk-history-list"),
      root.dataset.historyEmpty || "",
    );
    this._lamp = new LlmLampView(document.getElementById("llm-lamp"));
    this._wait = new WaitScreen(document.getElementById("wait-screen"));
    this._finish = new FinishPanel();
    this._timeout = new TimeoutMeter();
    this._reset = document.getElementById("wait-reset");
    this._posting = false;
    this._polling = false;
    this._resetZone = 0;
    this._timer = 0;
    this._lastPulse = 0;
  }

  /**Start polling and accept arm locks.*/
  start() {
    this._board.onLocked((zone) => {
      this._choose(zone);
    });
    this._board.onZone(() => {
      this._pulse();
    });
    if (this._reset) {
      this._reset.addEventListener("click", () => {
        if (this._resetZone > 0) {
          this._choose(this._resetZone);
        }
      });
    }
    this._poll();
    this._timer = window.setInterval(() => {
      this._poll();
    }, this._intervalMs);
  }

  async _poll() {
    if (this._polling) {
      return;
    }
    this._polling = true;
    try {
      const response = await fetch("/api/session", { cache: "no-store" });
      if (response.ok) {
        this._apply(await response.json());
      }
    } finally {
      this._polling = false;
    }
  }

  async _choose(zone) {
    if (this._posting) {
      return;
    }
    this._posting = true;
    try {
      const response = await fetch("/api/session/choose", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ zone }),
      });
      if (response.ok) {
        this._apply(await response.json());
      }
    } finally {
      this._posting = false;
    }
  }

  _pulse() {
    const now = Date.now();
    if (now - this._lastPulse < 1000) {
      return;
    }
    this._lastPulse = now;
    void fetch("/api/session/activity", { method: "POST" });
  }

  _apply(snapshot) {
    const chips = Array.isArray(snapshot.choices) ? snapshot.choices : [];
    const reset = chips.find((chip) => chip.kind === "reset");
    this._resetZone = reset ? Number(reset.zone) : 0;
    this._stage.render(snapshot);
    this._history.render(snapshot.history);
    this._lamp.render(snapshot.lamp, snapshot.lamp_detail);
    const cover = snapshot.phase === "thinking" || snapshot.phase === "preparing";
    const face = snapshot.phase === "thinking" ? snapshot.guide_avatar : "";
    this._wait.render(cover, snapshot.title, snapshot.hints[0] || "", face, snapshot.guide_motion);
    if (this._reset) {
      this._reset.hidden = snapshot.phase !== "thinking";
    }
    this._finish.render(snapshot);
    this._timeout.render(snapshot);
    document.body.dataset.resetReady = snapshot.reset_ready ? "true" : "false";
    this._board.setInputEnabled(snapshot.input_enabled);
    this._board.applyDeck(chips);
  }
}
