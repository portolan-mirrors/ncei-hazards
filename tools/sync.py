#!/usr/bin/env python3
"""Keep the mirror in step with the NCEI HazEL databases.

HazEL exposes no edit date or ETag for a database, so the probe is the fetch
itself: about 230 API pages (roughly 20 MB of JSON, 90 seconds at two
requests in flight), plus NCEI's three ISO records and the code-list
descriptors this catalog quotes. NCEI updates the databases "upon the
availability of new" data, so the workflow runs monthly.

    python3 tools/sync.py --work ../ncei-hazards-work [--force] [--dry-run] [--only ID,ID]

1. Fetch the records of every database (tools/fetch.py, with its count
   guards) and hash them independently of key and record order. Compare each
   hash with tools/upstream.json. Equal hash: the database is unchanged and
   nothing of it is rebuilt or uploaded.
2. Hash the ISO records and descriptors. A changed descriptor means NCEI
   changed a code list this catalog decodes: the run fails (exit 2) so the
   report job opens an issue, and a person updates tools/hazel.py. A changed
   ISO record only needs new file:size and file:checksum (changed=metadata).
3. For each changed database: build it (tools/build_data.py --only, whose
   guards stop on an unknown field, an unknown code, or a style class that no
   longer occurs), download the GeoParquet the bucket serves, check it against
   the file:checksum in collection.json, and stage it as
   versions/<previous sync>.parquet. If the bucket already serves the rebuilt
   rows, an earlier run uploaded its data and failed before its metadata, and
   the archive it uploaded is verified instead.
4. Regenerate the metadata (tools/make_catalog.py) and the thumbnails of the
   changed databases (tools/thumbnail.py, when a chiitiler server runs; a
   failed render keeps the previous image), and stage the new files:
   <work>/stage-archive (uploaded first), <work>/stage-data (next), then the
   workflow publishes the metadata.

A failure anywhere restores tools/build_report.json, tools/upstream.json and
every generated catalog file, so a retry sees the same change.

In GitHub Actions it writes `changed=` to $GITHUB_OUTPUT: `false`,
`metadata` (publish and commit metadata only) or `true` (archives, data and
metadata), and `collections=` with the changed ids.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_data  # noqa: E402
import fetch  # noqa: E402
import hazel  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM = ROOT / "tools" / "upstream.json"
REPORT = ROOT / "tools" / "build_report.json"
CATALOG = ROOT / "catalog"

# The code lists tools/hazel.py quotes from the API. A change needs review.
DESCRIPTOR_KEYS = sorted({cl["source"] for db in hazel.DATABASES for cl in db["codes"].values()
                          if not cl["source"].startswith(("iso:", "help:"))})


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def http_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": hazel.USER_AGENT})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def documents() -> dict:
    out = {}
    for iso in sorted({db["iso"] for db in hazel.DATABASES}):
        url = hazel.ISO.format(iso)
        body = http_bytes(url)
        out[f"iso-{iso}"] = {"url": url, "content_length": len(body),
                             "sha256": hashlib.sha256(body).hexdigest()}
    for key in DESCRIPTOR_KEYS:
        url = hazel.DESCRIPTORS.format(key)
        body = http_bytes(url)
        # The descriptor's items, so paging fields cannot move the hash.
        items = json.loads(body)["items"]
        out[f"descriptor-{key}"] = {"url": url, "sha256": hashlib.sha256(
            json.dumps(items, sort_keys=True).encode()).hexdigest()}
    return out


def compare_documents(old: dict, new: dict) -> tuple[list[str], list[str]]:
    """(changed descriptors, changed ISO records)."""
    changed = [k for k in new if old.get(k, {}).get("sha256") != new[k]["sha256"]]
    return ([k for k in changed if k.startswith("descriptor-")],
            [k for k in changed if k.startswith("iso-")])


def output(**kv) -> None:
    gh = os.environ.get("GITHUB_OUTPUT")
    for k, v in kv.items():
        print(f"{k}={v}")
        if gh:
            with open(gh, "a") as f:
                f.write(f"{k}={v}\n")


def version_label(stamp: str) -> str:
    """2026-12-25T03:00:00Z -> 2026-12-25T030000Z: a sortable, colon-free key."""
    return stamp.replace(":", "")


def generated_files() -> list[Path]:
    """The exact files tools/make_catalog.py and tools/thumbnail.py write. No
    globs, so a rollback never touches a hand-written file."""
    out = [CATALOG / "catalog.json", CATALOG / "README.md"]
    for db in hazel.DATABASES:
        d = CATALOG / db["id"]
        out += [d / "collection.json", d / "README.md", d / "thumbnail.png"]
        out += [d / "styles" / f"{st['id']}.json" for st in db["styles"]]
    return out


def download(url: str, dest: Path) -> str | None:
    """Download url to dest; its multihash, or None on 404."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": hazel.USER_AGENT})
        with urllib.request.urlopen(req, timeout=300) as r, dest.open("wb") as f:
            shutil.copyfileobj(r, f, 1 << 20)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise
    return build_data.file_multihash(dest)


def archive_current(cid: str, label: str, stage: Path, rebuilt: Path) -> Path:
    coll = json.loads((CATALOG / cid / "collection.json").read_text())
    want = coll["assets"]["data"]["file:checksum"]
    dest = stage / cid / "versions" / f"{label}.parquet"
    got = download(f"{hazel.PUBLIC}/{cid}/{cid}.parquet", dest)
    if got == want:
        return dest
    if got is not None:
        con = build_data.connect("2GB")
        if build_data.table_hash(con, dest) == build_data.table_hash(con, rebuilt):
            print(f"{cid}: the bucket already serves the rebuilt rows; checking the archive an "
                  "earlier run uploaded")
            got = download(f"{hazel.PUBLIC}/{cid}/versions/{label}.parquet", dest)
            if got == want:
                return dest
    raise SystemExit(f"{cid}: the published GeoParquet does not match collection.json "
                     f"({got} != {want}). Something else wrote to the bucket; stop.")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--work", type=Path, default=ROOT.parent / "ncei-hazards-work")
    ap.add_argument("--force", action="store_true", help="rebuild even if the records hash the same")
    ap.add_argument("--dry-run", action="store_true", help="report what changed and stop")
    ap.add_argument("--only", default="", help="limit the run to these database ids")
    args = ap.parse_args()
    work = args.work.resolve()
    ids = [d["id"] for d in hazel.DATABASES]
    only = [s for s in args.only.split(",") if s] or ids
    unknown = sorted(set(only) - set(ids))
    if unknown:
        raise SystemExit(f"unknown database id(s) {unknown}; known: {ids}")

    old = json.loads(UPSTREAM.read_text()) if UPSTREAM.exists() else {"databases": {},
                                                                       "documents": {}}
    docs = documents()
    desc_changed, iso_changed = compare_documents(old["documents"], docs)
    if old["documents"] and desc_changed:
        print("NCEI changed a code list this catalog decodes: " + ", ".join(desc_changed) +
              ". Review tools/hazel.py against the new descriptor, then rerun.", file=sys.stderr)
        output(changed="false")
        return 2

    raw = work / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    hashes, counts = {}, {}
    for cid in only:
        records = fetch.fetch_database(hazel.BY_ID[cid])
        (raw / f"{cid}.json").write_text(json.dumps(records, separators=(",", ":")))
        hashes[cid] = build_data.records_sha256(records)
        counts[cid] = len(records)
    changed = [c for c in only
               if args.force or old["databases"].get(c, {}).get("records_sha256") != hashes[c]]
    print(json.dumps({"records": {c: {"rows": counts[c], "changed": c in changed} for c in only},
                      "changed_iso_records": iso_changed}, indent=1))
    if not changed and not iso_changed:
        print("upstream unchanged; nothing to do")
        output(changed="false")
        return 0
    if args.dry_run:
        print(f"dry run: would rebuild {changed or 'nothing'} and refresh {iso_changed or 'no'} "
              "ISO checksums")
        output(changed="false")
        return 0

    stamp = now()
    saved = {p: p.read_bytes() for p in (REPORT, UPSTREAM) if p.exists()}
    snapshot = {p: p.read_bytes() for p in generated_files() if p.exists()}
    try:
        return run(work, old, docs, changed, hashes, counts, stamp)
    except BaseException:
        for path in (REPORT, UPSTREAM):
            if path in saved:
                path.write_bytes(saved[path])
            else:
                path.unlink(missing_ok=True)
        for path in generated_files():
            if path not in snapshot:
                path.unlink(missing_ok=True)
        for path, data in snapshot.items():
            if not path.exists() or path.read_bytes() != data:
                path.write_bytes(data)
        print("sync failed: the generated catalog files, tools/build_report.json and "
              "tools/upstream.json restored", file=sys.stderr)
        raise


def run(work: Path, old: dict, docs: dict, changed: list[str], hashes: dict, counts: dict,
        stamp: str) -> int:
    new = {"documents": docs, "checked": stamp,
           "databases": {k: dict(v) for k, v in old["databases"].items()}}
    if not changed:
        print("only NCEI's ISO records changed; refreshing their checksums")
        UPSTREAM.write_text(json.dumps(new, indent=1) + "\n")
        subprocess.run([sys.executable, str(ROOT / "tools" / "make_catalog.py")], check=True)
        output(changed="metadata")
        return 0

    subprocess.run([sys.executable, str(ROOT / "tools" / "build_data.py"), "--work", str(work),
                    "--only", ",".join(changed)], check=True)
    stage, data_stage = work / "stage-archive", work / "stage-data"
    for d in (stage, data_stage):
        shutil.rmtree(d, ignore_errors=True)
    archive_args = []
    for cid in changed:
        prev = old["databases"].get(cid)
        if prev:  # the first version has nothing to archive
            label = version_label(prev["synced"])
            path = archive_current(cid, label, stage, work / "publish" / cid / f"{cid}.parquet")
            archive_args += ["--archive", f"{cid}:{label}:{path}"]
        new["databases"][cid] = {"records_sha256": hashes[cid], "rows": counts[cid],
                                 "synced": stamp}
    UPSTREAM.write_text(json.dumps(new, indent=1) + "\n")
    catalog = [sys.executable, str(ROOT / "tools" / "make_catalog.py"),
               "--data-dir", str(work / "publish"), "--refresh", ",".join(changed)]
    subprocess.run(catalog + archive_args, check=True)
    thumb = subprocess.run([sys.executable, str(ROOT / "tools" / "thumbnail.py"),
                            "--data-dir", str(work / "publish"), "--only", ",".join(changed)])
    if thumb.returncode != 0:
        print("thumbnail render failed or no server; the previous thumbnails stay")
    # Again, so the thumbnails' checksums are current; the archives recorded
    # above are kept from collection.json.
    subprocess.run(catalog, check=True)
    for cid in changed:
        for name in (f"{cid}.parquet", f"{cid}.pmtiles"):
            dest = data_stage / cid / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            os.link(work / "publish" / cid / name, dest)
    print(f"staged {', '.join(changed)}: archives in {stage}, new files in {data_stage}")
    output(changed="true", collections=",".join(changed))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
