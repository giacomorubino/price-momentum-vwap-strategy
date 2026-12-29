"""Minute-by-minute trading engine. Decide on a finished minute's close, trade at the next minute's open."""
import numpy as np, pandas as pd
from features import RAW
LAST_YEAR = 2024

def load(sym, years):
    """9:30-4:00 grids: open, close, bar price (trade-level), hlc3, volume."""
    U, G = [], []
    for y in years:
        assert y <= LAST_YEAR
        d = pd.read_parquet(RAW / "polygon" / f"{sym}_1min_{y}.parquet"); i = d.index.tz_convert("America/New_York"); c = i.hour * 60 + i.minute - 570; k = (c >= 0) & (c < 390); d, i, c = d[k], i[k], c[k]
        dy = pd.DatetimeIndex(i.tz_localize(None).normalize()); u = dy.unique(); r = u.get_indexer(dy); a = np.full((5, len(u), 390), np.nan)
        for j, v in enumerate((d.open, d.close, d.vwap, (d.high + d.low + d.close) / 3, d.volume)): a[j][r, c] = v.values
        full = (~np.isnan(a[1])).sum(1) >= 370; U.append(u[full]); G.append(a[:, full])
    u, a = pd.DatetimeIndex(np.concatenate(U)), np.concatenate(G, 1); C = a[1]; ix = np.where(np.isnan(C), 0, np.arange(390)); np.maximum.accumulate(ix, 1, out=ix); F = np.take_along_axis(C, ix, 1); ok = ~np.isnan(F[:, 0])
    O = np.where(np.isnan(a[0]), np.c_[F[:, :1], F[:, :-1]], a[0]); B = np.where(np.isnan(a[2]), F, a[2]); H = np.where(np.isnan(a[3]), F, a[3]); return (u[ok],) + tuple(z[ok] for z in (O, F, B, H, np.nan_to_num(a[4])))

def state(P, V, base=None):
    """Running VWAP and volume-weighted deviation; base = totals from earlier in the day."""
    v, pv, pp = (np.cumsum(z, 1) for z in (V, V * P, V * P * P))
    if base is not None: v, pv, pp = v + base[0], pv + base[1], pp + base[2]
    v = np.maximum(v, 1); w = pv / v; return w, np.sqrt(np.maximum(pp / v - w * w, 1e-12))

def flips(c, w, after_cross=False):
    s = np.sign(c - w); ix = np.where(s == 0, 0, np.arange(s.shape[1])); np.maximum.accumulate(ix, 1, out=ix); s = np.take_along_axis(s, ix, 1)
    return s * np.maximum.accumulate(s != s[:, :1], 1) if after_cross else s

def bands(c, w, sd, ent=2.0, stop=1.0, last=50):
    z = (c - w) / sd; pos = np.zeros(len(c)); blocked = np.zeros(len(c), bool); out = np.zeros(c.shape)
    for k in range(c.shape[1]):
        q = z[:, k]; a = np.abs(q); done = pos * q >= 0; st = (pos * q < 0) & (a >= ent + stop); done &= pos != 0; pos = np.where(done | st, 0, pos); blocked = (blocked | st) & (a >= ent)
        if k <= last: pos = np.where((pos == 0) & ~blocked & (a >= ent) & (a < ent + stop), -np.sign(q), pos)
        out[:, k] = pos
    return out

def pnl(pos, O, end, lag=0):
    """pos[k] is held from the open of bar k to the open of bar k+1. Returns daily bp and number of one-way trades (a reversal counts 2)."""
    n = len(pos)
    if lag: pos = np.c_[np.zeros((n, lag)), pos[:, :-lag]]
    return (pos * np.diff(np.log(np.c_[O, end]), axis=1)).sum(1) * 1e4, np.abs(np.diff(np.c_[np.zeros(n), pos, np.zeros(n)], axis=1)).sum(1)

class Hour:
    """Bars 3:00-3:59 are columns 330-389; decisions use closes of bars 2:59-3:58."""
    def __init__(s, O, C, P, V):
        r = O[:, :1]; O, C, P = O / r, C / r, P / r; b = slice(0, 330); s.base = tuple(z[:, b].sum(1, keepdims=True) for z in (V, V * P, V * P * P)); s.O, s.C, s.P, s.V = O[:, 330:], C[:, 330:], P[:, 330:], V[:, 330:]; s.c0 = C[:, 329:330]
        w, sd = state(P[:, b], V[:, b]); s.w0, s.s0 = w[:, -1:], sd[:, -1:]; X = np.log(np.c_[s.O, s.C[:, -1:]]); s.step = np.diff(X, axis=1); s.oc, s.op, s.x0 = np.log(s.C / s.O), np.log(s.P / s.O), X[:, :1]
    def inputs(s, f=None):
        O, C, P = s.O, s.C, s.P
        if f is not None: lo = s.x0 + np.c_[np.zeros(len(f)), np.cumsum(s.step * f, 1)[:, :-1]]; O, C, P = np.exp(lo), np.exp(lo + s.oc * f), np.exp(lo + s.op * f)
        w, sd = state(P, s.V, s.base); return O, C[:, -1:], np.c_[s.c0, C[:, :-1]], np.c_[s.w0, w[:, :-1]], np.c_[s.s0, sd[:, :-1]]
    def F(s, f=None, lag=0, after_cross=False): O, e, c, w, sd = s.inputs(f); return pnl(flips(c, w, after_cross), O, e, lag)
    def B(s, f=None, lag=0, ent=2.0): O, e, c, w, sd = s.inputs(f); return pnl(bands(c, w, sd, ent), O, e, lag)

def paper():
    """Zarattini & Aziz: QQQ, all day, hlc3 VWAP, $0.0005/share a side, compounding."""
    u, O, C, B, H, V = load("QQQ", range(2018, 2024)); m = u <= "2023-09-28"; O, C, H, V = O[m], C[m], H[m], V[m]; pos = flips(C[:, :-1], state(H, V)[0][:, :-1]); e, T = 1.0, 0
    for i in range(len(pos)):
        x = np.r_[O[i, 1:], C[i, -1]]; ch = np.r_[0, np.where(np.diff(pos[i]) != 0)[0] + 1, 389]; T += len(ch) - 1
        for a, b in zip(ch[:-1], ch[1:]): e *= 1 + pos[i, a] * (x[b] / x[a] - 1) - .001 / x[a]
    print(f"paper check, QQQ {u[m][0].date()} to {u[m][-1].date()}: total return {100*(e-1):.0f}% (published 671%), {T} trades, {T/len(pos):.1f} a day"); return e - 1