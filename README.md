# WelcomeBot

Bot d’accueil pour un forum des métiers : écran hôte (FastAPI + HTMX) + vision MaixCam2 + LLM distant.

## Scripts (index)

| Script | Rôle |
|--------|------|
| `0_setup.ps1` | Crée `.venv` et installe `requirements.txt` |
| `0_setup_rpi.ps1` | SSH key sur le Pi (`WELCOMEBOT_RPI_*`) + Mosquitto |
| `1_start_app.ps1` | Charge `.env`, utilise le venv, démarre l’app hôte |
| `1_terminal2Rpi.ps1` | SSH interactif / commande / upload+exec script |
| `2_deploy_to_rpi.ps1` | Deploy + kill residual + start on Pi **:8080** |
| `run_tests.ps1` | Gate pytest + guardrails SOLID |
| `Deploy-MaixCam.ps1` | Deploy cam SSH (zip) ; `-InstallApp` → launcher |
| `Package-MaixCam.ps1` | Package app sans MaixVision (`maixtool release`) |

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

Sur un **Raspberry Pi 3B**, préfère **Chromium** en kiosk plutôt que Firefox (MJPEG + canvas y sont nettement plus lourds). Mets `WELCOMEBOT_UI_PROFILE=kiosk` dans `.env` pour alléger la page (pas de zoom / barre démo, poll pose plus espacé).

## Layout

| Path | Rôle |
|------|------|
| `welcomebot/` | App PC (IHM, session, filtre, LLM) |
| `maixcam/cam1_gesture/` | App MaixCam1 (`main.py` MaixVision) |
| `maixcam/cam2_depth/` | Réservé MaixCam2 profondeur |
| `config/` | Stands démo + personas (avatar+alias) |
| `tests/` | Unitaires + qualité |

## Config démo

`config/stands.yaml` et `config/personas.yaml` sont des **graines de simulation** (cuisine, dev, chauffeur, armée, gendarmerie, santé…). Remplace-les quand la liste réelle du salon arrive ; les `map_pin` (0..1) servent à l’overlay plan.
