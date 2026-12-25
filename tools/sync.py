#!/usr/bin/env python3
"""Check whether the Global Streetscapes files this mirror reads have changed.

    python3 tools/sync.py                 # check; exit 0 unchanged, 3 changed
    python3 tools/sync.py --json out.json # also write what changed
    python3 tools/sync.py --record --src DIR   # after a rebuild: record DIR's manifest

The check costs four small requests: the dataset's info and the Hugging Face
tree listings of /, data/ and data/parquet/ at main. It compares the sha256
(LFS oid) and size of every file tools/fetch.py reads with
tools/upstream.json. A new dataset revision that touches only other files
(the README, the models, the image tarballs) is not a change for this mirror.

When a file changed, a rebuild is a maintainer job, not a CI job: it joins
12 GB of tables in about 40 GB of memory, more than a GitHub runner holds.
The weekly workflow then opens (or updates) an issue with the output; the
maintainer runs tools/fetch.py --src <src> --revision <new>,
tools/build_data.py, then tools/sync.py --record --src <src> (which writes
the new revision to tools/upstream.json), then tools/make_catalog.py, and
uploads. tools/fetch.py fetches the revision in tools/upstream.json when no
--revision is given.

tools/upstream.json:
  revision       the dataset revision the published files were built from
  revision_date  the date of that revision's commit (YYYY-MM-DD)
  synced    when the published data last changed (UTC)
  files     path -> {size, sha256} for every file tools/fetch.py reads
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fetch  # noqa: E402
import gs  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM = ROOT / "tools" / "upstream.json"


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def diff(recorded: dict, listing: dict) -> dict:
    """What differs between the recorded files and a tree listing."""
    changed, missing = [], []
    for path in fetch.wanted():
        if path not in listing:
            missing.append(path)
        elif listing[path] != recorded.get(path):
            changed.append(path)
    return {"changed": changed, "missing": missing}


def check(listing_fn=fetch.tree, info_fn=None) -> dict:
    up = json.loads(UPSTREAM.read_text())
    if info_fn is None:
        def info_fn():
            with fetch.get(gs.HF_API) as r:
                return json.load(r)
    info = info_fn()
    if info.get("gated") or info.get("private") or info.get("disabled"):
        return {"blocked": True, "revision": info.get("sha"), "changed": [], "missing": []}
    listing = listing_fn("main")
    d = diff(up["files"], listing)
    return {"blocked": False, "revision": info.get("sha"),
            "recorded_revision": up["revision"], **d}


def record(src: Path) -> None:
    manifest = json.loads((src / "manifest.json").read_text())
    up = {"revision": manifest["revision"], "revision_date": manifest["revision_date"],
          "synced": now(),
          "files": {p: manifest["files"][p] for p in fetch.wanted()}}
    UPSTREAM.write_text(json.dumps(up, indent=1) + "\n")
    print(f"recorded revision {up['revision']} at {up['synced']}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--json", type=Path)
    ap.add_argument("--record", action="store_true")
    ap.add_argument("--src", type=Path)
    args = ap.parse_args(argv)
    if args.record:
        if not args.src:
            raise SystemExit("--record needs --src")
        record(args.src)
        return 0
    res = check()
    if args.json:
        args.json.write_text(json.dumps(res, indent=1) + "\n")
    if res["blocked"]:
        print("the dataset is now gated, private or disabled: stop and review the licence")
        return 4
    if not res["changed"] and not res["missing"]:
        print(f"no change: the files at revision {res['revision']} match "
              f"{res['recorded_revision']}")
        return 0
    print(f"revision {res['revision']} changed files this mirror reads "
          f"(built from {res['recorded_revision']}):")
    for p in res["changed"]:
        print(f"  changed: {p}")
    for p in res["missing"]:
        print(f"  missing: {p}")
    return 3


if __name__ == "__main__":
    raise SystemExit(main())
