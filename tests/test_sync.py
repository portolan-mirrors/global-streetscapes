#!/usr/bin/env python3
"""Offline gates for tools/sync.py and tools/upstream.json.

1. tools/upstream.json records every file tools/fetch.py reads, with size
   and sha256, and the revision the build report names.
2. diff(): an unchanged listing is no change; a changed hash or a missing
   file is reported; a file the mirror does not read is ignored.
3. check(): a gated dataset is reported as blocked.

    python3 tests/test_sync.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import fetch  # noqa: E402
import sync  # noqa: E402

failures = []


def check(cond: bool, msg: str) -> None:
    if not cond:
        failures.append(msg)
        print(f"FAIL  {msg}")


up = json.loads((ROOT / "tools" / "upstream.json").read_text())
report = json.loads((ROOT / "tools" / "build_report.json").read_text())
check(sorted(up["files"]) == sorted(fetch.wanted()), "upstream.json lists the fetched files")
check(all(v.get("sha256") and v.get("size") for v in up["files"].values()),
      "every recorded file has a size and sha256")
check(up["revision"] == report["revision"], "upstream.json and build_report.json agree")

listing = {p: dict(v) for p, v in up["files"].items()}
listing["models/x.ckpt"] = {"size": 1, "sha256": "ab"}
check(sync.diff(up["files"], listing) == {"changed": [], "missing": []},
      "unchanged files, plus an unread file, are no change")
first = fetch.wanted()[0]
listing[first] = {"size": 1, "sha256": "00"}
check(sync.diff(up["files"], listing)["changed"] == [first], "a changed hash is reported")
del listing[first]
check(sync.diff(up["files"], listing)["missing"] == [first], "a missing file is reported")

check(fetch.UPSTREAM == ROOT / "tools" / "upstream.json",
      "tools/fetch.py defaults to the revision tools/upstream.json records")
check(re.fullmatch(r"[0-9a-f]{40}", json.loads(fetch.UPSTREAM.read_text())["revision"]) is not None,
      "tools/upstream.json records a 40-character commit SHA, not a branch")

res = sync.check(listing_fn=lambda rev: up["files"], info_fn=lambda: {"gated": "auto", "sha": "x"})
check(res["blocked"], "a gated dataset is blocked")
res = sync.check(listing_fn=lambda rev: up["files"], info_fn=lambda: {"gated": False, "sha": "x"})
check(not res["blocked"] and not res["changed"] and not res["missing"], "no change when equal")

print(f"sync: {len(failures)} failure(s)")
sys.exit(1 if failures else 0)
