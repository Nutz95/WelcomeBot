# cam1_gesture — MaixCam1

App MaixVision / `maixtool` : `main.py` = gestes + MJPEG + MQTT + bouton **EXIT**.

## Package sans MaixVision

```powershell
# officiel (pip install maixtool)
.\Package-MaixCam.ps1

# deploy fichiers SSH (debug)
.\Deploy-MaixCam.ps1

# install dans le launcher Maix (= équivalent MaixVision deploy)
.\Deploy-MaixCam.ps1 -InstallApp -SkipRestart
```

Sur device : `app_store_cli install /tmp/….zip` ou scan QR via `maixtool deploy` dans ce dossier.

## Lancer

| Mode | Commande |
|------|----------|
| Launcher | ouvrir **WelcomeBot**, touche **EXIT** en haut à droite pour quitter |
| MaixVision Run | OK si l’app est déjà installée (`-InstallApp`) — `main.py` bootstrap `/maixapp/apps/welcomebot` |
| SSH debug | `cd /maixapp/apps/welcomebot` (ou `/root/welcomebot-cam1-gesture`) puis `python3 main.py` |
| SSH + free display | `export WELCOMEBOT_CAM_STOP_LAUNCHER=1` (ne pas utiliser en app packagée) |

Ne lance pas un `main.py` isolé : MaixVision copie seulement ce fichier dans `/tmp/maixpy_run/`.

## Écran noir / stream disabled

1. Ne **pas** tuer le launcher quand l’app est lancée depuis le menu.
2. Au boot de l’app tu dois voir le splash « WelcomeBot loading… ».
3. Puis `maix backend: ready` et caméra + bouton EXIT rouge.
4. `jpeg stream enabled=False` : lire la ligne `jpeg stream error:` ; le flux est optionnel (`WELCOMEBOT_CAM_STREAM=0` pour isoler).

## `CVI_NN_RegisterModel: symbol not found`

Sur certaines images, `/lib/libcviruntime.so` ne satisfait pas le linker alors que
`/usr/bin/lib/libcviruntime.so` exporte le symbole. `main.py` précharge ces libs
(`cvi_runtime_preloader.py`) avant tout `import maix`.

SSH sans preload :
```bash
python3 -c "from maix import camera; print('ok')"   # peut échouer
```

SSH OK :
```bash
cd /maixapp/apps/welcomebot
export WELCOMEBOT_MQTT_HOST=192.168.4.1
# optionnel: liberer l'ecran
export WELCOMEBOT_CAM_STOP_LAUNCHER=1
./run_ssh.sh
# ou: python3 main.py   # preload integre
```

`last_run.log` qui cite `gesture_classifier` = même bug NPU sur l’app stock Sipeed,
pas seulement WelcomeBot. Long terme : update runtime / reflash OS pour aligner `/lib`.

## MQTT sync navigateur

Payload : `kind=pose`, `arm_visible`, `arm_angle_deg`, `landmarks[17]`,
`frame_id`, `ts_ms`, `frame_width`, `frame_height`.
