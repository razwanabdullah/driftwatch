import requests
import pandas as pd
import matplotlib.pyplot as plt

url = "https://flood-api.open-meteo.com/v1/flood"

params = {
    "latitude": 25.18,
    "longitude": 89.67,
    "daily": "river_discharge",
    "start_date": "1997-01-01",
    "end_date": "2026-11-30",
}

response = requests.get(url, params=params)
data = response.json()

print(data["daily"]["time"][:5])
print(data["daily"]["river_discharge"][:5])
print(len(data["daily"]["time"]), "days")

# Putting the data into a table: one row per day, two columns
df = pd.DataFrame({
    "date": pd.to_datetime(data["daily"]["time"]),
    "discharge": data["daily"]["river_discharge"],
})

# Normal range: the 95th percentile of flow for each month
df["month"] = df["date"].dt.month
threshold = df.groupby("month")["discharge"].quantile(0.95)
print(threshold.round())
# Flag days above their month's threshold
df["unusual"] = (df["discharge"] > df["month"].map(threshold)) & (df["discharge"] > 63400)
print(df["unusual"].sum(), "unusual days")
# Group neighbouring unusual days into events
df["new_event"] = df["unusual"] & ~df["unusual"].shift(1, fill_value=False)
print(df["new_event"].sum(), "separate events")
# Answer key: years the Jamuna at Bahadurabad went above danger level
flood_years = [1998, 2007, 2016, 2017, 2019, 2020, 2022, 2024]
# Scorecard
df["year"] = df["date"].dt.year
alert_years = set(df[df["new_event"]]["year"])
caught = [y for y in flood_years if y in alert_years]
false_alarms = sorted(y for y in alert_years if y not in flood_years)
print("Caught", len(caught), "of", len(flood_years), "floods:", caught)
print("False alarm years:", len(false_alarms), false_alarms)
# Checking for missing data
print(df["discharge"].isna().sum(), "days with no data")
print("First real value:", df.dropna().iloc[0]["date"])

# Drawing a line chart of flow over time
ax = df.plot(x="date", y="discharge", figsize=(12, 5), legend=False,
        title="Jamuna at Bahadurabad: daily river discharge (GloFAS model)")
flagged = df[df["unusual"]]
ax.plot(flagged["date"], flagged["discharge"], "o", color="red", markersize=3)
plt.ylabel("Discharge (m³/s)")
plt.xlabel("")
plt.tight_layout()
plt.savefig("jamuna_discharge.png")
# plt.show()  # turned off: the chart is saved to jamuna_discharge.png instead
