#!/usr/bin/env python3
"""Alert tiers for the Guardian (written 2026-11-25, Dr. O: "Pulse or Strobe", silent if noise could put someone in danger).

Three tiers, each with its own look on the panel and on the red mouth strip:
  1 NOTICE   a line on the panel. No light, no sound. Things worth knowing.
  2 WATCH    the panel banner, plus the mouth strip breathes slowly (a pulse). An unknown device, a changed item, a child not home.
  3 URGENT   the panel banner in red, plus the mouth strip flashes. Never more than 2 flashes a second.
             Only raised on purpose: by the owner from the panel, or by a source that is certain (a leak or a high CO2 reading).
Voice is off by default. A loud robot can put people in danger, so she shows the alert and stays quiet unless the owner ticks "Speak alerts aloud".
Alerts stay on the panel until the owner clears them. The pulse stops by itself after PULSE_MINUTES so a missed alert does not blink forever;
the banner stays. A flash never stops by itself.
Every raise and every clear goes in a hash chained log (al_chain), so the owner has a record that holds up.
The strip service (al_eyes.py) reads /tmp/al_alert.json, which this file writes: {"tier": 0 to 3}.
"""
import json
import math
import os
import re
import threading
import time

try:
    import al_chain
except ImportError:                       # the log is a nicety, the alert is not
    al_chain = None

HERE = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(HERE, "alerts.json")
LOG_FILE = os.path.join(HERE, "alerts_log.jsonl")
LIGHT_FILE = "/tmp/al_alert.json"
PULSE_MINUTES = 15
MAX_FLASHES_PER_SECOND = 2
TIERS = {1: "notice", 2: "watch", 3: "urgent"}
_lock = threading.Lock()


def _load(path=None):
    try:
        with open(path or STATE_FILE, encoding="utf-8") as f:
            d = json.load(f)
        d.setdefault("speak", False)
        d["active"] = [a for a in d.get("active", []) if isinstance(a, dict) and a.get("tier") in TIERS]
        return d
    except (OSError, ValueError):
        return {"speak": False, "active": []}


def _save(d, path=None):
    p = path or STATE_FILE
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f)
    os.replace(tmp, p)


def _log(event, data, log=None):
    if al_chain:
        try:
            al_chain.append(log or LOG_FILE, event, data)
        except OSError:
            pass


def light_tier(d=None, now=None):
    """The tier the strip should show right now: 3 for any urgent, 2 for a watch still inside its pulse time, else 0."""
    d = d or _load()
    now = time.time() if now is None else now
    tier = 0
    for a in d["active"]:
        if a["tier"] == 3:
            return 3
        if a["tier"] == 2 and now - a["t"] <= PULSE_MINUTES * 60:
            tier = 2
    return tier


def write_light(d=None, now=None, light_file=None):
    """Tells the strip service. A pulse also carries the time it ends ("until"), because nothing writes this file again when the time is up
    (2026-11-29: her mouth was still pulsing for an alert from the day before). Quiet failure: no /tmp on a test machine is not an alert problem."""
    d = d or _load()
    now = time.time() if now is None else now
    out = {"tier": light_tier(d, now)}
    if out["tier"] == 2:
        out["until"] = max(a["t"] for a in d["active"] if a["tier"] == 2) + PULSE_MINUTES * 60
    try:
        with open(light_file or LIGHT_FILE, "w") as f:
            json.dump(out, f)
    except OSError:
        pass


def raise_alert(source, text, tier=2, speak=None, path=None, log=None, now=None, light_file=None):
    """Adds an alert, or refreshes the same one from the same source. speak(text) is only called when the owner switched voice on."""
    if tier not in TIERS:
        raise ValueError("tier must be 1, 2 or 3")
    now = time.time() if now is None else now
    text = str(text)[:200]
    source = str(source)[:40]
    with _lock:
        d = _load(path)
        for a in d["active"]:
            if a["source"] == source and a["text"] == text:
                a["tier"] = max(a["tier"], tier)
                a["t"] = now
                a["n"] = a.get("n", 1) + 1
                break
        else:
            a = {"id": "%d-%d" % (int(now * 1000), len(d["active"])), "source": source, "text": text, "tier": tier, "t": now, "n": 1}
            d["active"].append(a)
            d["active"] = d["active"][-30:]
        _save(d, path)
    _log("raise", {"source": source, "text": text, "tier": tier}, log)
    write_light(d, now, light_file)
    if speak and d.get("speak"):
        try:
            speak(text)
        except Exception:
            pass
    return a


def clear(alert_id=None, who="owner", path=None, log=None, now=None, light_file=None):
    """Clears one alert, or all of them when alert_id is None. Returns how many were cleared."""
    with _lock:
        d = _load(path)
        keep = [a for a in d["active"] if alert_id is not None and a["id"] != alert_id]
        gone = len(d["active"]) - len(keep)
        d["active"] = keep
        _save(d, path)
    if gone:
        _log("clear", {"id": alert_id or "all", "count": gone, "by": who}, log)
    write_light(d, now, light_file)
    return gone


def set_speak(on, path=None, log=None):
    with _lock:
        d = _load(path)
        d["speak"] = bool(on)
        _save(d, path)
    _log("speak_on" if on else "speak_off", {}, log)
    return bool(on)


def view(path=None, log=None, now=None):
    d = _load(path)
    now = time.time() if now is None else now
    act = sorted(d["active"], key=lambda a: (-a["tier"], -a["t"]))
    return {"speak": d["speak"], "tier": max([a["tier"] for a in act] or [0]), "light": light_tier(d, now),
            "active": [dict(a, name=TIERS[a["tier"]], age=int(now - a["t"])) for a in act],
            "log": al_chain.recent(log or LOG_FILE, 20) if al_chain else []}


# ---------- asking her about it ----------
# 2026-11-29, Dr. O: "when guardian has an alert ... she should know and be able to tell me what it is". Asked "Guardian, what's your alert?" with three on
# her panel, she said she had none: the question reached the model, which cannot see them. Now it is answered here, from the list itself.
ASK_RE = re.compile(
    r"\b(?:what(?:'s| is| are)?|any|read|tell me|list|show|do (?:you|we) have|have you (?:got )?|check)\b[^.?!]{0,30}?\balerts?\b"
    r"|\balerts? (?:do|did) you\b"
    r"|\bwhy (?:are you|is your mouth|is she) (?:pulsing|flashing|blinking|alerting|breathing)\b"
    r"|\bwhat(?:'s| is) (?:wrong|the matter|the problem|going on with your mouth)\b", re.I)
NOT_MINE = re.compile(r"\b(?:weather|infra ?gard|cisa|ics|scada|industrial|amber|news)\b", re.I)      # other alerts, answered elsewhere
QUIET_ROOM_FILES = (os.path.join(HERE, "welcome.json"), os.path.join(HERE, "meeting.json"))


def wants(text):
    t = text or ""
    return bool(ASK_RE.search(t)) and not NOT_MINE.search(t)


def _company(files=None, now=None):
    """True in crowd or meeting mode, when details about the owner's network are not said out loud."""
    welcome, meeting = files or QUIET_ROOM_FILES
    for path, test in ((welcome, lambda d: bool(d.get("crowd"))),
                       (meeting, lambda d: float(d.get("until", 0)) > (time.time() if now is None else now))):
        try:
            with open(path, encoding="utf-8") as f:
                if test(json.load(f)):
                    return True
        except (OSError, ValueError, TypeError, AttributeError):
            pass
    return False


def _ago(seconds):
    m = int(seconds // 60)
    if m < 2:
        return "just now"
    for size, word, top in ((1, "minute", 60), (60, "hour", 48 * 60), (24 * 60, "day", None)):
        if top is None or m < top:
            n = m // size
            return "%d %s%s ago" % (n, word, "" if n == 1 else "s")


def _spoken_text(text, company):
    """An address is too long to hear: only its last number is said, and nothing of it in company."""
    ip = r"(?:\d{1,3}\.){3}(\d{1,3})"
    if company:
        return re.sub(r":?\s*" + ip, "", text).strip().rstrip(".")
    return re.sub(r":?\s*" + ip, r", address ending \1", text).strip().rstrip(".")


def say(path=None, now=None, files=None):
    """(spoken, shown) for her own alerts: most serious first, then newest. Clearing stays on the panel."""
    d = _load(path)
    now = time.time() if now is None else now
    act = sorted(d["active"], key=lambda a: (-a["tier"], -a["t"]))
    if not act:
        return "I have no alerts.", "I have no alerts."
    company = _company(files, now)
    top = act[0]["tier"]
    same = sum(1 for a in act if a["tier"] == top)
    if len(act) == 1:
        spoken = "I have one %s alert." % TIERS[top]
    elif same == len(act):
        spoken = "I have %d %s alerts." % (len(act), TIERS[top])
    else:
        spoken = "I have %d alerts, the most serious %s." % (len(act), TIERS[top])
    for i, a in enumerate(act[:2]):
        when = _ago(now - a["t"])
        lead = (when[0].upper() + when[1:]) if len(act) == 1 else ("First, " if i == 0 else "Then, ") + when
        spoken += " %s: %s." % (lead, _spoken_text(a["text"], company))
    if len(act) > 2:
        spoken += " And %d more on my panel." % (len(act) - 2)
    else:
        spoken += " It is on my panel." if len(act) == 1 else " They are on my panel."
    shown = "\n".join("- %s, %s, %s: %s" % (TIERS[a["tier"]].title(), a["source"], _ago(now - a["t"]), a["text"]) for a in act)
    return spoken, spoken + "\n\n" + shown + "\n\nClear them on the panel when you have looked."


def alert_frame(n, t, tier):
    """Brightness 0 to 1 for each light of the mouth strip. Tier 2 breathes (about 3 seconds a breath), tier 3 flashes MAX_FLASHES_PER_SECOND times
    a second. Anything else is dark, and the caller lets the speaking sweep show instead."""
    if n <= 0 or tier not in (2, 3):
        return [0.0] * max(0, n)
    if tier == 3:
        on = (t * MAX_FLASHES_PER_SECOND * 2) % 2.0 < 1.0
        return [1.0 if on else 0.0] * n
    wave = (1 - math.cos(2 * math.pi * t / 3.0)) / 2
    return [0.12 + 0.88 * wave] * n
