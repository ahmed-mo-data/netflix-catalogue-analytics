"""Cinematic dark figures for the Netflix catalogue dashboard."""
import json, os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.colors import LinearSegmentedColormap

FIG = "figures"; os.makedirs(FIG, exist_ok=True)
A = json.load(open("data/processed/aggregates.json"))

BG = "#0B0B0F"; PANEL = "#12151C"; INK = "#E9EBF2"; MUTE = "#7E8698"
RED = "#E50914"; GOLD = "#F5C518"; TEAL = "#46D9C4"

for f in os.listdir("assets/fonts"):
    fm.fontManager.addfont(os.path.join("assets/fonts", f))
plt.rcParams.update({
    "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG,
    "text.color": INK, "axes.labelcolor": MUTE, "xtick.color": MUTE, "ytick.color": MUTE,
    "font.family": "Inter", "axes.edgecolor": "#22262F", "axes.linewidth": 0.8,
    "figure.dpi": 200, "savefig.dpi": 200,
})

def clean(ax, xgrid=False, ygrid=True):
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(False)
    if ygrid:
        ax.yaxis.grid(True, color="#1B1F29", lw=0.9, zorder=0)
    if xgrid:
        ax.xaxis.grid(True, color="#1B1F29", lw=0.9, zorder=0)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, labelsize=9)

def save(fig, name, transparent=False):
    fig.savefig(f"{FIG}/{name}", bbox_inches="tight", pad_inches=0.12,
                transparent=transparent)
    plt.close(fig)
    print("ok", name)

# ---------------------------------------------------------------- 1. growth
by_year = {int(float(k)): v for k, v in A["by_year_added"].items()}
years = [y for y in sorted(by_year) if y >= 2014]
mv = [by_year[y] for y in years]
ty = A["by_type_year_added"]
movies = [ty.get("Movie", {}).get(str(float(y)), 0) for y in years]
shows = [ty.get("TV Show", {}).get(str(float(y)), 0) for y in years]

fig, ax = plt.subplots(figsize=(7.6, 2.9))
x = np.arange(len(years))
ax.stackplot(x, movies, shows, colors=[RED, "#6B1016"], alpha=1.0, linewidth=0)
ax.plot(x, np.array(movies) + np.array(shows), color="#FF5B62", lw=1.6, alpha=0.9)
clean(ax, ygrid=True)
ax.set_xticks(x); ax.set_xticklabels(years, fontsize=11)
ax.set_yticks([])
for i, (m, s) in enumerate(zip(movies, shows)):
    if i in (len(years) - 3, len(years) - 2):
        ax.annotate(f"{int(m+s):,}", (i, m + s), textcoords="offset points", xytext=(0, 7),
                    ha="center", fontsize=11, color=INK, fontweight="bold")
ax.set_xlim(-0.4, len(years) - 0.4)
ax.set_ylim(0, max(np.array(movies) + np.array(shows)) * 1.22)
ax.text(0, max(np.array(movies)+np.array(shows))*1.16, "MOVIES", color=RED, fontsize=8.5, fontweight="bold")
ax.text(0.85, max(np.array(movies)+np.array(shows))*1.16, "TV SHOWS", color="#8E1B22", fontsize=8.5, fontweight="bold")
save(fig, "growth.png", transparent=True)

# ---------------------------------------------------------------- 2. genres
g = list(A["top_genres"].items())[:10][::-1]
labels = [k for k, _ in g]; vals = [v for _, v in g]
fig, ax = plt.subplots(figsize=(4.4, 3.0))
y = np.arange(len(vals))
cols = [RED if v == max(vals) else "#5A1216" for v in vals]
bars = ax.barh(y, vals, color=cols, height=0.62, zorder=3)
for b, v in zip(bars, vals):
    ax.text(v + max(vals) * 0.02, b.get_y() + b.get_height() / 2, f"{v:,}",
            va="center", fontsize=10.5, color=INK)
ax.set_yticks(y); ax.set_yticklabels(labels, fontsize=10.5, color="#B9BFCC")
ax.set_xticks([]); clean(ax, ygrid=False)
ax.set_xlim(0, max(vals) * 1.18)
save(fig, "genres.png", transparent=True)

# ---------------------------------------------------------------- 3. countries
c = list(A["top_countries"].items())[:10][::-1]
cl = [k for k, _ in c]; cv = [v for _, v in c]
fig, ax = plt.subplots(figsize=(4.6, 3.0))
y = np.arange(len(cv))
ax.hlines(y, 0, cv, color="#2A2F3C", lw=1.4, zorder=2)
ax.scatter(cv, y, s=64, color=GOLD, zorder=4, edgecolors=BG, linewidths=1.2)
for yy, v in zip(y, cv):
    ax.text(v + max(cv) * 0.03, yy, f"{v:,}", va="center", fontsize=10.5, color=INK)
ax.set_yticks(y); ax.set_yticklabels(cl, fontsize=10.5, color="#B9BFCC")
ax.set_xticks([]); clean(ax, ygrid=False)
ax.set_xlim(0, max(cv) * 1.22)
save(fig, "countries.png", transparent=True)

# ---------------------------------------------------------------- 4. ratings donut
r = list(A["ratings"].items())[:5]
other = sum(v for k, v in list(A["ratings"].items())[5:])
r.append(("Other", other))
vals = [v for _, v in r]
cols = [RED, "#8E1B22", GOLD, TEAL, "#3A4152", "#232838"]
fig, ax = plt.subplots(figsize=(3.0, 2.7))
w, _ = ax.pie(vals, colors=cols, startangle=90, counterclock=False,
              wedgeprops=dict(width=0.34, edgecolor=BG, linewidth=2.4))
ax.text(0, 0.12, f"{sum(vals):,}", ha="center", fontsize=17, color=INK, fontweight="bold")
ax.text(0, -0.2, "TITLES", ha="center", fontsize=7.5, color=MUTE)
ax.text(0, -1.42, "  ·  ".join([f"{k} {v/sum(vals)*100:.0f}%" for k, v in r[:3]]),
        ha="center", fontsize=9.4, color="#B9BFCC")
save(fig, "ratings.png", transparent=True)

# ---------------------------------------------------------------- 5. runtime
m = pd.Series({int(float(k)): v for k, v in A["minutes_hist"].items()}).sort_index()
m = m[(m.index >= 40) & (m.index <= 200)]
fig, ax = plt.subplots(figsize=(4.4, 2.4))
ax.fill_between(m.index, m.values, color=TEAL, alpha=0.22, linewidth=0)
ax.plot(m.index, m.values, color=TEAL, lw=1.6)
med = A["kpi"]["median_movie_minutes"]
ax.axvline(med, color=GOLD, lw=1.1, ls=(0, (3, 3)))
ax.annotate(f"median {med:.0f} min", (med, max(m.values) * 0.92), textcoords="offset points",
            xytext=(6, 0), fontsize=9.6, color=GOLD)
ax.set_yticks([]); clean(ax, ygrid=False)
ax.set_xticks([60, 90, 120, 150, 180]); ax.tick_params(labelsize=10)
save(fig, "runtime.png", transparent=True)
print("done")
