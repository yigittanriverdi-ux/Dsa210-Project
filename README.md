# Does Social Media Popularity Translate into Electoral Success?

## An Analysis of the 2023 Turkish General Elections

**Author:** Yiğit Tanrıverdi  
**Course:** DSA210

## Project Overview

This project investigates the relationship between Twitter popularity and electoral performance during the 2023 Turkish general elections. It examines whether political parties and presidential candidates with greater online popularity also received higher vote shares.

## Motivation

Social media plays an important role in political communication and election campaigns. However, online popularity may not accurately reflect voting preferences. This project aims to measure the relationship between social media indicators and official election results, and identify differences between online popularity and electoral performance.

## Research Questions

1. Is there a positive relationship between political parties' Twitter follower counts and their vote shares?
2. Is follower growth during the election campaign associated with electoral performance?
3. Is posting frequency associated with vote share?
4. Which political parties have the largest differences between their online popularity and electoral rankings?
5. How did the online popularity of presidential candidates change before, between, and after the two election rounds?

## Hypotheses

- **H0:** There is no monotonic association between pre-election Twitter follower counts and political parties' vote shares.
- **H1:** There is a positive monotonic association between pre-election Twitter follower counts and political parties' vote shares.

Follower growth and posting activity will be examined in additional analyses.

## Data Sources

- [#Secim2023 Dataset — Harvard Dataverse](https://doi.org/10.7910/DVN/QJA1ZW): Historical Twitter account information and profile statistics collected by the VIRAL Lab at Sabancı University.
- [Supreme Election Council of Türkiye (YSK)](https://www.ysk.gov.tr/): Official presidential and parliamentary election results, including vote shares.

## Scope and Methodology

The main analysis will focus on political parties with verified matching Twitter account records and official parliamentary election results. A separate descriptive analysis will compare the four first-round presidential candidates, subject to data availability. The planned social media observation period is March–June 2023, with only pre-election records used for comparisons against election outcomes.

1. Collect and inspect the datasets and verify account identities.
2. Clean missing and duplicate records and merge the datasets.
3. Calculate follower growth, posting activity, and ranking differences.
4. Perform exploratory data analysis and create visualizations.
5. Use Spearman rank correlation and a permutation test to evaluate the main hypothesis.
6. Conduct sensitivity checks and interpret the findings.

If sufficient city-level trend data are available, a regional visibility analysis may be added as an extension.

## Tools

Python, Jupyter Notebook, Pandas, NumPy, Matplotlib, Seaborn, and SciPy.

## Expected Outcomes

The project will quantify the relationship between online popularity and electoral performance, highlight differences in rankings, and discuss whether follower counts are a useful indicator of election outcomes.

## Limitations

Twitter users may not represent all voters. Following a political account does not necessarily indicate support, and automated accounts may affect follower counts. The number of matched parties may also limit statistical power. Observed associations cannot establish causation.

## Project Progress

- [x] Topic selection
- [x] Research questions and initial hypotheses
- [x] Data source identification
- [ ] Data collection and verification
- [ ] Data cleaning and feature engineering
- [ ] Exploratory data analysis
- [ ] Hypothesis testing and visualizations
- [ ] Results and discussion

## Reference

Najafi et al. (2024). *First public dataset to study 2023 Turkish general election*. Scientific Reports. [https://doi.org/10.1038/s41598-024-58006-w](https://doi.org/10.1038/s41598-024-58006-w)
