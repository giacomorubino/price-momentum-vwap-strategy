# Improving the VWAP trend rule: plan 006

Written 29 Dec 2026. Approved by Giacomo before anything was run. It replaces plan 005, which was locked but never run. QQQ after 28 Sep 2023 is still unopened for any VWAP result.

## Question
Can one published idea turn the all-day VWAP trend rule into something that still makes money after realistic costs and a realistic fill?

## Common to all versions
- QQQ or SPY, 1-minute bars. Bar 0 = 9:30, bar 389 = 3:59. Day filters, missing bars and VWAP (from (high + low + close) / 3 and volume since 9:30) as in plan 005.
- Flat overnight, same size every day, no profit target, no leverage. All versions are scored on the same days; idle days count as zero.
- Decisions use finished bars only. Versions 1-4 decide on bars 0-388. "10:00" means the close of bar 29 (stamped 9:59), filled in bar 30; then every 30 bars to bar 359 (15:30).
- Fill = average price of bar k+1 (the vendor's vwap column), kept inside that bar's high and low. Final exit = close of bar 389.
- A bar missing from the file counts as a normal bar with a zero move, as filled by plan 005.
- Half days are out: the 2018-2026 list of plan 005, plus for 2007-2017: 3 Jul 2007, 2008, 2012, 2013, 2014, 2017; the day after Thanksgiving every year; 24 Dec 2007, 2008, 2009, 2012, 2013, 2014, 2015.
- Price check: SPY's first bar may differ from the official open by up to 1% (21 days in 2007-2008 differ by more than 0.1%, at most 0.7%), and its last close from the official close by up to 3% (one day in 2008, 2.2%); all other limits as plan 005. No day is dropped for it.
- Averages use the previous 14 usable days, never today. The first 14 usable days of stages 1 and 2 are not scored. Stage 3 warms up on the 14 usable days ending 28 Sep 2023.

## The six versions
1. **Current rule.** Close above VWAP long, below short, every minute, always in the market. Ties as plan 005.
2. **Buffer.** m(k) = mean of |ln(close / previous close)| (bar 0 uses its open), pooled over bars k-2..k+2 that exist and the previous 14 usable days. Long if ln(close / VWAP) >= 4m(k), short if <= -4m(k), otherwise keep the position. Flat until the first signal.
3. **Buffer + stop.** Test entry first, as version 2; a close beyond the opposite buffer reverses directly. Otherwise go flat if the close is strictly across VWAP; ties keep the position. Re-enter only beyond the buffer.
4. **Buffer + volatile days only.** Version 2, only if the latest VIX close dated before today is strictly above the median of all VIX closes from January 1990 to that date.
5. **Half-hour checks.** Version 1, deciding only at 10:00, 10:30, ... 15:30. Flat before.
6. **Noise band.** s(k) = mean of |close(k) / open(0) - 1| over the previous 14 usable days. C = official unadjusted close of the previous session (half days and unusable days included). Dividends are ignored, as in the paper: about four small ones a year. Upper = max(open(0), C) x (1 + s), Lower = min(open(0), C) x (1 - s). At the same half-hour times: long if strictly above both Upper and VWAP, short if strictly below both Lower and VWAP, otherwise flat.

## Where each idea comes from
- 2: keep the position between two thresholds is the optimal rule under proportional costs (de Lataillade et al. 2012); entering wide and leaving narrow cut costs 42% for stock anomalies (Novy-Marx & Velikov). Width 4 comes from that theory's cube-root formula with our cost, volatility and open-years edge (3.5 to 4.8), rounded, not searched. The theory's assumptions fit only loosely.
- 3: extra stops on a daily S&P trend rule lowered Sharpe at every width from 3% to 15% (Clare et al. 2013); on SPY intraday, a stop at the band or VWAP gave Sharpe 1.24 against 0.61 for a far stop, checked half-hourly (Zarattini, Aziz & Barbon 2024). So the stop sits at the signal line, and only the entry is measured in volatility units.
- 4: the first half hour predicted the last far better on volatile days, R2 3.3% against 0.6% (Gao et al. 2018), without a test of the difference.
- 5 and 6: Zarattini, Aziz & Barbon 2024. They never tested the 30-minute step on its own.
Left out: tight extra stops and profit targets (evidence mostly negative), relative volume (its published gain came from choosing among thousands of stocks), dealer gamma (no option data), news days (too few), time of day (unstable here), inverse-volatility sizing (mostly leverage).

## Costs
Stages 1 and 2: 0.25bp per entry or exit, 0.5bp per round trip; a flip is one round trip. This decides; 1 cent at the actual price plus the fee is reported beside it. Stage 3: 1 cent per share per round trip at the actual price plus the 0.206bp sale fee.

## Stage 0
Count version 4's active days from VIX closes alone. Under 250 scored days in stage 2 or stage 3: drop it before stage 1, leaving five.

## Stage 1: choose, on QQQ, January 2018 to 28 Sep 2023
Highest net Sharpe wins (average daily result after costs / its standard deviation). Stop if the winner is version 1 or its net average is not above zero.
Luck check, reported: all versions on the same 1,000 coin-flip markets (each bar's move, high, low and average flipped together; overnight gaps and VIX kept; m, s, C and VWAP rebuilt); how often does the best there beat the best here?

## Stage 2: confirm, on SPY, 2007 to 2017, winner only
All needed: net average above zero, one-sided p <= 0.10 (circular 10-day block bootstrap, 10,000 draws, fixed seed, p = share of means at or below zero); net Sharpe above version 1's (a weak check); net average above zero without 2008 (a guard against one lucky year).
If it fails: stop. No runner-up, no re-tuning, QQQ stays unopened, and plan 005 is not revived on it.

## Stage 3: final, on QQQ, 2 Oct 2023 to 28 Dec 2026, once, winner only
First matching row:
- PASS: net average above zero, one-sided p <= 0.05 (same bootstrap), AND before costs it beats coin-flip markets and the wrong-day test, each p <= 0.05. Version 4 slides among its active days only.
- FAIL: average + 1.645 standard errors below 5bp (version 4: on active days only).
- INCONCLUSIVE: anything else.
If version 6 wins stage 1, stage 2 can stop it but not support it, because its authors used the same years; its stage 3 then needs net p <= 0.025.
Only after a PASS: better than version 1 at equal volatility, p <= 0.05? If not: "makes money, not shown better than the original". Version 1 is shown beside it without a verdict. Active days and bp per active day are always shown.

## Odds of a PASS, simulated (SPY edge the same / half as big)
| True edge after costs | daily sd 70bp | 90bp | 110bp |
|---|---|---|---|
| 3bp | 30 / 18% | 17 / 9% | 10 / 5% |
| 5bp | 67 / 57% | 48 / 34% | 34 / 21% |
| 8bp | 93 / 92% | 82 / 77% | 68 / 59% |
False alarms: about 0.3 to 0.4% if nothing ever worked, about 5% if the edge was real then and is gone now. Quote 5%, since the older data are partly known.

## Known weaknesses
- QQQ 2018-2023 has been studied here; versions 2 to 4 were partly suggested by it, and 2020 and 2022 are known to be its best years.
- SPY 2007-2017 is inside the noise-band paper's sample and overlaps Gao's, so stage 2 is not fully independent for 3 to 6.
- Version 1's SPY results by year, and parts of SPY 2024-2026, are known here.
- One final data set, one answer. After it, only new days or other markets are left.

## Conduct
As plan 005: plan, code and inputs hashed before stage 1; the chosen version hashed again before stage 2 and before any new download; blind re-implementation of every version on open data; run-once marker; AMENDMENTS.md for any fix. Every version run is logged. No seventh version. Stage 3 code is written and locked only if stage 2 passes, with the rules above and before any download. Added while building, before any result: the dividend, missing-bar, half-day and SPY-open lines.