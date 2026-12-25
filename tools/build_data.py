#!/usr/bin/env python3
"""Build the city-partitioned GeoParquet and the PMTiles from the Global
Streetscapes attribute tables.

    python3 tools/build_data.py --src /scratch/work/global-streetscapes/src \\
        --out ../global-streetscapes-work/publish --tmp /scratch/work/global-streetscapes/tmp \\
        [--memory 36GB] [--skip-tiles]

Inputs (tools/fetch.py writes them under --src at one dataset revision):
data/parquet/<table>.parquet for every table in gs.TABLES, info.csv,
cities688.csv and data/metadata_common_attributes.csv.

What it does:

1. Joins the 21 tables on uuid, from metadata_common_attributes (one row per
   image). Every table must have unique uuids, only uuids of the base table,
   and the same source and orig_id as the base table for each uuid.
2. Renames the columns that two tables share (gs.RENAMES, gs.INSTANCE_PREFIX),
   replaces lat and lon with a point geometry, and replaces datetime_local
   with the local clock time from the CSV and adds datetime_utc.
3. Sorts the rows of each city along a Hilbert curve over the city's extent
   and writes one GeoParquet 1.1 (zstd, bbox covering) per city to
   <out>/streetscapes/data/<item-id>.parquet. The item id is the lower-case
   ISO3 code and the city's ASCII name, e.g. jpn-urasoe. To bound memory it
   works in two passes: pass 1 writes each table split by city under
   <tmp>/parts/<table>/_city=<city_id>/ (one table at a time, joined only to
   a small key table); pass 2 joins one city's pieces at a time.
4. Writes <out>/streetscapes/streetscapes.pmtiles (tippecanoe) with
   gs.TILE_COLUMNS.

Guards also stop the build when a city's row count differs from img_count in
cities688.csv, or the sum of partitions differs from the base table.

Writes tools/columns.json (every output column with its type, source table
and info.csv description) and tools/build_report.json (counts, extents,
checksums, per-city partitions and the value profiles the styles use).
Outputs are written in <out>.staging and moved into <out> only after every
guard passed.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gs  # noqa: E402

import duckdb  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "tools" / "build_report.json"
COLUMNS = ROOT / "tools" / "columns.json"
TILE_MINZOOM, TILE_MAXZOOM, TILE_BASEZOOM = 0, 14, 10
ROW_GROUP = 50_000
MARKER = ".promotion-incomplete"  # tools/upload_data.py checks for it


def lit(value) -> str:
    return "'" + str(value).replace("'", "''") + "'"


def q(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def check(cond: bool, msg: str) -> None:
    if not cond:
        raise SystemExit(f"guard failed: {msg}")


def file_multihash(path: Path) -> str:
    """sha2-256 multihash of a file, as file:checksum holds it."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return "1220" + h.hexdigest()


def slug(text: str) -> str:
    ascii_ = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-z0-9]+", "-", ascii_.lower()).strip("-")
    if not s:
        raise SystemExit(f"cannot make a slug from {text!r}")
    return s


# ------------------------------------------------------------------ dictionary

def read_dictionary(path: Path) -> tuple[dict, dict]:
    """(table, field) -> (format, explanation); table -> (overview, notes)."""
    fields, tables = {}, {}
    cur = None
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    for r in rows[1:]:
        if r[1]:
            cur = r[1].removesuffix(".csv")
            tables[cur] = (r[2].strip(), r[3].strip())
        fields[(cur, r[4].strip())] = (r[5].strip(), r[6].strip())
    return fields, tables


def output_name(table: str, col: str) -> str:
    if table == "instances" and col not in gs.KEYS:
        return gs.INSTANCE_PREFIX + col
    return gs.RENAMES.get((table, col), col)


def describe(fields: dict, table: str, col: str) -> str:
    key = (table, gs.DICTIONARY_ALIASES.get((table, col), col))
    if key not in fields:
        raise SystemExit(f"info.csv does not describe {table}.{col}")
    desc = fields[key][1].strip()
    if table == "instances":
        desc = f"{desc} of class {col} (instances table; prefixed {gs.INSTANCE_PREFIX} here)"
    elif table == "segmentation" and col not in ("Total", "green_view_index", "sky_view_index"):
        desc = f"{desc} {col}"
    if (table, col) in gs.RENAMES:
        desc += f" (upstream column {table}.{col}, renamed to avoid a clash)"
    if (table, col) in gs.DICTIONARY_ALIASES:
        desc += (f" (info.csv lists this field as {gs.DICTIONARY_ALIASES[(table, col)]!r})")
    return desc


# ------------------------------------------------------------------ database

def connect(memory: str, tmp: Path):
    tmp.mkdir(parents=True, exist_ok=True)
    db = tmp / "build.duckdb"
    for p in (db, db.with_suffix(".duckdb.wal")):
        p.unlink(missing_ok=True)
    con = duckdb.connect(str(db))
    con.execute(f"SET memory_limit={lit(memory)}")
    con.execute(f"SET temp_directory={lit(tmp / 'spill')}")
    con.execute("SET threads=16")
    con.execute("SET preserve_insertion_order=true")
    con.execute("INSTALL spatial; LOAD spatial")
    con.execute("SET geometry_always_xy = true")
    # TIMESTAMPTZ values reach Python in the session zone; keep it UTC so the
    # item and collection time bounds are UTC on any machine.
    con.execute("SET TimeZone = 'UTC'")
    return con


def load(con, src: Path) -> dict[str, list[tuple[str, str]]]:
    schema = {}
    for t in gs.TABLES:
        path = src / "data" / "parquet" / f"{t}.parquet"
        con.execute(f"CREATE VIEW {q('t_' + t)} AS SELECT * FROM read_parquet({lit(path)})")
        schema[t] = [(r[0], r[1]) for r in con.execute(f"DESCRIBE {q('t_' + t)}").fetchall()]
        check([c for c, _ in schema[t][:3]] == list(gs.KEYS), f"{t} starts with {gs.KEYS}")
    return schema


def guards(con) -> dict:
    base = "t_metadata_common_attributes"
    n, u = con.execute(f"SELECT count(*), count(DISTINCT uuid) FROM {base}").fetchone()
    check(n == u, "uuid is unique in metadata_common_attributes")
    counts = {"metadata_common_attributes": n}
    for t in gs.TABLES[1:]:
        tn, tu, orphan, differ = con.execute(f"""
            SELECT count(*), count(DISTINCT x.uuid),
                   count(*) FILTER (WHERE b.uuid IS NULL),
                   count(*) FILTER (WHERE b.uuid IS NOT NULL AND
                                    (x.source IS DISTINCT FROM b.source OR
                                     x.orig_id IS NULL OR
                                     abs(x.orig_id::DOUBLE - b.orig_id::DOUBLE)
                                       > abs(b.orig_id::DOUBLE) * 1e-15))
            FROM {q('t_' + t)} x LEFT JOIN {base} b USING (uuid)""").fetchone()
        check(tn == tu, f"uuid is unique in {t}")
        check(orphan == 0, f"{t}: {orphan} uuids not in metadata_common_attributes")
        check(differ == 0, f"{t}: {differ} rows whose source or orig_id differ from the base beyond float rounding")
        counts[t] = tn
    # Some tables store orig_id as DOUBLE, which rounds Mapillary ids above 2^53;
    # the output takes orig_id from the base table (BIGINT). A relative difference
    # of at most 1e-15 (a few units in the last place) is that rounding, not a
    # different image; uuid already matched.
    bad = con.execute(f"""SELECT count(*) FROM {base}
                          WHERE lat IS NULL OR lon IS NULL OR abs(lat) > 90 OR abs(lon) > 180
                       """).fetchone()[0]
    check(bad == 0, f"{bad} images without a valid lat and lon")
    return counts


def build_columns(schema: dict, fields: dict) -> list[dict]:
    cols = [{"name": k, "type": dict(schema["metadata_common_attributes"])[k],
             "table": "metadata_common_attributes",
             "description": fields[("metadata_common_attributes", k)][1]} for k in gs.KEYS]
    for t in gs.TABLES:
        for c, typ in schema[t]:
            if c in gs.KEYS or (t, c) in gs.DROPPED:
                continue
            if (t, c) == ("metadata_common_attributes", "datetime_local"):
                cols.append({"name": "datetime_local", "type": "TIMESTAMP", "table": t,
                             "upstream": "datetime_local", "description": gs.DERIVED["datetime_local"]})
                cols.append({"name": "datetime_utc", "type": "TIMESTAMP WITH TIME ZONE",
                             "table": None, "description": gs.DERIVED["datetime_utc"]})
                continue
            cols.append({"name": output_name(t, c), "type": typ, "table": t, "upstream": c,
                         "description": describe(fields, t, c)})
    cols.append({"name": "geometry", "type": "GEOMETRY", "table": None,
                 "description": gs.DERIVED["geometry"]})
    names = [c["name"].lower() for c in cols]
    dupes = sorted({n for n in names if names.count(n) > 1})
    check(not dupes, f"output column names clash: {dupes}")
    return cols


def load_datetimes(con, src: Path) -> None:
    csv_path = src / "data" / "metadata_common_attributes.csv"
    con.execute(f"""
        CREATE TABLE dt AS
        SELECT uuid,
               substr(dl, 1, length(dl) - 6)::TIMESTAMP AS datetime_local,
               dl::TIMESTAMPTZ AS datetime_utc
        FROM (SELECT uuid, datetime_local AS dl
              FROM read_csv({lit(csv_path)}, header = true,
                            types = {{'uuid': 'VARCHAR', 'datetime_local': 'VARCHAR'}}))""")
    n, bad, differ, hour_off = con.execute(r"""
        SELECT count(*),
               count(*) FILTER (WHERE d.datetime_local IS NULL OR d.datetime_utc IS NULL),
               count(*) FILTER (WHERE d.datetime_utc IS DISTINCT FROM timezone('UTC', m.datetime_local)),
               count(*) FILTER (WHERE hour(d.datetime_local) IS DISTINCT FROM m.hour)
        FROM t_metadata_common_attributes m LEFT JOIN dt d USING (uuid)""").fetchone()
    check(bad == 0, f"{bad} images with no parsable datetime_local in the CSV")
    check(differ == 0, f"{differ} images whose CSV instant differs from the Parquet datetime_local")
    check(hour_off == 0, f"{hour_off} images whose local CSV hour differs from hour")


# ------------------------------------------------------------------ cities

def city_table(con, src: Path) -> list[dict]:
    rows = con.execute(f"""
        SELECT city_id, city, city_ascii, country, iso2, iso3, admin_name, continent, img_count,
               population, capital
        FROM read_csv({lit(src / 'cities688.csv')}, header = true, all_varchar = true)
        ORDER BY continent, country, admin_name, city""").fetchall()
    keys = ["city_id", "city", "city_ascii", "country", "iso2", "iso3", "admin_name", "continent",
            "img_count", "population", "capital"]
    cities = [dict(zip(keys, r)) for r in rows]
    per_country: dict[str, int] = {}
    for c in cities:
        check(c["continent"] in gs.CONTINENT_ORDER, f"unknown continent {c['continent']}")
        check(bool(c["iso3"]), f"{c['city']} has no iso3")
        per_country[c["country"]] = per_country.get(c["country"], 0) + 1
    ids: dict[str, int] = {}
    for c in cities:
        base = f"{c['iso3'].lower()}-{slug(c['city_ascii'] or c['city'])}"
        ids[base] = ids.get(base, 0) + 1
    for c in cities:
        base = f"{c['iso3'].lower()}-{slug(c['city_ascii'] or c['city'])}"
        c["id"] = base if ids[base] == 1 else f"{base}-{c['city_id']}"
        c["img_count"] = int(c["img_count"])
        c["city_id"] = int(c["city_id"])
        group = [slug(c["continent"]), slug(c["country"])]
        if per_country[c["country"]] >= gs.ADMIN_SPLIT:
            group.append(slug(c["admin_name"] or "no-admin-area"))
        c["group"] = group
    check(len({c["id"] for c in cities}) == len(cities), "item ids are unique")
    return cities


# ------------------------------------------------------------------ writers

def geo_metadata(bbox: list[float]) -> str:
    return json.dumps({
        "version": "1.1.0", "primary_column": "geometry",
        "columns": {"geometry": {
            "encoding": "WKB", "geometry_types": ["Point"], "bbox": bbox,
            "covering": {"bbox": {k: ["bbox", k] for k in ("xmin", "ymin", "xmax", "ymax")}}}}})


def split_by_city(con, parts: Path) -> None:
    """Pass 1: write the base rows and each joined table as Parquet partitions
    by city (<parts>/<table>/_city=<city_id>/), streaming one table at a time."""
    parts.mkdir(parents=True, exist_ok=True)
    con.execute(f"""COPY (SELECT * FROM base) TO {lit(parts / 'base')}
                    (FORMAT parquet, PARTITION_BY (_city), COMPRESSION zstd)""")
    for t in gs.TABLES[1:]:
        con.execute(f"""COPY (SELECT x.* EXCLUDE (source, orig_id), k._city
                              FROM {q('t_' + t)} x JOIN base k USING (uuid))
                        TO {lit(parts / t)} (FORMAT parquet, PARTITION_BY (_city),
                                             COMPRESSION zstd)""")
        con.execute(f"CREATE TABLE {q('e_' + t)} AS SELECT * EXCLUDE (source, orig_id) "
                    f"FROM {q('t_' + t)} LIMIT 0")


def city_sql(cols: list[dict], parts: Path, city_id: int) -> str:
    """Pass 2: the join for one city, from its partitions."""
    def src(t: str) -> str:
        d = parts / t / f"_city={int(city_id)}"
        if d.is_dir():
            return f"read_parquet({lit(str(d) + '/*.parquet')})"
        return q("e_" + t)  # no row of this table in the city (e.g. no KartaView image)
    sel = []
    for c in cols:
        if c["name"] in gs.KEYS or c["name"] in ("datetime_local", "datetime_utc"):
            sel.append(f"b.{q(c['name'])}")
        elif c["name"] == "geometry":
            continue
        else:
            alias = "b" if c["table"] == gs.TABLES[0] else q("j_" + c["table"])
            sel.append(f"{alias}.{q(c['upstream'])} AS {q(c['name'])}")
    joins = "\n".join(f"LEFT JOIN {src(t)} {q('j_' + t)} ON {q('j_' + t)}.uuid = b.uuid"
                      for t in gs.TABLES[1:])
    return (f"SELECT {', '.join(sel)},\n"
            "  ST_AsWKB(ST_Point(b._lon, b._lat)) AS geometry,\n"
            "  struct_pack(xmin := b._lon, ymin := b._lat, xmax := b._lon, ymax := b._lat) AS bbox\n"
            f"FROM {src('base')} b\n{joins}\nORDER BY b._h")


def write_city(con, cols: list[dict], parts: Path, city_id: int, bbox: list[float],
               dest: Path) -> int:
    dest.parent.mkdir(parents=True, exist_ok=True)
    con.execute(f"""
        COPY ({city_sql(cols, parts, city_id)})
        TO {lit(dest)} (FORMAT parquet, COMPRESSION zstd, COMPRESSION_LEVEL 9,
                        ROW_GROUP_SIZE {ROW_GROUP}, GEOPARQUET_VERSION 'NONE',
                        KV_METADATA {{geo: {lit(geo_metadata(bbox))}}})""")
    return con.execute(f"SELECT count(*) FROM read_parquet({lit(dest)})").fetchone()[0]


def gpio_check(path: Path) -> None:
    res = subprocess.run(["gpio", "check", "all", str(path)], capture_output=True, text=True)
    check(res.returncode == 0, f"gpio check failed on {path}:\n{res.stdout[-3000:]}{res.stderr[-2000:]}")


def set_center_zoom(path: Path, zoom: int) -> None:
    """tippecanoe puts center_zoom at the densest tile's zoom; set it to `zoom`
    (byte 118 of the PMTiles v3 header is the center zoom)."""
    with path.open("r+b") as f:
        head = bytearray(f.read(127))
        check(head[:7] == b"PMTiles" and head[7] == 3, f"{path} is not PMTiles v3")
        head[118] = zoom
        f.seek(0)
        f.write(head)


def tiles(con, files: str, dest: Path, tmp: Path) -> dict:
    fgb = tmp / "tiles.fgb"
    fgb.unlink(missing_ok=True)
    cols = ", ".join(q(c) for c in gs.TILE_COLUMNS)
    con.execute(f"""COPY (SELECT {cols}, round(green_view_index, 3)::DOUBLE AS gvi,
                                 geometry
                          FROM read_parquet({lit(files)}))
                    TO {lit(fgb)} (FORMAT gdal, DRIVER 'FlatGeobuf', SRS 'EPSG:4326')""")
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["tippecanoe", "-o", str(dest), "--force", "-q", "-l", gs.TILE_LAYER,
                    f"-Z{TILE_MINZOOM}", f"-z{TILE_MAXZOOM}", f"-B{TILE_BASEZOOM}", "-r2",
                    "--drop-densest-as-needed",
                    "--attribution", gs.ATTRIBUTION, "-n", "Global Streetscapes image points",
                    str(fgb)], check=True)
    fgb.unlink()
    set_center_zoom(dest, 2)
    return {"file:size": dest.stat().st_size, "file:checksum": file_multihash(dest),
            "minzoom": TILE_MINZOOM, "maxzoom": TILE_MAXZOOM,
            "tile_columns": gs.TILE_COLUMNS + ["gvi"]}


def profile(con, col: str, limit: int = 20) -> list:
    return [list(r) for r in con.execute(
        f"SELECT {q(col)}, count(*) FROM img GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT {limit}").fetchall()]


# ------------------------------------------------------------------ main

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--src", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--tmp", type=Path, required=True)
    ap.add_argument("--memory", default="36GB")
    ap.add_argument("--skip-tiles", action="store_true",
                    help="keep the PMTiles entry of the existing build report")
    args = ap.parse_args(argv)
    t0 = time.time()
    manifest = json.loads((args.src / "manifest.json").read_text())
    fields, table_notes = read_dictionary(args.src / "info.csv")
    con = connect(args.memory, args.tmp)
    schema = load(con, args.src)
    counts = guards(con)
    print(f"guards passed ({time.time() - t0:.0f}s)", flush=True)
    cols = build_columns(schema, fields)
    load_datetimes(con, args.src)
    print(f"datetimes checked ({time.time() - t0:.0f}s)", flush=True)

    cities = city_table(con, args.src)
    con.execute("""CREATE TABLE city_ext AS
        SELECT j.city_id, min(b.lon) w, min(b.lat) s, max(b.lon) e, max(b.lat) n
        FROM t_metadata_common_attributes b JOIN t_simplemaps j USING (uuid) GROUP BY 1""")
    con.execute("""CREATE TABLE base AS
        SELECT b.* EXCLUDE (lat, lon, datetime_local), d.datetime_local, d.datetime_utc,
               b.lon AS _lon, b.lat AS _lat, j.city_id AS _city,
               ST_Hilbert(b.lon, b.lat, {'min_x': x.w, 'min_y': x.s,
                                         'max_x': x.e + 1e-9, 'max_y': x.n + 1e-9}::BOX_2D) AS _h
        FROM t_metadata_common_attributes b
        JOIN t_simplemaps j USING (uuid) JOIN city_ext x ON x.city_id = j.city_id
        LEFT JOIN dt d USING (uuid)""")
    total = con.execute("SELECT count(*) FROM base").fetchone()[0]
    check(total == counts["metadata_common_attributes"], f"base holds {total} rows, the table "
          f"{counts['metadata_common_attributes']}")
    parts = args.tmp / "parts"
    if parts.exists():
        shutil.rmtree(parts)
    split_by_city(con, parts)
    print(f"split by city ({time.time() - t0:.0f}s)", flush=True)

    staging = args.out.with_name(args.out.name + ".staging")
    if staging.exists():
        shutil.rmtree(staging)
    per_city = {r[0]: r[1:] for r in con.execute("""
        SELECT _city, count(*), min(_lon), min(_lat), max(_lon), max(_lat),
               min(datetime_utc), max(datetime_utc),
               count(*) FILTER (WHERE source = 'Mapillary'), count(*) FILTER (WHERE source = 'KartaView')
        FROM base GROUP BY 1""").fetchall()}
    check(len(per_city) == len(cities), f"{len(per_city)} cities in the data, 688 expected")
    partitions = {}
    for i, c in enumerate(cities):
        n, w, s, e, nn, t1, t2, mly, kv = per_city[c["city_id"]]
        check(n == c["img_count"], f"{c['id']}: {n} rows, cities688.csv says {c['img_count']}")
        bbox = [float(w), float(s), float(e), float(nn)]
        dest = staging / gs.COLL / "data" / f"{c['id']}.parquet"
        written = write_city(con, cols, parts, c["city_id"], bbox, dest)
        check(written == n, f"{c['id']}: wrote {written} rows of {n}")
        if i % 50 == 0:
            gpio_check(dest)
            print(f"  {i + 1}/{len(cities)} {c['id']} ({time.time() - t0:.0f}s)", flush=True)
        partitions[c["id"]] = {
            **{k: c[k] for k in ("city_id", "city", "city_ascii", "country", "iso2", "iso3",
                                 "admin_name", "continent", "group", "population", "capital")},
            "rows": n, "mapillary": mly, "kartaview": kv,
            "bbox": [round(v, 6) for v in bbox],
            "start": t1.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "end": t2.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "file:size": dest.stat().st_size, "file:checksum": file_multihash(dest)}
    check(sum(p["rows"] for p in partitions.values()) == total, "partitions add up to the base")
    shutil.rmtree(parts)
    print(f"partitions written ({time.time() - t0:.0f}s)", flush=True)
    files = str(staging / gs.COLL / "data" / "*.parquet")
    con.execute(f"CREATE VIEW img AS SELECT * EXCLUDE (geometry, bbox), bbox.xmin AS _lon, "
                f"bbox.ymin AS _lat FROM read_parquet({lit(files)})")
    schema_out = [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM read_parquet({lit(files)})").fetchall()]
    check(schema_out == [c["name"] for c in cols] + ["bbox"], "written columns follow columns.json")

    old = json.loads(REPORT.read_text()) if REPORT.exists() else {}
    if args.skip_tiles:
        pm = old["pmtiles"]
    else:
        pm = tiles(con, files, staging / gs.COLL / f"{gs.COLL}.pmtiles", args.tmp)
        print(f"tiles written ({time.time() - t0:.0f}s)", flush=True)

    ext = con.execute("SELECT min(_lon), min(_lat), max(_lon), max(_lat), min(datetime_utc), "
                      "max(datetime_utc) FROM img").fetchone()
    gvi = con.execute("SELECT quantile_cont(green_view_index, [0.1, 0.25, 0.5, 0.75, 0.9]), "
                      "count(*) FILTER (WHERE green_view_index IS NULL) FROM img").fetchone()
    report = {
        "revision": manifest["revision"],
        "source_files": manifest["files"],
        "rows": total, "cities": len(cities),
        "countries": len({c["country"] for c in cities}),
        "table_rows": counts,
        "columns": len(cols) + 1,
        "bbox": [round(float(v), 6) for v in ext[:4]],
        "start": ext[4].strftime("%Y-%m-%dT%H:%M:%SZ"),
        "end": ext[5].strftime("%Y-%m-%dT%H:%M:%SZ"),
        "profiles": {k: profile(con, k) for k in ("source", "year", "platform", "continent",
                                                  "weather", "lighting_condition", "quality")},
        "green_view_index": {"quantiles": [round(v, 4) for v in gvi[0]], "nulls": gvi[1]},
        "partitions": partitions,
        "pmtiles": pm,
        "table_notes": {t: {"overview": o, "notes": n} for t, (o, n) in table_notes.items()},
    }
    con.close()
    # Promote: replace the partitions and tiles in <out>; leave items.parquet
    # alone. tools/upload_data.py refuses to upload while the marker exists,
    # so an interrupted promotion cannot publish mixed files.
    args.out.mkdir(parents=True, exist_ok=True)
    marker = args.out / MARKER
    marker.write_text("tools/build_data.py is promoting a build; rerun it\n")
    for sub in (staging / gs.COLL).iterdir():
        target = args.out / gs.COLL / sub.name
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.is_dir():
            shutil.rmtree(target)
        elif target.exists():
            target.unlink()
        sub.replace(target)
    shutil.rmtree(staging)
    COLUMNS.write_text(json.dumps(
        [{k: v for k, v in c.items() if k != "upstream" or v != c["name"]} for c in cols]
        + [{"name": "bbox", "type": "STRUCT", "table": None, "description": gs.DERIVED["bbox"]}],
        indent=1, ensure_ascii=False) + "\n")
    REPORT.write_text(json.dumps(report, indent=1, ensure_ascii=False, default=str) + "\n")
    marker.unlink()
    (args.tmp / "build.duckdb").unlink(missing_ok=True)
    print(f"done: {total:,} rows, {len(partitions)} partitions ({time.time() - t0:.0f}s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
