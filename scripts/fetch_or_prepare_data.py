#!/usr/bin/env python3
"""Fetch Flightradar24 data when configured, otherwise prepare labeled sample data.

This project intentionally does not scrape or bypass access restrictions. The
current implementation uses the official API placeholder only when an API key is
provided, and falls back to deterministic sample data otherwise.
"""
from __future__ import annotations

import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

AIRPORTS = [
    ("ATL","KATL","Hartsfield-Jackson Atlanta International Airport","Atlanta","United States",33.6407,-84.4277),
    ("PEK","ZBAA","Beijing Capital International Airport","Beijing","China",40.0799,116.6031),
    ("DXB","OMDB","Dubai International Airport","Dubai","United Arab Emirates",25.2532,55.3657),
    ("LAX","KLAX","Los Angeles International Airport","Los Angeles","United States",33.9416,-118.4085),
    ("HND","RJTT","Tokyo Haneda Airport","Tokyo","Japan",35.5494,139.7798),
    ("ORD","KORD","Chicago O'Hare International Airport","Chicago","United States",41.9742,-87.9073),
    ("LHR","EGLL","Heathrow Airport","London","United Kingdom",51.4700,-0.4543),
    ("HKG","VHHH","Hong Kong International Airport","Hong Kong","China",22.3080,113.9185),
    ("PVG","ZSPD","Shanghai Pudong International Airport","Shanghai","China",31.1443,121.8083),
    ("CDG","LFPG","Charles de Gaulle Airport","Paris","France",49.0097,2.5479),
    ("DFW","KDFW","Dallas Fort Worth International Airport","Dallas-Fort Worth","United States",32.8998,-97.0403),
    ("CAN","ZGGG","Guangzhou Baiyun International Airport","Guangzhou","China",23.3924,113.2988),
    ("AMS","EHAM","Amsterdam Airport Schiphol","Amsterdam","Netherlands",52.3105,4.7683),
    ("FRA","EDDF","Frankfurt Airport","Frankfurt","Germany",50.0379,8.5622),
    ("IST","LTFM","Istanbul Airport","Istanbul","Turkey",41.2753,28.7519),
    ("SIN","WSSS","Singapore Changi Airport","Singapore","Singapore",1.3644,103.9915),
    ("ICN","RKSI","Incheon International Airport","Seoul","South Korea",37.4602,126.4407),
    ("DEN","KDEN","Denver International Airport","Denver","United States",39.8561,-104.6737),
    ("BKK","VTBS","Suvarnabhumi Airport","Bangkok","Thailand",13.6900,100.7501),
    ("JFK","KJFK","John F. Kennedy International Airport","New York","United States",40.6413,-73.7781),
    ("SFO","KSFO","San Francisco International Airport","San Francisco","United States",37.6213,-122.3790),
    ("SEA","KSEA","Seattle-Tacoma International Airport","Seattle","United States",47.4502,-122.3088),
    ("MIA","KMIA","Miami International Airport","Miami","United States",25.7959,-80.2870),
    ("YYZ","CYYZ","Toronto Pearson International Airport","Toronto","Canada",43.6777,-79.6248),
    ("MEX","MMMX","Mexico City International Airport","Mexico City","Mexico",19.4361,-99.0719),
    ("GRU","SBGR","Sao Paulo Guarulhos International Airport","Sao Paulo","Brazil",-23.4356,-46.4731),
    ("EZE","SAEZ","Ministro Pistarini International Airport","Buenos Aires","Argentina",-34.8222,-58.5358),
    ("SCL","SCEL","Arturo Merino Benitez International Airport","Santiago","Chile",-33.3928,-70.7858),
    ("BOG","SKBO","El Dorado International Airport","Bogota","Colombia",4.7016,-74.1469),
    ("LIM","SPJC","Jorge Chavez International Airport","Lima","Peru",-12.0219,-77.1143),
    ("MAD","LEMD","Adolfo Suarez Madrid-Barajas Airport","Madrid","Spain",40.4983,-3.5676),
    ("BCN","LEBL","Barcelona-El Prat Airport","Barcelona","Spain",41.2974,2.0833),
    ("FCO","LIRF","Leonardo da Vinci-Fiumicino Airport","Rome","Italy",41.8003,12.2389),
    ("ZRH","LSZH","Zurich Airport","Zurich","Switzerland",47.4581,8.5555),
    ("VIE","LOWW","Vienna International Airport","Vienna","Austria",48.1103,16.5697),
    ("CPH","EKCH","Copenhagen Airport","Copenhagen","Denmark",55.6180,12.6508),
    ("ARN","ESSA","Stockholm Arlanda Airport","Stockholm","Sweden",59.6498,17.9238),
    ("OSL","ENGM","Oslo Airport","Oslo","Norway",60.1939,11.1004),
    ("DUB","EIDW","Dublin Airport","Dublin","Ireland",53.4213,-6.2701),
    ("DOH","OTHH","Hamad International Airport","Doha","Qatar",25.2731,51.6081),
    ("AUH","OMAA","Zayed International Airport","Abu Dhabi","United Arab Emirates",24.4330,54.6511),
    ("JED","OEJN","King Abdulaziz International Airport","Jeddah","Saudi Arabia",21.6796,39.1565),
    ("CAI","HECA","Cairo International Airport","Cairo","Egypt",30.1120,31.4000),
    ("JNB","FAOR","O. R. Tambo International Airport","Johannesburg","South Africa",-26.1337,28.2420),
    ("CPT","FACT","Cape Town International Airport","Cape Town","South Africa",-33.9715,18.6021),
    ("NBO","HKJK","Jomo Kenyatta International Airport","Nairobi","Kenya",-1.3192,36.9278),
    ("ADD","HAAB","Addis Ababa Bole International Airport","Addis Ababa","Ethiopia",8.9806,38.7993),
    ("LOS","DNMM","Murtala Muhammed International Airport","Lagos","Nigeria",6.5774,3.3212),
    ("CMN","GMMN","Mohammed V International Airport","Casablanca","Morocco",33.3675,-7.5899),
    ("DEL","VIDP","Indira Gandhi International Airport","Delhi","India",28.5562,77.1000),
    ("BOM","VABB","Chhatrapati Shivaji Maharaj International Airport","Mumbai","India",19.0896,72.8656),
    ("BLR","VOBL","Kempegowda International Airport","Bengaluru","India",13.1986,77.7066),
    ("KUL","WMKK","Kuala Lumpur International Airport","Kuala Lumpur","Malaysia",2.7456,101.7072),
    ("CGK","WIII","Soekarno-Hatta International Airport","Jakarta","Indonesia",-6.1275,106.6537),
    ("MNL","RPLL","Ninoy Aquino International Airport","Manila","Philippines",14.5086,121.0194),
    ("TPE","RCTP","Taiwan Taoyuan International Airport","Taipei","Taiwan",25.0797,121.2342),
    ("SYD","YSSY","Sydney Kingsford Smith Airport","Sydney","Australia",-33.9399,151.1753),
    ("MEL","YMML","Melbourne Airport","Melbourne","Australia",-37.6690,144.8410),
    ("AKL","NZAA","Auckland Airport","Auckland","New Zealand",-37.0082,174.7850),
    ("NRT","RJAA","Narita International Airport","Tokyo","Japan",35.7720,140.3929),
    ("KIX","RJBB","Kansai International Airport","Osaka","Japan",34.4273,135.2440),
    ("MUC","EDDM","Munich Airport","Munich","Germany",48.3538,11.7861),
    ("LGW","EGKK","Gatwick Airport","London","United Kingdom",51.1537,-0.1821),
    ("BOS","KBOS","Boston Logan International Airport","Boston","United States",42.3656,-71.0096),
    ("LAS","KLAS","Harry Reid International Airport","Las Vegas","United States",36.0840,-115.1537),
    ("PHX","KPHX","Phoenix Sky Harbor International Airport","Phoenix","United States",33.4352,-112.0101),
    ("IAH","KIAH","George Bush Intercontinental Airport","Houston","United States",29.9902,-95.3368),
    ("MSP","KMSP","Minneapolis-Saint Paul International Airport","Minneapolis-Saint Paul","United States",44.8848,-93.2223),
    ("CLT","KCLT","Charlotte Douglas International Airport","Charlotte","United States",35.2140,-80.9431),
    ("YVR","CYVR","Vancouver International Airport","Vancouver","Canada",49.1967,-123.1815),
]

AIRLINES = ["Sample Air", "Aero Meridian", "GlobalJet", "Northern Wings", "Pacific Connect", "SkyBridge", "Atlas Airways", "Continental Link"]
HUBS = ["ATL","PEK","DXB","LAX","HND","ORD","LHR","HKG","PVG","CDG","DFW","CAN","AMS","FRA","IST","SIN","ICN","DEN","BKK","JFK"]


def haversine(lat1, lon1, lat2, lon2):
    r = 6371.0088
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return round(2 * r * math.asin(math.sqrt(a)), 1)


def build_sample_airports():
    return [
        {
            "airport_id": f"APT-{idx:03d}",
            "iata": iata,
            "icao": icao,
            "name": name,
            "city": city,
            "country": country,
            "latitude": lat,
            "longitude": lon,
        }
        for idx, (iata, icao, name, city, country, lat, lon) in enumerate(AIRPORTS, start=1)
    ]


def add_route(routes, seen, airports_by_iata, origin, destination):
    if origin == destination or (origin, destination) in seen or len(routes) >= 435:
        return
    o = airports_by_iata[origin]
    d = airports_by_iata[destination]
    route_no = len(routes) + 1
    distance = haversine(o["latitude"], o["longitude"], d["latitude"], d["longitude"])
    routes.append({
        "route_id": f"RTE-{route_no:04d}",
        "origin_iata": origin,
        "destination_iata": destination,
        "origin_lat": o["latitude"],
        "origin_lon": o["longitude"],
        "destination_lat": d["latitude"],
        "destination_lon": d["longitude"],
        "airline": AIRLINES[(route_no + len(origin) + len(destination)) % len(AIRLINES)],
        "flight_count": int(8 + (distance % 89) + (route_no % 17)),
        "sample_flight_number": f"SA{1000 + route_no}",
        "distance_km": distance,
    })
    seen.add((origin, destination))


def build_sample_routes(airports):
    airports_by_iata = {a["iata"]: a for a in airports}
    codes = [a["iata"] for a in airports]
    routes = []
    seen = set()

    # Dense hub-and-spoke backbone with deterministic directionality.
    for hub in HUBS:
        for code in codes:
            add_route(routes, seen, airports_by_iata, hub, code)
            if len(routes) >= 435:
                return routes

    # Regional/cross-regional fill if the target changes later.
    for i, origin in enumerate(codes):
        for step in (3, 7, 11, 19, 29):
            destination = codes[(i + step) % len(codes)]
            add_route(routes, seen, airports_by_iata, origin, destination)
            if len(routes) >= 435:
                return routes
    return routes


def write_json(path, payload):
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    DATA_DIR.mkdir(exist_ok=True)
    api_key = os.getenv("FLIGHTRADAR24_API_KEY")
    generated_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    # Placeholder for official API integration. No scraping is performed.
    source = {
        "source_type": "sample",
        "source_name": "Deterministic sample data generated locally; not real Flightradar24 traffic",
        "uses_real_flightradar24_data": False,
        "reason": "FLIGHTRADAR24_API_KEY was not set, so the official API was not called.",
        "generated_at": generated_at,
        "api_integration_note": "Set FLIGHTRADAR24_API_KEY and implement the official endpoint mapping in scripts/fetch_or_prepare_data.py. Do not scrape web pages or bypass access controls.",
    }

    if api_key:
        source["reason"] = "FLIGHTRADAR24_API_KEY is set, but this repository ships only a safe official-API placeholder. Sample data is still used until endpoint mapping is configured."

    airports = build_sample_airports()
    routes = build_sample_routes(airports)
    sample_flights = {
        "metadata": source,
        "notes": [
            "Airport rows use real-world airport identifiers and coordinates for visualization realism.",
            "Route rows are deterministic sample network edges and are not claimed as observed Flightradar24 flights.",
        ],
        "airports_count": len(airports),
        "routes_count": len(routes),
    }

    write_json(DATA_DIR / "airports.json", airports)
    write_json(DATA_DIR / "routes.json", routes)
    write_json(DATA_DIR / "sample_flights.json", sample_flights)
    print(f"prepared airports={len(airports)} routes={len(routes)} source_type={source['source_type']}")


if __name__ == "__main__":
    main()
