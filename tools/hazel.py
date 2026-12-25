"""The four NCEI HazEL databases this catalog mirrors.

One place for every fact the build, the catalog generator and the sync share:
the API, the column schemas with their meanings, the code lists that decode
the coded columns, and the map styles. Every meaning below is quoted or
condensed from one of NCEI's own sources, named in SOURCES and cited per code
list. Nothing here is guessed: a column NCEI does not document says so.
"""
from __future__ import annotations

API = "https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1"
USER_AGENT = ("portolan-mirror-ncei-hazards/1.0 "
              "(+https://github.com/portolan-mirrors/ncei-hazards)")
REPO = "https://github.com/portolan-mirrors/ncei-hazards"
PUBLIC = "https://data.source.coop/portolan-mirrors/ncei-hazards"
HOSTING = "https://source.coop/portolan-mirrors/ncei-hazards"
BROWSER = "https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ncei-hazards"
CONTACT = "nissim@radiant.earth"
HAZEL = "https://www.ngdc.noaa.gov/hazel/"
HAZARDS_PAGE = "https://www.ncei.noaa.gov/products/natural-hazards/tsunamis-earthquakes-volcanoes"
INTRO = ("https://www.ncei.noaa.gov/products/natural-hazards/tsunamis-earthquakes-volcanoes/"
         "tsunamis/global-historical-data")
UNCERTAINTY = INTRO + "#uncertainty"
ISO = "https://www.ncei.noaa.gov/metadata/geoportal/rest/metadata/item/gov.noaa.ngdc.mgg.hazards:{}/xml"
LANDING = "https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ngdc.mgg.hazards:{}"
DESCRIPTORS = API + "/descriptors/{}"

# The ISO 19115 records' wording: "Access to this dataset is unrestricted."
# and NOAA's no-liability statement. Data by a US federal agency is a work of
# the US Government, which has no copyright in the US (17 U.S.C. 105).
LICENSE_SPDX = "other"
LICENSE_TITLE = "US Government work, unrestricted access (NOAA NCEI)"
USE_LIMITATION = ("While every effort has been made to ensure that these data are accurate and "
                  "reliable within the limits of the current state of the art, NOAA cannot assume "
                  "liability for any damages caused by any errors or omissions in the data, nor as "
                  "a result of the failure of the data to function on a particular system. NOAA "
                  "makes no warranty, expressed or implied, nor does the fact of distribution "
                  "constitute such a warranty.")

# ---------------------------------------------------------------------------
# Code lists. Keys are the values in the data; values are NCEI's wording.
# `source` names where the list comes from (see SOURCE_TITLES).

PEOPLE = {"source": "effect/people", "codes": {
    0: "None", 1: "Few (~1 to 50 people)", 2: "Some (~51 to 100 people)",
    3: "Many (~101 to 1000 people)", 4: "Very Many (~1001 or more people)"}}
HOUSES = {"source": "effect/houses", "codes": {
    0: "None", 1: "Few (~1 to 50 houses)", 2: "Some (~51 to 100 houses)",
    3: "Many (~101 to 1000 houses)", 4: "Very Many (~1001 or more houses)"}}
DAMAGE = {"source": "effect/damage", "codes": {
    0: "None", 1: "Limited (<$1 million)", 2: "Moderate (~$1 to $5 million)",
    3: "Severe (~>$5 to $24 million)", 4: "Extreme (~$25 million or more)"}}
VALIDITY = {"source": "tsunami/validity", "codes": {
    -1: "Erroneous entry", 0: "Event that only caused a seiche", 1: "Very Doubtful Tsunami",
    2: "Questionable Tsunami", 3: "Probable Tsunami", 4: "Definite Tsunami"}}
CAUSE = {"source": "tsunami/causes", "codes": {
    0: "Unknown", 1: "Earthquake", 2: "Questionable Earthquake", 3: "Earthquake and Landslide",
    4: "Volcano and Earthquake", 5: "Volcano, Earthquake and Landslide", 6: "Volcano",
    7: "Volcano and Landslide", 8: "Landslide", 9: "Meteorological", 10: "Explosion",
    11: "Astronomical Tide"}}
# The ISO record of the tsunami database, attribute "Type of Measurement".
# -1 and 0 occur in the data but are not in NCEI's list.
MEASUREMENT = {"source": "iso:G02151", "iso_name": "Type of Measurement", "codes": {
    1: "Eyewitness measurement", 2: "Tide-gauge measurement", 3: "Deep ocean gauge",
    4: "Water height, Post-tsunami survey measurement",
    5: "Runup Height, Post-tsunami survey measurement", 6: "Atmospheric Wave", 7: "Seiche",
    8: "Water height in harbor, Post-tsunami survey measurement",
    9: "Splash mark, Post-tsunami survey measurement",
    10: "Flow Depth, Post-tsunami survey measurement"},
    "undocumented": [-1, 0]}
WARNING = {"source": "help:tsunami", "codes": {
    -1: "Status unknown", 0: "No warning issued",
    1: "PTW - Pacific-wide Tsunami Warning issued by PTWC",
    2: "RTW - Regional Tsunami Warning issued by PTWC for areas having no TWS",
    3: "LTW - Local Tsunami Warning issued by regional or national TWC",
    4: "TIB - Tsunami Information or Attention Bulletin issued by any agency"}}
DOUBTFUL = {"source": "help:runup", "codes": {
    "n": "Runup entry was not doubtful", "y": "Runup entry was doubtful",
    "m": "The waves likely had a meteorologic source, and thus were not true tsunami waves",
    "a": "The waves likely were generated by atmospheric waves from a volcanic source"}}
FIRST_MOTION = {"source": "iso:G02151", "iso_name": "First Motion",
                "codes": {"R": "Rise", "F": "Fall"}}
TIME_ERUPT = {"source": "help:volcano", "codes": {
    "D1": "Last known eruption 1964 or later", "D2": "Last known eruption 1900-1963",
    "D3": "Last known eruption 1800-1899", "D4": "Last known eruption 1700-1799",
    "D5": "Last known eruption 1500-1699", "D6": "Last known eruption A.D. 1-1499",
    "D7": "Last known eruption B.C. (Holocene)", "U": "Undated, but probable Holocene eruption",
    "Q": "Quaternary eruption(s) with the only known Holocene activity being hydrothermal",
    "?": "Uncertain Holocene eruption",
    # Not in the list; the value is the word itself.
    "Unknown": "Unknown"}}
# "?" occurs in the data but is not in NCEI's list.
AGENT = {"source": "volcano/agents", "multi": ",", "undocumented": ["?"], "codes": {
    "A": "Avalanche (Debris and landslides)", "E": "Electrical (lightning)",
    "F": "Floods (& Jokulhlaups)",
    "G": "Gas (emission from eruptive craters as well as fumarolic/solfataric activity)",
    "I": "Indirect deaths (disease, starvation, exposure, desolation)", "L": "Lava flows",
    "M": "Mudflows/Lahars", "m": "Secondary (post-eruption) mudflows",
    "P": "Pyroclastic flows, surges, & direct blasts",
    "S": "Seismic, or volcanic earthquake (tectonic earthquake deaths excluded)",
    "T": "Tephra (ash, bombs, lapilli, steam blasts. Killing either by ballistic impact, or "
         "with finer-grained ash, by suffocation, collapse of ash-covered roofs, etc.)",
    "W": "Waves or tsunami"}}
EQ_REGION = {"source": "earthquake/regions", "codes": {
    10: "Central, Western and S. Africa", 15: "Northern Africa", 20: "Antarctica",
    30: "East Asia", 40: "Central Asia and Caucasus", 50: "Kamchatka and Kuril Islands",
    60: "S. and SE. Asia and Indian Ocean", 70: "Atlantic Ocean", 80: "Bering Sea",
    90: "Caribbean", 100: "Central America", 110: "Eastern Europe",
    120: "Northern and Western Europe", 130: "Southern Europe", 140: "Middle East",
    150: "North America and Hawaii", 160: "South America", 170: "Central and South Pacific"}}
_TSU_REGIONS = {
    30: "Red Sea and Persian Gulf", 40: "Black Sea and Caspian Sea", 50: "Mediterranean Sea",
    60: "Indian Ocean (including W. Australia and W. Indonesia)", 70: "Southeast Atlantic Ocean",
    71: "Southwest Atlantic Ocean", 72: "Northwest Atlantic Ocean", 73: "Northeast Atlantic Ocean",
    74: "Caribbean Sea", 75: "East Coast of United States and Canada", 76: "Gulf of America/Mexico",
    77: "West Coast of Africa", 78: "Central Africa", 80: "Hawaii, Johnston Atoll, Midway I",
    81: "E. Australia, New Zealand, South Pacific Is.",
    82: "New Caledonia, New Guinea, Solomon Is., Vanuatu", 83: "E. Indonesia and Malaysia",
    84: "China, North and South Korea, Philippines, Taiwan", 85: "Japan",
    86: "Kamchatka and Kuril Islands", 87: "Alaska (including Aleutian Islands)",
    88: "West Coast of North and Central America", 89: "West Coast of South America"}
TSU_REGION = {"source": "tsunami/regions", "codes": _TSU_REGIONS}
RUNUP_REGION = {"source": "tsunami/runup/regions",
                "codes": {**_TSU_REGIONS, 74: "Caribbean Sea and Bermuda"}}

# Where each code list and column meaning comes from.
SOURCE_TITLES = {
    "effect/people": ("HazEL API descriptor effect/people", DESCRIPTORS.format("effect/people")),
    "effect/houses": ("HazEL API descriptor effect/houses", DESCRIPTORS.format("effect/houses")),
    "effect/damage": ("HazEL API descriptor effect/damage", DESCRIPTORS.format("effect/damage")),
    "tsunami/validity": ("HazEL API descriptor tsunami/validity",
                         DESCRIPTORS.format("tsunami/validity")),
    "tsunami/causes": ("HazEL API descriptor tsunami/causes", DESCRIPTORS.format("tsunami/causes")),
    "tsunami/regions": ("HazEL API descriptor tsunami/regions",
                        DESCRIPTORS.format("tsunami/regions")),
    "tsunami/runup/regions": ("HazEL API descriptor tsunami/runup/regions",
                              DESCRIPTORS.format("tsunami/runup/regions")),
    "earthquake/regions": ("HazEL API descriptor earthquake/regions",
                           DESCRIPTORS.format("earthquake/regions")),
    "volcano/agents": ("HazEL API descriptor volcano/agents", DESCRIPTORS.format("volcano/agents")),
    "iso:G02151": ("ISO 19115 record of the tsunami database (G02151)", ISO.format("G02151")),
    "iso:G012153": ("ISO 19115 record of the earthquake database (G012153)", ISO.format("G012153")),
    "iso:G10147": ("ISO 19115 record of the volcano database (G10147)", ISO.format("G10147")),
    "help:tsunami": ("HazEL tsunami event search, field help",
                     "https://www.ngdc.noaa.gov/hazel/view/hazards/tsunami/event-search"),
    "help:runup": ("HazEL tsunami runup search, field help",
                   "https://www.ngdc.noaa.gov/hazel/view/hazards/tsunami/runup-search"),
    "help:volcano": ("HazEL volcano search, field help",
                     "https://www.ngdc.noaa.gov/hazel/view/hazards/volcano/event-search"),
    "help:earthquake": ("HazEL earthquake search, field help",
                        "https://www.ngdc.noaa.gov/hazel/view/hazards/earthquake/search"),
}


def source_ref(key: str) -> str:
    title, url = SOURCE_TITLES[key]
    return f"[{title}]({url})"


# ---------------------------------------------------------------------------
# Column schemas. (name, DuckDB type, description). The order is the column
# order of the GeoParquet. `latitude` and `longitude` are read from the API and
# become the point `geometry`, so they are not columns of the output.

def _time(what: str) -> list:
    return [
        ("year", "INTEGER", f"Year of the {what}, UTC. Negative years are BC (-2150 is 2150 BC); "
                            "there is no year 0 in the data."),
        ("month", "INTEGER", f"Month of the {what}, 1 to 12, UTC. Null when unknown."),
        ("day", "INTEGER", f"Day of the month of the {what}, UTC; the local date may differ by "
                           "one day. Null when unknown."),
        ("hour", "INTEGER", f"Hour of the {what}, 0 to 23, UTC. Null when unknown."),
        ("minute", "INTEGER", f"Minute of the {what}, UTC. Null when unknown."),
        ("second", "DOUBLE", f"Second of the {what}, UTC. Null when unknown."),
    ]


def _effects(by: str, total: str | None, houses_damaged: bool = True) -> list:
    """The effect columns: counts with their coded descriptions, then the
    same set suffixed Total when the database has them."""
    def block(suffix: str, scope: str) -> list:
        return [
            (f"deaths{suffix}", "INTEGER", f"Number of deaths {scope}. Null when not reported."),
            (f"deathsAmountOrder{suffix}", "INTEGER",
             f"Description of the number of deaths {scope}, coded 0-4 on NCEI's people scale "
             "(decoded in the next column). Given when only a description such as 'few' or 'many' "
             "was found, and also added for search when the number is known."),
            (f"missing{suffix}", "INTEGER", f"Number of people missing {scope}."),
            (f"missingAmountOrder{suffix}", "INTEGER",
             f"Description of the number of people missing {scope}, coded 0-4 on NCEI's people "
             "scale."),
            (f"injuries{suffix}", "INTEGER", f"Number of injuries {scope}."),
            (f"injuriesAmountOrder{suffix}", "INTEGER",
             f"Description of the number of injuries {scope}, coded 0-4 on NCEI's people scale."),
            (f"damageMillionsDollars{suffix}", "DOUBLE",
             f"Damage {scope} in millions of US dollars at the time of the event (multiply by "
             "1,000,000; not adjusted for inflation; foreign currency converted with the "
             "exchange rate of the time)."),
            (f"damageAmountOrder{suffix}", "INTEGER",
             f"Description of the damage {scope}, coded 0-4 on NCEI's damage scale (1990 dollars, "
             "decoded in the next column). NCEI: LIMITED is synonymous with slight, minor and "
             "light; SEVERE with major, extensive and heavy; EXTREME with catastrophic."),
            (f"housesDestroyed{suffix}", "INTEGER", f"Number of houses destroyed {scope}."),
            (f"housesDestroyedAmountOrder{suffix}", "INTEGER",
             f"Description of the number of houses destroyed {scope}, coded 0-4 on NCEI's houses "
             "scale."),
            (f"housesDamaged{suffix}", "INTEGER", f"Number of houses damaged {scope}."),
            (f"housesDamagedAmountOrder{suffix}", "INTEGER",
             f"Description of the number of houses damaged {scope}, coded 0-4 on NCEI's houses "
             "scale."),
        ]
    cols = block("", by)
    if total:
        cols += block("Total", total)
    if not houses_damaged:
        cols = [c for c in cols if not c[0].startswith("housesDamaged")]
    return cols


_EQ_TOTAL = ("in total: the earthquake and its secondary effects (tsunami, volcano, etc.), "
             "NCEI's 'Total Effects' group")
_TS_TOTAL = "in total: the tsunami and its source event, NCEI's 'Total Effects (Tsunami and Source)' group"
_VO_TOTAL = "in total: the eruption with its tsunami and earthquake, NCEI's 'Total Effects' group"

EARTHQUAKE_COLUMNS = [
    ("id", "INTEGER", "NCEI's id of the earthquake (unique). Other databases point at it as "
                      "`earthquakeEventId`."),
    *_time("earthquake"),
    ("tsunamiEventId", "INTEGER", "The tsunami this earthquake caused: `id` in tsunami-events. "
                                  "Null when there was none."),
    ("volcanoEventId", "INTEGER", "The volcanic eruption this earthquake occurred with: `id` in "
                                  "volcanic-eruptions. Null when there was none."),
    ("country", "VARCHAR", "Country where the earthquake occurred, as NCEI writes it (upper case)."),
    ("area", "VARCHAR", "State, province or prefecture, where given."),
    ("locationName", "VARCHAR",
     "Country, then province or state, then the cities where damage was reported. Approximate: "
     "before 1900 the location is that of the damaged city."),
    ("regionCode", "INTEGER", "NCEI earthquake region code (decoded in `regionCodeLabel`)."),
    ("eqDepth", "INTEGER", "Focal depth in kilometres, positive downward."),
    ("eqMagnitude", "DOUBLE",
     "Primary magnitude: the first available of Mw, Ms, Mb, Ml, Mfa and unknown-scale magnitude, "
     "in that order. Pre-instrumental magnitudes are derived from intensities."),
    ("eqMagMw", "DOUBLE", "Moment magnitude Mw."),
    ("eqMagMs", "DOUBLE", "Surface-wave magnitude Ms."),
    ("eqMagMb", "DOUBLE", "Body-wave magnitude Mb."),
    ("eqMagMl", "DOUBLE", "Local (Richter) magnitude Ml."),
    ("eqMagMfa", "DOUBLE", "Magnitude Mfa, computed from the felt area."),
    ("eqMagUnk", "DOUBLE", "Magnitude on an unknown scale."),
    ("intensity", "INTEGER",
     "Maximum Modified Mercalli Intensity, 1 to 12 (Roman numerals I-XII converted to numbers; "
     "scale of Wood and Neumann 1931). NCEI notes that for recent events X (10) is the highest "
     "value in practice."),
    *_effects("from the earthquake", _EQ_TOTAL),
    ("publish", "BOOLEAN", "NCEI editorial flag. NCEI does not document it; the API serves the "
                           "record either way."),
]

TSUNAMI_EVENT_COLUMNS = [
    ("id", "INTEGER", "NCEI's id of the tsunami event (unique). Runups and the other databases "
                      "point at it as `tsunamiEventId`."),
    *_time("tsunami source event"),
    ("eventValidity", "INTEGER", "Validity of the tsunami, -1 to 4 (decoded in "
                                 "`eventValidityLabel`). -1 marks an erroneous entry that NCEI "
                                 "keeps; filter `eventValidity > 0` for real tsunamis."),
    ("causeCode", "INTEGER", "Cause of the tsunami, 0 to 11 (decoded in `causeCodeLabel`)."),
    ("earthquakeEventId", "INTEGER", "The source earthquake: `id` in earthquakes. Null when the "
                                     "source was not a significant earthquake in NCEI's database."),
    ("volcanoEventId", "INTEGER", "The source eruption: `id` in volcanic-eruptions. Null when none."),
    ("eqMagnitude", "DOUBLE",
     "Magnitude of the source earthquake as stored with the tsunami event. It can differ from "
     "`eqMagnitude` of the linked earthquake record; see AGENTS.md."),
    ("eqDepth", "INTEGER", "Focal depth of the source earthquake in kilometres."),
    ("country", "VARCHAR", "Country where the tsunami source occurred."),
    ("area", "VARCHAR", "State, province or prefecture of the tsunami source."),
    ("locationName", "VARCHAR", "Location of the source. Approximate: before 1900 it is the place "
                                "of the maximum effects."),
    ("regionCode", "INTEGER", "NCEI tsunami region code (decoded in `regionCodeLabel`)."),
    ("maxWaterHeight", "DOUBLE",
     "The maximum water height above sea level for this event, in metres (NCEI). It can "
     "differ from the highest `runupHt` of the event's runups in tsunami-runups."),
    ("numRunups", "INTEGER", "Number of runups of this event in tsunami-runups."),
    ("numDeposits", "INTEGER", "Number of records of this event in NCEI's tsunami deposits "
                               "database (not mirrored here)."),
    ("tsMtAbe", "DOUBLE", "Tsunami magnitude Mt of Abe (1979, 1981)."),
    ("tsMtIi", "DOUBLE", "Tsunami magnitude of Iida and others (1967), M = log2(h), h the maximum "
                         "runup height."),
    ("tsIntensity", "DOUBLE", "Tsunami intensity of Soloviev and Go (1974), I = log2(2^(1/2) * h), "
                              "h the maximum runup height."),
    ("warningStatusId", "INTEGER", "Tsunami warning status, -1 to 4 (decoded in "
                                   "`warningStatusIdLabel`). Null for most events."),
    ("oceanicTsunami", "BOOLEAN", "True when the tsunami originated in an ocean body, false for a "
                                  "disturbance in an inland river or lake."),
    *_effects("from the tsunami", _TS_TOTAL),
    ("publish", "BOOLEAN", "NCEI editorial flag. NCEI does not document it; the API serves the "
                           "record either way."),
]

TSUNAMI_RUNUP_COLUMNS = [
    ("id", "INTEGER", "NCEI's id of the runup (unique)."),
    ("tsunamiEventId", "INTEGER", "The tsunami event this runup belongs to: `id` in tsunami-events. "
                                  "Never null."),
    ("earthquakeEventId", "INTEGER", "The source earthquake of the event: `id` in earthquakes "
                                     "(the same as on the event)."),
    ("volcanoEventId", "INTEGER", "The source eruption of the event: `id` in volcanic-eruptions."),
    *_time("tsunami source event (not of the arrival)"),
    ("sourceEventValidity", "INTEGER", "`eventValidity` of the source event, copied by NCEI "
                                       "(decoded in `sourceEventValidityLabel`)."),
    ("sourceCauseCode", "INTEGER", "`causeCode` of the source event (decoded in "
                                   "`sourceCauseCodeLabel`)."),
    ("sourceEqMagnitude", "DOUBLE", "Magnitude of the source earthquake."),
    ("sourceOceanicTsunami", "BOOLEAN", "`oceanicTsunami` of the source event."),
    ("doubtful", "VARCHAR", "Whether the runup observation is doubtful: n, y, m or a (decoded in "
                            "`doubtfulLabel`)."),
    ("country", "VARCHAR", "Country where the tsunami effects were observed."),
    ("area", "VARCHAR", "State, province or prefecture where the effects were observed."),
    ("locationName", "VARCHAR", "Place (city, state or island) where the effects were observed."),
    ("regionCode", "INTEGER", "NCEI runup region code (decoded in `regionCodeLabel`)."),
    ("distFromSource", "DOUBLE", "Distance from the tsunami source to the runup location, in km."),
    ("arrDay", "INTEGER", "Day of arrival of the initial wave, UTC."),
    ("arrHour", "INTEGER", "Hour of arrival of the initial wave, UTC."),
    ("arrMin", "INTEGER", "Minute of arrival of the initial wave, UTC."),
    ("travHours", "INTEGER", "Travel time of the initial wave from the source: hours."),
    ("travMins", "INTEGER", "Travel time of the initial wave from the source: minutes."),
    ("maxWaveArrDay", "INTEGER", "Day of arrival of the maximum wave, UTC."),
    ("maxWaveArrHour", "INTEGER", "Hour of arrival of the maximum wave, UTC."),
    ("maxWaveArrMin", "INTEGER", "Minute of arrival of the maximum wave, UTC."),
    ("runupHt", "DOUBLE",
     "Maximum water height above sea level at this location, in metres. For a tide gauge, half "
     "of the maximum wave height minus the normal tide; for a runup height, the maximum "
     "elevation the wave reached at maximum inundation. NCEI notes the reference level is not "
     "always clear."),
    ("runupHoriz", "DOUBLE", "Maximum horizontal inundation (inland flooding) distance, in metres."),
    ("typeMeasurementId", "INTEGER", "How the runup was measured (decoded in "
                                     "`typeMeasurementIdLabel`)."),
    ("period", "DOUBLE", "Wave period in minutes, of the first cycle when available."),
    ("firstMotion", "VARCHAR", "First motion of the wave: R rise or F fall."),
    ("maxTroughHt", "DOUBLE", "Maximum trough below sea level, in metres."),
    ("maxTroughDay", "INTEGER", "Day of the maximum trough, UTC."),
    ("maxTroughHour", "INTEGER", "Hour of the maximum trough, UTC."),
    ("maxTroughMin", "INTEGER", "Minute of the maximum trough, UTC."),
    *_effects("from the tsunami at this location", None),
    ("publish", "BOOLEAN", "NCEI editorial flag. NCEI does not document it; the API serves the "
                           "record either way."),
]

VOLCANO_COLUMNS = [
    ("id", "INTEGER", "NCEI's id of the volcanic event (unique). Other databases point at it as "
                      "`volcanoEventId`."),
    ("year", "INTEGER", "Year of the event. Negative years are BC."),
    ("month", "INTEGER", "Month of the event, 1 to 12. Null when unknown."),
    ("day", "INTEGER", "Day of the month of the event. Null when unknown. Where available the "
                       "date is the peak of activity, such as the day of the deaths, damage, "
                       "tsunami or earthquake."),
    ("tsunamiEventId", "INTEGER", "The tsunami this eruption caused: `id` in tsunami-events."),
    ("earthquakeEventId", "INTEGER", "The significant earthquake that occurred with the eruption: "
                                     "`id` in earthquakes."),
    ("volcanoLocationId", "INTEGER", "NCEI's id of the volcano in its volcano locations database. "
                                     "Several eruptions of one volcano share it."),
    ("volcanoLocationNewNum", "INTEGER",
     "Volcano Number of the Smithsonian Global Volcanism Program (GVP), its permanent unique "
     "identifier for the volcano."),
    ("volcanoLocationNum", "VARCHAR",
     "Previous volcano number of the Catalog of Active Volcanoes of the World: region, "
     "subregion, then volcano after the hyphen. Retired on 2013-09-30."),
    ("name", "VARCHAR", "Volcano name."),
    ("location", "VARCHAR", "Location of the volcano (region or island)."),
    ("country", "VARCHAR", "Country in which the volcano is located."),
    ("elevation", "INTEGER", "Elevation of the volcano above mean sea level, in metres; negative "
                             "for a submarine volcano."),
    ("morphology", "VARCHAR", "Volcano type as listed by the Smithsonian Global Volcanism Program."),
    ("status", "VARCHAR", "Volcano status as listed by the Smithsonian Global Volcanism Program "
                          "(how the Holocene activity is known, e.g. Historical, Radiocarbon)."),
    ("timeErupt", "VARCHAR", "Date class of the volcano's last known eruption, from the GVP "
                             "(decoded in `timeEruptLabel`). D1 is 1964 or later."),
    ("vei", "INTEGER",
     "Volcanic Explosivity Index, 0 to 8 (Newhall and Self 1982), based mainly on the erupted "
     "mass or volume. Historic eruptions that were explosive with no other information get a "
     "default VEI of 2."),
    ("agent", "VARCHAR", "Agents that caused the fatalities, comma-separated codes after Simkin "
                         "and Siebert 1994 (decoded in `agentLabel`)."),
    ("significant", "BOOLEAN", "NCEI flag. NCEI does not document it; true in every record so far."),
    ("eruption", "BOOLEAN",
     "True for an eruption as the GVP defines it (explosive ejection of fragmental material, "
     "effusion of molten lava, or both). False for a significant volcanic event, such as deaths "
     "or damage, that was not an eruption."),
    # NCEI's volcano table has no houses-damaged columns.
    *_effects("from the eruption", _VO_TOTAL, houses_damaged=False),
    ("publish", "BOOLEAN", "NCEI editorial flag. NCEI does not document it, and it is false in "
                           "every volcano record although the API serves them all."),
]

# Coded columns -> code list. Each gets a decoded VARCHAR column named
# <column>Label, placed right after it.
def _effect_codes(total: bool, houses_damaged: bool = True) -> dict:
    out = {}
    for sfx in ([""] + (["Total"] if total else [])):
        out.update({f"deathsAmountOrder{sfx}": PEOPLE, f"missingAmountOrder{sfx}": PEOPLE,
                    f"injuriesAmountOrder{sfx}": PEOPLE, f"damageAmountOrder{sfx}": DAMAGE,
                    f"housesDestroyedAmountOrder{sfx}": HOUSES,
                    f"housesDamagedAmountOrder{sfx}": HOUSES})
    if not houses_damaged:
        out = {k: v for k, v in out.items() if not k.startswith("housesDamaged")}
    return out


def label(col: str) -> str:
    return f"{col}Label"


# ---------------------------------------------------------------------------
# Styles. kind "step": numeric classes; kind "match": decoded categories, each
# of which must occur in the data (tools/build_data.py checks every branch).

ZOOM_RADIUS = ["interpolate", ["linear"], ["zoom"], 0, 2.2, 4, 3.5, 8, 6]

DATABASES = [
    {
        "id": "earthquakes", "endpoint": "earthquakes", "iso": "G012153",
        "doi": "10.7289/V5TD9V7K",
        "title": "NCEI/WDS Global Significant Earthquake Database",
        "short": "significant earthquakes",
        "columns": EARTHQUAKE_COLUMNS,
        "codes": {"regionCode": EQ_REGION, **_effect_codes(True)},
        "citation": ("National Geophysical Data Center / World Data Service (NGDC/WDS): NCEI/WDS "
                     "Global Significant Earthquake Database. NOAA National Centers for "
                     "Environmental Information. doi:10.7289/V5TD9V7K"),
        "search": "https://www.ngdc.noaa.gov/hazel/view/hazards/earthquake/search",
        "tile_columns": ["id", "year", "month", "day", "country", "locationName", "eqMagnitude",
                         "eqDepth", "intensity", "deathsTotal", "deathsAmountOrderTotalLabel",
                         "damageAmountOrderTotalLabel", "tsunamiEventId", "volcanoEventId"],
        "styles": [
            {"id": "magnitude", "title": "Primary magnitude", "default": True, "kind": "step",
             "column": "eqMagnitude",
             "classes": [(None, "#fdd49e"), (5, "#fdbb84"), (6, "#fc8d59"), (7, "#d7301f"),
                         (8, "#7f0000")],
             "description": "Earthquakes classed by `eqMagnitude` in steps of one magnitude "
                            "unit; grey dots have no magnitude."},
            {"id": "deaths-total", "title": "Deaths, total effects (NCEI description)",
             "kind": "match", "column": "deathsAmountOrderTotalLabel",
             "classes": [(PEOPLE["codes"][1], "#dadaeb"), (PEOPLE["codes"][2], "#9e9ac8"),
                         (PEOPLE["codes"][3], "#6a51a3"), (PEOPLE["codes"][4], "#3f007d")],
             "description": "NCEI's description of total deaths (earthquake plus tsunami, "
                            "volcano, etc.); grey dots have none recorded."},
            {"id": "damage-total", "title": "Damage, total effects (NCEI description)",
             "kind": "match", "column": "damageAmountOrderTotalLabel",
             "classes": [(DAMAGE["codes"][1], "#c7e9b4"), (DAMAGE["codes"][2], "#7fcdbb"),
                         (DAMAGE["codes"][3], "#1d91c0"), (DAMAGE["codes"][4], "#0c2c84")],
             "description": "NCEI's damage class of the total effects, in 1990 dollars; grey dots "
                            "have none recorded."},
            {"id": "focal-depth", "title": "Focal depth (km)", "kind": "step", "column": "eqDepth",
             "classes": [(None, "#fee391"), (70, "#41ab5d"), (300, "#08306b")],
             "description": "`eqDepth` in the conventional shallow (below 70 km), intermediate "
                            "(70-300 km) and deep (300 km and more) classes; grey dots have no "
                            "depth."},
        ],
    },
    {
        "id": "tsunami-events", "endpoint": "tsunamis/events", "iso": "G02151",
        "doi": "10.7289/V5PN93H7",
        "title": "NCEI/WDS Global Historical Tsunami Database: tsunami events",
        "short": "tsunami source events",
        "columns": TSUNAMI_EVENT_COLUMNS,
        "codes": {"eventValidity": VALIDITY, "causeCode": CAUSE, "regionCode": TSU_REGION,
                  "warningStatusId": WARNING, **_effect_codes(True)},
        "citation": ("National Geophysical Data Center / World Data Service: NCEI/WDS Global "
                     "Historical Tsunami Database. NOAA National Centers for Environmental "
                     "Information. doi:10.7289/V5PN93H7"),
        "search": "https://www.ngdc.noaa.gov/hazel/view/hazards/tsunami/event-search",
        "tile_columns": ["id", "year", "month", "day", "country", "locationName", "eventValidity",
                         "eventValidityLabel", "causeCodeLabel", "maxWaterHeight", "numRunups",
                         "deathsTotal", "deathsAmountOrderTotalLabel", "earthquakeEventId",
                         "volcanoEventId"],
        "styles": [
            {"id": "cause", "title": "Cause of the tsunami", "default": True, "kind": "match",
             "column": "causeCodeLabel",
             "classes": [(CAUSE["codes"][1], "#1f78b4"), (CAUSE["codes"][2], "#a6cee3"),
                         (CAUSE["codes"][3], "#33a02c"), (CAUSE["codes"][8], "#b2df8a"),
                         (CAUSE["codes"][4], "#fb9a99"), (CAUSE["codes"][5], "#e31a1c"),
                         (CAUSE["codes"][6], "#ff7f00"), (CAUSE["codes"][7], "#fdbf6f"),
                         (CAUSE["codes"][9], "#6a3d9a"), (CAUSE["codes"][10], "#b15928"),
                         (CAUSE["codes"][11], "#cab2d6"), (CAUSE["codes"][0], "#969696")],
             "description": "`causeCodeLabel`, NCEI's cause code of the source event."},
            {"id": "validity", "title": "Validity of the tsunami", "kind": "match",
             "column": "eventValidityLabel",
             "classes": [(VALIDITY["codes"][4], "#005a32"), (VALIDITY["codes"][3], "#41ab5d"),
                         (VALIDITY["codes"][2], "#addd8e"), (VALIDITY["codes"][1], "#fee391"),
                         (VALIDITY["codes"][0], "#fe9929"), (VALIDITY["codes"][-1], "#cc4c02")],
             "description": "`eventValidityLabel`: how sure NCEI is that the event was a tsunami. "
                            "Erroneous entries are kept in the database and shown here."},
            {"id": "max-water-height", "title": "Maximum water height (m)", "kind": "step",
             "column": "maxWaterHeight",
             "classes": [(None, "#c6dbef"), (1, "#6baed6"), (3, "#2171b5"), (10, "#08519c"),
                         (30, "#08306b")],
             "description": "`maxWaterHeight`, NCEI's maximum water height for the event "
                            "(it can differ from the highest runup); grey dots have none."},
            {"id": "deaths-total", "title": "Deaths, tsunami and source (NCEI description)",
             "kind": "match", "column": "deathsAmountOrderTotalLabel",
             "classes": [(PEOPLE["codes"][1], "#fcbba1"), (PEOPLE["codes"][2], "#fb6a4a"),
                         (PEOPLE["codes"][3], "#cb181d"), (PEOPLE["codes"][4], "#67000d")],
             "description": "NCEI's description of total deaths from the tsunami and its source; "
                            "grey dots have none recorded."},
        ],
    },
    {
        "id": "tsunami-runups", "endpoint": "tsunamis/runups", "iso": "G02151",
        "doi": "10.7289/V5PN93H7",
        "title": "NCEI/WDS Global Historical Tsunami Database: tsunami runups",
        "short": "tsunami runup observations",
        "columns": TSUNAMI_RUNUP_COLUMNS,
        # Every runup is in the tiles from zoom 3; below, a thinned sample.
        "base_zoom": 3,
        "codes": {"sourceEventValidity": VALIDITY, "sourceCauseCode": CAUSE,
                  "doubtful": DOUBTFUL, "regionCode": RUNUP_REGION,
                  "typeMeasurementId": MEASUREMENT, "firstMotion": FIRST_MOTION,
                  **_effect_codes(False)},
        "citation": ("National Geophysical Data Center / World Data Service: NCEI/WDS Global "
                     "Historical Tsunami Database. NOAA National Centers for Environmental "
                     "Information. doi:10.7289/V5PN93H7"),
        "search": "https://www.ngdc.noaa.gov/hazel/view/hazards/tsunami/runup-search",
        "tile_columns": ["id", "tsunamiEventId", "year", "country", "locationName", "runupHt",
                         "runupHoriz", "distFromSource", "typeMeasurementIdLabel", "doubtfulLabel",
                         "deaths", "deathsAmountOrderLabel"],
        "styles": [
            {"id": "water-height", "title": "Maximum water height at the location (m)",
             "default": True, "kind": "step", "column": "runupHt",
             "classes": [(None, "#ffffcc"), (0.5, "#a1dab4"), (1, "#41b6c4"), (3, "#2c7fb8"),
                         (10, "#253494")],
             "description": "`runupHt` of each observation; grey dots have no height."},
            {"id": "measurement-type", "title": "Type of measurement", "kind": "match",
             "column": "typeMeasurementIdLabel",
             "classes": [(MEASUREMENT["codes"][1], "#e41a1c"), (MEASUREMENT["codes"][2], "#377eb8"),
                         (MEASUREMENT["codes"][3], "#4daf4a"), (MEASUREMENT["codes"][4], "#984ea3"),
                         (MEASUREMENT["codes"][5], "#ff7f00"), (MEASUREMENT["codes"][10], "#a65628"),
                         (MEASUREMENT["codes"][8], "#f781bf"), (MEASUREMENT["codes"][9], "#ffff33"),
                         (MEASUREMENT["codes"][7], "#999999"), (MEASUREMENT["codes"][6], "#66c2a5")],
             "description": "`typeMeasurementIdLabel`: eyewitness, tide gauge, deep-ocean gauge or "
                            "a post-tsunami survey measure. Codes -1 and 0, which NCEI does not "
                            "list, draw grey."},
            {"id": "deaths", "title": "Deaths at the location (NCEI description)", "kind": "match",
             "column": "deathsAmountOrderLabel",
             "classes": [(PEOPLE["codes"][1], "#fdd0a2"), (PEOPLE["codes"][2], "#fd8d3c"),
                         (PEOPLE["codes"][3], "#d94801"), (PEOPLE["codes"][4], "#7f2704")],
             "description": "NCEI's description of the deaths at each runup location; grey dots "
                            "have none recorded."},
            {"id": "doubtful", "title": "Doubtful observations", "kind": "match",
             "column": "doubtfulLabel",
             "classes": [(DOUBTFUL["codes"]["n"], "#2b8cbe"), (DOUBTFUL["codes"]["y"], "#e34a33"),
                         (DOUBTFUL["codes"]["m"], "#fdbb84"), (DOUBTFUL["codes"]["a"], "#7a0177")],
             "description": "`doubtfulLabel`: the observations NCEI marks as doubtful, or as "
                            "meteorological or volcanic atmospheric waves rather than tsunami "
                            "waves."},
        ],
    },
    {
        "id": "volcanic-eruptions", "endpoint": "volcanoes", "iso": "G10147",
        "doi": "10.7289/V5JW8BSH",
        "title": "NCEI/WDS Global Significant Volcanic Eruptions Database",
        "short": "significant volcanic eruptions",
        "columns": VOLCANO_COLUMNS,
        "codes": {"timeErupt": TIME_ERUPT, "agent": AGENT,
                  **_effect_codes(True, houses_damaged=False)},
        "citation": ("National Geophysical Data Center / World Data Service (NGDC/WDS): NCEI/WDS "
                     "Global Significant Volcanic Eruptions Database. NOAA National Centers for "
                     "Environmental Information. doi:10.7289/V5JW8BSH"),
        "search": "https://www.ngdc.noaa.gov/hazel/view/hazards/volcano/event-search",
        "tile_columns": ["id", "year", "month", "day", "name", "country", "morphology", "vei",
                         "eruption", "deathsTotal", "deathsAmountOrderTotalLabel", "agentLabel",
                         "tsunamiEventId", "earthquakeEventId"],
        "styles": [
            {"id": "vei", "title": "Volcanic Explosivity Index (VEI)", "default": True,
             "kind": "match", "column": "vei",
             "classes": [(0, "#fff7bc"), (1, "#fee391"), (2, "#fec44f"), (3, "#fe9929"),
                         (4, "#ec7014"), (5, "#cc4c02"), (6, "#8c2d04"), (7, "#4d1a02")],
             "description": "`vei` of each event, 0 (non-explosive) to 7 in the data; grey dots "
                            "have no VEI."},
            {"id": "deaths-total", "title": "Deaths, total effects (NCEI description)",
             "kind": "match", "column": "deathsAmountOrderTotalLabel",
             "classes": [(PEOPLE["codes"][1], "#d4b9da"), (PEOPLE["codes"][2], "#df65b0"),
                         (PEOPLE["codes"][3], "#ce1256"), (PEOPLE["codes"][4], "#67001f")],
             "description": "NCEI's description of total deaths (eruption plus tsunami and "
                            "earthquake); grey dots have none recorded."},
            {"id": "volcano-type", "title": "Volcano type (GVP)", "kind": "match",
             "column": "morphology",
             "classes": [("Stratovolcano", "#1b9e77"), ("Complex volcano", "#d95f02"),
                         ("Shield volcano", "#7570b3"), ("Caldera", "#e7298a"),
                         ("Submarine volcano", "#66a61e"), ("Subglacial volcano", "#e6ab02")],
             "description": "`morphology`, the volcano type: the six most common types; grey dots "
                            "are the other types."},
        ],
    },
]

BY_ID = {d["id"]: d for d in DATABASES}


def output_columns(db: dict) -> list[tuple[str, str, str]]:
    """The GeoParquet columns in order: each coded column followed by its
    decoded label, then `geometry` (added by the build)."""
    out = []
    for name, typ, desc in db["columns"]:
        out.append((name, typ, desc))
        if name in db["codes"]:
            cl = db["codes"][name]
            extra = " Codes not in NCEI's list are kept as 'Undocumented code <n>'." if cl.get(
                "undocumented") else ""
            multi = " Several codes are joined with '; '." if cl.get("multi") else ""
            out.append((label(name), "VARCHAR",
                        f"`{name}` decoded with NCEI's wording from the "
                        f"{SOURCE_TITLES[cl['source']][0]}.{multi}{extra} Null where `{name}` is "
                        "null."))
    return out


# The API keys each database may return: its columns plus the coordinates.
def api_keys(db: dict) -> set[str]:
    return {c[0] for c in db["columns"]} | {"latitude", "longitude"}
