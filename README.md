# t5-day06 — Track 5 Frontier Observation

Day 6 observation pieces with real live readings. Each piece cites its endpoint,
the exact timestamp of the reading, and the values returned. No reading is invented.

## Pieces

1. Cosmic Radiation (EU) — NOAA SWPC planetary K index and solar wind.
2. Medical AI (Bahrain) — Open-Meteo air quality for Manama.
3. Resorts (Monaco) — NASA POWER daily temperature and wind.

## Run

```bash
python observe.py            # live fetch, saves raw responses to data/
python observe.py --offline  # use saved responses, no network
```

## Tests

```bash
python -m pytest -q
```

Tests run fully offline against the committed files in `data/`.

## Readings (from the committed responses)

- Cosmic Radiation: K-index reading 2026-12-24T21:00:00 UTC, Kp = 3.67, a_running = 22, stations = 8. Solar wind reading 2026-12-25T00:28:00 UTC, speed = 648.29 km/s, density = 2.12 cm^-3, temperature = 295711 K, source = ACE.
- Medical AI: reading 2026-12-25T00:00 Asia/Bahrain, pm10 = 55.3, pm2.5 = 35.2, CO = 334.0, NO2 = 25.9, SO2 = 44.6, O3 = 85.0, US AQI = 119.
- Resorts: reading 2026-12-21, T2M = 12.81 C, WS2M = 2.31 m/s.

## Data

The `data/` folder holds the raw responses actually downloaded from each endpoint.
`observe.py` overwrites them on a live run.
