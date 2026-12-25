# Spain: Global Streetscapes cities

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/spain/catalog.json) · [Source repository](https://github.com/portolan-mirrors/global-streetscapes) · [Report a problem](https://github.com/portolan-mirrors/global-streetscapes/issues) · [Hosting repository](https://source.coop/portolan-mirrors/global-streetscapes)

The 75,740 Global Streetscapes images in Spain, grouped by cities: 15 cities in all. Each city is one item whose data asset is a GeoParquet of its images. Read the [collection agent guide](../../AGENTS.md) before you query.

| Entry | Images |
|---|---|
| [A Coruña](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/spain/esp-a-coruna/esp-a-coruna.json) | 2,750 |
| [Barcelona](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/spain/esp-barcelona/esp-barcelona.json) | 21,218 |
| [Ciudad de Melilla](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/spain/esp-ciudad-de-melilla/esp-ciudad-de-melilla.json) | 959 |
| [Cuenca](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/spain/esp-cuenca/esp-cuenca.json) | 513 |
| [Donostia](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/spain/esp-donostia/esp-donostia.json) | 12,235 |
| [Elche](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/spain/esp-elche/esp-elche.json) | 1,678 |
| [Getafe](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/spain/esp-getafe/esp-getafe.json) | 905 |
| [Granollers](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/spain/esp-granollers/esp-granollers.json) | 691 |
| [Madrid](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/spain/esp-madrid/esp-madrid.json) | 16,124 |
| [Parla](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/spain/esp-parla/esp-parla.json) | 63 |
| [Sabiñánigo](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/spain/esp-sabinanigo/esp-sabinanigo.json) | 508 |
| [San Bartolomé](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/spain/esp-san-bartolome/esp-san-bartolome.json) | 6,609 |
| [San Juan de Aznalfarache](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/spain/esp-san-juan-de-aznalfarache/esp-san-juan-de-aznalfarache.json) | 2,040 |
| [Sevilla](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/spain/esp-sevilla/esp-sevilla.json) | 9,283 |
| [Tarazona de Aragón](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/europe/spain/esp-tarazona-de-aragon/esp-tarazona-de-aragon.json) | 164 |

The data browser opens each city from its row above. Item JSON sits in `<item-id>/<item-id>.json` below this folder; the GeoParquet is at `https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/<item-id>.parquet`.

## License

[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), as the publisher released Global Streetscapes. The images themselves are not in this mirror; they stay on [Mapillary](https://www.mapillary.com/) and [KartaView](https://kartaview.org/) under those platforms' terms.

## Provenance

Built from the [Global Streetscapes tables on Hugging Face](https://huggingface.co/datasets/NUS-UAL/global-streetscapes) by the [Urban Analytics Lab](https://ual.sg/), National University of Singapore. Grouping by continent, country and admin area uses the publisher's own `continent`, `country` and `admin_name` columns from `cities688.csv`. Last synced 2026-12-25T21:40:04Z. See the [collection README](../../README.md).
