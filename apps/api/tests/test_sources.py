"""Apenas dados sintéticos."""
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError

from discovery.sources import fetch_jobs, request
from discovery.__main__ import measure

ROW = dict(id="1", text="Estágio em Dados", categories={"location": "Brasil"},
           hostedUrl="https://jobs.lever.co/ciandt/1", descriptionPlain="teste")


class Sources(unittest.TestCase):
    def test_entry_breakdown(self):
        titles = ["Software Intern", "Data Engineer Trainee", "Developer Jr",
                  "Sales Intern", "Software Engineer I", "Senior Software Engineer"]
        rows = [dict(ROW, id=str(i), text=t, hostedUrl=f"https://jobs.lever.co/ciandt/{i}")
                for i, t in enumerate(titles)]
        rows.extend([rows[0], dict(ROW, categories={"location": "LATAM"})])
        result = measure("ciandt", 1, lambda *_: (rows, None))
        self.assertEqual(result["unique"], 5)
        self.assertEqual(result["entry"], 3)
        for key in ("intern", "trainee", "junior", "duplicates", "unknown_level"):
            self.assertEqual(result[key], 1)

    def test_pagination(self):
        self.assertEqual(fetch_jobs("ciandt", 0, lambda _: [ROW]*100)[1], 100)
        self.assertEqual(fetch_jobs("ciandt", 100, lambda _: []), ([], None))

    def test_greenhouse(self):
        row = dict(id=1, title="Developer Jr", location={"name": "Brazil"},
                   absolute_url="https://job-boards.greenhouse.io/vtex/jobs/1")
        result = measure("vtex", 1, lambda *_: ([row], None))
        self.assertEqual((result["entry"], result["links"]), (1, 1))
        with self.assertRaises(ValueError):
            fetch_jobs("vtex", 0, lambda _: {"jobs": [], "meta": {"total": 1}})

    def test_distinct_and_repeated(self):
        other = dict(ROW, id="2", hostedUrl="https://example.org/2")
        result = measure("ciandt", 1, lambda *_: ([ROW, ROW, other], None))
        self.assertEqual((result["unique"], result["similar"], result["duplicates"],
                          result["links"]), (2, 1, 1, 1))

    def test_bad_rows(self):
        self.assertFalse(measure("ciandt", 1, lambda *_: ([{}], None))["complete"])
        with self.assertRaises(ValueError):
            fetch_jobs("ciandt", 0, lambda _: {})

    @patch("time.sleep")
    def test_partial(self, sleep):
        fetch = Mock(side_effect=[([ROW], 100), TimeoutError()])
        result = measure("ciandt", 2, fetch)
        self.assertFalse(result["complete"])
        self.assertEqual(result["unique"], 1)
        self.assertFalse(measure("ciandt", 1, lambda *_: ([ROW], 100))["complete"])

    @patch("time.sleep")
    @patch("discovery.sources.build_opener")
    def test_retry(self, opener, sleep):
        call = opener.return_value.open
        call.side_effect = TimeoutError()
        with self.assertRaises(TimeoutError):
            request("https://example.org")
        self.assertEqual(call.call_count, 2)
        call.reset_mock()
        call.side_effect = HTTPError("test", 429, "", {}, None)
        with self.assertRaises(HTTPError):
            request("https://example.org")
        self.assertEqual(call.call_count, 1)
