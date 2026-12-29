# Noise band on unseen QQQ, plan 007: INCONCLUSIVE

Run once, 29 Dec 2026. Plan lock abf4f4857074, data lock d7a62a75fae3. 804 days, 2 Oct 2023 to 28 Dec 2026.

| Condition | Needed | Result |
|---|---|---|
| Whole period, net above zero | p <= 0.025 | +3.02bp a day, p 0.030: MISSED |
| 2025-26 alone, net above zero | p <= 0.10 | +3.68bp, p 0.055: met |
| Beats coin-flip markets | p <= 0.05 | 0.026: met |
| Beats wrong days | p <= 0.05 | 0.020: met |

Not FAIL: upper limit 6.07bp, so an edge of 5bp is not ruled out. SPY label would be MAY BE SHARED WITH SPY (t 1.63 against 1.645). The same rule on SPY, unlevered, 2 Oct 2023 to 14 Aug 2026: +0.15bp a day net (t 0.1).
Reported only: the best 1% of days (8) made all of the profit; 9 April 2025 alone about a third; worst fall 1,026bp; win rate on active days 44%.

Checks: the second implementation matches on all 804 days (5e-10bp). An agent rebuilt 85 days from the bars with its own code: no error, no look-ahead. A second agent recomputed the statistics: with the plan's method, none of 400 random seeds reaches 0.025 (range 0.026 to 0.037), so the miss is not a matter of seed. December 2026 official closes agree with the last regular bar within 2.8bp.

By plan: no trading. No variation of the noise band may be tested on these days. New days from 29 Dec 2026 are the only clean evidence. The cross-check file briefly held the other five versions' results for these days; they were removed unread.