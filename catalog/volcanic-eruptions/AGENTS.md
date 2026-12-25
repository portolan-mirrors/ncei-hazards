# AGENTS.md: significant volcanic eruptions

File: `https://data.source.coop/portolan-mirrors/ncei-hazards/volcanic-eruptions/volcanic-eruptions.parquet`.
One row per significant volcanic event in the NCEI/WDS Global Significant
Volcanic Eruptions Database ([doi:10.7289/V5JW8BSH](https://doi.org/10.7289/V5JW8BSH)).
Every claim below is quoted from NCEI or measured, with the query that would
contradict it.

## Events, not volcanoes

A row is an event at a volcano; a volcano with several deadly eruptions has
several rows. `volcanoLocationId` groups them, and each id always carries one
name and one Smithsonian Global Volcanism Program (GVP) number
(`volcanoLocationNewNum`), the key to join GVP's own Volcanoes of the World data,
which is not mirrored here.
<!-- SELECT volcanoLocationId FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/volcanic-eruptions/volcanic-eruptions.parquet') GROUP BY 1 HAVING count(DISTINCT name) > 1 OR count(DISTINCT volcanoLocationNewNum) > 1 -->

The point is the volcano's location, not where the deaths happened. The volcano
columns (`elevation`, `morphology`, `status`, `timeErupt`) describe the volcano
(NCEI's help cites GVP for the type, status and last eruption), so they repeat on
every event of one volcano.

```sql
SELECT name, country, count(*) AS events, sum(deathsTotal) AS counted_deaths,
       max(vei) AS max_vei
FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/volcanic-eruptions/volcanic-eruptions.parquet')
GROUP BY ALL
ORDER BY events DESC
LIMIT 10;
```

## VEI and agents

`vei` is the Volcanic Explosivity Index (Newhall and Self 1982). NCEI: "Historic
eruptions that were definitely explosive, but carry no other descriptive
information are assigned a default VEI of 2", so VEI 2 is over-represented.
`agent` lists the causes of death as comma-separated codes (for example `P,T`,
pyroclastic flows and tephra) and `agentLabel` decodes each; split it to count by
agent:

```sql
SELECT trim(a) AS agent, count(*) AS events
FROM (SELECT unnest(string_split(agent, ',')) AS a
      FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/volcanic-eruptions/volcanic-eruptions.parquet')
      WHERE agent IS NOT NULL)
GROUP BY ALL
ORDER BY events DESC;
```

The agent `?` occurs but NCEI's list does not define it; its label says
"Undocumented code ?".

## Quirks

- `eruption` is false for significant volcanic events that were not eruptions
  (NCEI: "Significant volcanic event (death, damage, etc.) not characterized by an
  eruption"); filter `WHERE eruption` to count eruptions.
- `publish` is false on every row, though the API serves every row; NCEI does not
  document the flag, so do not filter on it. `significant` is true on every row.
  <!-- SELECT id, publish, significant FROM read_parquet('https://data.source.coop/portolan-mirrors/ncei-hazards/volcanic-eruptions/volcanic-eruptions.parquet') WHERE publish IS DISTINCT FROM false OR significant IS DISTINCT FROM true -->
- A negative `elevation` is a submarine volcano.
- The table has no houses-damaged columns, unlike the other three.
- Dates: the earliest events are thousands of years BC with only a year; `month`
  and `day`, where given, mark the peak of activity.
