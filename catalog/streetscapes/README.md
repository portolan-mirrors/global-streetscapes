# Global Streetscapes: 10 million street-level images in 688 cities, by city

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/collection.json) · [Source repository](https://github.com/portolan-mirrors/global-streetscapes) · [Report a problem](https://github.com/portolan-mirrors/global-streetscapes/issues) · [Hosting repository](https://source.coop/portolan-mirrors/global-streetscapes)

Global Streetscapes, by the [Urban Analytics Lab](https://ual.sg/) of the National University of Singapore, describes 10,004,551 crowdsourced street-level images from Mapillary and KartaView in 688 cities of 210 countries, with 352 columns per image: capture metadata, the city and administrative area, climate zone, degree of urbanisation, the nearest OpenStreetMap street, speed along the capture sequence, and what computer-vision models see in the image (pixel shares of 65 classes, object counts, weather, lighting, scene type and perceived safety). Here the publisher's 21 tables are joined on `uuid` into one GeoParquet per city with a point geometry. The images are not copied: each row keeps its platform image id. Read the [agent guide](AGENTS.md) before you query.

## What the data describes

Global Streetscapes is "a comprehensive dataset of 10 million street-level images across 688 cities for urban science and analytics" ([Hou et al. 2024](https://doi.org/10.1016/j.isprsjprs.2024.06.023)). The publisher gathered the metadata of street-level images from Mapillary and KartaView, two crowdsourcing platforms, and computed attributes for each image. The [project page](https://ual.sg/project/global-streetscapes/) explains the method; [info.csv in the dataset](https://huggingface.co/datasets/NUS-UAL/global-streetscapes/blob/main/info.csv) is the data dictionary that `table:columns` copies.

- **One row is one image.** `uuid` is the publisher's id; `source` and `orig_id` are the platform and its own image id. `sequence_id` and `sequence_index` place the image in its capture sequence.
- **The images are not here.** The publisher's tables do not contain them, and this mirror does not copy them. Mapillary serves images through its API, which needs an access token; the [download guide](https://github.com/ualsg/global-streetscapes/wiki/2-Download-images) says: "An access token is required to download data from Mapillary." See [AGENTS.md](AGENTS.md#finding-the-image).
- **Model outputs are predictions.** `contextual`, `segmentation`, `instances`, `perception` and `places365` columns come from computer-vision models; info.csv says their "Accuracy depends on model performance".

When: 99% of the images are dated 2015 to 2024; the recorded dates start in 1910 because some device clocks were wrong (see Known limitations). The paper was published in 2024, and this mirror is built from the Hugging Face revision of 2025-02-19 (`7bd2e76`).

Rows by source: Mapillary (8,891,020); KartaView (1,113,531). Rows by continent: Europe (3,475,359); Asia (2,291,768); North America (2,105,003); South America (1,492,598); Africa (412,010); Oceania (227,813).

## Partitions

One item per city: 688 items, grouped into subcatalogs by continent, country and, for the 5 countries with 20 or more cities, admin area. Each item's `data` asset is `https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/<item-id>.parquet`; the item id is the publisher's (simplemaps) `iso3` code in lower case and the city name, such as `sgp-singapore`. `iso3` is the ISO 3166-1 alpha-3 code except for three simplemaps codes: `xks` (Kosovo), `xsv` (Svalbard) and `xwb` (West Bank). Look up an id in items.parquet rather than building it. [items.parquet](https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/items.parquet) indexes every item with its bbox and file.

The ten largest cities:

| City | Item id | Images |
|---|---|---|
| [Kuala Lumpur, Malaysia](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/asia/malaysia/mys-kuala-lumpur/mys-kuala-lumpur.json) | `mys-kuala-lumpur` | 303,933 |
| [Berlin, Germany](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/germany/berlin/deu-berlin/deu-berlin.json) | `deu-berlin` | 281,033 |
| [São Paulo, Brazil](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/south-america/brazil/sao-paulo/bra-sao-paulo/bra-sao-paulo.json) | `bra-sao-paulo` | 275,854 |
| [Washington, United States](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/north-america/united-states/district-of-columbia/usa-washington/usa-washington.json) | `usa-washington` | 207,103 |
| [Chisinau, Moldova](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/moldova/mda-chisinau/mda-chisinau.json) | `mda-chisinau` | 206,807 |
| [Taipei, Taiwan](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/asia/taiwan/twn-taipei/twn-taipei.json) | `twn-taipei` | 198,550 |
| [Moscow, Russia](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/russia/moskva/rus-moscow/rus-moscow.json) | `rus-moscow` | 198,350 |
| [Budapest, Hungary](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/hungary/hun-budapest/hun-budapest.json) | `hun-budapest` | 176,117 |
| [Rio de Janeiro, Brazil](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/south-america/brazil/rio-de-janeiro/bra-rio-de-janeiro/bra-rio-de-janeiro.json) | `bra-rio-de-janeiro` | 135,975 |
| [Aizuwakamatsu, Japan](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/asia/japan/fukushima/jpn-aizuwakamatsu/jpn-aizuwakamatsu.json) | `jpn-aizuwakamatsu` | 127,985 |

## Quick start

The images of one city, with DuckDB:

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SELECT uuid, source, orig_id, datetime_local, platform, weather, green_view_index, geometry
FROM read_parquet('https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/sgp-singapore.parquet')
LIMIT 10;
```

Every city at once: `read_parquet('s3://us-west-2.opendata.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/*.parquet')`. More recipes are in [AGENTS.md](AGENTS.md).

## Columns

352 columns, each described in `table:columns` of [collection.json](collection.json) with the publisher's own wording from info.csv. By upstream table:

| Upstream table | Columns |
|---|---|
| metadata_common_attributes | `uuid`, `source`, `orig_id`, `datetime_local`, `year`, `month`, `day`, `hour` and 9 more |
| added by this mirror | `datetime_utc`, `geometry`, `bbox` |
| simplemaps | `city`, `city_ascii`, `city_id`, `city_lat`, `city_lon`, `country`, `iso2`, `iso3` and 4 more |
| contextual | `glare`, `lighting_condition`, `pano_status`, `platform`, `quality`, `reflection`, `view_direction`, `weather` |
| climate | `koppen_geiger_zone`, `zone_description` |
| season | `season` |
| ephem | `timezone`, `utc_offset_s`, `calculated_day_night`, `hrs_aft_sunrise`, `hrs_aft_sunset` |
| ghsl | `urban_code`, `urban_term` |
| gadm | `GID_0`, `gadm_COUNTRY`, `CC_1`, `ENGTYPE_1`, `GID_1`, `HASC_1`, `ISO_1`, `NAME_1` and 30 more |
| h3 | `h3_0`, `h3_1`, `h3_2`, `h3_3`, `h3_4`, `h3_5`, `h3_6`, `h3_7` and 8 more |
| osm | `snap_dist`, `u`, `v`, `key`, `osmid`, `oneway`, `lanes`, `name` and 16 more |
| speed | `seq_dist_m`, `seq_dist_km`, `seq_time_hr`, `seq_speed_kph`, `seq_img_count`, `segmt_speed_mean_kph`, `segmt_speed_var_kph2`, `segmt_speed_max_kph` and 6 more |
| perception | `Beautiful`, `Boring`, `Depressing`, `Lively`, `Safe`, `Wealthy` |
| places365 | `place` |
| segmentation | `Bird`, `Ground-Animal`, `Curb`, `Fence`, `Guard-Rail`, `Barrier`, `Wall`, `Bike-Lane` and 60 more |
| instances | `instances_Bird`, `instances_Ground-Animal`, `instances_Curb`, `instances_Fence`, `instances_Guard-Rail`, `instances_Barrier`, `instances_Wall`, `instances_Bike-Lane` and 57 more |
| metadata_mly1 | `mly_captured_at`, `mly_camera_parameters`, `mly_quality_score`, `mly_altitude`, `mly_atomic_scale`, `mly_exif_orientation`, `mly_is_pano`, `mly_organization_id` |
| metadata_mly2 | `mly_computed_altitude`, `mly_computed_compass_angle`, `mly_computed_rotation`, `mly_computed_geometry.type`, `mly_computed_geometry.coordinates` |
| metadata_mly3 | `mly_make`, `mly_model`, `mly_creator.username`, `mly_creator.id` |
| metadata_mly4 | `mly_merge_cc`, `mly_mesh.id`, `mly_mesh.url` |
| metadata_mly5 | `mly_sfm_cluster.id`, `mly_sfm_cluster.url` |
| metadata_kv | `kv_shotDate`, `kv_cameraParameters`, `kv_qualityDetails`, `kv_qualityLevel`, `kv_qualityStatus`, `kv_autoImgProcessingResult`, `kv_autoImgProcessingStatus`, `kv_dateAdded` and 40 more |

Renamed: the 65 `instances` class columns carry the prefix `instances_` (the same class names are pixel counts in `segmentation`); osm `tunnel` and `bridge` are `tunnel_1` and `bridge_1`, as in the publisher's combined file; gadm `COUNTRY` is `gadm_COUNTRY`. Dropped: `lat` and `lon`, which `geometry` holds. Added: `datetime_utc`, `geometry`, `bbox`.

## Map styles

All three styles read [streetscapes.pmtiles](https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/streetscapes.pmtiles). Point layers draw no legend in the data browser.

| Style | What it shows |
|---|---|
| Image source: Mapillary or KartaView (default) | Each image point coloured by the platform it comes from: Mapillary green, KartaView purple. |
| Green view index | Share of each image's pixels that the segmentation model labels Vegetation (green_view_index), in six classes from under 0.05 to 0.4 and over. Images with no segmentation result are grey. |
| Capture year | Year in which each image was taken, in five bands: before 2015, 2015 to 2017, 2018 to 2019, 2020 to 2021, and 2022 or later. |

## Fitness for use

- Each city file covers one small area, not the whole city. The [project page](https://ual.sg/project/global-streetscapes/) says: "In total, we have covered the city centres (2 x 2 km) of 688 cities." In the data, no city spans more than 0.022 degrees of longitude or latitude (about 2.4 km at the equator, less towards the poles), and the area is not always the downtown: `usa-new-york` lies in Brooklyn. Check an item's bbox, and do not read a city's image count or median as a figure for the whole city or compare raw counts between cities.
- The publisher's suggested uses: street view imagery "has been used widely by researchers globally in a variety of domains, e.g. for assessing walkability, mapping the amount of greenery at a very high resolution, understanding human perception of cities, tracking changes in urban environments, and assessing parks and other open spaces" (project page). The attributes let you select the images fit for one purpose, such as pedestrian views for walkability.
- The labels are model predictions. The project page says: "Labels are not 100% correct, and the accuracy of some of them is around 70%", and "Global Streetscapes is an experimental research prototype and largely a proof of concept". Do not treat a single image's label or perception score as ground truth; aggregate, and check the accuracy in the paper's Table 3.
- Coverage is uneven: 89% of the images come from Mapillary, and both platforms are crowdsourced, so coverage follows where contributors drove or walked, not a designed sample. The publisher sampled "at least a few cities (always including the capital)" per country (project page), so countries differ in how many cities they have.
- Not suited to: counting streets, buildings or people in a whole city; measuring change in a city that has few images per year; identifying individuals (the images are not here, and platform terms apply to them).

## Known limitations

- `datetime_local` in the publisher's Parquet files is the UTC instant with the local offset dropped; this mirror restores the local time from metadata_common_attributes.csv. The ephem table's `utc_offset_s` does not always match the offset in that CSV; see [AGENTS.md](AGENTS.md#time).
- `instances`, `perception` and `segmentation` store `orig_id` as a floating-point number, which rounds Mapillary ids above 2^53. This mirror takes `orig_id` from metadata_common_attributes, where it is an integer.
- info.csv names places365's column `Safe`; the column is `place`. info.csv lists one `mly_computed_geometry` field; the files hold `mly_computed_geometry.type` and `mly_computed_geometry.coordinates`.
- The image URL columns (`kv_fileurl*`, `mly_mesh.url`, `mly_sfm_cluster.url`) are copied as the publisher recorded them and do not serve the files: the Mapillary URLs are signed links that expired, and the KartaView API and storage hosts did not answer when this mirror was built (2026-12-25). Check again with `curl -s -o /dev/null -w '%{http_code}\n' --max-time 30 'https://api.openstreetcam.org/2.0/photo/?id=1'`.
- Some capture dates come from wrong device clocks: the earliest `datetime_utc` is 1910-07-01, and 2,121 images carry the year 1970, the start of Unix time. The temporal extent keeps them; filter on `year` before you study change over time.
- Many KartaView fields are described in info.csv as "[insufficient documentation]"; those descriptions are kept as they are.

## License and attribution

[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The [project page](https://ual.sg/project/global-streetscapes/) says: "The project is licenced according to CC BY-SA 4.0", and "Preferably, please also mention Mapillary and KartaView". Share-alike applies: a dataset derived from these tables, this mirror included, is released under CC BY-SA 4.0. The images are not part of the release and keep the terms of [Mapillary](https://www.mapillary.com/) and [KartaView](https://kartaview.org/).

Cite: Hou Y, Quintana M, Khomiakov M, Yap W, Ouyang J, Ito K, Wang Z, Zhao T, Biljecki F (2024): Global Streetscapes — A comprehensive dataset of 10 million street-level images across 688 cities for urban science and analytics. ISPRS Journal of Photogrammetry and Remote Sensing 215: 216-238. doi:10.1016/j.isprsjprs.2024.06.023

## Provenance

tools/fetch.py downloads data/parquet/<table>.parquet for the 21 tables, info.csv, cities688.csv and data/metadata_common_attributes.csv from the Hugging Face dataset NUS-UAL/global-streetscapes at revision 7bd2e7697a3cb5f74ff05bd718babdb927f8b60d, checking each file's sha256 against the revision's LFS listing. tools/build_data.py joins the tables on uuid (left joins from metadata_common_attributes, one row per image; it stops on a repeated uuid, an orphan uuid, or a source or orig_id that differs from the base table), renames the columns two tables share (osm tunnel and bridge to tunnel_1 and bridge_1, as the publisher's combined streetscapes.parquet names them; gadm COUNTRY to gadm_COUNTRY; the 65 instances class columns get the prefix instances_), replaces lat and lon with a point geometry, and takes datetime_local from the CSV, because the Parquet copy keeps the UTC instant and drops the local offset. It writes one GeoParquet 1.1 (zstd, bbox covering) per simplemaps city, rows sorted along a Hilbert curve over the city's extent, and stops when a city's row count differs from img_count in cities688.csv. Tiles: tippecanoe, zoom 0 to 14, base zoom 10, drop rate 2, and --drop-densest-as-needed, which thins dense tiles at every zoom. Last data change: 2026-12-25T21:40:04Z.
