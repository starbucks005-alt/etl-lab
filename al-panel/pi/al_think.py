#!/usr/bin/env python3
"""Think first: was that meant for me? (written 2026-11-29, Dr. O: "can you make it so the robots 'think' before responding. For example when I talk to
david about 3D printing and GF obviously cannot 3D print, so the conversation was not meant for her, yet she responded.")

Only words heard WITHOUT the robot's name come here. Her name always gets an answer. A small model is asked for one word, yes or no.
Unsure means no. If the question cannot be asked at all (no network, no key), she also stays quiet and the log says why; her name still works.

A robot does this only when a file called think_first sits next to this one. Without it, nothing changes.
Each question costs a small model charge, so it is not asked for a stop or quiet request, which always goes through.
"""
import os
import re

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
SWITCH = os.path.join(HERE, "think_first")
MODELS = ["claude-haiku-5-5", "claude-sonnet-5"]      # the small one first: one word, asked often. The second only if the first is refused.
TIMEOUT = 6
ALWAYS = re.compile(r"\b(quiet|hush|shush|be silent|stop talking|stop listening|nap|go to sleep|wake up)\b", re.I)

SYSTEM = ("A robot with a microphone overheard some words that did not contain its name. Decide whether they were said TO the robot. The robot talks: it answers "
          "questions and gives information. It cannot print, build, repair, carry or do any other work with its hands. "
          "Answer YES only for a question or request plainly put to the robot, or a direct reply to what the robot just said. "
          "Answer NO for people talking to each other, work they are doing together, talk ABOUT the robot (calling it he, she or it), fragments, background "
          "speech, and anything you are unsure of. Reply with exactly one word: YES or NO.")


def on(switch=None):
    return os.path.exists(switch or SWITCH)


ASKING = re.compile(r"\?\s*$|^\W*(?:what|how|who|why|when|where|which|are|is|can|could|do|does|should|tell me|give me|list|brief me)\b", re.I)


def her_subject(text):
    """A question one of her own written references answers. Those are answered without asking the model (2026-11-29: the small model judged
    "How do I join InfraGard" and "any hazards today" as not meant for her). A robot without those files simply has no subjects of its own."""
    if not ASKING.search(text or ""):
        return False
    for module, test in (("al_briefing", lambda m: m.wants(text) or m.wants_alerts(text) or m.wants_hazards(text)), ("al_cyber", lambda m: m.pick(text)),
                         ("al_infragard", lambda m: m.reply(text)), ("al_sectors", lambda m: m.sector_reply(text))):
        try:
            if test(__import__(module)):
                return True
        except Exception:
            pass
    return False


def _ask(question, key, workspace, post):
    headers = {"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"}
    if workspace:
        headers["anthropic-workspace-id"] = workspace
    last = None
    for model in MODELS:
        r = post("https://api.anthropic.com/v1/messages", headers=headers, timeout=TIMEOUT,
                 json={"model": model, "max_tokens": 5, "system": SYSTEM, "messages": [{"role": "user", "content": question}]})
        if r.status_code == 200:
            return "".join(b.get("text", "") for b in r.json().get("content", []) if b.get("type") == "text").strip()
        last = r.status_code
        if r.status_code not in (400, 403, 404):          # only a refused model is worth asking the other one about
            break
    raise RuntimeError("the service said %s" % last)


def should_answer(text, recent, name, get_key, workspace="", post=None, switch=None, log=print):
    """True when she should answer words that did not have her name in them. recent is her last exchange if it was a moment ago, else ""."""
    if not on(switch) or ALWAYS.search(text or ""):
        return True
    if her_subject(text):
        log("THINK one of my own subjects: %s" % (text or "")[:60])
        return True
    question = "The robot's name: %s\n%s\nOverheard: \"%s\"" % (
        name or "the robot", ("A moment ago: " + recent[:400]) if recent else "The robot has not spoken lately.", (text or "")[:300])
    try:
        said = _ask(question, get_key(), workspace, post or requests.post)
    except Exception as e:
        log("THINK could not ask, so staying quiet: %s" % str(e)[:100])
        return False
    yes = said.upper().startswith("YES")
    log("THINK %s: %s" % ("meant for me" if yes else "not for me", (text or "")[:60]))
    return yes
