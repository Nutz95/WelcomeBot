"""FastAPI application factory for the host WelcomeBot UI."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from welcomebot.routes_attract import router as attract_router


def create_app() -> FastAPI:
    """Build and return the configured FastAPI application instance."""
    app = FastAPI(title="WelcomeBot")
    static_dir = Path(__file__).resolve().parent / "static"
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
    app.include_router(attract_router)
    return app


app = create_app()
