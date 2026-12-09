# maixcam — code device MaixCam2

Python déployé sur la caméra Sipeed (présence, gestes, API events, MJPEG).

Runtime device cible : **Python 3.13** (MaixCam2 / MaixPy). Le PC hôte reste en **3.14**.

Ne pas y mettre la logique LLM / IHM forum : ça vit dans `welcomebot/` sur le PC hôte.

## Deploy

Depuis la racine WelcomeBot :

```powershell
.\Deploy-MaixCam.ps1
```

Variables : voir `.env.example` (`WELCOMEBOT_CAM_HOST`, etc.).

## Modules prévus

| Module | Rôle |
|--------|------|
| `main.py` | Entrée process device |
| `presence_pipeline` | YOLO ± depth / pose |
| `gesture_digits` | Landmarks → chiffres 1–4 |
| `event_api` | HTTP summary + stream |
| `model_slots` | 1–2 modèles NPU |
