#!/usr/bin/env python3
"""Validate prepared airport and route data."""
from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
REPORTS_DIR = ROOT / "reports"


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def valid_lat(value):
    return isinstance(value, (int, float)) and math.isfinite(value) and -90 <= value <= 90


def valid_lon(value):
    return isinstance(value, (int, float)) and math.isfinite(value) and -180 <= value <= 180


def main():
    airports = load_json(DATA_DIR / "airports.json")
    routes = load_json(DATA_DIR / "routes.json")
    sample_meta = load_json(DATA_DIR / "sample_flights.json").get("metadata", {})
    errors = []

    airport_fields = {"airport_id", "iata", "icao", "name", "city", "country", "latitude", "longitude"}
    route_fields = {"route_id", "origin_iata", "destination_iata", "origin_lat", "origin_lon", "destination_lat", "destination_lon", "airline", "flight_count", "sample_flight_number", "distance_km"}

    if len(airports) != 70:
        errors.append(f"airport count expected 70, got {len(airports)}")
    if len(routes) != 435:
        errors.append(f"route count expected 435, got {len(routes)}")

    seen_airports = set()
    airports_by_iata = {}
    for index, airport in enumerate(airports, start=1):
        missing = airport_fields - airport.keys()
        if missing:
            errors.append(f"airport row {index} missing fields: {sorted(missing)}")
        iata = airport.get("iata")
        if not iata or iata in seen_airports:
            errors.append(f"airport row {index} has missing or duplicate iata: {iata}")
        seen_airports.add(iata)
        airports_by_iata[iata] = airport
        if not valid_lat(airport.get("latitude")) or not valid_lon(airport.get("longitude")):
            errors.append(f"airport {iata} has invalid coordinates")

    seen_routes = set()
    for index, route in enumerate(routes, start=1):
        missing = route_fields - route.keys()
        if missing:
            errors.append(f"route row {index} missing fields: {sorted(missing)}")
        origin = route.get("origin_iata")
        destination = route.get("destination_iata")
        key = (origin, destination)
        if key in seen_routes:
            errors.append(f"duplicate route origin/destination: {origin}->{destination}")
        seen_routes.add(key)
        if origin not in airports_by_iata:
            errors.append(f"route {route.get('route_id')} origin not in airports: {origin}")
        if destination not in airports_by_iata:
            errors.append(f"route {route.get('route_id')} destination not in airports: {destination}")
        if not valid_lat(route.get("origin_lat")) or not valid_lon(route.get("origin_lon")):
            errors.append(f"route {route.get('route_id')} has invalid origin coordinates")
        if not valid_lat(route.get("destination_lat")) or not valid_lon(route.get("destination_lon")):
            errors.append(f"route {route.get('route_id')} has invalid destination coordinates")
        if not isinstance(route.get("distance_km"), (int, float)) or route.get("distance_km") <= 0:
            errors.append(f"route {route.get('route_id')} distance_km must be > 0")

    status = "FAIL" if errors else "PASS"
    REPORTS_DIR.mkdir(exist_ok=True)
    report = [
        "# Flight Globe Data Validation Report",
        "",
        f"validation_status = {status}",
        f"validated_at_utc = {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
        f"airports_count = {len(airports)}",
        f"routes_count = {len(routes)}",
        f"data_source = {sample_meta.get('source_name', 'unknown')}",
        f"uses_real_flightradar24_data = {sample_meta.get('uses_real_flightradar24_data', False)}",
        "",
        "## Required Checks",
        "",
        f"- Airport count equals 70: {'PASS' if len(airports) == 70 else 'FAIL'}",
        f"- Route count equals 435: {'PASS' if len(routes) == 435 else 'FAIL'}",
        f"- Route endpoints exist in airport table: {'PASS' if not any('not in airports' in e for e in errors) else 'FAIL'}",
        f"- Coordinates are legal latitude/longitude values: {'PASS' if not any('coordinates' in e for e in errors) else 'FAIL'}",
        f"- No duplicate origin_iata + destination_iata pairs: {'PASS' if len(seen_routes) == len(routes) else 'FAIL'}",
        f"- distance_km is greater than 0 for every route: {'PASS' if not any('distance_km' in e for e in errors) else 'FAIL'}",
        "",
        "## Data Source Disclosure",
        "",
        "This run uses sample data unless `uses_real_flightradar24_data = True` above. Sample routes are generated locally and are not represented as real Flightradar24 observations.",
        "",
        "## Errors",
        "",
    ]
    report.extend([f"- {error}" for error in errors] or ["- None"])
    (REPORTS_DIR / "data_validation_report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"validation_status={status} airports_count={len(airports)} routes_count={len(routes)}")
    raise SystemExit(0 if status == "PASS" else 1)


if __name__ == "__main__":
    main()
