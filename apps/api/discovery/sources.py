import json
import random
import time
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, build_opener

BOARDS = {
    'napratica': ('greenhouse', 'Na Prática'),
    "ciandt": ("lever", "CI&T"),
    "vtex": ("greenhouse", "VTEX"),
}
LIMIT = 100


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def request(url: str):
    for attempt in range(2):
        try:
            with build_opener(NoRedirect).open(url, timeout=20) as response:
                data = response.read(20_000_001)
                if len(data) > 20_000_000:
                    raise ValueError("payload")
                return json.loads(data)
        except HTTPError as exc:
            if attempt or exc.code not in (502, 503, 504) or exc.headers.get("Retry-After"):
                raise
        except (OSError, TimeoutError):
            if attempt:
                raise
        time.sleep(1 + random.random())


def fetch_jobs(board: str, cursor: int, get=request):
    source, _ = BOARDS[board]
    if source == "lever":
        url = f"https://api.lever.co/v0/postings/{board}?mode=json&skip={cursor}&limit={LIMIT}"
        rows = get(url)
        if not isinstance(rows, list) or len(rows) > LIMIT:
            raise ValueError("página inválida")
        return rows, cursor + LIMIT if len(rows) == LIMIT else None

    data = get(f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true")
    if not isinstance(data, dict) or not isinstance(data.get("jobs"), list):
        raise ValueError("resposta inválida")
    rows = data["jobs"]
    if data.get("meta", {}).get("total", len(rows)) != len(rows):
        raise ValueError("total inconsistente")
    return rows, None
