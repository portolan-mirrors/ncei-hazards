# AGENTS.md: NOAA NCEI global historical hazard databases

Guidance for AI agents and automated clients working with this catalog.

**One rule survives every edit to this file.** Every claim here is either quoted
from a source or measured from the data, and each data claim sits next to a
query that returns the rows contradicting it. If you cannot point at where a
fact came from, it does not belong in this file.

## What this catalog holds

The root is <https://data.source.coop/portolan-mirrors/ncei-hazards/catalog.json>.
It mirrors four databases that NOAA's National Centers for Environmental
Information (NCEI) serve through the [HazEL API](https://www.ngdc.noaa.gov/hazel/),
one collection and one GeoParquet each:

| Collection | File | One row per |
|---|---|---|
| [earthquakes](earthquakes/AGENTS.md) | `earthquakes/earthquakes.parquet` | significant earthquake |
| [tsunami-events](tsunami-events/AGENTS.md) | `tsunami-events/tsunami-events.parquet` | tsunami source event |
| [tsunami-runups](tsunami-runups/AGENTS.md) | `tsunami-runups/tsunami-runups.parquet` | place where a tsunami was observed |
| [volcanic-eruptions](volcanic-eruptions/AGENTS.md) | `volcanic-eruptions/volcanic-eruptions.parquet` | significant volcanic event |

Prefix each file with `https://data.source.coop/portolan-mirrors/ncei-hazards/`.
Row counts are `table:row_count` in each `collection.json`; do not hard-code
them, because the monthly sync changes them.

## How to read it

DuckDB reads the files over HTTPS with no setup. Column names are NCEI's
camelCase API names, which DuckDB matches case-insensitively.

```sql
SELECT causeCodeLabel, count(*) AS events
FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet')
GROUP BY ALL
ORDER BY events DESC;
```

## Join keys

Every table carries NCEI's own cross-reference ids. Each `id` is unique within
its table, and a null reference means there is no linked record.

| From | Column | To | Cardinality |
|---|---|---|---|
| tsunami-events | `earthquakeEventId` | earthquakes `id` | at most one tsunami event per earthquake |
| tsunami-events | `volcanoEventId` | volcanic-eruptions `id` | at most one tsunami event per eruption |
| tsunami-runups | `tsunamiEventId` (never null) | tsunami-events `id` | many runups to one event |
| tsunami-runups | `earthquakeEventId`, `volcanoEventId` | earthquakes, volcanic-eruptions | copies of the event's own links |
| earthquakes | `tsunamiEventId`, `volcanoEventId` | tsunami-events, volcanic-eruptions | reverse links |
| volcanic-eruptions | `tsunamiEventId`, `earthquakeEventId` | tsunami-events, earthquakes | reverse links |

No earthquake or eruption is the source of two tsunami events, so these two joins
do not multiply rows.
<!-- SELECT 'earthquake' AS source, earthquakeEventId AS id, count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet') WHERE earthquakeEventId IS NOT NULL GROUP BY ALL HAVING count(*) > 1 UNION ALL SELECT 'eruption', volcanoEventId, count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet') WHERE volcanoEventId IS NOT NULL GROUP BY ALL HAVING count(*) > 1 -->

Every reference resolves: no id points at a record that does not exist.
<!-- SELECT 'tsunami-events.earthquakeEventId' AS ref, x.id FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet') x ANTI JOIN read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/earthquakes/earthquakes.parquet') y ON x.earthquakeEventId = y.id WHERE x.earthquakeEventId IS NOT NULL UNION ALL SELECT 'tsunami-events.volcanoEventId' AS ref, x.id FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet') x ANTI JOIN read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/volcanic-eruptions/volcanic-eruptions.parquet') y ON x.volcanoEventId = y.id WHERE x.volcanoEventId IS NOT NULL UNION ALL SELECT 'tsunami-runups.tsunamiEventId' AS ref, x.id FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-runups/tsunami-runups.parquet') x ANTI JOIN read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet') y ON x.tsunamiEventId = y.id WHERE x.tsunamiEventId IS NOT NULL UNION ALL SELECT 'earthquakes.tsunamiEventId' AS ref, x.id FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/earthquakes/earthquakes.parquet') x ANTI JOIN read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet') y ON x.tsunamiEventId = y.id WHERE x.tsunamiEventId IS NOT NULL UNION ALL SELECT 'earthquakes.volcanoEventId' AS ref, x.id FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/earthquakes/earthquakes.parquet') x ANTI JOIN read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/volcanic-eruptions/volcanic-eruptions.parquet') y ON x.volcanoEventId = y.id WHERE x.volcanoEventId IS NOT NULL UNION ALL SELECT 'volcanic-eruptions.tsunamiEventId' AS ref, x.id FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/volcanic-eruptions/volcanic-eruptions.parquet') x ANTI JOIN read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet') y ON x.tsunamiEventId = y.id WHERE x.tsunamiEventId IS NOT NULL UNION ALL SELECT 'volcanic-eruptions.earthquakeEventId' AS ref, x.id FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/volcanic-eruptions/volcanic-eruptions.parquet') x ANTI JOIN read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/earthquakes/earthquakes.parquet') y ON x.earthquakeEventId = y.id WHERE x.earthquakeEventId IS NOT NULL -->

The links are reciprocal: when a tsunami names its source earthquake, that
earthquake names the tsunami back.
<!-- SELECT t.id AS tsunami_id, e.id AS earthquake_id, e.tsunamiEventId FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet') t JOIN read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/earthquakes/earthquakes.parquet') e ON t.earthquakeEventId = e.id WHERE e.tsunamiEventId IS DISTINCT FROM t.id -->

A runup's `earthquakeEventId` and `volcanoEventId` always equal its event's.
<!-- SELECT r.id FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-runups/tsunami-runups.parquet') r JOIN read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet') t ON r.tsunamiEventId = t.id WHERE r.earthquakeEventId IS DISTINCT FROM t.earthquakeEventId OR r.volcanoEventId IS DISTINCT FROM t.volcanoEventId -->

### Tsunami events joined to their source earthquakes

The definite tsunamis with the highest water heights, and the earthquake that
caused each one:

```sql
SELECT t.id AS tsunami_id, t.year, t.locationName, t.causeCodeLabel, t.maxWaterHeight,
       e.id AS earthquake_id, e.eqMagnitude, e.eqDepth, e.deathsTotal AS quake_deaths_total
FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet') t
JOIN read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/earthquakes/earthquakes.parquet') e
  ON t.earthquakeEventId = e.id
WHERE t.eventValidity = 4
ORDER BY t.maxWaterHeight DESC NULLS LAST
LIMIT 10;
```

Use a `LEFT JOIN`
to keep tsunamis whose source was not a significant earthquake (landslides,
volcanoes, meteorological events).

### Volcanoes to tsunamis to runups

Eruptions whose tsunami was observed at the most places:

```sql
SELECT v.name, v.year, v.vei, count(r.id) AS runups, max(r.runupHt) AS max_runup_m
FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/volcanic-eruptions/volcanic-eruptions.parquet') v
JOIN read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet') t
  ON t.volcanoEventId = v.id
JOIN read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-runups/tsunami-runups.parquet') r
  ON r.tsunamiEventId = t.id
GROUP BY ALL
ORDER BY runups DESC
LIMIT 10;
```

## Quirks that produce silently wrong answers

- **Two sets of effects.** Columns without a suffix (`deaths`, `damageMillionsDollars`,
  ...) count the effects of this hazard alone. The `...Total` columns are NCEI's
  "Total Effects": the hazard plus its secondary effects (an earthquake's tsunami,
  a tsunami's source). Summing `deathsTotal` across the earthquake and tsunami
  tables counts the same deaths twice. Runups have only the per-place set.
- **Numbers and descriptions.** Where the literature gave only a word ("few",
  "many"), NCEI coded it in `...AmountOrder` (0-4) and left the number null. A
  count of deaths therefore needs both `deaths` and `deathsAmountOrder`; filtering on
  `deaths IS NOT NULL` drops the described-only events. Each code has a decoded
  `...Label` column.
- **Money is nominal.** `damageMillionsDollars` is in millions of US dollars of the
  year of the event, never adjusted; the damage codes are in 1990 dollars
  ([ISO record](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ngdc.mgg.hazards:G012153)).
- **BC years.** `year` is negative before the common era. There is no date column,
  because many events have only a year; build one with
  `make_date(year, coalesce(month, 1), coalesce(day, 1))` only for `year > 0`.
- **No location.** Records with no coordinates keep a null `geometry` (and `bbox`)
  so their ids still join. A spatial filter silently drops them; count them with
  `count(*) FILTER (WHERE geometry IS NULL)`.
- **Not a complete record.** NCEI warns that the reporting of large or destructive
  earthquakes "is not homogeneous in space or time, particularly for periods prior to the 1900s"
  ([NCEI](https://www.ncei.noaa.gov/products/natural-hazards/tsunamis-earthquakes-volcanoes/tsunamis/global-historical-data#uncertainty)).
  NCEI adds that the same problems "also introduce uncertainties in the earthquake and
  tsunami databases for events prior to the late 1800s" ([ISO record](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ngdc.mgg.hazards:G02151)).
  Do not read counts per century of earthquakes or tsunamis as how often they occur.
  The volcano table lists significant events only; for "a complete list of current and
  past activity for all volcanoes on the planet active during the last 10,000 years",
  NCEI points to the Smithsonian Global Volcanism Program
  ([ISO record](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ngdc.mgg.hazards:G10147)).
- **Erroneous entries are kept.** Tsunami events with `eventValidity = -1` are entries
  NCEI marks as erroneous; filter `eventValidity > 0` for real tsunamis.

## Coordinates

`geometry` is a WKB point in OGC:CRS84 (longitude, latitude in degrees), with a
GeoParquet 1.1 `bbox` covering column for fast bounding-box filters. Distances
need a spherical function; in DuckDB 2.0 `ST_Distance_Sphere` refuses to run
until you `SET geometry_always_xy = true`.

## Structure

Each collection is one GeoParquet file at collection level with no items, a
PMTiles copy for maps (`rel: pmtiles`), several styles, a thumbnail and NCEI's
ISO 19115 record. When the monthly sync replaces a GeoParquet, the earlier one
stays in the bucket as an `archive` asset (`versions/<sync time>.parquet`).
Structural links are relative; each object also has an absolute `self` link.

## Provenance and maintenance

The source repository is <https://github.com/portolan-mirrors/ncei-hazards>.
`tools/fetch.py` pages the API, `tools/build_data.py` builds the files,
`tools/make_catalog.py` writes the metadata and READMEs, and `tools/sync.py`
runs the monthly refresh. The code lists and column meanings are in
`tools/hazel.py`, each with its NCEI source. Report problems in the
[issue tracker](https://github.com/portolan-mirrors/ncei-hazards/issues).
