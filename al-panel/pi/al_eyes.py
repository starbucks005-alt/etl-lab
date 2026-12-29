#!/usr/bin/env python3
"""Drives AL's two eye rings (16 lights each, chained, data on GPIO12).

Reads /tmp/al_eyes.json, which the panel server writes, and shows that color.
Needs root for the lights:   sudo python3 ~/al_panel/al_eyes.py
The server already caps the level at 30 percent, and this clamps it again.
"""
import json
import os
import time

from al_eyes_math import eye_level, mouth_frame, strip_frame

try:
    from al_alert import alert_frame        # the alert tiers: the mouth strip breathes for a watch and flashes for urgent
except ImportError:
    alert_frame = None

try:
    from al_sentry import is_quiet          # armed and watching silently: every light is dark, alerts too (Dr. O, 2026-12-29)
except ImportError:
    def is_quiet():
        return False

HERE = os.path.dirname(os.path.abspath(__file__))


def _eye_leds():
    """How many lights both eyes have in all. A file called eye_leds next to this one holds the number (Astro and Astri have two rings
    of 12, so 24); 0 means no eye rings at all (a Guardian, whose only lights are the mouth strip); no file, or a number that makes no
    sense, means 32, two rings of 16 (AL, Astra, Ted)."""
    try:
        n = int(open(os.path.join(HERE, "eye_leds")).read().strip())
    except (OSError, ValueError):
        return 32
    return n if n == 0 or 2 <= n <= 144 else 32


EYE_LEDS = _eye_leds()


def _strip_leds():
    """A light strip chained after the eye rings (a Guardian). A file called strip_leds next to this one holds how many lights it has; no file, no strip."""
    try:
        return max(0, min(144, int(open(os.path.join(HERE, "strip_leds")).read().strip())))
    except (OSError, ValueError):
        return 0


STRIP = _strip_leds()
if not EYE_LEDS and not STRIP:
    EYE_LEDS = 32                   # no eyes and no strip is a mistake in the files, not a robot
MOUTH_ONLY = EYE_LEDS == 0          # the strip is the mouth: red, and it sweeps slowly when she is quiet
LED_COUNT = EYE_LEDS + STRIP
LED_PIN = 12        # GPIO12, physical pin 32


def _is_pi5():
    """2026-11-07: rpi_ws281x cannot drive lights on a Pi 5 ("Hardware revision is not supported"). A Pi 5 uses the Adafruit Pi 5 NeoPixel
    library instead, on the same pin. Every other Pi keeps rpi_ws281x exactly as before."""
    try:
        return b"Raspberry Pi 5" in open("/proc/device-tree/model", "rb").read()
    except OSError:
        return False


if _is_pi5():
    import board
    import neopixel
    _px = neopixel.NeoPixel(board.D12, LED_COUNT, brightness=1.0, auto_write=False, pixel_order=neopixel.GRB)

    def Color(r, g, b):
        return (r, g, b)

    class _Pi5Strip:
        def begin(self):
            pass

        def setPixelColor(self, i, c):
            _px[i] = c

        def show(self):
            _px.show()

    strip = _Pi5Strip()
else:
    from rpi_ws281x import Color, PixelStrip
    strip = PixelStrip(LED_COUNT, LED_PIN, 800000, 10, False, 255, 0)
strip.begin()

DEFAULT = {"r": 31, "g": 183, "b": 201, "level": 0.12}
REFRESH_SECONDS = 2   # the rings forget their color when they lose power, so it is sent again every few seconds
last = None
last_sent = 0.0
last_lvl = None
last_frame = None
BREATHE = not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "eyes_still"))   # a file called eyes_still next to this one turns the slow breathing off
while True:
    try:
        with open("/tmp/al_eyes.json") as f:
            d = json.load(f)
    except Exception:
        d = DEFAULT
    now_t = time.time()
    lvl = round(eye_level(d, now_t, BREATHE), 3)
    try:
        with open("/tmp/al_alert.json") as f:
            light = json.load(f)
        tier = int(light.get("tier", 0))
        if tier == 2 and light.get("until") and now_t > float(light["until"]):
            tier = 0                    # the pulse's time is up; the banner stays on the panel
    except Exception:
        tier = 0
    sweep = mouth_frame if MOUTH_ONLY else strip_frame
    frame = [round(v, 2) for v in sweep(STRIP, now_t, bool(d.get("speaking")))] if STRIP else []
    alerting = bool(STRIP and alert_frame and (tier == 3 or (tier == 2 and not d.get("speaking"))))
    if alerting:
        frame = [round(v, 2) for v in alert_frame(STRIP, now_t, tier)]       # red, and a flash goes over her speaking sweep
    if is_quiet():
        lvl, frame, alerting = 0.0, [0.0] * STRIP, False
    if lvl != last_lvl or d != last or frame != last_frame or now_t - last_sent > REFRESH_SECONDS:
        c = Color(int(d["r"] * lvl), int(d["g"] * lvl), int(d["b"] * lvl))
        for i in range(EYE_LEDS):
            strip.setPixelColor(i, c)
        slvl = max(0.0, min(0.30, float(d.get("level", 0.12)) * 1.6))        # the strip is capped like the eyes, a little brighter so it reads from across a room
        for j, v in enumerate(frame):
            if alerting or MOUTH_ONLY:
                red = int(255 * 0.45 * v) if alerting or float(d.get("level", 0.12)) > 0 else 0      # lights turned off on the panel turns the mouth off too, but never an alert
                strip.setPixelColor(EYE_LEDS + j, Color(red, 0, 0))
            else:
                strip.setPixelColor(EYE_LEDS + j, Color(int(d["r"] * slvl * v), int(d["g"] * slvl * v), int(d["b"] * slvl * v)))
        strip.show()
        last_frame = frame
        last = d
        last_lvl = lvl
        last_sent = time.time()
    time.sleep(0.05)
