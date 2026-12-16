import { ChoiceHold } from "./choice_hold.js";
import { HORIZON_LIMIT_DEG, VALID_HALF_DEG, sectorEdges, sectorMidAngle, zoneForAngle } from "./choice_geometry.js";
import { PoseAngleFollower } from "./pose_angle_follower.js";

const PRESETS = {
  2: ["Oui, on commence", "Non, pas maintenant"],
  3: ["Métiers techniques", "Rencontrer un stand", "Je regarde seulement"],
  4: ["Industrie", "Numérique", "Santé", "Artisanat"],
};

const CX = 186;
const CY = 180;
const RADIUS = 150;
const PARK_ANGLE = -75;

export class ChoiceBoard {
  /**Wire the demo gauge, the dwell timer, and the question chips.*/

  constructor() {
    this._count = 4;
    this._angle = 0;
    this._armVisible = true;
    this._paintedCount = 0;
    this._drawnZone = -1;
    this._gaugeKey = "";
    this._holdKey = "";
    this._lastReadout = "";
    this._track = document.getElementById("choice-track");
    this._slices = document.getElementById("gauge-slices");
    this._needle = document.getElementById("gauge-needle");
    this._zoneValue = document.getElementById("zone-value");
    this._angleReadout = document.getElementById("arm-angle-readout");
    this._svg = document.getElementById("arm-gauge");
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

  /**Attach demo controls and start the dwell loop.*/
  start() {
    if (!this._track || !this._slices || !this._svg) {
      return;
    }
    this._bindCounts();
    this._bindArm();
    this._follower.bind();
    window.addEventListener("resize", () => this._placeChips());
    this._frame = window.requestAnimationFrame((now) => this._tick(now));
  }

  /**Apply one shared pose poll payload.*/
  onPose(payload) {
    if (payload.unchanged) {
      return;
    }
    this._follower.onPose(payload);
  }

  _tick(now) {
    const zone = this._liveZone();
    const step = this._hold.note(zone, now);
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
    this._frame = window.requestAnimationFrame((next) => this._tick(next));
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

  _bindCounts() {
    const buttons = document.querySelectorAll("[data-choice-count]");
    for (const button of buttons) {
      button.addEventListener("click", () => {
        this._count = Number(button.getAttribute("data-choice-count"));
        this._paintedCount = 0;
        this._drawnZone = -1;
        this._hold.reset();
        for (const other of buttons) {
          other.setAttribute("aria-pressed", other === button ? "true" : "false");
        }
      });
    }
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
    if (this._drawnZone === signature && this._slices.childElementCount > 0) {
      return;
    }
    this._drawnZone = signature;
    const bottomActive = !this._armVisible || (activeZone === 0 && this._angle < 0);
    const topActive = this._armVisible && activeZone === 0 && this._angle > 0;
    const parts = [
      this._wedge(-HORIZON_LIMIT_DEG, -VALID_HALF_DEG, "gauge-slice gauge-slice--rest", bottomActive),
      this._wedge(VALID_HALF_DEG, HORIZON_LIMIT_DEG, "gauge-slice gauge-slice--rest", topActive),
    ];
    for (let zone = 1; zone <= this._count; zone += 1) {
      const edges = sectorEdges(zone, this._count);
      parts.push(this._wedge(edges.end, edges.start, `gauge-slice gauge-slice--zone-${zone}`, zone === activeZone));
    }
    this._slices.innerHTML = parts.join("");
  }

  _wedge(fromDeg, toDeg, className, active) {
    const steps = Math.max(2, Math.ceil(Math.abs(toDeg - fromDeg) / 3));
    const rim = [];
    for (let step = 0; step <= steps; step += 1) {
      const deg = fromDeg + ((toDeg - fromDeg) * step) / steps;
      const point = this._point(deg, RADIUS);
      rim.push(`${point.x} ${point.y}`);
    }
    const activeClass = active ? " is-active" : "";
    const d = `M ${CX} ${CY} L ${rim.join(" L ")} Z`;
    return `<path class="${className}${activeClass}" d="${d}" />`;
  }

  _drawNeedle(angleDeg) {
    if (!this._needle) {
      return;
    }
    const tip = this._point(angleDeg, RADIUS * 0.86);
    const left = this._offset(angleDeg, 12, 15);
    const right = this._offset(angleDeg, 12, -15);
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
    if (this._paintedCount === this._count) {
      return;
    }
    const labels = PRESETS[this._count];
    const chips = labels.map((label, index) => {
      const zone = index + 1;
      return `<button type="button" class="choice-chip choice-chip--zone-${zone}" data-zone="${zone}" aria-pressed="false"><span class="choice-chip__index"><span class="choice-chip__index-fill"></span><span class="choice-chip__digit">${zone}</span></span><span class="choice-chip__text">${label}</span></button>`;
    });
    this._track.innerHTML = chips.join("");
    this._paintedCount = this._count;
    window.requestAnimationFrame(() => this._placeChips());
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
    const gauge = this._svg.getBoundingClientRect();
    const track = this._track.getBoundingClientRect();
    const shell = this._shell?.getBoundingClientRect();
    if (!chips.length || gauge.height < 1 || track.height < 1 || !shell) {
      return;
    }
    const fit = this._gaugeFit(gauge);
    const rims = chips.map((chip) => {
      const zone = Number(chip.getAttribute("data-zone"));
      const point = this._point(sectorMidAngle(zone, this._count), RADIUS);
      return {
        chip,
        zone,
        x: gauge.left + fit.offsetX + point.x * fit.scale,
        y: gauge.top + fit.offsetY + point.y * fit.scale,
      };
    });
    const centers = this._spreadCenters(rims.map((rim) => rim.y - track.top), chips);
    for (let index = 0; index < chips.length; index += 1) {
      chips[index].style.top = `${centers[index]}px`;
    }
    this._drawLinks(rims, shell);
  }

  _gaugeFit(gauge) {
    const scale = Math.min(gauge.width / 200, gauge.height / 360);
    return {
      scale,
      offsetX: (gauge.width - 200 * scale) / 2,
      offsetY: (gauge.height - 360 * scale) / 2,
    };
  }

  _spreadCenters(targets, chips) {
    const gap = 28;
    const centers = targets.slice();
    for (let index = 1; index < centers.length; index += 1) {
      const min = centers[index - 1] + chips[index - 1].offsetHeight / 2 + gap + chips[index].offsetHeight / 2;
      if (centers[index] < min) {
        centers[index] = min;
      }
    }
    for (let index = centers.length - 2; index >= 0; index -= 1) {
      const max = centers[index + 1] - chips[index + 1].offsetHeight / 2 - gap - chips[index].offsetHeight / 2;
      if (centers[index] > max) {
        centers[index] = max;
      }
    }
    return centers;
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

  _offset(angleDeg, along, side) {
    const base = this._point(angleDeg, along);
    const sideRad = ((angleDeg + 90) * Math.PI) / 180;
    return {
      x: base.x - side * Math.cos(sideRad),
      y: base.y - side * Math.sin(sideRad),
    };
  }

  _point(angleDeg, radius) {
    const rad = (angleDeg * Math.PI) / 180;
    return {
      x: CX - radius * Math.cos(rad),
      y: CY - radius * Math.sin(rad),
    };
  }
}
