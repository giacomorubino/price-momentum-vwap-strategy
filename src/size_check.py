"""Is the false-alarm rate really 2.5%? Random directions only: the real gap-move link is never computed."""
import numpy as np, features as ft, gap
days, g = ft.grids(); d, _, _ = gap.table(days, g); r = np.random.default_rng(99)
for nm, q in (("A all days", d), ("B since May 2022", d[d.index >= "2022-05-01"])):
    x, a = gap.rk((q.vwap / q.s).values), np.abs((q.R / q.s).values); n = len(q); S = r.integers(60, n - 60, 1000); XS = np.column_stack([np.roll(x, -s) for s in S]); hs, hc, N = 0, 0, 4000
    for _ in range(N):
        y = gap.rk(a * r.choice([-1., 1.], n)); z = x @ y / n; f = y @ XS / n; hs += (1 + np.sum(np.abs(f - f.mean()) >= abs(z - f.mean()))) / 1001 <= .025; hc += abs(z) * np.sqrt(n) > 2.2414
    print(f"{nm}: time-shift false alarms {hs/N:.4f}, simple formula {hc/N:.4f}, want .0250 (chance range .020-.030)")