# Prop firm challenges: what these strategies would be worth

Exploratory simulation, 29 December 2026. This is not a pre-registered test, and nothing here changes the verdict of plan 007 (inconclusive).

## Method

- Real day-by-day results, including the worst point inside each day, drawn in 10-day blocks. 20,000 simulated attempts per cell. Up to one year per phase and one year funded.
- Versions 1-6 use QQQ January 2018 to September 2023, the years used to choose between them, so their "full" column is flattering. "Noise band, final test" uses the 804 unseen days from October 2023 to December 2026.
- Costs per round trip: 0.5bp of traded value on futures, 0.8bp on FTMO and FundedNext index contracts.
- Edge columns: **full** = as measured after costs; **half** = half of it; **break-even** = exactly zero after costs; **no skill** = zero before costs, so costs are lost.
- Position size is the best of a coarse list at half edge, chosen on the same history.
- Payouts are cut by an assumed reliability: FTMO 0.95, Topstep 0.90, FundedNext 0.88, Tradeify 0.78. These are judgements from July 2026, not measurements.

## Expected value per attempt in dollars, after fees (pass rate)

| Firm and account | Strategy | Full | Half | Break-even | No skill |
|---|---|---|---|---|---|
| FTMO 2-Step 100K | Noise band, final test | +4,268 (45%) | +1,403 (28%) | +126 (15%) | -195 (11%) |
| FTMO 2-Step 100K | Half-hour checks | +5,384 (51%) | +2,674 (37%) | +845 (23%) | +65 (14%) |
| FTMO 2-Step 100K | Current rule | -494 (5%) | -241 (10%) | +359 (18%) | -612 (1%) |
| FundedNext 2-Step 100K | Noise band, final test | +4,305 (48%) | +1,592 (32%) | +277 (18%) | -48 (13%) |
| FundedNext 2-Step 100K | Half-hour checks | +5,472 (55%) | +2,905 (42%) | +1,083 (28%) | +258 (18%) |
| FTMO 1-Step 100K | Noise band, final test | +2,341 (44%) | +519 (28%) | -342 (13%) | -441 (10%) |
| FTMO 1-Step 100K | Half-hour checks | +858 (29%) | +233 (22%) | -228 (14%) | -391 (10%) |
| Topstep 50K | Noise band, final test | +126 (19%) | +16 (14%) | -30 (10%) | -39 (9%) |
| Topstep 50K | Half-hour checks | +334 (32%) | +128 (26%) | +33 (20%) | +10 (19%) |
| Tradeify Select Flex 50K | Noise band, final test | +155 (41%) | -63 (22%) | -139 (10%) | -148 (8%) |
| Tradeify Select Flex 50K | Half-hour checks | +107 (39%) | -16 (29%) | -88 (21%) | -111 (18%) |

All versions are in `results/prop_sim.log`.

## Findings

1. A break-even trader has a positive expected value on the two-phase accounts, because the firm carries the loss. With no costs or time limit the chance of passing FTMO's 10% then 5% targets is 1/2 x 2/3 = 33%; the simulator gives 33.2% on a plain random walk. Break-even still needs enough skill to pay trading costs.
2. The median single attempt loses the fee, even at full edge.
3. With quality held equal (same Sharpe ratio), versions trading every day beat the noise band in challenges. At a Sharpe of 0.5 on FTMO 2-Step: half-hour checks +2,814, noise band +1,590 on final-test days.
4. Frequency only helps if costs are covered. The current rule, about 16 round trips a day, is negative everywhere at full or half edge except about zero on Topstep.
5. The noise band's best day (9 April 2025, +768bp) was 248bp down inside the day, so at the $300k size it would have broken FTMO's daily limit. It still lifts the measured average.

## What the model leaves out

Wider spreads and slippage, refusals under discretionary rules, news-window restrictions on funded accounts, leverage and whole-contract limits, rule changes, firm failure, tax and eligibility. Most of the value comes from repeated payouts: if only one payout ever arrived, the final-test noise band on FTMO 2-Step would be worth about +370 at full edge and -359 at break-even (independent checker's run). An extra 0.8bp per round trip cuts it to about +2,802 and -183.

An independent simulator written from the rules matched eight cells on Topstep and FTMO 2-Step. FTMO 1-Step, FundedNext and Tradeify were checked by reading the code only.

## Rules used (read 29 December 2026; confirm at checkout)

- **FTMO 2-Step:** 10% then 5% target, 5% daily loss, 10% fixed loss, 4 trading days a phase, EUR 540 refunded with the first payout, 80% share.
- **FTMO 1-Step:** 10% target, 3% daily, 10% end-of-day trailing, best day at most half of profit, EUR 499 not refunded, 90%.
- **FundedNext Stellar 2-Step:** 8% then 5%, 5% daily, 10% fixed, 5 days a phase, $550 refunded, first payout after 21 days, 80%.
- **Topstep 50K:** $3,000 target, $2,000 end-of-day trailing loss, 55% best-day rule, $49 a month and $149 on passing, payouts capped at $2,000, 90%.
- **Tradeify Select Flex 50K:** $3,000 target, $2,000 end-of-day trailing loss, 40% best-day rule, $174, payouts capped at $2,500, 90%.
- Not simulated: My Funded Futures, Take Profit Trader, Apex. Alpha Futures was excluded after losing its platforms and leaving some payouts unpaid in July 2026.