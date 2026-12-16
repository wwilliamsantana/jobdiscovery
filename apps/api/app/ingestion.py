"""Coleta limitada por quadro. Somente endpoints definidos na PoC."""

import hashlib
import json
import time
from collections import Counter
from dataclasses import dataclass, field
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from typing import Any, Callable, Iterable
from urllib.error import HTTPError
from urllib.parse import urlsplit

from discovery import entry
from discovery.classify import FAMILIES, match
from discovery.quality import batches, convert, safe
from discovery.sources import BOARDS

Row = dict[str, Any]
Fetch = Callable[[str], Iterable[tuple[list[Row], bool]]]


@dataclass
class Batch:
    source: str
    records: dict[str, Row] = field(default_factory=dict)
    complete: set[str] = field(default_factory=set)
    metrics: Counter[str] = field(default_factory=Counter)
    errors: dict[str, str] = field(default_factory=dict)
    retry: int = 0
    seen: set[str] = field(default_factory=set)

    def status(self) -> str:
        if self.errors and not self.records and not self.complete:
            return "failed"
        if self.errors or self.metrics["partial_queries"] or self.metrics["invalid"]:
            return "partial"
        return "completed"


def timestamp(value: Any) -> datetime | None:
    if not value:
        return None
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value, UTC)
    dt = datetime.fromisoformat(value)
    return dt.astimezone(UTC) if dt.tzinfo else None


def record(board: str, raw: Row) -> Row | None:
    job = convert(board, raw)
    if not job or not entry.eligible(job.title):
        return None
    if not safe(job):
        raise ValueError("url_format")
    if not job.title.strip() or not job.uid.strip():
        raise ValueError("Identidade inválida")
    application = raw.get("applyUrl") or raw.get("applicationLink") or job.url
    dest = urlsplit(application)
    if dest.scheme != "https" or dest.netloc != urlsplit(job.url).netloc:
        raise ValueError("Destino não permitido")
    location = job.location
    if board == "joonow":
        loc = raw["location"]
        location = ", ".join(v for v in [loc.get("city"), loc.get("region"), "BR"] if v)
    if board == "himalayas":
        location = "Brasil (remoto)"
    published = raw.get("postedAt") or raw.get("pubDate") or raw.get("first_published")
    expires = raw.get("expiryDate") or raw.get("validThrough")
    row = dict(
        source=job.source,
        external_id=job.uid,
        board=board,
        url=job.url,
        apply_url=application,
        title=job.title,
        company=job.company,
        level=job.level,
        family=match(job.title, FAMILIES),
        location=location,
        description=job.body or None,
        published_at=timestamp(published),
        expires_at=timestamp(expires),
    )
    row["fingerprint"] = hashlib.sha256(
        json.dumps(row, sort_keys=True, default=str).encode()
    ).hexdigest()
    return row


def retry_seconds(value: str) -> int:
    try:
        return max(0, int(value))
    except ValueError:
        try:
            return max(
                0,
                int((parsedate_to_datetime(value) - datetime.now(UTC)).total_seconds())
                + 1,
            )
        except (ValueError, TypeError, OverflowError):
            return 3600


def collect(source: str, fetch: Fetch = batches) -> Batch:
    result = Batch(source)
    started = time.monotonic()
    boards = [b for b, (s, _) in BOARDS.items() if s == source]
    if source in entry.CREDITS:
        boards = [source]
    if not boards:
        raise ValueError("Fonte desconhecida")
    for board in boards:
        full = True
        received = False
        try:
            for rows, truncated in fetch(board):
                if not isinstance(rows, list):
                    raise ValueError("Lista inválida")
                received = True
                if truncated:
                    result.metrics["partial_queries"] += 1
                    full = False
                result.metrics["raw"] += len(rows)
                for raw in rows:
                    try:
                        if board in BOARDS:
                            result.seen.add(f"{board}/{raw['id']}")
                        row = record(board, raw)
                    except (
                        KeyError,
                        ValueError,
                        AttributeError,
                        TypeError,
                        OverflowError,
                        OSError,
                    ) as exc:
                        reason = (
                            str(exc)
                            if str(exc)
                            in {
                                "url_format",
                                "Destino não permitido",
                                "Identidade inválida",
                            }
                            else type(exc).__name__
                        )
                        result.metrics["rejected_" + reason] += 1
                        result.metrics["invalid"] += 1
                        full = False
                        continue
                    if not row:
                        result.metrics["filtered"] += 1
                        continue
                    uid = row["external_id"]
                    if uid in result.records:
                        result.metrics["duplicates"] += 1
                    result.records[uid] = row
            if received and full:
                result.complete.add(board)
            if not received:
                result.errors[board] = "empty_response"
        except HTTPError as exc:
            result.errors[board] = f"HTTP {exc.code}"
            if exc.code in (401, 403, 429, 503):
                result.retry = retry_seconds(exc.headers.get("Retry-After", "3600"))
                break
        except (OSError, KeyError, ValueError, TypeError, AttributeError) as exc:
            result.errors[board] = type(exc).__name__
    result.metrics["duration_ms"] = int(1000 * (time.monotonic() - started))
    result.metrics["accepted"] = len(result.records)
    return result
