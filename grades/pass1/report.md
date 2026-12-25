# Grade pass 1: B

Local tree `~/ncei-hazards/catalog` with the sync tooling, graded as a registry submission on 2026-12-25. Four areas reach A and four sit at B because of minor findings; the overall grade needs A in five of the seven areas other than the lowest, so it stays at B. rashid shows 0 errors and 0 warnings (`/rashid` in the local facts.json, a working file not kept in git).

| Area | Grade | Main reason |
|---|---|---|
| Machine contract | A | rashid clean; every column described; coded columns decoded with cited NCEI code lists |
| Honesty | B | 19 of 19 claim checks hold and claims are sourced; one hand-written query result (F1) |
| Documentation | A | READMEs and AGENTS.md complete at every level |
| Access | A | 15 of 15 SQL blocks run on published URLs, including joins across three collections |
| Visuals | B | Runups thumbnail's palest class unreadable at card size (F2) |
| Organization | A | Four single-database collections, clear ids and titles |
| Maintenance | B | One 404 link: the repository is not pushed yet (F3) |
| Concision | B | Licence and provenance paragraphs copied into all four READMEs (F4) |

## A and A+ requirements not met

The A requirements (git, ci, logo, registry waived) are all met, but the grade is B, so they are not applied. A+: `candid` is not met (no suggested real uses, no quantified accuracy) and `experience` is not met (F2).

## Findings

1. **F1, honesty, minor, drift-prone.** catalog/AGENTS.md: "The 1958 Lituya Bay landslide tsunami in Alaska tops this list." Fix: drop the sentence or back it with a claim check.
2. **F2, visuals, minor.** The `#ffffcc` lowest class of the runups water-height style vanishes over the light basemap. Fix: start the ramp at a mid-tone and re-render.
3. **F3, maintenance, minor, broken.** The root README's sync.yml link returns 404 (`/links/broken/0` in the local facts.json). Fix: push main.
4. **F4, concision, minor, duplicated.** The NOAA licence quote and the pipeline paragraph repeat verbatim in each collection README. Fix: state them once at the root.

## Not checked

Nothing was left unverified. The data assets were graded through symlinks to the built files, which match the uploaded objects byte for byte (`file:size` equals the object size served by data.source.coop).
