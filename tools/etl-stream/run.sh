#!/bin/bash
# Opens the ETL broadcast page in a browser and sends the picture to YouTube.
# Settings come from /etc/etl-stream.env. The YouTube stream key lives only there.
set -u
URL="${URL:-https://emerging-tech-lab.com/broadcast.html}"
OUT="${OUT:-rtmps://a.rtmps.youtube.com/live2/${YT_KEY:?no stream key set}}"
CHROME="${CHROME:-google-chrome-stable}"
W="${W:-1920}"; H="${H:-1080}"; FPS="${FPS:-15}"; RATE="${RATE:-3000}"
PORT="${PORT:-9222}"
SOUND="${SOUND:-/opt/etl-stream/office-loop.mp3}"   # Dr. O's office sound, played over and over
export DISPLAY="${DISP:-:99}"
WORK="$(mktemp -d)"
trap 'kill $(jobs -p) 2>/dev/null; wait 2>/dev/null; rm -rf "$WORK"' EXIT
trap 'exit 0' TERM INT

page_ok() { curl -fsSL -m 20 "$URL" | grep -q "<title>ETL Lab"; }
until page_ok; do echo "The broadcast page is not answering. Trying again in 30 seconds."; sleep 30; done

Xvfb "$DISPLAY" -screen 0 "${W}x${H}x24" -nolisten tcp &
XV=$!
sleep 2
# shellcheck disable=SC2086
"$CHROME" --kiosk --no-first-run --no-default-browser-check --disable-infobars \
  --disable-session-crashed-bubble --disable-features=Translate --hide-scrollbars \
  --user-data-dir="$WORK/profile" --window-position=0,0 --window-size="$W,$H" \
  --remote-debugging-address=127.0.0.1 --remote-debugging-port="$PORT" \
  ${CHROME_EXTRA:-} "$URL" >"$WORK/chrome.log" 2>&1 &
CH=$!
sleep "${WARM:-15}"

# Only the broadcast page may go out. Any other page (a login page, an error) stops the stream.
showing_page() { curl -fs -m 5 "http://127.0.0.1:$PORT/json" | grep -q "\"url\": \"$URL"; }
showing_page || { echo "The browser is not on the broadcast page. Starting over."; exit 1; }

ffmpeg -hide_banner -loglevel warning -nostdin \
  -f x11grab -draw_mouse 0 -framerate "$FPS" -video_size "${W}x${H}" -i "$DISPLAY" \
  -stream_loop -1 -re -i "$SOUND" \
  -map 0:v -map 1:a -af "volume=${VOLUME_DB:-0}dB,aresample=async=1" -ar 44100 -ac 2 \
  -c:v libx264 -preset veryfast -pix_fmt yuv420p -b:v "${RATE}k" -maxrate "${RATE}k" -bufsize "$((RATE*2))k" \
  -g "$((FPS*2))" -c:a aac -b:a 128k -f flv "$OUT" &
FF=$!
echo "Streaming $URL"

bad=0
while kill -0 "$XV" 2>/dev/null && kill -0 "$CH" 2>/dev/null && kill -0 "$FF" 2>/dev/null; do
  if showing_page; then bad=0; else bad=$((bad+1)); fi
  if [ "$bad" -ge 3 ]; then echo "The browser left the broadcast page. Starting over."; exit 1; fi
  sleep "${CHECK:-10}" & wait $!
done
echo "Something stopped. Starting over."
exit 1
