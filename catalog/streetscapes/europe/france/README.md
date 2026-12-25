# France: Global Streetscapes cities

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/france/catalog.json) · [Source repository](https://github.com/portolan-mirrors/global-streetscapes) · [Report a problem](https://github.com/portolan-mirrors/global-streetscapes/issues) · [Hosting repository](https://source.coop/portolan-mirrors/global-streetscapes)

The 239,450 Global Streetscapes images in France, grouped by cities: 15 cities in all. Each city is one item whose data asset is a GeoParquet of its images. Read the [collection agent guide](../../AGENTS.md) before you query.

| Entry | Images |
|---|---|
| [Alès](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/france/fra-ales/fra-ales.json) | 2,181 |
| [Fleury-les-Aubrais](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/france/fra-fleury-les-aubrais/fra-fleury-les-aubrais.json) | 35,397 |
| [Fréjus](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/france/fra-frejus/fra-frejus.json) | 3,906 |
| [La Seyne-sur-Mer](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/france/fra-la-seyne-sur-mer/fra-la-seyne-sur-mer.json) | 5,648 |
| [Marennes](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/france/fra-marennes/fra-marennes.json) | 210 |
| [Marseille](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/france/fra-marseille/fra-marseille.json) | 25,285 |
| [Orléans](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/france/fra-orleans/fra-orleans.json) | 58,613 |
| [Paris](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/france/fra-paris/fra-paris.json) | 14,113 |
| [Rambervillers](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/france/fra-rambervillers/fra-rambervillers.json) | 1,211 |
| [Rennes](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/france/fra-rennes/fra-rennes.json) | 12,126 |
| [Saint-Jean-de-la-Ruelle](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/france/fra-saint-jean-de-la-ruelle/fra-saint-jean-de-la-ruelle.json) | 13,479 |
| [Thorigny-sur-Marne](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/france/fra-thorigny-sur-marne/fra-thorigny-sur-marne.json) | 42,832 |
| [Toulon](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/france/fra-toulon/fra-toulon.json) | 13,955 |
| [Vernon](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/france/fra-vernon/fra-vernon.json) | 8,611 |
| [Vitry-sur-Seine](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/france/fra-vitry-sur-seine/fra-vitry-sur-seine.json) | 1,883 |

The data browser opens each city from its row above. Item JSON sits in `<item-id>/<item-id>.json` below this folder; the GeoParquet is at `https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/<item-id>.parquet`.

## License

[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), as the publisher released Global Streetscapes. The images themselves are not in this mirror; they stay on [Mapillary](https://www.mapillary.com/) and [KartaView](https://kartaview.org/) under those platforms' terms.

## Provenance

Built from the [Global Streetscapes tables on Hugging Face](https://huggingface.co/datasets/NUS-UAL/global-streetscapes) by the [Urban Analytics Lab](https://ual.sg/), National University of Singapore. Grouping by continent, country and admin area uses the publisher's own `continent`, `country` and `admin_name` columns from `cities688.csv`. Last synced 2026-12-25T21:40:04Z. See the [collection README](../../README.md).
