# The 3pm gap: test plan 002

Written 29 Dec 2026, before any relationship between the gap and the later move was computed here.

## Question
Does SPY's distance from VWAP at 3:00pm predict its move from 3:05 to 3:55pm, and in which direction?
Negative link = price leans back to VWAP (fade). Positive = price keeps going (trend). The data picks; both are tested.

## What was already known
The August 2026 project (intraday-momentum, DECISIONS 019 and 021) found VWAP trend-following profits from 2pm to 4pm turned negative after 2024, using data to 2026. So a fade result in recent years is not a surprise finding, and 2025-2026, though still not opened by this code, is NOT clean proof for direction. Clean proof is new data from January 2027.
Plan 001 failed, so NO chop filter is used and none may be added.

## Data
SPY 1-minute bars 2007-2024, half days excluded.
- Gap = log(price at 3:00 / VWAP since 9:30). Move = log(price at 3:55 / price at 3:05). Five minutes between them so a bad 3:00 print cannot create a fake reversal.
- Both divided by the previous 20 days' average absolute 3:05-3:55 move, so 2008 and 2020 do not dominate.

## Primary tests (two; 5% split, so 2.5% each, two-sided)
Rank correlation between gap and move:
- A. All days, 2007-2024.
- B. May 2022-Dec 2024 (S&P options expire every day from May 2022).

## Pass rules, for A or B: ALL needed
1. Time-shifted fakes: two-sided p <= 2.5% (5,000 random slides of 60+ days).
2. Coin-flip market: two-sided p <= 2.5% (5,000 random directions for the move).
3. Pays its costs: always taking the side the link suggests earns more than zero per day after 1 cent plus 0.5bp per round trip.
4. Not a few big days: same sign and p <= 5% without the 1% of days with the largest scaled moves.
5. Consistent: A, same sign in at least 12 of 18 years. B, same sign in all of 2022 (from May), 2023 and 2024.

## Power
A finds a correlation of about 0.046 four times in five; B only about 0.12. A failure of B is weak evidence of nothing.

## Reported, cannot rescue a failure
- Magnet test: how often price touches the moving VWAP from 3:05 to 3:55, versus coin-flip markets with the same-sized moves.
- Is VWAP special? Same test using the plain average price, the open and yesterday's close; and VWAP with today's move so far held constant.
- Days with versus without same-day S&P options, 22 Aug 2016-Apr 2022 (Mon/Wed/Fri vs Tue/Thu).
- Above versus below VWAP; small, medium and large gaps; by year; ending at 3:30.
## Note added before locking (no real gap-move link seen)
A size check with random directions (src/size_check.py) showed the time-shift test gives false alarms 4.0% of the time in A and 3.5% in B, not 2.5%: big-gap days also have big moves, and sliding breaks that pairing. The coin-flip test keeps the pairing and is exact, so it is the deciding test. Both must still pass in rules 1 and 2; rule 4 and all secondary p-values use the coin-flip test.