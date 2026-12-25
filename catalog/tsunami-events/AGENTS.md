# AGENTS.md: tsunami source events

File: `https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet`.
One row per tsunami source event in the NCEI/WDS Global Historical Tsunami
Database ([doi:10.7289/V5PN93H7](https://doi.org/10.7289/V5PN93H7)); the
observations of each event are in [tsunami-runups](../tsunami-runups/AGENTS.md).
Every claim below is quoted from NCEI or measured, with the query that would
contradict it.

## Filter on validity first

`eventValidity` rates how sure NCEI is that a tsunami happened: 4 definite, 3
probable, 2 questionable, 1 very doubtful, 0 a seiche only, and -1 an erroneous
entry that NCEI keeps in the table. Most statistics want `eventValidity > 0`, and
many want `>= 3`. No other value occurs.
<!-- SELECT id, eventValidity FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet') WHERE eventValidity NOT BETWEEN -1 AND 4 OR eventValidity IS NULL -->

`causeCode` is the source (earthquake, landslide, volcano, meteorological, ...)
and `causeCodeLabel` its name. A tsunami caused by an earthquake that is not in
the significant earthquake database has a cause of 1 and a null
`earthquakeEventId`, so count causes from `causeCode`, not from the links.
<!-- SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet') WHERE causeCode = 1 AND earthquakeEventId IS NULL HAVING count(*) = 0 -->

## Recipes

Definite and probable tsunamis per cause since 1900, with how many had a linked
source record:

```sql
SELECT causeCodeLabel,
       count(*) AS events,
       count(earthquakeEventId) AS linked_quakes,
       count(volcanoEventId) AS linked_eruptions
FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet')
WHERE eventValidity >= 3 AND year >= 1900
GROUP BY ALL
ORDER BY events DESC;
```

Each event's runups summarised, and checked against `numRunups`:

```sql
SELECT t.id, t.year, t.locationName, t.numRunups,
       count(r.id) AS runups_in_table, max(r.runupHt) AS highest_runup_m
FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet') t
LEFT JOIN read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-runups/tsunami-runups.parquet') r
  ON r.tsunamiEventId = t.id
GROUP BY ALL
ORDER BY runups_in_table DESC
LIMIT 10;
```

`numRunups` always equals the number of runup rows of the event.
<!-- SELECT t.id, t.numRunups, count(r.id) FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet') t LEFT JOIN read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-runups/tsunami-runups.parquet') r ON r.tsunamiEventId = t.id GROUP BY t.id, t.numRunups HAVING t.numRunups <> count(r.id) -->

## Quirks

- `maxWaterHeight` is NCEI's maximum for the event and does not always equal the
  highest `runupHt` among the runups in the table; use the runups when you need the
  measured value at a place.
  <!-- SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet') t JOIN (SELECT tsunamiEventId, max(runupHt) AS m FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-runups/tsunami-runups.parquet') GROUP BY 1) r ON r.tsunamiEventId = t.id WHERE t.maxWaterHeight IS DISTINCT FROM r.m HAVING count(*) = 0 -->
- `eqMagnitude` here is the magnitude stored with the tsunami record. For a linked
  earthquake it can differ from that earthquake's own `eqMagnitude`, or be present
  where the earthquake has none; prefer the earthquake table's value when linked.
  <!-- SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet') t JOIN read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/earthquakes/earthquakes.parquet') e ON t.earthquakeEventId = e.id WHERE t.eqMagnitude IS DISTINCT FROM e.eqMagnitude HAVING count(*) = 0 -->
- Many old events have no source coordinates and a null `geometry`. One record in
  the API has a latitude but no longitude; it is kept without a location, and
  `half_coordinate_ids` in the repository's `tools/build_report.json` names it.
- `regionCode` uses NCEI's tsunami regions; runups use a near-identical list in
  which code 74 is "Caribbean Sea and Bermuda" rather than "Caribbean Sea".
- `warningStatusId` is null for most events, and where it is set the event is
  almost always from 1950 or later.
  <!-- SELECT count(warningStatusId) AS set_rows, count(warningStatusId) FILTER (WHERE year >= 1950) AS since_1950 FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet') HAVING count(warningStatusId) * 2 > count(*) OR count(warningStatusId) FILTER (WHERE year >= 1950) * 10 < count(warningStatusId) * 9 -->
- Total effects (`...Total`) include the source event, so a tsunami triggered by a
  deadly earthquake carries the earthquake's deaths too.
