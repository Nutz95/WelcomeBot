"""Session poll and arm-choice endpoints."""

from fastapi import APIRouter, Request
from fastapi.responses import Response

from welcomebot.kiosk_dialogue import KioskDialogue

router = APIRouter()


@router.get("/api/session")
async def session_state(request: Request) -> Response:
    """Return the current screen, history, and LLM lamp."""
    body = await _kiosk(request).snapshot_json()
    return Response(content=body, media_type="application/json")


@router.post("/api/session/choose")
async def session_choose(request: Request) -> Response:
    """Lock one gauge zone and advance the visit."""
    zone = await _read_zone(request)
    if zone is None:
        return Response(
            content='{"detail":"zone"}',
            status_code=400,
            media_type="application/json",
        )
    body = await _kiosk(request).choose_json(zone)
    return Response(content=body, media_type="application/json")


@router.post("/api/session/activity")
async def session_activity(request: Request) -> Response:
    """Reset the idle clock. The arm is in a valid zone."""
    await _kiosk(request).note_activity()
    return Response(status_code=204)


def _kiosk(request: Request) -> KioskDialogue:
    kiosk = request.app.state.kiosk
    if not isinstance(kiosk, KioskDialogue):
        raise RuntimeError("kiosk dialogue is not wired")
    return kiosk


async def _read_zone(request: Request) -> int | None:
    loaded = await request.json()
    if not isinstance(loaded, dict):
        return None
    zone = loaded.get("zone")
    if isinstance(zone, bool) or not isinstance(zone, int) or zone < 1:
        return None
    return zone
