#!/usr/bin/env python3
"""Layout, item-mirror and style gates.

1. The root links exactly the streetscapes collection.
2. The collection publishes an `items.parquet` stac-geoparquet mirror with
   role `collection-mirror` (PORTO-FMT-040, PORTO-FMT-041) and has no
   collection-level data asset: its data sits in one item per city.
3. Walking the collection's subcatalogs: every catalog directory has
   catalog.json, README.md and AGENTS.md; no node lists 20 or more items
   (PORTO-CORE-078); every item resolves, belongs to the collection, and has
   a data asset at streetscapes/data/<id>.parquet with file:size,
   file:checksum and table:row_count; the items are exactly the partitions
   in tools/build_report.json and their rows add up to table:row_count.
4. One rel:pmtiles link with layers, a PMTiles asset with the visual role,
   exactly one default style, a thumbnail; every `match` value of every
   style is a value of the column it reads, and every value is styled.
5. With LAYOUT_DATA_DIR set to a local build, items.parquet has one row per
   item and the stac-geoparquet columns stac_version, assets, bbox and
   geometry, and every local data file matches its recorded checksum.

    python3 tests/test_layout.py
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAT = ROOT / "catalog"
COLL = "streetscapes"
failures = []


def fail(msg: str) -> None:
    failures.append(msg)
    print(f"FAIL  {msg}")


def multihash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return "1220" + h.hexdigest()


report = json.loads((ROOT / "tools" / "build_report.json").read_text())
data_dir = os.environ.get("LAYOUT_DATA_DIR")
local = Path(data_dir).resolve() if data_dir else None


def check_local(rel: str, asset: dict) -> None:
    if local is None:
        return
    path = local / COLL / rel
    if not path.exists():
        fail(f"{rel} is not in {local / COLL}")
    elif multihash(path) != asset.get("file:checksum"):
        fail(f"{rel} does not match its file:checksum")


# 1. Root.
root = json.loads((CAT / "catalog.json").read_text())
children = sorted(link["href"] for link in root["links"] if link["rel"] == "child")
if children != [f"./{COLL}/collection.json"]:
    fail(f"root child links {children} are not ['./{COLL}/collection.json']")

# 2. Collection.
cpath = CAT / COLL / "collection.json"
coll = json.loads(cpath.read_text())
assets = coll["assets"]
mirror = [a for a in assets.values() if "collection-mirror" in a.get("roles", [])]
if len(mirror) != 1 or mirror[0].get("href") != "./items.parquet":
    fail("no items.parquet collection-mirror asset")
elif mirror[0].get("type") != "application/vnd.apache.parquet":
    fail(f"items.parquet has type {mirror[0].get('type')}")
data = [k for k, a in assets.items() if "data" in a.get("roles", [])]
if data:
    fail(f"collection-level data assets {data}: the data belongs to the city items")
if [link for link in coll["links"] if link["rel"] == "item"]:
    fail("the collection links items directly; they belong in the subcatalogs")

# 3. Walk the subcatalogs.
items: dict[str, dict] = {}


def walk(node_path: Path, node: dict) -> None:
    d = node_path.parent
    for name in ("README.md", "AGENTS.md"):
        if not (d / name).exists():
            fail(f"{d.relative_to(CAT)} has no {name}")
    item_links = [link for link in node["links"] if link["rel"] == "item"]
    if len(item_links) >= 20:
        fail(f"{node_path.relative_to(CAT)} lists {len(item_links)} items (20 or more)")
    for link in item_links:
        ipath = (d / link["href"]).resolve()
        if not ipath.exists():
            fail(f"{node_path.relative_to(CAT)}: item link {link['href']} has no file")
            continue
        item = json.loads(ipath.read_text())
        if item.get("collection") != COLL or item["id"] != ipath.stem:
            fail(f"{ipath.relative_to(CAT)}: id or collection is wrong")
        a = item["assets"].get("data", {})
        for k in ("file:size", "file:checksum", "table:row_count"):
            if k not in a:
                fail(f"{ipath.relative_to(CAT)}: data asset lacks {k}")
        target = (ipath.parent / a.get("href", "")).resolve()
        want = (CAT / COLL / "data" / f"{item['id']}.parquet").resolve()
        if target != want:
            fail(f"{ipath.relative_to(CAT)}: data href {a.get('href')} is not data/{item['id']}.parquet")
        items[item["id"]] = item
        check_local(f"data/{item['id']}.parquet", a)
    for link in node["links"]:
        if link["rel"] == "child":
            sub = (d / link["href"]).resolve()
            if not sub.exists():
                fail(f"{node_path.relative_to(CAT)}: child {link['href']} has no file")
                continue
            walk(sub, json.loads(sub.read_text()))


walk(cpath, coll)
parts = report["partitions"]
if sorted(items) != sorted(parts):
    fail(f"{len(items)} items, {len(parts)} partitions in the build report; they differ")
total = sum(i["properties"]["table:row_count"] for i in items.values())
if total != coll["table:row_count"]:
    fail(f"items hold {total} rows, collection table:row_count {coll['table:row_count']}")
for iid, item in items.items():
    if iid in parts and item["assets"]["data"]["file:checksum"] != parts[iid]["file:checksum"]:
        fail(f"{iid}: checksum differs from the build report")

# 4. Tiles, styles, thumbnail.
pm = [link for link in coll["links"] if link["rel"] == "pmtiles"]
if len(pm) != 1 or not pm[0].get("pmtiles:layers"):
    fail("needs one rel:pmtiles link with pmtiles:layers")
pma = assets.get("pmtiles", {})
if pma.get("type") != "application/vnd.pmtiles" or "visual" not in pma.get("roles", []):
    fail("needs a PMTiles asset with the visual role")
check_local(pma.get("href", "").removeprefix("./"), pma)
styles = {k: a for k, a in assets.items() if "style" in a.get("roles", [])}
defaults = [k for k, a in styles.items() if "default" in a["roles"]]
if len(defaults) != 1:
    fail(f"{len(defaults)} default styles")
if "thumbnail" not in assets or not (CAT / COLL / "thumbnail.png").exists():
    fail("no thumbnail")
values = {"source": {v for v, _ in report["profiles"]["source"]}}
for k, a in styles.items():
    style = json.loads((CAT / COLL / a["href"]).read_text())
    for layer in style["layers"]:
        expr = layer.get("paint", {}).get("circle-color")
        if isinstance(expr, list) and expr and expr[0] == "match":
            col = expr[1][1]
            classes = {expr[i] for i in range(2, len(expr) - 1, 2)}
            present = values.get(col)
            if present is None:
                fail(f"style {k} matches on {col}, which the build report does not profile")
                continue
            if classes - present:
                fail(f"style {k} lists {sorted(classes - present)}, absent from {col}")
            if present - classes:
                fail(f"style {k} leaves {sorted(present - classes)} unstyled")

# 5. The item mirror itself.
if local is not None:
    try:
        import pyarrow.parquet as pq
    except ImportError:
        print("skip  pyarrow is not installed; items.parquet not read")
    else:
        t = pq.read_table(local / COLL / "items.parquet")
        for col in ("stac_version", "assets", "bbox", "geometry", "id"):
            if col not in t.column_names:
                fail(f"items.parquet lacks the {col} column")
        if sorted(t.column("id").to_pylist()) != sorted(items):
            fail("items.parquet rows are not the items")
        check_local("items.parquet", mirror[0] if mirror else {})

print(f"layout: {len(items)} items, {len(failures)} failure(s)")
sys.exit(1 if failures else 0)
