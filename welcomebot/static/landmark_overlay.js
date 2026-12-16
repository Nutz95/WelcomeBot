/**Draw COCO-17 pose bones on the preview and optional upper-body zoom.*/

const poseBones = [
  [0, 1], [0, 2], [1, 3], [2, 4],
  [5, 6], [5, 7], [7, 9], [6, 8], [8, 10],
  [5, 11], [6, 12], [11, 12],
  [11, 13], [13, 15], [12, 14], [14, 16],
];
const upperPoseBones = poseBones.filter(([a, b]) => a <= 10 && b <= 10);

export class LandmarkOverlay {
  /**Bind canvases and paint when pose payloads arrive.*/

  constructor(options) {
    this._drawZoomEnabled = !options || options.drawZoom !== false;
    this._img = document.getElementById("cam-preview");
    this._canvas = document.getElementById("landmark-overlay");
    this._zoom = document.getElementById("hand-zoom-canvas");
    this._ctx = this._canvas?.getContext("2d") || null;
    this._zoomCtx = this._zoom?.getContext("2d") || null;
    this._lastFrameId = -1;
    this._lastCssW = 0;
    this._lastCssH = 0;
    this._lastZoomW = 0;
    this._lastZoomH = 0;
  }

  /**Attach resize listeners.*/
  start() {
    if (!this._img || !this._canvas || !this._ctx) {
      return;
    }
    this._img.addEventListener("load", () => this._resize());
    window.addEventListener("resize", () => this._resize());
    this._resize();
  }

  /**Paint one shared /api/gesture pose payload.*/
  onPose(payload) {
    if (!this._ctx || payload.kind !== "pose" || payload.unchanged) {
      return;
    }
    const landmarks = payload.landmarks || [];
    if (!landmarks.length) {
      return;
    }
    if (payload.frame_id === this._lastFrameId && this._lastFrameId !== 0) {
      return;
    }
    this._lastFrameId = payload.frame_id || 0;
    this._resize();
    this._drawPreview(payload, landmarks);
    if (this._drawZoomEnabled && this._zoomCtx) {
      this._drawZoom(landmarks, payload);
    }
  }

  _resize() {
    const rect = this._img.getBoundingClientRect();
    const width = Math.max(1, Math.round(rect.width));
    const height = Math.max(1, Math.round(rect.height));
    if (width !== this._lastCssW || height !== this._lastCssH) {
      this._canvas.width = width;
      this._canvas.height = height;
      this._lastCssW = width;
      this._lastCssH = height;
    }
    if (!this._zoom || !this._drawZoomEnabled) {
      return;
    }
    const zoomRect = this._zoom.getBoundingClientRect();
    const zoomW = Math.max(1, Math.round(zoomRect.width));
    const zoomH = Math.max(1, Math.round(zoomRect.height));
    if (zoomW !== this._lastZoomW || zoomH !== this._lastZoomH) {
      this._zoom.width = zoomW;
      this._zoom.height = zoomH;
      this._lastZoomW = zoomW;
      this._lastZoomH = zoomH;
    }
  }

  _mapPoint(point, srcW, srcH, width, height) {
    return {
      x: (point.x / srcW) * width,
      y: (point.y / srcH) * height,
    };
  }

  _drawBones(target, points, color, radius, links) {
    target.strokeStyle = color;
    target.lineWidth = 2;
    target.beginPath();
    for (const [a, b] of links) {
      if (!points[a] || !points[b]) {
        continue;
      }
      target.moveTo(points[a].x, points[a].y);
      target.lineTo(points[b].x, points[b].y);
    }
    target.stroke();
    target.fillStyle = color;
    for (const point of points) {
      if (!point) {
        continue;
      }
      target.beginPath();
      target.arc(point.x, point.y, radius, 0, Math.PI * 2);
      target.fill();
    }
  }

  _drawPreview(payload, raw) {
    this._ctx.clearRect(0, 0, this._canvas.width, this._canvas.height);
    const srcW = payload.frame_width || this._img.naturalWidth || 320;
    const srcH = payload.frame_height || this._img.naturalHeight || 224;
    const mapped = raw.map((point) => (
      point.x < 0 || point.y < 0
        ? null
        : this._mapPoint(point, srcW, srcH, this._canvas.width, this._canvas.height)
    ));
    this._drawBones(this._ctx, mapped, "rgba(0, 220, 120, 0.95)", 3, poseBones);
  }

  _drawZoom(source, payload) {
    this._zoomCtx.clearRect(0, 0, this._zoom.width, this._zoom.height);
    const raw = source.slice(0, 11);
    const visible = raw.filter((point) => point.x >= 0 && point.y >= 0);
    if (visible.length < 2) {
      this._zoomCtx.fillStyle = "rgba(183, 207, 198, 0.8)";
      this._zoomCtx.font = "14px sans-serif";
      this._zoomCtx.fillText("haut du corps…", 12, 24);
      return;
    }
    let minX = visible[0].x;
    let minY = visible[0].y;
    let maxX = visible[0].x;
    let maxY = visible[0].y;
    for (const point of visible) {
      minX = Math.min(minX, point.x);
      minY = Math.min(minY, point.y);
      maxX = Math.max(maxX, point.x);
      maxY = Math.max(maxY, point.y);
    }
    const pad = Math.max(12, (maxX - minX) * 0.25, (maxY - minY) * 0.25);
    minX -= pad;
    minY -= pad;
    maxX += pad;
    maxY += pad;
    const spanX = Math.max(1, maxX - minX);
    const spanY = Math.max(1, maxY - minY);
    const scale = Math.min(this._zoom.width / spanX, this._zoom.height / spanY);
    const drawnW = spanX * scale;
    const drawnH = spanY * scale;
    const offsetX = (this._zoom.width - drawnW) / 2;
    const offsetY = (this._zoom.height - drawnH) / 2;
    const mapped = raw.map((point) => {
      if (point.x < 0 || point.y < 0) {
        return null;
      }
      return {
        x: offsetX + (point.x - minX) * scale,
        y: offsetY + (point.y - minY) * scale,
      };
    });
    this._drawBones(this._zoomCtx, mapped, "rgba(232, 245, 107, 0.95)", 5, upperPoseBones);
  }
}
