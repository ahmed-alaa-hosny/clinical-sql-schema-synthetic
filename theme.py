"""Shared dark navy theme for all portfolio visuals."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
NAVY="#0B1F3A"; CARD="#13305C"; TXT="#FFFFFF"; MUTED="#9FB3CE"; GRID="#27456F"; ACC="#7FB0F0"; HI="#FFB84D"
plt.rcParams.update({"font.family":"Noto Sans","figure.facecolor":NAVY,"axes.facecolor":NAVY,"savefig.facecolor":NAVY,
 "text.color":TXT,"axes.labelcolor":MUTED,"xtick.color":MUTED,"ytick.color":MUTED,"axes.edgecolor":GRID,
 "axes.spines.top":False,"axes.spines.right":False,"axes.spines.left":False,"axes.grid":True,"axes.axisbelow":True,
 "grid.color":GRID,"grid.linewidth":.8,"xtick.labelsize":15,"ytick.labelsize":15,"axes.labelsize":14})
def fig(w=12,h=6.27):
    f=plt.figure(figsize=(w,h),dpi=100); return f
def header(f,kicker,title):
    f.text(.05,.935,kicker.upper(),color=ACC,fontsize=13,fontweight="bold",va="top")
    f.text(.05,.885,title,color=TXT,fontsize=25,fontweight="bold",va="top")
def footer(f,src):
    f.text(.05,.03,src,color=MUTED,fontsize=11,va="bottom")
    f.text(.95,.03,"Independent learning exercise",color=MUTED,fontsize=11,va="bottom",ha="right")
import textwrap
def big(f,x,y,num,label,color=TXT,w=27):
    label=textwrap.fill(label,w)
    f.text(x,y,num,color=color,fontsize=44,fontweight="bold",va="top")
    f.text(x,y-.15,label,color=MUTED,fontsize=15,va="top")
