# AGENTS.md: tsunami runups

File: `https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-runups/tsunami-runups.parquet`.
One row per place where a tsunami was observed: eyewitness reports, tide
gauges, deep-ocean sensors and post-tsunami surveys, from the NCEI/WDS Global
Historical Tsunami Database ([doi:10.7289/V5PN93H7](https://doi.org/10.7289/V5PN93H7)).
Every claim below is quoted from NCEI or measured, with the query that would
contradict it.

## The key is the event

`tsunamiEventId` is never null and always names a row of
[tsunami-events](../tsunami-events/AGENTS.md). The `source...` columns
(`sourceEventValidity`, `sourceCauseCode`, `sourceEqMagnitude`) and `year`,
`month`, `day` are copies from that event: the date is the date of the source,
not of the arrival.
<!-- SELECT r.id FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-runups/tsunami-runups.parquet') r JOIN read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet') t ON r.tsunamiEventId = t.id WHERE r.year IS DISTINCT FROM t.year OR r.month IS DISTINCT FROM t.month OR r.day IS DISTINCT FROM t.day OR r.sourceEventValidity IS DISTINCT FROM t.eventValidity OR r.sourceCauseCode IS DISTINCT FROM t.causeCode OR r.sourceEqMagnitude IS DISTINCT FROM t.eqMagnitude -->

The arrival is in `arrDay`/`arrHour`/`arrMin` (first wave) and
`maxWaveArrDay`/`maxWaveArrHour`/`maxWaveArrMin` (largest wave), in UTC.

## Heights depend on how they were measured

`runupHt` means different things by `typeMeasurementId`: for a tide gauge it is
"half of the maximum height (minus the normal tide)", for a runup height "the
maximum elevation the wave reaches at the maximum inundation" (ISO record
[G02151](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ngdc.mgg.hazards:G02151)).
Compare heights within one measurement type, and filter `doubtful = 'n'` to drop
the observations NCEI doubts or attributes to meteorological (`m`) or volcanic
atmospheric (`a`) waves.

```sql
SELECT typeMeasurementIdLabel, count(*) AS runups,
       round(median(runupHt), 2) AS median_m, max(runupHt) AS max_m
FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-runups/tsunami-runups.parquet')
WHERE doubtful = 'n'
GROUP BY ALL
ORDER BY runups DESC;
```

## Distance to the source

`distFromSource` is in kilometres from the event's source point. It agrees with
the great-circle distance computed from the two geometries to within 2 % or
5 km, whichever is larger, wherever all three values exist (the check below is
a haversine on the `bbox` columns, so it needs no extension):
<!-- SELECT r.id FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-runups/tsunami-runups.parquet') r JOIN read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet') t ON r.tsunamiEventId = t.id WHERE abs(2 * 6371.0088 * asin(sqrt(pow(sin(radians(t.bbox.ymin - r.bbox.ymin) / 2), 2) + cos(radians(r.bbox.ymin)) * cos(radians(t.bbox.ymin)) * pow(sin(radians(t.bbox.xmin - r.bbox.xmin) / 2), 2))) - r.distFromSource) > greatest(5, 0.02 * r.distFromSource) -->

```sql
INSTALL spatial; LOAD spatial; SET geometry_always_xy = true;
SELECT r.country, count(*) AS runups, max(r.runupHt) AS max_m,
       round(avg(ST_Distance_Sphere(r.geometry, t.geometry)) / 1000) AS mean_km_computed,
       round(avg(r.distFromSource)) AS mean_km_ncei
FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-runups/tsunami-runups.parquet') r
JOIN read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet') t
  ON r.tsunamiEventId = t.id
WHERE t.year = 2011 AND t.month = 3 AND t.day = 11
GROUP BY ALL
ORDER BY runups DESC
LIMIT 10;
```

That is the 2011 Tohoku tsunami, observed from Japan to South America.

## Quirks

- `typeMeasurementId` also holds -1 and 0, which are not in NCEI's list of 1 to
  10; their label says "Undocumented code".
- The map tiles thin points below zoom 3, where Japan's dense coastline would
  make one tile too heavy; the GeoParquet has every row.
- Effects here (`deaths`, `damageAmountOrder`, ...) are for this place only. Sum
  them per event and compare with the event's `deathsTotal`, which also counts the
  source; the two need not match, because many runups carry no effect figures.
- Some runups have no coordinates; NCEI notes place names may be mistranscribed or
  have changed over time.
