# Global Streetscapes (NUS Urban Analytics Lab)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/catalog.json) · [Source repository](https://github.com/portolan-mirrors/global-streetscapes) · [Report a problem](https://github.com/portolan-mirrors/global-streetscapes/issues) · [Hosting repository](https://source.coop/portolan-mirrors/global-streetscapes)

A Portolan mirror of [Global Streetscapes](https://ual.sg/project/global-streetscapes/), by the [Urban Analytics Lab](https://ual.sg/) of the National University of Singapore: 10,004,551 crowdsourced street-level images from Mapillary and KartaView in 688 cities, each described by the publisher's attribute tables. Here the tables are joined into one GeoParquet per city, with point geometry and map tiles. The images themselves stay on their platforms.

| Collection | Id | Images | Cities |
|---|---|---|---|
| [Global Streetscapes: 10 million street-level images in 688 cities, by city](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/collection.json) ([README](streetscapes/README.md)) | `streetscapes` | 10,004,551 | 688 |

Start with the [agent guide](AGENTS.md).

## License

[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), as the publisher released the dataset. Attribute it to the Urban Analytics Lab, NUS, and cite [Hou et al. 2024](https://doi.org/10.1016/j.isprsjprs.2024.06.023); the publisher also asks you to mention Mapillary and KartaView. Share-alike: what you derive from these tables is CC BY-SA 4.0 as well.

## How this mirror stays current

A [weekly workflow](https://github.com/portolan-mirrors/global-streetscapes/blob/main/.github/workflows/sync.yml) asks the Hugging Face API for the dataset's current revision and the hashes of the files this mirror reads. When nothing changed, it stops. When a file changed, it opens an issue in the [source repository](https://github.com/portolan-mirrors/global-streetscapes) for a maintainer rebuild, because a rebuild joins 12 GB of tables, more than a CI runner holds. See the [repository README](https://github.com/portolan-mirrors/global-streetscapes#how-this-mirror-stays-current).

## Provenance

Source: the [Global Streetscapes dataset on Hugging Face](https://huggingface.co/datasets/NUS-UAL/global-streetscapes), revision `7bd2e7697a3cb5f74ff05bd718babdb927f8b60d`. See the [collection README](streetscapes/README.md#provenance).
