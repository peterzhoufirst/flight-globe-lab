# Flight Globe Data Validation Report

validation_status = PASS
validated_at_utc = 2026-07-02T15:19:43+00:00
airports_count = 70
routes_count = 435
data_source = Deterministic sample data generated locally; not real Flightradar24 traffic
uses_real_flightradar24_data = False

## Required Checks

- Airport count equals 70: PASS
- Route count equals 435: PASS
- Route endpoints exist in airport table: PASS
- Coordinates are legal latitude/longitude values: PASS
- No duplicate origin_iata + destination_iata pairs: PASS
- distance_km is greater than 0 for every route: PASS

## Data Source Disclosure

This run uses sample data unless `uses_real_flightradar24_data = True` above. Sample routes are generated locally and are not represented as real Flightradar24 observations.

## Errors

- None
