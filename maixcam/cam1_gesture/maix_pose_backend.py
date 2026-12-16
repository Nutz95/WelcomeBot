"""MaixPy body-pose backend: capture, stream, right-arm angle."""

import time

from exit_overlay import ExitOverlay
from frame_ticket import FrameTicket
from jpeg_stream_service import JpegStreamService
from largest_facing_pose import LargestFacingPose
from pose_body import PoseBody
from pose_detection_view import PoseDetectionView
from pose_point_parser import PosePointParser
from pose_sample import PoseSample
from right_arm_angle import RightArmAngle
from streamable_frame import StreamableFrame

try:
    from maix import camera, image, nn, sys
except ImportError as error:  # pragma: no cover - host CI without Maix HAL
    raise ImportError("maix HAL unavailable") from error


class MaixPoseBackend:
    """Own the camera and a YOLO pose model; publish 17 keypoints plus arm angle."""

    def __init__(
        self,
        display,
        stream: JpegStreamService | None = None,
    ) -> None:
        self._disp = display
        self._stream = stream
        self._parser = PosePointParser()
        self._picker = LargestFacingPose()
        self._arm = RightArmAngle()
        self._frame_id = 0
        self._detect_every = 2
        self._cached: PoseSample | None = None
        self._raw_points: list[int] = []
        self._misses = 0
        self._hold_misses = 8
        self._detector = self._open_detector()
        cam_w = int(self._detector.input_width())
        cam_h = int(self._detector.input_height())
        print(f"pose backend: opening camera {cam_w}x{cam_h}")
        self._cam = camera.Camera(cam_w, cam_h, self._detector.input_format())
        self._cam_w = int(self._cam.width())
        self._cam_h = int(self._cam.height())
        self._exit = ExitOverlay(
            display=self._disp,
            frame_width=self._cam_w,
            frame_height=self._cam_h,
        )
        print("pose backend: ready")

    def read(self) -> PoseSample | None:
        """Grab one frame, stream it, and return the facing skeleton."""
        self._exit.poll()
        frame = self._cam.read()
        ticket = self._next_ticket()
        if self._stream is not None:
            self._stream.write(frame)
        due = self._cached is None or ticket.frame_id % self._detect_every == 0
        if due:
            detections = self._detector.detect(
                frame,
                conf_th=0.5,
                iou_th=0.45,
                keypoint_th=0.5,
            )
            self._cached = self._reading_from(detections, ticket)
        self._show_local(frame, self._cached)
        return self._cached

    def _open_detector(self):
        name = sys.device_name().lower()
        if name == "maixcam2":
            print("pose backend: loading yolo11s_pose…")
            return nn.YOLO11(model="/root/models/yolo11s_pose.mud")
        print("pose backend: loading yolov8n_pose…")
        return nn.YOLOv8(model="/root/models/yolov8n_pose.mud")

    def _next_ticket(self) -> FrameTicket:
        self._frame_id += 1
        return FrameTicket(
            frame_id=self._frame_id,
            ts_ms=int(time.time() * 1000),
            width=self._cam_w,
            height=self._cam_h,
        )

    def _reading_from(
        self,
        detections: list[PoseDetectionView],
        ticket: FrameTicket,
    ) -> PoseSample:
        body = self._picker.pick(self._bodies(detections))
        if body is None:
            return self._missing_body(ticket)
        self._misses = 0
        self._raw_points = body.raw_points
        sample = self._arm.measure(body.points)
        return PoseSample(
            confidence=body.score,
            landmarks=body.points,
            frame_id=ticket.frame_id,
            ts_ms=ticket.ts_ms,
            frame_width=ticket.width,
            frame_height=ticket.height,
            arm_visible=sample.arm_visible,
            arm_angle_deg=sample.angle_deg,
        )

    def _bodies(self, detections: list[PoseDetectionView]) -> list[PoseBody]:
        bodies: list[PoseBody] = []
        for detection in detections:
            raw = [int(value) for value in detection.points]
            bodies.append(
                PoseBody(
                    area=detection.w * detection.h,
                    score=detection.score,
                    points=self._parser.parse(raw),
                    raw_points=raw,
                )
            )
        return bodies

    def _missing_body(self, ticket: FrameTicket) -> PoseSample:
        """Keep the last skeleton through brief detection gaps."""
        self._misses += 1
        if self._cached is not None and self._misses < self._hold_misses:
            return self._cached
        self._raw_points = []
        return self._empty_reading(ticket)

    def _empty_reading(self, ticket: FrameTicket) -> PoseSample:
        return PoseSample(
            confidence=0.0,
            landmarks=[],
            frame_id=ticket.frame_id,
            ts_ms=ticket.ts_ms,
            frame_width=ticket.width,
            frame_height=ticket.height,
            arm_visible=False,
            arm_angle_deg=0.0,
        )

    def _show_local(self, frame: StreamableFrame, reading: PoseSample | None) -> None:
        self._exit.draw(frame)
        if self._raw_points:
            self._detector.draw_pose(frame, self._raw_points, 4, image.COLOR_GREEN)
        if reading is not None and reading.arm_visible:
            msg = f"bras {reading.arm_angle_deg:.0f} deg"
        else:
            msg = "bras —"
        frame.draw_string(8, 8, msg, color=image.COLOR_GREEN, scale=1.4, thickness=2)
        self._disp.show(frame)
