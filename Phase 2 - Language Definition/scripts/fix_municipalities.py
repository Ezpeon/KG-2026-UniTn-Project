import csv
import sys
from decimal import Decimal
from pathlib import Path

KEEP = ["istat_code", "name", "latitude", "longitude", "wikidata_id"]


def fix(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    fixed = []
    for row in rows:
        fixed.append({
            "istat_code": row["istat_code"],
            "name": row["name"],
            # Wikidata writes coordinates in scientific notation: 4.576072E1 -> 45.76072
            "latitude": format(Decimal(row["latitude"]), "f"),
            "longitude": format(Decimal(row["longitude"]), "f"),
            # http://www.wikidata.org/entity/Q243644 -> Q243644
            "wikidata_id": row["item"].rsplit("/", 1)[-1],
        })
    out = path.with_name("fixed_" + path.name)
    with open(out, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=KEEP)
        writer.writeheader()
        writer.writerows(fixed)
    print(f"{path.name}: {len(fixed)} rows -> {out.name}")


if __name__ == "__main__":
    fix(Path(sys.argv[1]))
