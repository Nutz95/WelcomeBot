/**Filled person driven by the COCO pose, instead of the camera picture.*/

const REST_INK = "#1a1a1a";
const HEAD = 0;
const SHOULDER_L = 5;
const SHOULDER_R = 6;
const ELBOW_L = 7;
const ELBOW_R = 8;
const WRIST_L = 9;
const WRIST_R = 10;
const HIP_L = 11;
const HIP_R = 12;
const KNEE_L = 13;
const KNEE_R = 14;
const ANKLE_L = 15;
const ANKLE_R = 16;

export class PoseSilhouette {
  /**Bind the preview canvas that replaces the video.*/

  constructor() {
    this._canvas = document.getElementById("pose-silhouette");
    this._ctx = this._canvas?.getContext("2d") || null;
    this._lastFrameId = -1;
    this._width = 0;
    this._height = 0;
  }

  /**Size the canvas and paint a standing figure until a pose arrives.*/
  start() {
    if (!this._canvas || !this._ctx) {
      return;
    }
    this._resize();
    window.addEventListener("resize", () => {
      this._resize();
      this._paint(this._restPoints(), this._ink());
    });
    this._paint(this._restPoints(), this._ink());
  }

  /**Redraw from one pose payload. Missing joints are skipped.*/
  onPose(payload) {
    if (!this._ctx || payload.kind !== "pose" || payload.unchanged) {
      return;
    }
    const landmarks = payload.landmarks || [];
    if (payload.frame_id === this._lastFrameId && this._lastFrameId !== 0 && landmarks.length) {
      return;
    }
    this._lastFrameId = payload.frame_id || 0;
    this._resize();
    if (!landmarks.length) {
      this._paint(this._restPoints(), this._ink());
      return;
    }
    const srcW = payload.frame_width || 320;
    const srcH = payload.frame_height || 224;
    const mapped = landmarks.map((point) => (
      point.x < 0 || point.y < 0
        ? null
        : { x: (point.x / srcW) * this._width, y: (point.y / srcH) * this._height }
    ));
    this._paint(mapped, this._ink());
  }

  _ink() {
    const zone = Number(document.body.dataset.guideZone || "0");
    if (zone <= 0) {
      return REST_INK;
    }
    const ink = getComputedStyle(document.documentElement).getPropertyValue(`--zone-${zone}`).trim();
    return ink || REST_INK;
  }

  _resize() {
    const box = this._canvas.parentElement.getBoundingClientRect();
    const width = Math.max(1, Math.round(box.width));
    const height = Math.max(1, Math.round(box.height));
    if (width !== this._width || height !== this._height) {
      this._canvas.width = width;
      this._canvas.height = height;
      this._width = width;
      this._height = height;
    }
  }

  _restPoints() {
    const w = this._width;
    const h = this._height;
    const cx = w * 0.5;
    const y = (fraction) => h * fraction;
    const x = (side) => cx + w * side;
    const points = Array(17).fill(null);
    points[HEAD] = { x: cx, y: y(0.22) };
    points[SHOULDER_L] = { x: x(-0.16), y: y(0.34) };
    points[SHOULDER_R] = { x: x(0.16), y: y(0.34) };
    points[ELBOW_L] = { x: x(-0.24), y: y(0.5) };
    points[ELBOW_R] = { x: x(0.24), y: y(0.5) };
    points[WRIST_L] = { x: x(-0.2), y: y(0.66) };
    points[WRIST_R] = { x: x(0.2), y: y(0.66) };
    points[HIP_L] = { x: x(-0.1), y: y(0.58) };
    points[HIP_R] = { x: x(0.1), y: y(0.58) };
    points[KNEE_L] = { x: x(-0.12), y: y(0.76) };
    points[KNEE_R] = { x: x(0.12), y: y(0.76) };
    points[ANKLE_L] = { x: x(-0.12), y: y(0.92) };
    points[ANKLE_R] = { x: x(0.12), y: y(0.92) };
    return points;
  }

  _paint(points, color) {
    const ctx = this._ctx;
    ctx.clearRect(0, 0, this._width, this._height);
    ctx.strokeStyle = color;
    ctx.fillStyle = color;
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    const span = _distance(points[SHOULDER_L], points[SHOULDER_R]) || this._width * 0.32;
    const body = Math.max(10, span * 0.42);
    this._limb(points[HIP_L], points[KNEE_L], body * 0.62);
    this._limb(points[KNEE_L], points[ANKLE_L], body * 0.5);
    this._limb(points[HIP_R], points[KNEE_R], body * 0.62);
    this._limb(points[KNEE_R], points[ANKLE_R], body * 0.5);
    this._limb(_mid(points[SHOULDER_L], points[SHOULDER_R]), _mid(points[HIP_L], points[HIP_R]), body);
    this._limb(points[SHOULDER_L], points[ELBOW_L], body * 0.48);
    this._limb(points[ELBOW_L], points[WRIST_L], body * 0.4);
    this._limb(points[SHOULDER_R], points[ELBOW_R], body * 0.48);
    this._limb(points[ELBOW_R], points[WRIST_R], body * 0.4);
    const head = points[HEAD];
    if (head) {
      ctx.beginPath();
      ctx.arc(head.x, head.y, Math.max(12, span * 0.42), 0, Math.PI * 2);
      ctx.fill();
    }
  }

  _limb(from, to, width) {
    if (!from || !to) {
      return;
    }
    this._ctx.lineWidth = width;
    this._ctx.beginPath();
    this._ctx.moveTo(from.x, from.y);
    this._ctx.lineTo(to.x, to.y);
    this._ctx.stroke();
  }
}

function _mid(a, b) {
  if (!a || !b) {
    return a || b;
  }
  return { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
}

function _distance(a, b) {
  if (!a || !b) {
    return 0;
  }
  const dx = a.x - b.x;
  const dy = a.y - b.y;
  return Math.hypot(dx, dy);
}
