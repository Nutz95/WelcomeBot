"""Attract / idle landing page (FastAPI + HTMX shell)."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from welcomebot.config_path_templates import templates_dir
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
    return templates.TemplateResponse(
        request,
        "attract.html",
        {
            "stand_count": len(stands),
            "persona_count": len(personas),
            "orientation": "portrait",
        },
    )
