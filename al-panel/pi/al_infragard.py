#!/usr/bin/env python3
"""The Guardian's reference on InfraGard (written 2026-11-29, Dr. O: "I would like her to know all about Infragard, membership, the 16 critical
infrastructure sectors, why they are important, the national board").

Sources, all read 2026-11-29:
  INMA 2025 Annual Report (infragardnational.org): mission, history, chapters, programs, the 2025-2026 board
  InfraGard fact sheet, FBI Office of Private Sector (infragardnational.org, posted 2025-11): benefits, membership requirements, structure
  infragardnational.org/about-us/our-team: the officers, which agree with the annual report
  cisa.gov critical infrastructure sectors page: why the sectors matter
No counts of members or chapters are kept, because they go out of date. Cost and processing time are not in these sources, so she does not carry them.
The 16 sectors one by one are in al_sectors.py.

What the owner is to InfraGard is the owner's own fact, so it is not written here: a file called infragard_role.json next to this one holds it, as
{"name": "...", "title": "...", "chapter": "..."}. No file, and she claims nothing about her owner.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROLE_FILE = os.path.join(HERE, "infragard_role.json")
SOURCE = "InfraGard National Members Alliance 2025 annual report, the InfraGard fact sheet and cisa.gov, read 2026-11-29"
BOARD_YEAR = "2025 to 2026"
OFFICERS = [("Chairman", "Douglas Farber", "InfraGard New York City Metro"), ("President", "Tom Markert", "InfraGard South Florida"),
            ("Vice President", "Daniel Honore", "InfraGard Wisconsin"), ("Treasurer", "Chris Flacker", "InfraGard Los Angeles"),
            ("Secretary", "Dr. Terry Oroszi", "InfraGard Central Ohio")]
COUNCILS = ["Artificial Intelligence", "Blockchain", "CISO", "Countering Human Trafficking and Forced Labor", "Electronic Security Industry",
            "Insider Threat Mitigation", "Legal Industry", "Quantum Technologies and Cyber Security"]

ANSWERS = {
    "what": "InfraGard is a partnership between the FBI and individuals in the private sector to protect United States critical infrastructure and the "
            "American people. It does that through education, networking and sharing information about threats and risks.",
    "mission": "The InfraGard mission is to strengthen the nation's ability to address and mitigate threats to critical infrastructure, through "
               "collaboration, education and information sharing between the private sector and government.",
    "history": "InfraGard was established in 1996. The InfraGard National Members Alliance, the private sector side of the program, was established in 2003.",
    "structure": "The program is managed by a partnership between the FBI's Office of Private Sector and the InfraGard National Members Alliance, "
                 "an independent nonprofit. Local InfraGard Members Alliances are nonprofits too, each with its own board, working with the FBI field office in its region.",
    "chapters": "Local chapters are called InfraGard Members Alliances. Each one is a nonprofit with its own board, works with the FBI field office in its "
                "region, and holds meetings and training. After being accepted, a member can join the local one.",
    "membership": "To join, you must be a United States citizen, at least 18, and employed or formerly employed in a critical infrastructure sector. "
                  "You complete the application, agree to the information sharing policy, the privacy act statement, the hold harmless agreement and the "
                  "code of conduct, and consent to a security risk assessment by the FBI. Students may apply if they meet the same requirements. Apply at infragard.fbi.gov.",
    "vetting": "Applicants consent to a security risk assessment conducted by the FBI. It includes local, state and federal criminal history and other security related database checks.",
    "cost": "I do not carry the cost of membership. Check infragard.fbi.gov.",
    "wait": "I do not carry how long an application takes. Check infragard.fbi.gov.",
    "benefits": "Members get FBI and other government threat advisories and intelligence bulletins, a members only web portal, training and briefings, "
                "direct contact with their local FBI field office, events, and access to experts in each critical infrastructure sector.",
    "programs": "National programs include the National Education Program, the National Sector Security and Resilience Program covering all 16 critical "
                "infrastructure sectors, and the National Cross-Sector Council Program. A national committee also helps members send the FBI useful tips.",
    "councils": "The 2025 annual report lists cross-sector councils for " + ", ".join(COUNCILS[:-1]) + ", and " + COUNCILS[-1] + ".",
    "sectors_matter": "CISA calls these 16 sectors vital because if their assets, systems or networks were disabled or destroyed, it would have a debilitating "
                      "effect on security, national economic security, or national public health or safety. They also depend on each other, so trouble in one can spread to others.",
}

IG = re.compile(r"\b(infra[ -]?gu?ard|inma)\b", re.I)
QUESTION = re.compile(r"\?|^\W*(?:guardian\b\W*)?(?:what|how|who|when|where|why|can|could|does|do|is|are|tell me|explain)\b", re.I)
MATTER = re.compile(r"(?=.*\b(?:why|matters?|important|importance|vital)\b)(?=.*\b(?:critical infrastructure|infrastructure sectors|(?:the|these|sixteen|16) sectors)\b)"
                    r"|\b(?:what(?: is|'s)|define)\s+(?:a |the )?critical infrastructure\b(?!\s+sectors?)", re.I)
TOPICS = [  # first match wins; each is only looked at for a sentence about InfraGard or one that names membership
    ("cost", r"\b(cost|price|fee|dues|pay|free)\b"),
    ("wait", r"\bhow long (does|will|is).{0,30}\b(take|application|approval|vetting)\b"),
    ("vetting", r"\b(vett\w*|background check|risk assessment|screen\w*)\b"),
    ("benefits", r"\b(benefits?|why (should|would) (i|we|someone|anyone) join|what do members get)\b"),
    ("membership", r"\b(join\w*|member(ship)? requirements?|membership|become a member|apply|application|eligib\w*|qualif\w*|who can)\b"),
    ("councils", r"\b(councils?|cross[ -]sector)\b"),
    ("programs", r"\b(programs?|committees?|training|webinars?)\b"),
    ("history", r"\b(history|founded|established|started?|begin|began|how old)\b"),
    ("chapters", r"\b(chapters?|local|members alliances?|ima)\b"),
    ("mission", r"\b(mission|purpose|goal)\b"),
    ("structure", r"\b(fbi|structure|organi[sz]ed|partnership|who runs|manages?d?|office of (the )?private sector|national members alliance|inma)\b"),
]
BOARD = re.compile(r"\b(board|officers?|chair(man|person)?|president|secretary|treasurer|vice president|leadership|leads)\b", re.I)
OWNER_ASK = re.compile(r"\b(dr\.? ?(o|oroszi)|oroszi|your (owner|builder)|(my|her|his|their) (role|position))\b", re.I)


def _role(path=None):
    try:
        with open(path or ROLE_FILE, encoding="utf-8") as f:
            d = json.load(f)
        return d if d.get("name") and d.get("title") else None
    except (OSError, ValueError, AttributeError):
        return None


def _owner_line(role):
    return "%s is %s on the InfraGard national board%s." % (role["name"], role["title"], (", from " + role["chapter"]) if role.get("chapter") else "")


def _board(text, role):
    low = text.lower()
    for office, name, chapter in sorted(OFFICERS, key=lambda o: -len(o[0])):       # "vice president" before "president"
        key = "chair" if office == "Chairman" else office.lower()
        if re.search(r"\b" + key, low):
            return "For %s, the %s of the InfraGard national board is %s, of %s." % (BOARD_YEAR, office, name, chapter)
    s = "The InfraGard national board officers for %s are %s." % (BOARD_YEAR, "; ".join("%s %s" % (o, n) for o, n, _ in OFFICERS))
    return s + ((" " + _owner_line(role)) if role else "")


def reply(text, role_path=None):
    """(spoken, shown) for a question about InfraGard or why the sectors matter, else None."""
    t = text or ""
    role = _role(role_path)
    about = bool(IG.search(t))
    m = None
    if role and OWNER_ASK.search(t) and (about or BOARD.search(t)):
        m = _owner_line(role)
    elif BOARD.search(t) and (about or re.search(r"\bnational board\b", t, re.I)):
        m = _board(t, role)
    elif about or re.search(r"\b(become a member|membership requirements?)\b", t, re.I):
        for key, rx in TOPICS:
            if re.search(rx, t, re.I):
                m = ANSWERS[key]
                break
        if not m and re.search(r"\b(what(?:'s| is)?|tell me|explain|about|describe)\b", t, re.I):
            m = ANSWERS["what"]
        if not m and QUESTION.search(t):
            m = "I don't know that one about InfraGard."
    elif MATTER.search(t):
        m = ANSWERS["sectors_matter"]
    if not m:
        return None
    return m, m + "\n\nSource: " + SOURCE
