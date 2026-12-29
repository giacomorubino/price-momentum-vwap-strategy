# Minute-by-minute VWAP trading, 3:00-4:00pm: test plan 003

Written 29 Dec 2026, before any minute-by-minute last-hour result was computed here.
Why: plan 002 made one trade a day. This trades every time price crosses VWAP, and separately tests bands.
Already known: plan 002 found no link between the 3pm gap and the next 50 minutes; the August project found 2-4pm trend-following turned negative after 2024. SPY 2025-2026 stays unopened by this code.

## Data
SPY 1-minute bars, 2007-2024, half days out. VWAP = running total from 9:30 of (each bar's trade-level average price x volume).
Decide on the close of a finished minute; trade at the NEXT minute's open. Everything closed at 4:00 (last trade of the 3:59 bar).

## F: flips (always in the market)
From 3:00: price above VWAP -> long, below -> short. Each cross reverses. Unlimited trades.
Fading the flips is the exact mirror before costs, so one test covers both directions.

## B: bands (fade)
Bands = VWAP +/- volume-weighted standard deviation of price since 9:30. Enter against the move at 2 to 3 deviations (last decision 3:50). Exit at or through VWAP, stop at 3 deviations, or 4:00. After a stop, wait for price to come back inside 2.

## Gate: the engine must reproduce the paper
Zarattini and Aziz, QQQ, 2 Jan 2018-28 Sep 2023, all-day flips: published 671%. Ours must be 500-850%.

## Primary tests (two; 2.5% each, two-sided)
Average daily return before costs vs 1,000 coin-flip markets: same day, same size of every last-hour minute move, random direction, VWAP and bands rebuilt, same rules traded.

## Pass rules, ALL needed (F in its profitable direction, B as stated)
1. Coin-flip p <= 2.5%. 2. Positive after 1 cent per share per round trip. 3. Without the 1% biggest days: t >= 1.65.
4. Same sign in at least 12 of 18 years. 5. Same sign since May 2022.

## Reported, cannot rescue a failure
Extra 0.5bp cost; F only after the first cross; trades one minute later; hlc3 VWAP; bands at 1, 1.5, 2.5; trades per day; win rates.