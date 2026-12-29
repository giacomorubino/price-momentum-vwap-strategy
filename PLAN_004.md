# Last five minutes, out of sample: plan 004

Final version after five independent reviews. Written before this project opened any SPY 2025-2026 bar.

## Question 1 (decides the verdict)
Does being on VWAP's side late in the day make money from 3:55 to the close, on SPY from 2 Jan 2025 to 14 Aug 2026?

## The rule (one, no variants)
- Decide at 3:54:00. VWAP = sum(bar trade-level average price x volume) / sum(volume) over the 9:30 to 3:53 bars. Price = close of the 3:53 bar. Above VWAP: long. Below: short. Exactly equal: no trade (return 0).
- Enter at the open of the 3:55 bar, a full minute after deciding.
- Exit at the official closing price (closing auction; a market-on-close order).
- r = side x log(exit / entry) x 10,000, in bp. Same size every day.
- Days used: every day with at least 370 of the 390 regular bars, a complete set of 3:53 to 3:59 bars, and an official close. Half days are out (in this period: 3 July, 28 November and 24 December 2025).

## Data check, before any return is computed
Expected: 405 trading days minus 3 half days = 402. Stop as INVALID if usable days are outside 395-409, if any bar is duplicated, if any day in the minute files is absent from the daily file, if any day falls outside 2025-01-02 to 2026-08-14, or if any return is not a finite number.

## Luck tests for Question 1
1. **Coin flip:** keep the size of each day's move, flip its direction at random, 100,000 times. p = share of coin-flip histories with a mean at least as high.
2. **Wrong-day test (circular shift):** keep the real list of long/short calls but attach it to the wrong days, using every possible slide of 1 to n-1 days, wrapping round. p = (1 + slides at least as good) / n. This also removes market drift and runs of same-side days.
They overlap heavily: this is one body of evidence, not two.

## Verdict (first matching row)
| Result | Verdict |
|---|---|
| Data check fails | INVALID, no conclusion |
| Both p <= 0.05 | PASS |
| Not PASS, and mean + 1.645 x sd/sqrt(n) < 1.13bp | FAIL: an effect as big as the recent training one is ruled out; a smaller one is not |
| Anything else | INCONCLUSIVE: not support, and no second try on these days |

If PASS, it is labelled "tradable as specified" only if the mean is above zero after 1 cent per share plus 0.21bp of sale fees per round trip. Otherwise "PASS, not tradable". A negative mean will not be traded in reverse.

## Power, stated in advance (n about 402, daily sd about 12.3bp)
PASS needs a mean of about 1.0bp. Chance of PASS: about 57% if the true edge is 1.13bp, 33% if 0.73bp, 13% if 0.31bp (2024's level), 5% if zero. The slot was chosen by looking at 2007-2024, so the true edge is probably smaller than 1.13bp. A PASS will itself tend to overstate the edge.

## Question 2 (separate, cannot change the verdict of Question 1)
Is there a closing push in the direction of the DAY'S MOVE, as leveraged ETFs would have to cause? Correlation between (a) move from yesterday's official close, dividend added back, to 3:54:00 and (b) move from the 3:55 open to the official close, both divided by the previous 20 usable days' average absolute (b). Predicted above zero. Same two luck tests, both p <= 0.05. Training: +0.175 all years, +0.117 since May 2022.

## Reported only. None may appear in the headline, rescue a result or start a new test on these days
Rank of 3:55 among 72 five-minute slots; 10-day block coin flip; mean without the 5 best and 5 worst days; each year; without April 2025; longs and shorts; size-of-gap fifths; other fills: the original rule (decide 3:55:00, exit last trade before 4:00), exit 3:59 open, entry 3:56 open; drift part = mean(side) x mean(move).

## What is known already
An older project saw VWAP trend-following from 2pm to 4pm lose about 1.8bp a day after 2024. That block contains these minutes, so the period is unopened for this slot, not wholly unseen. April 2025's crash is public knowledge.

## What a PASS would and would not mean
It would mean the fixed rule beat luck on unopened data. It would not show why, that it is forced flow (no flow data here), or that it will last.

## Conduct
- Plan, code and data files are hashed; the hash is posted before the run. An OPENED marker is written before the data is loaded, and the code will not run again if it exists.
- If the code crashes after opening, only the crash is fixed, the old marker and manifest are renamed (not deleted), the fix is logged in AMENDMENTS.md, and the same rule is rerun.
- A second implementation, written by a separate agent from this plan alone, must match on 2007-2024 before the run, and is run on the same days after it.
- After this, 2025-2026 is spent for every last-hour idea. Truly clean evidence is data from after the lock: about 730 days for 80% power at 1.13bp.
