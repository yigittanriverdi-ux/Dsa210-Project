"""Rebuild the descriptive tables and figures from the three processed CSVs."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
OUT = ROOT / "results"
FIGURES = ROOT / "figures"
FIGURES.mkdir(exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
elections = pd.read_csv(DATA / "elections_merged.csv")
lists = pd.read_csv(DATA / "daily_lists.csv")
hits = pd.read_csv(DATA / "daily_matches.csv")

# An independent group has no common name to look for. Retain all 24 parties,
# including zero matches, and keep the two presidential rounds separate.
assert len(elections) == 372 and elections.province.nunique() == 12
assert not elections.duplicated(["province", "election", "round", "name"]).any()
assert not lists.duplicated(["province", "date"]).any()
assert not hits.duplicated(["province", "date", "name"]).any()
assert (lists.valid_lists > 0).all()
assert np.allclose(elections.groupby(["province", "election", "round"]).vote_pct.sum(), 100)
df = elections.loc[elections.match_status != "not_applicable"].copy()
assert len(df) == 360 and df.visibility_pct.notna().all()
assert np.allclose(100 * df.matched_lists / df.valid_lists, df.visibility_pct, atol=1e-6)
assert np.allclose(100 * df.votes / df.valid_votes, df.vote_pct, atol=1e-6)

# Each province contributes one value to each summary, regardless of its population.
group = df.groupby(["election", "round", "name"])
summary = group.agg(cities=("province", "size"), cities_with_matches=("matched_lists", lambda x: (x > 0).sum()),
                    cities_with_zero_votes=("votes", lambda x: (x == 0).sum()))
for field in ["visibility_pct", "vote_pct"]:
    stats = group[field].agg(["mean", "median", "std", "min", "max"])
    summary = summary.join(stats.add_prefix(field + "_"))
assert (summary.cities == 12).all()
summary = summary.reset_index().sort_values(["election", "round", "visibility_pct_mean"],
                                             ascending=[True, True, False])
summary.to_csv(OUT / "summary.csv", index=False, float_format="%.6f")

# Rebuild each time window from daily counts. An absent match on a covered day
# counts as zero. The ballot determines which names can be compared.
def window(ballot, start, end):
    dates = pd.date_range(start, end).strftime("%Y-%m-%d")
    covered = lists[lists.date.isin(dates)]
    assert len(covered) == 12 * len(dates)
    den = covered.groupby("province").valid_lists.sum()
    num = hits[hits.date.isin(dates)].groupby(["province", "name"]).matched_lists.sum()
    part = ballot[["province", "name", "votes", "vote_pct"]].copy()
    part["valid_lists"] = part.province.map(den)
    part["matched_lists"] = num.reindex(pd.MultiIndex.from_frame(part[["province", "name"]]),
                                       fill_value=0).to_numpy()
    part["visibility_pct"] = 100 * part.matched_lists / part.valid_lists
    assert part.visibility_pct.between(0, 100).all()
    return part


leaders, windows = [], []
for (race, rnd), ballot in df.groupby(["election", "round"]):
    end = ballot.end_date.iloc[0]
    starts = [ballot.start_date.iloc[0], "2023-05-01", "2023-05-07"] if rnd == 1 else ["2023-05-15", "2023-05-21"]
    for start in starts:
        panel = window(ballot, start, end)
        if start == starts[0]:
            assert panel.matched_lists.eq(ballot.matched_lists).all()
            assert panel.valid_lists.eq(ballot.valid_lists).all()
        for city, g in panel.groupby("province"):
            top_trend = g[g.matched_lists == g.matched_lists.max()]
            top_vote = g[g.votes == g.votes.max()]
            # Never resolve a tie by taking the first row in the input.
            assert len(top_trend) == len(top_vote) == 1, (city, start, race)
            a, b = top_trend.iloc[0], top_vote.iloc[0]
            leaders.append([race, rnd, city, start, end, a.valid_lists, a["name"],
                            a.visibility_pct, b["name"], b.vote_pct, a["name"] == b["name"]])
        for name, g in panel.groupby("name"):
            windows.append([race, rnd, start, end, len(pd.date_range(start, end)), name,
                            g.visibility_pct.mean(), g.visibility_pct.median(), (g.matched_lists > 0).sum()])

leaders = pd.DataFrame(leaders, columns="election round province start end valid_lists visibility_leader visibility_pct vote_leader vote_pct same_leader".split())
windows = pd.DataFrame(windows, columns="election round start end days name mean_visibility_pct median_visibility_pct cities_with_matches".split())
leaders.to_csv(OUT / "leaders.csv", index=False, float_format="%.6f")
windows.to_csv(OUT / "windows.csv", index=False, float_format="%.6f")

AK = "ADALET VE KALKINMA PARTİSİ"
CHP = "CUMHURİYET HALK PARTİSİ"
short = {AK: "AK Parti", CHP: "CHP", "İYİ PARTİ": "İYİ Parti",
         "YEŞİLLER VE SOL GELECEK PARTİSİ": "YSP / HDP / DEM",
         "YENİDEN REFAH PARTİSİ": "Yeniden Refah", "TÜRKİYE İŞÇİ PARTİSİ": "TİP",
         "MİLLİYETÇİ HAREKET PARTİSİ": "MHP"}
ink, teal, orange, grey = "#142F46", "#00796E", "#BA4C22", "#455D71"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": ink,
                     "xtick.color": grey, "ytick.color": ink, "axes.spines.top": False,
                     "axes.spines.left": False, "axes.spines.bottom": False, "axes.spines.right": False})


def style(ax, ticks):
    ax.tick_params(length=0, pad=8)
    ax.set_xticks(ticks)
    ax.set_xlim(0, max(ticks))
    ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#E2E9EF")


def save(fig, filename):
    fig.savefig(FIGURES / filename, dpi=145, facecolor="white")
    plt.close(fig)


# Each line joins the lowest and highest city values. The dot is the city median.
fig, axes = plt.subplots(1, 2, figsize=(11, 5.35))
fig.subplots_adjust(left=.18, right=.96, bottom=.19, top=.73, wspace=.18)
fig.text(.035, .90, "How much did the 12 cities differ?", fontsize=19, weight="bold")
fig.text(.035, .825, "Parliamentary election   /   Seven most visible parties, ordered by mean visibility", color=grey)
parties = summary.query("election == 'parliament'").head(7)
for i, (field, title, color) in enumerate([("visibility_pct", "City trend visibility", teal),
                                           ("vote_pct", "Provincial vote share", orange)]):
    ax = axes[i]
    y = np.arange(len(parties))
    style(ax, np.arange(0, 71, 10))
    ax.set_title(title, loc="left", weight="bold", color=color, pad=13, fontsize=12)
    ax.hlines(y, parties[field+"_min"], parties[field+"_max"], lw=3, color=color, alpha=.62)
    ax.scatter(parties[field+"_median"], y, s=26, color=color, zorder=3)
    ax.set_yticks(y, [short.get(n,n) for n in parties.name] if i == 0 else [""]*len(y))
    ax.set_ylim(6.55, -.55)
fig.text(.035, .075, "Lines show the full range. Dots mark the median. Trends cover March 1 to May 13, 2023.", color=grey, fontsize=10)
fig.text(.035, .025, "YSP / HDP / DEM combines online mentions. Its vote share uses only the Yeşil Sol Parti ballot line.", color=grey, fontsize=10)
save(fig, "city_ranges.png")

# Compare two pre-election windows on the same horizontal scale.
fig, axes = plt.subplots(1, 2, figsize=(11, 6.45))
fig.subplots_adjust(left=.145, right=.955, bottom=.16, top=.71, wspace=.17)
fig.text(.035,.915,"Which party appeared more often?",fontsize=19,weight="bold")
fig.text(.035,.85,"Share of city trend lists mentioning each party before the May 14 parliamentary election", color=grey)
for x, label, color in [(.036,"●  AK Parti",teal),(.16,"◆  CHP",orange)]:
    fig.text(x,.79,label,color=color,weight="bold")
ballot = df[df.election == "parliament"]
for i, (start, title) in enumerate([("2023-03-01","March 1 – May 13   ·   74 days"), ("2023-05-07","May 7 – 13   ·   7 days")]):
    ax = axes[i]
    p = window(ballot, start, "2023-05-13").pivot(index="province", columns="name", values="visibility_pct")
    y = np.arange(len(p))
    style(ax, np.arange(0, 26, 5))
    ax.set_title(title, fontsize=11, weight="bold", pad=11)
    ax.plot([p[AK].to_numpy(), p[CHP].to_numpy()], [y-.12, y+.12], color="#BAC9D4", lw=1.6)
    for name,color,marker in [(AK,teal,"o"), (CHP,orange,"D")]:
        ax.scatter(p[name], y + (-.12 if name==AK else .12), color=color, marker=marker, s=34, zorder=3)
    ax.set_yticks(y, p.index if i==0 else [""]*len(y))
    ax.set_ylim(11.6,-.6)
fig.text(.035,.038,"The final week is part of the longer window. A single list can mention both parties.",fontsize=10,color=grey)
save(fig, "time_windows.png")
