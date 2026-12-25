# North America: Global Streetscapes cities

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/north-america/catalog.json) · [Source repository](https://github.com/portolan-mirrors/global-streetscapes) · [Report a problem](https://github.com/portolan-mirrors/global-streetscapes/issues) · [Hosting repository](https://source.coop/portolan-mirrors/global-streetscapes)

The 2,105,003 Global Streetscapes images in North America, grouped by countries: 149 cities in all. Each city is one item whose data asset is a GeoParquet of its images. Read the [collection agent guide](../AGENTS.md) before you query.

| Entry | Images |
|---|---|
| [Antigua And Barbuda](antigua-and-barbuda/README.md) | 10,195 |
| [Barbados](barbados/README.md) | 5,856 |
| [Belize](belize/README.md) | 769 |
| [Bermuda](bermuda/README.md) | 4,325 |
| [British Virgin Islands](british-virgin-islands/README.md) | 1,362 |
| [Canada](canada/README.md) | 132,969 |
| [Costa Rica](costa-rica/README.md) | 68,163 |
| [Cuba](cuba/README.md) | 38,670 |
| [Dominica](dominica/README.md) | 21,403 |
| [Dominican Republic](dominican-republic/README.md) | 19,513 |
| [El Salvador](el-salvador/README.md) | 45,014 |
| [Greenland](greenland/README.md) | 2,600 |
| [Grenada](grenada/README.md) | 1,491 |
| [Guadeloupe](guadeloupe/README.md) | 1,225 |
| [Guatemala](guatemala/README.md) | 24,810 |
| [Haiti](haiti/README.md) | 92 |
| [Honduras](honduras/README.md) | 16,088 |
| [Jamaica](jamaica/README.md) | 352 |
| [Martinique](martinique/README.md) | 13,388 |
| [Mexico](mexico/README.md) | 175,809 |
| [Montserrat](montserrat/README.md) | 5,969 |
| [Nicaragua](nicaragua/README.md) | 11,841 |
| [Panama](panama/README.md) | 15,130 |
| [Puerto Rico](puerto-rico/README.md) | 8,732 |
| [Saint Barthelemy](saint-barthelemy/README.md) | 3,057 |
| [Saint Kitts And Nevis](saint-kitts-and-nevis/README.md) | 2,647 |
| [Saint Lucia](saint-lucia/README.md) | 17,559 |
| [Saint Martin](saint-martin/README.md) | 66 |
| [Saint Vincent And The Grenadines](saint-vincent-and-the-grenadines/README.md) | 8,185 |
| [Sint Maarten](sint-maarten/README.md) | 19,410 |
| [The Bahamas](the-bahamas/README.md) | 2,382 |
| [Trinidad And Tobago](trinidad-and-tobago/README.md) | 3,562 |
| [Turks And Caicos Islands](turks-and-caicos-islands/README.md) | 6,524 |
| [U.S. Virgin Islands](u-s-virgin-islands/README.md) | 8,286 |
| [United States](united-states/README.md) | 1,407,559 |

The data browser opens each city from its row above. Item JSON sits in `<item-id>/<item-id>.json` below this folder; the GeoParquet is at `https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/<item-id>.parquet`.

## License

[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), as the publisher released Global Streetscapes. The images themselves are not in this mirror; they stay on [Mapillary](https://www.mapillary.com/) and [KartaView](https://kartaview.org/) under those platforms' terms.

## Provenance

Built from the [Global Streetscapes tables on Hugging Face](https://huggingface.co/datasets/NUS-UAL/global-streetscapes) by the [Urban Analytics Lab](https://ual.sg/), National University of Singapore. Grouping by continent, country and admin area uses the publisher's own `continent`, `country` and `admin_name` columns from `cities688.csv`. Last synced 2026-12-25T21:40:04Z. See the [collection README](../README.md).
