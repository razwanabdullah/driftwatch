# DriftWatch

> **Rain falls in Bihar. Six days later, the Padma rises in Bangladesh.**

**DriftWatch** is a machine learning flood detector for Bangladesh's three great rivers: the Jamuna, the Padma and the Meghna. It reads 30 years of river flow one day at a time, **never seeing tomorrow**, and still caught all 8 major Jamuna floods since 1997.

The Jamuna rises every monsoon, so high water alone means nothing. The hard part is telling *normal-high* from *dangerous-high* today, without knowing what comes next. DriftWatch does that with stream learning ([River](https://riverml.xyz)), checks whether "normal" itself is drifting (ADWIN), measures how many days of warning upstream rain gives, and publishes a daily status page with a 30-day forecast.

**[Live dashboard](https://razwanabdullah.github.io/projects/driftwatch-dashboard/)** · **[Project write-up](https://razwanabdullah.github.io/projects/driftwatch/)**

![Jamuna dashboard chart: last year of flow, the 30-day forecast, the monthly "unusual" line and the danger level](docs/dashboard_jamuna.png)

## Results at a glance

Scored against the 8 years when the Jamuna at Bahadurabad went above its official danger level (1998, 2007, 2016, 2017, 2019, 2020, 2022, 2024; sources in [`flood_truth_sources.md`](flood_truth_sources.md)):

| Detector | Floods caught | False-alarm years | Alert years that were real |
|---|---|---|---|
| A: unusual for the month (top 5%) | 8 of 8 | 21 | 28% |
| B: A + above danger level, built from all 30 years at once | 7 of 8 | 15 | 32% |
| **C: B, but live: learns one day at a time ([River](https://riverml.xyz))** | **8 of 8** | **13** | **38%** |

- **The live detector beat the batch one.** The batch rulebook used later big floods (2017-2024) to set its bar, which hid 2016. Learning only from the past avoided that leakage. (Only 8 floods, so this is a hint, not proof.)
- **Drift:** River's ADWIN detector on daily data raised 27 false alarms because river data has memory (consecutive days are not independent). Feeding it monthly averages gave **0 drift points**, and yearly peaks rose only +4% between 1997-2006 and 2016-2025. "Normal" at Bahadurabad has been stable.
- **Rain lead time:** the Padma rises about **6 days** after heavy rain at Patna (Bihar). The Jamuna and Meghna follow their nearby rain spots by 1-2 days.
- **Three rivers:** all three alerted together in 2003, 2010, 2017 and 2024.

## How it works

| Step | File | What it does |
|---|---|---|
| 1-3 | `fetch_river.py` | Fetch 30 years of Jamuna flow, monthly 95th-percentile baseline, danger level, events, scorecard, chart |
| 5 | `stream_river.py` | Live detector: decide first using past days only, then learn (`river.stats.Quantile`) |
| 6 | `drift_river.py` | Remove seasons, then `river.drift.ADWIN` on monthly averages |
| 7 | `multi_river.py`, `find_river_cell.py` | Same detector on three rivers; find the model grid square that sits on each channel |
| 7 | `rain_river.py` | Upstream rain vs river flow, shifted 0-30 days, to find lead time |
| 8 | `build_dashboard.py` | Daily status page with a 30-day forecast: `dashboard/index.html` |

Status on the dashboard always pairs a colour with an icon and a word: ✓ Normal, ▲ Unusual (above the top 5% for the month), ■ Flood watch (above the danger level).

## Run it

```
python -m venv .venv
.venv\Scripts\Activate.ps1        # Windows PowerShell (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python stream_river.py             # live detector + scorecard
python build_dashboard.py          # writes dashboard/index.html
```

Tech: Python 3.14, pandas, matplotlib, River 0.27, the Open-Meteo Flood API (GloFAS v4) and Open-Meteo's ERA5 weather archive. No API keys needed.

## Honest limits

- Flows come from the **GloFAS computer model**, not river gauges, and it under-estimates some floods (2012, 2016, 2017).
- Only the Jamuna has an official danger level here. For the Padma and Meghna the danger level is estimated (median yearly peak, roughly a 2-year flood); on the Jamuna that estimate catches 6 of 8 floods versus 8 of 8 with the official level.
- The Padma and Meghna points are model squares *near* the gauges, chosen as the squares with the most flow.
- One rain point is not a whole river basin, and ERA5 smooths local rain (its Cherrapunji total is far below the real gauge).
- **This is a learning project, not an official warning.** For real warnings, follow Bangladesh's Flood Forecasting and Warning Centre (FFWC).

## Data sources and credits

| Data | Provider | Licence |
|---|---|---|
| Daily river flow, 1997 to today, plus 30-day forecast (GloFAS v4) | [Open-Meteo Flood API](https://open-meteo.com/en/docs/flood-api), data from the [Copernicus Emergency Management Service](https://global-flood.emergency.copernicus.eu/) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| Daily rainfall (ERA5 reanalysis) | [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api), data from the [Copernicus Climate Change Service](https://climate.copernicus.eu/) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| Danger level and flood years at Bahadurabad | FFWC gauge records as reported in published studies and news; every source is listed in [`flood_truth_sources.md`](flood_truth_sources.md) | cited, not redistributed |

Required notices: [Weather and flood data by Open-Meteo.com](https://open-meteo.com/). Contains modified Copernicus Emergency Management Service information 2026. Contains modified Copernicus Climate Change Service information 2026. The changes: daily values were grouped into months, compared with rolling thresholds and turned into alerts and charts. Neither the European Commission nor ECMWF is responsible for any use of this information.

## References

- Montiel, J., Halford, M., Mastelini, S. M., et al. (2021). River: machine learning for streaming data in Python. *Journal of Machine Learning Research*, 22(110), 1-8.
- Bifet, A., & Gavaldà, R. (2007). Learning from time-changing data with adaptive windowing (ADWIN). *Proceedings of the 2007 SIAM International Conference on Data Mining*, 443-448.
- Harrigan, S., Zsoter, E., Alfieri, L., et al. (2020). GloFAS-ERA5 operational global river discharge reanalysis 1979-present. *Earth System Science Data*, 12, 2043-2060.
- Hersbach, H., Bell, B., Berrisford, P., et al. (2020). The ERA5 global reanalysis. *Quarterly Journal of the Royal Meteorological Society*, 146, 1999-2049.
- Zippenfenig, P. (2023). Open-Meteo.com Weather API. Zenodo. https://doi.org/10.5281/zenodo.7970649

## How to cite

If you use DriftWatch, please cite it using the details in [`CITATION.cff`](CITATION.cff) (GitHub shows a "Cite this repository" button).

## Licence

Code: [MIT](LICENSE). The data keeps its own licence (CC BY 4.0, above).

## What I learned

- Most of ML is data work: missing years, wrong grid squares and rate limits all showed up before any model did.
- Recall vs precision is a product decision: tightening the rule cut false alarms but missed a flood.
- Letting a model see the future (leakage) quietly changes results; stream learning keeps evaluation honest.
- Textbook detectors carry assumptions (ADWIN assumes independent data); checking them turned 27 false alarms into 0.
- Always test on data with a known answer first, and always ask "does this number make sense?"

More detail: [`PROGRESS.md`](PROGRESS.md) (build log) and [`docs/product_note.md`](docs/product_note.md) (product write-up).
