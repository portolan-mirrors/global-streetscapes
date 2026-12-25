# Europe: Global Streetscapes cities

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/catalog.json) · [Source repository](https://github.com/portolan-mirrors/global-streetscapes) · [Report a problem](https://github.com/portolan-mirrors/global-streetscapes/issues) · [Hosting repository](https://source.coop/portolan-mirrors/global-streetscapes)

The 3,475,359 Global Streetscapes images in Europe, grouped by countries: 210 cities in all. Each city is one item whose data asset is a GeoParquet of its images. Read the [collection agent guide](../AGENTS.md) before you query.

| Entry | Images |
|---|---|
| [Albania](albania/README.md) | 40,550 |
| [Andorra](andorra/README.md) | 2,584 |
| [Austria](austria/README.md) | 57,047 |
| [Belarus](belarus/README.md) | 25,261 |
| [Belgium](belgium/README.md) | 73,557 |
| [Bosnia And Herzegovina](bosnia-and-herzegovina/README.md) | 33,935 |
| [Bulgaria](bulgaria/README.md) | 27,966 |
| [Croatia](croatia/README.md) | 66,167 |
| [Czechia](czechia/README.md) | 60,298 |
| [Denmark](denmark/README.md) | 72,746 |
| [Estonia](estonia/README.md) | 103,174 |
| [Faroe Islands](faroe-islands/README.md) | 1,024 |
| [Finland](finland/README.md) | 58,401 |
| [France](france/README.md) | 239,450 |
| [French Guiana](french-guiana/README.md) | 25,361 |
| [Germany](germany/README.md) | 548,120 |
| [Greece](greece/README.md) | 130,822 |
| [Hungary](hungary/README.md) | 219,506 |
| [Iceland](iceland/README.md) | 12,605 |
| [Ireland](ireland/README.md) | 25,785 |
| [Isle Of Man](isle-of-man/README.md) | 5,630 |
| [Italy](italy/README.md) | 42,199 |
| [Jersey](jersey/README.md) | 945 |
| [Kosovo](kosovo/README.md) | 41,082 |
| [Latvia](latvia/README.md) | 195,161 |
| [Liechtenstein](liechtenstein/README.md) | 2,103 |
| [Lithuania](lithuania/README.md) | 63,882 |
| [Luxembourg](luxembourg/README.md) | 34,205 |
| [Macedonia](macedonia/README.md) | 10,813 |
| [Malta](malta/README.md) | 11,504 |
| [Moldova](moldova/README.md) | 206,807 |
| [Monaco](monaco/README.md) | 5,228 |
| [Montenegro](montenegro/README.md) | 7,113 |
| [Netherlands](netherlands/README.md) | 87,626 |
| [Norway](norway/README.md) | 18,047 |
| [Poland](poland/README.md) | 76,484 |
| [Portugal](portugal/README.md) | 95,023 |
| [Reunion](reunion/README.md) | 21,403 |
| [Romania](romania/README.md) | 27,284 |
| [Russia](russia/README.md) | 228,311 |
| [San Marino](san-marino/README.md) | 3,916 |
| [Serbia](serbia/README.md) | 69,599 |
| [Slovakia](slovakia/README.md) | 11,217 |
| [Slovenia](slovenia/README.md) | 26,207 |
| [Spain](spain/README.md) | 75,740 |
| [Svalbard](svalbard/README.md) | 1,890 |
| [Sweden](sweden/README.md) | 56,352 |
| [Switzerland](switzerland/README.md) | 112,767 |
| [United Kingdom](united-kingdom/README.md) | 110,293 |
| [Vatican City](vatican-city/README.md) | 2,169 |

The data browser opens each city from its row above. Item JSON sits in `<item-id>/<item-id>.json` below this folder; the GeoParquet is at `https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/<item-id>.parquet`.

## License

[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), as the publisher released Global Streetscapes. The images themselves are not in this mirror; they stay on [Mapillary](https://www.mapillary.com/) and [KartaView](https://kartaview.org/) under those platforms' terms.

## Provenance

Built from the [Global Streetscapes tables on Hugging Face](https://huggingface.co/datasets/NUS-UAL/global-streetscapes) by the [Urban Analytics Lab](https://ual.sg/), National University of Singapore. Grouping by continent, country and admin area uses the publisher's own `continent`, `country` and `admin_name` columns from `cities688.csv`. Last synced 2026-12-25T21:40:04Z. See the [collection README](../README.md).
