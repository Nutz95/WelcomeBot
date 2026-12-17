import { ChoiceBoard } from "./choice_board.js";
import { GesturePoll } from "./gesture_poll.js";
import { LandmarkOverlay } from "./landmark_overlay.js";
import { PoseSilhouette } from "./pose_silhouette.js";
import { SessionDirector } from "./session_director.js";

const root = document.documentElement;
const profile = root.dataset.uiProfile || "desktop";
const pollMs = Number(root.dataset.uiPollMs || (profile === "kiosk" ? "250" : "200"));
const drawZoom = profile !== "kiosk";
const previewMode = root.dataset.previewMode === "camera" ? "camera" : "silhouette";
document.body.dataset.preview = previewMode;

const board = new ChoiceBoard();
const overlay = new LandmarkOverlay({ drawZoom });
const silhouette = new PoseSilhouette();
const poll = new GesturePoll(pollMs);
const session = new SessionDirector(board);
const preview = document.getElementById("cam-preview");

board.start();
session.start();
if (previewMode === "camera") {
  if (preview) {
    preview.src = "/cam/stream";
  }
  overlay.start();
} else {
  silhouette.start();
}
poll.subscribe((payload) => {
  board.onPose(payload);
  if (previewMode === "camera") {
    overlay.onPose(payload);
  } else {
    silhouette.onPose(payload);
  }
});
poll.start();
