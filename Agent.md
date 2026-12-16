# WelcomeBot — Agent workspace notes

Committed context for agents and humans cloning this multi-root workspace (including PC changes).

## Product intent

Forum des métiers (collégiens) : bot d’accueil sur écran portrait qui oriente les visiteurs vers les stands adaptés, via conversation courte + vision MaixCam + LLM distant (LM Studio).

## Workspace roots

| Folder | Role | Notes |
|--------|------|--------|
| `WelcomeBot` (ce repo) | App hôte / orchestration | Python SOLID, IHM, LLM, MQTT client |
| `CursorCodingSkills` | Skills / rules / guardrails | `deploy.ps1` → `.cursor/` + `tools/` |
| `MaixPy` / `MaixCDK` | Référence Sipeed | Vision, JpegStreamer, hand gesture |
| `TubeRecognitionAI` | Outillage MaixCam éprouvé | Dashboard SSH / flash / deploy cam |

Workspace : `WelcomeBot.code-workspace`.

## Hardware topology (cible)

```text
[MaixCam1 USB NDIS] ---- USB ---- [Raspberry Pi + écran]
                                      | Wi-Fi (dev)
                                      v
                              [PC / LLM LM Studio]
```

| Nœud | Rôle |
|------|------|
| **MaixCam1** | JpegStreamer MJPEG + détection signes / doigts ; publie télémétrie (MQTT si broker sur Pi) |
| **Raspberry Pi** | Affichage + app WelcomeBot + **Mosquitto** ; appelle LLM internet |
| **PC (dev)** | Same stack ; Wi-Fi vers Pi pour SSH / MQTT |

MaixCam2 (YOLO depth) reste une option ultérieure ; v1 gestures+stream = Cam1.

## Python versions

| Surface | Version |
|---------|---------|
| PC / Pi hôte (`welcomebot/`) | **3.14** (Pi : à confirmer selon image ; sinon 3.13+ documenté) |
| MaixCam device | **3.13** (MaixPy) |

## Scripts

| Script | Rôle |
|--------|------|
| `0_setup.ps1` | Venv Python hôte + deps |
| `0_setup_rpi.ps1` | SSH key → Pi (`WELCOMEBOT_RPI_*`) + install Mosquitto |
| `1_start_app.ps1` | Uvicorn local |
| `1_terminal2Rpi.ps1` | Shell SSH Pi (+ upload/exec) |
| `2_deploy_to_rpi.ps1` | Deploy + kill + start Pi **:8080** (`welcomebot` / `-bg` / `-stop`) |
| `run_tests.ps1` | Gate tests |
| `Deploy-MaixCam.ps1` | Zip+scp cam ; `-InstallApp` installe dans le launcher |
| `Package-MaixCam.ps1` | Package Maix (`maixtool release`) sans IDE |

Aucune credential en dur : tout via `.env` / env process.

## Variables clés (voir `.env.example`)

- `WELCOMEBOT_RPI_HOST` / `WELCOMEBOT_RPI_USER` (ex. `nra`)
- `WELCOMEBOT_MQTT_HOST` / port / topics gesture+presence
- `WELCOMEBOT_CAM_HOST` / `WELCOMEBOT_CAM_BASE_URL` (IP USB vue depuis le Pi)
- LLM : `WELCOMEBOT_LLM_*`

## Décisions produit

- UI FastAPI + HTMX ; perso avatar+alias pairés ; gestes 1–4
- Filtre CPU local → LLM borné aux candidats
- **MQTT sur le Pi** : caméra publie inférences ; Pi consomme + LLM
- Plan stands + `map_pin` ; seed `config/*.yaml`

## Qualité

- Docstrings publiques obligatoires (`PublicDocstringGuard`)
- Gate : `.\run_tests.ps1`
- Fakes sous `tests/fakes/`

## Docs

- Plan : `plans/welcome_bot_forum_metiers.md`
- Index : `index.md`

## Note outillage TubeRecognitionAI

« Fix local SSH known_hosts » = **PC local seulement**. Pour supprimer le prompt MDP caméra : **Setup SSH + USB IP** (installe `authorized_keys`).
