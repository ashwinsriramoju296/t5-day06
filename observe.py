#!/usr/bin/env python3
"""Track 5 Frontier Observation - day 06.

Reads three live sources and prints one reading per piece:
  1. Cosmic Radiation (EU): NOAA SWPC planetary K index + solar wind.
  2. Medical AI (Bahrain): Open-Meteo air quality for Manama.
  3. Resorts (Monaco): NASA POWER daily temperature and wind.

Raw responses are saved under data/ so the readings can be audited.
Run with --offline to use the saved responses (no network needed).
"""
import argparse
import json
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE / "data"

ENDPOINTS = {
    "cosmic_kindex": "https://services.swpc.noaa.gov/products/noaa-planetary-k-index.json",
    "cosmic_solarwind": "https://services.swpc.noaa.gov/json/rtsw/rtsw_wind_1m.json",
    "medical_airquality": (
        "https://air-quality-api.open-meteo.com/v1/air-quality"
        "?latitude=26.2285&longitude=50.5860"
        "&hourly=pm10,pm2_5,carbon_monoxide,nitrogen_dioxide,sulphur_dioxide,ozone,us_aqi"
        "&timezone=Asia/Bahrain"
    ),
    "resorts_power": (
        "https://power.larc.nasa.gov/api/temporal/daily/point"
        "?parameters=T2M,WS2M&community=RE&longitude=7.4246&latitude=43.7384"
        "&start=20261220&end=20261224&format=JSON"
    ),
}

FILES = {
    "cosmic_kindex": "noaa_swpc_planetary_k_index.json",
    "cosmic_solarwind": "noaa_swpc_rtsw_wind_1m.json",
    "medical_airquality": "openmeteo_air_quality_manama.json",
    "resorts_power": "nasa_power_monaco.json",
}


def fetch(name):
    url = ENDPOINTS[name]
    with urllib.request.urlopen(url, timeout=30) as response:
        raw = response.read()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / FILES[name]).write_bytes(raw)
    return json.loads(raw)


def load(name):
    return json.loads((DATA_DIR / FILES[name]).read_text())


def parse_cosmic(kindex_data, solarwind_data):
    latest_k = max(kindex_data, key=lambda row: row["time_tag"])
    latest_sw = max(solarwind_data, key=lambda row: row["time_tag"])
    return {
        "kindex_time": latest_k["time_tag"],
        "kp": latest_k["Kp"],
        "a_running": latest_k["a_running"],
        "station_count": latest_k["station_count"],
        "solarwind_time": latest_sw["time_tag"],
        "proton_speed": latest_sw["proton_speed"],
        "proton_density": latest_sw["proton_density"],
        "proton_temperature": latest_sw["proton_temperature"],
        "source": latest_sw["source"],
        "active": latest_sw["active"],
    }


def parse_medical(data):
    hourly = data["hourly"]
    index = 0
    while index < len(hourly["time"]) and hourly["pm2_5"][index] is None:
        index += 1
    return {
        "time": hourly["time"][index],
        "pm10": hourly["pm10"][index],
        "pm2_5": hourly["pm2_5"][index],
        "carbon_monoxide": hourly["carbon_monoxide"][index],
        "nitrogen_dioxide": hourly["nitrogen_dioxide"][index],
        "sulphur_dioxide": hourly["sulphur_dioxide"][index],
        "ozone": hourly["ozone"][index],
        "us_aqi": hourly["us_aqi"][index],
    }


def parse_resorts(data):
    t2m = data["properties"]["parameter"]["T2M"]
    ws2m = data["properties"]["parameter"]["WS2M"]
    valid_dates = [day for day, value in t2m.items() if value != -999.0]
    latest = max(valid_dates)
    return {
        "date": latest,
        "t2m": t2m[latest],
        "ws2m": ws2m[latest],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true", help="Use saved responses only.")
    args = parser.parse_args()

    if args.offline:
        kindex_data = load("cosmic_kindex")
        solarwind_data = load("cosmic_solarwind")
        airquality_data = load("medical_airquality")
        power_data = load("resorts_power")
    else:
        kindex_data = fetch("cosmic_kindex")
        solarwind_data = fetch("cosmic_solarwind")
        airquality_data = fetch("medical_airquality")
        power_data = fetch("resorts_power")

    cosmic = parse_cosmic(kindex_data, solarwind_data)
    medical = parse_medical(airquality_data)
    resorts = parse_resorts(power_data)

    print("=== Piece 1: Cosmic Radiation (EU) ===")
    print("Endpoint K-index:", ENDPOINTS["cosmic_kindex"])
    print("Endpoint solar wind:", ENDPOINTS["cosmic_solarwind"])
    print(
        "K-index reading (UTC):", cosmic["kindex_time"],
        "| Kp =", cosmic["kp"],
        "| a_running =", cosmic["a_running"],
        "| stations =", cosmic["station_count"],
    )
    print(
        "Solar wind reading (UTC):", cosmic["solarwind_time"],
        "| speed =", cosmic["proton_speed"], "km/s",
        "| density =", cosmic["proton_density"], "cm^-3",
        "| temperature =", cosmic["proton_temperature"], "K",
        "| source =", cosmic["source"],
        "| active =", cosmic["active"],
    )
    print()
    print("=== Piece 2: Medical AI (Bahrain) ===")
    print("Endpoint:", ENDPOINTS["medical_airquality"])
    print(
        "Reading (Asia/Bahrain):", medical["time"],
        "| pm10 =", medical["pm10"],
        "| pm2.5 =", medical["pm2_5"],
        "| CO =", medical["carbon_monoxide"],
        "| NO2 =", medical["nitrogen_dioxide"],
        "| SO2 =", medical["sulphur_dioxide"],
        "| O3 =", medical["ozone"],
        "| US AQI =", medical["us_aqi"],
    )
    print()
    print("=== Piece 3: Resorts (Monaco) ===")
    print("Endpoint:", ENDPOINTS["resorts_power"])
    print(
        "Reading date:", resorts["date"],
        "| T2M =", resorts["t2m"], "C",
        "| WS2M =", resorts["ws2m"], "m/s",
    )


if __name__ == "__main__":
    main()
