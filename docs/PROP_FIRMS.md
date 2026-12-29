# Prop firm challenges: what these strategies would be worth

Exploratory simulation, 29 December 2026. This is not a pre-registered test, and nothing here changes the verdict of plan 007 (inconclusive). Corrected the same day: the first version gave each phase a one-year limit that the firms do not have (see `AMENDMENTS.md`).

## Method

- Real day-by-day results, including the worst point inside each day, drawn in 10-day blocks. 20,000 simulated attempts per cell, 100,000 for the noise band on FTMO 2-Step. Each account is followed for three years from the day it is bought. No phase has its own time limit, because the rules below set none.
- Versions 1-6 use QQQ January 2018 to September 2023, the years used to choose between them, so their "full" column is flattering. "Noise band, final test" uses the 804 unseen days from October 2023 to December 2026.
- Costs per round trip: 0.5bp of traded value on futures, 0.8bp on FTMO and FundedNext index contracts.
- Edge columns: **full** = as measured after costs; **half** = half of it; **break-even** = exactly zero after costs; **no skill** = zero before costs, so costs are lost.
- Position size is the best of a coarse list at half edge, chosen on the same history. For the noise band on FTMO 2-Step that is $175k per trade on $100k. The 2018-2023 days, given the later and lower edge, also favour about $100k to $175k (`results/prop_size.log`).
- Payouts are cut by an assumed reliability: FTMO 0.95, Topstep 0.90, FundedNext 0.88, Tradeify 0.78. These are judgements from July 2026, not measurements.

## Expected value per attempt in dollars, after fees (pass rate)

| Firm and account | Strategy | Full | Half | Break-even | No skill |
|---|---|---|---|---|---|
| FTMO 2-Step 100K | Noise band, final test | +13,007 (73%) | +4,634 (46%) | +1,009 (23%) | +278 (16%) |
| FTMO 2-Step 100K | Half-hour checks | +10,441 (66%) | +4,572 (49%) | +1,145 (27%) | +2 (13%) |
| FTMO 2-Step 100K | Current rule | -546 (3%) | -263 (9%) | +749 (23%) | -627 (0%) |
| FundedNext 2-Step 100K | Noise band, final test | +12,097 (79%) | +4,629 (52%) | +1,079 (26%) | +373 (18%) |
| FundedNext 2-Step 100K | Half-hour checks | +10,384 (69%) | +4,722 (52%) | +1,396 (31%) | +189 (17%) |
| FTMO 1-Step 100K | Noise band, final test | +7,568 (82%) | +2,149 (52%) | +27 (23%) | -288 (15%) |
| FTMO 1-Step 100K | Half-hour checks | +8,737 (71%) | +3,757 (54%) | +820 (31%) | -118 (16%) |
| Topstep 50K | Noise band, final test | +208 (21%) | +9 (15%) | -44 (11%) | -47 (10%) |
| Topstep 50K | Half-hour checks | +265 (31%) | +85 (25%) | +5 (20%) | -9 (18%) |
| Tradeify Select Flex 50K | Noise band, final test | +347 (75%) | -3 (40%) | -134 (14%) | -148 (10%) |
| Tradeify Select Flex 50K | Half-hour checks | +409 (80%) | +32 (53%) | -132 (20%) | -155 (11%) |

All versions are in `results/prop_sim.log`.

## Findings

1. A break-even trader has a positive expected value on the two-phase accounts, because the firm carries the loss. With no costs or time limit the chance of passing FTMO's 10% then 5% targets is 1/2 x 2/3 = 33%; the simulator gives 33.0% on a plain random walk. Break-even still needs enough skill to pay trading costs.
2. At half edge or less, the median single attempt on the noise band loses the fee. At full edge on FTMO 2-Step it makes about $7,700.
3. With quality held equal (same Sharpe ratio), trading every day gives no clear advantage. At a Sharpe of 0.5 on FTMO 2-Step: half-hour checks +4,833, noise band +5,176 on final-test days and +3,129 on 2018-2023 days. The advantage reported earlier came from the time limit that does not exist.
4. Frequency only helps if costs are covered. The current rule, about 16 round trips a day, is negative everywhere at full or half edge except about zero on Topstep.
5. The noise band's best day (9 April 2025, +768bp) was 248bp down inside the day, so at $200k per trade or more it would have broken FTMO's daily limit. At $175k the account survives it. Without that day the FTMO 2-Step figures fall to +8,775 at full edge and +3,829 at half.

## What the model leaves out

Wider spreads and slippage, refusals under discretionary rules, news-window restrictions on funded accounts, leverage and whole-contract limits, rule changes, firm failure, tax and eligibility. Most of the value comes from repeated payouts: if only one payout ever arrived, the final-test noise band on FTMO 2-Step would be worth about +794 at full edge and -254 at break-even. An extra 0.8bp per round trip cuts it to about +8,424 and +281.

Before the time-limit correction, an independent simulator written from the rules matched eight cells on Topstep and FTMO 2-Step. The corrected simulator was checked against a plain one-account-at-a-time version for all five firms: 600 accounts per firm and strategy, no difference.

## Rules used (read 29 December 2026; confirm at checkout)

- **FTMO 2-Step:** 10% then 5% target, 5% daily loss, 10% fixed loss, 4 trading days a phase, EUR 540 refunded with the first payout, 80% share.
- **FTMO 1-Step:** 10% target, 3% daily, 10% end-of-day trailing, best day at most half of profit, EUR 499 not refunded, 90%.
- **FundedNext Stellar 2-Step:** 8% then 5%, 5% daily, 10% fixed, 5 days a phase, $550 refunded, first payout after 21 days, 80%.
- **Topstep 50K:** $3,000 target, $2,000 end-of-day trailing loss, 55% best-day rule, $49 a month and $149 on passing, payouts capped at $2,000, 90%.
- **Tradeify Select Flex 50K:** $3,000 target, $2,000 end-of-day trailing loss, 40% best-day rule, $174, payouts capped at $2,500, 90%.
- Not simulated: My Funded Futures, Take Profit Trader, Apex. Alpha Futures was excluded after losing its platforms and leaving some payouts unpaid in July 2026.