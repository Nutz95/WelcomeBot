#Requires -Version 5.1
<#
.SYNOPSIS
  Deploy WelcomeBot to the Raspberry Pi, kill any residual uvicorn, and start it.

.DESCRIPTION
  One-shot from the PC:
    .\2_deploy_to_rpi.ps1

  Uploads welcomebot/ config/ requirements.txt (no __pycache__), installs venv deps,
  installs launchers under ~/.local/bin (always usable after a new terminal),
  kills any residual uvicorn, starts the app on :8080.

  On the Pi after deploy:
    welcomebot       kill residual + run foreground (terminal)
    welcomebot-bg    kill residual + run background
    welcomebot-stop  kill residual only
    Desktop icon     WelcomeBot → same as welcomebot-bg

  Open from this PC: http://<WELCOMEBOT_RPI_HOST>:8080
  (not :8000 — that port is local 1_start_app.ps1 only)
#>
param(
    [switch]$SkipRestart,
    [switch]$WhatIf
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Lib = Join-Path $Root "scripts\common"
$WebPort = 8080

. (Join-Path $Lib "Import-DotEnv.ps1")
. (Join-Path $Lib "Write-Step.ps1")
. (Join-Path $Lib "Resolve-RpiSsh.ps1")
Import-DotEnv -Path (Join-Path $Root ".env") -Overwrite

$settings = Resolve-RpiSshSettings
$remoteDir = $env:WELCOMEBOT_RPI_APP_DIR
if (-not $remoteDir) {
    throw "Set WELCOMEBOT_RPI_APP_DIR in .env (private app path on the Pi)."
}
$sshArgs = Get-RpiSshArgumentList -Settings $settings -BatchMode
$scpBase = @(
    "-P", $settings.Port,
    "-o", "StrictHostKeyChecking=accept-new",
    "-i", $settings.IdentityFile
)

Write-Step -Message "Deploy host app -> $($settings.Remote):$remoteDir"

if ($WhatIf) {
    Write-Host "WHATIF: mkdir $remoteDir"
    Write-Host "WHATIF: tar upload welcomebot config requirements.txt (no __pycache__)"
    Write-Host "WHATIF: remote venv + ~/.local/bin/welcomebot* + kill + uvicorn :$WebPort"
    exit 0
}

$mkdirCmd = 'mkdir -p ''' + $remoteDir + '/logs'' "$HOME/.local/bin" "$HOME/bin" "$HOME/.local/share/applications"'
& ssh @sshArgs $settings.Remote $mkdirCmd
if ($LASTEXITCODE -ne 0) {
    throw "ssh mkdir failed with exit $LASTEXITCODE"
}

foreach ($item in @("welcomebot", "config", "requirements.txt")) {
    $local = Join-Path $Root $item
    if (-not (Test-Path -LiteralPath $local)) {
        throw "Missing deploy item: $item"
    }
}

Write-Step -Message "Upload tree (tar, exclude __pycache__)"
$tarArgs = @(
    "-cf", "-",
    "--exclude=__pycache__",
    "--exclude=*.pyc",
    "-C", $Root,
    "welcomebot",
    "config",
    "requirements.txt"
)
& tar @tarArgs | & ssh @sshArgs $settings.Remote "cd '$remoteDir' && tar -xf -"
if ($LASTEXITCODE -ne 0) {
    throw "tar|ssh upload failed with exit $LASTEXITCODE"
}

$envFile = Join-Path $Root ".env"
if (Test-Path -LiteralPath $envFile) {
    Write-Step -Message "Upload .env (LF endings)"
    & scp @scpBase $envFile "$($settings.Remote):$remoteDir/.env"
    if ($LASTEXITCODE -ne 0) {
        throw "scp .env failed with exit $LASTEXITCODE"
    }
    # On the Pi, MQTT must hit local Mosquitto (cam uses the Pi LAN/USB IP instead).
    & ssh @sshArgs $settings.Remote "sed -i 's/\r$//' '$remoteDir/.env' && sed -i 's/^WELCOMEBOT_MQTT_HOST=.*/WELCOMEBOT_MQTT_HOST=127.0.0.1/' '$remoteDir/.env'"
    if ($LASTEXITCODE -ne 0) {
        throw "normalize .env for Pi failed with exit $LASTEXITCODE"
    }
}

$bootstrap = @"
set -e
cd '$remoteDir'
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv
fi
. .venv/bin/activate
if .venv/bin/python -c 'import fastapi, uvicorn, jinja2, httpx, yaml, paho.mqtt.client' >/dev/null 2>&1; then
  echo 'python deps already importable — skip pip'
else
  echo 'deps missing — pip install (45s cap, continue if imports already work)'
  if ! timeout 45 pip install -q -r requirements.txt; then
    if .venv/bin/python -c 'import fastapi, uvicorn, httpx, paho.mqtt.client' >/dev/null 2>&1; then
      echo 'pip failed but runtime imports ok — continue'
    else
      echo 'pip failed and required imports are missing' >&2
      exit 1
    fi
  fi
fi
"@
$bootstrap = $bootstrap.Replace("`r", "")

Write-Step -Message "Remote venv + pip install"
& ssh @sshArgs $settings.Remote $bootstrap
if ($LASTEXITCODE -ne 0) {
    throw "remote bootstrap failed with exit $LASTEXITCODE"
}

# Remote bash: install launchers into ~/.local/bin (Pi profile already prefers that path)
# and mirror into ~/bin; patch .bashrc so GUI terminals see the commands.
$remoteScript = @'
set -e
APP_DIR='__APP_DIR__'
WEB_PORT='__WEB_PORT__'
BIN_DIR="$HOME/.local/bin"
mkdir -p "$BIN_DIR" "$HOME/bin" "$HOME/.local/share/applications" "$APP_DIR/logs"

install_launcher() {
  local name="$1"
  local body="$2"
  printf '%s\n' "$body" > "$BIN_DIR/$name"
  chmod +x "$BIN_DIR/$name"
  ln -sfn "$BIN_DIR/$name" "$HOME/bin/$name"
}

STOP_BODY=$(cat << EOF
#!/bin/bash
set -euo pipefail
pkill -f 'uvicorn welcomebot.app_factory:app' >/dev/null 2>&1 || true
echo "welcomebot stopped"
EOF
)

FG_BODY=$(cat << EOF
#!/bin/bash
set -euo pipefail
APP_DIR="\${WELCOMEBOT_HOME:-__APP_DIR__}"
WEB_PORT="\${WELCOMEBOT_WEB_PORT:-__WEB_PORT__}"
pkill -f 'uvicorn welcomebot.app_factory:app' >/dev/null 2>&1 || true
cd "\$APP_DIR" || exit 1
if [ -f .env ]; then
  set -a
  . <(tr -d '\r' < .env)
  set +a
fi
exec "\$APP_DIR/.venv/bin/python" -m uvicorn welcomebot.app_factory:app --host 0.0.0.0 --port "\$WEB_PORT" --no-access-log
EOF
)

BG_BODY=$(cat << EOF
#!/bin/bash
set -euo pipefail
APP_DIR="\${WELCOMEBOT_HOME:-__APP_DIR__}"
WEB_PORT="\${WELCOMEBOT_WEB_PORT:-__WEB_PORT__}"
mkdir -p "\$APP_DIR/logs"
pkill -f 'uvicorn welcomebot.app_factory:app' >/dev/null 2>&1 || true
sleep 0.3
cd "\$APP_DIR" || exit 1
if [ -f .env ]; then
  set -a
  . <(tr -d '\r' < .env)
  set +a
fi
setsid "\$APP_DIR/.venv/bin/python" -m uvicorn welcomebot.app_factory:app --host 0.0.0.0 --port "\$WEB_PORT" --no-access-log \
  >"\$APP_DIR/logs/web.log" 2>&1 </dev/null &
echo "\$!"
EOF
)

DESKTOP_BODY=$(cat << EOF
#!/bin/bash
set -euo pipefail
APP_DIR="\${WELCOMEBOT_HOME:-__APP_DIR__}"
WEB_PORT="\${WELCOMEBOT_WEB_PORT:-__WEB_PORT__}"
"$BIN_DIR/welcomebot-bg" >/dev/null
URL="http://127.0.0.1:\${WEB_PORT}"
if command -v notify-send >/dev/null 2>&1; then
  notify-send "WelcomeBot" "Démarré — \${URL}" || true
fi
if command -v xdg-open >/dev/null 2>&1; then
  xdg-open "\${URL}" >/dev/null 2>&1 || true
fi
EOF
)

install_launcher welcomebot-stop "$STOP_BODY"
install_launcher welcomebot "$FG_BODY"
install_launcher welcomebot-bg "$BG_BODY"
install_launcher welcomebot-desktop "$DESKTOP_BODY"

DESKTOP_FILE="$HOME/.local/share/applications/welcomebot.desktop"
cat > "$DESKTOP_FILE" << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=WelcomeBot
Comment=Start WelcomeBot and open http://127.0.0.1:__WEB_PORT__
Exec=$BIN_DIR/welcomebot-desktop
Path=__APP_DIR__
Icon=applications-internet
Terminal=false
Categories=Utility;
StartupNotify=true
EOF
chmod +x "$DESKTOP_FILE"
if [ -d "$HOME/Desktop" ]; then
  cp "$DESKTOP_FILE" "$HOME/Desktop/WelcomeBot.desktop"
  chmod +x "$HOME/Desktop/WelcomeBot.desktop"
  # Raspberry Pi OS: right-click → Allow Launching, or mark trusted:
  if command -v gio >/dev/null 2>&1; then
    gio set "$HOME/Desktop/WelcomeBot.desktop" metadata::trusted true 2>/dev/null || true
  fi
fi

# GUI terminals are often non-login shells → need .bashrc, not only .profile.
ensure_path_line() {
  local file="$1"
  touch "$file"
  if ! grep -q 'WelcomeBot launcher PATH' "$file" 2>/dev/null; then
    printf '\n# WelcomeBot launcher PATH\nexport PATH="$HOME/.local/bin:$HOME/bin:$PATH"\n' >> "$file"
  fi
}
ensure_path_line "$HOME/.bashrc"
ensure_path_line "$HOME/.profile"
'@
$remoteScript = $remoteScript.Replace('__APP_DIR__', $remoteDir).Replace('__WEB_PORT__', "$WebPort")

if (-not $SkipRestart) {
    $remoteScript += @'

"$HOME/.local/bin/welcomebot-bg" >/dev/null
sleep 1
if ! pgrep -f 'uvicorn welcomebot.app_factory:app' >/dev/null; then
  echo 'uvicorn failed to start; last log lines:' >&2
  tail -n 40 "$APP_DIR/logs/web.log" >&2 || true
  exit 1
fi
echo welcomebot-web-started
exit 0
'@
    Write-Step -Message "Install launchers + kill residual + start on :$WebPort"
}
else {
    Write-Step -Message "Install ~/.local/bin/welcomebot* launchers (skip restart)"
}

$remoteScript = $remoteScript.Replace("`r", "")
$remoteB64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($remoteScript))
& ssh @sshArgs $settings.Remote "echo $remoteB64 | base64 -d | bash"
if ($LASTEXITCODE -ne 0) {
    throw "remote launcher/restart failed with exit $LASTEXITCODE"
}

$url = "http://$($settings.Host):$WebPort"
Write-Host ""
Write-Host "Deploy OK — open: $url" -ForegroundColor Green
Write-Host "  (port $WebPort, not 8000)" -ForegroundColor Yellow
Write-Host "On the Pi (new terminal): welcomebot | welcomebot-bg | welcomebot-stop" -ForegroundColor Green
