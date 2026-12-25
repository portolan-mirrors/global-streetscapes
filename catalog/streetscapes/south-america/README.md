# South America: Global Streetscapes cities

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/south-america/catalog.json) · [Source repository](https://github.com/portolan-mirrors/global-streetscapes) · [Report a problem](https://github.com/portolan-mirrors/global-streetscapes/issues) · [Hosting repository](https://source.coop/portolan-mirrors/global-streetscapes)

The 1,492,598 Global Streetscapes images in South America, grouped by countries: 69 cities in all. Each city is one item whose data asset is a GeoParquet of its images. Read the [collection agent guide](../AGENTS.md) before you query.

| Entry | Images |
|---|---|
| [Argentina](argentina/README.md) | 20,774 |
| [Aruba](aruba/README.md) | 144 |
| [Bolivia](bolivia/README.md) | 25,443 |
| [Brazil](brazil/README.md) | 711,840 |
| [Chile](chile/README.md) | 30,224 |
| [Colombia](colombia/README.md) | 429,807 |
| [Curaçao](curacao/README.md) | 40,430 |
| [Ecuador](ecuador/README.md) | 37,757 |
| [Falkland Islands (Islas Malvinas)](falkland-islands-islas-malvinas/README.md) | 1,192 |
| [Guyana](guyana/README.md) | 1,422 |
| [Paraguay](paraguay/README.md) | 58,925 |
| [Peru](peru/README.md) | 118,839 |
| [South Georgia And South Sandwich Islands](south-georgia-and-south-sandwich-islands/README.md) | 305 |
| [Suriname](suriname/README.md) | 3,074 |
| [Uruguay](uruguay/README.md) | 12,273 |
| [Venezuela](venezuela/README.md) | 149 |

The data browser opens each city from its row above. Item JSON sits in `<item-id>/<item-id>.json` below this folder; the GeoParquet is at `https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/<item-id>.parquet`.

## License

[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), as the publisher released Global Streetscapes. The images themselves are not in this mirror; they stay on [Mapillary](https://www.mapillary.com/) and [KartaView](https://kartaview.org/) under those platforms' terms.

## Provenance

Built from the [Global Streetscapes tables on Hugging Face](https://huggingface.co/datasets/NUS-UAL/global-streetscapes) by the [Urban Analytics Lab](https://ual.sg/), National University of Singapore. Grouping by continent, country and admin area uses the publisher's own `continent`, `country` and `admin_name` columns from `cities688.csv`. Last synced 2026-12-25T21:40:04Z. See the [collection README](../README.md).
