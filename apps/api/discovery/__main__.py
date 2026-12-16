import argparse
import csv
import json
import time
from collections import Counter
from datetime import UTC, datetime
from urllib.error import HTTPError
from urllib.parse import urlsplit

from .classify import FAMILIES, LEVELS, brazil, fold, match
from .sources import BOARDS, fetch_jobs


def normalize(board: str, raw: dict) -> dict:
    lever = BOARDS[board][0] == "lever"
    title = raw["text" if lever else "title"]
    location = (raw.get("categories", {}).get("location") if lever
                else raw.get("location", {}).get("name")) or ""
    uid = raw["id"]
    if not isinstance(uid, (int, str)) or not str(uid).strip() or not title.strip():
        raise ValueError("identidade")
    link = raw.get("hostedUrl" if lever else "absolute_url") or ""
    parsed = urlsplit(link)
    hosts = {"jobs.lever.co"} if lever else {"job-boards.greenhouse.io", "boards.greenhouse.io"}
    valid = (parsed.scheme == "https" and parsed.netloc in hosts
             and parsed.path.rstrip("/").endswith("/" + str(uid)))
    return dict(id=str(uid), title=title, location=location,
                family=match(title, FAMILIES), level=match(title, LEVELS),
                link=parsed.netloc + parsed.path if valid else "",
                description=bool((raw.get("descriptionPlain" if lever else "content") or "").strip()))


def measure(board: str, pages: int, fetch=fetch_jobs, review=False) -> dict:
    start = time.monotonic()
    counts = Counter(dict(raw=0, relevant=0, unique=0, entry=0, intern=0, trainee=0, junior=0, duplicates=0,
                          descriptions=0, links=0, missing_location=0, unknown_level=0,
                          invalid=0, similar=0, pages=0))
    cursor = 0
    ids, links, titles = set(), set(), {}
    error = ""
    try:
        for page in range(pages):
            if page:
                time.sleep(1)
            rows, cursor = fetch(board, cursor)
            counts["pages"] += 1
            counts["raw"] += len(rows)
            for raw in rows:
                try:
                    job = normalize(board, raw)
                except (KeyError, AttributeError, ValueError, TypeError):
                    counts["invalid"] += 1
                    continue
                counts["missing_location"] += int(not job["location"])
                if (review and brazil(job["location"]) and job["family"] == "unknown"
                        and job["level"] in {"intern", "junior", "trainee"}):
                    print(ascii(("excluded", board, job["title"])))
                if not brazil(job["location"]) or job["family"] == "unknown":
                    continue
                counts["relevant"] += 1
                if job["id"] in ids or (job["link"] and job["link"] in links):
                    counts["duplicates"] += 1
                    continue
                ids.add(job["id"])
                links.add(job["link"])
                key = fold(job["title"]), fold(job["location"])
                if key in titles:
                    counts["similar"] += 1
                    if review and counts["similar"] <= 5:
                        print(ascii((key, titles[key], job["id"])))
                titles[key] = job["id"]
                counts["unique"] += 1
                if job["level"] in {"intern", "trainee", "junior"}:
                    counts["entry"] += 1
                    counts[job["level"]] += 1
                    if review:
                        print(ascii((board, job["level"], job["title"], job["location"], job["link"])))
                counts["unknown_level"] += int(job["level"] == "unknown")
                counts["links"] += int(bool(job["link"]))
                counts["descriptions"] += int(job["description"])
                if review and counts["unique"] <= 3:
                    print(ascii((job["title"], job["link"])))
            if cursor is None:
                break
    except HTTPError as exc:
        error = f"HTTP {exc.code}"
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        error = type(exc).__name__
    return dict(board=board, source=BOARDS[board][0], **counts,
                complete=cursor is None and not error and not counts["invalid"],
                error=error, seconds=round(time.monotonic() - start, 2),
                utc=datetime.now(UTC).isoformat())


def main():
    parser = argparse.ArgumentParser(description="Mede quadros públicos de vagas")
    parser.add_argument("--board", choices=BOARDS)
    parser.add_argument("--pages", type=int, choices=range(1, 11), default=5)
    parser.add_argument("--export", action="store_true")
    parser.add_argument("--review", action="store_true")
    args = parser.parse_args()
    results = [measure(b, args.pages, review=args.review)
               for b in BOARDS if not args.board or args.board == b]
    payload = json.dumps(results, indent=2)
    print(payload)
    if args.export:
        from pathlib import Path
        folder = Path("output")
        folder.mkdir(exist_ok=True)
        (folder / "metrics.json").write_text(payload, encoding="utf8")
        with (folder / "metrics.csv").open("w", newline="", encoding="utf8") as file:
            writer = csv.DictWriter(file, fieldnames=list(results[0]))
            writer.writeheader()
            writer.writerows(results)
    return int(any(not row["complete"] for row in results))


if __name__ == "__main__":
    raise SystemExit(main())
