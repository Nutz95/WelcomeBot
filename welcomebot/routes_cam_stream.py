"""Same-origin MJPEG proxy. Runtime path is USB, not Wi-Fi."""

from __future__ import annotations

import os

import httpx
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

router = APIRouter()


def cam_stream_upstream() -> str:
    """MJPEG URL on the USB gadget (Pi reaches the camera at 192.168.4.3)."""
    path = os.environ.get("WELCOMEBOT_CAM_MJPEG_PATH", "/stream")
    if not path.startswith("/"):
        path = f"/{path}"
    base = os.environ.get("WELCOMEBOT_CAM_BASE_URL", "http://192.168.4.3:8000").rstrip("/")
    return f"{base}{path}"


class CamStreamBody:
    """Pull upstream MJPEG bytes without a nested generator function."""

    def __init__(self, upstream: str) -> None:
        self._upstream = upstream
        self._client = httpx.AsyncClient(timeout=httpx.Timeout(3.0, read=None))
        self._response: httpx.Response | None = None

    async def open(self) -> str:
        """Connect to the camera and return the upstream content type."""
        try:
            response = await self._client.send(
                self._client.build_request("GET", self._upstream),
                stream=True,
            )
        except httpx.HTTPError as error:
            await self._client.aclose()
            raise HTTPException(
                status_code=502,
                detail=f"USB camera stream unreachable: {self._upstream} ({error})",
            ) from error
        self._response = response
        return response.headers.get("content-type", "multipart/x-mixed-replace")

    async def iter_bytes(self):
        """Yield upstream chunks, then close the client."""
        response = self._response
        try:
            if response is None:
                return
            async for block in response.aiter_bytes():
                yield block
        finally:
            if response is not None:
                await response.aclose()
            await self._client.aclose()


@router.get("/cam/stream")
async def cam_stream() -> StreamingResponse:
    """Relay the MaixCam USB MJPEG stream through this host."""
    body = CamStreamBody(cam_stream_upstream())
    media = await body.open()
    return StreamingResponse(body.iter_bytes(), media_type=media)
