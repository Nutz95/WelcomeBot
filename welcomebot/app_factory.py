"""FastAPI application factory for the host WelcomeBot UI."""

import asyncio
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from welcomebot.app_settings import AppSettings
from welcomebot.gesture_store import GestureStore
from welcomebot.kiosk_boot import boot_kiosk
from welcomebot.kiosk_wiring import open_kiosk
from welcomebot.mqtt_gesture_bridge import MqttGestureBridge
from welcomebot.routes_attract import router as attract_router
from welcomebot.routes_cam_stream import router as cam_stream_router
from welcomebot.routes_gesture import router as gesture_router
from welcomebot.routes_session import router as session_router


@asynccontextmanager
async def _lifespan(app: FastAPI):
    settings = AppSettings.from_env()
    store = GestureStore()
    bridge = MqttGestureBridge(settings, store)
    kiosk = open_kiosk()
    app.state.settings = settings
    app.state.gesture_store = store
    app.state.mqtt_bridge = bridge
    app.state.kiosk = kiosk.dialogue
    app.state.flow = kiosk.flow
    health_task = asyncio.create_task(kiosk.health.loop())
    profile_task = asyncio.create_task(boot_kiosk(kiosk.client, kiosk.profiler, kiosk.dialogue))
    try:
        bridge.start()
    except OSError as error:
        print(f"mqtt bridge start deferred: {error}")
    try:
        yield
    finally:
        profile_task.cancel()
        health_task.cancel()
        bridge.stop()
        await kiosk.client.aclose()


logging.getLogger("uvicorn.access").disabled = True


def create_app() -> FastAPI:
    """Build and return the configured FastAPI application instance."""
    app = FastAPI(title="WelcomeBot", lifespan=_lifespan)
    static_dir = Path(__file__).resolve().parent / "static"
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
    app.include_router(attract_router)
    app.include_router(gesture_router)
    app.include_router(cam_stream_router)
    app.include_router(session_router)
    return app


app = create_app()
