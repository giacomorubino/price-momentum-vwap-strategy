"""Draws the README charts from results/readme_*.csv. Needs matplotlib. No price data is read; the example day is simulated."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.dates as md
from matplotlib.ticker import FuncFormatter, PercentFormatter
R = Path(__file__).resolve().parent.parent; RES, IMG = R / "results", R / "docs" / "img"; BLUE, ORANGE, RED, INK, SUB, GRID = "#257de0", "#f47230", "#ec4647", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 11, "text.color": INK, "axes.labelcolor": SUB, "xtick.color": SUB, "ytick.color": SUB, "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 1, "axes.axisbelow": True, "xtick.major.size": 0, "ytick.major.size": 0, "axes.titlelocation": "left", "axes.titlesize": 12, "axes.titleweight": "bold", "lines.linewidth": 2, "lines.solid_joinstyle": "round", "savefig.dpi": 170, "savefig.facecolor": "white"})
def head(f, t, sub): f.text(.012, .985, t, fontsize=15, weight="bold", va="top"); f.text(.012, .985 - .42 / f.get_figheight(), sub, fontsize=11, color=SUB, va="top")
def save(f, n): f.savefig(IMG / n); plt.close(f); print(n)
def equity():
    d = pd.read_csv(RES / "readme_days.csv", parse_dates=["date"]); eq = 100 * np.cumprod(1 + d.net_bp / 1e4); dd = eq / np.maximum(eq.cummax(), 100) - 1; o = (d.period == "oos").to_numpy(); cut = d.date[o].iloc[0]
    f, (a, b) = plt.subplots(2, 1, figsize=(11, 6.6), sharex=True, gridspec_kw={"height_ratios": [3, 1], "hspace": .16}); f.subplots_adjust(left=.06, right=.93, top=.86, bottom=.06); head(f, "Growth of \\$100, after costs", "Noise band on QQQ, no leverage. The out-of-sample data was held back and opened once, after the rules were locked.")
    j = np.flatnonzero(o)[0]
    for ax, y in ((a, eq), (b, dd)):
        ax.plot(d.date[:j + 1], y[:j + 1], color=BLUE); ax.plot(d.date[j:], y[j:], color=ORANGE); ax.axvline(cut, color=SUB, lw=1.5, ls=(0, (4, 2.7))); ax.axvspan(cut, d.date.iloc[-1], color=ORANGE, alpha=.06, lw=0)
    b.fill_between(d.date[:j + 1], dd[:j + 1], 0, color=BLUE, alpha=.1, lw=0); b.fill_between(d.date[j:], dd[j:], 0, color=ORANGE, alpha=.1, lw=0); a.axhline(100, color="#bdbdbd", lw=1, zorder=1)
    top = eq.max() * 1.06; a.set_ylim(90, top); a.text(cut - pd.Timedelta(days=25), top * .985, "Backtest (train)", ha="right", va="top", weight="bold"); a.text(cut + pd.Timedelta(days=25), top * .985, "Out-of-sample (test)", ha="left", va="top", weight="bold")
    a.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:.0f}")); b.yaxis.set_major_formatter(PercentFormatter(1, 0)); b.set_title("Drawdown: fall from the previous peak", fontsize=11, color=SUB, weight="normal"); a.annotate(f"${eq.iloc[-1]:.0f}", (d.date.iloc[-1], eq.iloc[-1]), xytext=(8, 0), textcoords="offset points", va="center"); a.set_xlim(d.date.iloc[0], d.date.iloc[-1]); b.xaxis.set_major_locator(md.YearLocator()); b.xaxis.set_major_formatter(md.DateFormatter("%Y")); save(f, "equity_curve.png")
def coin():
    J = json.loads((RES / "readme_coin.json").read_text()); f, ax = plt.subplots(1, 2, figsize=(11, 4.5), sharex=True); f.subplots_adjust(left=.03, right=.98, top=.72, bottom=.14, wspace=.08); head(f, "The strategy against 10,000 coin-flip markets", "Each coin-flip market keeps the real size of every one-minute move but picks its direction at random.")
    C = {k: pd.read_csv(RES / f"readme_coin_{k}.csv").gross_bp for k in J}; bins = np.arange(-9, 9.01, .3)
    for a, (k, n, col) in zip(ax, (("backtest", "Backtest", BLUE), ("oos", "Out-of-sample", ORANGE))):
        h, _, _ = a.hist(C[k], bins, color="#c9ccd1", rwidth=.88); v = J[k]["strategy_gross_bp"]; a.set_ylim(0, h.max() * 1.18); a.plot([v, v], [0, h.max() * .8], color=col, lw=3); a.text(v, h.max() * .84, f"Strategy {v:+.1f}\nbeat {100*J[k]['beaten']:.1f}%" if J[k]["beaten"] < .9999 else f"Strategy {v:+.1f}\nbeat all but {round(10000*(1-J[k]['beaten']))} of 10,000" if J[k]["beaten"] < 1 else f"Strategy {v:+.1f}\nbeat all 10,000", ha="center", va="bottom"); a.set_title(n); a.set_yticks([]); a.grid(False); a.set_xlabel("Average profit per day before costs, basis points (0.01%)"); a.spines["bottom"].set_color("#bdbdbd")
    save(f, "coin_flip.png")
def example():
    r = np.random.default_rng(12); t = np.arange(391); w = lambda n: np.cumsum(r.normal(0, .028, n)); s = .012 + .75 * np.sqrt(t / 390); best = None
    for _ in range(4000):
        z = np.r_[0, w(390)] + np.interp(t, [0, 120, 300, 390], [0, .25, 1.45, 1.6]); k = np.arange(30, 361, 30); L = z[k] > s[k]
        if L.sum() == 7 and L[-7:].all() and z.min() > -.3 and z[-1] > z[180] + .5: best = z; break
    z = best; vol = 1 + 2 * ((t - 195) / 195)**2; vw = np.cumsum(z * vol) / np.cumsum(vol); e = k[z[k] > s[k]][0] + 1
    f, a = plt.subplots(figsize=(11, 4.7)); f.subplots_adjust(left=.07, right=.86, top=.80, bottom=.09); head(f, "One day, step by step", "Illustration with a simulated price path, not real data.")
    a.fill_between(t, -s, s, color="#8a8f98", alpha=.16, lw=0); a.plot(t, vw, color=SUB, lw=1.5); a.plot(t[:e + 1], z[:e + 1], color=BLUE); a.plot(t[e:], z[e:], color=ORANGE); a.scatter(k, z[k], s=22, color="white", edgecolor=INK, lw=1.1, zorder=4)
    a.scatter([e, 390], [z[e], z[390]], s=70, color=ORANGE, edgecolor="white", lw=2, zorder=5); a.annotate("Breaks out of the band:\nbuy", (e, z[e]), xytext=(-105, 48), textcoords="offset points", arrowprops=dict(arrowstyle="-", color=SUB), color=INK); a.annotate("Close: sell", (390, z[390]), xytext=(9, 0), textcoords="offset points", va="center"); a.annotate("VWAP", (390, vw[390]), xytext=(9, 0), textcoords="offset points", va="center"); a.annotate("Noise band", (390, 0), xytext=(9, 0), textcoords="offset points", va="center")
    a.text(6, s.max() * -.93, "Dots: the half-hourly checks", color=SUB); a.set_xlim(0, 390); a.set_xticks([0, 30, 90, 150, 210, 270, 330, 390], ["9:30", "10:00", "11:00", "12:00", "13:00", "14:00", "15:00", "16:00"]); a.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:+.1f}%" if v else "0%")); a.set_title("Price move since the open", fontsize=11, color=SUB, weight="normal"); save(f, "how_it_works.png")
def ftmo():
    d = pd.read_csv(RES / "readme_ftmo_replay.csv", parse_dates=["date"]); E = json.loads((RES / "readme_ftmo.json").read_text())["replay"]["events"]; f, (a, b) = plt.subplots(2, 1, figsize=(11, 7), sharex=True, gridspec_kw={"height_ratios": [1.45, 1], "hspace": .22}); f.subplots_adjust(left=.08, right=.92, top=.85, bottom=.06); head(f, "One FTMO account at a time, replayed on the out-of-sample days", "\\$100k 2-Step rules, \\$250k per trade. A new challenge is bought whenever an account is closed. One historical path, not a forecast.")
    key = d.account.astype(str) + "-" + d.phase.astype(str); seg = (key != key.shift()).cumsum(); a.axhline(-10, color=SUB, lw=1.5, ls=(0, (4, 2.7))); a.text(d.date.iloc[3], -9.6, "Loss limit -10%", color=SUB, va="bottom"); a.axhline(0, color="#bdbdbd", lw=1)
    for _, x in d.groupby(seg):
        ph = x.phase.iloc[0]; a.plot(x.date, x.balance / 1e3, color=ORANGE if ph == 3 else BLUE)
        if ph < 3: a.plot([x.date.iloc[0], x.date.iloc[-1]], [[10, 5][ph - 1]] * 2, color=SUB, lw=1.5, ls=(0, (4, 2.7)))
    for day, n, _c in E:
        t = pd.Timestamp(day)
        if "closed" in n: i = d.index[d.date == t][0]; y = d.balance[i] / 1e3; a.scatter([t], [y], marker="X", s=95, color=RED, edgecolor="white", lw=1.2, zorder=5); a.annotate("closed: broke the\n5% daily limit" if n.endswith("3") else "closed", (t, y), xytext=(14, 36) if n.endswith("3") else (9, 5), textcoords="offset points", arrowprops=dict(arrowstyle="-", color=SUB) if n.endswith("3") else None)
        if "passed" in n: a.annotate("passed" if n.endswith("1") else "funded", (t, 10 if n.endswith("1") else 5), xytext=(-6, 5), textcoords="offset points", ha="right")
    a.set_ylim(-11.5, 12.5); a.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:+.0f}%" if v else "0%")); a.set_title("Account profit at the end of each day, % of \\$100k", fontsize=11, color=SUB, weight="normal"); a.legend([plt.Line2D([], [], color=BLUE), plt.Line2D([], [], color=ORANGE), plt.Line2D([], [], color=SUB, lw=1.5, ls=(0, (4, 2.7)))], ["Challenge", "Funded", "Target or limit"], loc="lower right", bbox_to_anchor=(1, 1), ncol=3, frameon=False, borderaxespad=.1)
    b.step(d.date, d.cash / 1e3, where="post", color=ORANGE); b.axhline(0, color="#bdbdbd", lw=1); b.annotate(f"${d.cash.iloc[-1]:,.0f}", (d.date.iloc[-1], d.cash.iloc[-1] / 1e3), xytext=(8, 0), textcoords="offset points", va="center"); b.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:.0f}k" if v else "$0")); b.set_title("Cash to the trader: payouts minus challenge fees", fontsize=11, color=SUB, weight="normal"); b.set_xlim(d.date.iloc[0], d.date.iloc[-1]); b.xaxis.set_major_locator(md.MonthLocator((1, 7))); b.xaxis.set_major_formatter(md.DateFormatter("%b %Y")); save(f, "ftmo_replay.png")
for n in sys.argv[1:] or ["equity", "coin", "example", "ftmo"]: globals()[n]()