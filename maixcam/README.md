# maixcam — apps device MaixCam

Un sous-dossier = une app MaixVision (entrypoint `main.py`).

| Dossier | Caméra | Rôle |
|---------|--------|------|
| `cam1_gesture/` | MaixCam1 | Gestes 1–4 → MQTT + MJPEG |
| `cam2_depth/` | MaixCam2 | Réservé (profondeur / YOLO) — pas encore d’entrypoint |

Runtime device : **Python 3.13** (MaixPy). Hôte PC / Pi : **3.14**.

## Package MaixVision (recommandé)

1. Ouvrir **MaixVision**.
2. Ouvrir le dossier `maixcam/cam1_gesture` (contient `main.py`).
3. Utiliser l’export / packaging MaixVision vers la caméra.
4. Sur le device, lancer l’app packagee (MaixVision pose au moins `main.py`).

Quand tu auras le `.zip` / package généré, on pourra l’ajouter au repo ou automatiser le flash.

## Déployer + tester

Prérequis Pi : Mosquitto écoute sur **toutes** les interfaces (`0_setup_rpi.ps1` écrit `conf.d/welcomebot.conf`). Sinon la cam ne peut pas publier (broker localhost-only).

```powershell
.\Deploy-MaixCam.ps1              # cam1_gesture par défaut (Wi‑Fi cam)
```

Sur la cam (SSH), demo sans vrai geste — MQTT = IP Wi‑Fi du Pi si USB down :

```bash
export WELCOMEBOT_MQTT_HOST=192.168.4.1
export WELCOMEBOT_CAM_DEMO_DIGIT=2
cd /root/welcomebot-cam1-gesture && python3 main.py
```

Vérifs :
1. Sur le Pi : `mosquitto_sub -h 127.0.0.1 -t 'welcomebot/cam/gesture' -v`
2. UI : `http://<IP_PI>:8080/` → cadran + squelette
3. Stream MJPEG : `http://<IP_CAM>:8000/stream`
4. Payload MQTT : `kind=pose` + `arm_visible` + `arm_angle_deg` + `landmarks` (17 × `{x,y,z}`)

Détails : `maixcam/cam1_gesture/README.md`.

## Env device (cam1)

| Variable | Exemple | Rôle |
|----------|---------|------|
| `WELCOMEBOT_MQTT_HOST` | `192.168.4.1` | IP USB du Pi (broker) |
| `WELCOMEBOT_MQTT_PORT` | `1883` | Port Mosquitto |
| `WELCOMEBOT_MQTT_TOPIC_GESTURE` | `welcomebot/cam/gesture` | Topic JSON pose |
