#!/usr/bin/env python3
"""Offline gates for tools/build_data.py and tools/columns.json.

1. Slugs and item ids: ASCII, lower case, stable.
2. Column naming: instances columns get the prefix, the gs.RENAMES apply,
   others keep their upstream name.
3. tools/columns.json: every column described, no two names equal without
   case, lat and lon dropped, the added columns present, and the count
   agrees with tools/build_report.json.
4. tools/build_report.json: partitions add up to the row count, every
   partition has a group of two or three levels, and the countries split by
   admin area are those with gs.ADMIN_SPLIT cities or more.

    python3 tests/test_build.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import gs  # noqa: E402
from build_data import output_name, slug  # noqa: E402

failures = []


def check(cond: bool, msg: str) -> None:
    if not cond:
        failures.append(msg)
        print(f"FAIL  {msg}")


check(slug("Tōkyō") == "tokyo", "slug drops diacritics")
check(slug("Nha Trang") == "nha-trang", "slug joins words with hyphens")
check(slug("Washington, D.C.") == "washington-d-c", "slug drops punctuation")
check(output_name("instances", "Car") == "instances_Car", "instances columns are prefixed")
check(output_name("instances", "uuid") == "uuid", "keys keep their name")
check(output_name("osm", "tunnel") == "tunnel_1", "osm tunnel follows the publisher's combined file")
check(output_name("gadm", "COUNTRY") == "gadm_COUNTRY", "gadm COUNTRY is renamed")
check(output_name("segmentation", "Car") == "Car", "segmentation keeps its names")

cols = json.loads((ROOT / "tools" / "columns.json").read_text())
names = [c["name"] for c in cols]
lower = [n.lower() for n in names]
check(len(set(lower)) == len(lower), "no two column names are equal without case")
check(all(c["description"].strip() for c in cols), "every column has a description")
check("lat" not in names and "lon" not in names, "lat and lon are dropped")
for n in ("uuid", "source", "orig_id", "datetime_local", "datetime_utc", "geometry", "bbox",
          "city_id", "green_view_index", "instances_Car", "Car"):
    check(n in names, f"column {n} is present")
report = json.loads((ROOT / "tools" / "build_report.json").read_text())
check(report["columns"] == len(cols), f"build report counts {report['columns']} columns, "
      f"columns.json has {len(cols)}")

parts = report["partitions"]
check(sum(p["rows"] for p in parts.values()) == report["rows"], "partitions add up to rows")
check(len(parts) == report["cities"], "one partition per city")
per_country: dict[str, int] = {}
for p in parts.values():
    per_country[p["country"]] = per_country.get(p["country"], 0) + 1
for iid, p in parts.items():
    split = per_country[p["country"]] >= gs.ADMIN_SPLIT
    check(len(p["group"]) == (3 if split else 2), f"{iid}: group {p['group']}")
    check(iid == slug(iid), f"{iid} is a slug")

print(f"build: {len(failures)} failure(s)")
sys.exit(1 if failures else 0)
