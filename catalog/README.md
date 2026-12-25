# NOAA NCEI global historical hazard databases

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ncei-hazards/catalog.json) · [Source repository](https://github.com/portolan-mirrors/ncei-hazards) · [Report a problem](https://github.com/portolan-mirrors/ncei-hazards/issues) · [Hosting repository](https://source.coop/portolan-mirrors/ncei-hazards)

A Portolan mirror of the global historical hazard databases that the [NOAA National Centers for Environmental Information (NCEI)](https://www.ncei.noaa.gov/products/natural-hazards/tsunamis-earthquakes-volcanoes) and the World Data Service for Geophysics compile: significant earthquakes, tsunami source events and their runup observations, and significant volcanic eruptions, back to the Bronze Age. NCEI serves them through its [HazEL](https://www.ngdc.noaa.gov/hazel/) search interface and API. Here each database is one GeoParquet of points with PMTiles map tiles, data-driven styles and decoded code lists, refreshed monthly.

The four tables are linked: a tsunami names its source earthquake and eruption, each runup names its tsunami, and earthquakes and eruptions name the tsunami they caused. The [agent guide](AGENTS.md) documents the joins with DuckDB recipes.

| Collection | Id | Records | Span | DOI |
|---|---|---|---|---|
| [Global Significant Earthquake Database](earthquakes/README.md) | `earthquakes` | 6,700 | 2150 BC to 2026-12-13 | [doi:10.7289/V5TD9V7K](https://doi.org/10.7289/V5TD9V7K) |
| [Global Historical Tsunami Database: tsunami events](tsunami-events/README.md) | `tsunami-events` | 3,146 | 2000 BC to 2026-11-30 | [doi:10.7289/V5PN93H7](https://doi.org/10.7289/V5PN93H7) |
| [Global Historical Tsunami Database: tsunami runups](tsunami-runups/README.md) | `tsunami-runups` | 35,177 | 2000 BC to 2026-11-30 | [doi:10.7289/V5PN93H7](https://doi.org/10.7289/V5PN93H7) |
| [Global Significant Volcanic Eruptions Database](volcanic-eruptions/README.md) | `volcanic-eruptions` | 903 | 4360 BC to 2026-05-07 | [doi:10.7289/V5JW8BSH](https://doi.org/10.7289/V5JW8BSH) |

Record counts are `table:row_count` in each collection.json, regenerated at every sync.

## License

US Government work, unrestricted access (NOAA NCEI). NCEI's ISO metadata for each database states "Access to this dataset is unrestricted." NCEI asks users to cite each database by its DOI; the citation is in each collection's README and in `sci:citation`.

## How this mirror stays current

A [scheduled workflow](https://github.com/portolan-mirrors/ncei-hazards/blob/main/.github/workflows/sync.yml) pages the API each month, rebuilds only the databases whose records changed, keeps the previous GeoParquet as an archive, and republishes. See the [repository README](https://github.com/portolan-mirrors/ncei-hazards#how-this-mirror-stays-current).
