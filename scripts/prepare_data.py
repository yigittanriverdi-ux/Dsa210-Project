"""Prepare the 12-city election tables. Run from the project root with Python 3.10+."""
import csv
import gzip
import hashlib
import io
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import date as calendar_date, datetime
from functools import lru_cache
from pathlib import Path
from zipfile import ZipFile
from zoneinfo import ZoneInfo

DATA = Path(__file__).resolve().parents[1] / 'data'
OUT = DATA / 'processed'
TR = ZoneInfo('Europe/Istanbul')
INDEPENDENTS = 'BAĞIMSIZLAR'
YSP = 'YEŞİLLER VE SOL GELECEK PARTİSİ'
PERIODS = {1: ('2023-03-01', '2023-05-13'), 2: ('2023-05-15', '2023-05-27')}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def read(name):
    with (DATA / (name + '.csv')).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write(name, fields, rows):
    with (OUT / (name + '.csv')).open('w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(fields.split())
        writer.writerows(rows)


def key(text):
    # The same compact form handles hashtags, Turkish characters and apostrophes.
    text = unicodedata.normalize('NFKD', text.casefold().replace('ı', 'i'))
    return ''.join(c for c in text if c.isalnum())


# Full YSK names are always searched. The patterns below add selected party aliases.
# These patterns are specific to the labels in the March-May archive.
ALIASES = {
    'ADALET VE KALKINMA PARTİSİ': r'akparti|^akp(?!inar)|akp$|akpyi',
    'CUMHURİYET HALK PARTİSİ': r'chp',
    'MİLLİYETÇİ HAREKET PARTİSİ': r'mhp',
    'BÜYÜK BİRLİK PARTİSİ': r'bbp$|^buyukbirlik$',
    'YENİDEN REFAH PARTİSİ': r'yenidenrefah|^yrp$',
    'TÜRKİYE İŞÇİ PARTİSİ': r'^tip(e|li)$|^tipsenin|^biroykemalebiroytipe$',
    'ANAVATAN PARTİSİ': r'^anap$',
    'TÜRKİYE KOMÜNİST PARTİSİ': r'^tkp$',
    'TÜRKİYE KOMÜNİST HAREKETİ': r'^tkh$',
    'HAK VE ÖZGÜRLÜKLER PARTİSİ': r'^hakpar$',
    'HALKIN KURTULUŞ PARTİSİ': r'^hkp$',
}


@lru_cache(None)
def group_labels(label):
    """Search three related names, keeping the official 2023 ballot key."""
    k = key(label)
    tags = set()
    if 'yesilsol' in k or 'yesillervesolgelecekpartisi' in k or k in ('ysp', 'yspye'):
        tags.add('ysp')
    if 'hdp' in k or 'halklarindemokratikpartisi' in k:
        tags.add('hdp')
    # Avoid matching arbitrary words beginning with "dem", e.g. Demokrasi.
    if 'demparti' in k or 'halklarinesitlikvedemokrasipartisi' in k or k == 'dem':
        tags.add('dem')
    return frozenset(tags)


def make_matcher(parties, candidates):
    check(ALIASES.keys() <= parties, 'Unexpected YSK spelling in alias list')
    names = {n: key(n) for n in (parties | candidates) - {INDEPENDENTS}}
    patterns = {n: re.compile(p) for n, p in ALIASES.items()}

    @lru_cache(None)
    def match(label):
        k = key(label)
        found = {n for n, term in names.items() if term in k}
        found.update(n for n, pattern in patterns.items() if pattern.search(k))
        if group_labels(label):
            found.add(YSP)
        if any(t in k for t in ['yesilsolparti', 'demokratiksolparti', 'yesillervesolparti']):
            found.discard('SOL PARTİ')
        if 'anavatanpartisi' in k:
            found.discard('VATAN PARTİSİ')
        return frozenset(found)
    return match


def election_rows(cities):
    parliament = read('parliament')
    president = read('presidential')
    parties = {r['party'] for r in parliament}
    candidates = {r['candidate'] for r in president}
    check(len(parties) == 25 and len(candidates) == 4, 'Unexpected names')
    records = {}
    totals = defaultdict(set)
    votes = Counter()
    district_votes = Counter()
    for r in read('parliament_districts'):
        district_votes[r['province'], r['party']] += int(r['local_votes'])
    for r in parliament + president:
        city = r['province']
        if 'party' in r:
            race, rnd, name = 'parliament', 1, r['party']
            count, total = int(r['local_votes']), int(r['valid_local_votes'])
            check(district_votes[city, name] == count, 'District mismatch')
        else:
            race, rnd, name = 'president', int(r['round']), r['candidate']
            count, total = int(r['votes']), int(r['valid_votes'])
            check(r['date'] == {1: '2023-05-14', 2: '2023-05-28'}[rnd], 'Wrong round')
        row_id = city, race, rnd, name
        check(row_id not in records and city in cities and 0 <= count <= total, str(row_id))
        records[row_id] = count, total
        totals[city, race, rnd].add(total)
        votes[city, race, rnd] += count
    for city in cities:
        for race, rnd, size in [('parliament', 1, 25), ('president', 1, 4), ('president', 2, 2)]:
            group = city, race, rnd
            check(sum(k[:3] == group for k in records) == size, str(group))
            check(totals[group] == {votes[group]} and votes[group] > 0, str(group))
    return records, parties, candidates


def read_trends(source, cities, match):
    manifest = read('trend_files')
    expected = {(c, m) for c in cities.values() for m in ('2023-03', '2023-04', '2023-05')}
    coverage = {(r['province'], r['month']): r for r in read('trend_coverage')}
    check(len(manifest) == 36 and set(coverage) == expected, 'Missing files or coverage')
    daily = defaultdict(Counter)
    labels = Counter()
    log = []
    audit = defaultdict(Counter)
    archive = ZipFile(source) if source.is_file() else None
    try:
        for item in manifest:
            filename = item['filename']
            city_code, month = filename.removesuffix('.jsons.gz').split('_')
            city = cities[city_code]
            expected.remove((city, month))
            raw = archive.read('trends/' + filename) if archive else (source / filename).read_bytes()
            check(hashlib.md5(raw, usedforsecurity=False).hexdigest() == item['harvard_md5'], filename)
            seen = {}
            counts = Counter()
            with gzip.open(io.BytesIO(raw), 'rt', encoding='utf8') as rows:
                for line in rows:
                    obj = json.loads(line)
                    stamp = datetime.fromisoformat(obj['as_of'].replace('Z', '+00:00'))
                    check(stamp.tzinfo is not None, 'Missing timezone')
                    date = stamp.astimezone(TR).date().isoformat()
                    check(date[:7] == month, 'Date outside archive')
                    topics = tuple(t['name'].strip() for t in obj['trends'] if t['name'].strip())
                    counts['raw'] += 1
                    if stamp in seen:
                        check(seen[stamp] == topics, 'Conflicting observations')
                        counts['duplicate'] += 1
                        continue
                    seen[stamp] = topics
                    if not topics:
                        counts['empty'] += 1
                        continue
                    rnd = next((n for n, (a,b) in PERIODS.items() if a <= date <= b), None)
                    if rnd is None:
                        counts['outside'] += 1
                        continue
                    counts[rnd] += 1
                    day = daily[city, rnd, date]
                    day['lists'] += 1
                    # One hit per entity in each nonempty list, even with multiple hashtags.
                    hits = set()
                    tags = set()
                    for topic in set(topics):
                        tags.update(group_labels(topic))
                        for name in match(topic):
                            labels[rnd, name, topic] += 1
                            hits.add(name)
                    day.update(hits)
                    if tags:
                        row = audit[city, rnd]
                        row.update(tags)
                        row['overlap'] += int(len(tags) > 1)
                        row['extra'] += len(tags) - 1
                        row['unique'] += 1
            baseline = coverage[city, month]
            check(counts['raw'] == int(baseline['records']) and
                  counts['empty'] == int(baseline['empty_lists']) and
                  len(seen) == int(baseline['distinct_times']), filename)
            log.append([city, month] + [counts[k] for k in ['raw','duplicate','empty','outside',1,2]])
    finally:
        if archive:
            archive.close()
    check(not expected, 'Incomplete archive set')
    return daily, labels, log, audit


def main():
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else DATA.parent / 'trends'
    cities = {r['twitter_city']: r['province'] for r in read('cities')}
    check(len(cities) == len(set(cities.values())) == 12, 'Invalid city mapping')
    records, parties, candidates = election_rows(set(cities.values()))
    match = make_matcher(parties, candidates)
    for label in ['Metin Akpınar', 'DHKP-C', 'Hatayspor', 'Demokratik Sol Parti',
                  'İnce', 'Emine Erdoğan', 'Mustafa Kemal Atatürk', '#14MartTıpBayramı']:
        check(not match(label), label)
    check(match('#YeşilSolParti') == {'YEŞİLLER VE SOL GELECEK PARTİSİ'}, 'YSP')
    for label in ['#HDP', 'DEM Parti', 'Yeşil Sol', 'Halkların Demokratik Partisi']:
        check(match(label) == {YSP}, label)
    check(match('HDP CHP') == {YSP, 'CUMHURİYET HALK PARTİSİ'}, 'Multi-party topic')
    check(not match('Demet Akalın') and not match('Demokrasi'), 'DEM false positive')
    check(match('#AKPyeOyYok') == {'ADALET VE KALKINMA PARTİSİ'}, 'AKP')
    check(match('#KemalKılıcdaroglu') == {'Kemal Kılıçdaroğlu'}, 'Candidate names')
    daily, labels, log, audit = read_trends(source, cities, match)
    totals = defaultdict(Counter)
    days = Counter()
    for (city, rnd, date), counts in daily.items():
        totals[city, rnd].update(counts)
        days[city, rnd] += 1

    merged = []
    for (city, race, rnd, name), (count, valid) in records.items():
        start, end = map(calendar_date.fromisoformat, PERIODS[rnd])
        check(days[city, rnd] == (end - start).days + 1, f'Missing day in {city}, round {rnd}')
        group = totals[city, rnd]
        n = group['lists']
        hits = group[name]
        check(0 <= hits <= n and n > 0, 'Invalid visibility count')
        if name == INDEPENDENTS:
            status, hits, visibility = 'not_applicable', '', ''
        else:
            status = 'matched' if hits else 'no_match'
            visibility = f'{100*hits/n:.6f}'
        merged.append([city, race, rnd, name, *PERIODS[rnd], count, valid,
                       f'{100*count/valid:.6f}', n, hits, visibility, status])
    OUT.mkdir(exist_ok=True)
    comparisons = []
    for (city, rnd), total in sorted(totals.items()):
        a = audit[city, rnd]
        n = total['lists']
        check(a['unique'] == total[YSP] == a['ysp'] + a['hdp'] + a['dem'] - a['extra'],
              f'Grouped count mismatch in {city}, window {rnd}')
        comparisons.append([city, rnd, n, a['ysp'], a['hdp'], a['dem'], a['overlap'],
                            a['extra'], a['unique'], f"{100*a['ysp']/n:.6f}",
                            f"{100*a['unique']/n:.6f}"])
    write('grouped_visibility', 'province window_round valid_lists ysp_lists hdp_lists dem_lists '
          'multi_label_lists extra_hits_removed unique_lists ysp_pct grouped_pct', comparisons)
    write('elections_merged', 'province election round name start_date end_date votes '
          'valid_votes vote_pct valid_lists matched_lists visibility_pct match_status', merged)
    write('cleaning_log', 'province month raw duplicate_time empty outside_windows kept_r1 kept_r2', log)
    write('matched_topics', 'window_round name topic lists_with_topic',
          [(*k,v) for k,v in sorted(labels.items())])
    # Sparse daily counts. The separate list count supplies the denominator for zero days.
    write('daily_lists', 'province window_round date valid_lists',
          [(*k, day['lists']) for k,day in sorted(daily.items())])
    write('daily_matches', 'province window_round date name matched_lists',
          [(*k, name, day[name]) for k,day in sorted(daily.items()) for name in sorted(day)
           if name != 'lists'])
    print('raw / duplicate / empty / outside / first / second:', list(map(sum, zip(*(r[2:] for r in log)))))
    print(len(merged), 'election rows', len(daily), 'city-days', len(labels), 'topic links')


if __name__ == '__main__':
    main()
