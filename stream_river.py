# DriftWatch step 5: a LIVE detector.
# It reads the river one day at a time, like a real warning system.
# Each day it first decides "is today unusual?" using ONLY past days,
# and only then learns from today.

import requests
from river import stats

# 1. Get the same 30 years of Jamuna data as before
url = "https://flood-api.open-meteo.com/v1/flood"
params = {
    "latitude": 25.18,
    "longitude": 89.67,
    "daily": "river_discharge",
    "start_date": "1997-01-01",
    "end_date": "2026-11-30",
}
data = requests.get(url, params=params).json()
dates = data["daily"]["time"]
flows = data["daily"]["river_discharge"]

# 2. One "running 95th percentile" per month (12 little learners)
monthly_p95 = {month: stats.Quantile(0.95) for month in range(1, 13)}
days_seen = {month: 0 for month in range(1, 13)}

DANGER_LEVEL = 63400   # m3/s at Bahadurabad (from flood_truth_sources.md)
WARM_UP = 28           # need about one month of history before judging

alert_years = set()
yesterday_unusual = False
unusual_days = 0
events = 0

# 3. The live loop: one day at a time
for date, flow in zip(dates, flows):
    month = int(date[5:7])
    year = int(date[0:4])

    # Decide FIRST, using only what we learned from earlier days
    if days_seen[month] >= WARM_UP:
        limit = monthly_p95[month].get()
        unusual = flow > limit and flow > DANGER_LEVEL
    else:
        unusual = False   # still warming up, too early to judge

    if unusual:
        unusual_days += 1
        if not yesterday_unusual:   # start of a new event
            events += 1
            alert_years.add(year)
    yesterday_unusual = unusual

    # THEN learn from today
    monthly_p95[month].update(flow)
    days_seen[month] += 1

# 4. Same scorecard as step 3
flood_years = [1998, 2007, 2016, 2017, 2019, 2020, 2022, 2024]
caught = [y for y in flood_years if y in alert_years]
false_alarms = sorted(y for y in alert_years if y not in flood_years)

print("LIVE detector (learns as it goes)")
print(unusual_days, "unusual days,", events, "separate events")
print("Caught", len(caught), "of", len(flood_years), "floods:", caught)
print("False alarm years:", len(false_alarms), false_alarms)
