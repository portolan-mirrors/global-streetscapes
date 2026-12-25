# Agent guide: Global Streetscapes by city

Every claim here is quoted from the publisher (the [dataset card](https://huggingface.co/datasets/NUS-UAL/global-streetscapes), the [project page](https://ual.sg/project/global-streetscapes/), the data dictionary `info.csv`, the [paper](https://doi.org/10.1016/j.isprsjprs.2024.06.023)) or measured from the data. A measured claim sits beside an HTML comment holding a query that returns the rows contradicting it; `tests/test_queries.py` runs them.

## What a row is

One row is one street-level image. The publisher's 21 attribute tables are joined on `uuid`, from `metadata_common_attributes`, which has one row per image.

- `uuid` is the publisher's id: "Universally Unique IDentifier, unique for every image" (info.csv). It is unique across the whole collection, not only within a city file.
  <!-- claim check: uuid repeats across cities
  SELECT uuid FROM read_parquet('s3://us-west-2.opendata.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/*.parquet') GROUP BY uuid HAVING count(*) > 1 LIMIT 5 -->
- `source` is `Mapillary` or `KartaView`; `orig_id` is "Original ID of the image as specified by Mapillary or KartaView" (info.csv). `source` and `orig_id` together identify the image at its platform.
- `geometry` is the image location (the publisher's `lat` and `lon`) as a point in OGC:CRS84 (longitude, latitude). The coordinates are degrees: for distances in metres, transform to a projected CRS first, such as the city's UTM zone (`ST_Transform(geometry, 'OGC:CRS84', 'EPSG:32648', always_xy := true)` for Singapore; recipe below). `bbox` is the GeoParquet 1.1 covering column for bbox-filtered reads.
- Each city file holds the images the publisher assigned to that simplemaps city (`city_id`), so `city_id` is constant within a file.
  <!-- claim check: a city file holds more than one city_id
  SELECT count(DISTINCT city_id) FROM read_parquet('https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/sgp-singapore.parquet') HAVING count(DISTINCT city_id) <> 1 -->

## Where the files are

- One GeoParquet per city: `https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/<item-id>.parquet`. The item id is the publisher's (simplemaps) `iso3` value in lower case and the city's ASCII name, such as `sgp-singapore` or `jpn-urasoe`. `iso3` is the ISO 3166-1 alpha-3 code except for three simplemaps codes: `XKS` (Kosovo), `XSV` (Svalbard) and `XWB` (West Bank). Look up an id in items.parquet rather than building it.
  <!-- claim check: an X code other than the three simplemaps codes
  SELECT DISTINCT "streetscapes:iso3" FROM read_parquet('https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/items.parquet') WHERE "streetscapes:iso3" LIKE 'X%' AND "streetscapes:iso3" NOT IN ('XKS', 'XSV', 'XWB') -->
- Every city at once: the glob `s3://us-west-2.opendata.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/*.parquet` (DuckDB lists it anonymously). HTTPS URLs cannot be globbed.
- [items.parquet](https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/items.parquet) has one row per city item: `id`, the city name in `"streetscapes:city"`, the country, the bbox, `"table:row_count"` and the data href in `assets`.
- Rows in each file are sorted along a Hilbert curve over the city's extent, so a bbox filter on `bbox` skips row groups.

## Recipes

The images of one city, by source (the query the [request](https://github.com/portolan-sdi/portolan-data/issues/210) asked for):

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SELECT source, count(*) AS images, min(datetime_local) AS first, max(datetime_local) AS last
FROM read_parquet('https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/sgp-singapore.parquet')
GROUP BY source
ORDER BY images DESC;
```

The image points of one city as geometry, inside a bounding box (the `bbox` column prunes row groups):

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SELECT uuid, source, orig_id, datetime_local, green_view_index, geometry
FROM read_parquet('https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/sgp-singapore.parquet')
WHERE bbox.xmin BETWEEN 103.800 AND 103.805 AND bbox.ymin BETWEEN 1.300 AND 1.305
LIMIT 20;
```

Distances in metres: the images within 200 m of a point in Singapore, in UTM zone 48N:

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SELECT uuid, source,
       round(ST_Distance(ST_Transform(geometry, 'OGC:CRS84', 'EPSG:32648', always_xy := true),
                         ST_Transform(ST_Point(103.81, 1.307), 'OGC:CRS84', 'EPSG:32648', always_xy := true)), 1) AS metres
FROM read_parquet('https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/sgp-singapore.parquet')
WHERE metres < 200
ORDER BY metres
LIMIT 10;
```

Compare cities: the median green view index and the share of daytime images in three cities, listing their files. Each file covers one small sampled area, not the whole city (see Fitness for use), so the figures describe those areas:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT city, country, count(*) AS images,
       round(median(green_view_index), 3) AS median_gvi,
       round(avg((lighting_condition = 'day')::INT), 3) AS share_day
FROM read_parquet([
  'https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/sgp-singapore.parquet',
  'https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/jpn-tokyo.parquet',
  'https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/nld-amsterdam.parquet'
])
GROUP BY ALL
ORDER BY median_gvi DESC;
```

Every city at once, reading only two columns from each file:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT continent, count(*) AS images, count(DISTINCT city_id) AS cities
FROM read_parquet('s3://us-west-2.opendata.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/*.parquet')
GROUP BY continent
ORDER BY images DESC;
```

## Column names

Every column is described in `table:columns` of [collection.json](collection.json), in the publisher's words from info.csv.

- Names keep the publisher's spelling, capitals and punctuation: quote them in SQL. The segmentation classes are `"Car"`, `"Traffic-Sign-(Front)"`, `"Crosswalk---Plain"`; the Mapillary fields have dots, such as `"mly_creator.username"`; osm has `"from"` and `"to"`, which are SQL keywords.
- Where two upstream tables share a name, one is renamed: the 65 `instances` class columns carry the prefix `instances_` (`"instances_Car"` counts cars, `"Car"` counts car pixels); osm `tunnel` and `bridge` are `tunnel_1` and `bridge_1`, as in the publisher's own combined file `streetscapes.parquet`; gadm `COUNTRY` is `gadm_COUNTRY`, beside simplemaps `country`.
- `segmentation` columns count pixels: "Number of pixels of target semantic class" (info.csv). `Total` is "Total number of pixels in image", and `green_view_index` is "Calculated by dividing 'Vegetation' column by 'Total' column".
  <!-- claim check: green_view_index is not Vegetation / Total
  SELECT uuid FROM read_parquet('https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/sgp-singapore.parquet') WHERE abs(green_view_index - "Vegetation" / "Total") > 1e-9 LIMIT 5 -->
- `perception` scores (`Safe`, `Lively`, `Beautiful`, `Wealthy`, `Boring`, `Depressing`) are "predicted scores (in scale of 0-10, high score indicates strong feeling)", from a "model trained on the Place Pulse 2.0" (info.csv).
- `metadata_kv` columns (`kv_*`) are filled only for KartaView images and the `metadata_mly1` to `metadata_mly5` columns (`mly_*`) only for Mapillary images.
  <!-- claim check: a Mapillary row holding KartaView fields, or the reverse
  SELECT uuid FROM read_parquet('https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/sgp-singapore.parquet') WHERE (source = 'Mapillary' AND kv_status IS NOT NULL) OR (source = 'KartaView' AND mly_captured_at IS NOT NULL) LIMIT 5 -->
- Many KartaView descriptions in info.csv end in "[insufficient documentation]": the publisher could not find what those fields mean. Do not build on them.

## Time

- `datetime_local` is the local clock time of capture, as the publisher's `metadata_common_attributes.csv` gives it; it agrees with `year`, `month`, `day` and `hour`.
  <!-- claim check: datetime_local and hour disagree
  SELECT uuid FROM read_parquet('https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/sgp-singapore.parquet') WHERE hour(datetime_local) <> hour OR year(datetime_local) <> year LIMIT 5 -->
- `datetime_utc` is the same instant in UTC, from the offset in that CSV. It is added by this mirror.
- The publisher's own Parquet copy of `metadata_common_attributes` stores the UTC instant in `datetime_local` and drops the offset. If you compare with that file, its `datetime_local` equals this mirror's `datetime_utc`.
- `utc_offset_s` (ephem table, "UTC offset in seconds at the location where the image was captured") does not always equal `datetime_local - datetime_utc`, the offset recorded with the capture time. Use `datetime_utc` for the instant. Count the images where they differ:
  <!-- claim check: utc_offset_s always matches the capture offset
  SELECT 1 WHERE (SELECT count(*) FROM read_parquet('s3://us-west-2.opendata.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/*.parquet') WHERE utc_offset_s <> epoch(datetime_local) - epoch(datetime_utc)) = 0 -->

```sql
INSTALL httpfs; LOAD httpfs;
SELECT count(*) FILTER (WHERE utc_offset_s <> epoch(datetime_local) - epoch(datetime_utc)) AS offset_differs,
       count(*) AS images
FROM read_parquet('s3://us-west-2.opendata.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/*.parquet');
```
- `mly_captured_at` is a "UNIX timestamp at which the image was captured" (info.csv), in milliseconds in the data; `kv_shotDate` is "in GMT" (info.csv).

## Finding the image

The images are not in this catalog, and the publisher's tables do not hold them. To fetch one, use the platform with `source` and `orig_id`, as the publisher's [download code](https://github.com/ualsg/global-streetscapes/tree/main/code/download_imgs) does:

- Mapillary: the code calls `mapillary.interface.image_thumbnail(orig_id, 2048)` after `set_access_token`. The [download guide](https://github.com/ualsg/global-streetscapes/wiki/2-Download-images) says: "An access token is required to download data from Mapillary. You can register one for free from Mapillary."
- KartaView: the code requests `https://api.openstreetcam.org/2.0/photo/?id=<orig_id>` and reads `fileurlProc` from the answer. That API and the `storage*.openstreetcam.org` hosts in `kv_fileurl*` did not answer when this mirror was built (2026-12-25). Check again with `curl -s -o /dev/null -w '%{http_code}\n' --max-time 30 'https://api.openstreetcam.org/2.0/photo/?id=1'` (000 means no answer).
- `mly_mesh.url` and `mly_sfm_cluster.url` are signed Mapillary CDN links recorded when the publisher collected the data; they have expired.

Images keep their platform's licence and attribution terms; this catalog's CC BY-SA 4.0 covers the attribute tables.

## Fitness for use

- Coverage: each city file covers one small area, not the whole city. The [project page](https://ual.sg/project/global-streetscapes/) says: "In total, we have covered the city centres (2 x 2 km) of 688 cities." In the data, no city's images span more than 0.022 degrees of longitude or latitude (about 2.4 km at the equator, less towards the poles), and some span far less. The area is not always the downtown: `usa-new-york` lies in Brooklyn, and `sgp-singapore` lies west of the downtown core. Check an item's bbox before you call a figure a city-centre figure, and do not compare raw image counts between cities as if their areas were equal.
  <!-- claim check: a city extends beyond about 0.022 degrees
  SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/items.parquet') WHERE bbox.xmax - bbox.xmin > 0.022 OR bbox.ymax - bbox.ymin > 0.022 -->
- Sampling: the publisher sampled "at least a few cities (always including the capital)" per country.
- Accuracy: "Labels are not 100% correct, and the accuracy of some of them is around 70%", and "Global Streetscapes is an experimental research prototype and largely a proof of concept" (project page). Aggregate model outputs over many images; do not trust one image's label.
- Bias: 8,891,020 of the 10,004,551 images (89%) are from Mapillary. Both platforms are crowdsourced, so images cluster where contributors travelled, and per-city image counts reflect contributor activity, not street length.
  <!-- claim check: the Mapillary count differs from 8,891,020
  SELECT 1 WHERE (SELECT count(*) FROM read_parquet('s3://us-west-2.opendata.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/*.parquet') WHERE source = 'Mapillary') <> 8891020 -->
- Suited to: the publisher's named uses, "assessing walkability, mapping the amount of greenery at a very high resolution, understanding human perception of cities, tracking changes in urban environments" (project page), by selecting the images that fit the purpose, such as pedestrian views (`platform`) in daylight (`lighting_condition`).
- Not suited to: city-wide totals, change detection in a city with few images per year, or anything about individuals.

## Joins to other data

- `h3_0` to `h3_15`: "Unique index of the hexagonal cell containing the location of the image" at each H3 resolution (info.csv). Join to any H3-indexed dataset on the same resolution.
- `GID_0` to `GID_5`: GADM ids at each level. Join to GADM boundaries.
- `osmid`, `u`, `v`: the nearest OpenStreetMap street "within its 10 m radius", from OSMnx (info.csv); null when no street was that close.
- `koppen_geiger_zone`, `urban_code` (GHSL settlement typology: "30 - urban centre, 23 - dense urban cluster, ... 10 - water", info.csv).

## Quirks

- `instances`, `perception` and `segmentation` store `orig_id` as a floating-point number upstream, which rounds Mapillary ids above 2^53; this mirror's `orig_id` is the integer from `metadata_common_attributes`.
- info.csv names the places365 column `Safe`; the column is `place`. info.csv lists one `mly_computed_geometry` field; the data has `mly_computed_geometry.type` and `mly_computed_geometry.coordinates` (a string).
- Some images have null segmentation or instances values: the upstream tables lack a row for a few images, and hold nulls for a few more. Check `"Total" IS NOT NULL` before you use segmentation shares.
  <!-- claim check: every image has a segmentation row
  SELECT 1 WHERE (SELECT count(*) FROM read_parquet('s3://us-west-2.opendata.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/*.parquet') WHERE "Total" IS NULL) = 0 -->
- Model outputs are predictions: "Accuracy depends on model performance" (info.csv). The paper's Table 3 gives the accuracy of the contextual attributes (info.csv: "Please refer to Table 3 in the paper").
