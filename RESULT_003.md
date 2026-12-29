# Result 003: trading every VWAP cross, 3:00-4:00pm (29 Dec 2026)

Engine check: reproduces Zarattini & Aziz on QQQ, 675% vs published 671%. Run once after locking. SPY 2025-2026 not opened.

| 4,490 days, 2007-2024 | Gross bp/day | After 1 cent | Verdict |
|---|---|---|---|
| Flips, trend (long above, short below) | +3.25 (t 4.9) | +1.82 (t 2.7) | PASS all 5 rules |
| Flips, fade (the mirror) | -3.25 | -4.68 | loses |
| Bands, fade at 2 deviations | -1.84 (t -4.7) | -2.01 | FAIL |

- Coin-flip markets almost never reach +3.25 (95% range -1.21 to +1.27; p 0.001).
- Since May 2022 the trend version is weak: +0.79 gross (t 0.6), +0.21 after 1 cent (t 0.2). Rule 5 only required a positive sign.
- 2008 matters: without it +2.29 gross, +0.92 after 1 cent (t 1.6).

## Post-verdict breakdown: exploratory, found by looking
Gross bp/day by part of the hour, trend flips:
| | 3:00-3:05 | 3:05-3:30 | 3:30-3:55 | 3:55-4:00 |
|---|---|---|---|---|
| All days | +0.36 | +0.23 | +0.82 | +1.85 (t 7.8) |
| Since May 2022 | +0.68 | +0.07 | -1.80 | +1.84 (t 4.0) |

Plan 002 ended at 3:55, so it missed this. Its conclusion holds only for 3:05-3:55.
Fill risk: the last leg exits at the final trade before 4:00, which must be checked against a realistic closing fill.