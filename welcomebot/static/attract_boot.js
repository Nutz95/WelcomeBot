import { ChoiceBoard } from "./choice_board.js";
import { GesturePoll } from "./gesture_poll.js";
import { LandmarkOverlay } from "./landmark_overlay.js";

const root = document.documentElement;
const profile = root.dataset.uiProfile || "desktop";
const pollMs = Number(root.dataset.uiPollMs || (profile === "kiosk" ? "250" : "200"));
const drawZoom = profile !== "kiosk";

const board = new ChoiceBoard();
const overlay = new LandmarkOverlay({ drawZoom });
const poll = new GesturePoll(pollMs);

board.start();
overlay.start();
poll.subscribe((payload) => {
  board.onPose(payload);
  overlay.onPose(payload);
});
poll.start();
