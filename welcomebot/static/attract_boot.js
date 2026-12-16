import { ChoiceBoard } from "./choice_board.js";
import { GesturePoll } from "./gesture_poll.js";
import { LandmarkOverlay } from "./landmark_overlay.js";

const board = new ChoiceBoard();
const overlay = new LandmarkOverlay();
const poll = new GesturePoll(100);

board.start();
overlay.start();
poll.subscribe((payload) => {
  board.onPose(payload);
  overlay.onPose(payload);
});
poll.start();
