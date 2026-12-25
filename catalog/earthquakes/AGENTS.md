# AGENTS.md: significant earthquakes

File: `https://data.source.coop/portolan-mirrors/ncei-hazards/earthquakes/earthquakes.parquet`.
One row per earthquake in the NCEI/WDS Global Significant Earthquake Database
([doi:10.7289/V5TD9V7K](https://doi.org/10.7289/V5TD9V7K)). Every claim below is
quoted from NCEI or measured, with the query that would contradict it.

## What makes an earthquake "significant"

NCEI's [ISO record](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ngdc.mgg.hazards:G012153):
one that "caused deaths, caused moderate damage (approximately $1 million or
more), magnitude 7.5 or greater, Modified Mercalli Intensity (MMI) X or greater,
or the earthquake generated a tsunami". So the table is biased toward populated,
documented places; a magnitude 7 under the open ocean that hurt no one is absent.

## Magnitude

`eqMagnitude` is the first available of `eqMagMw`, `eqMagMs`, `eqMagMb`, `eqMagMl`,
`eqMagMfa` and `eqMagUnk`, in that order. Use it for a single
magnitude, and the scale columns when you need one scale throughout.
<!-- SELECT id, eqMagnitude FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/earthquakes/earthquakes.parquet') WHERE eqMagnitude IS DISTINCT FROM coalesce(eqMagMw, eqMagMs, eqMagMb, eqMagMl, eqMagMfa, eqMagUnk) -->

For pre-instrumental events the magnitude is "derived from intensities" (NCEI),
so it is an estimate. `intensity` is the maximum MMI, 1 to 12.
<!-- SELECT id, intensity FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/earthquakes/earthquakes.parquet') WHERE intensity NOT BETWEEN 1 AND 12 -->

`eqDepth` is in kilometres, positive downward; no row is negative.
<!-- SELECT id, eqDepth FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/earthquakes/earthquakes.parquet') WHERE eqDepth < 0 -->

## Recipes

Deaths per century, counting described-only events by their class:

```sql
SELECT (year // 100) * 100 AS century,
       count(*) AS earthquakes,
       sum(deathsTotal) AS counted_deaths,
       count(*) FILTER (WHERE deathsTotal IS NULL AND deathsAmountOrderTotal >= 3) AS many_deaths_uncounted
FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/earthquakes/earthquakes.parquet')
WHERE year >= 1500
GROUP BY ALL
ORDER BY century;
```

Earthquakes in a box, read through the bbox column (only the matching row groups
are fetched):

```sql
SELECT id, year, locationName, eqMagnitude, eqDepth
FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/earthquakes/earthquakes.parquet')
WHERE bbox.xmin BETWEEN 129 AND 146 AND bbox.ymin BETWEEN 30 AND 46
ORDER BY eqMagnitude DESC NULLS LAST
LIMIT 10;
```

The tsunami an earthquake caused is `tsunamiEventId`; the catalog
[agent guide](../AGENTS.md) has the full join.

## Quirks

- `deathsTotal` is meant to include `deaths`, but a few rows have the total below the
  earthquake-only figure. Take `greatest(deaths, deathsTotal)` if you need a floor.
  <!-- SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/earthquakes/earthquakes.parquet') WHERE deathsTotal < deaths HAVING count(*) = 0 -->
- When sources give different death tolls, NCEI lists "each death toll and
  corresponding reference ... as a separate record" (ISO record), so one historical
  earthquake can appear more than once.
- `country` is upper case. `locationName` usually starts with the country and a
  colon ("JAPAN:  HONSHU"), mostly followed by two spaces, so split on `:` and trim
  rather than on `": "`. Before 1900 the location is that of the damaged city, not
  an instrumental epicentre.
  <!-- SELECT id, country FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/earthquakes/earthquakes.parquet') WHERE country <> upper(country) -->
- `regionCode` uses NCEI's earthquake regions, which differ from the tsunami
  regions; compare `regionCodeLabel` across tables only by name.
