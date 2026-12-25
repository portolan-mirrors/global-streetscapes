#!/usr/bin/env python3
"""Generate the STAC metadata, styles, item index and READMEs under catalog/.

    python3 tools/make_catalog.py [--data-dir ../global-streetscapes-work/publish]

Inputs: tools/gs.py (URLs, licence text), tools/columns.json and
tools/build_report.json (tools/build_data.py), and tools/upstream.json (the
sync's record of the dataset revision; tools/sync.py).

Writes catalog/catalog.json and catalog/README.md; for the streetscapes
collection collection.json, README.md and styles/*.json; one subcatalog per
continent, per country and, for a country with gs.ADMIN_SPLIT cities or more,
per admin area (catalog.json, README.md, AGENTS.md); and one item per city
(<group>/<item-id>/<item-id>.json) whose data asset is
streetscapes/data/<item-id>.parquet. With --data-dir it also writes
<data-dir>/streetscapes/items.parquet, the stac-geoparquet mirror of the
items, and records its size and checksum; without it the values already in
collection.json are kept.

The catalog and collection AGENTS.md files are hand-written and never touched.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gs  # noqa: E402
from build_data import file_multihash  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog"
COLLDIR = CATALOG / gs.COLL
REPORT = ROOT / "tools" / "build_report.json"
COLUMNS = ROOT / "tools" / "columns.json"
UPSTREAM = ROOT / "tools" / "upstream.json"

STAC = "1.1.0"
PORTOLAN = "https://schemas.portolan-sdi.org/portolan/v0.3.0/schema.json"
FILE_EXT = "https://stac-extensions.github.io/file/v2.1.0/schema.json"
TABLE_EXT = "https://stac-extensions.github.io/table/v1.2.0/schema.json"
WEBMAP_EXT = "https://stac-extensions.github.io/web-map-links/v1.3.0/schema.json"
SCI_EXT = "https://stac-extensions.github.io/scientific/v1.0.0/schema.json"
PARQUET = "application/vnd.apache.parquet"
ROOT_TITLE = "Global Streetscapes (NUS Urban Analytics Lab)"
COLL_TITLE = "Global Streetscapes: 10 million street-level images in 688 cities, by city"
TYPE_NAMES = {"VARCHAR": "string", "BIGINT": "int64", "INTEGER": "int32", "DOUBLE": "float64",
              "FLOAT": "float32", "BOOLEAN": "boolean", "TIMESTAMP": "datetime",
              "TIMESTAMP WITH TIME ZONE": "datetime", "GEOMETRY": "binary", "STRUCT": "struct",
              "DATE": "date"}

# Palette for the green view index, sequential (ColorBrewer YlGn, 6 classes).
GVI_STEPS = [(0.05, "#d9f0a3"), (0.1, "#addd8e"), (0.2, "#78c679"), (0.3, "#31a354"),
             (0.4, "#006837")]
GVI_LOW = "#ffffcc"
GVI_NONE = "#9e9e9e"  # no segmentation result for the image
# Capture year bands (ColorBrewer PuBu, 5 classes): oldest pale, newest dark.
YEAR_STEPS = [(2015, "#bdc9e1"), (2018, "#74a9cf"), (2020, "#2b8cbe"), (2022, "#045a8d")]
YEAR_LOW = "#f1eef6"

STYLES = [
    # id, title, description, default
    ("image-source", "Image source: Mapillary or KartaView",
     "Each image point coloured by the platform it comes from: Mapillary green, KartaView purple.",
     True),
    ("green-view-index", "Green view index",
     "Share of each image's pixels that the segmentation model labels Vegetation "
     "(green_view_index), in six classes from under 0.05 to 0.4 and over. Images with no "
     "segmentation result are grey.", False),
    ("capture-year", "Capture year",
     "Year in which each image was taken, in five bands: before 2015, 2015 to 2017, 2018 to 2019, "
     "2020 to 2021, and 2022 or later.", False),
]


def multihash(data: bytes) -> str:
    return "1220" + hashlib.sha256(data).hexdigest()


def dump(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n")


def link(rel: str, href: str, typ: str, title: str, **extra) -> dict:
    return {"rel": rel, "href": href, "type": typ, "title": title, **extra}


def nav_links(json_path: str, title: str) -> list[dict]:
    return [
        link("alternate", f"{gs.BROWSER}/{json_path}", "text/html",
             f"{title} in the Portolan data browser"),
        link("vcs", gs.REPO, "text/html", "Source repository"),
        link("issues", f"{gs.REPO}/issues", "text/html", "Issue tracker"),
        link("about", gs.HOSTING, "text/html", "Hosting page on Source Cooperative"),
    ]


def nav_markdown(json_path: str) -> str:
    return (f"[Open in data browser]({gs.BROWSER}/{json_path}) · "
            f"[Source repository]({gs.REPO}) · [Report a problem]({gs.REPO}/issues) · "
            f"[Hosting repository]({gs.HOSTING})")


def license_link() -> dict:
    return link("license", gs.LICENSE_URL, "text/html",
                "Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)")


def via_links() -> list[dict]:
    return [link("via", gs.HF_PAGE, "text/html",
                 "Global Streetscapes on Hugging Face (original source of the tables)"),
            link("via", gs.PROJECT_PAGE, "text/html", "Global Streetscapes project page, NUS UAL")]


def providers() -> list[dict]:
    return [
        {"name": "Urban Analytics Lab, National University of Singapore",
         "description": "Produced Global Streetscapes: collected the images' metadata from "
                        "Mapillary and KartaView, and computed the attributes.",
         "roles": ["producer", "licensor"], "url": gs.UAL_HOME},
        {"name": "Mapillary and KartaView contributors",
         "description": "Captured and shared the street-level images the attributes describe. "
                        "The images stay on the platforms and are not part of this mirror.",
         "roles": ["producer"], "url": gs.MAPILLARY},
        {"name": "Portolan Mirrors",
         "description": "Joins the publisher's 21 attribute tables on uuid into one GeoParquet "
                        "per city with point geometry, builds the map tiles, styles and "
                        "documentation, and hosts the mirror on Source Cooperative.",
         "roles": ["processor", "host"], "url": gs.REPO, "email": gs.CONTACT},
    ]


def bbox_polygon(b: list[float]) -> dict:
    w, s, e, n = b
    if w == e:
        e += 1e-6
    if s == n:
        n += 1e-6
    return {"type": "Polygon", "coordinates": [[[w, s], [e, s], [e, n], [w, n], [w, s]]]}


def union(bboxes: list[list[float]]) -> list[float]:
    return [min(b[0] for b in bboxes), min(b[1] for b in bboxes),
            max(b[2] for b in bboxes), max(b[3] for b in bboxes)]


def table_columns(cols: list[dict]) -> list[dict]:
    return [{"name": c["name"], "type": TYPE_NAMES.get(c["type"], "string" if c["type"] == "VARCHAR"
                                                       else c["type"].lower()),
             "description": c["description"]} for c in cols]


# ------------------------------------------------------------------ styles

def circle_style(sid: str, title: str, description: str, colour) -> dict:
    return {
        "version": 8,
        "name": f"Global Streetscapes: {title}",
        "metadata": {"portolan:collection": gs.COLL, "description": description},
        "sources": {gs.TILE_LAYER: {"type": "vector", "url": f"pmtiles://../{gs.COLL}.pmtiles",
                                    "attribution": gs.ATTRIBUTION}},
        "layers": [{
            "id": f"{sid}-points", "type": "circle", "source": gs.TILE_LAYER,
            "source-layer": gs.TILE_LAYER,
            "paint": {"circle-color": colour,
                      "circle-radius": ["interpolate", ["linear"], ["zoom"], 0, 3.2, 6, 3.2,
                                        10, 2.8, 14, 4.5],
                      "circle-opacity": 0.8}}],
    }


def styles() -> dict[str, dict]:
    src = ["match", ["get", "source"]]
    for k, v in gs.SOURCE_COLOURS.items():
        src += [k, v]
    src.append("#999999")
    steps = ["step", ["get", "gvi"], GVI_LOW]
    for t, c in GVI_STEPS:
        steps += [t, c]
    # An image with no segmentation result has no gvi: grey, not the lowest class.
    gvi = ["case", ["has", "gvi"], steps, GVI_NONE]
    year = ["step", ["get", "year"], YEAR_LOW]
    for t, c in YEAR_STEPS:
        year += [t, c]
    exprs = {"image-source": src, "green-view-index": gvi, "capture-year": year}
    return {sid: circle_style(sid, title, desc, exprs[sid]) for sid, title, desc, _ in STYLES}


def file_asset(path: Path, href: str, typ: str, title: str, description: str, roles: list) -> dict:
    data = path.read_bytes()
    return {"href": href, "type": typ, "title": title, "description": description,
            "roles": roles, "file:size": len(data), "file:checksum": multihash(data)}


# ------------------------------------------------------------------ items

def item_title(p: dict) -> str:
    where = ", ".join(x for x in (p["city"], p["admin_name"], p["country"]) if x)
    return f"Street-level images in {where}"


def city_item(iid: str, p: dict, synced: str) -> dict:
    depth = len(p["group"]) + 1
    up = "../" * depth
    return {
        "type": "Feature", "stac_version": STAC,
        "stac_extensions": [FILE_EXT, TABLE_EXT],
        "id": iid, "collection": gs.COLL,
        "geometry": bbox_polygon(p["bbox"]), "bbox": p["bbox"],
        "properties": {
            "title": item_title(p),
            "description": (
                f"The {p['rows']:,} Global Streetscapes images that the publisher assigned to "
                f"{p['city']} ({p['country']}, simplemaps city_id {p['city_id']}): "
                f"{p['mapillary']:,} from Mapillary and {p['kartaview']:,} from KartaView, "
                "with every attribute of the 21 upstream tables."),
            "datetime": None,
            "start_datetime": p["start"], "end_datetime": p["end"],
            "table:row_count": p["rows"],
            "streetscapes:city_id": p["city_id"],
            "streetscapes:city": p["city"],
            "streetscapes:country": p["country"],
            "streetscapes:iso3": p["iso3"],
            "streetscapes:admin_name": p["admin_name"],
            "streetscapes:continent": p["continent"],
            "updated": synced,
        },
        "assets": {
            "data": {
                "href": f"{up}data/{iid}.parquet", "type": PARQUET,
                "title": f"Images in {p['city']}, GeoParquet",
                "description": "One row per image: the point, the image ids at its platform and "
                               "every attribute. Columns are described in `table:columns` of "
                               "the collection.",
                "roles": ["data"], "file:size": p["file:size"],
                "file:checksum": p["file:checksum"], "table:row_count": p["rows"],
                "table:primary_geometry": "geometry"},
        },
        "links": [
            link("root", f"{up}../catalog.json", "application/json", ROOT_TITLE),
            link("parent", "../catalog.json", "application/json", "Parent catalog"),
            link("collection", f"{up}collection.json", "application/json", COLL_TITLE),
            link("self", f"{gs.PUBLIC}/{gs.COLL}/{'/'.join(p['group'])}/{iid}/{iid}.json",
                 "application/geo+json", item_title(p)),
            *via_links()[:1],
            license_link(),
        ],
    }


def write_items_parquet(items: list[dict], dest: Path) -> dict:
    import rustac

    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".part.parquet")
    rustac.write_sync(str(tmp), sorted(items, key=lambda i: i["id"]))
    back = rustac.read_sync(str(tmp))["features"]
    if sorted(i["id"] for i in back) != sorted(i["id"] for i in items):
        raise SystemExit("items.parquet does not round-trip the items")
    tmp.replace(dest)
    return {"file:size": dest.stat().st_size, "file:checksum": file_multihash(dest)}


# ------------------------------------------------------------------ subcatalogs

def group_title(kind: str, name: str, parent_name: str | None) -> str:
    if kind == "continent":
        return f"{name}: Global Streetscapes cities"
    if kind == "country":
        return f"{name}: Global Streetscapes cities"
    return f"{name}, {parent_name}: Global Streetscapes cities"


def sub_readme(title: str, json_rel: str, desc: str, rows: list[tuple[str, str, int]],
               glob_hint: str, synced: str) -> str:
    lines = "\n".join(f"| [{n}]({h}) | {c:,} |" for n, h, c in rows)
    return f"""# {title}

{nav_markdown(json_rel)}

{desc}

| Entry | Images |
|---|---|
{lines}

{glob_hint}

Grouped by the publisher's `continent`, `country` and `admin_name` (cities688.csv). Last synced {synced}. Licence, provenance and limitations: the [collection README]({'../' * (json_rel.count('/') - 1)}README.md).
"""


def sub_agents(title: str, files: list[str], up: str, where: str) -> str:
    urls = ",\n  ".join(f"'{gs.PUBLIC}/{gs.COLL}/data/{f}.parquet'" for f in files[:3])
    more = "" if len(files) <= 3 else (
        f"\n-- {len(files) - 3} more cities in this group. List every item id with:\n"
        f"-- SELECT id FROM read_parquet('{gs.PUBLIC}/{gs.COLL}/items.parquet') WHERE {where}")
    return f"""# Agent guide: {title}

This catalog only groups city items. Read the [collection agent guide]({up}AGENTS.md) for the columns, joins and quirks before you query.

Each city item has one `data` asset: `{gs.PUBLIC}/{gs.COLL}/data/<item-id>.parquet`, GeoParquet 1.1 with a point per image, sorted along a Hilbert curve. To read several cities of this group at once, list their files:

<!-- query: generated -->
```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SELECT city, country, source, count(*) AS images
FROM read_parquet([
  {urls}
])
GROUP BY ALL
ORDER BY images DESC;{more}
```
"""


def build_tree(parts: dict, synced: str) -> tuple[list[dict], list[tuple[str, str]]]:
    """Write items and subcatalogs. Returns the items and the collection's child links."""
    # node path (tuple of slugs) -> info
    nodes: dict[tuple, dict] = {}
    items = []
    for iid, p in sorted(parts.items()):
        g = tuple(p["group"])
        names = [p["continent"], p["country"]] + ([p["admin_name"] or "No admin area"]
                                                   if len(g) == 3 else [])
        for depth in range(1, len(g) + 1):
            key = g[:depth]
            n = nodes.setdefault(key, {"name": names[depth - 1],
                                       "kind": ["continent", "country", "admin"][depth - 1],
                                       "parent_name": names[depth - 2] if depth > 1 else None,
                                       "children": set(), "items": [], "rows": 0, "bboxes": [],
                                       "files": []})
            n["rows"] += p["rows"]
            n["bboxes"].append(p["bbox"])
            n["files"].append(iid)
            if depth < len(g):
                n["children"].add(g[:depth + 1])
        nodes[g]["items"].append(iid)
        item = city_item(iid, p, synced)
        dump(COLLDIR.joinpath(*g, iid, f"{iid}.json"), item)
        items.append(item)
    for key, n in nodes.items():
        d = COLLDIR.joinpath(*key)
        rel = "/".join(key)
        up = "../" * len(key)
        title = group_title(n["kind"], n["name"], n["parent_name"])
        children = sorted(n["children"], key=lambda k: nodes[k]["name"])
        entries = [(nodes[k]["name"], f"{k[-1]}/README.md", nodes[k]["rows"]) for k in children]
        entries += [(parts[i]["city"], f"{gs.BROWSER}/{gs.COLL}/{rel}/{i}/{i}.json",
                     parts[i]["rows"]) for i in sorted(n["items"], key=lambda i: parts[i]["city"])]
        what = {"continent": "countries", "country": "cities" if not n["children"] else
                "admin areas", "admin": "cities"}[n["kind"]]
        desc = (f"The {n['rows']:,} Global Streetscapes images in {n['name']}"
                + (f", {n['parent_name']}" if n["kind"] == "admin" else "")
                + f", grouped by {what}: {len(n['files'])} "
                + ("city" if len(n["files"]) == 1 else "cities") + " in all. Each city is one item "
                  "whose data asset is a GeoParquet of its images. Read the "
                  f"[collection agent guide]({up}AGENTS.md) before you query.")
        links = [
            link("root", f"{up}../catalog.json", "application/json", ROOT_TITLE),
            link("parent", "../collection.json" if len(key) == 1 else "../catalog.json",
                 "application/json", COLL_TITLE if len(key) == 1 else "Parent catalog"),
            link("self", f"{gs.PUBLIC}/{gs.COLL}/{rel}/catalog.json", "application/json", title),
            link("describedby", "./README.md", "text/markdown", "Catalog README"),
            link("agents", "./AGENTS.md", "text/markdown", "Catalog agent guide"),
            *nav_links(f"{gs.COLL}/{rel}/catalog.json", title),
            *[link("child", f"./{k[-1]}/catalog.json", "application/json",
                   group_title(nodes[k]["kind"], nodes[k]["name"], nodes[k]["parent_name"]))
              for k in children],
            *[link("item", f"./{i}/{i}.json", "application/geo+json", item_title(parts[i]))
              for i in sorted(n["items"])],
        ]
        dump(d / "catalog.json", {
            "type": "Catalog", "stac_version": STAC, "stac_extensions": [PORTOLAN],
            "id": f"{gs.COLL}-{'-'.join(key)}", "title": title, "description": desc,
            "updated": synced, "links": links})
        hint = (f"The data browser opens each city from its row above. "
                f"Item JSON sits in `<item-id>/<item-id>.json` below this folder; the GeoParquet "
                f"is at `{gs.PUBLIC}/{gs.COLL}/data/<item-id>.parquet`.")
        (d / "README.md").write_text(sub_readme(title, f"{gs.COLL}/{rel}/catalog.json", desc,
                                                entries, hint, synced))
        p0 = parts[n["files"][0]]
        sq = lambda v: (v or "").replace("'", "''")  # noqa: E731
        where = " AND ".join(
            [f"\"streetscapes:continent\" = '{sq(p0['continent'])}'"]
            + ([f"\"streetscapes:country\" = '{sq(p0['country'])}'"] if len(key) > 1 else [])
            + ([f"\"streetscapes:admin_name\" = '{sq(p0['admin_name'])}'"] if len(key) > 2 else []))
        (d / "AGENTS.md").write_text(sub_agents(title, sorted(n["files"]), up, where))
    tops = sorted([k for k in nodes if len(k) == 1], key=lambda k: nodes[k]["name"])
    return items, [(f"./{k[0]}/catalog.json", group_title("continent", nodes[k]["name"], None))
                   for k in tops]


# ------------------------------------------------------------------ collection

def collection(rep: dict, cols: list[dict], up: dict, mirror: dict, children) -> dict:
    synced = up["synced"]
    pm = rep["pmtiles"]
    assets = {
        "items": {
            "href": "./items.parquet", "type": PARQUET,
            "title": "Item index (stac-geoparquet)",
            "description": "One row per city item, with its data asset, bbox and time span: "
                           "the stac-geoparquet mirror of the item JSON.",
            "roles": ["collection-mirror"], **mirror},
        "pmtiles": {
            "href": f"./{gs.COLL}.pmtiles", "type": "application/vnd.pmtiles",
            "title": f"Image points, PMTiles (layer: {gs.TILE_LAYER})",
            "description": (
                f"Vector tiles of the image points, zoom {pm['minzoom']} to {pm['maxzoom']}. "
                "The tiles are a thinned sample at every zoom, including the highest: below "
                "zoom 10 tippecanoe keeps a share of the points, and at every zoom it drops "
                "points from dense tiles to keep each tile small, so a dense city shows far "
                "fewer points than it holds. Count and look up images in the GeoParquet, the "
                "only complete copy. Carries only "
                + ", ".join(f"`{c}`" for c in pm["tile_columns"])
                + " (`gvi` is `green_view_index` rounded to 3 decimals); query the GeoParquet "
                  "for the rest."),
            "roles": ["visual", "overview"],
            "file:size": pm["file:size"], "file:checksum": pm["file:checksum"],
            "pmtiles:layers": [gs.TILE_LAYER]},
    }
    for sid, title, desc, default in STYLES:
        path = COLLDIR / "styles" / f"{sid}.json"
        assets[f"style-{sid}"] = file_asset(path, f"./styles/{sid}.json",
                                            "application/vnd.mapbox.style+json", title, desc,
                                            ["style", "default"] if default else ["style"])
    thumb = COLLDIR / "thumbnail.png"
    if thumb.exists():
        assets["thumbnail"] = file_asset(
            thumb, "./thumbnail.png", "image/png", "Image points by source, over a light basemap",
            "Render of the default style (image source) at the collection's extent.",
            ["thumbnail"])
    links = [
        link("root", "../catalog.json", "application/json", ROOT_TITLE),
        link("parent", "../catalog.json", "application/json", ROOT_TITLE),
        link("self", f"{gs.PUBLIC}/{gs.COLL}/collection.json", "application/json", COLL_TITLE),
        link("describedby", "./README.md", "text/markdown", "Collection README"),
        link("agents", "./AGENTS.md", "text/markdown", "Collection agent guide"),
        *via_links(),
        link("cite-as", gs.PAPER_DOI, "text/html", "Hou et al. 2024, ISPRS J. Photogramm. "
                                                   "Remote Sens. 215: 216-238"),
        license_link(),
        link("pmtiles", f"./{gs.COLL}.pmtiles", "application/vnd.pmtiles",
             f"Image points, PMTiles (layer: {gs.TILE_LAYER})",
             **{"pmtiles:layers": [gs.TILE_LAYER]}),
        *[link("child", h, "application/json", t) for h, t in children],
        *nav_links(f"{gs.COLL}/collection.json", COLL_TITLE),
    ]
    return {
        "type": "Collection", "stac_version": STAC,
        "stac_extensions": [PORTOLAN, FILE_EXT, TABLE_EXT, WEBMAP_EXT, SCI_EXT],
        "id": gs.COLL, "title": COLL_TITLE,
        "description": (
            f"Global Streetscapes, by the [Urban Analytics Lab]({gs.UAL_HOME}) of the National "
            f"University of Singapore, describes {rep['rows']:,} crowdsourced street-level images "
            f"from Mapillary and KartaView in {rep['cities']} cities of {rep['countries']} "
            f"countries, with {rep['columns']} columns per image: capture metadata, the city "
            "and administrative area, climate zone, degree of urbanisation, the nearest "
            "OpenStreetMap street, speed along the capture sequence, and what computer-vision "
            "models see in the image (pixel shares of 65 classes, object counts, weather, "
            "lighting, scene type and perceived safety). Here the publisher's 21 tables are "
            "joined on `uuid` into one GeoParquet per city with a point geometry. The images "
            "are not copied: each row keeps its platform image id. Read the "
            "[agent guide](AGENTS.md) before you query."),
        "license": "CC-BY-SA-4.0",
        "keywords": ["street view imagery", "street-level imagery", "urban analytics", "GeoAI",
                     "Mapillary", "KartaView", "computer vision", "green view index",
                     "volunteered geographic information", "cities"],
        "providers": providers(),
        "attribution": gs.ATTRIBUTION,
        "sci:citation": gs.CITATION,
        "sci:doi": "10.1016/j.isprsjprs.2024.06.023",
        "extent": {"spatial": {"bbox": [rep["bbox"]]},
                   "temporal": {"interval": [[rep["start"], rep["end"]]]}},
        "updated": synced,
        "processing_notes": (
            f"tools/fetch.py downloads data/parquet/<table>.parquet for the 21 tables, info.csv, "
            f"cities688.csv and data/metadata_common_attributes.csv from the Hugging Face "
            f"dataset {gs.HF_DATASET} at revision {rep['revision']}, checking each file's sha256 "
            "against the revision's LFS listing. tools/build_data.py joins the tables on uuid "
            "(left joins from metadata_common_attributes, one row per image; it stops on a "
            "repeated uuid, an orphan uuid, or a source or orig_id that differs from the base "
            "table), renames the columns two tables share (osm tunnel and bridge to tunnel_1 "
            "and bridge_1, as the publisher's combined streetscapes.parquet names them; gadm "
            "COUNTRY to gadm_COUNTRY; the 65 instances class columns get the prefix instances_), "
            "replaces lat and lon with a point geometry, and takes datetime_local from the CSV, "
            "because the Parquet copy keeps the UTC instant and drops the local offset. It "
            "writes one GeoParquet 1.1 (zstd, bbox covering) per simplemaps city, rows sorted "
            "along a Hilbert curve over the city's extent, and stops when a city's row count "
            "differs from img_count in cities688.csv. Tiles: tippecanoe, zoom "
            f"{pm['minzoom']} to {pm['maxzoom']}, base zoom 10, drop rate 2, and "
            "--drop-densest-as-needed, which thins dense tiles at every zoom. "
            f"Last data change: {synced}."),
        "assets": assets,
        "item_assets": {"data": {"type": PARQUET, "roles": ["data"],
                                 "title": "Images of one city, GeoParquet"}},
        "links": links,
        "table:columns": table_columns(cols),
        "table:row_count": rep["rows"],
    }


# ------------------------------------------------------------------ READMEs

def profile_line(prof: list, limit: int = 8) -> str:
    shown = [f"{'null' if v is None else v} ({c:,})" for v, c in prof[:limit]]
    return "; ".join(shown) + ("; ..." if len(prof) > limit else "")


def column_groups(cols: list[dict]) -> str:
    by: dict[str, list[str]] = {}
    for c in cols:
        by.setdefault(c["table"] or "added by this mirror", []).append(c["name"])
    rows = ["| Upstream table | Columns |", "|---|---|"]
    for t, names in by.items():
        shown = ", ".join(f"`{n}`" for n in names[:8]) + (
            f" and {len(names) - 8} more" if len(names) > 8 else "")
        rows.append(f"| {t} | {shown} |")
    return "\n".join(rows)


def coll_readme(coll: dict, rep: dict, cols: list[dict], up_date: str) -> str:
    prof = rep["profiles"]
    src = dict(map(tuple, prof["source"]))
    max_span = max(max(p["bbox"][2] - p["bbox"][0], p["bbox"][3] - p["bbox"][1])
                   for p in rep["partitions"].values())
    years = dict(map(tuple, prof["year"]))
    since2015 = sum(v for k, v in years.items() if k is not None and int(k) >= 2015) / rep["rows"]
    src_share = f"{src.get('Mapillary', 0) / rep['rows']:.0%}"
    big = sorted(rep["partitions"].items(), key=lambda kv: -kv[1]["rows"])[:10]
    big_rows = "\n".join(f"| [{p['city']}, {p['country']}]({gs.BROWSER}/{gs.COLL}/"
                         f"{'/'.join(p['group'])}/{i}/{i}.json) | `{i}` | {p['rows']:,} |"
                         for i, p in big)
    url = f"{gs.PUBLIC}/{gs.COLL}/data/sgp-singapore.parquet"
    styles = "\n".join(f"| {t}{' (default)' if d else ''} | {desc} |" for _, t, desc, d in STYLES)
    return f"""# {coll['title']}

{nav_markdown(f'{gs.COLL}/collection.json')}

{coll['description']}

## What the data describes

Global Streetscapes is "a comprehensive dataset of 10 million street-level images across 688 cities for urban science and analytics" ([Hou et al. 2024]({gs.PAPER_DOI})). The publisher gathered the metadata of street-level images from Mapillary and KartaView, two crowdsourcing platforms, and computed attributes for each image. The [project page]({gs.PROJECT_PAGE}) explains the method; [info.csv in the dataset]({gs.HF_PAGE}/blob/main/info.csv) is the data dictionary that `table:columns` copies.

- **One row is one image.** `uuid` is the publisher's id; `source` and `orig_id` are the platform and its own image id. `sequence_id` and `sequence_index` place the image in its capture sequence.
- **The images are not here.** The publisher's tables do not contain them, and this mirror does not copy them. Mapillary serves images through its API, which needs an access token; the [download guide]({gs.WIKI_IMAGES}) says: "An access token is required to download data from Mapillary." See [AGENTS.md](AGENTS.md#finding-the-image).
- **Model outputs are predictions.** `contextual`, `segmentation`, `instances`, `perception` and `places365` columns come from computer-vision models; info.csv says their "Accuracy depends on model performance".

When: {since2015:.0%} of the images are dated 2015 to {rep['end'][:4]}; the recorded dates start in {rep['start'][:4]} because some device clocks were wrong (see Known limitations). The paper was published in 2024, and this mirror is built from the Hugging Face revision of {up_date} (`{rep['revision'][:7]}`).

Rows by source: {profile_line(prof['source'])}. Rows by continent: {profile_line(prof['continent'])}.

## Partitions

One item per city: {rep['cities']} items, grouped into subcatalogs by continent, country and, for the {len({tuple(p['group'][:2]) for p in rep['partitions'].values() if len(p['group']) == 3})} countries with {gs.ADMIN_SPLIT} or more cities, admin area. Each item's `data` asset is `{gs.PUBLIC}/{gs.COLL}/data/<item-id>.parquet`; the item id is the publisher's (simplemaps) `iso3` code in lower case and the city name, such as `sgp-singapore`. `iso3` is the ISO 3166-1 alpha-3 code except for three simplemaps codes: `xks` (Kosovo), `xsv` (Svalbard) and `xwb` (West Bank). Look up an id in items.parquet rather than building it. [items.parquet]({gs.PUBLIC}/{gs.COLL}/items.parquet) indexes every item with its bbox and file.

The ten largest cities:

| City | Item id | Images |
|---|---|---|
{big_rows}

## Quick start

The images of one city, with DuckDB:

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SELECT uuid, source, orig_id, datetime_local, platform, weather, green_view_index, geometry
FROM read_parquet('{url}')
LIMIT 10;
```

Every city at once: `read_parquet('{gs.S3_PUBLIC}/{gs.COLL}/data/*.parquet')`. More recipes are in [AGENTS.md](AGENTS.md).

## Columns

{len(cols)} columns, each described in `table:columns` of [collection.json](collection.json) with the publisher's own wording from info.csv. By upstream table:

{column_groups(cols)}

Renamed: the 65 `instances` class columns carry the prefix `instances_` (the same class names are pixel counts in `segmentation`); osm `tunnel` and `bridge` are `tunnel_1` and `bridge_1`, as in the publisher's combined file; gadm `COUNTRY` is `gadm_COUNTRY`. Dropped: `lat` and `lon`, which `geometry` holds. Added: `datetime_utc`, `geometry`, `bbox`.

## Map styles

All three styles read [{gs.COLL}.pmtiles]({gs.PUBLIC}/{gs.COLL}/{gs.COLL}.pmtiles). Point layers draw no legend in the data browser.

| Style | What it shows |
|---|---|
{styles}

## Fitness for use

- Each city file covers one small area, not the whole city. The [project page]({gs.PROJECT_PAGE}) says: "In total, we have covered the city centres (2 x 2 km) of 688 cities." In the data, no city spans more than {max_span:.3f} degrees of longitude or latitude (about 2.4 km at the equator, less towards the poles), and the area is not always the downtown: `usa-new-york` lies in Brooklyn. Check an item's bbox, and do not read a city's image count or median as a figure for the whole city or compare raw counts between cities.
- The publisher's suggested uses: street view imagery "has been used widely by researchers globally in a variety of domains, e.g. for assessing walkability, mapping the amount of greenery at a very high resolution, understanding human perception of cities, tracking changes in urban environments, and assessing parks and other open spaces" (project page). The attributes let you select the images fit for one purpose, such as pedestrian views for walkability.
- The labels are model predictions. The project page says: "Labels are not 100% correct, and the accuracy of some of them is around 70%", and "Global Streetscapes is an experimental research prototype and largely a proof of concept". Do not treat a single image's label or perception score as ground truth; aggregate, and check the accuracy in the paper's Table 3.
- Coverage is uneven: {src_share} of the images come from Mapillary, and both platforms are crowdsourced, so coverage follows where contributors drove or walked, not a designed sample. The publisher sampled "at least a few cities (always including the capital)" per country (project page), so countries differ in how many cities they have.
- Not suited to: counting streets, buildings or people in a whole city; measuring change in a city that has few images per year; identifying individuals (the images are not here, and platform terms apply to them).

## Known limitations

- `datetime_local` in the publisher's Parquet files is the UTC instant with the local offset dropped; this mirror restores the local time from metadata_common_attributes.csv. The ephem table's `utc_offset_s` does not always match the offset in that CSV; see [AGENTS.md](AGENTS.md#time).
- `instances`, `perception` and `segmentation` store `orig_id` as a floating-point number, which rounds Mapillary ids above 2^53. This mirror takes `orig_id` from metadata_common_attributes, where it is an integer.
- info.csv names places365's column `Safe`; the column is `place`. info.csv lists one `mly_computed_geometry` field; the files hold `mly_computed_geometry.type` and `mly_computed_geometry.coordinates`.
- The image URL columns (`kv_fileurl*`, `mly_mesh.url`, `mly_sfm_cluster.url`) are copied as the publisher recorded them and do not serve the files: the Mapillary URLs are signed links that expired, and the KartaView API and storage hosts did not answer when this mirror was built (2026-12-25). Check again with `curl -s -o /dev/null -w '%{{http_code}}\\n' --max-time 30 'https://api.openstreetcam.org/2.0/photo/?id=1'`.
- Some capture dates come from wrong device clocks: the earliest `datetime_utc` is {rep['start'][:10]}, and {dict(map(tuple, prof['year'])).get(1970, 0):,} images carry the year 1970, the start of Unix time. The temporal extent keeps them; filter on `year` before you study change over time.
- Many KartaView fields are described in info.csv as "[insufficient documentation]"; those descriptions are kept as they are.

## License and attribution

[CC BY-SA 4.0]({gs.LICENSE_URL}). The [project page]({gs.PROJECT_PAGE}) says: "{gs.LICENSE_QUOTE}", and "{gs.MENTION_QUOTE}". Share-alike applies: a dataset derived from these tables, this mirror included, is released under CC BY-SA 4.0. The images are not part of the release and keep the terms of [Mapillary]({gs.MAPILLARY}) and [KartaView]({gs.KARTAVIEW}).

Cite: {gs.CITATION}

## Provenance

{coll['processing_notes']}
"""


def root_readme(rep: dict) -> str:
    return f"""# {ROOT_TITLE}

{nav_markdown('catalog.json')}

A Portolan mirror of [Global Streetscapes]({gs.PROJECT_PAGE}), by the [Urban Analytics Lab]({gs.UAL_HOME}) of the National University of Singapore: {rep['rows']:,} crowdsourced street-level images from Mapillary and KartaView in {rep['cities']} cities, each described by the publisher's attribute tables. Here the tables are joined into one GeoParquet per city, with point geometry and map tiles. The images themselves stay on their platforms.

| Collection | Id | Images | Cities |
|---|---|---|---|
| [{COLL_TITLE}]({gs.BROWSER}/{gs.COLL}/collection.json) ([README]({gs.COLL}/README.md)) | `{gs.COLL}` | {rep['rows']:,} | {rep['cities']} |

Start with the [agent guide](AGENTS.md).

## License

[CC BY-SA 4.0]({gs.LICENSE_URL}), as the publisher released the dataset. Attribute it to the Urban Analytics Lab, NUS, and cite [Hou et al. 2024]({gs.PAPER_DOI}); the publisher also asks you to mention Mapillary and KartaView. Share-alike: what you derive from these tables is CC BY-SA 4.0 as well.

## How this mirror stays current

A [weekly workflow]({gs.REPO}/blob/main/.github/workflows/sync.yml) asks the Hugging Face API for the dataset's current revision and the hashes of the files this mirror reads. When nothing changed, it stops. When a file changed, it opens an issue in the [source repository]({gs.REPO}) for a maintainer rebuild, because a rebuild joins 12 GB of tables, more than a CI runner holds. See the [repository README]({gs.REPO}#how-this-mirror-stays-current).

## Provenance

Source: the [Global Streetscapes dataset on Hugging Face]({gs.HF_PAGE}), revision `{rep['revision']}`. See the [collection README]({gs.COLL}/README.md#provenance).
"""


# ------------------------------------------------------------------ main

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--data-dir", type=Path)
    args = ap.parse_args(argv)
    rep = json.loads(REPORT.read_text())
    cols = json.loads(COLUMNS.read_text())
    up = json.loads(UPSTREAM.read_text())
    if up["revision"] != rep["revision"]:
        raise SystemExit("tools/upstream.json and tools/build_report.json name different revisions")

    # Regenerate the subcatalog tree from scratch so no stale city survives.
    for d in COLLDIR.iterdir() if COLLDIR.exists() else []:
        if d.is_dir() and d.name != "styles":
            shutil.rmtree(d)
    for sid, style in styles().items():
        dump(COLLDIR / "styles" / f"{sid}.json", style)
    items, children = build_tree(rep["partitions"], up["synced"])
    cpath = COLLDIR / "collection.json"
    if args.data_dir:
        mirror = write_items_parquet(items, args.data_dir / gs.COLL / "items.parquet")
    else:
        old = json.loads(cpath.read_text())["assets"]["items"] if cpath.exists() else None
        if not old or "file:size" not in old:
            raise SystemExit("no size and checksum for items.parquet: pass --data-dir")
        mirror = {"file:size": old["file:size"], "file:checksum": old["file:checksum"]}
    coll = collection(rep, cols, up, mirror, children)
    dump(cpath, coll)
    (COLLDIR / "README.md").write_text(coll_readme(coll, rep, cols, up["revision_date"]))

    root = {
        "type": "Catalog", "stac_version": STAC, "stac_extensions": [PORTOLAN],
        "id": gs.SLUG, "title": ROOT_TITLE,
        "description": (
            f"Mirror of [Global Streetscapes]({gs.PROJECT_PAGE}) by the NUS Urban Analytics Lab: "
            f"the attributes of {rep['rows']:,} street-level images from Mapillary and KartaView "
            f"in {rep['cities']} cities, joined into one GeoParquet per city with point geometry "
            "and map tiles. The images stay on their platforms. CC BY-SA 4.0. Start with the "
            "[agent guide](AGENTS.md)."),
        "updated": up["synced"],
        "links": [
            link("root", "./catalog.json", "application/json", ROOT_TITLE),
            link("self", f"{gs.PUBLIC}/catalog.json", "application/json", ROOT_TITLE),
            link("describedby", "./README.md", "text/markdown", "Catalog README"),
            link("agents", "./AGENTS.md", "text/markdown", "Catalog agent guide"),
            link("icon", "./_assets/icon.png", "image/png",
                 "Street-view pin (drawn for this mirror, not a NUS or UAL logo)"),
            *via_links(),
            license_link(),
            link("child", f"./{gs.COLL}/collection.json", "application/json", COLL_TITLE),
            *nav_links("catalog.json", ROOT_TITLE),
        ],
    }
    dump(CATALOG / "catalog.json", root)
    (CATALOG / "README.md").write_text(root_readme(rep))
    print(f"catalog written: {len(items)} items")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
