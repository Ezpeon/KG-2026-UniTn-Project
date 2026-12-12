"""Run every fix_*.py script on the original datasets in one folder.

Usage: python fix_all.py [data folder]

Each fixed file is written next to its original, with "fixed_" in front of the name.
A missing original is reported and skipped; the others are still fixed.
The order matters: the GTFS fixes use the fixed municipalities, the extra-urban feed uses the
urban stops, and the health fixes use the stops of both feeds.
"""
import sys
from pathlib import Path

import fix_gtfs
import fix_health
import fix_municipalities

JOBS = [
    (fix_municipalities, "municipality_centres_wikidata.csv"),
    (fix_gtfs, "google_transit_urbano_tte.zip"),
    (fix_gtfs, "google_transit_extraurbano_tte.zip"),
    (fix_health, "OSPEDALI001.csv"),
    (fix_health, "SANSTRUT001.csv"),
    (fix_health, "FARM001.csv"),
    (fix_health, "PARAFARM001.csv"),
    (fix_health, "PUNTIPREL001.csv"),
]


def main():
    if len(sys.argv) > 1:
        data = Path(sys.argv[1])
    else:
        data = Path(__file__).resolve().parent.parent / "data"
    missing = []
    for script, name in JOBS:
        path = data / name
        if path.is_file():
            script.fix(path)
        else:
            missing.append(name)
    if missing:
        sys.exit(f"Not found in {data}, so not fixed: {', '.join(missing)} (see data/README.md)")


if __name__ == "__main__":
    main()
