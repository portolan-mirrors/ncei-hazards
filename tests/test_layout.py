#!/usr/bin/env python3
"""Layout, item-mirror and style gates for every collection.

1. The root links exactly the four databases in tools/hazel.py.
2. Each collection holds one GeoParquet file, so it exposes it as a
   collection-level `data` asset with no items (PORTO-CORE-017, rashid
   PTL-COL-001), and is exempt from the items.parquet rule. A collection that
   gains item links MUST also publish an `items.parquet` stac-geoparquet
   mirror with role `collection-mirror` (PORTO-FMT-040, PORTO-FMT-041); the
   test fails if one is missing.
3. Each collection has one PMTiles link with layers, exactly one default
   style, a thumbnail, and the ISO metadata asset.
4. The style assets are exactly the styles in tools/hazel.py, with the
   default role where it says so. Every `match` value of every style occurs
   in its column, as tools/build_data.py measured it (tools/build_report.json),
   and every styled column is in the PMTiles column list (the legend rule).

    python3 tests/test_layout.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import hazel  # noqa: E402

failures = []


def fail(msg: str) -> None:
    failures.append(msg)
    print(f"FAIL  {msg}")


report = json.loads((ROOT / "tools" / "build_report.json").read_text())
root = json.loads((ROOT / "catalog" / "catalog.json").read_text())
children = [(ROOT / "catalog" / link["href"]).resolve()
            for link in root["links"] if link["rel"] == "child"]
expected = [(ROOT / "catalog" / d["id"] / "collection.json").resolve() for d in hazel.DATABASES]
if sorted(children) != sorted(expected) or len(set(children)) != len(children):
    fail(f"root child links {children} are not exactly {expected}")

for db in hazel.DATABASES:
    cid = db["id"]
    path = next((c for c in children if c.parent.name == cid), None)
    if path is None or not path.exists():
        fail(f"{cid}: no collection.json reachable from the root catalog")
        continue
    coll = json.loads(path.read_text())
    if coll.get("id") != cid:
        fail(f"{path}: id {coll.get('id')!r}, expected {cid!r}")
    assets = coll["assets"]
    items = [link for link in coll["links"] if link["rel"] == "item"]
    data = [k for k, a in assets.items() if "data" in a.get("roles", [])]
    if items:
        mirror = [a for a in assets.values() if "collection-mirror" in a.get("roles", [])
                  and a["href"].endswith("items.parquet")]
        if not mirror:
            fail(f"{cid}: has {len(items)} items but no items.parquet collection-mirror asset")
    elif data != ["data"]:
        fail(f"{cid}: a single-file collection needs exactly one collection-level data asset, "
             f"has {data}")
    for sub in (ROOT / "catalog" / cid).iterdir():
        if sub.is_dir() and sub.name != "styles":
            fail(f"{cid}: unexpected directory {sub.name} (an item directory needs items.parquet)")

    pm = [link for link in coll["links"] if link["rel"] == "pmtiles"]
    if len(pm) != 1 or pm[0].get("pmtiles:layers") != [cid]:
        fail(f"{cid}: needs one pmtiles link with pmtiles:layers [{cid!r}]")
    defaults = [k for k, a in assets.items() if {"style", "default"} <= set(a.get("roles", []))]
    if len(defaults) != 1:
        fail(f"{cid}: {len(defaults)} default styles")
    for key in ("thumbnail", "iso-metadata", "pmtiles"):
        if key not in assets:
            fail(f"{cid}: no {key} asset")

    rep = report[cid]
    if assets["data"].get("table:row_count") != rep["rows"]:
        fail(f"{cid}: table:row_count {assets['data'].get('table:row_count')} != build {rep['rows']}")
    styles = {k: a for k, a in assets.items() if "style" in a.get("roles", [])}
    want = {f"style-{st['id']}" for st in db["styles"]}
    if set(styles) != want:
        fail(f"{cid}: style assets {sorted(styles)}, expected {sorted(want)}")
    for st in db["styles"]:
        asset = styles.get(f"style-{st['id']}")
        if asset is None:
            continue
        if asset["href"] != f"./styles/{st['id']}.json":
            fail(f"{cid}/{st['id']}: style asset href {asset['href']}")
        if ("default" in asset["roles"]) != bool(st.get("default")):
            fail(f"{cid}/{st['id']}: default role does not match tools/hazel.py")
        style = json.loads((path.parent / asset["href"]).read_text())
        if style["sources"][cid]["url"] != f"pmtiles://../{cid}.pmtiles":
            fail(f"{cid}/{st['id']}: source url {style['sources'][cid]['url']}")
        main = [layer for layer in style["layers"] if layer["id"] == st["id"]]
        if len(main) != 1 or main[0]["type"] != "circle":
            fail(f"{cid}/{st['id']}: needs one circle layer named {st['id']}")
            continue
        expr = main[0]["paint"]["circle-color"]
        if expr[0] != st["kind"] or expr[1] != ["get", st["column"]]:
            fail(f"{cid}/{st['id']}: circle-color is not a {st['kind']} on {st['column']}")
            continue
        if st["column"] not in rep["tile_columns"]:
            fail(f"{cid}/{st['id']}: {st['column']} is not in the PMTiles")
        if st["kind"] == "match":
            labels = expr[2:-1:2]
            present = {v for v, _n in rep["profiles"][st["column"]] if v is not None}
            for lb in labels:
                if lb not in present:
                    fail(f"{cid}/{st['id']}: legend lists {lb!r}, which the data does not have")
        else:
            stops = expr[3::2]
            if stops != sorted(stops):
                fail(f"{cid}/{st['id']}: step stops are not ascending")
    print(f"ok    {cid}")

if failures:
    raise SystemExit(1)
print("layout, item-mirror and style gates passed")
