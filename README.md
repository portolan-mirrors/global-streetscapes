# Global Streetscapes: Portolan mirror

A [Portolan](https://www.portolan-sdi.org/) catalog of [Global Streetscapes](https://ual.sg/project/global-streetscapes/),
by the [Urban Analytics Lab](https://ual.sg/) of the National University of Singapore: the
attributes of about 10 million crowdsourced street-level images from Mapillary and KartaView in
688 cities, as one GeoParquet per city with point geometry, PMTiles, styles and agent guides.

- Catalog: <https://data.source.coop/portolan-mirrors/global-streetscapes/catalog.json>
- Data browser: <https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/catalog.json>
- Hosting page: <https://source.coop/portolan-mirrors/global-streetscapes>
- Source: <https://huggingface.co/datasets/NUS-UAL/global-streetscapes> (the attribute tables, not gated)
- Request: [portolan-data#210](https://github.com/portolan-sdi/portolan-data/issues/210)

The street-level images are not copied. Each row keeps its platform (`source`) and the platform's
image id (`orig_id`, `sequence_id`, `sequence_index`).

## License

Data: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), as the publisher released
it; share-alike, so this derived GeoParquet is CC BY-SA 4.0 as well. Cite Hou et al. (2024),
[doi:10.1016/j.isprsjprs.2024.06.023](https://doi.org/10.1016/j.isprsjprs.2024.06.023). The images
keep the terms of Mapillary and KartaView. Code in `tools/` and `tests/`: Apache-2.0 ([LICENSE](LICENSE)).

## How this mirror stays current

The publisher updates the dataset rarely: the newest change on Hugging Face is of 2025-02-19 (the
Parquet copies of the tables). A [weekly workflow](.github/workflows/sync.yml) asks the Hugging
Face API for the sha256 of every file this mirror reads and compares them with
[tools/upstream.json](tools/upstream.json). When nothing changed, the run ends and writes nothing.
When a file changed, or the dataset became gated, it opens an issue in this repository. The
rebuild joins 12 GB of tables and needs tens of GB of memory and temp space, more than a GitHub
runner holds, so a maintainer runs it by hand as [AGENTS.md](AGENTS.md#rebuild-by-hand)
describes; metadata then publishes on merge through the portolan-mirrors OIDC role.

## Layout

| Path | What |
|---|---|
| `catalog/` | The published STAC tree: root, the `streetscapes` collection, subcatalogs by continent, country and admin area, one item per city |
| `tools/` | Fetch, build, catalog generation, thumbnail, sync and publish scripts |
| `tests/` | Gates: links, STAC schemas, rashid conformance, layout, documented queries, build and sync logic |

See [AGENTS.md](AGENTS.md) for the rebuild, the publish path and the layout decisions.
