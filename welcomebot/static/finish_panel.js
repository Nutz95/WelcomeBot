/**Final advice and the salon map with named pins.*/

import { fillLines } from "./sentence_lines.js";
import { escapeXml } from "./xml_text.js";

const MAP_WIDTH = 100;
const MAP_HEIGHT = 72;

export class FinishPanel {
  /**Bind the finish section that replaces the answer chips.*/

  constructor() {
    this._root = document.getElementById("finish-panel");
    this._advice = document.getElementById("finish-advice");
    this._mapLabel = document.getElementById("finish-map-label");
    this._map = document.getElementById("finish-map");
    this._pinsKey = "";
    this._adviceKey = "";
    this._shown = false;
  }

  /**Show advice and named pins on finish; hide everything otherwise.*/
  render(snapshot) {
    const visible = snapshot.phase === "finish";
    if (visible !== this._shown) {
      this._shown = visible;
      this._root.hidden = !visible;
    }
    if (!visible) {
      return;
    }
    this._paintAdvice(snapshot.advice);
    this._mapLabel.textContent = snapshot.finish_map_label;
    this._renderStands(snapshot.stand_pins);
  }

  _paintAdvice(advice) {
    if (advice === this._adviceKey) {
      return;
    }
    this._adviceKey = advice;
    fillLines(this._advice, advice);
  }

  _renderStands(pins) {
    const key = pins.map((pin) => `${pin.index}:${pin.title}:${pin.x}:${pin.y}`).join("|");
    if (key === this._pinsKey) {
      return;
    }
    this._pinsKey = key;
    this._map.innerHTML = _mapSvg(pins);
  }
}

function _mapSvg(pins) {
  const marks = pins.map((pin, order) => _pinSvg(pin, order)).join("");
  return [
    `<svg viewBox="0 0 ${MAP_WIDTH} ${MAP_HEIGHT}" role="img" aria-label="Plan du salon">`,
    `<rect x="1" y="1" width="${MAP_WIDTH - 2}" height="${MAP_HEIGHT - 2}" rx="3" class="floorplan-hall" />`,
    `<line x1="8" y1="36" x2="92" y2="36" class="floorplan-aisle" />`,
    `<line x1="50" y1="6" x2="50" y2="66" class="floorplan-aisle" />`,
    `<rect x="42" y="66" width="16" height="5" class="floorplan-entry" />`,
    marks,
    "</svg>",
  ].join("");
}

function _zoneColor(order) {
  const name = `--zone-${(order % 4) + 1}`;
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

function _pinSvg(pin, order) {
  const cx = pin.x * MAP_WIDTH;
  const cy = pin.y * MAP_HEIGHT;
  const color = _zoneColor(order);
  const onLeft = cx > 58;
  const tx = onLeft ? cx - 5.4 : cx + 5.4;
  const anchor = onLeft ? "end" : "start";
  return [
    "<g>",
    `<circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="2.4" fill="${color}" stroke="#163028" stroke-width="0.6" />`,
    `<text x="${tx.toFixed(1)}" y="${cy.toFixed(1)}" text-anchor="${anchor}" dominant-baseline="middle" class="floorplan-pin-name">${escapeXml(pin.title)}</text>`,
    "</g>",
  ].join("");
}

