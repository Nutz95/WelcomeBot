"""Attract / idle landing page (FastAPI + HTMX shell)."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from welcomebot.app_settings import AppSettings
from welcomebot.config_path_templates import templates_dir
from welcomebot.flow_loader import load_flow
from welcomebot.flow_settings import FlowSettings
from welcomebot.personas_loader import load_personas
from welcomebot.repo_paths import config_path
from welcomebot.stands_loader import load_stands

router = APIRouter()
templates = Jinja2Templates(directory=str(templates_dir()))


@router.get("/", response_class=HTMLResponse)
async def attract_page(request: Request) -> HTMLResponse:
    """Render the idle attract screen with demo catalog counts."""
    stands = load_stands(config_path("stands.yaml"))
    personas = load_personas(config_path("personas.yaml"))
    flow = request.app.state.flow
    if not isinstance(flow, FlowSettings):
        flow = load_flow(config_path("flow.yaml"))
    settings = request.app.state.settings
    if not isinstance(settings, AppSettings):
        settings = AppSettings.from_env()
    return templates.TemplateResponse(
        request,
        "attract.html",
        {
            "stand_count": len(stands),
            "persona_count": len(personas),
            "orientation": settings.display_orientation,
            "cam_stream_url": settings.cam_stream_url,
            "choice_hold_sec": settings.choice_hold_sec,
            "choice_idle_sec": settings.choice_idle_sec,
            "ui_profile": settings.ui_profile,
            "ui_poll_ms": settings.ui_poll_ms,
            "guide_eyebrow": flow.guide_eyebrow,
            "guide_title": flow.guide_title,
            "guide_hints": flow.guide_hints,
            "session_poll_ms": flow.session_poll_ms,
            "preview_mode": flow.preview_mode,
            "history_label": flow.history_label,
            "history_empty": flow.history_empty,
            "reset_choice_label": flow.reset_choice_label,
            "setup_title": flow.setup_title,
            "setup_hint": flow.setup_hint,
        },
    )
