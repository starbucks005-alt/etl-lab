"""The fireside chat, on the robot's side. 2026-10-29, Dr. O: "a way to control the room when I have alice the robot, Astra Lite (Elle), and the
Holopod (Lumvivo) all talking ... stops them from overlapping conversation."

The director is on the website (netlify/functions/fireside.js) and the host runs it from good-company/fireside.html. This asks the director
what to do: every 20 seconds between chats, every second during one. While a chat is on she does nothing by herself (the server treats it like
quiet: no listening, no hello, no reminders). When the director gives her the turn it hands her the words to answer; she thinks, checks that the
turn is still hers, speaks, and says she has finished. If the host presses Stop, or the director moves on, she is cut off.

A file called no_fireside beside the server switches all of this off. fireside.json beside it can set {"seat": "alice", "name": "ALICE"}.
Tested here with stand-ins for the website, her thinking and her voice. NOT TRIED on the robots."""
import json
import os
import re
import threading
import time

URL = "https://emerging-tech-lab.com/.netlify/functions/fireside"
ROOM = "etl-fireside"
PASS = re.compile(r"^\W*pass\b", re.I)    # 2026-11-30, Dr. O: offered the floor to add something, "PASS" means nothing to add, and it is not spoken


class Fireside:
    def __init__(self, seat, name, post, think, speak, cut, on_change=None, here=".", log=print, hear=None, busy=None):
        """post(url, body) -> dict or None. think(ask) -> words. speak(words) returns when she has finished. cut() stops her voice now.
        busy() -> True while she is set to quiet, crowd or a meeting, so the living room does not start (2026-12-17)."""
        self.seat, self.name = seat, name
        self.post, self.think, self.speak, self.cut = post, think, speak, cut
        self.on_change = on_change or (lambda on: None)
        self.here, self.log = here, log
        self.on = False
        self.stop = 0               # the director's stop count, as last seen
        self.turn = None            # {"id", "stop"} while she has a turn
        self.seen = set()
        self.lock = threading.Lock()
        self.hear = hear            # hear(seconds, started, abort) -> what a visitor said, or ""
        self.ear = None             # {"id", "cancel"} while she is listening between turns
        self.heard_ids = set()
        self.busy = busy

    def call(self, action, **kw):
        body = dict(action=action, room=ROOM, seat=self.seat, name=self.name, **kw)
        try:
            return self.post(URL, body)
        except Exception as e:
            self.log("FIRESIDE could not reach the director (%s)" % str(e)[:80])
            return None

    def off(self):
        return os.path.exists(os.path.join(self.here, "no_fireside"))

    def living(self):
        """2026-12-17, Dr. O: Astra and Ted talk with each other by themselves when both are on (the living room, in the director). She says she is
        free for it unless a no_living_room file is beside the server or she is set to quiet, crowd or a meeting."""
        if os.path.exists(os.path.join(self.here, "no_living_room")):
            return False
        try:
            return not (self.busy and self.busy())
        except Exception:
            return False

    def once(self):
        """One question to the director. Returns how many seconds to wait before the next."""
        if self.off():
            if self.on:
                self._set_on(False)
            return 20
        v = self.call("poll", ears=True, passes=True, living=self.living()) if self.hear else self.call("poll", passes=True, living=self.living())
        if not v or "on" not in v:
            return 5 if self.on else 20
        if bool(v["on"]) != self.on:
            self._set_on(bool(v["on"]))
        self.stop = int(v.get("stop") or 0)
        cue = v.get("cue")
        with self.lock:
            t = self.turn
            if t and (self.stop > t["stop"] or not v["on"] or not cue or cue.get("id") != t["id"]):
                self.log("FIRESIDE cut off: the host stopped her or the floor moved on")
                t["cancel"] = True
                self.turn = None
                try:
                    self.cut()
                except Exception:
                    pass
            if v["on"] and cue and cue.get("id") and cue["id"] not in self.seen and not self.turn:
                self.seen.add(cue["id"])
                self.turn = {"id": cue["id"], "stop": self.stop, "cancel": False}
                threading.Thread(target=self._take_turn, args=(self.turn, cue.get("ask") or ""), daemon=True).start()
        self._ears(v)
        return max(1, int(v.get("every") or (1 if self.on else 20)))

    def _ears(self, v):
        """The pause between turns in which a visitor can ask out loud (2026-11-28). She listens only when the director asks her to."""
        w = v.get("listen") if v.get("on") else None
        with self.lock:
            e = self.ear
            if e and (not w or w.get("id") != e["id"]):
                e["cancel"] = True
            if not (w and w.get("id") and self.hear) or w["id"] in self.heard_ids or self.turn or (e and not e["cancel"]):
                return
            self.heard_ids.add(w["id"])
            self.ear = {"id": w["id"], "cancel": False}
            seconds = max(3.0, float(w.get("ms") or 0) / 1000.0 - 1.0)
            threading.Thread(target=self._listen, args=(self.ear, seconds), daemon=True).start()

    def _listen(self, e, seconds):
        words = ""

        def started():
            threading.Thread(target=self.call, args=("hearing",), kwargs={"window": e["id"]}, daemon=True).start()
        try:
            words = (self.hear(seconds, started, lambda: e["cancel"]) or "").strip()
        except Exception as ex:
            self.log("FIRESIDE listening problem: %s" % ex)
        if not e["cancel"]:
            self.call("heard", window=e["id"], said=words)
        with self.lock:
            if self.ear is e:
                self.ear = None

    def _set_on(self, on):
        self.on = on
        self.log("FIRESIDE %s" % ("started: she waits for her turn and does nothing by herself" if on else "ended: back to normal"))
        try:
            self.on_change(on)
        except Exception as e:
            self.log("FIRESIDE change problem: %s" % e)

    def _still_mine(self, t):
        if t["cancel"]:
            return False
        v = self.call("poll")
        if v is None:
            return True             # the website did not answer this once; the turn was hers a moment ago
        return bool(v.get("on")) and (v.get("cue") or {}).get("id") == t["id"] and int(v.get("stop") or 0) <= t["stop"]

    def _take_turn(self, t, ask):
        said = ""
        try:
            self.log("FIRESIDE her turn")
            said = (self.think(ask) or "").strip()
            if PASS.match(said):
                said = ""
            if not said or not self._still_mine(t):
                if not said:
                    self.call("done", cue=t["id"], said="")
                return
            self.call("speaking", cue=t["id"])
            self.speak(said)
            if not t["cancel"]:
                self.call("done", cue=t["id"], said=said)
        except Exception as e:
            self.log("FIRESIDE turn problem: %s" % e)
            if not t["cancel"]:
                self.call("done", cue=t["id"], said="")
        finally:
            with self.lock:
                if self.turn is t:
                    self.turn = None

    def run(self):
        while True:
            try:
                wait = self.once()
            except Exception as e:
                self.log("FIRESIDE problem: %s" % e)
                wait = 5
            time.sleep(wait)


# 2026-11-19, Dr. O: "add all the bots to it". Each robot joins under its own seat and name, from its robot.txt id. They match the director's
# SEAT_DEFAULTS in netlify/functions/_fireside-core.js. Before this every robot that was not ALICE joined as Elle.
ROBOT_SEATS = {
    "alice": ("alice", "ALICE"), "astra-lite": ("elle", "Elle"), "astra": ("astra", "Astra"), "astrad": ("astrad", "Ted"),
    "astro": ("astro", "Astro"), "astri": ("astri", "Astri"), "guardian-f": ("guardianf", "Guardian F"), "guardian-m": ("guardianm", "Guardian M"),
    "reggie": ("reggie", "Reggie"), "biscuit": ("biscuit", "Biscuit"), "mochi": ("mochi", "Mochi"),
}


def seat_for(here, is_alice, robot_id=None):
    """The seat and name this robot joins under: from its robot id, else ALICE's Pi is "alice" and any other is "elle", as before.
    fireside.json beside the server can still say otherwise."""
    if robot_id in ROBOT_SEATS:
        seat, name = ROBOT_SEATS[robot_id]
    else:
        seat, name = ("alice", "ALICE") if is_alice else ("elle", "Elle")
    try:
        d = json.load(open(os.path.join(here, "fireside.json")))
        seat = str(d.get("seat") or seat)[:20]
        name = str(d.get("name") or name)[:30]
    except (OSError, ValueError):
        pass
    return seat, name
