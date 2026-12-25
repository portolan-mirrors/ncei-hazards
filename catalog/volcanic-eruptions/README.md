# Global Significant Volcanic Eruptions Database

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ncei-hazards/volcanic-eruptions/collection.json) · [Source repository](https://github.com/portolan-mirrors/ncei-hazards) · [Report a problem](https://github.com/portolan-mirrors/ncei-hazards/issues) · [Hosting repository](https://source.coop/portolan-mirrors/ncei-hazards)

[NOAA National Centers for Environmental Information (NCEI)](https://www.ncei.noaa.gov/products/natural-hazards/tsunamis-earthquakes-volcanoes): the NCEI/WDS Global Significant Volcanic Eruptions Database ([doi:10.7289/V5JW8BSH](https://doi.org/10.7289/V5JW8BSH)). Volcanic eruptions from 4360 BC to 2026-05-07 that NCEI classes as significant, plus significant volcanic events that were not eruptions. One point per event at the volcano, with the date, the volcano's GVP number, type and last-eruption class, the Volcanic Explosivity Index, the agents of the fatalities, the deaths, injuries, damage and houses destroyed by the eruption alone and in total with its tsunami and earthquake, and the ids of the linked tsunami and earthquake. Paged from the [HazEL API](https://www.ngdc.noaa.gov/hazel/) into GeoParquet with values unchanged; each coded column gains a `Label` column decoded with NCEI's own code lists. Read the [agent guide](AGENTS.md) before you join or count.

## What the data describes

This collection has 903 records (`table:row_count` in [collection.json](collection.json)), 0 of them with no location and a null geometry. The earliest is from 4360 BC and the latest from 2026-05-07. NCEI compiles the record from scientific and historical catalogs, agency reports, post-event surveys, journal articles and newspapers, and updates it "upon the availability of new" data ([ISO record](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ngdc.mgg.hazards:G10147)). Only significant volcanic events are listed, most of them eruptions and some not (`eruption` false), so it is not a complete record of eruptions.

Related collections:

- [Global Historical Tsunami Database: tsunami events](../tsunami-events/README.md) through `tsunamiEventId`
- [Global Significant Earthquake Database](../earthquakes/README.md) through `earthquakeEventId`

The joins and their DuckDB recipes are in [AGENTS.md](AGENTS.md) and the [catalog agent guide](../AGENTS.md).

## Columns

Every column has a description in `table:columns` in [collection.json](collection.json). Each coded column below is followed by a decoded `Label` column with NCEI's wording:

| Column | Decoded in | Code list | Values in the data |
|---|---|---|---|
| `timeErupt` | `timeEruptLabel` | [HazEL volcano search, field help](https://www.ngdc.noaa.gov/hazel/view/hazards/volcano/event-search) | Last known eruption 1964 or later (646); Last known eruption 1900-1963 (136); Last known eruption 1800-1899 (35); Undated, but probable Holocene eruption (26); Last known eruption 1500-1699 (19); Last known eruption A.D. 1-1499 (18); ... |
| `agent` | `agentLabel` | [HazEL API descriptor volcano/agents](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/volcano/agents) | Tephra (ash, bombs, lapilli, steam blasts. Killing either by ballistic impact, or with finer-grained ash, by suffocation, collapse of ash-covered roofs, etc.) (115); Pyroclastic flows, surges, & direct blasts (65); Mudflows/Lahars (58); Gas (emission from eruptive craters as well as fumarolic/solfataric activity) (42); Secondary (post-eruption) mudflows (35); Waves or tsunami (35); ...; null (355) |
| `deathsAmountOrder` | `deathsAmountOrderLabel` | [HazEL API descriptor effect/people](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/people) | Few (~1 to 50 people) (414); Many (~101 to 1000 people) (82); Some (~51 to 100 people) (43); Very Many (~1001 or more people) (39); None (2); null (323) |
| `missingAmountOrder` | `missingAmountOrderLabel` | [HazEL API descriptor effect/people](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/people) | Few (~1 to 50 people) (7); Many (~101 to 1000 people) (3); Some (~51 to 100 people) (2); Very Many (~1001 or more people) (2); null (889) |
| `injuriesAmountOrder` | `injuriesAmountOrderLabel` | [HazEL API descriptor effect/people](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/people) | Few (~1 to 50 people) (99); Many (~101 to 1000 people) (16); Some (~51 to 100 people) (13); Very Many (~1001 or more people) (3); null (772) |
| `damageAmountOrder` | `damageAmountOrderLabel` | [HazEL API descriptor effect/damage](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/damage) | Limited (<$1 million) (151); Moderate (~$1 to $5 million) (44); Severe (~>$5 to $24 million) (43); Extreme (~$25 million or more) (12); null (653) |
| `housesDestroyedAmountOrder` | `housesDestroyedAmountOrderLabel` | [HazEL API descriptor effect/houses](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/houses) | Few (~1 to 50 houses) (50); Many (~101 to 1000 houses) (42); Some (~51 to 100 houses) (22); Very Many (~1001 or more houses) (16); null (773) |
| `deathsAmountOrderTotal` | `deathsAmountOrderTotalLabel` | [HazEL API descriptor effect/people](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/people) | Few (~1 to 50 people) (420); Many (~101 to 1000 people) (94); Some (~51 to 100 people) (46); Very Many (~1001 or more people) (46); None (2); null (295) |
| `missingAmountOrderTotal` | `missingAmountOrderTotalLabel` | [HazEL API descriptor effect/people](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/people) | Few (~1 to 50 people) (8); Many (~101 to 1000 people) (3); Some (~51 to 100 people) (2); Very Many (~1001 or more people) (2); null (888) |
| `injuriesAmountOrderTotal` | `injuriesAmountOrderTotalLabel` | [HazEL API descriptor effect/people](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/people) | Few (~1 to 50 people) (100); Many (~101 to 1000 people) (20); Some (~51 to 100 people) (16); Very Many (~1001 or more people) (4); null (763) |
| `damageAmountOrderTotal` | `damageAmountOrderTotalLabel` | [HazEL API descriptor effect/damage](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/damage) | Limited (<$1 million) (144); Moderate (~$1 to $5 million) (58); Severe (~>$5 to $24 million) (53); Extreme (~$25 million or more) (18); null (630) |
| `housesDestroyedAmountOrderTotal` | `housesDestroyedAmountOrderTotalLabel` | [HazEL API descriptor effect/houses](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/descriptors/effect/houses) | Few (~1 to 50 houses) (57); Many (~101 to 1000 houses) (55); Some (~51 to 100 houses) (27); Very Many (~1001 or more houses) (20); null (744) |

## Quick start

```sql
-- Eruptions by Volcanic Explosivity Index
SELECT vei, count(*) AS events, sum(deathsTotal) AS deaths_where_counted
FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/volcanic-eruptions/volcanic-eruptions.parquet')
WHERE eruption
GROUP BY ALL
ORDER BY vei NULLS LAST;
```

## Map styles

| Style | Column | Classes |
|---|---|---|
| Volcanic Explosivity Index (VEI) (default) | `vei` | 0, 1, 2, 3, 4, 5, 6, 7 |
| Deaths, total effects (NCEI description) | `deathsAmountOrderTotalLabel` | Few (~1 to 50 people), Some (~51 to 100 people), Many (~101 to 1000 people), Very Many (~1001 or more people) |
| Volcano type (GVP) | `morphology` | Stratovolcano, Complex volcano, Shield volcano, Caldera, Submarine volcano, Subglacial volcano |

Grey points have no value in the styled column, or a value outside the listed classes.

## Known limitations

- `publish` is false on every record although the API serves them all; NCEI does not document the flag.
- `eruption` false marks a significant volcanic event that was not an eruption.
- Volcano types, statuses and numbers follow the Smithsonian Global Volcanism Program, which NCEI cites as a primary source; GVP's own database is not mirrored here.

## License and citation

US Government work, unrestricted access (NOAA NCEI). NCEI's metadata states: "Access to this dataset is unrestricted." and "While every effort has been made to ensure that these data are accurate and reliable within the limits of the current state of the art, NOAA cannot assume liability for any damages caused by any errors or omissions in the data, nor as a result of the failure of the data to function on a particular system. NOAA makes no warranty, expressed or implied, nor does the fact of distribution constitute such a warranty."

Cite as: National Geophysical Data Center / World Data Service (NGDC/WDS): NCEI/WDS Global Significant Volcanic Eruptions Database. NOAA National Centers for Environmental Information. doi:10.7289/V5JW8BSH [access date].

## Provenance

Paged from `https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/volcanoes` (200 records a page, two requests at a time, retries with backoff) by `tools/fetch.py`. The fetch is accepted only when the record count equals the API's `totalItems` and every id is unique. `tools/build_data.py` loads the records with a fixed schema, decodes every coded column into a `<column>Label` column, turns latitude and longitude into a point geometry (records with no or half a coordinate keep a null geometry), and writes Hilbert-ordered GeoParquet 1.1 with a bbox column and PMTiles (tippecanoe, zoom 0-9). The API has no edit date, so the monthly sync compares a hash of the records with the last build. Last data change: 2026-12-25T03:35:57Z.

Source: [NCEI HazEL search page of the significant volcanic eruptions (original source)](https://www.ngdc.noaa.gov/hazel/view/hazards/volcano/event-search). Metadata: [ISO 19115 record G10147](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ngdc.mgg.hazards:G10147).
