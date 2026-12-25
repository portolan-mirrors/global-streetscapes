# Brazil: Global Streetscapes cities

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/south-america/brazil/catalog.json) · [Source repository](https://github.com/portolan-mirrors/global-streetscapes) · [Report a problem](https://github.com/portolan-mirrors/global-streetscapes/issues) · [Hosting repository](https://source.coop/portolan-mirrors/global-streetscapes)

The 711,840 Global Streetscapes images in Brazil, grouped by admin areas: 33 cities in all. Each city is one item whose data asset is a GeoParquet of its images. Read the [collection agent guide](../../AGENTS.md) before you query.

| Entry | Images |
|---|---|
| [Bahia](bahia/README.md) | 68,070 |
| [Ceará](ceara/README.md) | 58 |
| [Distrito Federal](distrito-federal/README.md) | 104,284 |
| [Goiás](goias/README.md) | 5,355 |
| [Mato Grosso](mato-grosso/README.md) | 13,533 |
| [Minas Gerais](minas-gerais/README.md) | 10,392 |
| [Paraná](parana/README.md) | 1,907 |
| [Pará](para/README.md) | 19,689 |
| [Pernambuco](pernambuco/README.md) | 17,787 |
| [Rio Grande do Sul](rio-grande-do-sul/README.md) | 349 |
| [Rio de Janeiro](rio-de-janeiro/README.md) | 153,959 |
| [Santa Catarina](santa-catarina/README.md) | 20,109 |
| [São Paulo](sao-paulo/README.md) | 296,348 |

The data browser opens each city from its row above. Item JSON sits in `<item-id>/<item-id>.json` below this folder; the GeoParquet is at `https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/<item-id>.parquet`.

## License

[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), as the publisher released Global Streetscapes. The images themselves are not in this mirror; they stay on [Mapillary](https://www.mapillary.com/) and [KartaView](https://kartaview.org/) under those platforms' terms.

## Provenance

Built from the [Global Streetscapes tables on Hugging Face](https://huggingface.co/datasets/NUS-UAL/global-streetscapes) by the [Urban Analytics Lab](https://ual.sg/), National University of Singapore. Grouping by continent, country and admin area uses the publisher's own `continent`, `country` and `admin_name` columns from `cities688.csv`. Last synced 2026-12-25T21:40:04Z. See the [collection README](../../README.md).
