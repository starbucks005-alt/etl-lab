#!/usr/bin/env python3
"""The Guardian's cyber security basics (written 2026-11-29, Dr. O: "Yes, add basics").

Sources, all read 2026-11-29, each answer naming its own:
  CISA Secure Our World pages (phishing, strong passwords, multifactor sign in, updates). CISA marks those pages as archived content.
  CISA #StopRansomware guide and "I've Been Hit by Ransomware" checklist
  FBI Internet Crime Complaint Center, ic3.gov: business email compromise, reporting, and ransom payment
What these pages did not give (a definition of spoofing, FBI field office numbers) is not here. She does not fill it in.
"""
import re

CISA_PHISH = "cisa.gov Secure Our World, recognize and report phishing"
CISA_RANSOM = "CISA StopRansomware guide and checklist"
IC3 = "FBI Internet Crime Complaint Center, ic3.gov"

ANSWERS = {  # key -> (what she says, where it is from)
    "basics": ("CISA gives four basics. Recognize and report phishing. Use strong passwords. Turn on multifactor authentication, with a password manager. "
               "And keep your software updated.", "cisa.gov Secure Our World"),
    "phishing": ("Phishing is when criminals try to get you to open a harmful link or attachment, or to hand over information. It can come by email, text, "
                 "social media message or phone call, often looking like someone you trust. Watch for urgency, requests for personal or money details, "
                 "and addresses that are slightly wrong. Do not click or reply. Report it, then delete it.", CISA_PHISH),
    "check": ("Do not click its links or call its numbers. Go to the company through an address you type or look up yourself, or reach the person another way. "
              "Good grammar proves nothing now, because artificial intelligence writes cleanly.", CISA_PHISH),
    "passwords": ("Make passwords long, random and unique. CISA says at least 16 characters, and longer is stronger. A phrase of 4 to 7 unrelated words works. "
                  "A password manager can create and keep them, so you only remember one.", "cisa.gov Secure Our World, use strong passwords"),
    "mfa": ("Multifactor authentication asks for more than your password, such as a code, an authenticator app or a fingerprint, so a stolen password is not enough. "
            "Look under security in your account settings and turn it on everywhere it is offered, starting with email and banking.", "cisa.gov Secure Our World, turn on MFA"),
    "updates": ("Updates fix security holes. Install them as soon as you can, especially the critical ones and those for browsers and antivirus, "
                "and turn on automatic updates.", "cisa.gov Secure Our World, update software"),
    "ransomware": ("Ransomware is malicious software that locks up files so systems cannot be used, then demands payment. Attackers may also steal the data and "
                   "threaten to release it. Ask me how to prevent it, or what to do if you are hit.", CISA_RANSOM),
    "prevent": ("Against ransomware, keep offline, encrypted backups and test them. Use phishing resistant multifactor authentication, especially for email and "
                "remote access. Patch promptly, known exploited flaws first. Limit who has access, shut off exposed remote desktop, and train people to report phishing.", CISA_RANSOM),
    "hit": ("If you are hit with ransomware, isolate the affected systems right away: unplug them from the network or turn off their wireless. Power them down "
            "only if you cannot disconnect them, because that destroys evidence. Talk by phone, follow your incident plan, and report it to CISA, the FBI, or the Secret Service.", CISA_RANSOM),
    "pay": ("The FBI does not support paying a ransom. Payment does not guarantee you get your data back, and it encourages more attacks. Report it whether or not anyone pays.", IC3),
    "bec": ("Business email compromise is a scam that tricks a business or a person into sending money, often by breaking into or imitating a real email account. "
            "Confirm any change in payment details through a second channel, and check the full sender address.", IC3),
    "bec_hit": ("If money was sent, contact your bank right away and ask for a recall or reversal, then file a detailed complaint at ic3.gov with the banking information.", IC3),
    "backups": ("Keep offline, encrypted backups of your important data, and test that they restore. Ransomware often goes after backups it can reach.", CISA_RANSOM),
    "report": ("If anyone is in immediate danger, call 911. Report internet crime to the FBI at ic3.gov, or to your local FBI field office. You can reach CISA at "
               "1 844 Say CISA. The Internet Crime Complaint Center will never contact you to ask for money.", IC3 + " and cisa.gov"),
}

QUESTION = re.compile(r"\?|^\W*(?:(?:hey )?guardian\b\W*)?(?:what|how|who|when|where|why|should|can|could|do|does|is|are|tell me|explain|give|i |we |we've|i've|someone)", re.I)
RANSOM = re.compile(r"\bransom(?:[ -]?ware)?\b", re.I)
HIT = re.compile(r"\b(hit|infected|attacked|locked up|encrypted|first steps?|what (?:do|should) (?:i|we) do|respond)\b", re.I)
BEC = re.compile(r"\b(business e-?mail compromise|bec|(?:fake|fraudulent) (?:invoice|wire|payment))\b", re.I)
PHISH = re.compile(r"\b(phish\w*|fishing (?:e-?mail|scam|attack|text|link)|smishing|vishing|(?:suspicious|scam|strange) (?:e-?mail|text|message|link|call))\b", re.I)
OTHER = [
    ("mfa", r"\b(mfa|2fa|multi[ -]?factor|two[ -](?:factor|step))\b"),
    ("passwords", r"\b(pass ?words?|pass ?phrases?)\b"),
    ("backups", r"\b(back ?ups?|back (?:up )?(?:my|our) (?:data|files))\b"),
    ("updates", r"\b(software updates?|patch(?:ing|es)?|(?:install|automatic) updates?|update (?:my|our) (?:software|computer|phone|devices?))\b"),
    ("report", r"\breport\w*\b.{0,40}\b(cyber|scam|fraud|hack\w*|incident|internet crime)\b|\b(hacked|scammed)\b|\bic3\b"),
    ("basics", r"\bcyber[ -]?(?:security|safety|hygiene)\b.{0,30}\b(basics|tips|advice|steps)\b|\b(basics|tips|advice)\b.{0,30}\bcyber[ -]?security\b|"
               r"\b(stay|be) safe online\b|\bprotect (?:myself|ourselves) online\b|\bwhat is cyber[ -]?security\b"),
]


def pick(text):
    """Which answer a sentence asks for, or None."""
    t = text or ""
    if not QUESTION.search(t) or re.search(r"\bsectors?\b", t, re.I):          # sector questions belong to the sector reference
        return None
    if RANSOM.search(t):
        if re.search(r"\b(pay|paying|paid)\b", t, re.I):
            return "pay"
        if re.search(r"\b(prevent|protect|avoid|stop|defend|prepare)\w*\b", t, re.I):
            return "prevent"
        return "hit" if HIT.search(t) else "ransomware"
    if BEC.search(t):
        return "bec_hit" if re.search(r"\b(sent|wired|paid|lost|already)\b", t, re.I) else "bec"
    if re.search(r"\breport\w*\b", t, re.I) and (PHISH.search(t) or re.search(r"\b(cyber|scam|fraud|hack\w*|internet crime)\b", t, re.I)):
        return "report"
    if PHISH.search(t):
        return "check" if re.search(r"\b(might|may|looks?|real|legit\w*|tell if|how do (?:i|we) know|got a|received)\b", t, re.I) else "phishing"
    for key, rx in OTHER:
        if re.search(rx, t, re.I):
            return key
    return None


def reply(text):
    """(spoken, shown) for a cyber security basics question, else None."""
    key = pick(text)
    if not key:
        return None
    said, source = ANSWERS[key]
    return said, said + "\n\nSource: " + source + ", read 2026-11-29. I am a helper, not your incident response team."
