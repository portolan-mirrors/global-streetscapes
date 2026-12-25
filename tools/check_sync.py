#!/usr/bin/env python3
"""Compare the published metadata with catalog/ in this checkout, over HTTPS.

    python3 tools/check_sync.py                 # fail on any difference
    python3 tools/check_sync.py --allow-behind  # fail only if the bucket is ahead

"Ahead" means the published tools-generated `updated` of a collection is newer
than the one in git: a maintainer published by hand and did not commit the
metadata. "Behind" is the
normal state just before a publish. No credentials needed.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from publish import MAX_UPLOAD_WORKERS, is_publishable, load_config  # noqa: E402


def fetch(url: str) -> bytes | None:
    req = urllib.request.Request(url, headers={"User-Agent": "portolan-mirror-check-sync (+https://github.com/portolan-mirrors/global-streetscapes)"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read()
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--allow-behind", action="store_true")
    args = ap.parse_args()
    config = load_config()
    base = config["public_base"].rstrip("/")
    pub = ROOT / config["publish_dir"]
    differ, ahead = [], []
    paths = [p for p in sorted(pub.rglob("*"))
             if p.is_file() and is_publishable(p.relative_to(pub))]
    # About 1,600 files: fetch them with a bounded pool, as publish.py uploads.
    with ThreadPoolExecutor(max_workers=MAX_UPLOAD_WORKERS) as pool:
        remotes = list(pool.map(lambda p: fetch(f"{base}/{p.relative_to(pub).as_posix()}"), paths))
    for path, remote in zip(paths, remotes):
        rel = path.relative_to(pub)
        if remote == path.read_bytes():
            continue
        differ.append(rel.as_posix())
        if remote is not None and path.suffix == ".json":
            try:
                r_upd = json.loads(remote).get("updated") or ""
                l_upd = json.loads(path.read_text()).get("updated") or ""
            except ValueError:
                continue
            if r_upd > l_upd:
                ahead.append(f"{rel.as_posix()} (bucket {r_upd}, git {l_upd})")
    for a in ahead:
        print(f"AHEAD  {a}")
    for d in differ:
        print(f"differs  {d}")
    if ahead:
        print("The bucket holds newer metadata than git: a manual publish that was not "
              "committed. Commit that metadata first.")
        return 1
    if differ and not args.allow_behind:
        print(f"{len(differ)} published file(s) differ from git")
        return 1
    print("bucket and git agree" if not differ else f"{len(differ)} file(s) to publish")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
