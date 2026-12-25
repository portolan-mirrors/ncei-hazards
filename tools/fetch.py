#!/usr/bin/env python3
"""Page politely through the NCEI HazEL API and save each database as JSON.

The HazEL hazard service serves at most 200 records a page
(``itemsPerPage`` above 200 is a 400 error). The four databases take about
230 requests in all. This client is polite to a public API:

- two requests in flight at most (``--workers``), and a short pause per worker;
- retries with exponential backoff on network errors, 429 and 5xx, honouring
  ``Retry-After``;
- a descriptive User-Agent that names the project, with no personal details.

A fetch is accepted only when the record count matches ``totalItems`` from
the first page, every id is unique, and ``totalItems`` has not moved while
paging (a publisher edit during the fetch). Otherwise it raises, and the
caller retries on the next run.

    python3 tools/fetch.py --out ../ncei-hazards-work/raw [--only earthquakes]
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import email.utils
import http.client
import json
import random
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import hazel  # noqa: E402

PAGE_SIZE = 200


class FetchError(RuntimeError):
    pass


def retry_after(value: str | None, default: float) -> float:
    """Seconds to wait from a Retry-After header: delay-seconds or an HTTP-date."""
    if not value:
        return default
    try:
        return max(0.0, float(value))
    except ValueError:
        pass
    try:
        when = email.utils.parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return default
    if when.tzinfo is None:
        when = when.replace(tzinfo=dt.timezone.utc)
    return max(0.0, (when - dt.datetime.now(dt.timezone.utc)).total_seconds())


def get(url: str, parse=lambda body: body, tries: int = 6, pause: float = 0.25,
        accept: str = "*/*", timeout: int = 60):
    """GET url with backoff and return parse(body). A parse error counts as a
    failed attempt, so a body cut short or garbled is fetched again. Retries
    429, 5xx and network errors; any other HTTP error fails at once. Raises
    FetchError after `tries`."""
    delay = 2.0
    for attempt in range(1, tries + 1):
        req = urllib.request.Request(url, headers={"User-Agent": hazel.USER_AGENT,
                                                   "Accept": accept})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                body = parse(r.read())
            time.sleep(pause)
            return body
        except urllib.error.HTTPError as exc:
            retryable = exc.code == 429 or exc.code >= 500
            if not retryable or attempt == tries:
                raise FetchError(f"{url}: HTTP {exc.code}") from exc
            wait = retry_after(exc.headers.get("Retry-After"), delay)
        except (urllib.error.URLError, TimeoutError, ConnectionError, ValueError,
                http.client.HTTPException) as exc:
            # ValueError covers a JSON or XML parse failure; HTTPException a
            # body cut short (IncompleteRead).
            if attempt == tries:
                raise FetchError(f"{url}: {exc}") from exc
            wait = delay
        time.sleep(wait + random.uniform(0, 0.5))
        delay = min(delay * 2, 60)
    raise FetchError(url)  # unreachable


def get_json(url: str, tries: int = 6, pause: float = 0.25) -> dict:
    """GET a JSON document with backoff. Raises FetchError after `tries`."""
    return get(url, json.loads, tries=tries, pause=pause, accept="application/json")


def page_url(endpoint: str, page: int) -> str:
    return f"{hazel.API}/{endpoint}?page={page}&itemsPerPage={PAGE_SIZE}"


def fetch_database(db: dict, workers: int = 2) -> list[dict]:
    """Every record of one database, sorted by id, with the count guards."""
    first = get_json(page_url(db["endpoint"], 1))
    total, pages = first["totalItems"], first["totalPages"]
    records = list(first["items"])
    with cf.ThreadPoolExecutor(max_workers=workers) as pool:
        for body in pool.map(lambda p: get_json(page_url(db["endpoint"], p)), range(2, pages + 1)):
            if body["totalItems"] != total:
                raise FetchError(f"{db['id']}: totalItems moved from {total} to "
                                 f"{body['totalItems']} while paging; retry later")
            records.extend(body["items"])
    ids = [r["id"] for r in records]
    if len(records) != total or len(set(ids)) != total:
        raise FetchError(f"{db['id']}: got {len(records)} records ({len(set(ids))} unique ids), "
                         f"the API reports {total}")
    records.sort(key=lambda r: r["id"])
    return records


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--only", default="", help="comma-separated database ids")
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()
    only = {s for s in args.only.split(",") if s}
    args.out.mkdir(parents=True, exist_ok=True)
    for db in hazel.DATABASES:
        if only and db["id"] not in only:
            continue
        t = time.time()
        records = fetch_database(db, args.workers)
        (args.out / f"{db['id']}.json").write_text(json.dumps(records, separators=(",", ":")))
        print(f"{db['id']}: {len(records)} records in {time.time() - t:.0f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
