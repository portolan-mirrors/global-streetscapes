# Turkey: Global Streetscapes cities

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/asia/turkey/catalog.json) · [Source repository](https://github.com/portolan-mirrors/global-streetscapes) · [Report a problem](https://github.com/portolan-mirrors/global-streetscapes/issues) · [Hosting repository](https://source.coop/portolan-mirrors/global-streetscapes)

The 39,723 Global Streetscapes images in Turkey, grouped by cities: 5 cities in all. Each city is one item whose data asset is a GeoParquet of its images. Read the [collection agent guide](../../AGENTS.md) before you query.

| Entry | Images |
|---|---|
| [Ankara](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/asia/turkey/tur-ankara/tur-ankara.json) | 938 |
| [Denizli](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/asia/turkey/tur-denizli/tur-denizli.json) | 918 |
| [Gaziantep](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/asia/turkey/tur-gaziantep/tur-gaziantep.json) | 1,398 |
| [Kâğıthane](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/asia/turkey/tur-kagithane/tur-kagithane.json) | 23,824 |
| [Sultanbeyli](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/asia/turkey/tur-sultanbeyli/tur-sultanbeyli.json) | 12,645 |

The data browser opens each city from its row above. Item JSON sits in `<item-id>/<item-id>.json` below this folder; the GeoParquet is at `https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/<item-id>.parquet`.

## License

[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), as the publisher released Global Streetscapes. The images themselves are not in this mirror; they stay on [Mapillary](https://www.mapillary.com/) and [KartaView](https://kartaview.org/) under those platforms' terms.

## Provenance

Built from the [Global Streetscapes tables on Hugging Face](https://huggingface.co/datasets/NUS-UAL/global-streetscapes) by the [Urban Analytics Lab](https://ual.sg/), National University of Singapore. Grouping by continent, country and admin area uses the publisher's own `continent`, `country` and `admin_name` columns from `cities688.csv`. Last synced 2026-12-25T21:40:04Z. See the [collection README](../../README.md).
