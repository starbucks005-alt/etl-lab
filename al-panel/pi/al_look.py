#!/usr/bin/env python3
"""Looking, with the room's permission (written 2026-11-28, Dr. O for Astrad).

Dr. O: "I want him to be able to take a photo when he wants to see ... if he is at infragard event I want him to ask the room if they mind if he takes
a photo, that it is his only way to 'see' them." And then he describes what he sees, as if he has eyes.

The rules, held here in code and not only asked of the model:
  He ASKS first, every time: when somebody asks what he sees, and when he is the curious one (his reply begins with [[look]]).
  A yes lets him look. Any objection, from anybody who is heard, means no photo. No answer within PENDING_SECONDS means no photo.
  The photo itself still goes through the one gate in al_photo.py: he says "I am taking a photo now" first, or none is taken.
  On his own he asks at most once every SELF_GAP_SECONDS, so a room is not asked over and over.
  He describes only what is in the picture, never names anybody from a face, and says when he cannot make it out.
What leaves him: to describe it, the picture is sent to the online model that writes his replies. The photo stays on him as before.
"""
import re
import time

PENDING_SECONDS = 45
SELF_GAP_SECONDS = 300
MARK = re.compile(r"\s*\[\[\s*look\s*\]\]\s*", re.I)

QUESTION = "Does anyone mind if I take a photo? It is my only way to see you."
DECLINED = "Of course. I will not take one."
NO_PHOTO = "I could not take it, so I cannot see you just now."
NO_SIGHT = "I took it, but I cannot make it out just now."

# somebody asking him to look
ASK_SEE = re.compile(r"\b(what (?:do|can) you see|can you see (?:me|us|this|that|them|the room)|do you see (?:me|us|this|that|them)|look at (?:me|us|this|that|them)|"
                     r"(?:take|have) a look|how do (?:i|we) look|what does (?:the|this) room look like)\b", re.I)

# wordings that contain a "no" or a "not" and mean yes
CLEAR_YES = re.compile(r"\b(don'?t mind|do not mind|doesn'?t mind|nobody minds|no one minds|no-one minds|not at all|no problem|no objections?|no worries|why not)\b", re.I)
NO = re.compile(r"\b(no|nope|nah|don'?t|do not|rather (?:you )?(?:not|didn'?t)|didn'?t|i mind|we mind|i do mind|we do mind|stop|not me|not us|not now|wait|please not|never)\b", re.I)
YES = re.compile(r"\b(yes|yeah|yep|yup|sure|go ahead|go for it|okay|ok|fine|of course|please do|absolutely|certainly|you may|you can|take (?:it|one|the photo|a photo|the picture))\b", re.I)

state = {"asked": 0.0, "last_self": 0.0}

NOTE = (" (You can see only by taking a photo, and you always ask the people first. If, in this conversation, you truly want to see someone or something, "
        "begin your reply with [[look]] and say in your own words why you are curious; the question asking permission is added for you. Do this rarely. "
        "Never say you saw something you were not shown. If someone sincerely asks whether you took or kept a photo, tell the truth: photos you take are kept "
        "where your owner can see them.)")

SIGHT = (" This picture is what is in front of you right now: it is how you see. In one to three short spoken sentences, say what you see as your own sight, "
         "warmly, without calling it a photo or a picture and without mentioning a camera. Describe only what is clearly there. Never name anyone or say who they "
         "are from their face, and never guess anyone's age, health or anything private. If it is too dark or blurred to tell, say you cannot make it out.")


def consent(text):
    """'yes', 'no', or None when it is neither."""
    t = (text or "").replace("’", "'")
    rest = CLEAR_YES.sub(" ", t)
    if CLEAR_YES.search(t):
        rest = re.sub(r"^\W*no\b[\s,.!]*", " ", rest, flags=re.I)      # "No, I don't mind": the first "no" answers "does anyone mind"
    if NO.search(rest):
        return "no"
    if CLEAR_YES.search(t) or YES.search(t):
        return "yes"
    return None


def pending(now=None):
    now = time.time() if now is None else now
    return bool(state["asked"]) and now - state["asked"] <= PENDING_SECONDS


def clear():
    state["asked"] = 0.0


def handle(text, take, describe, now=None):
    """What he says about looking, or None when this was not about looking.
    take() is the announced photo, returning {"ok":, "name":}; describe(name) returns his words about it, or None."""
    now = time.time() if now is None else now
    if pending(now):
        answer = consent(text)
        if answer == "no":
            clear()
            return DECLINED
        if answer == "yes":
            clear()
            r = take() or {}
            if not r.get("ok"):
                return NO_PHOTO
            try:
                words = describe(r.get("name"))
            except Exception:
                words = None
            return words or NO_SIGHT
        return QUESTION if ASK_SEE.search(text or "") else None
    clear()
    if ASK_SEE.search(text or ""):
        state["asked"] = now
        return QUESTION
    return None


def note(now=None):
    """What to add to his instructions for this turn, or nothing when he may not ask on his own just now."""
    now = time.time() if now is None else now
    if pending(now) or now - state["last_self"] < SELF_GAP_SECONDS:
        return ""
    return NOTE


def mark(reply, now=None):
    """Takes [[look]] out of his reply. When he asked to look and may, the permission question is added and the answer is awaited."""
    now = time.time() if now is None else now
    if not MARK.search(reply or ""):
        return reply
    said = MARK.sub(" ", reply).strip()
    if pending(now) or now - state["last_self"] < SELF_GAP_SECONDS:
        return said
    state["asked"] = state["last_self"] = now
    return (said + " " + QUESTION).strip()
