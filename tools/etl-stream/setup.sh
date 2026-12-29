#!/bin/bash
# One time setup on an Ubuntu 24.04 computer. Asks for the YouTube stream key and keeps it on this computer only.
# Safe to run again, for example to change the key.
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "Please start this with: sudo bash setup.sh"; exit 1; }
SRC="https://raw.githubusercontent.com/starbucks005-alt/etl-lab/main/tools/etl-stream"
echo
echo "Paste your YouTube stream key and press Enter."
echo "Nothing will show while you paste. That is on purpose."
read -rs KEY </dev/tty
KEY="$(printf %s "$KEY" | tr -d '[:space:]')"
[[ "$KEY" =~ ^[A-Za-z0-9-]{16,60}$ ]] || { echo "That does not look like a stream key. Nothing was changed. Run this again."; exit 1; }
echo "Got it. Installing, about 3 minutes."
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq curl xvfb ffmpeg fonts-liberation fonts-noto-color-emoji >/dev/null
if ! command -v google-chrome-stable >/dev/null; then
  T="$(mktemp -d)"; chmod 755 "$T"
  curl -fsSL -o "$T/chrome.deb" https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
  apt-get install -y -qq "$T/chrome.deb" >/dev/null; rm -rf "$T"
fi
id etlstream >/dev/null 2>&1 || useradd --system --create-home --shell /usr/sbin/nologin etlstream
install -d -m 755 /opt/etl-stream
curl -fsSL -o /opt/etl-stream/run.sh "$SRC/run.sh"; chmod 755 /opt/etl-stream/run.sh
curl -fsSL -o /opt/etl-stream/office-loop.mp3 https://emerging-tech-lab.com/office-loop.mp3
(umask 077; printf 'YT_KEY=%s\n' "$KEY" > /etc/etl-stream.env)
cat > /etc/systemd/system/etl-stream.service <<'S'
[Unit]
Description=ETL broadcast to YouTube
After=network-online.target
Wants=network-online.target
StartLimitIntervalSec=0
[Service]
User=etlstream
EnvironmentFile=/etc/etl-stream.env
ExecStart=/opt/etl-stream/run.sh
Restart=always
RestartSec=10
PrivateTmp=true
[Install]
WantedBy=multi-user.target
S
systemctl daemon-reload
systemctl enable -q etl-stream
systemctl restart etl-stream
echo "Starting the stream..."; sleep 40
if systemctl is-active -q etl-stream && pgrep -u etlstream ffmpeg >/dev/null; then
  echo; echo "DONE. The picture is going to YouTube. Give it a minute, then look at your channel."
else
  echo; echo "NOT WORKING YET. Send Claude a screenshot of the lines below."
  journalctl -u etl-stream -n 15 --no-pager -o cat | sed "s/$KEY/HIDDEN/g"
fi
