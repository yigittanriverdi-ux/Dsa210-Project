# Matching city trends with election results

[elections_merged.csv](elections_merged.csv) contains one row for each province, election, round and name in the YSK tables. The 372 rows cover 24 parties and one group of independents per province, four first-round presidential candidates and two runoff candidates. For parliament, round 1 identifies the May 14 voting date.

## Dates and cleaning

| Observation window (Türkiye time) | Days per city | Nonempty lists across 12 cities | Election |
| --- | ---: | ---: | --- |
| March 1 to May 13, 2023 | 74 | 126,691 | May 14 parliamentary and presidential elections |
| May 15 to May 27, 2023 | 13 | 22,296 | May 28 presidential runoff |

The script reads the 36 [#Seçim2023 archives](../trend_files.csv) and checks the source hashes and record counts. It uses the city attached to each archive and the local date of each list's `as_of` timestamp. From 157,588 observations, it excludes 4 empty lists and 8,597 observations on May 14 or May 28–31. All 12 cities have observations on every day in both windows.

The duplicate key is city and observation time. No duplicate keys were found. If the same list persists at different times, each observation counts because the question concerns how often a name appears on the list. Several topics mentioning the same name at the same time count once. Different names can appear together.

## How to read the columns

- `vote_pct` = 100 × votes / valid votes in the province for that election. Parliamentary counts use local votes from all constituencies in the province. The script checks these against the [district table](../parliament_districts.csv).
- `visibility_pct` = 100 × matched lists / nonempty lists in that city and window. For example, CHP appeared in 876 of Ankara's 10,572 lists before May 14, giving 8.286% visibility. Its parliamentary vote share was 1,182,971 / 3,841,560 = 30.794%.
- `matched` indicates at least one matching list. `no_match` means that the rules detected no qualifying label. The 120 such rows stay in the table. `not_applicable` marks the 12 pooled independent groups, where the matching fields are blank.

The script compares names after removing punctuation, spacing, case and diacritics. It uses full YSK names and selected party abbreviations or alternate names. It distinguishes Yeşil Sol Parti from SOL Parti and excludes false matches such as Metin Akpınar. Candidates require their full names, including in hashtags. This misses surnames, short slogans and nicknames. Name matching can still introduce errors.

City trends measure attention, including criticism. They provide no information on the residence, voting preferences or follower counts of individual users. Each city is paired with its corresponding province, whose electorate can extend beyond the city. A zero vote count is retained as recorded and does not establish whether a party fielded a list locally.

## Supporting tables

- [cleaning_log.csv](cleaning_log.csv) reconciles all observations per city and month.
- [daily_lists.csv](daily_lists.csv) gives the denominator for each city and date.
- [daily_matches.csv](daily_matches.csv) contains positive counts by name. For a covered day, an absent name has zero detected matches. The group of independents has no search rule.
- [matched_topics.csv](matched_topics.csv) shows the original labels and counts pooled across cities for each time window. A list can contain multiple labels for one name, so adding label counts can overstate visibility.

The daily files retain matches for both windows. Only the relevant ballot names enter each election in the merged file. Denominators repeat across names. Do not sum them across parties or candidates.

## Reproduce

Run from the repository root using Python 3.10+ with Europe/Istanbul time zone data. The script uses the standard library and the [original CSVs](../). Use either the saved ZIP with its trends/ folder or a directory containing the 36 original .jsons.gz files.

```bash
python scripts/prepare_data.py Secim2023_Trends_12_Cities.zip
```

Alternatively, use `python scripts/prepare_data.py trends/` after running the [collection script](../../scripts/trends.py). The script writes the five CSVs in this folder.
