"""Auditoria em memória. Só os totais saem para o disco."""
import html
import json
import re
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from difflib import SequenceMatcher
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import build_opener

from . import entry
from .__main__ import normalize as board_job
from .classify import LEVELS, brazil, fold, match
from .sources import BOARDS, NoRedirect, fetch_jobs, request

HOSTS = {
    "joonow": {"www.joonow.com"},
    "himalayas": {"himalayas.app"},
    "lever": {"jobs.lever.co"},
    "greenhouse": {"boards.greenhouse.io", "job-boards.greenhouse.io"},
}


@dataclass
class Job:
    source: str
    uid: str
    company: str
    title: str
    location: str
    url: str
    body: str
    status: str = "unchecked"

    @property
    def level(self) -> str:
        return match(self.title, LEVELS)


def clean(value):
    text = html.unescape(value or "")
    text = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", text)
    return " ".join(re.sub(r"<[^>]+>", " ", text).split())


def key(text):
    return " ".join(re.findall(r"\w+", fold(text)))


def safe(job: Job) -> bool:
    try:
        url = urlsplit(job.url)
        if url.scheme != "https" or url.netloc not in HOSTS[job.source]:
            return False
        if ".." in url.path or "\\" in url.path or "%" in url.path:
            return False
        if url.query and not (job.source == "greenhouse" and
                              url.query == "gh_jid=" + url.path.rsplit("/", 1)[-1]):
            return False
        patterns = {"joonow": r"/pt-br/vaga/[\w-]+",
                    "himalayas": r"/companies/[\w-]+/jobs/[\w-]+",
                    "greenhouse": r"/[\w-]+/jobs/\d+",
                    "lever": r"/[\w-]+/[\w-]+"}
        return bool(re.fullmatch(patterns[job.source], url.path))
    except ValueError:
        return False


def check(job):
    if not safe(job):
        return "unverified_url"
    try:
        with build_opener(NoRedirect).open(job.url, timeout=10) as response:
            if response.status != 200 or response.headers.get_content_type() != "text/html":
                return "unexpected"
            page = response.read(400000).decode("utf8", "replace")
        titles = re.findall(r"(?is)<(?:title|h1)\b[^>]*>(.*?)</(?:title|h1)>", page)
        if any(key(job.title) and key(job.title) in key(clean(t)) for t in titles):
            return "matched"
        return "unconfirmed_200"
    except HTTPError as exc:
        # Só aceita a migração conhecida do Greenhouse, sem mudar ID ou consulta.
        old = "https://boards.greenhouse.io/"
        if (job.url.startswith(old) and exc.code in (301, 302, 307, 308)
                and exc.headers.get("Location") == job.url.replace(old, "https://job-boards.greenhouse.io/")):
            return check(replace(job, url=exc.headers["Location"]))
        return f"http_{exc.code}"
    except (OSError, ValueError):
        return "network_error"


def convert(board: str, row: dict) -> Job | None:
    if board in BOARDS:
        data = board_job(board, row)
        if not brazil(data["location"]):
            return None
        source, company = BOARDS[board]
        url = row.get("hostedUrl" if source == "lever" else "absolute_url") or ""
        body = row.get("descriptionPlain" if source == "lever" else "content")
        return Job(source, board + "/" + data["id"], company, data["title"],
                   data["location"], url, clean(body))
    data = entry.normalize(board, row)
    if not data:
        return None
    uid, company, title, url, _, _ = data
    loc = row.get("location") or {}
    return Job(board, uid, company, title, loc.get("city") or "", url,
               clean(row.get("description")))


def batches(board):
    if board not in BOARDS:
        yield from entry.pages(board, request, time.sleep)
        return
    cursor = 0
    for i in range(5):
        if i:
            time.sleep(1)
        rows, cursor = fetch_jobs(board, cursor)
        yield rows, i == 4 and cursor is not None
        if cursor is None:
            break


def fill_description(job):
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", job.uid):
        raise ValueError("Identificador inválido")
    item = request("https://www.joonow.com/api/v1/jobs/" + job.uid)
    if (item["id"] != job.uid or item["url"] != job.url or item["title"] != job.title
            or not entry.normalize("joonow", item)):
        raise ValueError("Identidade ou validade")
    job.body = clean(item["description"])


def audit(source, remaining=False, listings_only=False):
    jobs = {}
    stats = Counter()
    boards = [b for b, (s, _) in BOARDS.items() if s == source] or [source]
    for board in boards:
        try:
            for rows, partial in batches(board):
                stats["partial_queries"] += int(partial)
                for row in rows:
                    try:
                        job = convert(board, row)
                        if not job or not entry.eligible(job.title):
                            continue
                        if remaining and job.level in entry.ENTRY:
                            continue
                        if job.uid in jobs:
                            stats["repeated_ids"] += 1
                        else:
                            jobs[job.uid] = job
                    except (TypeError, ValueError, KeyError, AttributeError, OverflowError):
                        stats["invalid"] += 1
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            stats["fetch_errors"] += 1
            if getattr(exc, "code", None) == 429:
                break
    if listings_only:
        return list(jobs.values()), stats
    last = time.monotonic()
    details = source == "joonow" and not stats["fetch_errors"]
    # Página negada nos outros três portais. Usar somente as APIs documentadas.
    blocked = source != "greenhouse"
    for i, job in enumerate(sorted(jobs.values(), key=lambda j: j.level not in entry.ENTRY)):
        if details:
            time.sleep(max(0, 6.4 - (time.monotonic() - last)))
            last = time.monotonic()
            try:
                fill_description(job)
            except (OSError, KeyError, TypeError, AttributeError, ValueError) as exc:
                stats["detail_errors"] += 1
                if getattr(exc, "code", None) in (403, 429, 503):
                    details = False
        if not blocked and not remaining:
            time.sleep(1)
            job.status = check(job)
            blocked = job.status in {"http_429", "http_403", "http_503"}
        if (i+1) % 20 == 0:
            print(source, i+1, len(jobs), flush=True)
    print(source, dict(stats), dict(Counter(j.status for j in jobs.values())), flush=True)
    return list(jobs.values()), stats


def useful(job):
    return len(job.body) >= 200 and len(set(key(job.body).split())) >= 30


def same_remote(a, b):
    # Amostra revisada: anúncio brasileiro explícito publicado nos dois portais.
    if {a.source, b.source} != {"greenhouse", "himalayas"}:
        return False
    board = a if a.source == "greenhouse" else b
    if key(board.location) != "brazil remote" or not fold(board.title).endswith("(brazil)"):
        return False
    if fold(a.title) != fold(b.title) or fold(a.company) != fold(b.company):
        return False
    if not useful(a) or not useful(b):
        return False
    x, y = key(a.body).split(), key(b.body).split()
    if min(len(x), len(y)) < 250 or max(len(x), len(y)) > 3000:
        return False
    return SequenceMatcher(None, x, y, autojunk=False).ratio() >= 0.99


def groups(jobs: list[Job]) -> list[list[Job]]:
    identities = {}
    buckets = []
    for job in jobs:
        keys = [("id", job.source, job.uid)]
        if safe(job):
            url = urlsplit(job.url)
            host = "job-boards.greenhouse.io" if job.source == "greenhouse" else url.netloc
            keys.append(("url", host, url.path))
        if useful(job) and job.location and job.company.strip() and len(job.body) >= 500:
            keys.append(("same", key(job.company), fold(job.title), key(job.location),
                         fold(job.body)))
        found = [identities[k] for k in keys if k in identities]
        if not found:
            found = [g for g in buckets if same_remote(g[0], job)]
            if len(found) != 1 or any(j.source == job.source for j in found[0]):
                found = []
        if found:
            bucket = found[0]
        else:
            bucket = []
            buckets.append(bucket)
        bucket.append(job)
        for k in keys:
            identities[k] = bucket
    return buckets


def summarize(jobs):
    return dict(total=len(jobs), pages=dict(Counter(j.status for j in jobs)),
                missing=sum(not j.body for j in jobs),
                substantial=sum(useful(j) for j in jobs),
                both=sum(useful(j) and j.status == "matched" for j in jobs),
                levels=dict(Counter(j.level for j in jobs)))


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Audita as quatro fontes públicas")
    parser.add_argument("--remaining-joonow", action="store_true",
                        help="Somente descrições fora do nível inicial da Joonow")
    parser.add_argument("--listings-only", action="store_true",
                        help="Somente listagens e duplicatas, sem abrir páginas nem detalhes")
    args = parser.parse_args()
    if args.remaining_joonow and args.listings_only:
        parser.error("Selecione apenas um modo")
    print(*entry.CREDITS.values(), sep="\n", flush=True)
    folder = Path("output")
    folder.mkdir(exist_ok=True)
    if args.remaining_joonow:
        items, stats = audit("joonow", remaining=True)
        report = dict(utc=datetime.now(UTC).isoformat(), stats=stats, all=summarize(items))
        (folder / "remaining.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf8")
        return int(bool(stats["fetch_errors"] or stats["detail_errors"] or stats["invalid"]))
    results = {}
    jobs = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        for source, (items, stats) in zip(HOSTS, pool.map(
                lambda s: audit(s, listings_only=args.listings_only), HOSTS)):
            jobs.extend(items)
            results[source] = dict(stats=stats, all=summarize(items),
                                   entry=summarize([j for j in items if j.level in entry.ENTRY]))
    clusters = groups(jobs)
    chosen = [max(group, key=lambda j: (j.status == "matched", useful(j), len(j.body)))
              for group in clusters]
    similar = defaultdict(list)
    for job in chosen:
        similar[key(job.company), key(job.title)].append(job.source)
    review = [v for v in similar.values() if len(v) > 1]
    report = dict(utc=datetime.now(UTC).isoformat(), sources=results,
                  removed_levels=dict(Counter(j.level for g in clusters for j in g[1:])),
                  merged=len(jobs)-len(chosen), review_groups=len(review),
                  review_cross_source=sum(len(set(v)) > 1 for v in review),
                  all=summarize(chosen), entry=summarize([j for j in chosen if j.level in entry.ENTRY]))
    name = "listings.json" if args.listings_only else "quality.json"
    (folder/name).write_text(json.dumps(report, indent=2)+"\n", encoding="utf8")
    print(report["entry"])
    return int(any(r["stats"].get("fetch_errors") or r["stats"].get("detail_errors")
                   or r["stats"].get("invalid") for r in results.values()))


if __name__ == "__main__":
    raise SystemExit(main())
