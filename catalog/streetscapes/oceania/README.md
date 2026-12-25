# Oceania: Global Streetscapes cities

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/oceania/catalog.json) · [Source repository](https://github.com/portolan-mirrors/global-streetscapes) · [Report a problem](https://github.com/portolan-mirrors/global-streetscapes/issues) · [Hosting repository](https://source.coop/portolan-mirrors/global-streetscapes)

The 227,813 Global Streetscapes images in Oceania, grouped by countries: 19 cities in all. Each city is one item whose data asset is a GeoParquet of its images. Read the [collection agent guide](../AGENTS.md) before you query.

| Entry | Images |
|---|---|
| [Australia](australia/README.md) | 191,094 |
| [Fiji](fiji/README.md) | 3,436 |
| [French Polynesia](french-polynesia/README.md) | 423 |
| [Kiribati](kiribati/README.md) | 125 |
| [New Caledonia](new-caledonia/README.md) | 1,162 |
| [New Zealand](new-zealand/README.md) | 23,793 |
| [Papua New Guinea](papua-new-guinea/README.md) | 1,146 |
| [Samoa](samoa/README.md) | 83 |
| [Solomon Islands](solomon-islands/README.md) | 4,458 |
| [Tonga](tonga/README.md) | 71 |
| [Vanuatu](vanuatu/README.md) | 2,022 |

The data browser opens each city from its row above. Item JSON sits in `<item-id>/<item-id>.json` below this folder; the GeoParquet is at `https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/<item-id>.parquet`.

## License

[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), as the publisher released Global Streetscapes. The images themselves are not in this mirror; they stay on [Mapillary](https://www.mapillary.com/) and [KartaView](https://kartaview.org/) under those platforms' terms.

## Provenance

Built from the [Global Streetscapes tables on Hugging Face](https://huggingface.co/datasets/NUS-UAL/global-streetscapes) by the [Urban Analytics Lab](https://ual.sg/), National University of Singapore. Grouping by continent, country and admin area uses the publisher's own `continent`, `country` and `admin_name` columns from `cities688.csv`. Last synced 2026-12-25T21:40:04Z. See the [collection README](../README.md).
