# Result 001: can we predict last-hour chop? (29 Dec 2026)

**FAIL, both rounds.** Run once after locking. 4,468 days, 3,239 of them unseen (2012-2024). 2025-2026 still sealed.

| | Round 1 (before open) | Round 2 (by 2:55pm) | Needed |
|---|---|---|---|
| 1 Skill vs best simple guess (time-shift p) | +0.12% (0.009) pass | -0.07% (0.033) fail | > 0, p <= 0.0125 |
| 2 Coin-flip market p: skill / rank | 0.015 / 0.071 fail | 0.053 / 0.186 fail | <= 0.0125 both |
| 3 Balanced accuracy | 51.3% fail | 50.5% fail | >= 52% |
| 4 Five-minute version skill | -0.16% fail | -0.32% fail | > 0 |
| 5 Years with positive rank correlation | 8 of 13 fail | 8 of 13 fail | >= 9 |

- Real hours vs coin-flip hours: average ER 0.140 vs 0.147, spread 0.103 vs 0.109. No sign that the last hour comes in distinct "choppy" and "trending" types; if anything slightly less spread than luck.
- No single predictor survives correction for testing nine. Closest: VIX, rank correlation +0.040 (corrected p 0.068), i.e. higher VIX = slightly MORE trending.
- Sensitivity: a true link of correlation 0.10 would be found about 90% of the time, 0.05 only about 20%. So a tiny effect could exist; a useful day filter from these inputs is unlikely.
- Scope: 3:05-3:55pm, SPY, linear model, these nine inputs. Says nothing about whole-day chop or about the direction of the 3pm gap.