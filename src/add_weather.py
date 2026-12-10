"""Attach daily weather to every day of the activity table.

Usage: python src/add_weather.py data/daily_activity.csv data/daily_with_weather.csv

Steps
1. Give every day a `location` (where I actually was that day).
2. Download daily mean temperature and precipitation for each location from the Open-Meteo
   historical weather API (https://open-meteo.com/en/docs/historical-weather-api, ERA5-based
   reanalysis, free, no key). The download is cached in data/weather_daily.csv, so the API is
   only called once.
3. Compute daylight hours from the date and the latitude (standard sunrise equation), since
   day length is pure astronomy and does not need to be downloaded.
4. Merge weather into the daily table by (location, date).

Location rules (from my own life, see README):
- Until summer 2024, and in every break except summer 2025: home in Avcılar, Istanbul.
  The exam-preparation library was in Beylikdüzü, ~6 km away (same weather grid cell).
- Pre-semester, class and finals days: Sabancı University campus, Tuzla, Istanbul.
- Summer 2025 (mentoring job and the breaks before and after it): Sabancı campus.
- Restaurant job: Corolla, North Carolina, USA.
- Travel days get no location and no weather (I was moving between places).
"""
import sys
import json
import urllib.request
from pathlib import Path
import numpy as np
import pandas as pd

LOCATIONS = {
    # name: (latitude, longitude, time zone)
    "avcilar_istanbul": (40.98, 28.72, "Europe/Istanbul"),
    "sabanci_tuzla": (40.89, 29.38, "Europe/Istanbul"),
    "corolla_nc": (36.38, -75.83, "America/New_York"),
}
SUMMER_2025 = ("2025-06-05", "2025-09-21")  # finals end -> pre-semester of fall 2025
VARIABLES = ["temperature_2m_mean", "precipitation_sum"]
API = "https://archive-api.open-meteo.com/v1/archive"


def assign_location(daily: pd.DataFrame) -> pd.Series:
    loc = pd.Series("avcilar_istanbul", index=daily.index)
    campus = daily.period.isin(["pre_semester", "semester", "finals", "summer_school_mentor"])
    summer25 = daily.date.between(*SUMMER_2025)
    loc[campus | summer25] = "sabanci_tuzla"
    loc[daily.period == "restaurant_job"] = "corolla_nc"
    loc[daily.period == "travel"] = None
    return loc


def daylight_hours(dates: pd.Series, lat) -> pd.Series:
    """Hours between sunrise and sunset (sun centre 0.833 deg below the horizon)."""
    doy = dates.dt.dayofyear.values
    decl = np.radians(23.44) * np.sin(2 * np.pi * (284 + doy) / 365)
    phi, h0 = np.radians(np.asarray(lat, float)), np.radians(-0.833)
    cos_h = (np.sin(h0) - np.sin(phi) * np.sin(decl)) / (np.cos(phi) * np.cos(decl))
    return pd.Series(2 * np.degrees(np.arccos(np.clip(cos_h, -1, 1))) / 15, index=dates.index)


def fetch(name: str, start: str, end: str) -> pd.DataFrame:
    lat, lon, tz = LOCATIONS[name]
    url = (f"{API}?latitude={lat}&longitude={lon}&start_date={start}&end_date={end}"
           f"&daily={','.join(VARIABLES)}&timezone={tz.replace('/', '%2F')}")
    with urllib.request.urlopen(url, timeout=60) as r:
        js = json.load(r)
    w = pd.DataFrame(js["daily"]).rename(columns={"time": "date"})
    w["location"] = name
    return w


def main(src: str, dst: str) -> None:
    daily = pd.read_csv(src, parse_dates=["date"])
    daily["location"] = assign_location(daily)

    cache = Path(dst).parent / "weather_daily.csv"
    if cache.exists():
        weather = pd.read_csv(cache)
    else:
        parts = []
        for name, days in daily.dropna(subset=["location"]).groupby("location").date:
            parts.append(fetch(name, days.min().strftime("%Y-%m-%d"), days.max().strftime("%Y-%m-%d")))
            print(f"downloaded {name}: {len(parts[-1])} days")
        weather = pd.concat(parts, ignore_index=True)
        weather.to_csv(cache, index=False)
    weather["date"] = pd.to_datetime(weather.date)

    weather = weather.rename(columns={"temperature_2m_mean": "temp_mean_c", "precipitation_sum": "precip_mm"})
    lat = weather.location.map({k: v[0] for k, v in LOCATIONS.items()})
    weather["daylight_h"] = daylight_hours(weather.date, lat)

    out = daily.merge(weather, on=["location", "date"], how="left")
    out.to_csv(dst, index=False)
    print(f"wrote {dst}: {len(out)} days, {out.temp_mean_c.notna().sum()} with weather")
    print(out.groupby("location", dropna=False).size())


if __name__ == "__main__":
    main(*sys.argv[1:3])
