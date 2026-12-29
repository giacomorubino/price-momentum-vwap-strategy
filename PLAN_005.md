# Whole-day VWAP flips on QQQ, out of sample: plan 005

Final version after four independent reviews, 29 Dec 2026. No QQQ price after 28 Sep 2023 has been used for any VWAP result.

## Question 1 (decides the verdict): does the published rule still beat luck?
Zarattini and Aziz (SSRN 4631351) tested QQQ from January 2018 to 28 Sep 2023. Does their rule beat luck on QQQ after that, at printed next-open prices?

## The rule (theirs as closely as the paper defines it, one version, no filters)
- 1-minute bars, 9:30 to 4:00 New York, stamped at their start: bar 0 = 9:30, bar 389 = 3:59.
- VWAP after bar k = sum(typical price x volume) / sum(volume) over bars 0..k, typical price = (high + low + close) / 3.
- When bar k (0 to 388) finishes: close above VWAP, be long; below, be short. Within $0.000000001 of equal: keep the previous side (no position if there is none yet).
- Every change is filled at the open of bar k+1. Always in the market, unlimited trades. Everything is closed at the close of bar 389.
- Daily result r = sum over k of side(k) x log(price(k+2 open) / price(k+1 open)) x 10,000, in bp; the last step ends at the close of bar 389. Same size every day.
- A missing bar takes the previous close as all its prices, and zero volume.
Differences from the paper: it compounds a $25,000 account and never states its half-day, tie or missing-bar rules. Our version of their calculation gives 631% against 671% published, with about 7% more trades.

## Days
2 Oct 2023 to 28 Dec 2026, fixed now. Half days are out (nine: 24 Nov 2023; 3 Jul, 29 Nov, 24 Dec 2024; 3 Jul, 28 Nov, 24 Dec 2025; 27 Nov, 24 Dec 2026). A day also needs at least 380 of 390 bars, including the first and last.
INVALID unless all hold, checked before any return is computed: 813 days, the same in minute and daily files; 9 half days; at least 796 usable; no duplicated bars; and on every usable day the first open within 0.1% and the last close within 2% of the official daily bar, and every price inside the official high and low, give or take 0.5%. All 1,430 open-year days pass these price checks.

## Luck tests for Question 1
1. **Coin-flip markets:** keep every minute's size and volume, give each minute a random direction, rebuild price and VWAP, trade the same rule. 10,000 times. p = (1 + number with a mean at least as high) / 10,001.
2. **Wrong-day test:** keep each day's list of sides, attach it to another day's moves, for every slide of 1 to n-1 days. p = (1 + slides at least as good) / n. This removes market drift and time-of-day habits.
Simulated on worthless rules in fat-tailed, clustered, drifting markets: requiring both passes 2.4 to 2.8% of the time.

## Verdict (first matching row)
| Result | Verdict |
|---|---|
| Data check fails | INVALID |
| Both p <= 0.025 | PASS |
| Mean + 1.645 x sd / sqrt(n) < 9.4bp | FAIL: an edge of 9.4bp or more is ruled out. This is not proof of no effect |
| Anything else | INCONCLUSIVE, no second try on these days |
9.4bp is the May 2022 - Sep 2023 result, itself uncertain (t 1.4).

A PASS must always be quoted with these two labels:
- **Beyond SPY:** "HOLDS BEYOND SPY" if QQQ result - 0.95 x SPY result has t >= 1.645 up to 14 Aug 2026, otherwise "MAY BE SHARED WITH SPY". 0.95 is fixed from the open years.
- **April 2025:** "DOES NOT DEPEND ON APRIL 2025" if t >= 1.96 without that month, otherwise "DEPENDS ON APRIL 2025".

## Prior knowledge and the real false-alarm rate
QQQ and SPY results move together (correlation 0.73) and SPY 2024-2026 is partly known here. If SPY's own result is about t = 1, a worthless QQQ-specific edge passes 3.6% of the time, not 2.5%; at t = 1.5, about 10%. That is why the "beyond SPY" label exists.

## Odds, stated in advance (n about 804)
| True edge before costs | PASS, sd 112 / 125bp | FAIL | INCONCLUSIVE |
|---|---|---|---|
| 15.3bp (all open years) | 97 / 93% | 0 / 0% | 3 / 6% |
| 9.4bp (since May 2022) | 66 / 57% | 5 / 5% | 29 / 38% |
| 7.7bp (half the original) | 50 / 42% | 11 / 10% | 39 / 48% |
| 5bp | 24 / 20% | 30 / 26% | 46 / 54% |
| 0 | 2.5 / 2.5% | 77 / 69% | 21 / 29% |
PASS needs a mean of about 8 to 9bp.

## Question 2 (answered only if Question 1 passes): would it have paid?
YES only if t >= 1.645 after 1 cent per share per round trip and today's US sale fee (0.206bp of each sale), with BOTH fills: a) the next bar's open; b) the next bar's average price, kept inside that bar's own high and low. Otherwise NOT SHOWN, which does not prove it cannot be traded. Commission, taxes and margin interest are left out, so this is generous.
Said in advance: a YES is unlikely. On the open years (b) already loses after costs, and since May 2022 it is about zero before costs. Much of the published profit needs the first price after each cross.

## Reported only. None may rescue a result or start a new test on these days
1 cent alone; fees as charged at the time; each year; time of day; without April 2025; 10-day blocks; longs and shorts; always long; share of days won; without the best 1%; trade-level VWAP; one minute late.

## What is known already
- 2018 to Sep 2023 QQQ is the paper's own sample (+15.3bp a day before costs, t 5.2). It is not evidence.
- SPY whole-day flips: 2024 +3.7bp a day before costs. An August 2026 project measured SPY's VWAP drift after mid-2024 at 0.69 of its history, too noisy to call. SPY 2025 to Aug 2026 was opened for the last five minutes (failed) and ranked against 71 other time slots.
- The fast move after a cross is real, not a QQQ price-feed fault: on the open years SPY moves the same way in the next minute when only QQQ has crossed (t 6.0).
- QQQ Oct to Dec 2023 minute bars, and QQQ daily bars to 2023, are on disk in the August project; another old folder has QQQ minute bars for Aug 2025 to Jan 2026. None was used for a VWAP test.
- QQQ's general path since 2023, including April 2025, is public knowledge.

## What a PASS would not mean
Not that VWAP itself matters: ordinary one-minute momentum can also pass these tests. Not forced flow, not profit after costs (Question 2), and not that it will last.

## Conduct
- Lock 1: plan, code, blind code, fetcher and all input files are hashed before any new data is fetched. The fetch needs Giacomo's go-ahead, goes to this project's own folder and prints counts only. Lock 2: the new files are hashed before the run.
- One run. A marker is written before any return is computed, and the code refuses to run again.
- INVALID: no return has been seen. Only the data may be repaired; no threshold or rule may change. Log it in AMENDMENTS.md, lock again.
- A crash after the marker: fix only the crash, keep the old marker and manifests under new names, log it, rerun the same rule.
- A second implementation, written by a separate agent from this plan alone, matched all 1,430 open days (largest difference 0.0000000001bp); one line was then added to it for the clipped average price. It is run on the same days after the test. qday.py governs; if any day differs by more than 0.001bp, the verdict is withheld until the cause is found.