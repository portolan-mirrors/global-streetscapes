# Germany: Global Streetscapes cities

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/germany/catalog.json) · [Source repository](https://github.com/portolan-mirrors/global-streetscapes) · [Report a problem](https://github.com/portolan-mirrors/global-streetscapes/issues) · [Hosting repository](https://source.coop/portolan-mirrors/global-streetscapes)

The 548,120 Global Streetscapes images in Germany, grouped by admin areas: 24 cities in all. Each city is one item whose data asset is a GeoParquet of its images. Read the [collection agent guide](../../AGENTS.md) before you query.

| Entry | Images |
|---|---|
| [Baden-Württemberg](baden-wurttemberg/README.md) | 87,724 |
| [Bavaria](bavaria/README.md) | 43,087 |
| [Berlin](berlin/README.md) | 281,033 |
| [Brandenburg](brandenburg/README.md) | 5,183 |
| [Hesse](hesse/README.md) | 8,541 |
| [Lower Saxony](lower-saxony/README.md) | 31,038 |
| [North Rhine-Westphalia](north-rhine-westphalia/README.md) | 25,306 |
| [Rhineland-Palatinate](rhineland-palatinate/README.md) | 10,167 |
| [Saarland](saarland/README.md) | 11,182 |
| [Saxony](saxony/README.md) | 44,634 |
| [Saxony-Anhalt](saxony-anhalt/README.md) | 225 |

The data browser opens each city from its row above. Item JSON sits in `<item-id>/<item-id>.json` below this folder; the GeoParquet is at `https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/<item-id>.parquet`.

## License

[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), as the publisher released Global Streetscapes. The images themselves are not in this mirror; they stay on [Mapillary](https://www.mapillary.com/) and [KartaView](https://kartaview.org/) under those platforms' terms.

## Provenance

Built from the [Global Streetscapes tables on Hugging Face](https://huggingface.co/datasets/NUS-UAL/global-streetscapes) by the [Urban Analytics Lab](https://ual.sg/), National University of Singapore. Grouping by continent, country and admin area uses the publisher's own `continent`, `country` and `admin_name` columns from `cities688.csv`. Last synced 2026-12-25T21:40:04Z. See the [collection README](../../README.md).
