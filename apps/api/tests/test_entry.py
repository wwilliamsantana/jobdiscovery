"""Dados sintéticos, sem rede."""
import unittest
from unittest.mock import Mock
from urllib.error import HTTPError

from discovery.entry import eligible, measure

JOB = dict(id="a", title="Software Trainee", company={"name": "Teste"},
           location={"country": "BR"}, url="https://www.joonow.com/a",
           applyUrl="https://www.joonow.com/go/a")
URL = "https://himalayas.app/jobs/test"
REMOTE = dict(guid=URL, applicationLink=URL, companyName="Test",
              title="Software Intern", locationRestrictions=["Brazil"])


class Entry(unittest.TestCase):
    def test_exclusions(self):
        self.assertFalse(eligible("Banco de Talentos - Software Junior"))
        self.assertFalse(eligible("Programador de Torno CNC Jr"))
        self.assertTrue(eligible("Trainee de Dados"))

    def test_sample(self):
        rows = [JOB, dict(JOB, id="b", location={"country": "US"}),
                dict(JOB, id="c", title="Software Engineer"),
                dict(JOB, id="d", validThrough="2000-01-01T00:00:00Z")]
        get = Mock(return_value=dict(data=rows, nextCursor="more"))
        result = measure("joonow", get, Mock())
        self.assertEqual(result["trainee"], 1)
        self.assertEqual(result["entry"], 1)
        self.assertEqual(result["tech"], 2)
        self.assertEqual(result["truncated"], 4)
        self.assertEqual(result["repeated"], 6)

    def test_remote(self):
        get = Mock(side_effect=[
            dict(jobs=[REMOTE, dict(REMOTE, locationRestrictions=[])], offset=0, totalCount=3),
            dict(jobs=[dict(REMOTE, guid=URL+"2", applicationLink="http://other.test")],
                 offset=2, totalCount=3)])
        result = measure("himalayas", get, Mock())
        self.assertEqual(result["intern"], 2)
        self.assertEqual(result["similar"], 1)
        self.assertEqual(result["links"], 1)
        self.assertIn("page=2", get.call_args.args[0])

    def test_partial(self):
        get = Mock(side_effect=[dict(data=[JOB, {}], nextCursor=None),
                                HTTPError("test", 429, "", {}, None)])
        result = measure("joonow", get, Mock())
        self.assertEqual(result["entry"], 1)
        self.assertEqual(result["invalid"], 1)
        self.assertEqual(result["error"], "HTTP 429")
        self.assertEqual(get.call_count, 2)