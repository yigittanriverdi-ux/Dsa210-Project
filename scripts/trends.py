"""Check the 36 #Secim2023 archives and summarize observation times."""
import csv
import gzip
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path
from urllib.request import urlopen
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
TR = ZoneInfo("Europe/Istanbul")

def read_csv(name):
    with (DATA / name).open(encoding="utf8") as f:
        return list(csv.DictReader(f))

def inspect(path, month):
    times = set()
    records = empty = 0
    with gzip.open(path, "rt", encoding="utf8") as f:
        for line in f:
            row = json.loads(line)
            topics = row["trends"]
            if not isinstance(topics, list) or any(not isinstance(x["name"],str) for x in topics):
                raise ValueError(f"Check topic names in {path}")
            records += 1
            empty += int(not topics)
            stamp = datetime.fromisoformat(row["as_of"].replace("Z","+00:00"))
            if stamp.tzinfo is None:
                raise ValueError("Missing timezone")
            times.add(stamp.astimezone(TR))
    days = [t.date().isoformat() for t in times]
    before = sum("2023-03-01" <= d < "2023-05-14" for d in days)
    between = sum("2023-05-15" <= d < "2023-05-28" for d in days)
    within = {d for d in days if d.startswith(month)}
    if not within:
        raise ValueError(f"No observations in {month}")
    return [records, empty, len(times), len(within), min(times).isoformat(),
            max(times).isoformat(), before, between]

def main():
    folder = Path(sys.argv[1]) if len(sys.argv)>1 else ROOT / "trends"
    folder.mkdir(exist_ok=True,parents=True)
    sources = read_csv("trend_files.csv")
    cities = {r["twitter_city"]:r["province"] for r in read_csv("cities.csv")}
    expected = {f"{c}_2023-0{m}.jsons.gz" for c in cities for m in (3,4,5)}
    if len(sources)!=36 or {r["filename"] for r in sources} != expected:
        raise ValueError("Expected exactly 12 cities and three monthly files per city.")
    coverage = []
    for r in sources:
        name = r["filename"]
        path = folder / name
        if not path.exists():
            with urlopen(r["url"],timeout=90) as response:
                payload = response.read()
        else:
            payload = path.read_bytes()
        if hashlib.md5(payload,usedforsecurity=False).hexdigest() != r["harvard_md5"]:
            raise ValueError("File does not match Harvard Dataverse: "+name)
        if not path.exists():
            path.write_bytes(payload)
        city, date = name.split("_")
        month = date[:7]
        coverage.append([cities[city],month,*inspect(path,month)])
    with (DATA/"trend_coverage.csv").open("w",encoding="utf8",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow("province month records empty_lists distinct_times observed_days first_local last_local before_round1 between_rounds".split())
        writer.writerows(coverage)
    print("Verified",len(coverage),"monthly archives.")
if __name__=="__main__":
    main()
