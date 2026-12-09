# WelcomeBot

Bot d’accueil pour un forum des métiers : écran hôte (FastAPI + HTMX) + vision MaixCam2 + LLM distant.

## Scripts (index)

| Script | Rôle |
|--------|------|
| `0_setup.ps1` | Crée `.venv` et installe `requirements.txt` |
| `1_start_app.ps1` | Charge `.env`, utilise le venv, démarre l’app hôte |
| `run_tests.ps1` | Gate pytest + guardrails SOLID |
| `Deploy-MaixCam.ps1` | Sync SSH de `maixcam/` vers la caméra |

Helpers partagés : `scripts/common/`.

## Python

- **PC hôte** : CPython **3.14** (`0_setup.ps1` / `.python-version`)
- **MaixCam2** : **3.13** (runtime device / MaixPy)

## Démarrage rapide

```powershell
copy .env.example .env
.\0_setup.ps1
.\1_start_app.ps1
.\run_tests.ps1
```

Ouvre `http://127.0.0.1:8000` (layout prévu portrait ; orientation configurable plus tard).

## Layout

| Path | Rôle |
|------|------|
| `welcomebot/` | App PC (IHM, session, filtre, LLM) |
| `maixcam/` | Code device uniquement |
| `config/` | Stands démo + personas (avatar+alias) |
| `tests/` | Unitaires + qualité |

## Config démo

`config/stands.yaml` et `config/personas.yaml` sont des **graines de simulation** (cuisine, dev, chauffeur, armée, gendarmerie, santé…). Remplace-les quand la liste réelle du salon arrive ; les `map_pin` (0..1) servent à l’overlay plan.
