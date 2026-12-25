# Global Significant Earthquake Database

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ncei-hazards/earthquakes/collection.json) · [Source repository](https://github.com/portolan-mirrors/ncei-hazards) · [Report a problem](https://github.com/portolan-mirrors/ncei-hazards/issues) · [Hosting repository](https://source.coop/portolan-mirrors/ncei-hazards)

[NOAA National Centers for Environmental Information (NCEI)](https://www.ncei.noaa.gov/products/natural-hazards/tsunamis-earthquakes-volcanoes): the NCEI/WDS Global Significant Earthquake Database ([doi:10.7289/V5TD9V7K](https://doi.org/10.7289/V5TD9V7K)). Earthquakes from 2150 BC to 2026-12-13 that NCEI classes as significant: each caused deaths, caused moderate damage (approximately $1 million or more), had a magnitude of 7.5 or more or a Modified Mercalli Intensity of X or more, or generated a tsunami. One point per earthquake at its epicentre, with date and time, focal depth, magnitudes, intensity, the deaths, injuries, damage and houses destroyed and damaged by the earthquake alone and in total with its tsunami or eruption, and the ids of the linked tsunami and eruption. Paged from the [HazEL API](https://www.ngdc.noaa.gov/hazel/) into GeoParquet with values unchanged; each coded column gains a `Label` column decoded with NCEI's own code lists. Read the [agent guide](AGENTS.md) before you join or count.

## What the data describes

This collection has 6,700 records (`table:row_count` in [collection.json](collection.json)), 63 of them with no location and a null geometry. The earliest is from 2150 BC and the latest from 2026-12-13. NCEI compiles the record from scientific and historical catalogs, agency reports, post-event surveys, journal articles and newspapers, and updates it "upon the availability of new" data ([ISO record](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ngdc.mgg.hazards:G012153)). Only significant earthquakes are listed (by the criteria above: deaths, damage, great magnitude or intensity, or a tsunami), so it is not a complete instrumental record.

Related collections:

- [Global Historical Tsunami Database: tsunami events](../tsunami-events/README.md) through `tsunamiEventId`
- [Global Significant Volcanic Eruptions Database](../volcanic-eruptions/README.md) through `volcanoEventId`

The joins and their DuckDB recipes are in [AGENTS.md](AGENTS.md) and the [catalog agent guide](../AGENTS.md).

## Columns

Every column has a description in `table:columns` in [collection.json](collection.json). Each coded column below is followed by a decoded `Label` column with NCEI's wording:

| Column | Decoded in | Code list | Values in the data |
|---|---|---|---|
| `regionCode` | `regionCodeLabel` | [HazEL API descriptor earthquake/regions](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/earthquake/regions) | East Asia (1,096); Central and South Pacific (894); Southern Europe (892); Middle East (848); South America (688); North America and Hawaii (523); ... |
| `deathsAmountOrder` | `deathsAmountOrderLabel` | [HazEL API descriptor effect/people](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/people) | Few (~1 to 50 people) (1,485); Many (~101 to 1000 people) (647); Very Many (~1001 or more people) (389); Some (~51 to 100 people) (272); None (1); null (3,906) |
| `missingAmountOrder` | `missingAmountOrderLabel` | [HazEL API descriptor effect/people](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/people) | Few (~1 to 50 people) (17); Many (~101 to 1000 people) (8); Some (~51 to 100 people) (3); Very Many (~1001 or more people) (1); null (6,671) |
| `injuriesAmountOrder` | `injuriesAmountOrderLabel` | [HazEL API descriptor effect/people](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/people) | Few (~1 to 50 people) (881); Many (~101 to 1000 people) (455); Some (~51 to 100 people) (235); Very Many (~1001 or more people) (175); null (4,954) |
| `damageAmountOrder` | `damageAmountOrderLabel` | [HazEL API descriptor effect/damage](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/damage) | Moderate (~$1 to $5 million) (1,721); Severe (~>$5 to $24 million) (1,409); Limited (<$1 million) (1,184); Extreme (~$25 million or more) (595); null (1,791) |
| `housesDestroyedAmountOrder` | `housesDestroyedAmountOrderLabel` | [HazEL API descriptor effect/houses](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/houses) | Many (~101 to 1000 houses) (814); Very Many (~1001 or more houses) (499); Few (~1 to 50 houses) (424); Some (~51 to 100 houses) (320); None (1); null (4,642) |
| `housesDamagedAmountOrder` | `housesDamagedAmountOrderLabel` | [HazEL API descriptor effect/houses](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/houses) | Many (~101 to 1000 houses) (397); Very Many (~1001 or more houses) (352); Few (~1 to 50 houses) (276); Some (~51 to 100 houses) (235); null (5,440) |
| `deathsAmountOrderTotal` | `deathsAmountOrderTotalLabel` | [HazEL API descriptor effect/people](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/people) | Few (~1 to 50 people) (1,420); Many (~101 to 1000 people) (576); Very Many (~1001 or more people) (362); Some (~51 to 100 people) (226); null (4,116) |
| `missingAmountOrderTotal` | `missingAmountOrderTotalLabel` | [HazEL API descriptor effect/people](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/people) | Few (~1 to 50 people) (21); Many (~101 to 1000 people) (10); Some (~51 to 100 people) (2); Very Many (~1001 or more people) (2); null (6,665) |
| `injuriesAmountOrderTotal` | `injuriesAmountOrderTotalLabel` | [HazEL API descriptor effect/people](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/people) | Few (~1 to 50 people) (895); Many (~101 to 1000 people) (458); Some (~51 to 100 people) (247); Very Many (~1001 or more people) (176); null (4,924) |
| `damageAmountOrderTotal` | `damageAmountOrderTotalLabel` | [HazEL API descriptor effect/damage](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/damage) | Moderate (~$1 to $5 million) (1,392); Limited (<$1 million) (1,144); Severe (~>$5 to $24 million) (1,063); Extreme (~$25 million or more) (585); null (2,516) |
| `housesDestroyedAmountOrderTotal` | `housesDestroyedAmountOrderTotalLabel` | [HazEL API descriptor effect/houses](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/houses) | Many (~101 to 1000 houses) (844); Very Many (~1001 or more houses) (523); Few (~1 to 50 houses) (436); Some (~51 to 100 houses) (340); null (4,557) |
| `housesDamagedAmountOrderTotal` | `housesDamagedAmountOrderTotalLabel` | [HazEL API descriptor effect/houses](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/houses) | Many (~101 to 1000 houses) (353); Very Many (~1001 or more houses) (327); Few (~1 to 50 houses) (264); Some (~51 to 100 houses) (225); null (5,531) |

## Quick start

```sql
-- The ten deadliest earthquakes by total deaths
SELECT year, country, locationName, eqMagnitude, deathsTotal
FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/earthquakes/earthquakes.parquet')
WHERE deathsTotal IS NOT NULL
ORDER BY deathsTotal DESC
LIMIT 10;
```

## Map styles

| Style | Column | Classes |
|---|---|---|
| Primary magnitude (default) | `eqMagnitude` | below 5, 5 to 6, 6 to 7, 7 to 8, 8 and more |
| Deaths, total effects (NCEI description) | `deathsAmountOrderTotalLabel` | Few (~1 to 50 people), Some (~51 to 100 people), Many (~101 to 1000 people), Very Many (~1001 or more people) |
| Damage, total effects (NCEI description) | `damageAmountOrderTotalLabel` | Limited (<$1 million), Moderate (~$1 to $5 million), Severe (~>$5 to $24 million), Extreme (~$25 million or more) |
| Focal depth (km) | `eqDepth` | below 70, 70 to 300, 300 and more |

Grey points have no value in the styled column, or a value outside the listed classes.

## Known limitations

- NCEI warns that the record is not homogeneous in space or time, particularly before the 1900s, because it lists mainly earthquakes that caused death or damage: counts follow the written history of each region. Do not read trends in seismicity from it ([NCEI caveat](https://www.ncei.noaa.gov/products/natural-hazards/tsunamis-earthquakes-volcanoes/tsunamis/global-historical-data#uncertainty)).
- Before seismographs (late 1800s) magnitudes, times and epicentres were inferred from damage reports, and an epicentre may be the damaged city.
- Damage in dollars is at the value of the time of the event; the coded damage classes are in 1990 dollars.

## License and citation

US Government work, unrestricted access (NOAA NCEI). NCEI's metadata states: "Access to this dataset is unrestricted." and "While every effort has been made to ensure that these data are accurate and reliable within the limits of the current state of the art, NOAA cannot assume liability for any damages caused by any errors or omissions in the data, nor as a result of the failure of the data to function on a particular system. NOAA makes no warranty, expressed or implied, nor does the fact of distribution constitute such a warranty."

Cite as: National Geophysical Data Center / World Data Service (NGDC/WDS): NCEI/WDS Global Significant Earthquake Database. NOAA National Centers for Environmental Information. doi:10.7289/V5TD9V7K [access date].

## Provenance

Paged from `https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/earthquakes` (200 records a page, two requests at a time, retries with backoff) by `tools/fetch.py`. The fetch is accepted only when the record count equals the API's `totalItems` and every id is unique. `tools/build_data.py` loads the records with a fixed schema, decodes every coded column into a `<column>Label` column, turns latitude and longitude into a point geometry (records with no or half a coordinate keep a null geometry), and writes Hilbert-ordered GeoParquet 1.1 with a bbox column and PMTiles (tippecanoe, zoom 0-9). The API has no edit date, so the monthly sync compares a hash of the records with the last build. Last data change: 2026-12-25T03:35:57Z.

Source: [NCEI HazEL search page of the significant earthquakes (original source)](https://www.ngdc.noaa.gov/hazel/view/hazards/earthquake/search). Metadata: [ISO 19115 record G012153](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ngdc.mgg.hazards:G012153).
