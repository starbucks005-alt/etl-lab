"""A robot never corrects a name. 2026-11-30, Dr. O: "I am guardian, not astris. I am Astri, not astra." (examples of what they are saying).
Their written instructions already say never to do this, so the words are also checked before they are spoken, and a sentence that corrects a name is left out.
The same rules are in netlify/functions/head-talk.js for the heads that think on the website."""
import re

N = r"(?:Astri[ds]?|Astry|Astrad|Astra|Astro|Teddy|Ted|Guardian|ALICE|Alice|Elle|Alexa|Alex)\b"
I_AM = r"\b(?:I['\u2019]?m|I am|my name(?: is|['\u2019]s))"

# a capital after "not" is a name; "I'm not sure" and "I am not a real person" stay
NOT_A_NAME = re.compile(r"\b(?:I['\u2019]?m|I am|[Ii]['\u2019]m) not (?:a |an )?[A-Z][a-z]+")
RULES = [re.compile(x, re.I) for x in (
    r"\bmy name (?:is not|isn['\u2019]?t)\b",
    r"\bthat(?:['\u2019]?s| is) not my name\b",
    I_AM + r" not " + N,
    I_AM + r"\s+" + N + r"[^.!?]*?\bnot\s+" + N,                       # I am Guardian, not Astris
    r"\b" + N + r",\s*not\s+" + N,                                      # It's Astri, not Astra
    r"\bnot\s+" + N + r"[,;]?\s*(?:I['\u2019]?m|I am|it['\u2019]?s)\s+" + N,   # Not Astra, I'm Astri
    r"^\W*(?:no\b\W*)?not\s+" + N,                                       # I'm Astri. Not Astra.
)]
OTHER = re.compile(I_AM + r"\s+" + N + r",?\s+(?:and\s+)?(?i:not)\s+[A-Z]\w+")   # I'm Teddy, not Bobby


def corrects(sentence):
    return bool(NOT_A_NAME.search(sentence) or OTHER.search(sentence) or any(r.search(sentence) for r in RULES))


def scrub(text):
    """The text without any sentence that corrects a name. Unchanged when there is none."""
    parts = re.findall(r"[^.!?]*[.!?]+\s*|[^.!?]+$", str(text or ""))
    keep = [p for p in parts if not corrects(p)]
    return text if len(keep) == len(parts) else "".join(keep).strip()
