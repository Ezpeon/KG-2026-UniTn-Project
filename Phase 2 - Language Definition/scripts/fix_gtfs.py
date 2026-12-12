import csv
import io
import sys
import zipfile
from pathlib import Path


def read_from_zip(archive, name):
    with archive.open(name) as f:
        return list(csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig", newline="")))


def fix(path):
    prefix = "E" if "extraurbano" in path.name else "U"
    with zipfile.ZipFile(path) as archive:
        stops = read_from_zip(archive, "stops.txt")
        routes = read_from_zip(archive, "routes.txt")
        trips = read_from_zip(archive, "trips.txt")
        stop_times = read_from_zip(archive, "stop_times.txt")
        transfers = read_from_zip(archive, "transfers.txt")

    fixed_stops = []
    for s in stops:
        fixed_stops.append({
            "stop_id": prefix + s["stop_id"],
            "stop_name": " ".join(s["stop_name"].split()),
            "stop_lat": s["stop_lat"],
            "stop_lon": s["stop_lon"],
            "wheelchair_boarding": s.get("wheelchair_boarding", ""),
        })

    # wheelchair access is per trip: line gets a value only if all its trips have it
    line_access = {}
    for t in trips:
        line_access.setdefault(t["route_id"], set()).add(t.get("wheelchair_accessible", ""))

    fixed_routes = []
    for r in routes:
        name = " ".join(r["route_long_name"].split())
        route_type = r["route_type"]
        if route_type == "5" and "funivia" in name.lower():
            route_type = "6"
        access = line_access.get(r["route_id"], {""})
        fixed_routes.append({
            "route_id": prefix + r["route_id"],
            "route_short_name": " ".join(r["route_short_name"].split()),
            "route_long_name": name,
            "route_type": route_type,
            "wheelchair_accessible": access.pop() if len(access) == 1 else "",
        })

    # which line stops where: each trip belongs to one line and lists the stops it makes
    line_of_trip = {t["trip_id"]: t["route_id"] for t in trips}
    pairs = sorted({(st["stop_id"], line_of_trip[st["trip_id"]]) for st in stop_times})
    fixed_pairs = [{"stop_id": prefix + s, "route_id": prefix + r} for s, r in pairs]

    # where you can change: a row from a stop to the same stop only sets a waiting time, so it's dropped
    fixed_transfers = [{"from_stop_id": prefix + t["from_stop_id"], "to_stop_id": prefix + t["to_stop_id"]}
                       for t in transfers if t["from_stop_id"] != t["to_stop_id"]]

    for suffix, rows in [("_stops.csv", fixed_stops), ("_routes.csv", fixed_routes),
                         ("_stop_routes.csv", fixed_pairs), ("_transfers.csv", fixed_transfers)]:
        out = path.with_name("fixed_" + path.stem + suffix)
        with open(out, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        print(f"{path.name}: {len(rows)} rows -> {out.name}")


if __name__ == "__main__":
    fix(Path(sys.argv[1]))
