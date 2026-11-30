"""Dark-theme chart for this project. Run from this folder: python make_dark_chart.py (needs theme.py)."""
import pandas as pd, theme as T
d=pd.read_csv("check_against_planted.csv"); d["exp_pct"]=100*d.expected_readmissions/d.index_stays; d=d.sort_values("rate_pct")
f=T.fig(); T.header(f,"Project 7  |  Synthetic data","SQL result vs expected rate: 6 of 7 recovered")
ax=f.add_axes([.09,.17,.52,.59])
for i,(_,r) in enumerate(d.iterrows()):
    ex=abs(r.z_score)>2
    ax.plot([r.rate_pct,r.exp_pct],[i,i],color=T.GRID,lw=4,zorder=1)
    ax.scatter(r.exp_pct,i,s=110,color=T.MUTED,zorder=2)
    ax.scatter(r.rate_pct,i,s=170,color=T.HI if ex else T.ACC,zorder=3)
ax.set_yticks(range(len(d))); ax.set_yticklabels(d.icd10); ax.set_xlabel("30-day readmission rate, %",labelpad=4)
ax.grid(axis="y",visible=False); ax.set_ylim(-.6,len(d)-.4)
ax.scatter([],[],s=110,color=T.MUTED,label="Expected from planted rule"); ax.scatter([],[],s=170,color=T.ACC,label="SQL result"); ax.scatter([],[],s=170,color=T.HI,label="Outside 2 SD (I10)")
ax.legend(frameon=False,loc="lower right",fontsize=13,labelcolor=T.TXT)
T.big(f,.70,.80,"6 of 7","diagnosis rates match what the generator should give",T.ACC)
T.big(f,.70,.46,"I10: 3.4%","vs 4.8% expected. Reported, not hidden (z = -2.2)",T.HI)
T.footer(f,"SYNTHETIC data, 5,555 stays, generator written by me")
f.savefig("sql_schema_chart.png",dpi=150)
