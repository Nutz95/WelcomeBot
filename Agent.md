# WelcomeBot — Agent workspace notes

Committed context for agents and humans cloning this multi-root workspace (including PC changes).

## Product intent

Forum des métiers (collégiens) : bot d’accueil sur écran portrait qui oriente les visiteurs vers les stands adaptés, via conversation courte + vision MaixCam2 + LLM distant (LM Studio).

## Workspace roots

| Folder | Role | Notes |
|--------|------|--------|
| `WelcomeBot` (ce repo) | Application hôte Python + IHM web | Code produit SOLID ; tests + guardrails |
| `CursorCodingSkills` | Skills / rules / `python_guardrails` source | Déployé via `deploy.ps1` → `.cursor/` + `tools/python_guardrails` |
| `MaixPy` | Runtime / APIs caméra Sipeed | Référence vision, YOLO depth, pose, hand gesture, VLM onboard |
| `MaixCDK` | Backbone C++ / bas niveau de MaixPy | Diguer ici si MaixPy masque un comportement |

Workspace VS Code/Cursor : `WelcomeBot.code-workspace`.

## Python versions

| Surface | Version | Pourquoi |
|---------|---------|----------|
| PC hôte (`welcomebot/`, `0_setup.ps1`) | **3.14** | Runtime moderne / free-threaded si besoin multithreading |
| MaixCam2 (`maixcam/`) | **3.13** | Aligné MaixPy sur device |

Pin hôte : `.python-version` + contrôle dans `0_setup.ps1` (`py -3.14`).

## Déploiement CodingSkills

```powershell
.\deploy.ps1 -ProjectPath "<path-to-WelcomeBot>" -Mode Copy -Languages Python
```

(Depuis `CursorCodingSkills`.) Après déploiement : reload fenêtre Cursor.

## Layout code

| Path | Rôle |
|------|------|
| `welcomebot/` | App PC FastAPI+HTMX (session, IHM, filtre CPU, LLM) |
| `maixcam/` | Code device uniquement (vision / events / MJPEG) |
| `config/` | Stands démo + `map_pin`, personas avatar+alias |
| `scripts/common/` | Helpers PowerShell (DotEnv, venv, logs) |
| `0_setup.ps1` | Venv 3.14 + deps |
| `1_start_app.ps1` | Boot uvicorn |
| `run_tests.ps1` | Gate pytest + guardrails |
| `Deploy-MaixCam.ps1` | Sync SSH `maixcam/` → caméra |
| `plans/` | Plans produit (commité, à garder au changement de PC) |
| `index.md` | Index modules / responsabilités |

## Décisions produit (v3)

- Présence cam : **YOLO depth**
- UI : **FastAPI + HTMX**, orientation portrait configurable plus tard
- Perso : **avatar + alias déjà pairés** (tirage 3–4), gestes 1–4, pas de soft-keyboard
- Filtre local CPU (tags → embeddings) → 3–5 candidats → LLM borné
- Plan salon : `map_pin` + overlay pin animé (trajets SVG plus tard)
- Config démo : `config/stands.yaml` / `config/personas.yaml` jusqu’à la liste salon réelle

## Stack cible (hôte)

- Python **3.14**
- FastAPI + HTMX + Jinja
- CandidateFilter CPU → LLM JSON (LM Studio, thinking off)
- Client MaixCam (events + MJPEG) sur le même Wi‑Fi

## Secrets / LLM distant

Ne jamais committer d’URL/token. Variables : voir `.env.example`.

- `WELCOMEBOT_LLM_BASE_URL`
- `WELCOMEBOT_LLM_API_KEY`
- `WELCOMEBOT_LLM_MODEL`
- `WELCOMEBOT_CAM_HOST` (deploy device)

Boot LLM : modèle chargé sinon load ; JSON on ; thinking off.

## Qualité

- Skills : `solid-python`, `ops-*`, `maixcam-*`
- Rules always-on sous `.cursor/rules/` (dont **python-public-docstrings**)
- Toute API publique Python (classe / fonction / méthode sans `_`) **doit** avoir une docstring
- Gate : `.\run_tests.ps1` après chaque gros chantier
- Fakes sous `tests/fakes/` ; pas de monkeypatch setattr sur collaborateurs

## Docs liées

- Plan vivant : `plans/welcome_bot_forum_metiers.md`
- Index : `index.md`
