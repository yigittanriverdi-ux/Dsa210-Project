# Data collection

The data for this project comes from two sources: the course's [#Secim2023 dataset](https://doi.org/10.7910/DVN/QJA1ZW) (Harvard Dataverse) and the [official YSK election results](https://www.ysk.gov.tr/).

## Twitter trends

I selected the 12 cities covered by the city-level trends files in #Secim2023. The selected files cover March, April and May 2023, including the campaign before the first election and the period between the two presidential rounds. All 36 original archives were downloaded and checked against the MD5 values published by Harvard Dataverse.

| City | Trend lists | Before May 14 | May 15–27 |
| --- | ---: | ---: | ---: |
| Adana | 13,139 | 10,561 | 1,869 |
| Ankara | 13,158 | 10,573 | 1,881 |
| Antalya | 13,231 | 10,606 | 1,898 |
| Bursa | 13,077 | 10,532 | 1,845 |
| Diyarbakır | 13,126 | 10,526 | 1,886 |
| Eskişehir | 13,059 | 10,525 | 1,810 |
| Gaziantep | 13,110 | 10,569 | 1,817 |
| İstanbul | 13,204 | 10,589 | 1,879 |
| İzmir | 13,145 | 10,575 | 1,852 |
| Kayseri | 13,120 | 10,556 | 1,833 |
| Konya | 13,098 | 10,522 | 1,888 |
| Mersin | 13,121 | 10,561 | 1,838 |
| **Total** | **157,588** | **126,695** | **22,296** |

Every city has observations on all 92 calendar days. Four trend lists are empty. The date ranges above use the observation timestamp (`as_of`) in Türkiye local time. Both election days are excluded from the pre-election periods. These are trend observations, not counts of separate tweets or people.

City-level trend visibility will be used as a possible measure of online attention. The dataset's account-level follower numbers cannot be interpreted as city-level follower counts. Visibility can include both positive and negative attention.

## Official election results

- Parliamentary election, 14 May 2023: 300 party/independent-group rows across 12 provinces, including zero votes. Results from 18 constituencies were checked and combined into province-level counts. Only votes cast within each constituency are included, excluding overseas votes allocated to constituencies.
- Presidential election: 48 candidate-province rows for 14 May and 24 for 28 May. Vote totals were checked against the official YSK bulletins.

The vote totals and geographic units are preserved here. Vote shares and the matching of political names to Twitter trends will be calculated during the analysis.

## Files

| File | Contents |
| --- | --- |
| `cities.csv` | 12 cities and matching YSK location codes |
| `parliament.csv` | Province-level parliamentary votes and valid vote totals |
| `parliament_districts.csv` | Constituency-level parliamentary votes and valid vote totals |
| `presidential.csv` | Candidate votes, valid votes, turnout counts, and registered voters by province and round |
| `sources.csv` | Original YSK documents, dataset notebook link and SHA-256 checksums |
| `trend_files.csv` | Original Twitter archive filenames, Dataverse file IDs, download links and MD5 checksums |
| `trend_coverage.csv` | Coverage and observation counts for the 36 verified archives |

## Reproducing collection

The raw Twitter archives are retained separately. The file manifest provides a direct link to each original file, so downloading the entire #Secim2023 dataset is unnecessary.

From the repository root, with Python 3.10+ and Poppler (`pdftotext`) installed:

```bash
python scripts/collect.py
python scripts/trends.py
```

The second script downloads missing archives to `trends/` and verifies the MD5 values before rebuilding the coverage file. If Dataverse blocks automatic downloads, use the file links in `trend_files.csv` to obtain the original archives manually, then run `python scripts/trends.py /path/to/archives`.

The denominator columns in the election tables repeat for each party or candidate. They should be used per province/constituency and election round, without summing them across candidates or parties.
