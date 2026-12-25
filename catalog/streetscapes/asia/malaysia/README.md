# Malaysia: Global Streetscapes cities

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/asia/malaysia/catalog.json) · [Source repository](https://github.com/portolan-mirrors/global-streetscapes) · [Report a problem](https://github.com/portolan-mirrors/global-streetscapes/issues) · [Hosting repository](https://source.coop/portolan-mirrors/global-streetscapes)

The 329,772 Global Streetscapes images in Malaysia, grouped by cities: 4 cities in all. Each city is one item whose data asset is a GeoParquet of its images. Read the [collection agent guide](../../AGENTS.md) before you query.

| Entry | Images |
|---|---|
| [Bukit Mertajam](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/asia/malaysia/mys-bukit-mertajam/mys-bukit-mertajam.json) | 23,502 |
| [Kluang](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/asia/malaysia/mys-kluang/mys-kluang.json) | 88 |
| [Kuala Lumpur](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/asia/malaysia/mys-kuala-lumpur/mys-kuala-lumpur.json) | 303,933 |
| [Kuantan](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/asia/malaysia/mys-kuantan/mys-kuantan.json) | 2,249 |

The data browser opens each city from its row above. Item JSON sits in `<item-id>/<item-id>.json` below this folder; the GeoParquet is at `https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/<item-id>.parquet`.

## License

[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), as the publisher released Global Streetscapes. The images themselves are not in this mirror; they stay on [Mapillary](https://www.mapillary.com/) and [KartaView](https://kartaview.org/) under those platforms' terms.

## Provenance

Built from the [Global Streetscapes tables on Hugging Face](https://huggingface.co/datasets/NUS-UAL/global-streetscapes) by the [Urban Analytics Lab](https://ual.sg/), National University of Singapore. Grouping by continent, country and admin area uses the publisher's own `continent`, `country` and `admin_name` columns from `cities688.csv`. Last synced 2026-12-25T21:40:04Z. See the [collection README](../../README.md).
