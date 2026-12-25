import subprocess
import sys
from pathlib import Path

import observe

BASE = Path(__file__).resolve().parent


def test_data_files_exist():
    for name in (
        "noaa_swpc_planetary_k_index.json",
        "noaa_swpc_rtsw_wind_1m.json",
        "openmeteo_air_quality_manama.json",
        "nasa_power_monaco.json",
    ):
        assert (BASE / "data" / name).is_file(), name


def test_cosmic_reading():
    kindex = observe.load("cosmic_kindex")
    solarwind = observe.load("cosmic_solarwind")
    result = observe.parse_cosmic(kindex, solarwind)
    assert result["kindex_time"] == "2026-12-24T21:00:00"
    assert result["kp"] == 3.67
    assert result["a_running"] == 22
    assert result["station_count"] == 8
    assert result["solarwind_time"] == "2026-12-25T00:28:00"
    assert result["proton_speed"] == 648.29
    assert result["proton_density"] == 2.12
    assert result["proton_temperature"] == 295711
    assert result["source"] == "ACE"


def test_medical_reading():
    data = observe.load("medical_airquality")
    result = observe.parse_medical(data)
    assert result["time"] == "2026-12-25T00:00"
    assert result["pm10"] == 55.3
    assert result["pm2_5"] == 35.2
    assert result["carbon_monoxide"] == 334.0
    assert result["nitrogen_dioxide"] == 25.9
    assert result["sulphur_dioxide"] == 44.6
    assert result["ozone"] == 85.0
    assert result["us_aqi"] == 119


def test_resorts_reading():
    data = observe.load("resorts_power")
    result = observe.parse_resorts(data)
    assert result["date"] == "20261221"
    assert result["t2m"] == 12.81
    assert result["ws2m"] == 2.31


def test_offline_run():
    proc = subprocess.run(
        [sys.executable, str(BASE / "observe.py"), "--offline"],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr
    output = proc.stdout
    assert "Cosmic Radiation" in output
    assert "Medical AI" in output
    assert "Resorts" in output
    assert "648.29" in output
    assert "35.2" in output
    assert "12.81" in output


import unittest


class TestObserve(unittest.TestCase):
    def test_data_files_exist(self):
        test_data_files_exist()

    def test_cosmic_reading(self):
        test_cosmic_reading()

    def test_medical_reading(self):
        test_medical_reading()

    def test_resorts_reading(self):
        test_resorts_reading()

    def test_offline_run(self):
        test_offline_run()
