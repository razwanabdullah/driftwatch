# Helper: find the model grid square that really sits on each river.
# GloFAS works on a grid of squares about 5 km wide. If our point lands
# in a square next to the river, the model shows almost no water.
# So we test every square nearby and keep the one with the most flow.

import requests

POINTS = {
    "Jamuna at Bahadurabad":    (25.18, 89.67),
    "Padma at Hardinge Bridge": (24.07, 89.03),
    "Meghna at Bhairab Bazar":  (24.05, 90.98),
}
STEP, REACH = 0.05, 4    # look 4 squares (about 20 km) in every direction

for name, (lat0, lon0) in POINTS.items():
    lats, lons = [], []
    for i in range(-REACH, REACH + 1):
        for j in range(-REACH, REACH + 1):
            lats.append(round(lat0 + i * STEP, 3))
            lons.append(round(lon0 + j * STEP, 3))
    params = {
        "latitude": ",".join(map(str, lats)),
        "longitude": ",".join(map(str, lons)),
        "daily": "river_discharge",
        "start_date": "2020-01-01",
        "end_date": "2020-12-31",
    }
    reply = requests.get("https://flood-api.open-meteo.com/v1/flood", params=params).json()
    if isinstance(reply, dict):
        reply = [reply]
    best = None
    for lat, lon, r in zip(lats, lons, reply):
        values = [v for v in r["daily"]["river_discharge"] if v is not None]
        mean = sum(values) / len(values) if values else 0
        if best is None or mean > best[0]:
            best = (mean, lat, lon)
    print(f"{name}: best square ({best[1]}, {best[2]}), 2020 average {best[0]:,.0f} m3/s")
