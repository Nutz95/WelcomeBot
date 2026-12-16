"""HTTP endpoints for the latest MQTT pose sample."""

from fastapi import APIRouter, Query, Request
from fastapi.responses import JSONResponse

from welcomebot.gesture_api_payload import GestureApiPayload
from welcomebot.gesture_snapshot import GestureSnapshot
from welcomebot.gesture_store import GestureStore

router = APIRouter()


def get_gesture_store(request: Request) -> GestureStore:
    """Resolve the process-wide pose store from app state."""
    store = request.app.state.gesture_store
    if not isinstance(store, GestureStore):
        raise RuntimeError("gesture_store missing on app.state")
    return store


@router.get("/api/gesture")
async def gesture_json(
    request: Request,
    since_frame: int = Query(default=0),
) -> JSONResponse:
    """Return pose fields; omit landmarks when the frame id is unchanged."""
    latest = get_gesture_store(request).latest()
    if latest is None:
        empty: GestureApiPayload = {
            "kind": "",
            "confidence": 0.0,
            "frame_id": 0,
            "ts_ms": 0,
            "frame_width": 0,
            "frame_height": 0,
            "arm_visible": False,
            "arm_angle_deg": 0.0,
            "unchanged": False,
            "landmarks": [],
        }
        return JSONResponse(empty)
    if since_frame > 0 and since_frame == latest.frame_id:
        return JSONResponse(_light_payload(latest, unchanged=True))
    return JSONResponse(_full_payload(latest))


def _light_payload(latest: GestureSnapshot, *, unchanged: bool) -> GestureApiPayload:
    return {
        "kind": latest.kind,
        "confidence": latest.confidence,
        "frame_id": latest.frame_id,
        "ts_ms": latest.ts_ms,
        "frame_width": latest.frame_width,
        "frame_height": latest.frame_height,
        "arm_visible": latest.arm_visible,
        "arm_angle_deg": latest.arm_angle_deg,
        "unchanged": unchanged,
        "landmarks": [],
    }


def _full_payload(latest: GestureSnapshot) -> GestureApiPayload:
    payload = _light_payload(latest, unchanged=False)
    payload["landmarks"] = [
        {"x": point.x, "y": point.y, "z": point.z}
        for point in latest.landmarks
    ]
    return payload
