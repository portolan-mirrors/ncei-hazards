#!/usr/bin/env python3
"""Behaviour of tools/build_data.py on tiny synthetic API records.

No network and no tiles. Checks that coded columns are decoded with NCEI's
wording, multi-code agents are split and joined, a seen-but-undocumented code
gets its explicit label, an unknown code or an unknown API field stops the
build, a record with half a coordinate keeps a null geometry and is listed,
an out-of-range coordinate stops the build, the record hash ignores record
and key order, and a directory name with an apostrophe is quoted safely.

    python3 tests/test_build.py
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

import importlib.util

if importlib.util.find_spec("duckdb") is None:
    print("skip: duckdb not installed (pip install -r requirements.txt)")
    raise SystemExit(0)

import build_data as bd  # noqa: E402
import hazel  # noqa: E402

errors: list[str] = []


def ok(cond: bool, msg: str) -> None:
    print(("ok    " if cond else "FAIL  ") + msg)
    if not cond:
        errors.append(msg)


# Styles are checked against the real data elsewhere (test_layout); a
# synthetic table cannot hold every class, so this test drops them.
VOLC = copy.deepcopy(hazel.BY_ID["volcanic-eruptions"])
VOLC["styles"] = []
RUNUP = copy.deepcopy(hazel.BY_ID["tsunami-runups"])
RUNUP["styles"] = []

VOLC_RECORDS = [
    {"id": 1, "year": -4360, "name": "A", "latitude": 10.0, "longitude": 20.0, "agent": "P,W",
     "timeErupt": "D1", "deathsAmountOrderTotal": 4, "publish": False},
    {"id": 2, "year": 1815, "month": 4, "day": 10, "name": "B", "latitude": -8.25,
     "longitude": 118.0, "agent": "?", "vei": 7, "damageAmountOrder": 2},
    {"id": 3, "year": 2026, "month": 1, "name": "C", "latitude": 0.0, "longitude": 0.0},
]
RUNUP_RECORDS = [
    {"id": 7, "year": 2004, "tsunamiEventId": 1, "doubtful": "n", "typeMeasurementId": 0,
     "latitude": 5.0},
    {"id": 8, "year": 2004, "tsunamiEventId": 1, "doubtful": "m", "typeMeasurementId": 5,
     "latitude": 5.5, "longitude": 95.3, "firstMotion": "R", "regionCode": 74},
]


def run(db: dict, records: list, tmp: Path) -> dict:
    raw = tmp / f"{db['id']}.json"
    raw.write_text(json.dumps(records))
    con = bd.connect("1GB")
    return bd.build_one(con, db, raw, tmp / "out", tiles=False), con


def must_fail(db: dict, records: list, tmp: Path, msg: str) -> None:
    try:
        run(db, records, tmp)
    except SystemExit as exc:
        ok("guard failed" in str(exc), f"{msg} ({str(exc)[:80]})")
        return
    ok(False, msg)


with tempfile.TemporaryDirectory() as t:
    tmp = Path(t) / "it's here"
    tmp.mkdir()
    rep, con = run(VOLC, VOLC_RECORDS, tmp)
    out = tmp / "out" / "volcanic-eruptions" / "volcanic-eruptions.parquet"
    rows = {r[0]: r[1:] for r in con.execute(
        f"SELECT id, agentLabel, timeEruptLabel, deathsAmountOrderTotalLabel, "
        f"damageAmountOrderLabel, geometry IS NULL FROM read_parquet({bd.lit(out)})").fetchall()}
    ok(rows[1][0] == hazel.AGENT["codes"]["P"] + "; " + hazel.AGENT["codes"]["W"],
       "a multi-code agent is decoded and joined with '; '")
    ok(rows[2][0] == "Undocumented code ?", "the undocumented agent ? gets an explicit label")
    ok(rows[1][1] == "Last known eruption 1964 or later", "timeErupt D1 is decoded")
    ok(rows[1][2] == "Very Many (~1001 or more people)", "a people code is decoded")
    ok(rows[2][3] == "Moderate (~$1 to $5 million)", "a damage code is decoded")
    ok(rows[3][0] is None and rows[3][2] is None, "a null code gives a null label")
    ok(rep["rows"] == 3 and rep["null_geometry"] == 0, "three located rows")
    ok(rep["first_year"] == -4360 and rep["last_date"] == "2026-01-01",
       "first year and last date, BC years included")
    names = [c for c, _ in rep["columns"]]
    ok(names[-2:] == ["geometry", "bbox"] and "latitude" not in names,
       "geometry and bbox replace latitude and longitude")
    ok(names.index("agentLabel") == names.index("agent") + 1, "each label follows its code")

    rep, con = run(RUNUP, RUNUP_RECORDS, tmp)
    out = tmp / "out" / "tsunami-runups" / "tsunami-runups.parquet"
    got = dict(con.execute(f"SELECT id, typeMeasurementIdLabel FROM read_parquet({bd.lit(out)})")
               .fetchall())
    ok(got[7] == "Undocumented code 0", "measurement type 0 is kept as undocumented")
    ok(rep["half_coordinate_ids"] == [7] and rep["null_geometry"] == 1,
       "a record with only a latitude keeps a null geometry and is listed")
    region = con.execute(f"SELECT regionCodeLabel FROM read_parquet({bd.lit(out)}) "
                         "WHERE id = 8").fetchone()[0]
    ok(region == "Caribbean Sea and Bermuda", "runups use the runup region list")

    bad = copy.deepcopy(VOLC_RECORDS)
    bad[0]["newField"] = 1
    must_fail(VOLC, bad, tmp, "an API field the schema does not describe stops the build")
    bad = copy.deepcopy(VOLC_RECORDS)
    bad[0]["timeErupt"] = "D9"
    must_fail(VOLC, bad, tmp, "a code outside NCEI's list stops the build")
    bad = copy.deepcopy(VOLC_RECORDS)
    bad[0]["latitude"] = 95.0
    must_fail(VOLC, bad, tmp, "an out-of-range latitude stops the build")
    bad = copy.deepcopy(VOLC_RECORDS)
    bad[1]["id"] = 1
    must_fail(VOLC, bad, tmp, "a repeated id stops the build")

    styled = copy.deepcopy(hazel.BY_ID["volcanic-eruptions"])
    must_fail(styled, VOLC_RECORDS, tmp, "a style class absent from the data stops the build")

shuffled = [dict(reversed(list(r.items()))) for r in reversed(VOLC_RECORDS)]
ok(bd.records_sha256(VOLC_RECORDS) == bd.records_sha256(shuffled),
   "the record hash ignores record and key order")
changed = copy.deepcopy(VOLC_RECORDS)
changed[0]["deathsTotal"] = 1
ok(bd.records_sha256(VOLC_RECORDS) != bd.records_sha256(changed), "a changed value changes the hash")

# Promotion: the marker stays when moving the built files in stops part-way,
# and tools/upload_data.py refuses the publish dir; a full build clears it.
work = Path(tempfile.mkdtemp())
real = (bd.build_one, bd.REPORT, bd.connect, Path.replace)


def fake_build(con, db, raw, staging):
    (staging / db["id"]).mkdir(parents=True, exist_ok=True)
    for ext in ("parquet", "pmtiles"):
        (staging / db["id"] / f"{db['id']}.{ext}").write_text(ext)
    return {"rows": 1}


def failing_replace(self, target):
    if Path(target).suffix == ".pmtiles":
        raise OSError("disk full")
    return real[3](self, target)


try:
    bd.build_one, bd.REPORT, bd.connect = fake_build, work / "report.json", lambda mem: None
    argv = sys.argv
    sys.argv = ["build_data.py", "--work", str(work), "--only", "earthquakes"]
    Path.replace = failing_replace
    try:
        bd.main()
        ok(False, "a failed promotion raises")
    except OSError:
        pass
    Path.replace = real[3]
    marker = work / "publish" / bd.MARKER
    ok(marker.exists(), "an interrupted promotion leaves the marker")
    ok(f'"{bd.MARKER}"' in (ROOT / "tools" / "upload_data.py").read_text(),
       "tools/upload_data.py refuses a publish dir with the same marker")
    sys.argv = ["build_data.py", "--work", str(work), "--only", "volcanic-eruptions"]
    bd.main()
    ok(json.loads(marker.read_text()) == ["earthquakes"],
       "a build of another database keeps the interrupted one in the marker")
    sys.argv = ["build_data.py", "--work", str(work), "--only", "earthquakes"]
    bd.main()
    ok(not marker.exists(), "rebuilding the interrupted database clears the marker")
    ok((work / "publish" / "earthquakes" / "earthquakes.pmtiles").read_text() == "pmtiles",
       "a complete build moves every file in")
finally:
    sys.argv = argv
    bd.build_one, bd.REPORT, bd.connect, Path.replace = real
    shutil.rmtree(work, ignore_errors=True)

if errors:
    raise SystemExit(1)
print("build behaviour checks passed")
