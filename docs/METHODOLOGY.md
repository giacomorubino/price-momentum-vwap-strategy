# Methodology and limits

## How the testing was kept honest

- Each plan was written, and hashed with SHA-256, before its result was seen. The earlier plans, their hashes, results and logs were removed to keep this repository short. They are all in [the full record](https://github.com/giacomorubino/price-momentum-vwap-strategy/tree/75c79d7b39c51d080d45761e3a738cb777d177cd).
- The out-of-sample data was opened once. The code refuses to run a second time.
- Results were compared with markets where every minute's direction is a coin flip, and with the same trades placed on the wrong days (p 0.020 out of sample).
- A second version, written separately from the plan alone, matched every out-of-sample day.
- One mistake matters most: an earlier project had already rejected the noise band on SPY because it faded in 2025-26, and that was missed when plan 006 was written.

## How the noise band was chosen

The noise band was one of six versions compared on the backtest years, with the list fixed in advance. It had the best Sharpe ratio and was the only one taken out of sample. No best-of-six in 1,000 coin-flip markets matched it (p 0.001), but the backtest still flatters it, because the winner was picked on those years.

| Version | Net bp a day | Sharpe | Round trips a day |
|---|---|---|---|
| Flip on every VWAP cross | -2.2 | -0.29 | 16.3 |
| Buffer: ignore small crosses | +5.0 | 0.71 | 3.2 |
| Buffer + stop at VWAP | +5.7 | 0.87 | 4.6 |
| Buffer, volatile days only | +4.2 | 0.64 | 2.0 |
| VWAP rule checked every half hour | +7.4 | 1.08 | 3.0 |
| **Noise band** | **+6.2** | **1.73** | **0.9** |

This comparison charged 0.5bp a round trip. The README uses the stricter out-of-sample cost model for both periods, which lowers the noise band's backtest to +5.4bp a day and a Sharpe of 1.50.

On SPY 2007-2017 the noise band made +2.9bp a day, or +1.3bp without 2008. Its authors had used those years.

## Full research log

| Plan | Question | Outcome |
|---|---|---|
| 001 | Can we predict whether SPY's last hour will be choppy? | No |
| 002 | Does the 3pm gap to VWAP predict the last hour? | No |
| 003 | Flip on every cross, 3 to 4pm, SPY | Worked in training, mostly faded after May 2022 |
| 004 | Last five minutes only, SPY, unseen 2025 to Aug 2026 | Failed: -0.6bp a day |
| 005 | All-day flips on unseen QQQ | Locked, never run; replaced by 006 |
| 006 | Six versions: choose on QQQ, confirm on SPY | Noise band chosen and confirmed |
| 007 | Noise band on unseen QQQ | Inconclusive: p 0.030 against 0.025 set in advance |

A side study of 877 SPY crosses found no sign that waiting up to 20 seconds after a signal costs anything.

## Corrections

- **Data, before the final test.** US exchanges began overnight trading on 6 December 2026, and the vendor's daily bars then carried the date of the evening before. `src/nbrepair.py` moves those labels to the right trading day. No price or rule was changed.
- **Prop firm figures, after they were published.** The first simulation gave each challenge phase a one-year limit that the firms do not set. Fixing it changed the trade size on this page from $250k to $175k. That size was chosen after the out-of-sample days had been seen, so it is not an independent result.

## How the README statistics are computed

- Daily returns after costs, no leverage, no interest on idle cash. Days with no trade count as zero. Half days are left out.
- Costs: 3 cents a share per round trip plus the US sale fee, about 1.2bp a day in the backtest and 0.6bp out of sample.
- Ratios use 252 days a year and no risk-free rate. The Sharpe range is an approximate 95% interval.
- Drawdown and total return compound daily.
- p-value: one-sided, 10,000 resamples in 10-day blocks, testing whether average daily profit after costs is above zero.
- Coin-flip p-value: share of 10,000 coin-flip markets in which the same rule earned at least as much before costs.
- `src/readme_stats.py` computes the numbers and `src/readme_plots.py` draws the charts.

## Terms in plan 007

- **Usable day:** at least 380 of the 390 one-minute bars, with the first and last present, and not a half day.
- **Coin-flip markets:** every one-minute move keeps its size and gets a random direction. **Wrong days:** the same positions applied to other days' prices, for every possible shift.
- **Plans 005 and 006**, which it refers to, are in the full record linked above.

## Limits

- The out-of-sample data is spent. No variation of the noise band should be tested on it.
- The best 8 out-of-sample days made all of the profit. One day, 9 April 2025, made about a third.
- The same rule on SPY to mid-August 2026 made about nothing (+0.15bp a day).
- Holding QQQ had a higher out-of-sample Sharpe (1.02 against 0.91, before dividends), with a deeper worst fall (23% against 10%).
- At 3bp a day, proving the edge on new days would take about nine years.
- Fills are assumed, not real. No order has ever been sent.
- This is research, not investment advice.

## Prop firm simulation

The three-year Monte Carlo (`src/ftmo_mc.py`) works as follows.

- 10,000 runs of 756 trading days, holding $175k per trade on a $100k account. Days come in 10-day blocks from the 804 out-of-sample days, keeping each day's profit, its worst point inside the day and its trades together.
- Each run draws its own true edge from a normal distribution around the measured one (or half of it), with the measured edge's standard error of 1.9bp a day. At the measured edge, 5% of runs therefore have a true edge below zero; at half of it, 21%.
- FTMO rules are checked every day against the worst point inside the day: 5% daily loss, 10% overall loss, targets of 10% and 5%, at least 4 trading days a phase. There is no time limit.
- A funded account pays out every 10 trading days when in profit. The trader keeps 80% and gets the fee back with the first payout. Each payout arrives with probability 95%.
- A closed account is replaced the next day for a new $635 fee.
- A second version, written as a plain loop, matched the fast one exactly on 600 runs.
- The edge is assumed to last for three years, and FTMO's rules to stay the same. Neither is guaranteed.

Method, rules, other firms and what is left out: [PROP_FIRMS.md](PROP_FIRMS.md).

## Running it

The code expects 1-minute files in a sibling project, `../intraday-momentum/data/raw/polygon`, and that project's download tool. `src/vixfetch.py` rebuilds the VIX history from FRED with your own key.

## Sources

- Zarattini, Aziz and Barbon, "Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)", SSRN 4824172
- Zarattini and Aziz, "Volume Weighted Average Price (VWAP): The Holy Grail for Day Trading Systems", SSRN 4631351
- Gao, Han, Li and Zhou, "Market Intraday Momentum", Journal of Financial Economics, 2018
- Baltussen, Da, Lammers and Martens, "Hedging Demand and Market Intraday Momentum", Journal of Financial Economics, 2021
- de Lataillade, Deremble, Potters and Bouchaud, "Optimal Trading with Linear Costs", 2012
