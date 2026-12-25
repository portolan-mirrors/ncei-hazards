#!/usr/bin/env python3
"""Build one GeoParquet and one PMTiles per HazEL database.

    python3 tools/build_data.py --work ../ncei-hazards-work [--only earthquakes,...] [--fetch]

Reads <work>/raw/<id>.json (the API records, as tools/fetch.py writes them;
--fetch pages the API first) and, per database:

1. Loads the records with the fixed schema in tools/hazel.py. A key the
   schema does not know stops the build: NCEI added a field, and it needs a
   description before it is published.
2. Decodes every coded column into a `<column>Label` column with NCEI's
   wording. A code outside NCEI's list stops the build, except the codes
   tools/hazel.py records as seen-but-undocumented.
3. Turns latitude/longitude into a point `geometry` (OGC:CRS84). Records with
   no coordinates are kept with a null geometry, so every id still joins.
4. Writes GeoParquet 1.1 with a bbox covering column, Hilbert-ordered (rows
   without a location last, then by id), zstd, and checks it with gpio.
5. Checks every `match` branch of the styles against the decoded values (the
   legend rule), then tiles a column subset to PMTiles with tippecanoe.

Files are built in a private staging directory and moved to
<work>/publish/<id>/<id>.{parquet,pmtiles} only after every requested
database passed. tools/build_report.json records, per database, the row and
null-geometry counts, the hash of the API records, an order-independent row
hash of the GeoParquet, the extents, the columns and the value profiles that
tools/make_catalog.py and tools/sync.py read.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import hazel  # noqa: E402

import duckdb  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "tools" / "build_report.json"
MARKER = ".promotion-incomplete"

# Every point at every zoom (-r1) by default, so no event disappears from the
# map at a low zoom. A database may set "base_zoom" in tools/hazel.py: below
# it tippecanoe keeps a thinned sample (drop rate 2.5 per zoom), and from it
# up every point is present. The runups need this to keep the zoom-0 tile
# well under 1 MB.
TIPPECANOE_ARGS = ["-Z0", "-z9", "--no-feature-limit", "--no-tile-size-limit"]
TILE_MAXZOOM = 9


def lit(value) -> str:
    """A SQL string literal."""
    return "'" + str(value).replace("'", "''") + "'"


def q(name: str) -> str:
    """A quoted SQL identifier."""
    return '"' + name.replace('"', '""') + '"'


def check(cond: bool, msg: str) -> None:
    if not cond:
        raise SystemExit(f"guard failed: {msg}")


def records_sha256(records: list[dict]) -> str:
    """Hash of the API records, independent of key and record order."""
    canon = json.dumps(sorted(records, key=lambda r: r["id"]), sort_keys=True,
                       separators=(",", ":"))
    return hashlib.sha256(canon.encode()).hexdigest()


def file_multihash(path: Path) -> str:
    """sha2-256 multihash of a file, as file:checksum holds it."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return "1220" + h.hexdigest()


def connect(memory: str = "8GB"):
    con = duckdb.connect()
    con.execute(f"SET memory_limit={lit(memory)}")
    con.execute("INSTALL spatial; LOAD spatial")
    con.execute("SET geometry_always_xy = true")
    return con


def table_hash(con, path: Path) -> str:
    """Order-independent hash of a GeoParquet's rows, geometry normalized
    (automated-catalog-updates skill)."""
    return con.execute(f"""
        SELECT sum(hash(t)::HUGEINT)::VARCHAR || ':' || count(*)
        FROM (SELECT * EXCLUDE (bbox) REPLACE (ST_AsWKB(ST_Normalize(geometry)) AS geometry)
              FROM read_parquet({lit(path)})) t""").fetchone()[0]


def label_sql(col: str, codelist: dict) -> str:
    """SQL that decodes `col` with the code list into its label column."""
    codes = codelist["codes"]

    def case(expr: str) -> str:
        whens = " ".join(f"WHEN {lit(k) if isinstance(k, str) else k} THEN {lit(v)}"
                         for k, v in codes.items())
        undoc = " ".join(f"WHEN {lit(k) if isinstance(k, str) else k} "
                         f"THEN {lit(f'Undocumented code {k}')}"
                         for k in codelist.get("undocumented", []))
        return f"CASE {expr} {whens} {undoc} END"

    if codelist.get("multi"):
        sep = codelist["multi"]
        return (f"array_to_string(list_transform(string_split({q(col)}, {lit(sep)}), "
                f"lambda x: {case('trim(x)')}), '; ')")
    return case(q(col))


def unknown_codes(con, col: str, codelist: dict) -> list:
    known = set(codelist["codes"]) | set(codelist.get("undocumented", []))
    if codelist.get("multi"):
        vals = con.execute(f"""SELECT DISTINCT trim(unnest(string_split({q(col)},
                               {lit(codelist['multi'])}))) FROM src
                               WHERE {q(col)} IS NOT NULL""").fetchall()
    else:
        vals = con.execute(f"SELECT DISTINCT {q(col)} FROM src WHERE {q(col)} IS NOT NULL").fetchall()
    return sorted((v[0] for v in vals if v[0] not in known), key=str)


def tippecanoe_rate(db: dict) -> list[str]:
    if db.get("base_zoom") is None:
        return ["-r1"]
    return ["-B", str(db["base_zoom"]), "-r", "2.5"]


def build_one(con, db: dict, raw: Path, out_dir: Path, tiles: bool = True) -> dict:
    cid = db["id"]
    print(f"== {cid}", flush=True)
    records = json.loads(raw.read_text())
    keys = set().union(*(r.keys() for r in records)) if records else set()
    extra = sorted(keys - hazel.api_keys(db))
    check(not extra, f"{cid}: the API returns fields the schema does not describe: {extra}. "
                     "Add them to tools/hazel.py with NCEI's meaning.")
    ids = [r["id"] for r in records]
    check(len(ids) == len(set(ids)), f"{cid}: repeated ids")

    columns = {name: typ for name, typ, _ in db["columns"]}
    columns.update(latitude="DOUBLE", longitude="DOUBLE")
    spec = "{" + ", ".join(f"{lit(k)}: {lit(v)}" for k, v in columns.items()) + "}"
    con.execute(f"""CREATE OR REPLACE TABLE src AS
                    SELECT * FROM read_json({lit(raw)}, format='array', columns={spec})""")
    n = con.execute("SELECT count(*) FROM src").fetchone()[0]
    check(n == len(records), f"{cid}: loaded {n} rows from {len(records)} records")

    for col, cl in db["codes"].items():
        bad = unknown_codes(con, col, cl)
        check(not bad, f"{cid}: {col} has codes outside NCEI's list {bad}; review and add them")
    bad_xy = con.execute("""SELECT count(*) FROM src WHERE latitude NOT BETWEEN -90 AND 90
                            OR longitude NOT BETWEEN -180 AND 180""").fetchone()[0]
    check(bad_xy == 0, f"{cid}: {bad_xy} rows have an out-of-range coordinate")
    # A record with only one of the two coordinates has no location; it keeps
    # a null geometry like the records with none, and the report lists it.
    half = [r[0] for r in con.execute("""SELECT id FROM src
              WHERE (latitude IS NULL) <> (longitude IS NULL) ORDER BY id""").fetchall()]

    select = []
    for name, _typ, _desc in hazel.output_columns(db):
        if name.endswith("Label") and name[: -len("Label")] in db["codes"]:
            base = name[: -len("Label")]
            select.append(f"{label_sql(base, db['codes'][base])} AS {q(name)}")
        else:
            select.append(q(name))
    con.execute(f"""CREATE OR REPLACE TABLE out AS
                    SELECT {', '.join(select)},
                           CASE WHEN latitude IS NOT NULL AND longitude IS NOT NULL
                                THEN ST_Point(longitude, latitude) END AS geometry
                    FROM src""")

    coll = out_dir / cid
    coll.mkdir(parents=True, exist_ok=True)
    final = coll / f"{cid}.parquet"
    ext = con.execute("""SELECT min(ST_X(geometry)), min(ST_Y(geometry)),
                                max(ST_X(geometry)), max(ST_Y(geometry)) FROM out""").fetchone()
    geo = {"version": "1.1.0", "primary_column": "geometry",
           "columns": {"geometry": {
               "encoding": "WKB", "geometry_types": ["Point"],
               "bbox": [float(v) for v in ext],
               "covering": {"bbox": {k: ["bbox", k] for k in ("xmin", "ymin", "xmax", "ymax")}}}}}
    con.execute(f"""
        COPY (
          SELECT * EXCLUDE (geometry), ST_AsWKB(geometry) AS geometry,
                 CASE WHEN geometry IS NOT NULL THEN
                   struct_pack(xmin := ST_X(geometry)::DOUBLE, ymin := ST_Y(geometry)::DOUBLE,
                               xmax := ST_X(geometry)::DOUBLE, ymax := ST_Y(geometry)::DOUBLE)
                 END AS bbox
          FROM out
          ORDER BY geometry IS NULL,
                   ST_Hilbert(geometry, ST_Extent(ST_MakeEnvelope(-180, -90, 180, 90))),
                   id
        ) TO {lit(final)} (FORMAT parquet, COMPRESSION zstd, ROW_GROUP_SIZE 16384,
                        GEOPARQUET_VERSION 'NONE', KV_METADATA {{geo: {lit(json.dumps(geo))}}})""")
    if tiles:
        res = subprocess.run(["gpio", "check", "all", str(final)], capture_output=True, text=True)
        check(res.returncode == 0, f"{cid}: gpio check failed:\n{res.stdout}{res.stderr}")

    t = f"read_parquet({lit(final)})"
    null_geom = con.execute(f"SELECT count(*) FROM {t} WHERE geometry IS NULL").fetchone()[0]
    first_year, last = con.execute(f"""
        SELECT min(year), max([year, coalesce(month, 1), coalesce(day, 1)]) FROM {t}""").fetchone()
    last_date = dt.date(last[0], last[1], last[2]).isoformat()

    # Value profiles: every label column, plus each style column, so the
    # docs quote real categories and the styles can be checked.
    def profile(col: str) -> list:
        return [[v, c] for v, c in con.execute(
            f"SELECT {q(col)}, count(*) FROM {t} GROUP BY 1 ORDER BY 2 DESC, 1 NULLS LAST").fetchall()]

    prof_cols = {c for c, _, _ in hazel.output_columns(db) if c.endswith("Label")}
    prof_cols |= {s["column"] for s in db["styles"] if s["kind"] == "match"}
    profiles = {c: profile(c) for c in sorted(prof_cols)}
    for st in db["styles"]:
        if st["kind"] != "match":
            continue
        present = {v for v, _ in profiles[st["column"]]}
        missing = [v for v, _ in st["classes"] if v not in present]
        check(not missing, f"{cid}: style {st['id']} has legend classes absent from the data: "
                           f"{missing}. Fix the style in tools/hazel.py.")
    for st in db["styles"]:
        check(st["column"] in db["tile_columns"],
              f"{cid}: style {st['id']} uses {st['column']}, which is not tiled")

    stats = {}
    for st in db["styles"]:
        if st["kind"] == "step":
            col = q(st["column"])
            stats[st["column"]] = list(con.execute(
                f"SELECT count({col}), min({col}), max({col}) FROM {t}").fetchone())

    report = {
        "rows": n,
        "null_geometry": null_geom,
        "half_coordinate_ids": half,
        "records_sha256": records_sha256(records),
        "row_hash": table_hash(con, final),
        "bbox": [round(float(v), 6) for v in ext],
        "first_year": first_year,
        "last_date": last_date,
        "columns": [[r[0], r[1]] for r in con.execute(f"DESCRIBE SELECT * FROM {t}").fetchall()],
        "profiles": profiles,
        "step_stats": stats,
        "tile_columns": db["tile_columns"],
        "tile_maxzoom": TILE_MAXZOOM,
        "tile_base_zoom": db.get("base_zoom"),
    }
    print(f"   {n} rows, {null_geom} without location, hash {report['row_hash']}", flush=True)
    if not tiles:
        return report

    fgb = coll / f"{cid}.fgb"
    con.execute(f"""
        COPY (SELECT {', '.join(q(c) for c in db['tile_columns'])}, geometry
              FROM {t} WHERE geometry IS NOT NULL)
        TO {lit(fgb)} (FORMAT gdal, DRIVER 'FlatGeobuf', SRS 'EPSG:4326')""")
    subprocess.run(["tippecanoe", "-o", str(coll / f"{cid}.pmtiles"), "--force", "-q", "-l", cid,
                    *TIPPECANOE_ARGS, *tippecanoe_rate(db), str(fgb)], check=True)
    fgb.unlink()
    return report


def read_marker(marker: Path) -> set[str]:
    """The ids an interrupted promotion left; every id if unreadable."""
    if not marker.exists():
        return set()
    try:
        return set(json.loads(marker.read_text()))
    except ValueError:
        return {d["id"] for d in hazel.DATABASES}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--only", default="", help="comma-separated database ids")
    ap.add_argument("--fetch", action="store_true", help="page the API into <work>/raw first")
    ap.add_argument("--memory", default="8GB")
    args = ap.parse_args()
    work = args.work.resolve()
    ids = [d["id"] for d in hazel.DATABASES]
    only = [s for s in args.only.split(",") if s] or ids
    unknown = sorted(set(only) - set(ids))
    if unknown:
        raise SystemExit(f"unknown database id(s) {unknown}; known: {ids}")
    if args.fetch:
        subprocess.run([sys.executable, str(ROOT / "tools" / "fetch.py"), "--out",
                        str(work / "raw"), "--only", ",".join(only)], check=True)
    con = connect(args.memory)
    report = json.loads(REPORT.read_text()) if REPORT.exists() else {}
    staging = Path(tempfile.mkdtemp(prefix=".build-", dir=work))
    new = {}
    try:
        for cid in only:
            new[cid] = build_one(con, hazel.BY_ID[cid], work / "raw" / f"{cid}.json", staging)
        publish = work / "publish"
        publish.mkdir(parents=True, exist_ok=True)
        # Files are moved in one at a time. The marker lists the databases
        # whose promotion has not completed; it stays if the move or the
        # report write stops part-way, and tools/upload_data.py refuses a
        # publish dir that carries it, because it may mix two builds.
        marker = publish / MARKER
        pending = read_marker(marker) | set(new)
        marker.write_text(json.dumps(sorted(pending)) + "\n")
        for cid in new:
            dest = publish / cid
            dest.mkdir(parents=True, exist_ok=True)
            for f in (staging / cid).iterdir():
                f.replace(dest / f.name)
    finally:
        shutil.rmtree(staging, ignore_errors=True)
    report.update(new)
    REPORT.write_text(json.dumps(report, indent=1, default=str) + "\n")
    left = pending - set(new)
    if left:
        marker.write_text(json.dumps(sorted(left)) + "\n")
        print(f"{MARKER} still lists {sorted(left)}, interrupted earlier: rebuild them")
    else:
        marker.unlink()
    print(f"wrote {REPORT}")


if __name__ == "__main__":
    main()
