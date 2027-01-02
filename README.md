# Does Twitter visibility reflect electoral success?

**Yiğit Tanrıverdi · DSA210 · Türkiye’s 2023 elections**

I wanted to see whether the party that appeared most often in a city’s Twitter trends also received the most votes there. In the weeks before the May 14 election, AK Parti led the trends in all 12 cities I studied. It came first in the parliamentary vote in seven of them.

That made me wonder how much the local trends could tell me. **Did the same party receive a larger share of the vote in places where it appeared more often?**

## Research questions

- How closely does each party’s Twitter visibility track its vote share across provinces?
- Does the ranking change if I look only at the last week before the election?
- How did the two presidential finalists’ visibility change between rounds?

## Data and preparation

I used city trend lists from [#Seçim2023](https://doi.org/10.7910/DVN/QJA1ZW) and [official election results from YSK](data/sources.csv). I matched each city with the province of the same name.

I checked the data for duplicates, removed empty lists and kept only the days before each vote. I standardized party names and abbreviations, then [merged the trend data with the election results](data/processed/elections_merged.csv).

**Twitter visibility** measures how often a party or candidate appeared in a city’s trend lists. I counted each name once per list, even if several hashtags mentioned it. A list can mention more than one party, so visibility percentages don’t have to add up to 100%. Criticism counts as a mention too.

I grouped YSP, HDP and DEM Parti mentions under one label and used Yeşil Sol Parti’s official vote count. For presidential candidates, I searched for full names.

**Vote share** is the percentage of valid votes a party or candidate received in a province. I combined constituencies within each province and used only the votes cast locally.

## Exploratory results

### Did the last week look different?

| Period | Most visible party | Provinces where the same party led the vote |
| --- | --- | ---: |
| March 1–May 13 | AK Parti in all 12 cities | 7 of 12 |
| May 1–13 | AK Parti in all 12 cities | 7 of 12 |
| May 7–13 | CHP in 11 cities and AK Parti in İstanbul | 5 of 12 |

![AK Parti and CHP visibility over the full period and the final week](figures/time_windows.png)

İstanbul was the only city where AK Parti stayed ahead in the last week. The difference was just one trend list.

### How much did visibility vary across cities?

![Ranges and medians of visibility and vote share for the seven most visible parties](figures/city_ranges.png)

CHP appeared in 8–9% of trend lists in each city, but its vote share ranged from about 8% to 41%. It appeared most often in İstanbul and received its highest vote share in İzmir.

### What changed between the presidential rounds?

I compared the same number of days before each round and gave each city equal weight. The table shows how often each finalist’s full name appeared in the trend lists.

| Candidate | May 1–13 | May 15–27 |
| --- | ---: | ---: |
| Recep Tayyip Erdoğan | 0.16% | 3.27% |
| Kemal Kılıçdaroğlu | 5.91% | 17.92% |

Both names appeared more often before the runoff. The dates matter here. When I included March and April in the first period, Erdoğan’s average rose to 5.41%, reversing the comparison. Using full names also leaves out trends that mention only a surname.

## Hypothesis and planned test

- **H₀** — A party’s visibility and vote share have no monotonic relationship across provinces.
- **H₁** — A party tends to receive a higher vote share where it appears more often.

I’ll use Spearman’s rank correlation to compare the two rankings for each party. I’ll use a permutation test and adjust for testing multiple parties. I’ll skip parties with no variation in either measure because their rank correlation is undefined.

## Results tables

[Summary statistics](results/summary.csv) · [City leaders](results/leaders.csv) · [Time periods](results/windows.csv)

## Reference

Najafi et al. (2024). [First public dataset to study 2023 Turkish general election](https://doi.org/10.1038/s41598-024-58006-w). *Scientific Reports*.
