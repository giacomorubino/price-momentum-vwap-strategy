# Price Momentum / VWAP Strategy

A pre-registered test of whether intraday price momentum around VWAP makes money on QQQ and SPY.

**Bottom line (29 December 2026): not proven, not traded.** The best version, a published "noise band", made +3.0bp a day after costs on 804 unseen QQQ days (2 Oct 2023 to 28 Dec 2026). It missed the pass mark set in advance (3.0% chance of luck, 2.5% allowed). The best 8 days made all of the profit.

1bp is 0.01%, so 3bp a day is about $15 on $50,000, before commissions and tax.

## The idea

VWAP is the average price paid so far today, weighted by volume. The first guess was that price is pulled back to VWAP. The data said the opposite: moves away from VWAP tended to continue, so every version here follows the move.

## The final strategy: noise band

From Zarattini, Aziz and Barbon (2024), "Beat the Market" (SSRN 4824172), applied unchanged to QQQ without leverage.

1. `s` = the average distance from the open at this time of day, over the previous 14 usable days.
2. Upper line = the higher of today's open and yesterday's close, times (1 + s). Lower line = the lower of the two, times (1 - s).
3. At 10:00, 10:30, ... 15:30 New York: go long if price is above the upper line and VWAP; go short if it is below the lower line and VWAP; otherwise hold cash.
4. Close everything at 16:00. Trades fill at the next minute's average price.

## Results

### Choosing between six versions (QQQ, Jan 2018 to Sep 2023, after costs)

| Version | bp a day | Sharpe | Round trips a day |
|---|---|---|---|
| 1. Current rule: flip on every VWAP cross | -2.2 | -0.29 | 16.3 |
| 2. Buffer: ignore small crosses | +5.0 | 0.71 | 3.2 |
| 3. Buffer + stop at VWAP | +5.7 | 0.87 | 4.6 |
| 4. Buffer, volatile days only | +4.2 | 0.64 | 2.0 |
| 5. VWAP rule checked every half hour | +7.4 | 1.08 | 3.0 |
| **6. Noise band** | **+6.2** | **1.73** | **0.9** |

These years were already studied, so the figures flatter every version. On SPY 2007-2017 the noise band made +2.9bp a day, but +1.3bp without 2008, and its authors had used those years.

### Final test, run once (QQQ, 2 Oct 2023 to 28 Dec 2026)

| Condition | Needed | Result | |
|---|---|---|---|
| Profit over the whole period | p <= 0.025 | +3.0bp a day, p 0.030 | missed |
| Profit in 2025-26 alone | p <= 0.10 | +3.7bp a day, p 0.055 | met |
| Beats coin-flip markets | p <= 0.05 | p 0.026 | met |
| Beats the right trades on the wrong days | p <= 0.05 | p 0.020 | met |

**Verdict: inconclusive.** An edge of 5bp is not ruled out, and neither is zero. The worst fall from a peak was 10.3%. The same rule on SPY to mid-August 2026 made about nothing (+0.15bp a day).

### Everything tried

| Plan | Question | Outcome |
|---|---|---|
| 001 | Can we predict whether SPY's last hour will be choppy? | No |
| 002 | Does the 3pm gap to VWAP predict the last hour? | No |
| 003 | Flip on every cross, 3 to 4pm, SPY | Worked in training, mostly faded after May 2022 |
| 004 | Last five minutes only, SPY, unseen 2025 to Aug 2026 | Failed: -0.6bp a day |
| 005 | All-day flips on unseen QQQ | Locked, never run; replaced by 006 |
| 006 | Six versions: choose on QQQ, confirm on SPY | Noise band chosen and confirmed |
| 007 | Noise band on unseen QQQ | **Inconclusive** |

A side study of 877 SPY crosses (`RESULT_speed.md`) found no sign that waiting up to 20 seconds after a signal costs anything.

## How the testing was kept honest

- Each plan was written, and hashed with SHA-256, before its result was seen. See `PLAN*.md` and `MANIFEST*.json`.
- Final test data was opened once. The code refuses to run a second time.
- Results were compared with markets where every minute's direction is a coin flip, and with the same trades placed on the wrong days.
- A second version, written separately from the plan alone, matched every day of the final test.
- Mistakes and changes are logged in `AMENDMENTS.md` and in the results files. One matters most: an earlier project had already rejected the noise band on SPY because it faded in 2025-26, and that was missed when plan 006 was written.

## Limits

- The final data is spent. No variation of the noise band should be tested on it.
- At 3bp a day, proving the edge on new days would take about nine years.
- Fills are assumed, not real. No order has ever been sent.
- This is research, not investment advice.

## Files

- `PLAN*.md`, `RESULT*.md`: each question, its rules fixed in advance, and what happened
- `src/sixrule.py`: the six versions. `src/nb.py`: the final test. `src/sixblind.py`: the independent second version
- `src/qday.py`: data loading, checks and VWAP. `src/speed.py`, `src/speedrep.py`: the speed study
- `results/`: logs and daily results in bp

## Running it

Needs Python 3.12, numpy, pandas, scipy and pyarrow. Price data is not included, because it is licensed from Massive (formerly Polygon) and LSEG. The code expects 1-minute files in a sibling project, `../intraday-momentum/data/raw/polygon`, and that project's download tool. `src/vixfetch.py` rebuilds the VIX history from FRED with your own key. `.gitattributes` keeps every file byte for byte, so the hashes in the manifests can be checked.

## Main sources

- Zarattini and Aziz, "Volume Weighted Average Price (VWAP): The Holy Grail for Day Trading Systems", SSRN 4631351
- Zarattini, Aziz and Barbon, "Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)", SSRN 4824172
- Gao, Han, Li and Zhou, "Market Intraday Momentum", Journal of Financial Economics, 2018
- Baltussen, Da, Lammers and Martens, "Hedging Demand and Market Intraday Momentum", Journal of Financial Economics, 2021
- de Lataillade, Deremble, Potters and Bouchaud, "Optimal Trading with Linear Costs", 2012

## Prop firm challenges

An exploratory simulation of these strategies in prop firm challenges is in [docs/PROP_FIRMS.md](docs/PROP_FIRMS.md).
