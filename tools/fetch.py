#!/usr/bin/env python3
"""Download the Global Streetscapes attribute tables from Hugging Face.

    python3 tools/fetch.py --src /scratch/work/global-streetscapes/src [--revision SHA|main]

Fetches, at one dataset revision (by default the one tools/upstream.json
records, the revision the published files were built from):

- data/parquet/<table>.parquet for every table in gs.TABLES;
- info.csv (the data dictionary), cities688.csv;
- data/metadata_common_attributes.csv, for the local capture time with its
  UTC offset (the Parquet copy drops the offset).

Each file is checked against the size and sha256 that the Hugging Face tree
API lists for it at that revision; a file already present with the right
hash is not downloaded again. Two downloads run at a time. Writes
<src>/manifest.json (path, size, sha256, revision, revision_date). No account or token is
used: the dataset is not gated.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gs  # noqa: E402

UPSTREAM = Path(__file__).resolve().parent / "upstream.json"


def get(url: str, tries: int = 5):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": gs.USER_AGENT})
            return urllib.request.urlopen(req, timeout=120)
        except Exception as e:  # noqa: BLE001 - retried, then raised
            if i == tries - 1:
                raise
            print(f"retry {url}: {e}", file=sys.stderr)
            time.sleep(2 ** i)


def resolve(revision: str) -> tuple[str, str]:
    """The 40-character commit SHA of a dataset revision (a SHA or a branch),
    and the date of that commit (YYYY-MM-DD)."""
    with get(f"{gs.HF_API}/revision/{revision}") as r:
        info = json.load(r)
    sha = info["sha"]
    if len(sha) != 40:
        raise SystemExit(f"revision {revision} resolved to {sha!r}, not a commit SHA")
    return sha, info["lastModified"][:10]


def tree(revision: str) -> dict[str, dict]:
    """Path -> {size, sha256 or None} for every file at the revision."""
    out = {}
    for sub in ("", "data", "data/parquet"):
        url = f"{gs.HF_API}/tree/{revision}/{sub}".rstrip("/")
        with get(url) as r:
            for f in json.load(r):
                if f["type"] == "file":
                    lfs = f.get("lfs") or {}
                    out[f["path"]] = {"size": lfs.get("size", f["size"]), "sha256": lfs.get("oid")}
    return out


def wanted() -> list[str]:
    return [f"data/parquet/{t}.parquet" for t in gs.TABLES] + gs.EXTRA_FILES


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch_one(src: Path, revision: str, path: str, meta: dict) -> dict:
    dest = src / path
    if dest.exists() and dest.stat().st_size == meta["size"] and (
            meta["sha256"] is None or sha256(dest) == meta["sha256"]):
        return {"path": path, **meta, "downloaded": False}
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    with get(f"https://huggingface.co/datasets/{gs.HF_DATASET}/resolve/{revision}/{path}") as r, \
            tmp.open("wb") as f:
        while chunk := r.read(1 << 22):
            f.write(chunk)
    if tmp.stat().st_size != meta["size"]:
        raise SystemExit(f"{path}: {tmp.stat().st_size} bytes, the tree lists {meta['size']}")
    if meta["sha256"] and sha256(tmp) != meta["sha256"]:
        raise SystemExit(f"{path}: sha256 differs from the tree's LFS oid")
    tmp.replace(dest)
    return {"path": path, **meta, "downloaded": True}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--src", type=Path, required=True)
    ap.add_argument("--revision", help="dataset revision (default: tools/upstream.json)")
    args = ap.parse_args(argv)
    if not args.revision:
        args.revision = json.loads(UPSTREAM.read_text())["revision"]
    # A branch name moves: resolve it to the commit once, and use that commit
    # for the listing, the downloads and manifest.json.
    args.revision, revision_date = resolve(args.revision)
    listing = tree(args.revision)
    missing = [p for p in wanted() if p not in listing]
    if missing:
        raise SystemExit(f"not in the dataset at {args.revision}: {missing}")
    with ThreadPoolExecutor(2) as ex:
        done = list(ex.map(lambda p: fetch_one(args.src, args.revision, p, listing[p]), wanted()))
    manifest = {"revision": args.revision, "revision_date": revision_date, "files": {d["path"]: {"size": d["size"],
                                                                 "sha256": d["sha256"]} for d in done}}
    (args.src / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    print(f"{sum(d['downloaded'] for d in done)} downloaded, "
          f"{sum(not d['downloaded'] for d in done)} already present, "
          f"{sum(d['size'] for d in done) / 1e9:.2f} GB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
