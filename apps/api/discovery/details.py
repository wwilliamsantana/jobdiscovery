"""Confirmação independente nas APIs, sem acessar os portais de candidatura."""
import json
import time
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit

from . import entry
from .quality import batches, convert, safe, useful
from .sources import BOARDS, request


def verify(job, get=request):
    if not safe(job):
        return "invalid_url"
    path = urlsplit(job.url).path
    if job.source == "himalayas":
        raw = get("https://himalayas.app/jobs/api" + path)["job"]
        current = convert("himalayas", raw)
    elif job.source == "lever":
        board = job.uid.split("/")[0]
        if path != "/" + job.uid or board not in BOARDS:
            return "mismatch"
        raw = get("https://api.lever.co/v0/postings" + path + "?mode=json")
        current = convert(board, raw)
    else:
        raise ValueError("Fonte não suportada")
    if (not current or current.uid != job.uid or current.title != job.title
            or current.url != job.url or current.company != job.company):
        return "mismatch"
    return "confirmed" if useful(current) else "short_description"


def run(source):
    boards = [b for b, (s, _) in BOARDS.items() if s == source] or [source]
    stats = Counter()
    seen = set()
    for board in boards:
        try:
            for rows, partial in batches(board):
                stats["partial_queries"] += int(partial)
                for raw in rows:
                    job = convert(board, raw)
                    if not job or not entry.eligible(job.title) or job.uid in seen:
                        continue
                    seen.add(job.uid)
                    time.sleep(2)
                    try:
                        result = verify(job)
                    except HTTPError as exc:
                        if exc.code in (403, 429, 503):
                            raise
                        result = f"http_{exc.code}"
                    except (OSError, ValueError, TypeError, KeyError, AttributeError):
                        result = "error"
                    stats[result] += 1
                    if job.level in entry.ENTRY:
                        stats["entry_" + result] += 1
        except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
            stats["interrupted"] += 1
            print(source, type(exc).__name__, getattr(exc, "code", ""))
            break
    return stats


if __name__ == "__main__":
    print(entry.CREDITS["himalayas"])
    results = {}
    for name in ("himalayas", "lever"):
        results[name] = run(name)
        print(name, results[name], flush=True)
    results["utc"] = datetime.now(UTC).isoformat()
    folder = Path("output")
    folder.mkdir(exist_ok=True)
    (folder / "details.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf8")
    raise SystemExit(int(any(results[s].get("interrupted") or results[s].get("error")
                             for s in ("himalayas", "lever"))))
