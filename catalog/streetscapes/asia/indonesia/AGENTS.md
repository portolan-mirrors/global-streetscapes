# Agent guide: Indonesia: Global Streetscapes cities

This catalog only groups city items. Read the [collection agent guide](../../AGENTS.md) for the columns, joins and quirks before you query.

Each city item has one `data` asset: `https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/<item-id>.parquet`, GeoParquet 1.1 with a point per image, sorted along a Hilbert curve. To read several cities of this group at once, list their files:

<!-- query: generated -->
```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SELECT city, country, source, count(*) AS images
FROM read_parquet([
  'https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/idn-cilacap.parquet',
  'https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/idn-jakarta.parquet',
  'https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/idn-kupang.parquet'
])
GROUP BY ALL
ORDER BY images DESC;
-- 3 more cities in this group. List every item id with:
-- SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/items.parquet') WHERE "streetscapes:continent" = 'Asia' AND "streetscapes:country" = 'Indonesia'
```
