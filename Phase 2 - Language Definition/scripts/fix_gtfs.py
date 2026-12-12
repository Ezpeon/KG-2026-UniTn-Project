import csv
import io
import math
import sys
import zipfile
from pathlib import Path

MODES = {"2": "rail", "3": "bus", "6": "aerial lift"}
WHEELCHAIR = {"1": "true", "2": "false"}
CHANGE_M = 294  # the longest transfer in the urban feed
# urban lines that get misclassified by the current rule:
LINE_TOWNS = {
    "U568": "022205",  # G: Trento
    "U601": "022161",  # P: Rovereto
    "U602": "022161",  # S: Rovereto
}


def read_from_zip(archive, name):
    with archive.open(name) as f:
        text = io.TextIOWrapper(f, encoding="utf-8-sig", newline="")
        return list(csv.DictReader(text))


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, source):
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"{source}: {len(rows)} rows -> {path.name}")


def distance_m(lat1, lon1, lat2, lon2):
    """
    lat1, lon1: first point, in degrees
    lat2, lon2: second point, in degrees
    Returns the distance between them in metres (haversine formula).
    """
    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)
    a = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * 6371000 * math.asin(math.sqrt(a))


def nearest_town(lat, lon, towns):
    """
    lat, lon: a point, in degrees
    towns: the fixed municipality rows (istat_code, latitude, longitude, ...)
    Returns the istat_code of the municipality whose centre is closest to the point.
    """
    best_code = None
    best_m = None
    for t in towns:
        m = distance_m(lat, lon, float(t["latitude"]), float(t["longitude"]))
        if best_m is None or m < best_m:
            best_code = t["istat_code"]
            best_m = m
    return best_code


def line_towns(pairs, town_of_stop):
    """
    pairs: the stop_routes rows, each {"stop_id": ..., "route_id": ...}
    town_of_stop: {stop_id: istat_code of the stop's municipality}
    Returns {route_id: istat_code of the town the line is named after}: the town of the line's
    main stop (its stop served by the most lines), or the one in LINE_TOWNS.
    """
    lines_at = {}  # stop_id: how many lines stop there
    for p in pairs:
        if p["stop_id"] not in lines_at:
            lines_at[p["stop_id"]] = 0
        lines_at[p["stop_id"]] += 1

    main_stop = {}
    for p in pairs:
        line = p["route_id"]
        stop = p["stop_id"]
        if line not in main_stop or lines_at[stop] > lines_at[main_stop[line]]:
            main_stop[line] = stop

    towns = {}
    for line, stop in main_stop.items():
        towns[line] = town_of_stop[stop]
    towns.update(LINE_TOWNS)  # the exceptions replace the computed towns
    return towns


def fix(path):
    prefix = "E" if "extraurbano" in path.name else "U"
    with zipfile.ZipFile(path) as archive:
        stops = read_from_zip(archive, "stops.txt")
        routes = read_from_zip(archive, "routes.txt")
        trips = read_from_zip(archive, "trips.txt")
        stop_times = read_from_zip(archive, "stop_times.txt")
        transfers = read_from_zip(archive, "transfers.txt")
    # made by fix_municipalities.py
    towns = read_csv(path.with_name("fixed_municipality_centres_wikidata.csv"))
    town_name = {t["istat_code"]: t["name"] for t in towns}

    fixed_stops = []
    for s in stops:
        fixed_stops.append({
            "stop_id": prefix + s["stop_id"],
            "stop_name": " ".join(s["stop_name"].split()),
            "stop_lat": s["stop_lat"],
            "stop_lon": s["stop_lon"],
            "wheelchair_accessible": WHEELCHAIR.get(s.get("wheelchair_boarding", ""), ""),
            # GTFS doesn't say which municipality a stop is in: take the one with the nearest centre
            "istat_code": nearest_town(float(s["stop_lat"]), float(s["stop_lon"]), towns),
        })

    # which line stops where: each trip belongs to one line and lists the stops it makes
    line_of_trip = {t["trip_id"]: t["route_id"] for t in trips}
    pairs = sorted({(st["stop_id"], line_of_trip[st["trip_id"]]) for st in stop_times})
    fixed_pairs = [{"stop_id": prefix + s, "route_id": prefix + r} for s, r in pairs]

    # wheelchair access is per trip: line gets a value only if all its trips have it
    line_access = {}
    for t in trips:
        line_access.setdefault(t["route_id"], set()).add(t.get("wheelchair_accessible", ""))

    # urban lines are renamed town + number
    if prefix == "U":
        line_town = line_towns(fixed_pairs, {s["stop_id"]: s["istat_code"] for s in fixed_stops})
        
    fixed_routes = []
    for r in routes:
        route_type = r["route_type"]
        if route_type == "5" and "funivia" in r["route_long_name"].lower():
            route_type = "6"
        access = line_access.get(r["route_id"], {""})
        name = " ".join(r["route_short_name"].split())
        if prefix == "U":
            name = town_name[line_town[prefix + r["route_id"]]] + " " + name
        fixed_routes.append({
            "route_id": prefix + r["route_id"],
            "name": name,
            "mode": MODES[route_type],
            "wheelchair_accessible": WHEELCHAIR.get(access.pop() if len(access) == 1 else "", ""),
        })

    # where you can change bus/vehicle (drop rows that specify a stop can change to itself)
    fixed_transfers = [{"from_stop_id": prefix + t["from_stop_id"], "to_stop_id": prefix + t["to_stop_id"]}
                       for t in transfers if t["from_stop_id"] != t["to_stop_id"]]

    for suffix, rows in [("_stops.csv", fixed_stops), ("_routes.csv", fixed_routes),
                         ("_stop_routes.csv", fixed_pairs), ("_transfers.csv", fixed_transfers)]:
        write_csv(path.with_name("fixed_" + path.stem + suffix), rows, path.name)


    # urban-extraurban transfers, requires both datasets and fix_all calls urban first so this is done after extraurban
    if prefix == "E":
        urban = [(s["stop_id"], float(s["stop_lat"]), float(s["stop_lon"]))
                 for s in read_csv(path.with_name("fixed_google_transit_urbano_tte_stops.csv"))]
        extra = [(s["stop_id"], float(s["stop_lat"]), float(s["stop_lon"])) for s in fixed_stops]
        changes = []
        for u_id, u_lat, u_lon in urban:
            for e_id, e_lat, e_lon in extra:
                if distance_m(u_lat, u_lon, e_lat, e_lon) <= CHANGE_M:
                    changes.append({"from_stop_id": u_id, "to_stop_id": e_id})
                    changes.append({"from_stop_id": e_id, "to_stop_id": u_id})
        write_csv(path.with_name("fixed_urban_extraurban_transfers.csv"), changes, path.name)


if __name__ == "__main__":
    fix(Path(sys.argv[1]))
