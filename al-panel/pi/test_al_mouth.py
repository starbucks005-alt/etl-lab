"""The mouth strip. Runs al_eyes.py itself against pretend lights, so no Pi is needed."""
import builtins
import io
import json
import os
import runpy
import sys
import tempfile
import types
import unittest
from unittest import mock

import al_alert
import al_eyes_math as m

HERE = os.path.dirname(os.path.abspath(__file__))


class Stop(Exception):
    pass


def run_driver(files, state, tier=0, ticks=60, until=None):
    """files is what sits next to the driver, for example {"eye_leds": "0", "strip_leds": "5"}. Returns every frame it showed."""
    shown, px, clock = [], {}, [1000.0]

    class Lights:
        def __init__(self, count, *a):
            self.count = count

        def begin(self):
            pass

        def setPixelColor(self, i, c):
            assert 0 <= i < self.count
            px[i] = c

        def show(self):
            shown.append([px[i] for i in range(self.count)])

    fake = types.ModuleType("rpi_ws281x")
    fake.PixelStrip = Lights
    fake.Color = lambda r, g, b: (r, g, b)
    real_open = builtins.open

    def fake_open(path, *a, **k):
        name = os.path.basename(str(path))
        if name in ("eye_leds", "strip_leds"):
            if name not in files:
                raise FileNotFoundError(name)
            return io.StringIO(files[name])
        if name == "al_eyes.json":
            return io.StringIO(json.dumps(state))
        if name == "al_alert.json":
            return io.StringIO(json.dumps({"tier": tier, "until": until}))
        if name == "model":
            raise FileNotFoundError(name)
        return real_open(path, *a, **k)

    def sleep(s):
        clock[0] += s
        if len(shown) >= ticks or clock[0] > 1000.0 + ticks * 3:
            raise Stop

    with mock.patch.dict(sys.modules, {"rpi_ws281x": fake}), mock.patch("builtins.open", fake_open), \
            mock.patch("time.sleep", sleep), mock.patch("time.time", lambda: clock[0]):
        try:
            runpy.run_path(os.path.join(HERE, "al_eyes.py"))
        except Stop:
            pass
    return shown


MOUTH = {"eye_leds": "0", "strip_leds": "5"}
STATE = {"r": 31, "g": 183, "b": 201, "level": 0.12}


def peak(frames):
    return max(c[0] for f in frames for c in f)


class MouthMath(unittest.TestCase):
    def test_quiet_is_dim_and_moving_speaking_is_bright(self):
        quiet = [m.mouth_frame(5, t / 20, False) for t in range(200)]
        loud = [m.mouth_frame(5, t / 20, True) for t in range(200)]
        self.assertTrue(0 < max(map(max, quiet)) <= m.MOUTH_QUIET)
        self.assertGreater(max(map(max, loud)), 0.9)
        self.assertEqual({f.index(max(f)) for f in quiet}, {0, 1, 2, 3, 4})


class Driver(unittest.TestCase):
    def test_mouth_only_is_red_whatever_color_the_panel_sends(self):
        frames = run_driver(MOUTH, STATE)
        self.assertTrue(all(len(f) == 5 for f in frames))
        self.assertTrue(all(g == 0 and b == 0 for f in frames for _, g, b in f))
        self.assertTrue(0 < peak(frames) < 40)

    def test_speaking_is_brighter(self):
        self.assertGreater(peak(run_driver(MOUTH, dict(STATE, speaking=True))), 90)

    def test_lights_off_is_dark_but_an_alert_still_shows(self):
        off = dict(STATE, level=0)
        self.assertEqual(peak(run_driver(MOUTH, off, ticks=5)), 0)
        self.assertGreater(peak(run_driver(MOUTH, off, tier=3)), 90)

    def test_pulse_stops_when_its_time_is_up(self):
        # the pretend clock starts at 1000
        self.assertGreater(peak(run_driver(MOUTH, STATE, tier=2, until=5000)), 90)
        self.assertLess(peak(run_driver(MOUTH, STATE, tier=2, until=999)), 40)
        self.assertGreater(peak(run_driver(MOUTH, STATE, tier=3, until=999)), 90)

    def test_the_light_signal_carries_the_end_of_the_pulse(self):
        with tempfile.TemporaryDirectory() as tmp:
            light = os.path.join(tmp, "light.json")
            d = {"active": [{"tier": 2, "t": 1000}, {"tier": 2, "t": 1100}, {"tier": 1, "t": 1200}]}
            al_alert.write_light(d, 1200, light)
            with open(light) as f:
                self.assertEqual(json.load(f), {"tier": 2, "until": 1100 + al_alert.PULSE_MINUTES * 60})
            al_alert.write_light(d, 99999, light)
            with open(light) as f:
                self.assertEqual(json.load(f), {"tier": 0})

    def test_robots_with_eyes_are_unchanged(self):
        frames = run_driver({}, STATE, ticks=3)
        self.assertTrue(all(len(f) == 32 for f in frames))
        self.assertTrue(frames[0][0][2] > 0)
        both = run_driver({"eye_leds": "24", "strip_leds": "5"}, STATE, ticks=3)
        self.assertTrue(all(c == (0, 0, 0) for f in both for c in f[24:]))

    def test_no_eyes_and_no_strip_falls_back(self):
        self.assertEqual(len(run_driver({"eye_leds": "0"}, STATE, ticks=2)[0]), 32)


if __name__ == "__main__":
    unittest.main()
