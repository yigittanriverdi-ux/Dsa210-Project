"""Rebuild the province register and YSK tables. Python 3.10+ and Poppler."""
import csv
import hashlib
import json
import re
import subprocess
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".cache"
DATA = ROOT / "data"
CACHE.mkdir(exist_ok=True)
DATA.mkdir(exist_ok=True)
SOURCES = []
VIRAL = "https://raw.githubusercontent.com/ViralLab/Secim2023_Dataset/15acfc24a56a0d36e4a0b23d1a219611b8e1561b/notebooks/data_analysis.ipynb"
BULLETINS = {14:"https://ysk.gov.tr/doc/dosyalar/docs/14%20May%C4%B1s%202023%20Cumhurba%C5%9Fkan%C4%B1%20ve%2025.%20D%C3%B6nem%20MV%20Genel%20Se%C3%A7imleri%20%C4%B0statistikleri.pdf",
             28:"https://ysk.gov.tr/doc/dosyalar/docs/28%20May%C4%B1s%202023%20Cumhurba%C5%9Fkan%C4%B1%20Se%C3%A7imi%202.%20Oylama%20B%C3%BClteni.pdf"}
YSK = "https://ysk.gov.tr/doc/dosyalar/docs/14Mayis2023/KesinSecimSonuclari/"

def obtain(filename, url):
    path = CACHE / filename
    if not path.exists():
        with urllib.request.urlopen(url, timeout=90) as response:
            payload = response.read()
        if filename.endswith('.pdf') and not payload.startswith(b'%PDF'):
            raise ValueError(f"Expected PDF at {url}")
        if filename.endswith('.ipynb'):
            json.loads(payload)
        path.write_bytes(payload)
    SOURCES.append([filename, url, hashlib.sha256(path.read_bytes()).hexdigest()])
    return path

def pdf(filename, url):
    return subprocess.check_output(["pdftotext", "-layout", str(obtain(filename,url)), "-"], encoding="utf8")

def save(name, header, rows):
    with (DATA / (name+".csv")).open("w",encoding="utf8",newline="") as out:
        writer = csv.writer(out,lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)

def number(x):
    return int(x.replace(".",""))

def collect():
    notebook = json.loads(obtain("data_analysis.ipynb", VIRAL).read_bytes())
    log = "".join(notebook["cells"][2]["outputs"][0]["text"])
    locations = sorted(set(re.findall(r"trends/([^/]+?)_\d{4}-\d{2}\.jsons\.gz",log)) - {"Turkey"})
    assert len(locations)==12
    cities = {x:{"Istanbul":"İstanbul","Izmir":"İzmir"}.get(x,x) for x in locations}
    keys = {x:x.replace("i","İ").upper() for x in cities.values()}
    slugs = {x:k.translate(str.maketrans("İŞĞÇÖÜ","ISGCOU")) for x,k in keys.items()}
    save("cities","twitter_city province ysk_key",[[x,c,slugs[c]] for x,c in cities.items()])
    results = []
    for day, url in BULLETINS.items():
        text = pdf(f"{day}.pdf",url)
        block = text.rsplit("Adayların İllere Göre Aldıkları Oy Sayıları",1)[1].split('TOPLAM',1)
        candidates = ["Recep Tayyip Erdoğan","Muharrem İnce","Kemal Kılıçdaroğlu","Sinan Oğan"] if day==14 else ["Recep Tayyip Erdoğan","Kemal Kılıçdaroğlu"]
        width = len(candidates)
        national = [number(v) for v in block[1].splitlines()[0].split()]
        votes = {}
        for line in block[0].splitlines():
            row = line.split()
            if len(row)==width+1 and all(re.fullmatch(r"[0-9.]+",v) for v in row[1:]):
                votes[row[0]] = [number(v) for v in row[1:]]
        assert len(votes)==81 and list(map(sum,zip(*votes.values())))==national
        turnout = text.rsplit("İllere Göre Cumhurbaşkanı Seçimine Katılım Oranları",1)[1].split("TOPLAM")[0]
        for c,k in keys.items():
            m = re.search(r"\b"+k+r"\s+([0-9.]+)\s+([0-9.]+)",turnout)
            registered, cast = map(number,m.groups())
            valid = sum(votes[k])
            assert 0 < valid <= cast <= registered
            for name,v in zip(candidates,votes[k]):
                results.append([c,f"2023-05-{day}",day//14,name,v,valid,cast,registered])
    save("presidential","province date round candidate votes valid_votes ballots_cast registered",results)
    districts, parties = [], []
    for c,key in slugs.items():
        count = {"ANKARA":3,"BURSA":2,"ISTANBUL":3,"IZMIR":2}.get(key,1)
        total = Counter()
        for i in range(1,count+1):
            label = key if count==1 else f"{key}-{i}"
            text = pdf(label+".pdf",YSK+label+".pdf")
            valid = number(re.search(r"GEÇERLİ OY SAYISI\s+([0-9.]+)",text)[1])
            part = text.split("ÇEVRE OYU",1)[1].split("KAZANDIKLARI",1)[0]
            rows = {}
            for line in part.splitlines():
                fields = line.strip().rsplit(None,3)
                if len(fields)!=4 or not re.fullmatch(r"[0-9.]+",fields[1]):
                    continue
                name = " ".join(fields[0].split())
                local, abroad, combined = map(number,fields[1:])
                assert local + abroad == combined and name not in rows
                rows[name] = local
                districts.append([c,label,name,local,valid])
            assert sum(rows.values())==valid and len(rows)==25, (label, sum(rows.values()),valid,len(rows))
            total.update(rows)
        assert len(total)==25
        for name,v in total.items():
            parties.append([c,name,v,sum(total.values())])
    assert len(results)==72 and len(districts)==450 and len(parties)==300
    save("parliament_districts","province constituency party local_votes valid_local_votes",districts)
    save("parliament","province party local_votes valid_local_votes",parties)
    save("sources","filename url sha256",SOURCES)
    print("Verified 12 provinces, 18 constituencies, 300 parliamentary and 72 presidential rows.")

if __name__=="__main__":
    collect()
