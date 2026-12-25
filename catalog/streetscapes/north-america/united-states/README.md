# United States: Global Streetscapes cities

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/north-america/united-states/catalog.json) · [Source repository](https://github.com/portolan-mirrors/global-streetscapes) · [Report a problem](https://github.com/portolan-mirrors/global-streetscapes/issues) · [Hosting repository](https://source.coop/portolan-mirrors/global-streetscapes)

The 1,407,559 Global Streetscapes images in United States, grouped by admin areas: 87 cities in all. Each city is one item whose data asset is a GeoParquet of its images. Read the [collection agent guide](../../AGENTS.md) before you query.

| Entry | Images |
|---|---|
| [Arizona](arizona/README.md) | 14,535 |
| [Arkansas](arkansas/README.md) | 1,098 |
| [California](california/README.md) | 419,629 |
| [Colorado](colorado/README.md) | 34,517 |
| [Connecticut](connecticut/README.md) | 18,382 |
| [District of Columbia](district-of-columbia/README.md) | 207,103 |
| [Florida](florida/README.md) | 48,909 |
| [Georgia](georgia/README.md) | 3,559 |
| [Illinois](illinois/README.md) | 19,580 |
| [Indiana](indiana/README.md) | 158 |
| [Iowa](iowa/README.md) | 864 |
| [Kansas](kansas/README.md) | 1,472 |
| [Louisiana](louisiana/README.md) | 694 |
| [Maryland](maryland/README.md) | 145,182 |
| [Massachusetts](massachusetts/README.md) | 111,223 |
| [Michigan](michigan/README.md) | 138,038 |
| [Missouri](missouri/README.md) | 15,785 |
| [New Jersey](new-jersey/README.md) | 8,255 |
| [New York](new-york/README.md) | 24,983 |
| [North Carolina](north-carolina/README.md) | 2,515 |
| [Ohio](ohio/README.md) | 12,152 |
| [Pennsylvania](pennsylvania/README.md) | 5,096 |
| [Rhode Island](rhode-island/README.md) | 1,939 |
| [South Carolina](south-carolina/README.md) | 501 |
| [Tennessee](tennessee/README.md) | 3,007 |
| [Texas](texas/README.md) | 17,227 |
| [Utah](utah/README.md) | 5,871 |
| [Virginia](virginia/README.md) | 883 |
| [Washington](washington/README.md) | 142,351 |
| [West Virginia](west-virginia/README.md) | 672 |
| [Wisconsin](wisconsin/README.md) | 1,379 |

The data browser opens each city from its row above. Item JSON sits in `<item-id>/<item-id>.json` below this folder; the GeoParquet is at `https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/<item-id>.parquet`.

## License

[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), as the publisher released Global Streetscapes. The images themselves are not in this mirror; they stay on [Mapillary](https://www.mapillary.com/) and [KartaView](https://kartaview.org/) under those platforms' terms.

## Provenance

Built from the [Global Streetscapes tables on Hugging Face](https://huggingface.co/datasets/NUS-UAL/global-streetscapes) by the [Urban Analytics Lab](https://ual.sg/), National University of Singapore. Grouping by continent, country and admin area uses the publisher's own `continent`, `country` and `admin_name` columns from `cities688.csv`. Last synced 2026-12-25T21:40:04Z. See the [collection README](../../README.md).
