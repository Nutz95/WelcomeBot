import { ChoiceHold } from "./choice_hold.js";
import { escapeXml } from "./xml_text.js";
import { HORIZON_LIMIT_DEG, VALID_HALF_DEG, sectorEdges, sectorMidAngle, zoneForAngle } from "./choice_geometry.js";
import { PoseAngleFollower } from "./pose_angle_follower.js";

const RADIUS = 150;
const PARK_ANGLE = -75;

export class ChoiceBoard {
  /**Wire the session gauge, the dwell timer, and the question chips.*/

  constructor() {
    this._count = 0;
    this._angle = 0;
    this._armVisible = true;
    this._paintedKey = "";
    this._drawnZone = -1;
    this._gaugeKey = "";
    this._holdKey = "";
    this._lastReadout = "";
    this._chips = [];
    this._labelKey = "";
    this._inputEnabled = true;
    this._onLocked = null;
    this._onZone = null;
    this._track = document.getElementById("choice-track");
    this._slices = document.getElementById("gauge-slices");
    this._needle = document.getElementById("gauge-needle");
    this._zoneValue = document.getElementById("zone-value");
    this._angleReadout = document.getElementById("arm-angle-readout");
    this._svg = document.getElementById("arm-gauge");
    this._slot = document.getElementById("gauge-slot");
    this._links = document.getElementById("choice-links");
    this._shell = document.querySelector(".shell");
    const holdSec = Number(this._track?.dataset.holdSec || "3");
    const idleSec = Number(this._track?.dataset.idleSec || "5");
    this._hold = new ChoiceHold({ holdMs: holdSec * 1000, idleMs: idleSec * 1000 });
    this._follower = new PoseAngleFollower({
      onChange: ({ armVisible, angle }) => {
        this._armVisible = armVisible;
        this._angle = angle;
      },
    });
  }

  /**Attach arm controls and start the dwell loop.*/
  start() {
    if (!this._track || !this._slices || !this._svg) {
      return;
    }
    this._bindArm();
    this._follower.bind();
    window.addEventListener("resize", () => this._placeChips());
    if (window.ResizeObserver) {
      const observer = new ResizeObserver(() => this._placeChips());
      const prompt = document.querySelector(".prompt");
      const finish = document.getElementById("finish-panel");
      if (prompt) {
        observer.observe(prompt);
      }
      if (finish) {
        observer.observe(finish);
      }
    }
    this._tickHandle = window.requestAnimationFrame((now) => this._tick(now));
  }

  /**Replace the chips. The same list does not reset the dwell timer.*/
  applyDeck(chips) {
    const deck = Array.isArray(chips) ? chips : [];
    const count = deck.reduce((max, chip) => Math.max(max, Number(chip.zone) || 0), 0);
    const signature = `${count}:${deck.map((chip) => `${chip.zone}:${chip.avatar || ""}:${chip.label}`).join("|")}`;
    if (signature === this._labelKey) {
      return;
    }
    this._labelKey = signature;
    this._chips = deck.slice();
    this._count = count;
    this._hold.reset();
    this._gaugeKey = "";
    this._drawnZone = -1;
    this._drawSlices(0);
    this._drawNeedle(this._displayAngle());
    this._ensureChips();
  }

  /**When false, the arm still draws but cannot lock a choice.*/
  setInputEnabled(enabled) {
    this._inputEnabled = enabled;
    if (!enabled) {
      this._hold.reset();
    }
  }

  /**Fire once when a zone has been held long enough.*/
  onLocked(handler) {
    this._onLocked = handler;
  }

  /**Fire while the arm sits in a valid zone, so the idle clock can reset.*/
  onZone(handler) {
    this._onZone = handler;
  }

  /**Apply one shared pose poll payload.*/
  onPose(payload) {
    if (payload.unchanged) {
      return;
    }
    this._follower.onPose(payload);
  }

  _tick(now) {
    if (this._count < 2) {
      this._tickHandle = window.requestAnimationFrame((next) => this._tick(next));
      return;
    }
    const zone = this._inputEnabled ? this._liveZone() : 0;
    if (zone > 0 && this._onZone) {
      this._onZone(zone);
    }
    const step = this._hold.note(zone, now);
    if (step.justLocked && this._onLocked) {
      this._onLocked(step.lockedZone);
    }
    const angle = this._displayAngle();
    const gaugeKey = `${this._count}:${zone}:${Math.round(angle)}:${this._armVisible}`;
    if (gaugeKey !== this._gaugeKey) {
      this._gaugeKey = gaugeKey;
      this._drawSlices(zone);
      this._drawNeedle(angle);
      this._paintZone(zone);
    }
    this._ensureChips();
    const holdBucket = Math.floor(step.progress * 20);
    const holdKey = `${step.holdingZone}:${holdBucket}:${step.lockedZone}:${step.justLocked}`;
    if (holdKey !== this._holdKey) {
      this._holdKey = holdKey;
      this._paintHold(step);
    }
    if (this._angleReadout && this._armVisible) {
      const text = `${Math.round(this._angle)}°`;
      if (text !== this._lastReadout) {
        this._lastReadout = text;
        this._angleReadout.textContent = text;
      }
    }
    this._tickHandle = window.requestAnimationFrame((next) => this._tick(next));
  }

  _liveZone() {
    if (!this._armVisible) {
      return 0;
    }
    return zoneForAngle(this._angle, this._count);
  }

  _displayAngle() {
    return this._armVisible ? this._angle : PARK_ANGLE;
  }

  _bindArm() {
    const visible = document.getElementById("arm-visible");
    const angle = document.getElementById("arm-angle");
    if (visible) {
      visible.addEventListener("change", () => {
        this._armVisible = visible.checked;
      });
    }
    if (angle) {
      angle.addEventListener("input", () => {
        this._angle = Number(angle.value);
      });
    }
  }

  _drawSlices(activeZone) {
    const signature = `${this._count}:${activeZone}:${this._armVisible}:${this._angle >= 0}`;
    const frame = this._frame();
    if (!frame || !this._slices) {
      return;
    }
    if (this._drawnZone === signature && this._slices.childElementCount > 0) {
      return;
    }
    this._drawnZone = signature;
    const bottomActive = !this._armVisible || (activeZone === 0 && this._angle < 0);
    const topActive = this._armVisible && activeZone === 0 && this._angle > 0;
    const parts = [
      this._wedge(-HORIZON_LIMIT_DEG, -VALID_HALF_DEG, "gauge-slice gauge-slice--rest", bottomActive, frame),
      this._wedge(VALID_HALF_DEG, HORIZON_LIMIT_DEG, "gauge-slice gauge-slice--rest", topActive, frame),
    ];
    for (let zone = 1; zone <= this._count; zone += 1) {
      const edges = sectorEdges(zone, this._count);
      parts.push(this._wedge(edges.end, edges.start, `gauge-slice gauge-slice--zone-${zone}`, zone === activeZone, frame));
    }
    this._slices.innerHTML = parts.join("");
  }

  _wedge(fromDeg, toDeg, className, active, frame) {
    const steps = Math.max(2, Math.ceil(Math.abs(toDeg - fromDeg) / 3));
    const rim = [];
    for (let step = 0; step <= steps; step += 1) {
      const deg = fromDeg + ((toDeg - fromDeg) * step) / steps;
      const point = this._point(deg, RADIUS, frame);
      rim.push(`${point.x} ${point.y}`);
    }
    const activeClass = active ? " is-active" : "";
    const d = `M ${frame.cx} ${frame.cy} L ${rim.join(" L ")} Z`;
    return `<path class="${className}${activeClass}" d="${d}" />`;
  }

  _drawNeedle(angleDeg) {
    const frame = this._frame();
    if (!this._needle || !frame) {
      return;
    }
    const tip = this._point(angleDeg, RADIUS * 0.86, frame);
    const left = this._offset(angleDeg, 12, 15, frame);
    const right = this._offset(angleDeg, 12, -15, frame);
    this._needle.setAttribute("points", [
      `${tip.x},${tip.y}`,
      `${left.x},${left.y}`,
      `${right.x},${right.y}`,
    ].join(" "));
  }

  _paintZone(zone) {
    if (this._zoneValue) {
      this._zoneValue.textContent = zone > 0 ? String(zone) : "\u2014";
    }
  }

  _ensureChips() {
    if (this._chips.length === 0 || this._paintedKey === this._labelKey) {
      return;
    }
    const chips = this._chips.map((chip) => {
      const zone = Number(chip.zone);
      const text = escapeXml(chip.label);
      const avatar = chip.avatar || "";
      const mark = avatar
        ? `<img class="choice-chip__avatar" src="${escapeXml(avatar)}" alt="">`
        : `<span class="choice-chip__digit">${zone}</span>`;
      return `<button type="button" class="choice-chip choice-chip--zone-${zone}" data-zone="${zone}" aria-pressed="false"><span class="choice-chip__index"><span class="choice-chip__index-fill"></span>${mark}</span><span class="choice-chip__text">${text}</span></button>`;
    });
    this._track.innerHTML = chips.join("");
    this._paintedKey = this._labelKey;
    this._placeChips();
  }

  _paintHold(step) {
    const chips = this._track.querySelectorAll(".choice-chip");
    for (const chip of chips) {
      const zone = Number(chip.getAttribute("data-zone"));
      const fill = chip.querySelector(".choice-chip__index-fill");
      const progress = zone === step.holdingZone ? step.progress : 0;
      if (fill) {
        fill.style.height = `${Math.round(progress * 100)}%`;
      }
      const link = this._links?.querySelector(`.choice-link--fill[data-zone="${zone}"]`);
      if (link) {
        link.setAttribute("stroke-dashoffset", String(1 - progress));
      }
      chip.classList.toggle("is-covered", progress >= 0.46);
      chip.setAttribute("aria-pressed", zone === step.holdingZone && step.holdingZone > 0 ? "true" : "false");
      const locked = zone === step.lockedZone && step.lockedZone > 0;
      if (locked && step.justLocked) {
        chip.classList.remove("is-locked");
        void chip.offsetWidth;
      }
      chip.classList.toggle("is-locked", locked);
    }
  }

  _placeChips() {
    const chips = [...this._track.querySelectorAll(".choice-chip")];
    const visible = chips.filter((chip) => chip.getClientRects().length > 0);
    this._alignGauge(visible);
    const frame = this._frame();
    if (!this._svg) {
      return;
    }
    const gauge = this._svg.getBoundingClientRect();
    const shell = this._shell?.getBoundingClientRect();
    if (!frame || !visible.length || gauge.width < 1 || gauge.height < 1 || !shell) {
      return;
    }
    const rims = visible.map((chip) => {
      const zone = Number(chip.getAttribute("data-zone"));
      const point = this._point(sectorMidAngle(zone, this._count), RADIUS, frame);
      return {
        chip,
        zone,
        x: gauge.left + point.x * (gauge.width / frame.width),
        y: gauge.top + point.y * (gauge.height / frame.height),
      };
    });
    this._drawLinks(rims, shell);
  }

  _alignGauge(chips) {
    const frame = this._frame();
    const slot = this._slot?.getBoundingClientRect();
    if (!frame || !slot || slot.height < 1 || slot.width < 1 || chips.length < 1 || this._count < 2) {
      return;
    }
    const scale = this._gaugeScale(chips, slot, frame);
    const height = frame.height * scale;
    const anchor = chips[0];
    const zone = Number(anchor.getAttribute("data-zone"));
    const localY = this._point(sectorMidAngle(zone, this._count), RADIUS, frame).y;
    const chipBox = anchor.getBoundingClientRect();
    const chipY = chipBox.top + chipBox.height / 2;
    let top = chipY - slot.top - localY * scale;
    const bar = document.getElementById("session-timeout")?.getBoundingClientRect();
    const limit = bar && bar.height > 0 ? bar.top - slot.top - height - 8 : slot.height - height;
    top = Math.max(-slot.top, Math.min(top, limit));
    this._svg.style.bottom = "auto";
    this._svg.style.right = "0";
    this._svg.style.width = `${frame.width * scale}px`;
    this._svg.style.height = `${height}px`;
    this._svg.style.top = `${top}px`;
  }

  _gaugeScale(chips, slot, frame) {
    const maxScale = Math.min(slot.width / frame.width, slot.height / frame.height);
    if (chips.length < 2) {
      return maxScale;
    }
    const first = chips[0].getBoundingClientRect();
    const last = chips[chips.length - 1].getBoundingClientRect();
    const y1 = first.top + first.height / 2;
    const yN = last.top + last.height / 2;
    const local1 = this._point(sectorMidAngle(Number(chips[0].getAttribute("data-zone")), this._count), RADIUS, frame).y;
    const localN = this._point(sectorMidAngle(Number(chips[chips.length - 1].getAttribute("data-zone")), this._count), RADIUS, frame).y;
    const span = localN - local1;
    if (span < 1) {
      return maxScale;
    }
    return Math.max(maxScale * 0.55, Math.min((yN - y1) / span, maxScale));
  }

  _frame() {
    const box = this._svg?.viewBox?.baseVal;
    const pivot = this._svg?.querySelector(".gauge-pivot");
    const cx = Number(pivot?.getAttribute("cx"));
    const cy = Number(pivot?.getAttribute("cy"));
    if (!box || box.width < 1 || box.height < 1 || !cx || !cy) {
      return null;
    }
    return { width: box.width, height: box.height, cx, cy };
  }

  _drawLinks(rims, shell) {
    if (!this._links) {
      return;
    }
    const lines = rims.map((rim) => {
      const box = rim.chip.getBoundingClientRect();
      const x1 = box.right - shell.left;
      const y1 = box.top + box.height / 2 - shell.top;
      const x2 = rim.x - shell.left;
      const y2 = rim.y - shell.top;
      const coords = `x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}"`;
      return `<line class="choice-link choice-link--track choice-link--zone-${rim.zone}" ${coords} /><line class="choice-link choice-link--fill choice-link--zone-${rim.zone}" data-zone="${rim.zone}" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" ${coords} />`;
    });
    this._links.setAttribute("viewBox", `0 0 ${shell.width} ${shell.height}`);
    this._links.innerHTML = lines.join("");
  }

  _offset(angleDeg, along, side, frame) {
    const base = this._point(angleDeg, along, frame);
    const sideRad = ((angleDeg + 90) * Math.PI) / 180;
    return {
      x: base.x - side * Math.cos(sideRad),
      y: base.y - side * Math.sin(sideRad),
    };
  }

  _point(angleDeg, radius, frame) {
    const rad = (angleDeg * Math.PI) / 180;
    return {
      x: frame.cx - radius * Math.cos(rad),
      y: frame.cy - radius * Math.sin(rad),
    };
  }
}

