# DriftWatch step 8: the dashboard.
# Run this once a day. It fetches the latest data and the model's
# 30-day forecast, works out each river's status, and writes one web page:
# dashboard/index.html  (open it in any browser).

import base64
import datetime as dt
import io
import time

import matplotlib
matplotlib.use("Agg")                      # draw charts without opening windows
import matplotlib.pyplot as plt
import pandas as pd
import requests

RIVERS = {
    # name: (latitude, longitude, official danger level in m3/s or None)
    "Jamuna at Bahadurabad":      (25.18, 89.67, 63400),
    "Padma near Hardinge Bridge": (23.92, 89.23, None),
    "Meghna near Bhairab Bazar":  (23.90, 90.83, None),
}
URL = "https://flood-api.open-meteo.com/v1/flood"

# Colours (from a colour-blind-checked palette). Status colours always
# come with an icon and a word, never colour alone.
BLUE, GREY, INK, INK2 = "#257de0", "#8c8c8c", "#191919", "#666666"
STATUS = {
    "Normal":      ("#0aac23", "✓"),
    "Unusual":     ("#fbb315", "▲"),
    "Flood watch": ("#dc3c3d", "■"),
}


def fetch(params):
    for attempt in range(3):
        data = requests.get(URL, params=params).json()
        if "daily" in data:
            return pd.Series(data["daily"]["river_discharge"],
                             index=pd.to_datetime(data["daily"]["time"]), dtype=float).dropna()
        print("  Data service said:", data.get("reason", data), "- waiting 60 s")
        time.sleep(60)
    raise SystemExit("No data after 3 tries. Try again in a few minutes.")


def chart(history, forecast, danger, p95_by_month):
    """One river: the last year (solid) and the forecast (dashed)."""
    fig, ax = plt.subplots(figsize=(9, 3.2), dpi=130)
    recent = history[history.index >= history.index[-1] - pd.Timedelta(days=365)]
    ax.plot(recent.index, recent.values, color=BLUE, linewidth=2)
    ax.plot(forecast.index, forecast.values, color=BLUE, linewidth=2, linestyle=(0, (4, 3)))

    # Reference lines, labelled directly instead of a legend
    span = pd.concat([recent, forecast])
    p95 = span.index.month.map(p95_by_month)
    ax.plot(span.index, p95, color=GREY, linewidth=1)
    ax.set_ylim(0, max(span.max(), danger, max(p95)) * 1.12)
    ax.axhline(danger, color=INK2, linewidth=1, linestyle=(0, (2, 2)))
    end = span.index[-1]
    ax.annotate("danger level", (recent.index[0], danger), xytext=(2, 3),
                textcoords="offset points", va="bottom", fontsize=8, color=INK2)
    ax.annotate("unusual for the month", (end, p95[-1]), xytext=(4, 0),
                textcoords="offset points", va="center", fontsize=8, color=INK2)
    ax.axvline(forecast.index[0], color=GREY, linewidth=1)
    ax.annotate("forecast →", (forecast.index[0], ax.get_ylim()[1]), xytext=(4, -4),
                textcoords="offset points", va="top", fontsize=8, color=INK2)

    ax.set_ylabel("m³/s", fontsize=8, color=INK2)
    ax.tick_params(labelsize=8, colors=INK2, length=0)
    ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
    ax.grid(axis="y", color="#ebebeb", linewidth=0.8)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#d0d0d0")
    ax.set_xlim(recent.index[0], end + pd.Timedelta(days=45))   # room for labels
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode()


today = dt.date.today()
cards = []
for name, (lat, lon, official) in RIVERS.items():
    history = fetch({"latitude": lat, "longitude": lon, "daily": "river_discharge",
                     "start_date": "1997-01-01",
                     "end_date": (today - dt.timedelta(days=1)).isoformat()})
    forecast = fetch({"latitude": lat, "longitude": lon, "daily": "river_discharge",
                      "forecast_days": 30})
    forecast = forecast[forecast.index.date >= today]

    p95_by_month = history.groupby(history.index.month).quantile(0.95)
    danger = official or history.groupby(history.index.year).max().median()

    # Status: look at today plus the next 30 days of forecast
    peak_day = forecast.idxmax()
    peak = forecast.max()
    if peak > danger:
        status = "Flood watch"
    elif peak > p95_by_month[peak_day.month]:
        status = "Unusual"
    else:
        status = "Normal"

    cards.append({
        "name": name, "status": status, "now": forecast.iloc[0], "peak": peak,
        "peak_day": peak_day.strftime("%d %b"), "danger": danger,
        "danger_note": "official" if official else "estimated: median yearly peak",
        "img": chart(history, forecast, danger, p95_by_month),
    })
    print(f"{name}: {status} (now {forecast.iloc[0]:,.0f}, 30-day peak {peak:,.0f} m3/s)")

# Write the web page
rows = ""
html_cards = ""
for c in cards:
    colour, icon = STATUS[c["status"]]
    html_cards += f"""
  <section class="card">
    <div class="head">
      <h2>{c['name']}</h2>
      <span class="pill"><span class="dot" style="background:{colour}">{icon}</span>{c['status']}</span>
    </div>
    <img alt="River flow over the last year and the 30-day forecast for {c['name']}"
         src="data:image/png;base64,{c['img']}">
  </section>"""
    rows += (f"<tr><td>{c['name']}</td><td>{c['status']}</td><td>{c['now']:,.0f}</td>"
             f"<td>{c['peak']:,.0f} ({c['peak_day']})</td>"
             f"<td>{c['danger']:,.0f} <small>({c['danger_note']})</small></td></tr>")

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DriftWatch: Bangladesh river status</title>
<style>
  body {{ font-family: system-ui, sans-serif; color: {INK}; background: #f6f6f6;
         margin: 0; padding: 24px; }}
  main {{ max-width: 980px; margin: auto; }}
  h1 {{ margin: 0 0 4px; font-size: 26px; }}
  .sub {{ color: {INK2}; margin: 0 0 20px; }}
  .card {{ background: #fff; border-radius: 10px; padding: 16px 18px; margin-bottom: 16px; }}
  .head {{ display: flex; justify-content: space-between; align-items: center; }}
  h2 {{ font-size: 17px; margin: 0; }}
  .pill {{ display: inline-flex; gap: 8px; align-items: center; font-weight: 600; }}
  .dot {{ width: 22px; height: 22px; border-radius: 50%; color: #fff; font-size: 12px;
          display: inline-flex; align-items: center; justify-content: center; }}
  img {{ width: 100%; height: auto; margin-top: 8px; }}
  table {{ width: 100%; border-collapse: collapse; background: #fff; border-radius: 10px; }}
  th, td {{ text-align: left; padding: 8px 10px; border-bottom: 1px solid #eee; font-size: 14px; }}
  td:nth-child(n+3) {{ font-variant-numeric: tabular-nums; }}
  small, .note {{ color: {INK2}; }}
  .note {{ font-size: 13px; line-height: 1.5; }}
</style></head>
<body><main>
  <h1>DriftWatch</h1>
  <p class="sub">Bangladesh river status for {today.strftime('%d %B %Y')}, with the next 30 days of forecast.</p>
  {html_cards}
  <h2 style="margin:24px 0 8px">The numbers (m³/s)</h2>
  <table>
    <tr><th>River</th><th>Status</th><th>Today</th><th>30-day peak</th><th>Danger level</th></tr>
    {rows}
  </table>
  <p class="note">
    <b>How status works:</b> "Unusual" means the forecast goes above the top 5% for that month
    (30 years of history). "Flood watch" means it goes above the danger level.
    <b>Honest limits:</b> flows come from the GloFAS computer model via Open-Meteo, not river
    gauges, and the model under-estimates some floods. This is a learning project,
    not an official warning. For real warnings, follow the Flood Forecasting and Warning Centre (FFWC).
  </p>
  <p class="note">
    <b>Data credits:</b> <a href="https://open-meteo.com/">Flood data by Open-Meteo.com</a>
    (<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>).
    Contains modified Copernicus Emergency Management Service information 2026 (GloFAS v4).
    Danger level for the Jamuna at Bahadurabad: Bangladesh Flood Forecasting and Warning Centre (FFWC).
    Code: <a href="https://github.com/razwanabdullah/driftwatch">github.com/razwanabdullah/driftwatch</a>.
  </p>
</main></body></html>"""

import os
os.makedirs("dashboard", exist_ok=True)
with open("dashboard/index.html", "w", encoding="utf-8") as f:
    f.write(page)
print("Dashboard written: dashboard/index.html")
