# WelcomeBot — index

Index vivant des modules / responsabilités. Mettre à jour à chaque ajout de fichier produit.
Commité avec `Agent.md` et `plans/` pour survivre aux changements de PC.

## Python

| Surface | Version |
|---------|---------|
| Hôte PC | 3.14 (`.python-version`, `0_setup.ps1`) |
| MaixCam2 | 3.13 |

## Scripts

| Path | Rôle |
|------|------|
| `0_setup.ps1` | Venv **3.14** + deps |
| `1_start_app.ps1` | Boot uvicorn `welcomebot.app_factory:app` |
| `run_tests.ps1` | Gate tests |
| `Deploy-MaixCam.ps1` | Sync `maixcam/` |
| `scripts/common/Import-DotEnv.ps1` | Charge `.env` (process env gagne) |
| `scripts/common/Resolve-WelcomeBotVenv.ps1` | Chemin python venv |
| `scripts/common/Write-Step.ps1` | Logs d’étape |

## Hôte `welcomebot/`

| Module | Responsabilité |
|--------|----------------|
| `app_factory` | FastAPI factory + static mount |
| `routes_attract` | Page Idle / attract HTMX |
| `map_pin` | Coords plan normalisées |
| `stand_record` | Stand typé |
| `persona_pair` | Avatar+alias pairé |
| `stands_loader` | YAML → stands |
| `personas_loader` | YAML → personas |
| `repo_paths` | Racine repo / config |
| `config_path_templates` | Dossier Jinja |

## Device `maixcam/`

| Path | Rôle |
|------|------|
| `main.py` | Stub entrypoint |
| `README.md` | Notes device |

## Config

| Path | Rôle |
|------|------|
| `config/stands.yaml` | Seed démo stands + `map_pin` |
| `config/personas.yaml` | Seed avatar+alias |

## Tests

| Path | Rôle |
|------|------|
| `tests/quality/test_guardrails.py` | SOLID fail-closed |
| `tests/test_stands_loader.py` | Charge stands démo |
| `tests/test_personas_loader.py` | Charge personas démo |
