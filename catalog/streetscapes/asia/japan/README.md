# Japan: Global Streetscapes cities

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/asia/japan/catalog.json) · [Source repository](https://github.com/portolan-mirrors/global-streetscapes) · [Report a problem](https://github.com/portolan-mirrors/global-streetscapes/issues) · [Hosting repository](https://source.coop/portolan-mirrors/global-streetscapes)

The 790,826 Global Streetscapes images in Japan, grouped by admin areas: 52 cities in all. Each city is one item whose data asset is a GeoParquet of its images. Read the [collection agent guide](../../AGENTS.md) before you query.

| Entry | Images |
|---|---|
| [Aichi](aichi/README.md) | 8,045 |
| [Chiba](chiba/README.md) | 54,552 |
| [Fukuoka](fukuoka/README.md) | 3,852 |
| [Fukushima](fukushima/README.md) | 167,859 |
| [Gifu](gifu/README.md) | 61 |
| [Hokkaidō](hokkaido/README.md) | 25,987 |
| [Hyōgo](hyogo/README.md) | 8,467 |
| [Ibaraki](ibaraki/README.md) | 1,210 |
| [Iwate](iwate/README.md) | 29,965 |
| [Kagoshima](kagoshima/README.md) | 749 |
| [Kanagawa](kanagawa/README.md) | 89,467 |
| [Kumamoto](kumamoto/README.md) | 190 |
| [Kyōto](kyoto/README.md) | 4,721 |
| [Mie](mie/README.md) | 273 |
| [Miyagi](miyagi/README.md) | 1,980 |
| [Nagano](nagano/README.md) | 1,838 |
| [Nagasaki](nagasaki/README.md) | 2,173 |
| [Niigata](niigata/README.md) | 15,271 |
| [Okayama](okayama/README.md) | 133 |
| [Okinawa](okinawa/README.md) | 7,962 |
| [Saitama](saitama/README.md) | 1,573 |
| [Shiga](shiga/README.md) | 309 |
| [Shizuoka](shizuoka/README.md) | 24,983 |
| [Tokushima](tokushima/README.md) | 245 |
| [Tōkyō](tokyo/README.md) | 338,280 |
| [Ōsaka](osaka/README.md) | 681 |

The data browser opens each city from its row above. Item JSON sits in `<item-id>/<item-id>.json` below this folder; the GeoParquet is at `https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/<item-id>.parquet`.

## License

[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), as the publisher released Global Streetscapes. The images themselves are not in this mirror; they stay on [Mapillary](https://www.mapillary.com/) and [KartaView](https://kartaview.org/) under those platforms' terms.

## Provenance

Built from the [Global Streetscapes tables on Hugging Face](https://huggingface.co/datasets/NUS-UAL/global-streetscapes) by the [Urban Analytics Lab](https://ual.sg/), National University of Singapore. Grouping by continent, country and admin area uses the publisher's own `continent`, `country` and `admin_name` columns from `cities688.csv`. Last synced 2026-12-25T21:40:04Z. See the [collection README](../../README.md).
