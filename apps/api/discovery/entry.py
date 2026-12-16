"""Avaliação pessoal por amostragem, sem persistir anúncios."""
import argparse
import json
import time
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit

from .classify import FAMILIES, LEVELS, fold, match
from .sources import request

CREDITS = {"joonow": "Vagas via Joonow https://www.joonow.com/",
           "himalayas": "Vagas via Himalayas https://himalayas.app/"}
QUERIES = ("software", "dados", "desenvolvedor", "trainee")
ENTRY = ("intern", "trainee", "junior")


def pages(source, get, pause):
    if source == "joonow":
        for i, query in enumerate(QUERIES):
            if i:
                pause(7)
            params = dict(country="BR", level="Intern,Entry", q=query, limit=50)
            data = get("https://www.joonow.com/api/v1/jobs?" + urlencode(params))
            yield data["data"], bool(data["nextCursor"])
    else:
        for page in range(1, 5):
            if page > 1:
                pause(2)
            params = dict(country="BR", exclude_worldwide="true", seniority="Entry-level",
                          q="software", page=page)
            data = get("https://himalayas.app/jobs/api/search?" + urlencode(params))
            more = data["offset"] + len(data["jobs"]) < data["totalCount"]
            yield data["jobs"], more and page == 4
            if not more:
                break


def normalize(source, row):
    if source == "joonow":
        if row["location"]["country"] != "BR":
            return None
        uid, company = row["id"], row["company"]["name"]
        url, apply = row["url"], row["applyUrl"]
        host = "www.joonow.com"
        expires = row.get("validThrough")
    else:
        locations = row["locationRestrictions"]
        if not isinstance(locations, list) or "Brazil" not in locations:
            return None
        uid, company = row["guid"], row["companyName"]
        url, apply = uid, row["applicationLink"]
        host = "himalayas.app"
        expires = row.get("expiryDate")
    title = row["title"]
    if not all(isinstance(v, str) and v.strip() for v in (uid, title, company)):
        raise ValueError("Identidade incompleta")
    if expires:
        end = (datetime.fromtimestamp(expires, UTC) if isinstance(expires, (int, float))
               else datetime.fromisoformat(expires))
        if end <= datetime.now(UTC):
            return None
    links = [urlsplit(v or "") for v in (url, apply)]
    valid = all(v.scheme == "https" and v.netloc == host and v.path.strip("/") for v in links)
    return uid, company, title, url, apply, valid


def eligible(title: str) -> bool:
    text = fold(title)
    excluded = ("banco de talentos", "talent pool", "cnc", "ou civil", "programador de producao",
                "programador de manutencao", "seguranca quimica", "digitador", "cadastro de dados")
    return not any(term in text for term in excluded) and match(title, FAMILIES) != "unknown"


def measure(source, get=request, pause=time.sleep, review=False):
    counts = Counter(dict(raw=0, repeated=0, tech=0, intern=0, trainee=0, junior=0,
                          similar=0, descriptions=0, links=0, invalid=0, truncated=0))
    seen, titles = set(), set()
    started = time.monotonic()
    error = ""
    try:
        for rows, truncated in pages(source, get, pause):
            if not isinstance(rows, list):
                raise ValueError("Formato inesperado")
            counts["truncated"] += int(truncated)
            counts["raw"] += len(rows)
            for row in rows:
                try:
                    job = normalize(source, row)
                except (TypeError, ValueError, KeyError, AttributeError, OverflowError):
                    counts["invalid"] += 1
                    continue
                if job is None:
                    continue
                uid, company, title, url, apply, valid = job
                if uid in seen:
                    counts["repeated"] += 1
                    continue
                seen.add(uid)
                if not eligible(title):
                    continue
                counts["tech"] += 1
                level = match(title, LEVELS)
                if level not in ENTRY:
                    continue
                key = fold(company), fold(title)
                counts["similar"] += int(key in titles)
                titles.add(key)
                counts[level] += 1
                counts["links"] += int(valid)
                counts["descriptions"] += int(bool(row.get("description")))
                if review and valid:
                    print(ascii((level, company, title, url, apply)))
    except HTTPError as exc:
        error = f"HTTP {exc.code}"
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
        error = type(exc).__name__
    return dict(source=source, **counts, error=error,
                entry=sum(counts[k] for k in ENTRY), seconds=round(time.monotonic()-started, 2),
                utc=datetime.now(UTC).isoformat())


def main():
    parser = argparse.ArgumentParser(description="Amostra de vagas de entrada")
    parser.add_argument("--source", choices=CREDITS)
    parser.add_argument("--review", action="store_true")
    parser.add_argument("--export", action="store_true")
    args = parser.parse_args()
    results = []
    for source, credit in CREDITS.items():
        if args.source and args.source != source:
            continue
        print(credit)
        results.append(measure(source, review=args.review))
        print(results[-1])
        if results[-1]["truncated"]:
            print("Amostra parcial. Há páginas adicionais fora do limite de consulta.")
    if args.export:
        path = Path("output/entry.json")
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf8")
    return int(any(r["error"] or r["invalid"] for r in results))


if __name__ == "__main__":
    raise SystemExit(main())