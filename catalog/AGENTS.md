# Agent guide: Global Streetscapes catalog

Guidance for AI agents and automated clients. Every claim here is quoted from the publisher or measured from the data; a measured claim sits beside a query that returns the rows contradicting it.

## What this catalog holds

One collection, [`streetscapes`](streetscapes/collection.json): the attribute tables of [Global Streetscapes](https://ual.sg/project/global-streetscapes/), by the Urban Analytics Lab of the National University of Singapore, joined into one row per street-level image and stored as one GeoParquet per city. The root is <https://data.source.coop/portolan-mirrors/global-streetscapes/catalog.json>.

- One item per city (simplemaps `city_id`), grouped into subcatalogs by continent, country and, for large countries, admin area. Each item's `data` asset is `https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/<item-id>.parquet`.
- [`streetscapes/items.parquet`](https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/items.parquet) lists every item with its bbox and data href: use it to find a city's file without walking the tree.
- [`streetscapes/streetscapes.pmtiles`](https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/streetscapes.pmtiles) draws the image points; it carries only a few columns.

The images themselves are not in the catalog and no column links to one. Read the [collection agent guide](streetscapes/AGENTS.md) before you query: it has the join keys, the column naming rules and the quirks.

## How to read it

Find a city's file in the item index, by the city name the publisher uses:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT id, "streetscapes:city", "streetscapes:country", "table:row_count"
FROM read_parquet('https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/items.parquet')
WHERE "streetscapes:city" = 'Singapore';
```

Then read `streetscapes/data/<id>.parquet`; the [collection agent guide](streetscapes/AGENTS.md) has the recipes.

## License

The tables are CC BY-SA 4.0 (share-alike: what you derive from them stays CC BY-SA 4.0). The images are not here and keep the platforms' terms; see the [collection README](streetscapes/README.md#license-and-attribution).
