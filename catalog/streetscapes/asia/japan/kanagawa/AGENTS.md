# Agent guide: Kanagawa, Japan: Global Streetscapes cities

This catalog only groups city items. Read the [collection agent guide](../../../AGENTS.md) for the columns, joins and quirks before you query.

Each city item has one `data` asset: `https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/<item-id>.parquet`, GeoParquet 1.1 with a point per image, sorted along a Hilbert curve. To read several cities of this group at once, list their files:

<!-- query: generated -->
```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SELECT city, country, source, count(*) AS images
FROM read_parquet([
  'https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/jpn-ebina.parquet',
  'https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/jpn-sagamihara.parquet',
  'https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/jpn-yokohama.parquet'
])
GROUP BY ALL
ORDER BY images DESC;
```
