# Global Historical Tsunami Database: tsunami events

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/collection.json) · [Source repository](https://github.com/portolan-mirrors/ncei-hazards) · [Report a problem](https://github.com/portolan-mirrors/ncei-hazards/issues) · [Hosting repository](https://source.coop/portolan-mirrors/ncei-hazards)

[NOAA National Centers for Environmental Information (NCEI)](https://www.ncei.noaa.gov/products/natural-hazards/tsunamis-earthquakes-volcanoes): the NCEI/WDS Global Historical Tsunami Database: tsunami events ([doi:10.7289/V5PN93H7](https://doi.org/10.7289/V5PN93H7)). Tsunami source events from 2000 BC to 2026-11-30 in the Atlantic, Indian and Pacific Oceans and the Mediterranean and Caribbean Seas. One point per source event, with the date, cause and validity of the source, tsunami magnitude and intensity, the maximum water height, the number of runups and the deaths, injuries, damage and houses destroyed and damaged by the tsunami alone and in total with its source, and the ids of the source earthquake and eruption. Paged from the [HazEL API](https://www.ngdc.noaa.gov/hazel/) into GeoParquet with values unchanged; each coded column gains a `Label` column decoded with NCEI's own code lists. Read the [agent guide](AGENTS.md) before you join or count.

## What the data describes

This collection has 3,146 records (`table:row_count` in [collection.json](collection.json)), 470 of them with no location and a null geometry. The earliest is from 2000 BC and the latest from 2026-11-30. NCEI compiles the record from scientific and historical catalogs, agency reports, post-event surveys, journal articles and newspapers, and updates it "upon the availability of new" data ([ISO record](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ngdc.mgg.hazards:G02151)). It lists reported tsunami sources whether or not they caused damage, including seiches and entries NCEI marks as doubtful or erroneous; how complete it is varies with place and period.

Related collections:

- [Global Significant Earthquake Database](../earthquakes/README.md) through `earthquakeEventId`
- [Global Significant Volcanic Eruptions Database](../volcanic-eruptions/README.md) through `volcanoEventId`

The joins and their DuckDB recipes are in [AGENTS.md](AGENTS.md) and the [catalog agent guide](../AGENTS.md).

## Columns

Every column has a description in `table:columns` in [collection.json](collection.json). Each coded column below is followed by a decoded `Label` column with NCEI's wording:

| Column | Decoded in | Code list | Values in the data |
|---|---|---|---|
| `eventValidity` | `eventValidityLabel` | [HazEL API descriptor tsunami/validity](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/tsunami/validity) | Definite Tsunami (1,112); Questionable Tsunami (630); Probable Tsunami (594); Very Doubtful Tsunami (559); Erroneous entry (214); Event that only caused a seiche (37) |
| `causeCode` | `causeCodeLabel` | [HazEL API descriptor tsunami/causes](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/tsunami/causes) | Earthquake (2,080); Unknown (335); Meteorological (188); Landslide (157); Earthquake and Landslide (142); Volcano (138); ...; null (4) |
| `regionCode` | `regionCodeLabel` | [HazEL API descriptor tsunami/regions](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/tsunami/regions) | Mediterranean Sea (547); Japan (386); West Coast of South America (262); West Coast of North and Central America (244); E. Australia, New Zealand, South Pacific Is. (224); China, North and South Korea, Philippines, Taiwan (213); ...; null (1) |
| `warningStatusId` | `warningStatusIdLabel` | [HazEL tsunami event search, field help](https://www.ngdc.noaa.gov/hazel/view/hazards/tsunami/event-search) | RTW - Regional Tsunami Warning issued by PTWC for areas having no TWS (43); LTW - Local Tsunami Warning issued by regional or national TWC (26); TIB - Tsunami Information or Attention Bulletin issued by any agency (26); No warning issued (7); PTW - Pacific-wide Tsunami Warning issued by PTWC (7); Status unknown (1); null (3,036) |
| `deathsAmountOrder` | `deathsAmountOrderLabel` | [HazEL API descriptor effect/people](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/people) | Few (~1 to 50 people) (204); Many (~101 to 1000 people) (105); Very Many (~1001 or more people) (61); Some (~51 to 100 people) (34); null (2,742) |
| `missingAmountOrder` | `missingAmountOrderLabel` | [HazEL API descriptor effect/people](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/people) | Few (~1 to 50 people) (6); Many (~101 to 1000 people) (1); Some (~51 to 100 people) (1); null (3,138) |
| `injuriesAmountOrder` | `injuriesAmountOrderLabel` | [HazEL API descriptor effect/people](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/people) | Few (~1 to 50 people) (58); Many (~101 to 1000 people) (19); Some (~51 to 100 people) (14); Very Many (~1001 or more people) (9); null (3,046) |
| `damageAmountOrder` | `damageAmountOrderLabel` | [HazEL API descriptor effect/damage](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/damage) | Limited (<$1 million) (406); Moderate (~$1 to $5 million) (175); Severe (~>$5 to $24 million) (101); Extreme (~$25 million or more) (50); null (2,414) |
| `housesDestroyedAmountOrder` | `housesDestroyedAmountOrderLabel` | [HazEL API descriptor effect/houses](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/houses) | Few (~1 to 50 houses) (116); Many (~101 to 1000 houses) (90); Some (~51 to 100 houses) (53); Very Many (~1001 or more houses) (41); null (2,846) |
| `housesDamagedAmountOrder` | `housesDamagedAmountOrderLabel` | [HazEL API descriptor effect/houses](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/houses) | Few (~1 to 50 houses) (45); Many (~101 to 1000 houses) (12); Some (~51 to 100 houses) (10); Very Many (~1001 or more houses) (7); null (3,072) |
| `deathsAmountOrderTotal` | `deathsAmountOrderTotalLabel` | [HazEL API descriptor effect/people](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/people) | Few (~1 to 50 people) (436); Many (~101 to 1000 people) (216); Very Many (~1001 or more people) (163); Some (~51 to 100 people) (83); null (2,248) |
| `missingAmountOrderTotal` | `missingAmountOrderTotalLabel` | [HazEL API descriptor effect/people](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/people) | Few (~1 to 50 people) (12); Many (~101 to 1000 people) (6); Some (~51 to 100 people) (3); Very Many (~1001 or more people) (1); null (3,124) |
| `injuriesAmountOrderTotal` | `injuriesAmountOrderTotalLabel` | [HazEL API descriptor effect/people](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/people) | Few (~1 to 50 people) (172); Many (~101 to 1000 people) (124); Very Many (~1001 or more people) (63); Some (~51 to 100 people) (52); null (2,735) |
| `damageAmountOrderTotal` | `damageAmountOrderTotalLabel` | [HazEL API descriptor effect/damage](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/damage) | Limited (<$1 million) (508); Moderate (~$1 to $5 million) (396); Severe (~>$5 to $24 million) (346); Extreme (~$25 million or more) (199); null (1,697) |
| `housesDestroyedAmountOrderTotal` | `housesDestroyedAmountOrderTotalLabel` | [HazEL API descriptor effect/houses](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/houses) | Many (~101 to 1000 houses) (309); Very Many (~1001 or more houses) (172); Few (~1 to 50 houses) (171); Some (~51 to 100 houses) (115); null (2,379) |
| `housesDamagedAmountOrderTotal` | `housesDamagedAmountOrderTotalLabel` | [HazEL API descriptor effect/houses](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/houses) | Few (~1 to 50 houses) (95); Many (~101 to 1000 houses) (92); Very Many (~1001 or more houses) (79); Some (~51 to 100 houses) (56); null (2,824) |

## Quick start

```sql
-- Definite tsunamis by cause
SELECT causeCodeLabel, count(*) AS events
FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet')
WHERE eventValidity = 4
GROUP BY ALL
ORDER BY events DESC;
```

## Map styles

| Style | Column | Classes |
|---|---|---|
| Cause of the tsunami (default) | `causeCodeLabel` | Earthquake, Questionable Earthquake, Earthquake and Landslide, Landslide, Volcano and Earthquake, Volcano, Earthquake and Landslide, Volcano, Volcano and Landslide, Meteorological, Explosion, Astronomical Tide, Unknown |
| Validity of the tsunami | `eventValidityLabel` | Definite Tsunami, Probable Tsunami, Questionable Tsunami, Very Doubtful Tsunami, Event that only caused a seiche, Erroneous entry |
| Maximum water height (m) | `maxWaterHeight` | below 1, 1 to 3, 3 to 10, 10 to 30, 30 and more |
| Deaths, tsunami and source (NCEI description) | `deathsAmountOrderTotalLabel` | Few (~1 to 50 people), Some (~51 to 100 people), Many (~101 to 1000 people), Very Many (~1001 or more people) |

Grey points have no value in the styled column, or a value outside the listed classes.

## Known limitations

- `eventValidity` -1 rows are entries NCEI itself marks as erroneous, and 0 rows are seiches; most analyses want `eventValidity > 0`.
- The reference level of old water heights is not always clear, and some events may be listed twice under Julian and Gregorian dates ([NCEI](https://www.ncei.noaa.gov/products/natural-hazards/tsunamis-earthquakes-volcanoes/tsunamis/global-historical-data#uncertainty)).
- The `eqMagnitude` stored on an event can differ from the linked earthquake's own; see [AGENTS.md](AGENTS.md).

## License and citation

US Government work, unrestricted access (NOAA NCEI). NCEI's metadata states: "Access to this dataset is unrestricted." and "While every effort has been made to ensure that these data are accurate and reliable within the limits of the current state of the art, NOAA cannot assume liability for any damages caused by any errors or omissions in the data, nor as a result of the failure of the data to function on a particular system. NOAA makes no warranty, expressed or implied, nor does the fact of distribution constitute such a warranty."

Cite as: National Geophysical Data Center / World Data Service: NCEI/WDS Global Historical Tsunami Database. NOAA National Centers for Environmental Information. doi:10.7289/V5PN93H7 [access date].

## Provenance

Paged from `https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/tsunamis/events` (200 records a page, two requests at a time, retries with backoff) by `tools/fetch.py`. The fetch is accepted only when the record count equals the API's `totalItems` and every id is unique. `tools/build_data.py` loads the records with a fixed schema, decodes every coded column into a `<column>Label` column, turns latitude and longitude into a point geometry (records with no or half a coordinate keep a null geometry), and writes Hilbert-ordered GeoParquet 1.1 with a bbox column and PMTiles (tippecanoe, zoom 0-9). The API has no edit date, so the monthly sync compares a hash of the records with the last build. Last data change: 2026-12-25T03:35:57Z.

Source: [NCEI HazEL search page of the tsunami source events (original source)](https://www.ngdc.noaa.gov/hazel/view/hazards/tsunami/event-search). Metadata: [ISO 19115 record G02151](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ngdc.mgg.hazards:G02151).
