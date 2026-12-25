#!/usr/bin/env python3
"""Offline checks of tools/sync.py's change detection and state file.

No network: the probe itself runs in the scheduled workflow.

    python3 tests/test_sync.py
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import hazel  # noqa: E402
import sync  # noqa: E402

state = json.loads((ROOT / "tools" / "upstream.json").read_text())
report = json.loads((ROOT / "tools" / "build_report.json").read_text())
failures = []


def check(cond: bool, msg: str) -> None:
    print(("ok    " if cond else "FAIL  ") + msg)
    if not cond:
        failures.append(msg)


for key in ("databases", "documents", "checked"):
    check(key in state, f"upstream.json has {key}")
ids = [d["id"] for d in hazel.DATABASES]
check(sorted(state["databases"]) == sorted(ids), "upstream.json tracks every database")
for cid in ids:
    s = state["databases"].get(cid, {})
    check(len(s.get("records_sha256", "")) == 64 and s.get("synced"), f"{cid}: hash and sync time")
    check(s.get("records_sha256") == report[cid]["records_sha256"],
          f"{cid}: upstream.json and build_report.json describe the same records")
    check(s.get("rows") == report[cid]["rows"], f"{cid}: same row count in both state files")
want_docs = {f"iso-{d['iso']}" for d in hazel.DATABASES} | {
    f"descriptor-{k}" for k in sync.DESCRIPTOR_KEYS}
check(set(state["documents"]) == want_docs, "every ISO record and descriptor is tracked")

docs = state["documents"]
check(sync.compare_documents(docs, copy.deepcopy(docs)) == ([], []), "identical documents: no change")
new = copy.deepcopy(docs)
new["descriptor-effect/damage"]["sha256"] = "0" * 64
check(sync.compare_documents(docs, new) == (["descriptor-effect/damage"], []),
      "a changed descriptor is reported for review")
new = copy.deepcopy(docs)
new["iso-G02151"]["sha256"] = "0" * 64
check(sync.compare_documents(docs, new) == ([], ["iso-G02151"]),
      "a changed ISO record is a metadata change")

check(sync.version_label("2026-12-25T03:00:00Z") == "2026-12-25T030000Z",
      "archive labels keep the time of day and drop colons")
gen = sync.generated_files()
check(all(p.name != "AGENTS.md" for p in gen), "a rollback never touches a hand-written AGENTS.md")
check(len(gen) == len(set(gen)), "no generated file is listed twice")

if failures:
    raise SystemExit(1)
print("sync checks passed")
