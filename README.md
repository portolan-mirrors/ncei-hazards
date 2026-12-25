# NOAA NCEI global historical hazard databases: Portolan mirror

A [Portolan](https://www.portolan-sdi.org/) catalog of the four global historical
hazard databases that the [NOAA National Centers for Environmental Information (NCEI)](https://www.ncei.noaa.gov/products/natural-hazards/tsunamis-earthquakes-volcanoes)
and the World Data Service for Geophysics publish through [HazEL](https://www.ngdc.noaa.gov/hazel/):
one GeoParquet of points per database, with PMTiles map tiles, data-driven styles,
decoded code lists, and the cross-reference ids that join them.

- Catalog: <https://data.source.coop/portolan-mirrors/ncei-hazards/catalog.json>
- Hosting page: <https://source.coop/portolan-mirrors/ncei-hazards>
- Data browser: <https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ncei-hazards/catalog.json>
- Request: [portolan-data#149](https://github.com/portolan-sdi/portolan-data/issues/149)
- Contact: nissim@radiant.earth

| Collection | Database | DOI |
|---|---|---|
| `earthquakes` | NCEI/WDS Global Significant Earthquake Database | [10.7289/V5TD9V7K](https://doi.org/10.7289/V5TD9V7K) |
| `tsunami-events` | NCEI/WDS Global Historical Tsunami Database, source events | [10.7289/V5PN93H7](https://doi.org/10.7289/V5PN93H7) |
| `tsunami-runups` | NCEI/WDS Global Historical Tsunami Database, runups | [10.7289/V5PN93H7](https://doi.org/10.7289/V5PN93H7) |
| `volcanic-eruptions` | NCEI/WDS Global Significant Volcanic Eruptions Database | [10.7289/V5JW8BSH](https://doi.org/10.7289/V5JW8BSH) |

## Joining tsunamis to their source earthquakes

```sql
SELECT t.id AS tsunami_id, t.year, t.locationName, t.causeCodeLabel, t.maxWaterHeight,
       e.id AS earthquake_id, e.eqMagnitude, e.eqDepth, e.deathsTotal AS quake_deaths_total
FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/tsunami-events/tsunami-events.parquet') t
JOIN read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/earthquakes/earthquakes.parquet') e
  ON t.earthquakeEventId = e.id
WHERE t.eventValidity = 4
ORDER BY t.maxWaterHeight DESC NULLS LAST
LIMIT 5;
```

Result for the records synced on 2026-12-25:

| tsunami_id | year | locationName | causeCodeLabel | maxWaterHeight | earthquake_id | eqMagnitude | eqDepth | quake_deaths_total |
|---|---|---|---|---|---|---|---|---|
| 1880 | 1958 | SE. ALASKA, AK | Earthquake and Landslide | 524.6 | 4167 | 7.8 | 35 | 5 |
| 3018 | 1980 | WASHINGTON | Volcano and Landslide | 250.0 | 4876 | 5.2 | 4 | 61 |
| 315 | 1674 | BANDA SEA | Earthquake and Landslide | 100.0 | 5983 | 6.8 | 40 | 2330 |
| 3 | -1610 | THERA ISLAND (SANTORINI) | Volcano | 90.0 | 5877 | | | |
| 551 | 1788 | SHUMAGIN ISLANDS, AK | Earthquake | 88.0 | 5927 | 8.0 | | |

The other joins (runups to events, eruptions to tsunamis and earthquakes) are in
[catalog/AGENTS.md](catalog/AGENTS.md).

## License

The databases are works of the US Government. NCEI's ISO 19115 records state:
"Access to this dataset is unrestricted." NOAA makes no warranty and accepts no
liability for errors or omissions. Cite each database by its DOI, for example:

> National Geophysical Data Center / World Data Service: NCEI/WDS Global Historical
> Tsunami Database. NOAA National Centers for Environmental Information.
> doi:10.7289/V5PN93H7 [access date]

The code in this repository is under the license in [LICENSE](LICENSE).

## How this mirror stays current

HazEL has no edit date, ETag or change feed, so the [Sync workflow](.github/workflows/sync.yml)
compares content. It runs on the 3rd of each month with no person or agent involved
(the 10th is a retry slot that runs only when the 3rd's run did not succeed):

1. **Probe** (about 230 API pages of 200 records, two requests at a time, with
   backoff and a descriptive User-Agent): `tools/sync.py` fetches every database and
   hashes its records independently of order. It also hashes NCEI's three ISO
   records, the code lists the catalog quotes from them and from nine API
   descriptors, and the labels in `tools/hazel.py`; it checks that the labels quoted
   from the HazEL field help still appear in the HazEL app. Each hash is compared
   with [`tools/upstream.json`](tools/upstream.json). In a quiet month the run stops
   here and uploads nothing.
2. **Rebuild only what changed**: each database whose records changed is rebuilt by
   `tools/build_data.py`. Its guards stop the run on an API field the schema does not
   describe, a code outside NCEI's list, or a style class that no longer occurs. The
   GeoParquet the bucket serves is checked against its `file:checksum` and archived as
   `versions/<previous sync>.parquet` (never overwritten). Then the archives, the new
   data and the metadata are uploaded in that order with the portolan-mirrors org
   OIDC role, and a separate job commits the new metadata. Unchanged databases are not
   touched.
3. **Changed code lists**: if NCEI changes a code list this catalog decodes, the run
   fails and opens an issue. A person updates [`tools/hazel.py`](tools/hazel.py) and
   runs Sync by hand with `accept_codes`, which rebuilds every database that decodes
   the list. A label edited in `tools/hazel.py` is relabelled by the next run on its
   own. Any other change to an ISO record only refreshes its checksum.

The [Docs check](.github/workflows/docs-check.yml) runs every documented query and
claim check against the bucket each week, runs rashid on the published catalog, and
opens an issue when either fails.

## Working on it

See [AGENTS.md](AGENTS.md) for the generators, the rebuild commands and the publish
path, and [docs/conformance.md](docs/conformance.md) for the validator gate.
