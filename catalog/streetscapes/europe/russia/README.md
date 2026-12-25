# Russia: Global Streetscapes cities

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/russia/catalog.json) · [Source repository](https://github.com/portolan-mirrors/global-streetscapes) · [Report a problem](https://github.com/portolan-mirrors/global-streetscapes/issues) · [Hosting repository](https://source.coop/portolan-mirrors/global-streetscapes)

The 228,311 Global Streetscapes images in Russia, grouped by admin areas: 20 cities in all. Each city is one item whose data asset is a GeoParquet of its images. Read the [collection agent guide](../../AGENTS.md) before you query.

| Entry | Images |
|---|---|
| [Altayskiy Kray](altayskiy-kray/README.md) | 3,932 |
| [Chechnya](chechnya/README.md) | 199 |
| [Chelyabinskaya Oblast’](chelyabinskaya-oblast/README.md) | 71 |
| [Irkutskaya Oblast’](irkutskaya-oblast/README.md) | 1,122 |
| [Kabardino-Balkariya](kabardino-balkariya/README.md) | 258 |
| [Kalmykiya](kalmykiya/README.md) | 51 |
| [Krasnodarskiy Kray](krasnodarskiy-kray/README.md) | 68 |
| [Kurskaya Oblast’](kurskaya-oblast/README.md) | 1,193 |
| [Moskovskaya Oblast’](moskovskaya-oblast/README.md) | 6,847 |
| [Moskva](moskva/README.md) | 198,350 |
| [Nizhegorodskaya Oblast’](nizhegorodskaya-oblast/README.md) | 6,492 |
| [Orenburgskaya Oblast’](orenburgskaya-oblast/README.md) | 79 |
| [Penzenskaya Oblast’](penzenskaya-oblast/README.md) | 72 |
| [Sankt-Peterburg](sankt-peterburg/README.md) | 7,063 |
| [Stavropol’skiy Kray](stavropolskiy-kray/README.md) | 878 |
| [Tomskaya Oblast’](tomskaya-oblast/README.md) | 212 |
| [Tul’skaya Oblast’](tulskaya-oblast/README.md) | 522 |
| [Tyumenskaya Oblast’](tyumenskaya-oblast/README.md) | 902 |

The data browser opens each city from its row above. Item JSON sits in `<item-id>/<item-id>.json` below this folder; the GeoParquet is at `https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/<item-id>.parquet`.

## License

[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), as the publisher released Global Streetscapes. The images themselves are not in this mirror; they stay on [Mapillary](https://www.mapillary.com/) and [KartaView](https://kartaview.org/) under those platforms' terms.

## Provenance

Built from the [Global Streetscapes tables on Hugging Face](https://huggingface.co/datasets/NUS-UAL/global-streetscapes) by the [Urban Analytics Lab](https://ual.sg/), National University of Singapore. Grouping by continent, country and admin area uses the publisher's own `continent`, `country` and `admin_name` columns from `cities688.csv`. Last synced 2026-12-25T21:40:04Z. See the [collection README](../../README.md).
