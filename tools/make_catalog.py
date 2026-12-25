#!/usr/bin/env python3
"""Generate the STAC metadata, styles and READMEs under catalog/.

    python3 tools/make_catalog.py [--data-dir ../ncei-hazards-work/publish] [--refresh ID,ID]
                                  [--archive ID:LABEL:PATH ...]

Inputs: tools/hazel.py (schemas, code lists, styles), tools/build_report.json
(counts, extents, profiles; written by tools/build_data.py) and
tools/upstream.json (sync times and the hashes of NCEI's documents; written by
tools/sync.py).

Writes catalog/catalog.json, catalog/README.md, and per database
catalog/<id>/collection.json, README.md and styles/*.json. The AGENTS.md
files are hand-written and never touched.

file:size and file:checksum of the GeoParquet and PMTiles come from
--data-dir for the databases in --refresh (all of them when --refresh is not
given and --data-dir is); every other database keeps the values already in
its collection.json, so the metadata can be regenerated without the data.
--archive records an earlier version (role archive) of a database; earlier
version assets already in collection.json are kept.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import hazel  # noqa: E402
from build_data import file_multihash  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog"
REPORT = ROOT / "tools" / "build_report.json"
UPSTREAM = ROOT / "tools" / "upstream.json"

EXTENSIONS = [
    "https://schemas.portolan-sdi.org/portolan/v0.3.0/schema.json",
    "https://stac-extensions.github.io/file/v2.1.0/schema.json",
    "https://stac-extensions.github.io/table/v1.2.0/schema.json",
    "https://stac-extensions.github.io/scientific/v1.0.0/schema.json",
    "https://stac-extensions.github.io/web-map-links/v1.3.0/schema.json",
]
ROOT_TITLE = "NOAA NCEI global historical hazard databases"
TYPE_NAMES = {"INTEGER": "int32", "BIGINT": "int64", "DOUBLE": "float64", "VARCHAR": "string",
              "BOOLEAN": "boolean"}
NO_DATA = "#bdbdbd"


def multihash(data: bytes) -> str:
    return "1220" + hashlib.sha256(data).hexdigest()




def dump(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n")


def link(rel: str, href: str, typ: str, title: str, **extra) -> dict:
    return {"rel": rel, "href": href, "type": typ, "title": title, **extra}


def nav_links() -> list[dict]:
    """vcs, issues and hosting links, shared by every level."""
    return [
        link("vcs", hazel.REPO, "text/html", "Source repository"),
        link("issues", f"{hazel.REPO}/issues", "text/html", "Issue tracker"),
        link("about", hazel.HOSTING, "text/html", "Hosting page on Source Cooperative"),
    ]


# ------------------------------------------------------------------ styles

def style_json(db: dict, st: dict) -> dict:
    cid = db["id"]
    col = st["column"]
    if st["kind"] == "step":
        default, *stops = st["classes"]
        color = ["step", ["get", col], default[1]]
        for value, c in stops:
            color += [value, c]
    else:
        color = ["match", ["get", col]]
        for value, c in st["classes"]:
            color += [value, c]
        color.append(NO_DATA)
    radius = hazel.ZOOM_RADIUS
    return {
        "version": 8,
        "name": f"{db['short'].capitalize()}: {st['title']}",
        "metadata": {"portolan:collection": cid, "description": st["description"]},
        "sources": {cid: {"type": "vector", "url": f"pmtiles://../{cid}.pmtiles",
                          "attribution": "NOAA NCEI / World Data Service"}},
        "layers": [
            {"id": f"{st['id']}-no-value", "type": "circle", "source": cid, "source-layer": cid,
             "filter": ["!", ["has", col]],
             "paint": {"circle-color": NO_DATA, "circle-radius": radius,
                       "circle-opacity": 0.6}},
            {"id": st["id"], "type": "circle", "source": cid, "source-layer": cid,
             "filter": ["has", col],
             "paint": {"circle-color": color, "circle-radius": radius, "circle-opacity": 0.85,
                       "circle-stroke-color": "rgba(40,40,40,0.55)", "circle-stroke-width": 0.4}},
        ],
    }


def legend_text(st: dict) -> str:
    if st["kind"] == "match":
        return ", ".join(f"{v}" for v, _ in st["classes"])
    default, *stops = st["classes"]
    edges = [s[0] for s in stops]
    parts = [f"below {edges[0]}"]
    parts += [f"{a} to {b}" for a, b in zip(edges, edges[1:])]
    parts.append(f"{edges[-1]} and more")
    return ", ".join(parts)


# ------------------------------------------------------------------ text

def row_count_sentence(rep: dict) -> str:
    return (f"{rep['rows']:,} records (`table:row_count` in [collection.json](collection.json)), "
            f"{rep['null_geometry']:,} of them with no location and a null geometry")


def era(year: int) -> str:
    return f"{-year} BC" if year < 0 else f"AD {year}"


# What NCEI says each database is for (the purpose of its ISO record), and
# the uses its own caveats rule out.
USES = {
    "earthquakes": ("NCEI: \"These data are necessary for earthquake hazard assessments and "
                    "mitigation efforts\" ([ISO record](" + hazel.LANDING.format("G012153") +
                    ")). Not suited to trends in seismic activity: NCEI warns that \"it is misleading to use "
                    "the numbers of significant earthquakes\" to suggest an increase in "
                    "worldwide seismic activity, because reporting follows the written history of "
                    "each region ([NCEI caveat](" + hazel.INTRO + "#uncertainty))."),
    "tsunami-events": ("NCEI: \"These data are necessary for tsunami hazard assessments, "
                       "mitigation efforts, and warning guidance\" ([ISO record](" +
                       hazel.LANDING.format("G02151") + ")). Not suited to comparing old water heights "
                       "with recent ones at face value: NCEI notes \"it is not always clear which "
                       "reference level was used\" ([ISO record](" + hazel.LANDING.format("G02151") +
                       "))."),
    "tsunami-runups": ("NCEI: \"These data are necessary for tsunami hazard assessments, "
                       "mitigation efforts, and warning guidance\", and arrival and travel times "
                       "\"are valuable in verifying tsunami travel time models\" ([ISO record](" +
                       hazel.LANDING.format("G02151") + ")). Not suited to comparing heights "
                       "across measurement types: a tide-gauge height is half the wave height, a "
                       "runup height the elevation reached inland (see [AGENTS.md](AGENTS.md))."),
    "volcanic-eruptions": ("NCEI: \"These data are necessary for volcanic hazard assessments "
                           "and mitigation efforts\" ([ISO record](" +
                           hazel.LANDING.format("G10147") + ")). Not suited to eruption "
                           "frequency: only significant events are listed, and for \"a complete "
                           "list of current and past activity for all volcanoes on the planet "
                           "active during the last 10,000 years\" NCEI points to the Smithsonian "
                           "Global Volcanism Program (same record)."),
}
# What each database counts, for the README; NCEI's selection criteria differ.
SCOPE = {
    "earthquakes": ("Only significant earthquakes are listed (by the criteria above: deaths, "
                    "damage, great magnitude or intensity, or a tsunami), so it is not a "
                    "complete instrumental record."),
    "volcanic-eruptions": ("Only significant volcanic events are listed, most of them eruptions "
                           "and some not (`eruption` false), so it is not a complete record of "
                           "eruptions."),
    "tsunami-events": ("It lists reported tsunami sources whether or not they caused damage, "
                       "including seiches and entries NCEI marks as doubtful or erroneous; how "
                       "complete it is varies with place and period."),
    "tsunami-runups": ("It lists observations of tsunami waves whether or not they caused damage: "
                       "eyewitness reports, tide and deep-ocean gauges and field surveys; how "
                       "complete it is varies with place and period."),
}
DESCRIPTIONS = {
    "earthquakes": (
        "Earthquakes from {first} to {last} that NCEI classes as significant: each caused deaths, "
        "caused moderate damage (approximately $1 million or more), had a magnitude of 7.5 or more "
        "or a Modified Mercalli Intensity of X or more, or generated a tsunami. One point per "
        "earthquake at its epicentre, with date and time, focal depth, magnitudes, intensity, the "
        "deaths, injuries, damage and houses destroyed and damaged by the earthquake alone and in "
        "total with its tsunami or eruption, and the ids of the linked tsunami and eruption."),
    "tsunami-events": (
        "Tsunami source events from {first} to {last} in the Atlantic, Indian and Pacific Oceans "
        "and the Mediterranean and Caribbean Seas. One point per source event, with the date, "
        "cause and validity of the source, tsunami magnitude and intensity, the maximum water "
        "height, the number of runups and the deaths, injuries, damage and houses destroyed and "
        "damaged by the tsunami alone and in total with its source, and the ids of the source "
        "earthquake and eruption."),
    "tsunami-runups": (
        "Runups of the tsunami events: the places where tsunami waves were observed by "
        "eyewitnesses, post-tsunami field surveys, tide gauges or deep-ocean sensors, from "
        "{first} to {last}. One point per observation, with the water height, horizontal "
        "inundation, the distance from the source, arrival and travel times, the measurement type "
        "and the deaths and damage at that place, keyed to its tsunami event."),
    "volcanic-eruptions": (
        "Volcanic eruptions from {first} to {last} that NCEI classes as significant, plus "
        "significant volcanic events that were not eruptions. One point per event at the volcano, "
        "with the date, the volcano's GVP number, type and last-eruption class, the Volcanic "
        "Explosivity Index, the agents of the fatalities, the deaths, injuries, damage and houses "
        "destroyed by the eruption alone and in total with its tsunami and earthquake, and the ids "
        "of the linked tsunami and earthquake."),
}

LINKED = {
    "earthquakes": [("tsunamiEventId", "tsunami-events"), ("volcanoEventId", "volcanic-eruptions")],
    "tsunami-events": [("earthquakeEventId", "earthquakes"),
                       ("volcanoEventId", "volcanic-eruptions")],
    "tsunami-runups": [("tsunamiEventId", "tsunami-events"), ("earthquakeEventId", "earthquakes"),
                       ("volcanoEventId", "volcanic-eruptions")],
    "volcanic-eruptions": [("tsunamiEventId", "tsunami-events"), ("earthquakeEventId", "earthquakes")],
}


def describe(db: dict, rep: dict) -> str:
    first, last = era(rep["first_year"]), rep["last_date"]
    body = DESCRIPTIONS[db["id"]].format(first=first, last=last)
    return (f"[NOAA National Centers for Environmental Information (NCEI)]({hazel.HAZARDS_PAGE}): "
            f"the {db['title']} ([doi:{db['doi']}](https://doi.org/{db['doi']})). {body} "
            f"Paged from the [HazEL API]({hazel.HAZEL}) into GeoParquet with values unchanged; each "
            f"coded column gains a `Label` column decoded with NCEI's own code lists. Read the "
            f"[agent guide](AGENTS.md) before you join or count.")


def processing_notes(db: dict, rep: dict, up: dict) -> str:
    return (f"Paged from `{hazel.API}/{db['endpoint']}` (200 records a page, two requests at a "
            f"time, retries with backoff) by `tools/fetch.py`. The fetch is accepted only when the "
            f"record count equals the API's `totalItems` and every id is unique. "
            f"`tools/build_data.py` loads the records with a fixed schema, decodes every coded "
            f"column into a `<column>Label` column, turns latitude and longitude into a point "
            f"geometry (records with no or half a coordinate keep a null geometry), and writes "
            f"Hilbert-ordered GeoParquet 1.1 with a bbox column and PMTiles (tippecanoe, zoom "
            f"0-{rep['tile_maxzoom']}). The API has no edit date, so the monthly sync compares a "
            f"hash of the records with the last build. Last data change: "
            f"{up['databases'][db['id']]['synced']}.")


# ------------------------------------------------------------------ collection

def columns_meta(db: dict) -> list[dict]:
    out = []
    for name, typ, desc in hazel.output_columns(db):
        out.append({"name": name, "type": TYPE_NAMES[typ], "description": desc})
    out.append({"name": "geometry", "type": "binary",
                "description": "Point at the published latitude and longitude, WKB, OGC:CRS84 "
                               "(longitude, latitude in degrees). Null when NCEI gives no location "
                               "or only one of the two coordinates."})
    out.append({"name": "bbox", "type": "struct",
                "description": "Bounding box of the point (GeoParquet 1.1 covering), for "
                               "bbox-filtered reads. Null with the geometry."})
    return out


def keep_or_hash(old: dict | None, key: str, path: Path | None) -> dict:
    if path is not None:
        return {"file:size": path.stat().st_size, "file:checksum": file_multihash(path)}
    if old and key in old.get("assets", {}):
        a = old["assets"][key]
        if "file:size" in a:
            return {"file:size": a["file:size"], "file:checksum": a["file:checksum"]}
    raise SystemExit(f"no size and checksum for {key}: pass --data-dir with the built files")


def collection(db: dict, rep: dict, up: dict, data_dir: Path | None, refresh: set[str],
               archives: list[tuple[str, str, Path]]) -> dict:
    cid = db["id"]
    cdir = CATALOG / cid
    old_path = cdir / "collection.json"
    old = json.loads(old_path.read_text()) if old_path.exists() else None
    use = data_dir if (data_dir and cid in refresh) else None
    synced = up["databases"][cid]["synced"]
    w, s, e, n = rep["bbox"]
    assets = {
        "data": {
            "href": f"./{cid}.parquet", "type": "application/vnd.apache.parquet",
            "title": f"{db['short'].capitalize()}, GeoParquet (points, every column)",
            "description": "Every field of the HazEL API plus a decoded `Label` column per coded "
                           "column. Hilbert-ordered, records without a location last, with a bbox "
                           "covering column. See `table:columns` for each column.",
            "roles": ["data"],
            **keep_or_hash(old, "data", use / cid / f"{cid}.parquet" if use else None),
            "table:primary_geometry": "geometry",
            "table:row_count": rep["rows"],
        },
        "pmtiles": {
            "href": f"./{cid}.pmtiles", "type": "application/vnd.pmtiles",
            "title": f"{db['short'].capitalize()}, PMTiles (layer: {cid})",
            "description": (f"Vector tiles, zoom 0 to {rep['tile_maxzoom']}, for the styles below. "
                            + (f"Every point is in the tiles from zoom {rep['tile_base_zoom']}; "
                               "lower zooms carry a thinned sample. "
                               if rep.get("tile_base_zoom") is not None else
                               "Every located record is in every zoom. ")
                            + "Carries only " + ", ".join(f"`{c}`" for c in rep["tile_columns"])
                            + "; query the GeoParquet for the rest."),
            "roles": ["visual"],
            **keep_or_hash(old, "pmtiles", use / cid / f"{cid}.pmtiles" if use else None),
            "pmtiles:layers": [cid],
        },
    }
    for st in db["styles"]:
        sj = style_json(db, st)
        path = cdir / "styles" / f"{st['id']}.json"
        dump(path, sj)
        data = path.read_bytes()
        assets[f"style-{st['id']}"] = {
            "href": f"./styles/{st['id']}.json", "type": "application/vnd.mapbox.style+json",
            "title": st["title"], "description": f"{st['description']} Classes: {legend_text(st)}.",
            "roles": ["style", "default"] if st.get("default") else ["style"],
            "file:size": len(data), "file:checksum": multihash(data),
        }
    thumb = cdir / "thumbnail.png"
    if thumb.exists():
        data = thumb.read_bytes()
        assets["thumbnail"] = {
            "href": "./thumbnail.png", "type": "image/png",
            "title": f"{db['short'].capitalize()}: default style over a light basemap",
            "description": "Render of the default style at the collection's extent.",
            "roles": ["thumbnail"], "file:size": len(data), "file:checksum": multihash(data)}
    iso = up["documents"][f"iso-{db['iso']}"]
    assets["iso-metadata"] = {
        "href": iso["url"], "type": "application/xml",
        "title": f"NCEI ISO 19115-2 metadata record {db['iso']} (XML)",
        "description": "NCEI's metadata record of the database: abstract, lineage, citation, "
                       "access and use constraints, and the attribute definitions and code lists "
                       "this catalog quotes.",
        "roles": ["metadata", "iso-19115"],
        "file:size": iso["content_length"], "file:checksum": "1220" + iso["sha256"]}
    # Earlier versions: kept from collection.json, plus the new ones.
    if old:
        for k, a in old["assets"].items():
            if k.startswith("version-"):
                assets[k] = a
    for acid, label, path in archives:
        if acid != cid:
            continue
        assets[f"version-{label}"] = {
            "href": f"./versions/{label}.parquet", "type": "application/vnd.apache.parquet",
            "title": f"Earlier version, synced {label}",
            "description": "The GeoParquet this collection served before the sync that replaced "
                           "it. Never overwritten.",
            "roles": ["archive"], "file:size": path.stat().st_size,
            "file:checksum": file_multihash(path)}

    title = db["title"].replace("NCEI/WDS ", "")
    links = [
        link("root", "../catalog.json", "application/json", ROOT_TITLE),
        link("parent", "../catalog.json", "application/json", ROOT_TITLE),
        link("self", f"{hazel.PUBLIC}/{cid}/collection.json", "application/json", title),
        link("describedby", "./README.md", "text/markdown", "Collection README"),
        link("agents", "./AGENTS.md", "text/markdown", "Collection agent guide"),
        link("via", db["search"], "text/html", f"NCEI HazEL search page of the {db['short']} "
                                               "(original source)"),
        link("license", hazel.LANDING.format(db["iso"]), "text/html",
             "NCEI metadata landing page: access and use constraints ('Access to this dataset is "
             "unrestricted')"),
        link("cite-as", f"https://doi.org/{db['doi']}", "text/html", f"{db['title']} (DOI)"),
        link("pmtiles", f"./{cid}.pmtiles", "application/vnd.pmtiles",
             f"{db['short'].capitalize()}, PMTiles (layer: {cid})", **{"pmtiles:layers": [cid]}),
        link("alternate", f"{hazel.BROWSER}/{cid}/collection.json", "text/html",
             f"{title} in the Portolan data browser"),
        *nav_links(),
    ]
    for key, other in LINKED[cid]:
        links.append(link("related", f"../{other}/collection.json", "application/json",
                          f"{hazel.BY_ID[other]['short'].capitalize()}, joined on `{key}`"))
    end = f"{rep['last_date']}T23:59:59Z"
    return {
        "type": "Collection", "stac_version": "1.1.0", "stac_extensions": EXTENSIONS,
        "id": cid, "title": title, "description": describe(db, rep),
        "license": hazel.LICENSE_SPDX,
        "keywords": ["natural hazards", "NOAA", "NCEI", "World Data Service", "HazEL", "global",
                     "historical", *db.get("keywords", []), db["short"]],
        "providers": [
            {"name": "NOAA National Centers for Environmental Information (NCEI)",
             "description": "Compiles and publishes the global historical hazard databases "
                            "with the World Data Service for Geophysics.",
             "roles": ["producer", "licensor"], "url": hazel.HAZARDS_PAGE},
            {"name": "Portolan Mirrors",
             "description": "Pages the HazEL API into GeoParquet and PMTiles, decodes the coded "
                            "columns, writes the documentation and styles, and hosts the mirror "
                            "on Source Cooperative. Values are copied unchanged.",
             "roles": ["processor", "host"], "url": hazel.REPO, "email": hazel.CONTACT},
        ],
        "attribution": "NOAA National Centers for Environmental Information (NCEI) / World Data "
                       "Service",
        "sci:doi": db["doi"],
        "sci:citation": db["citation"],
        "extent": {"spatial": {"bbox": [[w, s, e, n]]},
                   "temporal": {"interval": [[None, end]]}},
        "updated": synced,
        "ncei:first_year": rep["first_year"],
        "ncei:records_sha256": up["databases"][cid]["records_sha256"],
        "processing_notes": processing_notes(db, rep, up),
        "assets": assets,
        "links": links,
        "table:columns": columns_meta(db),
        "table:row_count": rep["rows"],
    }


# ------------------------------------------------------------------ READMEs

def coded_table(db: dict, rep: dict) -> str:
    rows = ["| Column | Decoded in | Code list | Values in the data |", "|---|---|---|---|"]
    for col, cl in db["codes"].items():
        lab = hazel.label(col)
        prof = rep["profiles"].get(lab, [])
        populated = [f"{v} ({c:,})" for v, c in prof if v is not None]
        nulls = sum(c for v, c in prof if v is None)
        shown = "; ".join(populated[:6]) + ("; ..." if len(populated) > 6 else "")
        if nulls:
            shown += f"{'; ' if shown else ''}null ({nulls:,})"
        rows.append(f"| `{col}` | `{lab}` | {hazel.source_ref(cl['source'])} | {shown} |")
    return "\n".join(rows)


QUICKSTART = {
    "earthquakes": """-- The ten deadliest earthquakes by total deaths
SELECT year, country, locationName, eqMagnitude, deathsTotal
FROM read_parquet('{url}')
WHERE deathsTotal IS NOT NULL
ORDER BY deathsTotal DESC
LIMIT 10;""",
    "tsunami-events": """-- Definite tsunamis by cause
SELECT causeCodeLabel, count(*) AS events
FROM read_parquet('{url}')
WHERE eventValidity = 4
GROUP BY ALL
ORDER BY events DESC;""",
    "tsunami-runups": """-- The highest measured runups and their source events
SELECT tsunamiEventId, year, country, locationName, runupHt, typeMeasurementIdLabel
FROM read_parquet('{url}')
WHERE runupHt IS NOT NULL AND doubtful = 'n'
ORDER BY runupHt DESC
LIMIT 10;""",
    "volcanic-eruptions": """-- Eruptions by Volcanic Explosivity Index
SELECT vei, count(*) AS events, sum(deathsTotal) AS deaths_where_counted
FROM read_parquet('{url}')
WHERE eruption
GROUP BY ALL
ORDER BY vei NULLS LAST;""",
}

LIMITS = {
    "earthquakes": [
        "NCEI warns that the record is not homogeneous in space or time, particularly before the "
        "1900s, because it lists mainly earthquakes that caused death or damage: counts follow the "
        "written history of each region. Do not read trends in seismicity from it ([NCEI "
        "caveat]({intro}#uncertainty)).",
        "Before seismographs (late 1800s) magnitudes, times and epicentres were inferred from "
        "damage reports, and an epicentre may be the damaged city.",
        "Damage in dollars is at the value of the time of the event; the coded damage classes "
        "are in 1990 dollars.",
    ],
    "tsunami-events": [
        "`eventValidity` -1 rows are entries NCEI itself marks as erroneous, and 0 rows are "
        "seiches; most analyses want `eventValidity > 0`.",
        "The reference level of old water heights is not always clear, and some events may be "
        "listed twice under Julian and Gregorian dates ([NCEI]({intro}#uncertainty)).",
        "The `eqMagnitude` stored on an event can differ from the linked earthquake's own; see "
        "[AGENTS.md](AGENTS.md).",
    ],
    "tsunami-runups": [
        "The year, month and day are those of the source event; the arrival is in `arrDay`, "
        "`arrHour` and `arrMin`.",
        "NCEI notes that the reported first arrival may not be the first wave, and that runup "
        "place names may be mistranscribed or have changed ([NCEI]({intro}#uncertainty)).",
        "`doubtful` values `m` and `a` are waves NCEI believes were meteorological or volcanic "
        "atmospheric waves, not tsunami waves.",
        "`typeMeasurementId` -1 and 0 occur but are not in NCEI's code list.",
    ],
    "volcanic-eruptions": [
        "`publish` is false on every record although the API serves them all; NCEI does not "
        "document the flag.",
        "`eruption` false marks a significant volcanic event that was not an eruption.",
        "Volcano types, statuses and numbers follow the Smithsonian Global Volcanism Program, "
        "which NCEI cites as a primary source; GVP's own database is not mirrored here.",
    ],
}


def collection_readme(db: dict, rep: dict, coll: dict) -> str:
    cid = db["id"]
    url = f"{hazel.PUBLIC}/{cid}/{cid}.parquet"
    styles = "\n".join(f"| {st['title']}{' (default)' if st.get('default') else ''} | "
                       f"`{st['column']}` | {legend_text(st)} |" for st in db["styles"])
    linked = "\n".join(f"- [{hazel.BY_ID[o]['title'].replace('NCEI/WDS ', '')}](../{o}/README.md) "
                       f"through `{k}`" for k, o in LINKED[cid])
    limits = "\n".join(f"- {t.format(intro=hazel.INTRO)}" for t in LIMITS[cid])
    return f"""# {coll['title']}

[Open in data browser]({hazel.BROWSER}/{cid}/collection.json) · [Source repository]({hazel.REPO}) · [Report a problem]({hazel.REPO}/issues) · [Hosting repository]({hazel.HOSTING})

{coll['description']}

## What the data describes

This collection has {row_count_sentence(rep)}. The earliest is from {era(rep['first_year'])} and the latest from {rep['last_date']}. NCEI compiles the record from scientific and historical catalogs, agency reports, post-event surveys, journal articles and newspapers, and updates it "upon the availability of new" data ([ISO record]({hazel.LANDING.format(db['iso'])})). {SCOPE[db['id']]}

Related collections:

{linked}

The joins and their DuckDB recipes are in [AGENTS.md](AGENTS.md) and the [catalog agent guide](../AGENTS.md).

## Columns

Every column has a description in `table:columns` in [collection.json](collection.json). Each coded column below is followed by a decoded `Label` column with NCEI's wording:

{coded_table(db, rep)}

## Quick start

```sql
{QUICKSTART[cid].format(url=url)}
```

## Map styles

| Style | Column | Classes |
|---|---|---|
{styles}

Grey points have no value in the styled column, or a value outside the listed classes.

## Known limitations

{limits}

## Uses

{USES[db['id']]}

## License and citation

{hazel.LICENSE_TITLE}; NCEI's access statement and NOAA's disclaimer are in the [catalog README](../README.md#license).

Cite as: {db['citation']} [access date].

## Provenance

Paged from `{hazel.API}/{db['endpoint']}` and built as the [catalog README](../README.md#how-the-files-are-built) describes; `processing_notes` in [collection.json](collection.json) has the details. Last data change: {coll['updated']}.

Source: [{coll['links'][5]['title']}]({db['search']}). Metadata: [ISO 19115 record {db['iso']}]({hazel.LANDING.format(db['iso'])}).
"""


def root_readme(reports: dict) -> str:
    rows = "\n".join(
        f"| [{db['title'].replace('NCEI/WDS ', '')}]({db['id']}/README.md) | `{db['id']}` | "
        f"{reports[db['id']]['rows']:,} | {era(reports[db['id']]['first_year'])} to "
        f"{reports[db['id']]['last_date']} | [doi:{db['doi']}](https://doi.org/{db['doi']}) |"
        for db in hazel.DATABASES)
    return f"""# {ROOT_TITLE}

[Open in data browser]({hazel.BROWSER}/catalog.json) · [Source repository]({hazel.REPO}) · [Report a problem]({hazel.REPO}/issues) · [Hosting repository]({hazel.HOSTING})

A Portolan mirror of the global historical hazard databases that the [NOAA National Centers for Environmental Information (NCEI)]({hazel.HAZARDS_PAGE}) and the World Data Service for Geophysics compile: significant earthquakes, tsunami source events and their runup observations, and significant volcanic eruptions, back to {era(min(r['first_year'] for r in reports.values()))}. NCEI serves them through its [HazEL]({hazel.HAZEL}) search interface and API. Here each database is one GeoParquet of points with PMTiles map tiles, data-driven styles and decoded code lists, refreshed monthly.

The four tables are linked: a tsunami names its source earthquake and eruption, each runup names its tsunami, and earthquakes and eruptions name the tsunami they caused. The [agent guide](AGENTS.md) documents the joins with DuckDB recipes.

| Collection | Id | Records | Span | DOI |
|---|---|---|---|---|
{rows}

Record counts are `table:row_count` in each collection.json, regenerated at every sync.

## License

{hazel.LICENSE_TITLE}. NCEI's ISO metadata for each database states "Access to this dataset is unrestricted." and "{hazel.USE_LIMITATION}" NCEI asks users to cite each database by its DOI; the citation is in each collection's README and in `sci:citation`.

## How the files are built

`tools/fetch.py` pages each database from the API behind [HazEL]({hazel.HAZEL}) (`{hazel.API}`, 200 records a page, two requests at a time, retries with backoff), and a fetch is accepted only when the record count equals the API's `totalItems` and every id is unique. `tools/build_data.py` loads the records with a fixed schema, decodes every coded column into a `<column>Label` column, turns latitude and longitude into a point geometry (a record with no or half a coordinate keeps a null geometry), and writes Hilbert-ordered GeoParquet 1.1 with a bbox column, plus PMTiles from tippecanoe. Values are otherwise unchanged.

## How this mirror stays current

A [scheduled workflow]({hazel.REPO}/blob/main/.github/workflows/sync.yml) pages the API each month, rebuilds only the databases whose records changed, keeps the previous GeoParquet as an archive, and republishes. See the [repository README]({hazel.REPO}#how-this-mirror-stays-current).
"""


# ------------------------------------------------------------------ main

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--refresh", default="", help="databases whose data files changed")
    ap.add_argument("--archive", action="append", default=[], help="ID:LABEL:PATH")
    args = ap.parse_args()
    reports = json.loads(REPORT.read_text())
    up = json.loads(UPSTREAM.read_text())
    ids = [d["id"] for d in hazel.DATABASES]
    refresh = {s for s in args.refresh.split(",") if s} or (set(ids) if args.data_dir else set())
    archives = []
    for a in args.archive:
        cid, label, path = a.split(":", 2)
        archives.append((cid, label, Path(path)))
    newest = max(up["databases"][i]["synced"] for i in ids)
    for db in hazel.DATABASES:
        rep = reports[db["id"]]
        coll = collection(db, rep, up, args.data_dir, refresh, archives)
        dump(CATALOG / db["id"] / "collection.json", coll)
        (CATALOG / db["id"] / "README.md").write_text(collection_readme(db, rep, coll))
    root = {
        "type": "Catalog", "stac_version": "1.1.0",
        "stac_extensions": ["https://schemas.portolan-sdi.org/portolan/v0.3.0/schema.json"],
        "id": "ncei-hazards", "title": ROOT_TITLE,
        "description": (f"Mirror of the [NOAA NCEI]({hazel.HAZARDS_PAGE}) global historical hazard "
                        "databases: significant earthquakes, tsunami events, tsunami runups and "
                        "significant volcanic eruptions, as GeoParquet points with PMTiles, "
                        "decoded code lists and the cross-reference ids that join them. Paged "
                        f"from NCEI's [HazEL API]({hazel.HAZEL}) each month. A US Government "
                        "work with unrestricted access; cite each database by its DOI. Start "
                        "with the [agent guide](AGENTS.md)."),
        # The last sync that published anything, including an ISO-only
        # refresh that leaves every collection's data date alone, so
        # tools/check_sync.py sees a bucket that is ahead of git.
        "updated": max(newest, up.get("checked") or newest),
        "links": [
            link("root", "./catalog.json", "application/json", ROOT_TITLE),
            link("self", f"{hazel.PUBLIC}/catalog.json", "application/json", ROOT_TITLE),
            link("describedby", "./README.md", "text/markdown", "Catalog README"),
            link("agents", "./AGENTS.md", "text/markdown", "Catalog agent guide"),
            link("icon", "./_assets/icon.png", "image/png",
                 "Seismogram over a wave (drawn for this mirror, not a NOAA logo)"),
            link("via", hazel.HAZEL, "text/html", "NCEI HazEL, the Hazardous Event Lookup "
                                                  "(original source)"),
            link("license", hazel.LANDING.format("G02151"), "text/html",
                 "NCEI metadata landing page: access and use constraints"),
            *[link("child", f"./{d['id']}/collection.json", "application/json",
                   d["title"].replace("NCEI/WDS ", "")) for d in hazel.DATABASES],
            link("alternate", f"{hazel.BROWSER}/catalog.json", "text/html",
                 f"{ROOT_TITLE} in the Portolan data browser"),
            *nav_links(),
        ],
    }
    dump(CATALOG / "catalog.json", root)
    (CATALOG / "README.md").write_text(root_readme(reports))
    print("catalog written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
