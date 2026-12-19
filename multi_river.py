# DriftWatch step 7: three rivers at once.
# The same live detector from step 5, run on the Jamuna, Padma and Meghna.

import time
import requests
from river import stats

RIVERS = {
    "Jamuna at Bahadurabad":   (25.18, 89.67),
    "Padma near Hardinge Bridge": (23.92, 89.23),  # model square on the channel (find_river_cell.py)
    "Meghna near Bhairab Bazar":  (23.90, 90.83),  # model square on the channel (find_river_cell.py)
}

url = "https://flood-api.open-meteo.com/v1/flood"


def run_live_detector(lat, lon):
    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": "river_discharge",
        "start_date": "1997-01-01",
        "end_date": "2026-11-30",
    }
    # Ask the data service, and if it says "slow down", wait and try again
    for attempt in range(3):
        data = requests.get(url, params=params).json()
        if "daily" in data:
            break
        print("  Data service said:", data.get("reason", data))
        print("  Waiting 60 seconds, then trying again...")
        time.sleep(60)
    else:
        raise SystemExit("Still no data after 3 tries. Try again in a few minutes.")
    dates = data["daily"]["time"]
    flows = data["daily"]["river_discharge"]

    monthly_p95 = {m: stats.Quantile(0.95) for m in range(1, 13)}
    days_seen = {m: 0 for m in range(1, 13)}

    # "Danger level" we can compute for ANY river, live:
    # the middle (median) of the yearly peaks seen so far.
    # That is roughly a "2-year flood", the same idea as the
    # Jamuna's official danger level in flood_truth_sources.md.
    past_peaks = stats.Quantile(0.5)
    years_done = 0
    this_year, this_year_peak = None, 0

    alert_years, events, yesterday = set(), 0, False
    for date, flow in zip(dates, flows):
        if flow is None:
            continue
        month, year = int(date[5:7]), int(date[0:4])

        if this_year is not None and year != this_year:
            past_peaks.update(this_year_peak)   # a year finished: learn its peak
            years_done += 1
            this_year_peak = 0
        this_year = year

        ready = days_seen[month] >= 28 and years_done >= 1
        unusual = ready and flow > monthly_p95[month].get() and flow > past_peaks.get()
        if unusual and not yesterday:
            events += 1
            alert_years.add(year)
        yesterday = unusual

        monthly_p95[month].update(flow)
        days_seen[month] += 1
        this_year_peak = max(this_year_peak, flow)

    typical = sorted(f for f in flows if f is not None)[len(flows) // 2]
    return typical, events, sorted(alert_years)


for name, (lat, lon) in RIVERS.items():
    typical, events, years = run_live_detector(lat, lon)
    print(name)
    print(f"  typical daily flow: {typical:,.0f} m3/s")
    print(f"  {events} events in {len(years)} years: {years}")
