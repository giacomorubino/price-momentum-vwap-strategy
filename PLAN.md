# Last-hour chop: test plan 001

Written 29 Dec 2026, before any relationship between predictors and outcome was computed.

## Question
Using only what is known beforehand, can we predict how choppy SPY will be from 3:05 to 3:55pm New York time?
This is NOT a trading test. A choppy hour does not mean price returns to VWAP; that is plan 002 (the 3pm gap).

## Data
SPY 1-minute bars (Polygon), 2007-2024. **2025-2026 is sealed: the code never opens those files.** SPY was used in earlier VWAP trend tests, so this is exploratory evidence, not final proof. Half days excluded.

## Outcome
Efficiency ratio ER = |net move| / sum of |moves|, 3:05 to 3:55pm. 0 = pure chop, 1 = straight line.
- ER1 (primary): 50 one-minute moves. ER5 (must also pass): 10 five-minute moves.
- Why both: in quiet markets one-minute prices bounce between bid and ask, which looks like chop but is not tradeable. Five-minute moves mostly remove that.

## Predictors (fixed; none added or dropped after seeing results)
Round 1, known by 9:25am: log VIX (previous close); CPI or jobs day; scheduled Fed day; size of overnight move; pre-market volume.
Round 2, adds by 2:55pm: VWAP crossings since 10:00 (5-minute steps); ER so far (5-minute steps); volume so far; distance from VWAP.
Sizes and volumes are relative to their own previous 20 days. Ten-minute gap between the last predictor and the outcome.

## Model
Plain linear regression. Train on all earlier years, predict the next: 13 unseen years, 2012-2024. No tuning.

## Pass rules: each round must meet ALL of these
1. **Beats simple guesses.** Skill = 1 - (model squared error / best of two guesses), where the guesses are the long-run average and the last 60 days' average. Skill > 0, and only 1.25% of time-shifted fakes do as well.
2. **Beats a coin-flip market.** Keep the size of every minute's move but flip a coin for its direction, 1,000 times, refitting each time. Real skill AND real rank correlation must beat 98.75% of coin-flip markets.
3. **Better than guessing choppy / not choppy.** Balanced accuracy at least 52% (coin = 50%), time-shift p <= 1.25%.
4. **Not price bounce.** On ER5: skill > 0 with time-shift p <= 5%.
5. **Not one lucky spell.** Rank correlation positive in at least 9 of 13 years, and in both 2012-Apr 2022 and May 2022-2024 (daily S&P option expiries began May 2022).
1.25% = 2.5% split over two rounds.

**Time-shifted fakes:** slide the whole outcome history by a random 60+ days, 1,000 times, and refit. This keeps slow drifts in both series but breaks any same-day link.

## Reported, cannot rescue a failure
- Do choppy and trending hours exist beyond luck? Spread of real ER vs coin-flip ER; variance ratio.
- Each predictor alone, corrected for testing nine; coefficients; top vs bottom fifth of forecasts; without Fed days; Round 2 vs Round 1.

## Rules
Plan and code are hashed before the first result. Later changes go in AMENDMENTS.md with what was already known. If this fails, 2025-2026 stays sealed for one revised attempt.