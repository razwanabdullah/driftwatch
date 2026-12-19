# DriftWatch: product note

## Problem
Floods on the Jamuna, Padma and Meghna affect millions of people in Bangladesh most years. A useful warning has to answer two questions early: *is this river doing something unusual for the time of year?* and *is it dangerous?* It also has to stay trustworthy over time, because a system that cries wolf gets ignored.

## Users
- **People and local officials in flood-prone districts**, who need a simple status (Normal / Unusual / Flood watch) and days of warning.
- **Analysts and NGOs planning anticipatory action**, who need to know how reliable the alerts are before acting on them.

## What was built
A daily status page for three rivers with a 30-day forecast, backed by a live detector that learns one day at a time, a drift check, and a measure of rain lead time.

## Key decisions
| Decision | Why | Trade-off |
|---|---|---|
| Seasonal baseline (each month's top 5%) | 40,000 m³/s is normal in July but extreme in February | Flags harmless dry-season bumps on its own |
| Add the danger level | "Unusual" is not the same as "dangerous" | Missed 2016 in the batch version |
| Learn live, one day at a time | A real system can't see the future; avoids leakage | Needs a warm-up period |
| Feed drift detector monthly averages | River data has memory; daily input gave 27 false alarms | Slower to notice a real change |
| Estimated danger level for Padma/Meghna | No official level in the data | Weaker than official (6 of 8 vs 8 of 8 on Jamuna) |
| Status = colour + icon + word | Readable for colour-blind users and in print | None |

## Metrics
- **Recall (floods caught):** 8 of 8 on the Jamuna with the live detector.
- **Precision (alert years that were real):** 38% (13 false-alarm years in 30).
- **Lead time:** about 6 days on the Padma from upstream rain in Bihar.
A missed flood costs far more than a false alarm, so recall comes first; precision is the number to improve next.

## What's next
1. Use real gauge readings (FFWC) instead of model flows, and official danger levels for every station.
2. Use rain over whole upstream basins (e.g. NASA GPM IMERG) to lengthen lead time.
3. Alert at district level when two or three rivers rise together.
4. Run the dashboard automatically every day and add New Zealand rivers.
