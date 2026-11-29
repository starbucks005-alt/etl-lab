"""Cyber security basics."""
import unittest

import al_audit
import al_cyber as cy
import al_feeds
import al_lookup
import al_sectors


class Cyber(unittest.TestCase):
    def test_each_kind_of_question(self):
        for q, key in (("Guardian, what is phishing?", "phishing"), ("I got a suspicious email, is it real?", "check"),
                       ("what is ransomware", "ransomware"), ("how do we prevent ransomware", "prevent"), ("we've been hit with ransomware", "hit"),
                       ("what should we do about a ransomware attack", "hit"), ("should we pay the ransom?", "pay"),
                       ("how long should my password be", "passwords"), ("what is multi-factor authentication", "mfa"),
                       ("why should I install software updates", "updates"), ("what is business email compromise", "bec"),
                       ("we already sent money on a fake invoice, what now?", "bec_hit"), ("how should we back up our data", "backups"),
                       ("where do I report a cyber crime", "report"), ("how do I report a phishing email", "report"),
                       ("I think I was hacked", "report"), ("give me some cyber security tips", "basics"), ("how can I stay safe online", "basics")):
            self.assertEqual(cy.pick(q), key, q)

    def test_the_live_lists_and_checks_keep_their_own_questions(self):
        for q in ("what are the newest exploited vulnerabilities", "any new ICS advisories", "run a security check", "any CISA alerts",
                  "how does the healthcare sector get hurt by ransomware", "what is the weather", "that password thing is done", "what is InfraGard"):
            self.assertIsNone(cy.pick(q), q)
        self.assertTrue(al_lookup.CYBER_RE.search("what are the newest exploited vulnerabilities"))
        self.assertTrue(al_feeds.ICS_RE.search("any new ICS advisories"))
        self.assertTrue(al_audit.ASK_RE.search("run a security check"))

    def test_it_reaches_her_through_the_reference_and_names_its_source(self):
        spoken, shown = al_sectors.sector_reply("what is phishing")
        self.assertIn("Phishing is when", spoken)
        self.assertIn("Source:", shown)
        self.assertIn("Department of Energy", al_sectors.sector_reply("who leads the energy sector")[0])


if __name__ == "__main__":
    unittest.main()
