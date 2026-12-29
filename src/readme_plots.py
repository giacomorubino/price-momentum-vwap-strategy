"""Draws the README charts from results/*.csv in the style of LSEG Workspace's dark charts. Needs matplotlib. No price data is read.
Colours and layout follow LSEG's public Element Framework chart examples. Figtree (open licence) stands in for LSEG's own typeface, which is licensed for LSEG products only."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.dates as md
from matplotlib import font_manager as fm
from matplotlib.colors import LinearSegmentedColormap, to_rgba
from matplotlib.offsetbox import AnchoredOffsetbox, HPacker, TextArea, VPacker
R = Path(__file__).resolve().parent.parent; RES, IMG = R / "results", R / "docs" / "img"
for f in (R / "assets" / "fonts").glob("*.ttf"): fm.fontManager.addfont(f)
FRAME, PANEL, GRID, EDGE, TXT, DIM, WHITE = "#0d0d0d", "#1a1a1a", "#292929", "#404040", "#cccccc", "#999999", "#ffffff"
BLUE, ORANGE, GREEN, AMBER, RED = "#6678ff", "#ff5000", "#00c389", "#ffc800", "#f5475b"
plt.rcParams.update({"font.family": "Figtree", "font.size": 11, "text.color": TXT, "figure.facecolor": FRAME, "savefig.facecolor": FRAME, "axes.facecolor": PANEL, "axes.edgecolor": EDGE, "axes.linewidth": .8, "axes.grid": True, "grid.color": GRID, "grid.linewidth": .8, "axes.axisbelow": True, "xtick.color": DIM, "ytick.color": DIM, "xtick.labelcolor": TXT, "ytick.labelcolor": TXT, "xtick.major.size": 0, "ytick.major.size": 4, "ytick.major.width": .8, "lines.linewidth": 1.5, "lines.solid_joinstyle": "round", "savefig.dpi": 200, "axes.unicode_minus": False})
usd = lambda v: f"{'-' if v < 0 else ''}${abs(v):,.0f}"
def sheet(h, title, sub, **k):
    """Dark frame with a header strip, like a Workspace chart window."""
    f = plt.figure(figsize=(11, h)); f.text(.018, 1 - .26 / h, title, color=WHITE, fontsize=13.5, weight=600, va="center"); f.text(.018, 1 - .55 / h, sub, color=DIM, fontsize=10.5, va="center"); return f, 1 - .82 / h
def right(a, fmt):
    a.yaxis.tick_right(); a.yaxis.set_label_position("right"); a.yaxis.set_major_formatter(lambda v, _: fmt(v)); [a.spines[s].set_visible(False) for s in ("left", "top")]; a.margins(x=0)
def tag(a, y, text, col, ink=WHITE, dotted=True, dy=0):
    """Last-value label on the right axis, with the dotted line that LSEG charts run across the panel."""
    if dotted: a.axhline(y, color=col, lw=.9, ls=(0, (1.5, 2)), zorder=2)
    a.annotate(text, (1, y), xycoords=("axes fraction", "data"), xytext=(5, dy), textcoords="offset points", va="center", ha="left", color=ink, fontsize=10.5, weight=600, zorder=9, annotation_clip=False, bbox=dict(boxstyle="square,pad=.32", fc=col, ec="none"))
def legend(a, rows, loc="upper left"):
    """Name : value pairs, value in the series colour."""
    z = [HPacker(children=[TextArea(n + "  ", textprops=dict(color=TXT if v else WHITE, fontsize=10.5 if v else 11.5, weight=400 if v else 600)), TextArea(v, textprops=dict(color=c, fontsize=10.5, weight=600))], pad=0, sep=0) for n, v, c in rows]; o = AnchoredOffsetbox(loc, child=VPacker(children=z, pad=0, sep=4), frameon=True, pad=.45, borderpad=.5, prop=dict(size=10.5)); o.patch.set(fc=PANEL, ec="none", alpha=.86, boxstyle="square,pad=0"); o.set_zorder(8); a.add_artist(o)
def fade(a, x, y, col, base, top=.42):
    """Gradient under a line, strongest at the top of the panel."""
    lo, hi = a.get_ylim(); xn = md.date2num(x) if np.issubdtype(np.asarray(x).dtype, np.datetime64) else np.asarray(x, float); c = LinearSegmentedColormap.from_list("g", [to_rgba(col, 0.), to_rgba(col, top)]); im = a.imshow(np.linspace(0, 1, 256)[:, None], extent=[xn[0], xn[-1], base, max(y.max(), base + 1e-9)], origin="lower", aspect="auto", cmap=c, zorder=1.5); p = a.fill_between(xn, y, base, color="none", lw=0); im.set_clip_path(p.get_paths()[0], a.transData); a.set_ylim(lo, hi)
def save(f, n): f.savefig(IMG / n); plt.close(f); print(n)

def equity():
    d = pd.read_csv(RES / "readme_days.csv", parse_dates=["date"]); eq = 100 * np.cumprod(1 + d.net_bp / 1e4); dd = 100 * (eq / np.maximum(eq.cummax(), 100) - 1); o = (d.period == "oos").to_numpy(); j = np.flatnonzero(o)[0]; J = json.loads((RES / "readme_stats.json").read_text()); x = d.date.to_numpy()
    h = 6.6; f, top = sheet(h, "Noise band on QQQ, growth of \\$100", "Daily, after costs, no leverage. Out-of-sample data was held back and opened once, after the rules were locked."); g = f.add_gridspec(2, 1, height_ratios=[3.1, 1], hspace=.05, left=.018, right=.925, top=top, bottom=.062); a = f.add_subplot(g[0]); b = f.add_subplot(g[1], sharex=a)
    a.set_ylim(90, 318); b.set_ylim(-11.8, .9)
    for ax, y, base in ((a, eq, 90), (b, dd, None)):
        for s, col in ((slice(0, j + 1), BLUE), (slice(j, None), ORANGE)):
            ax.plot(x[s], y[s], color=col, zorder=4)
            if base is not None: fade(ax, x[s], y[s].to_numpy(), col, base)
            else: ax.fill_between(x[s], y[s], 0, color=col, alpha=.22, lw=0)
        ax.axvline(x[j], color=WHITE, lw=.9, zorder=5)
    right(a, lambda v: f"{v:.0f}"); right(b, lambda v: f"{v:.0f}%"); a.set_yticks(range(100, 301, 25)); b.set_yticks([0, -5, -10]); a.set_xlim(x[0], x[-1] + np.timedelta64(25, "D")); plt.setp(a.get_xticklabels(), visible=False); a.spines["bottom"].set_visible(False)
    a.annotate("Backtest", (x[j], 311), xytext=(-9, 0), textcoords="offset points", ha="right", va="top", color=WHITE, weight=600); a.annotate("Out-of-sample", (x[j], 311), xytext=(9, 0), textcoords="offset points", ha="left", va="top", color=WHITE, weight=600)
    B, O = J["backtest"], J["oos"]; legend(a, [("Backtest", f"{100*B['total_return']:+.1f}%   Sharpe {B['sharpe']:.2f}", BLUE), ("Out-of-sample", f"{100*O['total_return']:+.1f}%   Sharpe {O['sharpe']:.2f}", ORANGE)]); tag(a, eq.iloc[-1], f"{eq.iloc[-1]:.2f}", ORANGE)
    b.text(.009, .1, "Drawdown", transform=b.transAxes, color=TXT, fontsize=10.5, zorder=8); b.xaxis.set_major_locator(md.YearLocator()); b.xaxis.set_major_formatter(md.DateFormatter("%Y")); save(f, "equity_curve.png")

def coin():
    J = json.loads((RES / "readme_coin.json").read_text()); h = 4.5; f, top = sheet(h, "Noise band against 10,000 coin-flip markets", "Average profit per day before costs, in basis points (0.01%). Each market keeps the real size of every one-minute move and flips its direction at random."); g = f.add_gridspec(1, 2, wspace=.02, left=.018, right=.982, top=top, bottom=.082); bins = np.arange(-8.1, 8.2, .3)
    for k, (key, n, col) in enumerate((("backtest", "Backtest", BLUE), ("oos", "Out-of-sample", ORANGE))):
        a = f.add_subplot(g[k]); c = pd.read_csv(RES / f"readme_coin_{key}.csv").gross_bp; H, E = np.histogram(c, bins); v = J[key]["strategy_gross_bp"]; M = 1340; a.bar((E[:-1] + E[1:]) / 2, H, width=.24, color=["#5c5c5c" if e < v else col for e in E[:-1]], lw=0, zorder=3); a.set_ylim(0, M); a.set_xlim(-8.1, 8.1); [a.spines[s].set_visible(False) for s in ("left", "top", "right")]; a.set_yticks(range(0, 1201, 300), [""] * 5); a.tick_params(axis="y", length=0); a.set_xticks(range(-6, 7, 3), [f"{t:+d}" if t else "0" for t in range(-6, 7, 3)])
        a.axvline(v, ymax=.60, color=col, lw=1.5, zorder=5); a.annotate(f"{v:+.1f} bp", (v, .60 * M), ha="center", va="bottom", xytext=(0, 4), textcoords="offset points", color=WHITE, fontsize=10.5, weight=600, bbox=dict(boxstyle="square,pad=.32", fc=col, ec="none"), zorder=6); legend(a, [(n, "", WHITE), ("Coin flips beaten", f"{100*J[key]['beaten']:.2f}%" if J[key]["beaten"] > .999 else f"{100*J[key]['beaten']:.1f}%", col), ("p-value", "< 0.001" if J[key]["p"] < .001 else f"{J[key]['p']:.3f}", col)])
    save(f, "coin_flip.png")

def ftmo():
    J = json.loads((RES / "ftmo_mc.json").read_text()); h = 7.4; f, top = sheet(h, "FTMO \\$100k 2-Step, Monte Carlo of cash to the trader", f"10,000 simulated runs, one account at a time for three years. Payouts minus fees. \\${J['per_trade']/1e3:.0f}k per trade."); g = f.add_gridspec(2, 1, hspace=.05, left=.018, right=.915, top=top, bottom=.058); A = None
    for k, (key, n, col) in enumerate((("full", "Edge as measured out of sample", BLUE), ("half", "Half the measured edge", ORANGE))):
        d = pd.read_csv(RES / f"ftmo_mc_{key}.csv"); a = f.add_subplot(g[k], sharex=A, sharey=A); A = A or a; x = d.day / 21; [a.plot(x, d[f"run{i}"], color=WHITE, lw=.5, alpha=.16, zorder=2.5) for i in range(1, 41)]
        a.fill_between(x, d.p5, d.p95, color=col, alpha=.16, lw=0, zorder=2); a.fill_between(x, d.p25, d.p75, color=col, alpha=.30, lw=0, zorder=2.2); a.axhline(0, color=DIM, lw=.9, zorder=3); a.plot(x, d["mean"], color=GREEN, zorder=5); a.plot(x, d.p50, color=WHITE, lw=2, zorder=6)
        right(a, lambda v: f"{'-' if v < 0 else ''}{abs(v)/1e3:.0f}K" if v else "0"); a.set_ylim(-14000, 68000); a.set_yticks(range(0, 60001, 20000)); a.set_xlim(0, 36.3); a.set_xticks(range(0, 37, 6), ["Start", *[f"{m} months" for m in range(6, 37, 6)]]); a.get_xticklabels()[0].set_ha("left"); a.get_xticklabels()[-1].set_ha("right")
        e = d.iloc[-1]; z = J[key]; near = abs(e["mean"] - e.p50) < 7500; tag(a, e["mean"], usd(e["mean"]), GREEN, FRAME, dy=5.5 if near else 0); tag(a, e.p50, usd(e.p50), WHITE, FRAME, dy=-5.5 if near else 0); a.annotate("95th percentile " + usd(e.p95), (x.iloc[-1], e.p95), xytext=(-7, 7), textcoords="offset points", ha="right", va="bottom", color=TXT, fontsize=9.5, zorder=7, bbox=dict(boxstyle="square,pad=.15", fc=PANEL, ec="none", alpha=.8)); a.annotate("5th percentile " + usd(e.p5), (x.iloc[-1], e.p5), xytext=(-7, -8), textcoords="offset points", ha="right", va="top", color=TXT, fontsize=9.5, zorder=7, bbox=dict(boxstyle="square,pad=.15", fc=PANEL, ec="none", alpha=.8))
        legend(a, [(n, "", WHITE), ("Median run", usd(e.p50), WHITE), ("Average run", usd(e["mean"]), GREEN), ("Ahead after 3 years", f"{100*z['ahead_after_1_2_3_years'][2]:.0f}%", col), ("Bands", "middle 50% and 90% of runs", col)])
        [t.set_visible(False) for t, y in zip(a.get_yticklabels(), a.get_yticks()) if min(abs(y - e["mean"]), abs(y - e.p50)) < 6000]
        if not k: plt.setp(a.get_xticklabels(), visible=False); a.spines["bottom"].set_visible(False)
    save(f, "ftmo_monte_carlo.png")
for n in sys.argv[1:] or ["equity", "coin", "ftmo"]: globals()[n]()
