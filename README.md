# Social Media Popularity and Electoral Success in the 2023 Turkish Elections

**Yiğit Tanrıverdi | DSA210**

## Motivation

During elections, political parties and candidates receive a lot of attention on social media. I am interested in whether this attention is also reflected in election results. For example, does a party with more Twitter followers actually receive more votes?

I chose the 2023 Turkish elections to explore this question using real social media data and official election results.

## Research Questions

- Is there a relationship between the number of Twitter followers a political party has and its vote share?
- Do parties that gain more followers during the campaign perform better in the election?
- Is the frequency of Twitter posts related to election results?
- Which parties show the biggest differences between their Twitter rankings and actual election rankings?
- How did the popularity of presidential candidates change between the two rounds?

## Data Sources

| Dataset | Information to be used |
| --- | --- |
| [#Secim2023 – Harvard Dataverse](https://doi.org/10.7910/DVN/QJA1ZW) | Twitter account information, follower counts, and posting activity |
| [YSK – Official Election Results](https://www.ysk.gov.tr/) | Vote counts and vote shares for political parties and presidential candidates |

I plan to use Twitter data from March to June 2023. For comparisons with election results, I will use data collected before each election date.

The main analysis will include parliamentary parties for which both Twitter statistics and official vote results are available. I also plan to examine the four presidential candidates separately. Depending on the available data, I may compare political visibility across cities as an additional part of the project.

## Hypotheses

My main hypothesis focuses on the relationship between follower counts before the election and the vote shares of political parties.

- **H0:** There is no monotonic relationship between Twitter follower counts and vote shares (Spearman's rho = 0).
- **H1:** Parties with more Twitter followers tend to receive higher vote shares (Spearman's rho > 0).

I will also explore follower growth and posting frequency to see whether they are related to election performance.

## Methodology

1. **Data preparation:** Identify the relevant political accounts, clean the Twitter data, and match them with the official election results.
2. **Exploratory data analysis:** Compare follower counts, follower growth, posting frequency, and vote shares using graphs and summary statistics.
3. **Statistical analysis:** Use Spearman correlation and a permutation test to examine the main hypothesis.
4. **Comparison:** Identify differences between Twitter rankings and election rankings, and check whether the results change when the largest parties are excluded.
5. **Discussion:** Interpret the findings and consider the limitations of the data.

The number of parties included will depend on the available account records. Since there are only four first-round presidential candidates, that part will mainly consist of descriptive comparisons.

## Tools

The analysis will be carried out in Python using Pandas, NumPy, Matplotlib, Seaborn, and SciPy. The code and results will be shared in a Jupyter Notebook.

## Limitations

Twitter followers do not necessarily represent actual voters. People can follow multiple parties, and automated accounts can affect follower counts. Any relationship found in this study will therefore be interpreted carefully, without assuming that social media popularity causes election success.

## Project Status

- [x] Choose a topic and identify data sources
- [x] Define research questions and hypotheses
- [ ] Collect and clean data
- [ ] Explore and visualize the data
- [ ] Test the hypotheses
- [ ] Discuss the results

## Reference

Najafi et al. (2024). *First public dataset to study 2023 Turkish general election*. Scientific Reports. [Read the paper](https://doi.org/10.1038/s41598-024-58006-w)
