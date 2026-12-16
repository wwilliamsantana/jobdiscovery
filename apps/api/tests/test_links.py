import unittest
from discovery.links import digest, evidence
from discovery.quality import Job


class Links(unittest.TestCase):
    def test_evidence_keeps_alternatives_private(self):
        first = Job("greenhouse", "1", "Exemplo", "Software Jr", "BR",
                    "https://job-boards.greenhouse.io/example/jobs/1", "privado", "matched")
        second = Job("himalayas", "2", "Exemplo", "Software Jr", "BR",
                     "https://himalayas.app/companies/example/jobs/2", "privado")
        a, b = evidence([[first, second]], "2026-12-16T14:00:00Z")
        self.assertEqual(a["group"], b["group"])
        self.assertEqual(a["url_sha256"], digest(first.url))
        self.assertNotEqual(a["url_sha256"], b["url_sha256"])
        self.assertEqual(a["page"], "matched")
        self.assertEqual(b["page"], "unchecked")
        self.assertNotIn(first.url, str(a))
        self.assertNotIn(first.body, str(a))
