#!/usr/bin/env python3
"""Offline checks of tools/fetch.py: paging, acceptance guards and retries.

No network: urlopen, get_json and time.sleep are stubbed.

    python3 tests/test_fetch.py
"""
from __future__ import annotations

import datetime as dt
import email.utils
import http.client
import io
import json
import sys
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import fetch  # noqa: E402

failures = []


def check(cond: bool, msg: str) -> None:
    print(("ok    " if cond else "FAIL  ") + msg)
    if not cond:
        failures.append(msg)


fetch.time.sleep = lambda s: None  # no real waiting in the test
DB = {"id": "t", "endpoint": "things"}


def pages(items: list[dict], size: int, total: int | None = None, moved_on: int | None = None):
    """A get_json stub serving `items` in pages of `size`."""
    n_pages = -(-len(items) // size)

    def get(url: str) -> dict:
        page = int(url.split("page=")[1].split("&")[0])
        tot = total if total is not None else len(items)
        if moved_on is not None and page == moved_on:
            tot += 1
        return {"page": page, "totalPages": n_pages, "totalItems": tot,
                "items": items[(page - 1) * size: page * size]}
    return get


def raises(fn, msg: str) -> None:
    try:
        fn()
    except fetch.FetchError as exc:
        check(True, f"{msg} ({str(exc)[:70]})")
        return
    check(False, msg)


recs = [{"id": i} for i in (5, 3, 1, 4, 2)]
real_get = fetch.get_json
fetch.get_json = pages(recs, 2)
got = fetch.fetch_database(DB)
check([r["id"] for r in got] == [1, 2, 3, 4, 5], "a three-page fetch returns every record by id")
fetch.get_json = pages(recs, 2, moved_on=3)
raises(lambda: fetch.fetch_database(DB), "totalItems moving while paging is refused")
fetch.get_json = pages(recs[:4], 2, total=5)
raises(lambda: fetch.fetch_database(DB), "a short fetch is refused")
fetch.get_json = pages(recs[:4] + [{"id": 5}, {"id": 5}], 2)
raises(lambda: fetch.fetch_database(DB), "a repeated id is refused")
fetch.get_json = real_get


class Body(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def urlopen_sequence(steps):
    """A urlopen stub: each step is an exception to raise or a dict to serve."""
    calls = []

    def urlopen(req, timeout=None):
        calls.append(req.full_url)
        step = steps[len(calls) - 1]
        if isinstance(step, BaseException):
            raise step
        if step == "truncated":
            class Short(Body):
                def read(self, *a):
                    raise http.client.IncompleteRead(b"{", 10)
            return Short(b"")
        return Body(json.dumps(step).encode())
    return urlopen, calls


def http_error(code: int, retry_after: str | None = None) -> urllib.error.HTTPError:
    headers = http.client.HTTPMessage()
    if retry_after:
        headers["Retry-After"] = retry_after
    return urllib.error.HTTPError("https://x", code, "err", headers, io.BytesIO(b""))


real_urlopen = fetch.urllib.request.urlopen
fetch.urllib.request.urlopen, calls = urlopen_sequence([http_error(503), {"ok": 1}])
check(fetch.get_json("https://x/a") == {"ok": 1} and len(calls) == 2, "a 503 is retried")
fetch.urllib.request.urlopen, calls = urlopen_sequence([http_error(400), {"ok": 1}])
raises(lambda: fetch.get_json("https://x/b"), "a 400 is not retried")
check(len(calls) == 1, "a 400 makes exactly one request")
fetch.urllib.request.urlopen, calls = urlopen_sequence(["truncated", {"ok": 2}])
check(fetch.get_json("https://x/c") == {"ok": 2}, "a body cut short is retried")
later = email.utils.format_datetime(dt.datetime.now(dt.timezone.utc) + dt.timedelta(seconds=30),
                                    usegmt=True)
fetch.urllib.request.urlopen, calls = urlopen_sequence([http_error(429, later), {"ok": 3}])
check(fetch.get_json("https://x/d") == {"ok": 3}, "a 429 with an HTTP-date Retry-After is retried")
fetch.urllib.request.urlopen, calls = urlopen_sequence([http_error(500)] * 3)
raises(lambda: fetch.get_json("https://x/e", tries=3), "repeated 500s end in FetchError")
fetch.urllib.request.urlopen = real_urlopen

check(fetch.retry_after("7", 2.0) == 7.0, "Retry-After seconds are honoured")
check(25 <= fetch.retry_after(later, 2.0) <= 30, "Retry-After HTTP-date gives the seconds left")
check(fetch.retry_after("soon", 2.0) == 2.0, "an unparseable Retry-After falls back")
check(fetch.retry_after(None, 2.0) == 2.0, "no Retry-After falls back")

if failures:
    raise SystemExit(1)
print("fetch checks passed")
