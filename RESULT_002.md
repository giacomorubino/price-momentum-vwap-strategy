# Result 002: does the 3pm VWAP gap predict 3:05-3:55? (29 Dec 2026)

**FAIL, both primary tests.** Run once after locking. 2025-2026 not opened.

| | A: 2007-2024 (4,469 days) | B: May 2022-2024 (665 days) |
|---|---|---|
| Rank correlation, gap vs next move | +0.021 (trend side) | -0.006 (nothing) |
| Coin-flip p (needed <= 0.025) | 0.19 | 0.91 |
| Best-side trade, net of costs | +0.11bp/day (t 0.2) | -0.19bp/day (t -0.2) |
| Years agreeing | 11 of 18 (needed 12) | 1 of 3 (needed 3) |
| Verdict | FAIL | FAIL |

- Always fading VWAP: gross -1.14bp/day, net -2.16bp/day (t -3.5) over 2007-2024. Most of the net loss is costs (about 1bp per round trip).
- Magnet test: price touched VWAP on 37.5% of days, versus 40.6% in coin-flip markets. No magnet. Part of the shortfall may be bid-ask bounce, so this is not evidence that VWAP repels price.
- VWAP is not special: a plain average price gives the same numbers (+0.020 vs +0.021).
- Closest secondary hint: the gap holding the day's move constant, before May 2022, +0.038 (p 0.02), on the TREND side. One of many secondary looks, and absent since May 2022.
- Independent recomputation (verify_gap.py) matches. It has 4,468 days, one fewer.
- Not covered: other times of day, single stocks, other markets. B has low power (sees only correlations of about 0.12 or more).