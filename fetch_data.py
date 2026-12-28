"""Download weekly flu hospital admissions from the CDC and save them for the demo page.

    python fetch_data.py            # download fresh data, then build
    python fetch_data.py --offline  # rebuild from the saved copy
"""

import argparse
import csv
import json
import urllib.parse
import urllib.request
from datetime import date, timedelta
from pathlib import Path

SOURCE = "https://data.cdc.gov/resource/ua7e-t2fy.csv"
RAW = Path("data/flu_admissions.csv")
OUT = Path("docs/admissions.json")
# Hospitals had to report flu admissions from February 2022
START = "2022-02-05"
STATES = (
    "AK AL AR AZ CA CO CT DE FL GA HI IA ID IL IN KS KY LA MA MD ME MI MN MO MS MT NC ND NE NH "
    "NJ NM NV NY OH OK OR PA RI SC SD TN TX UT VA VT WA WI WV WY"
).split()


def download() -> list[dict]:
    places = ",".join(f"'{p}'" for p in [*STATES, "USA"])
    query = urllib.parse.urlencode({
        "$select": "weekendingdate,jurisdiction,totalconfflunewadm",
        "$where": f"weekendingdate >= '{START}' AND jurisdiction in ({places})",
        "$order": "weekendingdate,jurisdiction",
        "$limit": 100000,
    })
    with urllib.request.urlopen(f"{SOURCE}?{query}", timeout=60) as response:
        rows = list(csv.DictReader(response.read().decode().splitlines()))
    return [
        {"week": r["weekendingdate"][:10], "place": r["jurisdiction"], "admissions": r["totalconfflunewadm"]}
        for r in rows
    ]


def build(rows: list[dict]) -> dict:
    """One list of weekly counts per place. A missing report stays None, never zero."""
    found = {(r["week"], r["place"]): r["admissions"] for r in rows}
    first, last = (date.fromisoformat(f(r["week"] for r in rows)) for f in (min, max))
    weeks = [(first + timedelta(weeks=i)).isoformat() for i in range((last - first).days // 7 + 1)]

    def count(week: str, place: str) -> int | None:
        value = found.get((week, place)) or None
        return None if value is None else int(float(value))

    return {"weeks": weeks, "places": {p: [count(w, p) for w in weeks] for p in ["USA", *STATES]}}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--offline", action="store_true")
    if not p.parse_args().offline:
        rows = download()
        RAW.parent.mkdir(exist_ok=True)
        with RAW.open("w", newline="") as f:
            w = csv.DictWriter(f, ["week", "place", "admissions"])
            w.writeheader()
            w.writerows(rows)
    with RAW.open(newline="") as f:
        data = build(list(csv.DictReader(f)))
    OUT.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    print(f"{len(data['weeks'])} weeks to {data['weeks'][-1]} for {len(STATES)} states and the US")


if __name__ == "__main__":
    main()
