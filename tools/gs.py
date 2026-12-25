"""Constants shared by the Global Streetscapes tools: URLs, licence text, the
order of the upstream tables, and the column renames the join needs.

Every description of an upstream column comes from the publisher's data
dictionary, info.csv in the Hugging Face dataset; tools/build_data.py copies
it into tools/columns.json. This module holds only what info.csv does not.
"""
from __future__ import annotations

SLUG = "global-streetscapes"
COLL = "streetscapes"
CONTACT = "nissim@radiant.earth"
REPO = f"https://github.com/portolan-mirrors/{SLUG}"
PUBLIC = f"https://data.source.coop/portolan-mirrors/{SLUG}"
S3_PUBLIC = f"s3://us-west-2.opendata.source.coop/portolan-mirrors/{SLUG}"
HOSTING = f"https://source.coop/portolan-mirrors/{SLUG}"
BROWSER = f"https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/{SLUG}"

HF_DATASET = "NUS-UAL/global-streetscapes"
HF_PAGE = f"https://huggingface.co/datasets/{HF_DATASET}"
HF_API = f"https://huggingface.co/api/datasets/{HF_DATASET}"
# The dataset revision this mirror is built from. tools/sync.py compares it
# with the dataset's current revision every week.
HF_REVISION = "7bd2e7697a3cb5f74ff05bd718babdb927f8b60d"
PROJECT_PAGE = "https://ual.sg/project/global-streetscapes/"
CODE_REPO = "https://github.com/ualsg/global-streetscapes"
WIKI_IMAGES = "https://github.com/ualsg/global-streetscapes/wiki/2-Download-images"
UAL_HOME = "https://ual.sg/"
PAPER_DOI = "https://doi.org/10.1016/j.isprsjprs.2024.06.023"
PARQUET_CONVERSION_DOI = "https://doi.org/10.5281/zenodo.14283533"
LICENSE_URL = "https://creativecommons.org/licenses/by-sa/4.0/"
MAPILLARY = "https://www.mapillary.com/"
KARTAVIEW = "https://kartaview.org/"

USER_AGENT = f"portolan-mirror/{SLUG} (+{REPO})"

CITATION = (
    "Hou Y, Quintana M, Khomiakov M, Yap W, Ouyang J, Ito K, Wang Z, Zhao T, Biljecki F (2024): "
    "Global Streetscapes — A comprehensive dataset of 10 million street-level images across 688 "
    "cities for urban science and analytics. ISPRS Journal of Photogrammetry and Remote Sensing "
    "215: 216-238. doi:10.1016/j.isprsjprs.2024.06.023")
ATTRIBUTION = ("Global Streetscapes, Urban Analytics Lab, National University of Singapore "
               "(CC BY-SA 4.0); street-level imagery from Mapillary and KartaView")
# Quoted from the project page (PROJECT_PAGE), section "Licence".
LICENSE_QUOTE = "The project is licenced according to CC BY-SA 4.0"
MENTION_QUOTE = "Preferably, please also mention Mapillary and KartaView"

# Upstream tables in output column order. metadata_common_attributes is the
# base of the join: one row per image. The others join on uuid; the
# source-specific tables cover only that source's images.
TABLES = [
    "metadata_common_attributes", "simplemaps", "contextual", "climate", "season", "ephem",
    "ghsl", "gadm", "h3", "osm", "speed", "perception", "places365", "segmentation",
    "instances", "metadata_mly1", "metadata_mly2", "metadata_mly3", "metadata_mly4",
    "metadata_mly5", "metadata_kv",
]
KEYS = ("uuid", "source", "orig_id")
# Files fetched from the dataset at HF_REVISION, besides data/parquet/<table>.parquet.
EXTRA_FILES = ["info.csv", "cities688.csv", "data/metadata_common_attributes.csv"]

# Column renames, applied only where two upstream tables share a name
# (DuckDB and most SQL engines compare column names without case).
# osm's tunnel and bridge take the names the publisher's own combined file,
# data/parquet/streetscapes.parquet, gives them.
RENAMES = {
    ("osm", "tunnel"): "tunnel_1",
    ("osm", "bridge"): "bridge_1",
    ("gadm", "COUNTRY"): "gadm_COUNTRY",
}
# instances shares its 65 class names with segmentation; its columns get this prefix.
INSTANCE_PREFIX = "instances_"
# Dropped: geometry carries them.
DROPPED = {("metadata_common_attributes", "lat"), ("metadata_common_attributes", "lon")}

# info.csv names a field that the table does not have under that name.
DICTIONARY_ALIASES = {
    # info.csv lists places365's one field as "Safe"; the column is "place".
    ("places365", "place"): "Safe",
    # info.csv lists one mly_computed_geometry field; the files split it in two.
    ("metadata_mly2", "mly_computed_geometry.type"): "mly_computed_geometry",
    ("metadata_mly2", "mly_computed_geometry.coordinates"): "mly_computed_geometry",
}

DERIVED = {
    "datetime_local": (
        "Local date and time at which the image was captured, as the publisher's "
        "metadata_common_attributes.csv gives it (the CSV value without its UTC offset). The "
        "publisher's Parquet copy stores the same instant in UTC with the offset dropped; this "
        "column restores the local clock time, so it agrees with year, month, day and hour."),
    "datetime_utc": (
        "The capture instant in UTC: datetime_local minus the UTC offset written in "
        "metadata_common_attributes.csv. Added by this mirror."),
    "geometry": (
        "Image location as a point (lon, lat from metadata_common_attributes), WKB, OGC:CRS84. "
        "Replaces the upstream lat and lon columns."),
    "bbox": "Bounding box of the point (GeoParquet 1.1 covering), for bbox-filtered reads.",
}

CONTINENT_ORDER = ["Africa", "Asia", "Europe", "North America", "Oceania", "South America"]
# A country with this many cities or more is split into subcatalogs by
# simplemaps admin_name, so that no node lists 20 or more items (PORTO-CORE-078).
ADMIN_SPLIT = 20

# Attributes in the PMTiles, plus gvi: green_view_index rounded to 3 decimals.
TILE_COLUMNS = ["uuid", "source", "year", "city", "country", "platform"]
TILE_LAYER = "streetscapes"
SOURCE_COLOURS = {"Mapillary": "#05CB63", "KartaView": "#7B2FBE"}
