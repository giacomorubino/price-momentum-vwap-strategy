# Plan 006, stages 0 to 2: results, 29 Dec 2026

Lock 43c29703978d..., winner lock 7a3229cad39b.... Two independent builds agree on every version and day (QQQ 1,416, SPY 2,730). Stage 3 not run; QQQ after 28 Sep 2023 still unopened.

- Stage 0: version 4 active on 1,145 of 2,730 SPY days and 265 of 713 final-period days counted to 14 Aug 2026. Kept.
- Stage 1, QQQ Jan 2018 - Sep 2023, net bp a day (net Sharpe): current rule -2.19 (-0.29); buffer 5.03 (0.71); buffer + stop 5.70 (0.87); buffer + volatile days 4.15 (0.64); half-hour checks 7.37 (1.08); noise band 6.18 (1.73, t 4.1). Winner: noise band. No best-of-six among 1,000 coin-flip markets matched it (p 0.001).
- Stage 2, SPY 2007-2017: noise band net 2.85 (Sharpe 0.92, t 3.0, bootstrap p 0.0001); without 2008 1.26 (t 1.5); current rule -6.98. All three checks met: CONFIRMED. By plan this cannot count in favour of version 6, because its authors used the same years. 2013-2017 averaged about zero.

## Missed when the plan was written
The August 2026 project (intraday-momentum, tests 002 and 004) already replicated this same published strategy on SPY and rejected it: gross, volatility-sized with up to 4x leverage, +10.5bp a day in 2024-H2, -0.5 in 2025, -3.0 in 2026 to 14 Aug; decay significant only marginally. Those notes were partly read here before plan 006 was written and should have been named under "Prior knowledge" for version 6. Consequence: stage 3's false-alarm rate is understated for version 6, and a PASS over the whole window could come from 2023-2024 alone while the edge has been dead since 2025. No rule has been changed.