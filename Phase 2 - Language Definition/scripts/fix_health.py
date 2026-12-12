import csv
import math
import re
import sys
from pathlib import Path

NEAR_M = 400  # walking range
STOPS = ["fixed_google_transit_urbano_tte_stops.csv", "fixed_google_transit_extraurbano_tte_stops.csv"]

KEEP = {
    "OSPEDALI001.csv": [
        "COD_OSP_OD", "OSPEDALE", "INDIRIZZO", "TELEFONO", "TIPO_OSP",
        "COD_COMUNE", "LATITUDINE_P", "LONGITUDINE_P",
    ],
    "SANSTRUT001.csv": [
        "COD_STRUTTURA", "STRUTTURA", "INDIRIZZO", "TELEFONO", "ASSISTENZA",
        "COD_COMUNE", "LATITUDINE_P", "LONGITUDINE_P",
    ],
    "FARM001.csv": [
        "COD_FARMACIA_OD", "FARMACIA", "INDIRIZZO",
        "COD_COMUNE", "LATITUDINE_P", "LONGITUDINE_P",
    ],
    "PARAFARM001.csv": [
        "COD_PARAFARMACIA_OD", "PARAFARMACIA", "INDIRIZZO",
        "COD_COMUNE", "LATITUDINE_P", "LONGITUDINE_P",
    ],
    "PUNTIPREL001.csv": [
        "COD_PPREL_OD", "INDIRIZZO", "TELEFONO",
        "COD_COMUNE", "LATITUDINE_P", "LONGITUDINE_P",
    ],
}


MERGED = {
    "022024": "022246",  # Breguzzo -> Sella Giudicarie
    "022031": "022243",  # Calavino -> Madruzzo
    "022041": "022254",  # Carano -> Ville di Fiemme
    "022055": "022241",  # Cembra -> Cembra Lisignago
    "022066": "022238",  # Condino -> Borgo Chiese
    "022075": "022233",  # Dimaro -> Dimaro Folgarida (not in Wikidata; merged with Monclassico)
    "022088": "022252",  # Fondo -> Borgo d'Anaunia
    "022121": "022233",  # Monclassico -> Dimaro Folgarida
    "022126": "022251",  # Nave San Rocco -> Terre d'Adige (not in Wikidata; merged with Zambana)
    "022140": "022234",  # Pieve di Bono -> Pieve di Bono-Prezzo (not in Wikidata)
    "022145": "022250",  # Pozza di Fassa -> San Giovanni di Fassa
    "022152": "022253",  # Revò -> Novella
    "022166": "022231",  # San Lorenzo in Banale -> San Lorenzo Dorsino
    "022174": "022245",  # Siror -> Primiero San Martino di Castrozza
    "022207": "022249",  # Tuenno -> Ville d'Anaunia
    "022215": "022248",  # Vezzano -> Vallelaghi
    "022217": "022250",  # Vigo di Fassa -> San Giovanni di Fassa
    "022219": "022236",  # Vigolo Vattaro -> Altopiano della Vigolana
    "022225": "022251",  # Zambana -> Terre d'Adige
}


def clean_text(value):
    value = re.sub(r"\s+", " ", value).strip()
    return "" if value == "-" else value          # some files write "-" instead of leaving empty when there is no value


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


def fix(path):
    keep = KEEP[path.name]
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    fixed = []
    for row in rows:
        new = {c: clean_text(row[c]) for c in keep}
        # lat is supposed to be around 46 and lon around 11, so lat > lon here
        lat, lon = new["LATITUDINE_P"], new["LONGITUDINE_P"]
        if lat and lon and float(lon) > float(lat):
            new["LATITUDINE_P"], new["LONGITUDINE_P"] = lon, lat
        new["COD_COMUNE"] = MERGED.get(new["COD_COMUNE"], new["COD_COMUNE"])
        fixed.append(new)

    # a structure listed on several rows (one per type of care) must have one place:
    # where its rows disagree, use the first row's coordinates
    code = keep[0]
    first_coords = {}  # code: (lat, lon) of its first row
    for new in fixed:
        if new[code] not in first_coords:
            first_coords[new[code]] = (new["LATITUDINE_P"], new["LONGITUDINE_P"])
        new["LATITUDINE_P"], new["LONGITUDINE_P"] = first_coords[new[code]]

    # Uses the fixed stops files from fix_gtfs.py.
    stops = []
    for name in STOPS:
        with open(path.with_name(name), encoding="utf-8", newline="") as f:
            stops += [(s["stop_id"], float(s["stop_lat"]), float(s["stop_lon"])) for s in csv.DictReader(f)]
    near = set()  # a set: SANSTRUT repeats a structure once per type of care
    for new in fixed:
        new["within_walking_range"] = ""
        if new["LATITUDINE_P"]:
            lat, lon = float(new["LATITUDINE_P"]), float(new["LONGITUDINE_P"])
            close = [s for s, s_lat, s_lon in stops if distance_m(lat, lon, s_lat, s_lon) <= NEAR_M]
            near.update((new[code], s) for s in close)
            new["within_walking_range"] = "true" if close else "false"

    out = path.with_name("fixed_" + path.name)
    with open(out, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=keep + ["within_walking_range"])
        writer.writeheader()
        writer.writerows(fixed)
    print(f"{path.name}: {len(fixed)} rows -> {out.name}")
    out = path.with_name("fixed_" + path.stem + "_near_stops.csv")
    with open(out, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([code, "stop_id"])
        writer.writerows(sorted(near))
    print(f"{path.name}: {len(near)} rows -> {out.name}")


if __name__ == "__main__":
    fix(Path(sys.argv[1]))
