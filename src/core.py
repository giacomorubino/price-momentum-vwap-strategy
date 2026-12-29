"""Walk-forward linear forecasts and scores, vectorised over many outcome histories at once (columns of Y)."""
import numpy as np
from scipy.stats import rankdata
OOS = range(2012, 2025)

def walk(X, Y, yr):
    """Train on all earlier years, predict each year. Returns forecasts, training-set medians of fitted value and outcome."""
    A = np.column_stack([np.ones(len(X)), X]); F, mf, my, b1 = (np.full(Y.shape, np.nan) for _ in range(4))
    for y in OOS:
        tr, te = yr < y, yr == y; B = np.linalg.pinv(A[tr]) @ Y[tr]; F[te] = A[te] @ B; mf[te] = np.median(A[tr] @ B, 0); my[te] = np.median(Y[tr], 0); b1[te] = Y[tr].mean(0)
    return F, mf, my, b1

def score(X, Y, yr):
    F, mf, my, b1 = walk(X, Y, yr); cs = np.vstack([np.zeros(Y.shape[1]), np.cumsum(Y, 0)]); n = len(Y); b2 = np.full(Y.shape, np.nan); b2[60:] = (cs[60:n] - cs[:n - 60]) / 60
    o = yr >= OOS[0]; sse = lambda P: ((Y[o] - P[o]) ** 2).sum(0); s1, s2 = 1 - sse(F) / sse(b1), 1 - sse(F) / sse(b2)
    pc, ac = F[o] < mf[o], Y[o] < my[o]; ba = .5 * ((pc & ac).sum(0) / ac.sum(0) + (~pc & ~ac).sum(0) / (~ac).sum(0)); rho = []
    for y in OOS:
        m = yr == y; a, b = rankdata(F[m], axis=0), rankdata(Y[m], axis=0); a -= a.mean(0); b -= b.mean(0); rho.append((a * b).sum(0) / np.sqrt((a**2).sum(0) * (b**2).sum(0)))
    return {"skill": np.minimum(s1, s2), "vs_longrun": s1, "vs_60day": s2, "bacc": ba, "rho": np.mean(rho, 0), "rho_by_year": np.array(rho), "F": F}

def shifts(y, k, g): n = len(y); return np.column_stack([np.roll(y, s) for s in g.integers(60, n - 60, k)])
pval = lambda real, fake: (1 + np.sum(fake >= real)) / (1 + len(fake))
def flip_er(W, g, step=1):
    d = np.diff(np.log(W), axis=1) * g.choice([-1.0, 1.0], (len(W), W.shape[1] - 1)); d = d.reshape(len(W), -1, step).sum(2); return np.abs(d.sum(1)) / np.maximum(np.abs(d).sum(1), 1e-12)