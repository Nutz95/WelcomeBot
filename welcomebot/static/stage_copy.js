/**Title, eyebrow, and hint chips for the current visit step.*/

import { fillLines } from "./sentence_lines.js";

export class StageCopy {
  /**Bind the prompt header elements.*/

  constructor(eyebrow, title, hints) {
    this._eyebrow = eyebrow;
    this._title = title;
    this._hints = hints;
    this._badge = document.getElementById("guide-badge");
    this._badgeSrc = "";
    this._key = "";
  }

  /**Update the header when the step text changes.*/
  render(snapshot) {
    const key = [snapshot.phase, snapshot.eyebrow, snapshot.title, snapshot.hints.join("|")].join("\n");
    if (key === this._key) {
      return;
    }
    this._key = key;
    this._eyebrow.textContent = snapshot.eyebrow;
    fillLines(this._title, snapshot.title);
    this._title.classList.toggle("prompt-title--compact", snapshot.phase !== "guide");
    this._hints.replaceChildren();
    for (const hint of snapshot.hints) {
      const item = document.createElement("li");
      item.textContent = hint;
      this._hints.append(item);
    }
    document.body.dataset.phase = snapshot.phase;
    document.body.dataset.guideZone = String(snapshot.guide_zone || 0);
    this._paintBadge(snapshot);
  }

  _paintBadge(snapshot) {
    if (!this._badge) {
      return;
    }
    const visible = Boolean(snapshot.guide_avatar) && snapshot.phase !== "guide" && snapshot.phase !== "preparing";
    this._badge.hidden = !visible;
    if (!visible || snapshot.guide_avatar === this._badgeSrc) {
      return;
    }
    this._badgeSrc = snapshot.guide_avatar;
    this._badge.src = snapshot.guide_avatar;
    this._badge.className = `guide-badge guide-badge--${snapshot.guide_motion || "plain"}`;
  }
}
