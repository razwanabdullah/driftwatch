# DriftWatch step 6: DRIFT detection.
# Step 5 asked "is TODAY unusual?".
# This asks a bigger question: "has NORMAL itself changed?"
# Example: if monsoons slowly get bigger, the river's "normal" drifts upward.

import requests
from river import drift, stats

# 1. Same 30 years of Jamuna data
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

# 2. Remove the seasons first.
#    July is ALWAYS higher than January, and that's not drift.
#    So we compare each day with the running average for its month:
#    ratio 1.0 = a normal day for that month, 1.3 = 30% wetter than usual.
monthly_mean = {month: stats.Mean() for month in range(1, 13)}

# 3. ADWIN = "ADaptive WINdowing", a drift detector from Waikato's MOA team.
#    It keeps a window of recent ratios and raises a flag when the
#    recent part of the window has a clearly different average from the older part.
detector = drift.ADWIN(delta=0.002)   # smaller delta = needs stronger evidence
recent = stats.Mean()                  # average ratio since the last drift
drifts = []

# Version 2: feed ADWIN one number per MONTH, not per day.
# Rivers have "memory": a wet day is usually followed by another wet day,
# so 30 daily numbers are not 30 independent clues. ADWIN assumes they are,
# and on daily data it raised 27 alarms. Monthly averages fix that.
this_month = None
month_ratios = stats.Mean()

for date, flow in zip(dates, flows):
    month = int(date[5:7])
    if this_month is not None and date[0:7] != this_month and month_ratios.n > 0:
        avg = month_ratios.get()                    # one clue per month
        detector.update(avg)
        recent.update(avg)
        if detector.drift_detected:
            drifts.append((this_month, recent.get()))
            recent = stats.Mean()                   # start a fresh average
        month_ratios = stats.Mean()
    this_month = date[0:7]
    if monthly_mean[month].n >= 28:                 # warm-up, like step 5
        month_ratios.update(flow / monthly_mean[month].get())
    monthly_mean[month].update(flow)                # learn after deciding

# 4. Report
print("Drift points found:", len(drifts))
for date, avg in drifts:
    print(f"  {date}: the period before this averaged {avg:.2f} x normal")

# 5. Context: the biggest flow in each year (are peaks growing?)
peaks = {}
for date, flow in zip(dates, flows):
    year = int(date[0:4])
    peaks[year] = max(peaks.get(year, 0), flow)
first10 = sum(peaks[y] for y in range(1997, 2007)) / 10
last10 = sum(peaks[y] for y in range(2016, 2026)) / 10
print(f"Average yearly peak 1997-2006: {first10:,.0f} m3/s")
print(f"Average yearly peak 2016-2025: {last10:,.0f} m3/s")
print(f"Change: {100 * (last10 - first10) / first10:+.0f}%")
