# DriftWatch progress

Live river anomaly and drift detector for Bangladesh rivers (Jamuna first; Padma and Meghna later; NZ rivers later still).

## Done (Saturday 19 Dec 2026)

**Setup**
- Python 3.14.3, VS Code and Git 2.56 installed; project folder `C:\Users\Acer\driftwatch`
- Virtual environment `.venv` (turn it on each time with `.venv\Scripts\Activate.ps1`)
- Libraries: requests, pandas, matplotlib

**Step 1: Fetch and plot one river**
- `fetch_river.py` downloads daily river discharge for the Jamuna at Bahadurabad (25.18 N, 89.67 E) from the Open-Meteo Flood API (GloFAS model)
- Chart saved as `jamuna_discharge.png`

**Step 2: Spot unusual days**
- GloFAS data at this point starts on 1 Jan 1997, giving 30 years (1997-2026, 10,926 days, no gaps)
- "Normal" = the 95th percentile of flow for each month (Jan 4,518 m³/s, the lowest; Jul 79,900 m³/s, the highest)
- 545 days flagged as unusual (5% by design), shown as red dots on the chart
- The biggest peaks match real flood years: 1998, 2004, 2007, 2017, 2019, 2020, 2022, 2024
- Lesson: "unusual" is not the same as "dangerous". Some flags are dry-season bumps (false alarms for flood warning).

**Step 3: Scorecard (19 Dec, night)**
- Grouped neighbouring red days into events: 545 days became 133 events (about 4 a year)
- Answer key: 8 real flood years at Bahadurabad (see `flood_truth_sources.md`)

| Rule | Floods caught (recall) | False alarm years | Precision |
|---|---|---|---|
| A: unusual for the month | 8 of 8 (100%) | 21 | 8 of 29 (28%) |
| B: unusual AND above danger level (63,400 m³/s) | 7 of 8 (88%) | 15 | 7 of 22 (32%) |

- Rule B missed 2016, the year research says GloFAS under-estimates
- Lesson: the recall vs precision trade-off. Fewer false alarms usually means missing some real events.
- Many false alarms remain because GloFAS model flow does not match the real gauge exactly (some years over, some under)

**Things learned**
- Terminal basics, virtual environments, pip, reading a traceback bottom-up
- Real data has gaps: check them (`isna().sum()`) before trusting results
- Seasonal baselines: what is unusual depends on the time of year

## How to run
```
cd ~\driftwatch
.venv\Scripts\Activate.ps1
python fetch_river.py | Tee-Object results.txt
```

## Next steps
3. ~~Scorecard~~ DONE
4. Save to GitHub (first commit)
5. Go live: stream data one day at a time with the River library
6. Drift detection: notice when "normal" itself changes
7. Add Padma, Meghna and NASA rainfall
8. Dashboard (live demo)
9. README and short product write-up
