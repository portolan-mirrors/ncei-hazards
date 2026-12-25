# Grade pass 2: A

Local tree `~/ncei-hazards/catalog` at d86d372 with the sync tooling, graded as a registry submission on 2026-12-25, after the pass-1 fixes and with the data published. Six areas reach A and two sit at B on minor findings, which raises the lowest grade one step to A. All A requirements are met. A+ is withheld because no quantified accuracy is stated (`candid`). rashid shows 0 errors and 0 warnings.

| Area | Grade | Main reason |
|---|---|---|
| Machine contract | A | rashid clean; every column described; coded columns decoded with cited NCEI lists |
| Honesty | B | 19 of 19 claim checks hold; one paraphrase widens NCEI's GVP pointer (F2) |
| Documentation | A | Complete READMEs and AGENTS.md at every level, now with uses and misuses |
| Access | A | 15 of 15 SQL blocks run on published URLs, including joins across collections |
| Visuals | A | All four thumbnails pass the visual gate; 15 data-driven styles |
| Organization | A | Four single-database collections |
| Maintenance | B | The bare API-root link returns 404 (F1) |
| Concision | A | Licence and pipeline stated once; no near-duplicate docs |

## A+ requirements not met

- `candid`: there is no quantified accuracy, for example of epicentres before the instrumental era.

## Findings

1. **F1, maintenance, minor, broken.** The root README links `https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1`, which returns 404. Fix: link the HazEL page instead.
2. **F2, honesty, minor, weak.** The volcano README says "NCEI points to the Smithsonian Global Volcanism Program for all eruptions". NCEI scopes this to volcanoes active in the last 10,000 years. Fix: quote NCEI's wording.

## Not checked

Nothing was left unverified. The local facts.json is a working file and is not kept in git.
