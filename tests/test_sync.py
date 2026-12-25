#!/usr/bin/env python3
"""Offline checks of tools/sync.py: change detection, the state file, the
archive step and the rollback.

No network: downloads and the run itself are stubbed; the probe runs in the
scheduled workflow.

    python3 tests/test_sync.py
"""
from __future__ import annotations

import copy
import json
import shutil
import sys
import tempfile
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
want_docs = {f"iso-{d['iso']}" for d in hazel.DATABASES} | {"iso-codes-G02151"} | {
    f"descriptor-{k}" for k in sync.DESCRIPTOR_KEYS} | set(sync.label_documents())
check(set(state["documents"]) == want_docs, "every ISO record and descriptor is tracked")

docs = state["documents"]
check(sync.compare_documents(docs, copy.deepcopy(docs)) == ([], [], []),
      "identical documents: no change")
tracked = {k for k in docs if k.startswith("labels-")}
check(tracked == set(sync.label_documents()), "upstream.json tracks a label hash for every code list")
# A label edited in tools/hazel.py waits for the next sync, which relabels;
# it is a notice here, not a failure, so CI stays green until the sync runs.
pending = sorted(k for k, v in sync.label_documents().items()
                 if docs.get(k, {}).get("sha256") != v["sha256"])
if pending:
    print(f"note  labels edited since the last sync, relabelled by the next one: {pending}")
new = copy.deepcopy(docs)
new["descriptor-effect/damage"]["sha256"] = "0" * 64
check(sync.compare_documents(docs, new) == (["descriptor-effect/damage"], [], []),
      "a changed descriptor is reported for review")
new = copy.deepcopy(docs)
new["iso-G02151"]["sha256"] = "0" * 64
check(sync.compare_documents(docs, new) == ([], ["iso-G02151"], []),
      "a changed ISO record is a metadata change")

new = copy.deepcopy(docs)
new["iso-codes-G02151"]["sha256"] = "0" * 64
check(sync.compare_documents(docs, new) == (["iso-codes-G02151"], [], []),
      "a changed code list inside an ISO record is reported for review")
check(sync.decoding(["iso-codes-G02151"]) == ["tsunami-runups"],
      "the ISO code lists of G02151 relabel the runups")
check(sync.decoding(["descriptor-effect/damage"]) == ids,
      "the damage descriptor relabels every database")
check(not any(k.startswith(("iso-codes-G10147", "iso-codes-G012153")) for k in docs),
      "ISO records no list quotes are tracked as metadata only")
new = copy.deepcopy(docs)
new["labels-help:runup"]["sha256"] = "0" * 64
check(sync.compare_documents(docs, new) == ([], [], ["labels-help:runup"]),
      "an edited label in tools/hazel.py is a relabel, not a review stop")
check(sync.decoding(["labels-help:runup"], new) == ["tsunami-runups"],
      "an edited help:runup label relabels the runups")

XML = """<gmi:MI_Metadata xmlns:gmi="http://www.isotc211.org/2005/gmi"
  xmlns:gco="http://www.isotc211.org/2005/gco"><gmi:MI_RangeElementDescription>
  <gmi:name><gco:CharacterString>First Motion</gco:CharacterString></gmi:name>
  <gmi:rangeElement><gco:Record><gco:CharacterString>R = Rise</gco:CharacterString></gco:Record>
  </gmi:rangeElement>{more}</gmi:MI_RangeElementDescription>
  <gmi:dateStamp>{date}</gmi:dateStamp></gmi:MI_Metadata>"""
FALL = ("<gmi:rangeElement><gco:Record><gco:CharacterString>F = Fall</gco:CharacterString>"
        "</gco:Record></gmi:rangeElement>")
a = sync.iso_code_lists(XML.format(more=FALL, date="2025").encode())
check(a == [["First Motion", ["R = Rise", "F = Fall"]]], "ISO code lists are read with their name")
check(sync.iso_code_lists(XML.format(more=FALL, date="2025").encode(), {"First Motion", "Gone"}) ==
      [["First Motion", ["R = Rise", "F = Fall"]], ["Gone", None]],
      "only the quoted ISO lists are kept, and a missing one shows as None")
check(sync.digest(a) == sync.digest(sync.iso_code_lists(XML.format(more=FALL, date="2026").encode())),
      "an ISO edit outside the code lists leaves their hash alone")
check(sync.digest(a) != sync.digest(sync.iso_code_lists(XML.format(more="", date="2025").encode())),
      "a removed code changes the code-list hash")
try:
    sync.iso_code_lists(b"<gmi:MI_Metadata")
    check(False, "a cut-short ISO record raises ValueError, so fetch.get retries it")
except ValueError:
    check(True, "a cut-short ISO record raises ValueError, so fetch.get retries it")

labels = " ".join(v for cl in sync.CODE_LISTS if cl["source"].startswith("help:")
                  for v in cl["codes"].values())
check(sync.help_labels_missing(labels.upper()) == [], "help labels are matched without case")
missing = sync.help_labels_missing(labels.replace("Status unknown", "Unknown status"))
check(missing == ["help:tsunami -1: Status unknown"], "a reworded help label is reported")

# archive_current, with the catalog and the bucket replaced by a temp dir.
tmp = Path(tempfile.mkdtemp())
try:
    real = (sync.CATALOG, sync.download, sync.build_data.table_hash, sync.build_data.connect)
    cid = "earthquakes"
    (tmp / "catalog" / cid).mkdir(parents=True)
    want = "1220" + "a" * 64
    (tmp / "catalog" / cid / "collection.json").write_text(
        json.dumps({"assets": {"data": {"file:checksum": want}}}))
    sync.CATALOG = tmp / "catalog"
    sync.build_data.connect = lambda mem: None
    served = {}

    def fake_download(url, dest):
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(url)
        return served.get(url.rsplit("/", 1)[-1])
    sync.download = fake_download
    sync.build_data.table_hash = lambda con, p: "rebuilt" if p.name == "new.parquet" else (
        "rebuilt" if served.get("rows") == "rebuilt" else "old")
    stage, rebuilt = tmp / "stage", tmp / "new.parquet"

    served = {f"{cid}.parquet": want}
    got = sync.archive_current(cid, "L", stage, rebuilt)
    check(got == stage / cid / "versions" / "L.parquet", "a checksum match is archived")
    served = {f"{cid}.parquet": "1220" + "b" * 64, "rows": "rebuilt", "L.parquet": want}
    check(sync.archive_current(cid, "L", stage, rebuilt).exists(),
          "a bucket already serving the rebuilt rows resumes from the uploaded archive")
    for name, srv in (("an unexpected object", {f"{cid}.parquet": "1220" + "c" * 64}),
                      ("a resume with a wrong archive", {f"{cid}.parquet": "1220" + "b" * 64,
                                                         "rows": "rebuilt", "L.parquet": None})):
        served = srv
        try:
            sync.archive_current(cid, "L", stage, rebuilt)
            check(False, f"{name} in the bucket stops the run")
        except SystemExit:
            check(True, f"{name} in the bucket stops the run")
finally:
    sync.CATALOG, sync.download, sync.build_data.table_hash, sync.build_data.connect = real
    shutil.rmtree(tmp, ignore_errors=True)

# The rollback: a run that fails part-way restores every file it may write.
before = {p: p.read_bytes() for p in sync.generated_files() + [sync.REPORT, sync.UPSTREAM]
          if p.exists()}
real_run, real_docs, real_bundle, real_fetch = (sync.run, sync.documents, sync.app_bundle,
                                                sync.fetch.fetch_database)


def failing_run(*a, **k):
    for p in before:
        p.write_bytes(b"half-written")
    (sync.CATALOG / "earthquakes" / "styles" / "stray.json").write_text("{}")
    raise RuntimeError("stop part-way")


wtmp = Path(tempfile.mkdtemp())
try:
    sync.run = failing_run
    sync.documents = lambda: state["documents"]
    sync.app_bundle = lambda: ("bundle", labels)
    sync.fetch.fetch_database = lambda db: [{"id": 1}]
    argv, sys.argv = sys.argv, ["sync.py", "--work", str(wtmp), "--only", "earthquakes"]
    try:
        sync.main()
        check(False, "a failed run raises")
    except RuntimeError:
        pass
    finally:
        sys.argv = argv
    check(all(p.read_bytes() == b for p, b in before.items()),
          "a failed run restores the state files and the generated catalog byte for byte")
    stray = sync.CATALOG / "earthquakes" / "styles" / "stray.json"
    check(stray.exists(), "the rollback deletes only files it knows it generates")
    stray.unlink(missing_ok=True)
finally:
    for p, b in before.items():
        if p.read_bytes() != b:
            p.write_bytes(b)
    sync.run, sync.documents, sync.app_bundle, sync.fetch.fetch_database = (
        real_run, real_docs, real_bundle, real_fetch)
    shutil.rmtree(wtmp, ignore_errors=True)

# main() through the review stop and its acceptance, with run() stubbed.
calls = []
real_run, real_docs, real_bundle, real_fetch = (sync.run, sync.documents, sync.app_bundle,
                                                sync.fetch.fetch_database)


def main_with(documents, *args):
    calls.clear()
    sync.documents = lambda: documents
    argv, sys.argv = sys.argv, ["sync.py", "--work", str(wtmp2)] + list(args)
    try:
        return sync.main()
    except SystemExit as exc:
        return f"exit: {str(exc)[:40]}"
    finally:
        sys.argv = argv


wtmp2 = Path(tempfile.mkdtemp())
saved_state = sync.UPSTREAM.read_bytes()
try:
    sync.run = lambda work, old, docs, changed, *a: calls.append(sorted(changed)) or 0
    sync.app_bundle = lambda: ("bundle", labels)
    sync.fetch.fetch_database = lambda db: [{"id": 1}]
    fake_state = copy.deepcopy(state)
    for cid in ids:
        fake_state["databases"][cid]["records_sha256"] = sync.build_data.records_sha256([{"id": 1}])
    sync.UPSTREAM.write_text(json.dumps(fake_state))
    check(main_with(state["documents"]) == 0 and calls == [], "nothing changed: no run")
    moved = copy.deepcopy(state["documents"])
    moved["iso-codes-G02151"]["sha256"] = "0" * 64
    check(main_with(moved) == 2 and calls == [], "a changed ISO code list stops with exit 2")
    check(main_with(moved, "--accept-codes") == 0 and calls == [["tsunami-runups"]],
          "--accept-codes rebuilds the database that decodes it")
    damage = copy.deepcopy(state["documents"])
    damage["descriptor-effect/damage"]["sha256"] = "0" * 64
    check(str(main_with(damage, "--accept-codes", "--only", "earthquakes")).startswith("exit"),
          "--accept-codes with --only refuses to leave databases unrelabelled")
    relabelled = copy.deepcopy(state["documents"])
    relabelled["labels-help:volcano"]["sha256"] = "0" * 64
    check(main_with(relabelled) == 0 and calls == [["volcanic-eruptions"]],
          "an edited hazel.py label relabels without --accept-codes")
    check(main_with(state["documents"], "--dry-run") == 0 and calls == [], "a dry run never runs")
finally:
    sync.UPSTREAM.write_bytes(saved_state)
    sync.run, sync.documents, sync.app_bundle, sync.fetch.fetch_database = (
        real_run, real_docs, real_bundle, real_fetch)
    shutil.rmtree(wtmp2, ignore_errors=True)

check(sync.version_label("2026-12-25T03:00:00Z") == "2026-12-25T030000Z",
      "archive labels keep the time of day and drop colons")
gen = sync.generated_files()
check(all(p.name != "AGENTS.md" for p in gen), "a rollback never touches a hand-written AGENTS.md")
check(len(gen) == len(set(gen)), "no generated file is listed twice")

if failures:
    raise SystemExit(1)
print("sync checks passed")
