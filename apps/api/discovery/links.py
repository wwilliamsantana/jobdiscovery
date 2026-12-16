"""Evidências por URL sem persistir o conteúdo das vagas."""
import csv
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path

from .entry import CREDITS, ENTRY
from .quality import HOSTS, audit, groups, safe


def digest(value):
    return sha256(value.encode("utf8")).hexdigest()


def evidence(clusters, timestamp):
    for index, cluster in enumerate(clusters, 1):
        for job in cluster:
            yield {
                "run_end_utc": timestamp,
                "group": index,
                "source": job.source,
                "url_sha256": digest(job.url),
                "level": job.level,
                "page": job.status,
            }


def run(source):
    items, stats = audit(source, listings_only=source != "greenhouse")
    print(source, dict(stats), len(items), flush=True)
    samples = [job for job in items if safe(job)]
    samples.sort(key=lambda j: j.level not in ENTRY)
    for job in samples[:2]:
        print(ascii((job.source, job.title, job.company, job.url)), flush=True)
    return items, stats


def main():
    print(*CREDITS.values(), sep="\n")
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(run, HOSTS))
    clusters = groups([j for jobs, _ in results for j in jobs])
    rows = list(evidence(clusters, datetime.now(UTC).isoformat()))
    if not rows:
        return 1
    path = Path("output/links.csv")
    path.parent.mkdir(exist_ok=True)
    with path.open("w", encoding="utf8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(len(clusters), Counter(row["page"] for row in rows))
    return int(any(not jobs or stats["fetch_errors"] or stats["invalid"]
                   for jobs, stats in results))


if __name__ == "__main__":
    raise SystemExit(main())
