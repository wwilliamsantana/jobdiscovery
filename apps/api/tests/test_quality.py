"""Anúncios sintéticos. Nenhum teste acessa a rede."""
import unittest
from dataclasses import replace
from email.message import Message
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError

from discovery.details import verify
from discovery.quality import audit, fill_description, Job, check, clean, groups, safe, summarize, useful

TEXT = " ".join(f"tecnologia{i}" for i in range(65))
JOB = Job("greenhouse", "teste/123", "Teste", "Desenvolvedor Júnior", "Recife",
          "https://job-boards.greenhouse.io/teste/jobs/123", TEXT)
REMOTE = replace(JOB, source="himalayas", uid="https://himalayas.app/companies/test/jobs/dev",
                 url="https://himalayas.app/companies/test/jobs/dev")


class Audit(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(clean("&lt;p&gt;Olá&lt;/p&gt;<script>ignore()</script>"), "Olá")
        self.assertFalse(useful(replace(JOB, body="inscreva-se " * 200)))
        self.assertTrue(useful(JOB))

    def test_links(self):
        self.assertTrue(safe(JOB))
        self.assertTrue(safe(REMOTE))
        for url in ("https://localhost/jobs/123", "https://job-boards.greenhouse.io@host/test/jobs/1",
                    JOB.url + "/../apply", JOB.url + "?url=x", JOB.url + "%2f"):
            self.assertFalse(safe(replace(JOB, url=url)))

    @patch("discovery.quality.build_opener")
    def test_matching_title(self, opener):
        response = MagicMock(status=200)
        response.headers = Message()
        response.headers["Content-Type"] = "text/html"
        opener.return_value.open.return_value.__enter__.return_value = response
        response.read.return_value = b"<title>Desenvolvedor Junior - Teste</title>"
        self.assertEqual(check(JOB), "matched")
        response.read.return_value = b"<title>Outras vagas</title>"
        self.assertEqual(check(JOB), "unconfirmed_200")
        opener.return_value.open.side_effect = HTTPError("test", 302, "", {}, None)
        self.assertEqual(check(JOB), "http_302")

    @patch("discovery.quality.build_opener")
    def test_greenhouse_redirect(self, opener):
        job = replace(JOB, url="https://boards.greenhouse.io/teste/jobs/123?gh_jid=123")
        self.assertTrue(safe(job))
        self.assertFalse(safe(replace(job, url=job.url+"4")))
        response = MagicMock(status=200)
        response.headers = Message()
        response.headers["Content-Type"] = "text/html"
        response.read.return_value = b"<h1>Desenvolvedor Junior</h1>"
        context = MagicMock()
        context.__enter__.return_value = response
        headers = {"Location": JOB.url+"?gh_jid=123"}
        call = opener.return_value.open
        call.side_effect = [HTTPError(job.url, 301, "", headers, None), context]
        self.assertEqual(check(job), "matched")
        self.assertEqual(call.call_count, 2)
        headers = {"Location": "https://example.org/elsewhere"}
        call.side_effect = HTTPError(job.url, 301, "", headers, None)
        self.assertEqual(check(job), "http_301")
        self.assertEqual(call.call_count, 3)

    def test_remote_duplicates(self):
        text = " ".join(f"skill{i}" for i in range(400))
        title = "Junior Software Engineer (Brazil)"
        a = replace(JOB, location="Brazil, Remote", body=text, title=title)
        b = replace(REMOTE, location="", body=text + " extra", title=title)
        for pair in ([a, b], [b, a]):
            self.assertEqual(len(groups(pair)), 1)
        for other in (replace(b, title=title.replace("Brazil", "LATAM")),
                      replace(b, title="Junior Software Engineer with Accounting (Brazil)"),
                      replace(b, body=text + " requirements" * 20)):
            self.assertEqual(len(groups([a, other])), 2)
        self.assertEqual(len(groups([replace(a, location="Recife"), b])), 2)

    def test_dedup(self):
        self.assertEqual(len(groups([JOB, replace(JOB, uid="another")])), 1)
        cluster = groups([JOB, REMOTE])
        self.assertEqual(len(cluster), 1)
        self.assertEqual(len(cluster[0]), 2)
        for other in (replace(REMOTE, location="Fortaleza"), replace(REMOTE, location=""),
                      replace(REMOTE, body=""), replace(REMOTE, body=TEXT+" adicional"),
                      replace(REMOTE, company="Outra")):
            self.assertEqual(len(groups([JOB, other])), 2)

    @patch("discovery.quality.request")
    def test_joonow_details(self, get):
        job = replace(JOB, source="joonow", uid="test", url="https://www.joonow.com/pt-br/vaga/dev-test")
        get.return_value = dict(id=job.uid, url=job.url, applyUrl="https://www.joonow.com/go/test",
                                company={"name": job.company}, title=job.title, location={"country": "BR"},
                                description="<p>Detalhe</p>")
        fill_description(job)
        self.assertEqual(job.body, "Detalhe")
        get.return_value["id"] = "different"
        with self.assertRaises(ValueError):
            fill_description(job)
        with self.assertRaises(ValueError):
            fill_description(replace(job, uid="../test"))
        self.assertEqual(get.call_count, 2)

    @patch("discovery.quality.time.sleep")
    @patch("discovery.quality.batches")
    @patch("discovery.quality.check", return_value="http_403")
    def test_stop_on_denial(self, probe, batches, sleep):
        row = dict(id=1, absolute_url=JOB.url, title=JOB.title,
                   content=TEXT, location={"name": "Brazil"})
        batches.return_value = [([row, row, dict(row, id=2)], False)]
        with patch("discovery.quality.BOARDS", {"vtex": ("greenhouse", "Teste")}):
            jobs, stats = audit("greenhouse")
        probe.assert_called_once()
        self.assertEqual(stats["repeated_ids"], 1)
        self.assertEqual([j.status for j in jobs], ["http_403", "unchecked"])

    def test_summary(self):
        result = summarize([replace(JOB, status="matched"), replace(REMOTE, body="")])
        self.assertEqual(result["both"], 1)
        self.assertEqual(result["missing"], 1)

    def test_detail(self):
        raw = dict(guid=REMOTE.uid, applicationLink=REMOTE.url,
                   title=REMOTE.title, companyName=REMOTE.company,
                   description=TEXT, locationRestrictions=["Brazil"])
        self.assertEqual(verify(REMOTE, lambda _: {"job": raw}), "confirmed")
        raw["title"] = "Outro título"
        self.assertEqual(verify(REMOTE, lambda _: {"job": raw}), "mismatch")

    def test_lever(self):
        job = replace(JOB, source="lever", uid="ciandt/abc", company="CI&T",
                      url="https://jobs.lever.co/ciandt/abc")
        raw = dict(id="abc", text=job.title, hostedUrl=job.url,
                   categories={"location": "Brazil"}, descriptionPlain=TEXT)
        self.assertEqual(verify(job, lambda _: raw), "confirmed")
        self.assertEqual(verify(replace(job, uid="ciandt/xyz"), None), "mismatch")
