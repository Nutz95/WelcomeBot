"""FastAPI application factory for the host WelcomeBot UI."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from welcomebot.app_settings import AppSettings
from welcomebot.gesture_store import GestureStore
from welcomebot.mqtt_gesture_bridge import MqttGestureBridge
from welcomebot.routes_attract import router as attract_router
from welcomebot.routes_cam_stream import router as cam_stream_router
from welcomebot.routes_gesture import router as gesture_router


@asynccontextmanager
async def _lifespan(app: FastAPI):
    settings = AppSettings.from_env()
    store = GestureStore()
    bridge = MqttGestureBridge(settings, store)
    app.state.settings = settings
    app.state.gesture_store = store
    app.state.mqtt_bridge = bridge
    try:
        bridge.start()
    except OSError as error:
        print(f"mqtt bridge start deferred: {error}")
    yield
    bridge.stop()


def create_app() -> FastAPI:
    """Build and return the configured FastAPI application instance."""
    app = FastAPI(title="WelcomeBot", lifespan=_lifespan)
    static_dir = Path(__file__).resolve().parent / "static"
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
    app.include_router(attract_router)
    app.include_router(gesture_router)
    app.include_router(cam_stream_router)
    return app


app = create_app()
