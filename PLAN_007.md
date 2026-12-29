# Noise band, final test on unseen QQQ: plan 007

29 Dec 2026. Replaces stage 3 of plan 006, at Giacomo's request, for the noise band only. Written after stages 1 and 2 of plan 006 were seen, and before any QQQ price after 28 Sep 2023 was used for a VWAP or noise-band result. No change from plan 006 makes a PASS easier: cost is higher and 2025-26 must pass alone. The 0.025, coin-flip and wrong-day levels are unchanged. Higher cost also makes FAIL likelier. The comparison with version 1 is dropped; the SPY label is new.

## Question
Does the published noise band still make money on QQQ after costs, and is it still alive in 2025-2026?

## The rule (version 6 of plan 006, unchanged)
- Average move s = mean, over the previous 14 usable days, of |price at this time / that day's open - 1|. C = yesterday's official close.
- Upper = max(today's open, C) x (1 + s). Lower = min(today's open, C) x (1 - s). VWAP since 9:30.
- At 10:00, 10:30, ... 15:30 New York (close of the bar that has just ended): strictly above Upper and VWAP, be long; strictly below Lower and VWAP, be short; otherwise hold cash. Nothing happens between checks. Everything is closed at 4:00.
- Fill: average price of the next minute, kept inside its high and low. Final exit: last price before 4:00. Same size every day, no leverage.
- Cost: 3 cents a share per round trip plus the 0.206bp US sale fee. 3 cents is the gap measured for SPY on one exchange, probably too high for the whole market.

## Data
2 Oct 2023 to 28 Dec 2026, fixed. Oct-Dec 2023 is already on disk, unused. New: QQQ 1-minute bars and official daily bars, 1 Jan 2024 to 28 Dec 2026, unadjusted, with open, high, low, close, volume and average price per bar. The 14 usable days ending 29 Sep 2023 (from 12 Sep) only build the first averages; this corrects plan 006, which said 28 Sep. Day filters and half days as plan 005.
INVALID unless, before any result: 813 trading days plus 14 warm-up days, 9 half days, at least 796 usable days, no duplicated bars, first open within 0.1% and last close within 2% of the official daily bar, prices within 0.5% of the official range, under 10% of bar averages outside their own bar, no more than 0.1% of bars with a blank average or volume, the same days in both files, every last bar within 2% of the official close (half days too), and prices that are not adjusted (at least 98% of official opens and closes in whole cents; first new open within 10% of the last old close).

## Verdict (first matching row)
| Result | Verdict | Meaning |
|---|---|---|
| Data check fails | INVALID | Repair the data only, log it, try again |
| All four: whole period net above zero, p <= 0.025; 2025-26 alone net above zero, p <= 0.10; beats coin-flip markets, p <= 0.05; beats wrong days, p <= 0.05 | PASS | Go to paper trading |
| Same, but 2025-26 misses its mark | FADED | It worked, not shown alive now. No trading |
| Average + 1.645 standard errors below 5bp | FAIL | An edge of 5bp or more is ruled out. Drop it |
| Anything else | INCONCLUSIVE | No second look at these days |
p-values for net results: circular 10-day block bootstrap, 10,000 draws; the 2025-26 one resamples only the days from 2 Jan 2025. Standard error = daily sd / sqrt(days). The four conditions overlap heavily and are not independent evidence. Coin-flip markets (10,000) and wrong days (every slide) use results before costs, as plan 006.
A PASS is always quoted with one label: HOLDS BEYOND SPY if QQQ - 0.80 x SPY has t >= 1.645 to 14 Aug 2026, otherwise MAY BE SHARED WITH SPY. 0.80 is fixed from the open years. Both sides net, same rule, cost and days; t = mean / (sd / sqrt(days)).

## Odds, simulated on made-up results (daily sd 57bp)
| Truth | PASS |
|---|---|
| Never had an edge | 2% |
| 6bp to the end of 2024, then nothing | 8% |
| 10bp to the end of 2024, then nothing | 10% |
| 3bp throughout (half the old edge) | 28% |
| 4.5bp throughout | 55% |
| 5.9bp throughout (as 2018-2023, allowing for a higher share price) | 78% |
At 3bp a FAIL (about 27%) is as likely as a PASS.

## Known before the test
- The same strategy on SPY, volatility-sized with up to 4x leverage, before costs: +10.5bp a day in the second half of 2024, -0.5 in 2025, -3.0 in 2026 to mid-August (August project). QQQ and SPY noise-band results have a correlation of 0.68, so this test is not blind. The August project rejected the strategy on SPY, and SPY 2013-2017 averaged about zero. The 2025-26 rule was added after seeing this.
- QQQ 2018-2023 chose this version out of six (+6.2bp net at 0.5bp a trade, t 4.1; +5.4 at this plan's cost) and flatters it. Half the profit came from the best 1% of days.
- The paper's own SPY sample runs to April 2024 and later updates to 2025.

## Reported only, cannot change the verdict
1-cent cost, first-price fill, half-years, before 2025, without April 2025, without the best 1% of days, longs and shorts, active days, worst day and worst fall.

## After the test
- PASS: at least 60 trading days on a paper account, unchanged rule. This checks execution, not the edge: signal time, order time, fill and quote are logged for every trade, and signals are recomputed from the recorded live feed and must all match. Fills are compared with the next-minute average price. Paper fills are simulated and do not prove real ones. Then real money at a quarter of $50,000, unlevered.
- Limits once live: stop and review if the fall from the peak passes 1,000bp (10%, or $1,250 at a quarter size). This limits the loss; it does not reveal a dead edge, which would escape it in a year 61 to 78% of the time. So also review after 250 live days and stop if the net total is below zero.- FADED, FAIL or INCONCLUSIVE: no trading. New days from 29 Dec 2026 are the only clean evidence left. No variation of the noise band may be tested on the days used here.
- New days cannot prove the edge quickly: 80% power needs about 560 days at 6bp and about 2,200 at 3bp.

## Conduct
Plan, code and existing inputs hashed before any new data arrives. New files are not opened, charted or summarised by anyone before the check, which prints counts only and then hashes them. One run; a marker is written before any result. Crash after the marker: fix only the crash, keep the old records, log it, rerun the same rule. The blind second implementation is run on the same days afterwards; if any day differs by more than 0.001bp the verdict waits. Two fresh agents then try to overturn the result.