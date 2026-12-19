# DriftWatch step 7b: does rain upstream warn us early?
# Most of the water in Bangladesh's rivers falls as rain far upstream
# (Assam for the Jamuna, Bihar for the Padma, Meghalaya for the Meghna).
# Question: how many days after heavy rain upstream does the river rise?
# That gap is "lead time": extra warning days for people downstream.

import time
import requests
import pandas as pd

RIVERS = {
    # river point (from multi_river.py)      upstream rain point
    "Jamuna": ((25.18, 89.67), (26.14, 91.74)),   # Guwahati, Assam
    "Padma":  ((23.92, 89.23), (25.60, 85.10)),   # Patna, Bihar
    "Meghna": ((23.90, 90.83), (25.27, 91.73)),   # Cherrapunji, Meghalaya
}
START, END = "1997-01-01", "2025-12-31"


def get(url, params, field):
    """Ask a data service, waiting and retrying if it says slow down."""
    for attempt in range(3):
        data = requests.get(url, params=params).json()
        if "daily" in data:
            return pd.Series(data["daily"][field],
                             index=pd.to_datetime(data["daily"]["time"]), dtype=float)
        print("  Data service said:", data.get("reason", data), "- waiting 60 s")
        time.sleep(60)
    raise SystemExit("No data after 3 tries. Try again in a few minutes.")


def remove_seasons(s):
    """Subtract the usual value for that day of the year, so July being
    wetter than January doesn't fool us. What's left = surprise."""
    return s - s.groupby(s.index.day_of_year).transform("mean")


for name, ((rlat, rlon), (plat, plon)) in RIVERS.items():
    flow = get("https://flood-api.open-meteo.com/v1/flood",
               {"latitude": rlat, "longitude": rlon, "daily": "river_discharge",
                "start_date": START, "end_date": END}, "river_discharge")
    rain = get("https://archive-api.open-meteo.com/v1/archive",
               {"latitude": plat, "longitude": plon, "daily": "precipitation_sum",
                "start_date": START, "end_date": END}, "precipitation_sum")

    rain7 = rain.rolling(7).sum()             # rain over the last 7 days
    flow_surprise = remove_seasons(flow)
    rain_surprise = remove_seasons(rain7)

    # Shift the rain forward 0..30 days and see when it matches the river best
    scores = {lag: flow_surprise.corr(rain_surprise.shift(lag)) for lag in range(0, 31)}
    best = max(scores, key=scores.get)

    print(name)
    print(f"  typical yearly rain upstream: {rain.groupby(rain.index.year).sum().median():,.0f} mm")
    print(f"  best match: river follows upstream rain by {best} days "
          f"(match score {scores[best]:.2f}, same-day score {scores[0]:.2f})")
