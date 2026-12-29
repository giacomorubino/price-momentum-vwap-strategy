# Result 004: last five minutes, out of sample (run once, 29 Dec 2026)

**FAIL.** On days unopened for this slot, the rule averaged -0.64bp/day before costs (t -1.17), indistinguishable from zero. An average edge of 1.13bp is ruled out (one-sided 95%); a smaller one, below about 0.26bp, is not.

402 usable days, 2 Jan 2025 to 14 Aug 2026, exactly the number expected, no missing bars or closes. Two independent implementations agree on every day. Manifest sha256 3b6f34289b49440e0a7c27e1cf128819bf5c57242acf70dcdb6ea5ffe9eff938.

- Question 1: coin-flip p 0.877; wrong-day p 0.881 (needed <= 0.05). After costs -1.00bp/day.
- Question 2 (push with the day's move): NOT SHOWN. Correlation +0.098; coin-flip p 0.212, wrong-day p 0.026. The coin flip is the trustworthy one: the wrong-day test breaks the pairing of big-move days with big closes and gives false alarms.
- Reported only: 3:55 ranked 59th of 72 slots; 2025 -0.64, 2026 -0.62; without April 2025 -0.95 (t -1.91); original rule (decide 3:55, exit last trade) -0.95 (t -1.92); exit 3:59 +0.01; enter 3:56 -0.50. (The two -0.95 figures are a coincidence, checked against the raw output.)
- Versus 2007-2024 (+1.24): difference z -3.1, p 0.002, overstated because the slot was picked for its training result.

What it does not show: that the last five minutes are random, that the earlier edge was a fluke rather than faded, or that the reverse trade works.
Both implementations use the same price files, so a shared vendor fault is not excluded.

Correction: PLAN_004 quotes 2024 as 0.31bp. That is the original rule; the final rule's 2024 figure is 0.17bp. It was only used in the power table.

Project tally: plans 001 and 002 failed; 003 passed in training for following VWAP crosses and failed for fading bands; 3:55 was then picked from 24 slot-by-period cells; its one out-of-sample test failed. Nothing here is confirmed.
2025-2026 is now spent for every last-hour idea.