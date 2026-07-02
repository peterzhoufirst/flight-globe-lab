#!/usr/bin/env python3
"""Build the standalone HTML visualization from template and JSON data."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
TEMPLATE = ROOT / "templates" / "flight_globe_template.html"
DIST = ROOT / "dist"


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    airports = load_json(DATA_DIR / "airports.json")
    routes = load_json(DATA_DIR / "routes.json")
    metadata = load_json(DATA_DIR / "sample_flights.json").get("metadata", {})
    payload = {
        "airports": airports,
        "routes": routes,
        "metadata": metadata,
        "generated_time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    html = TEMPLATE.read_text(encoding="utf-8")
    html = html.replace("__FLIGHT_DATA_JSON__", json.dumps(payload, ensure_ascii=False))
    DIST.mkdir(exist_ok=True)
    out = DIST / "flight_globe.html"
    out.write_text(html, encoding="utf-8")
    print(f"built {out} airports={len(airports)} routes={len(routes)}")


if __name__ == "__main__":
    main()
