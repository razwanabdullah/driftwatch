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

**Step 5: Live detector with River (19 Dec, 11:55 PM)**
- New file `stream_river.py`: reads one day at a time, decides using only past days, then learns (River `stats.Quantile(0.95)`, one per month, plus the 63,400 m³/s danger level).
- Result: 144 unusual days, 44 events, **caught 8 of 8 floods**, 13 false-alarm years (8 of 21 alert years real = 38%).
- Better than the step 3 batch rule (7/8, 15 false alarms). Likely reason: the batch rulebook used later big floods (2017-2024) to set a higher bar, which hid 2016. Only 8 floods, so treat this as a hint, not proof.
- Run: `python stream_river.py | Tee-Object results_stream.txt`

**Step 6: Drift detection (19 Dec, midnight)**
- New file `drift_river.py`: removes seasons (each day vs its month's running average), then River's ADWIN drift detector watches for a lasting change in "normal".
- Version 1 fed ADWIN daily values: 27 false drift alarms. Cause: river data has memory (autocorrelation), but ADWIN assumes independent values.
- Version 2 feeds one average per month: **0 drift points** on the real Jamuna data. Tested first on made-up data (no change = 0 alarms; planted +60% jump = 1 alarm).
- Cross-check: average yearly peak 79,697 m³/s (1997-2006) vs 83,225 m³/s (2016-2025), only +4%. So the Jamuna's "normal" has been fairly stable over 30 years at this point, and the step 5 detector does not need resetting.
- Run: `python drift_river.py | Tee-Object results_drift.txt`

**Step 7a: Three rivers (20 Dec, 12:05 AM)**
- New file `multi_river.py`: the step 5 live detector as a reusable function, run on three rivers. Danger level for any river = median of the yearly peaks seen so far (about a "2-year flood"). Retries if the data service says "slow down".
- First run: Padma 0 m³/s and Meghna 2 m³/s, so the points were next to the river in the model grid. `find_river_cell.py` searched nearby squares; Padma moved to (23.92, 89.23) and Meghna to (23.90, 90.83). Jamuna point kept as is.
- Results: Jamuna 18 events in 12 years; Padma (typical 4,092 m³/s) 24 events in 15 years; Meghna (typical 3,310 m³/s) 20 events in 9 years.
- All three alerted together in 2003, 2010, 2017 and 2024.
- Note: with the self-computed danger level, Jamuna catches 6 of 8 known floods (misses 1998, 2007). The official 63,400 m³/s level in `stream_river.py` caught 8 of 8, so official levels beat the rough rule when we have them.
- Still to do in step 7: rainfall.

**Step 7b: Rainfall lead time (20 Dec, 12:10 AM)**
- New file `rain_river.py`: upstream 7-day rain (Open-Meteo archive, ERA5) vs river flow, seasons removed, shifted 0-30 days to find the best match.
- Padma: river follows Patna (Bihar) rain by **6 days** (score 0.41 vs 0.22 same day), so real extra warning time.
- Jamuna: 1 day after Guwahati (Assam) rain (0.42). Meghna: 2 days after Cherrapunji (0.46). Short lead times, because those rain spots are close.
- Honest limits: one rain point is not a whole river basin; scores around 0.4 mean rain explains part of the river's surprises, not all. ERA5 averages ~25 km squares, so its Cherrapunji rain (4,697 mm/yr) is far below the real gauge.
- Tested first on made-up data with a planted 9-day lag: found 9.
