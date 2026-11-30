"""Runs queries.sql, checks Q3 against the rates planted in build_db.py, and draws the chart."""
import sqlite3, math, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
NAVY, MID, GREY = "#0B1F3A", "#5B7DB1", "#D5DFEC"
db = sqlite3.connect("clinical.db")
blocks = open("queries.sql").read().split("-- Q")[1:]
q = lambda i: pd.read_sql(blocks[i - 1].split("\n", 1)[1], db)
r3, r2 = q(3), q(2)
planted = {"I50.9": .22, "J44.1": .18, "E11.9": .08, "I10": .05, "K35.8": .04, "S72.0": .06, "J18.9": .12}
rows = []
for _, r in r3.iterrows():
    n_readm = int(r.readmitted_30d); n_orig = int(r.index_stays) - n_readm   # readmission stays are also "index stays" in Q3
    p = planted[r.icd10_code]; exp = n_orig * p; sd = math.sqrt(n_orig * p * (1 - p))
    rows.append({"icd10": r.icd10_code, "index_stays": int(r.index_stays), "readmitted_30d": n_readm, "rate_pct": r.rate_pct,
                 "planted_prob_pct": 100 * p, "expected_readmissions": round(exp, 1), "z_score": round((n_readm - exp) / sd, 2)})
c = pd.DataFrame(rows); c.to_csv("check_against_planted.csv", index=False); print(c.to_string())
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": NAVY, "axes.labelcolor": NAVY, "text.color": NAVY, "xtick.color": NAVY, "ytick.color": NAVY})
fig, ax = plt.subplots(1, 2, figsize=(13, 5.4), gridspec_kw={"width_ratios": [1.15, 1]})
o = c.sort_values("rate_pct"); y = range(len(o))
ax[0].barh(list(y), o.rate_pct, color=MID, height=.62, label="Query result (Q3)")
ax[0].scatter(100 * o.expected_readmissions / o.index_stays, list(y), color=NAVY, zorder=3, s=55, marker="D", label="Expected from planted rule")
for i, v in zip(y, o.rate_pct): ax[0].text(v + .4, i + .33, f"{v:.1f}%", fontsize=10, va="center")
ax[0].set_yticks(list(y)); ax[0].set_yticklabels(o.icd10); ax[0].set_xlim(0, 24); ax[0].legend(frameon=False, loc="lower right", fontsize=10)
ax[0].set_title("30-day emergency readmission by principal diagnosis", loc="left", fontsize=12.5, fontweight="bold"); ax[0].spines[["top", "right"]].set_visible(False)
ax[0].set_xlabel("% of stays followed by an emergency stay within 30 days")
r2 = r2.sort_values("mean_los_days")
ax[1].barh(r2.name, r2.mean_los_days, color=NAVY, height=.6)
for i, v in enumerate(r2.mean_los_days): ax[1].text(v + .1, i, f"{v:.1f}", va="center", fontsize=10.5)
ax[1].set_xlim(0, 9); ax[1].set_xlabel("Mean length of stay (days)"); ax[1].spines[["top", "right"]].set_visible(False)
ax[1].set_title("Mean length of stay by department", loc="left", fontsize=12.5, fontweight="bold")
fig.text(.01, .01, "SYNTHETIC data (build_db.py, seed 7). Diamonds mark the rate planted by the generator. Independent learning exercise.", fontsize=9, color="#5a6b82")
fig.tight_layout(rect=(0, .04, 1, 1)); fig.savefig("sql_schema_chart.png", dpi=150)
