# Price Momentum / VWAP Strategy

An intraday momentum strategy on QQQ, the fund that tracks the Nasdaq-100. It waits for a move that is unusually large for the time of day, follows it, and is flat by the close.

## How it works

Most intraday moves are noise. A few are the start of a trend. The strategy uses a **noise band**, the range QQQ normally covers by each time of day, to tell the two apart.

1. **Measure what is normal.** For each time of day, take the average distance from the open over the previous 14 days. Draw a band that far above and below today's open and yesterday's close.
2. **Wait for a breakout.** Every half hour from 10:00 to 15:30 in New York, compare the price with the band and with VWAP, the day's average price weighted by volume.
   - Above both: buy.
   - Below both: sell short.
   - Anything else: stay in cash.
3. **Follow the move, then get out.** Hold while the breakout lasts, leave if a half-hourly check finds the price back inside, and close everything at 16:00.

The rule comes from Zarattini, Aziz and Barbon (2024) and is applied here to QQQ without leverage. Exact definitions are in [PLAN_007.md](PLAN_007.md).

## Performance

After costs, with no leverage.

| | Backtest | Out-of-sample (OOS) |
|---|---:|---:|
| Period | Jan 2018 - Sep 2023 | Oct 2023 - Dec 2026 |
| Trading days | 1,416 | 804 |
| Total return | +109.1% | +26.1% |
| Annualised return | 14.0% | 7.5% |
| Annualised volatility | 9.0% | 8.3% |
| **Sharpe ratio** | **1.50** | **0.91** |
| Sharpe, 95% range | 0.68 to 2.33 | -0.19 to 2.01 |
| **Sortino ratio** | **2.78** | **1.93** |
| **Maximum drawdown** | **-4.8%** | **-9.9%** |
| Calmar ratio | 2.95 | 0.76 |
| Profit factor | 1.44 | 1.28 |
| Win rate, days traded | 44.8% | 44.4% |
| Average win / average loss | 1.77 | 1.60 |
| Share of days traded | 59% | 57% |
| Correlation with QQQ | -0.08 | -0.03 |
| t-statistic | 3.57 | 1.63 |
| **p-value** | **< 0.001** | **0.030** |

The p-value tests whether average daily profit is above zero (one-sided bootstrap). The significance level set in advance for the OOS test was 0.025. The strategy was selected on the backtest years, so those figures are flattering. The OOS data was opened once, with the rules locked.

### Compared with a coin flip

The same rule was run on 10,000 made-up markets. Each keeps the real size of every one-minute move but decides its direction by coin flip, so there is no trend to find.

| Average profit per day, before costs | Backtest | Out-of-sample |
|---|---:|---:|
| Strategy | +6.6 bp | +3.7 bp |
| Average coin flip | 0.0 bp | 0.0 bp |
| Best 5% of coin flips | above +2.8 bp | above +3.1 bp |
| **Coin flips beaten** | **99.99%** | **97.4%** |
| p-value | < 0.001 | 0.026 |

1 bp is 0.01%, or $1 for every $10,000 traded.

![Growth of $100 after costs over the backtest and out-of-sample periods, with drawdowns below](docs/img/equity_curve.png)

![Distribution of 10,000 coin-flip results with the strategy marked, for the backtest and out-of-sample periods](docs/img/coin_flip.png)

## Prop firm challenges

The strategy made money out of sample, but the evidence is inconclusive for trading it live with real capital. A prop firm challenge has a different payoff, and a small or uncertain edge can be worth more there.

**The asymmetry.** You pay a fixed fee to trade a simulated account. If you reach the profit targets without breaking the loss limits, you keep most of what the account then makes. The most you can lose is the fee, while the upside stays open. That is a convex payoff, much like buying an option.

**The account used here:** FTMO $100k 2-Step. Reach +10%, then +5%, without losing 5% in a day or 10% overall. The fee is about $635, refunded with the first payout, and the trader keeps 80% of profits.

### Expected value per account

100,000 simulated accounts built from the OOS days, each followed for three years, holding $175k per trade, which is 1.75 times the account. The three columns show what happens if the true edge is smaller than the one measured.

| Per $100k account | OOS edge | Half the edge | Break-even after costs |
|---|---:|---:|---:|
| Chance of passing | 73% | 46% | 23% |
| Chance of at least one payout | 69% | 41% | 19% |
| **Expected value after the fee** | **+$13,007** | **+$4,634** | **+$1,009** |
| Average profit when paid | +$19,170 | +$12,089 | +$8,039 |
| Best 5% of accounts | above $43,892 | above $26,030 | above $11,199 |
| Typical (median) account | +$7,715 | -$635 | -$635 |
| Most you can lose | -$635 | -$635 | -$635 |

At half the edge or less, most accounts lose the fee. The expected value then comes from the minority that are paid many times that.

### Why several accounts help

One account can easily fail. Several, bought **one after another** when the last one closes, give the asymmetry more chances to show up within the same three years.

| Chance of being ahead overall | OOS edge | Half the edge | Break-even after costs |
|---|---:|---:|---:|
| 1 account | 69% | 41% | 19% |
| Up to 2 accounts | 86% | 59% | 31% |
| Up to 4 accounts | 89% | 66% | 37% |
| Up to 6 accounts | 89% | 66% | 37% |

Running copies at the same time does something different. It multiplies the expected value, but copies take the same trades, so they pass or fail together. At half the edge, four copies are worth +$18,537 on average against +$7,706 for up to four in turn, but the chance of losing all four fees is 59% against 9%.

### Three years of accounts, simulated

![Monte Carlo of cash to the trader over three years, for the measured edge and for half of it](docs/img/ftmo_monte_carlo.png)

Each of the 10,000 runs trades one account at a time and buys a new one whenever an account is closed. It draws its days in 10-day blocks from the out-of-sample period. It also draws its own true edge, because the measured edge is itself uncertain (+3.0 bp a day, give or take 1.9).

| After three years | OOS edge | Half the edge |
|---|---:|---:|
| Chance of being ahead | 81% | 62% |
| Median run | +$15,780 | +$4,109 |
| Average run | +$20,196 | +$10,363 |
| 5th to 95th percentile | -$2,540 to +$59,387 | -$3,810 to +$43,798 |
| Accounts bought, on average | 2.2 | 2.9 |
| Runs never paid | 15% | 31% |

The median run is still behind after its first year. After one year, 42% of runs are ahead at the measured edge and 26% at half of it.

The simulations assume a cost of 0.8 bp per round trip and that 95% of payouts owed arrive. They leave out news restrictions, payout refusals and rule changes. Rules, method and other firms are in [docs/PROP_FIRMS.md](docs/PROP_FIRMS.md).

## Repository

- [docs/METHODOLOGY.md](docs/METHODOLOGY.md): how the testing was done, how each statistic is computed, the full research log and the limits
- `PLAN*.md`, `RESULT*.md`: each question, its rules fixed in advance, and what happened
- `src/nb.py`: the strategy and its OOS test. `src/readme_stats.py`, `src/readme_plots.py`: the numbers and charts on this page. `src/prop_sim.py`, `src/ftmo_mc.py`: the challenge simulators
- `results/`: logs and daily results

Needs Python 3.12, numpy, pandas, scipy, pyarrow and matplotlib. Price data is licensed from Massive (formerly Polygon) and LSEG, so it is not included. Setup notes and sources are in [docs/METHODOLOGY.md](docs/METHODOLOGY.md).

Research only, not investment advice.