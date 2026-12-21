# sizing

What a fixed risk unit actually buys, after costs.

The question this answers: at 250 dollars of risk per trade, how much stop
distance does each futures contract give me once commission and slippage are
paid, and what win rate does that force?

## Run

```bash
python3 test_sizing.py      # 13 tests
python3 measure_sizing.py   # prints the table, writes results.json
```

## Results

Risk unit 250 USD. Assumptions, stated as assumptions: 1.25 USD commission per
contract per side, one tick of slippage on entry and one on exit.

| symbol | round-trip cost | cost as % of R | max stop at 1 contract | ticks | breakeven 1R | 2R | 3R |
|---|---|---|---|---|---|---|---|
| NQ | 12.50 | 5.00% | 11.88 pt | 47 | 52.5% | 35.0% | 26.2% |
| MNQ | 3.50 | 1.40% | 123.25 pt | 493 | 50.7% | 33.8% | 25.4% |
| GC | 22.50 | 9.00% | 2.27 pt | 22 | 54.5% | 36.3% | 27.2% |
| MGC | 4.50 | 1.80% | 24.55 pt | 245 | 50.9% | 33.9% | 25.4% |

Contracts allowed at a given stop distance, never exceeding the risk unit:

| symbol | 5 pt | 10 pt | 15 pt | 20 pt | 30 pt | 50 pt |
|---|---|---|---|---|---|---|
| NQ | 2 | 1 | 0 | 0 | 0 | 0 |
| MNQ | 18 | 10 | 7 | 5 | 3 | 2 |
| GC | 0 | 0 | 0 | 0 | 0 | 0 |
| MGC | 4 | 2 | 1 | 1 | 0 | 0 |

## What it says

- At 250 dollars of risk, one NQ contract gives 11.88 points of stop, 47 ticks,
  once 12.50 of costs are paid. That is the entire room.
- A 15-point stop on NQ is 300 dollars of movement before costs, so the answer
  is zero contracts. The trade is not too risky, it is simply not available at
  this risk unit.
- Full gold (GC) costs 22.50 per round trip, 9% of the risk unit, and leaves
  2.27 points of stop. At 250 risk, GC is effectively out of reach.
- Micro contracts are the only way this risk unit works with a stop wider than
  the noise: MNQ leaves 123 points, MGC leaves 24.55 points (245 ticks).
- Costs move the bar on the win rate too: NQ needs 52.5% at a 1R target, 35.0%
  at 2R, 26.2% at 3R. GC needs 54.5% at 1R.

## Caveats

- Commission and slippage are assumptions, not a broker quote. Change the two
  constants at the top of sizing.py and every number moves.
- Slippage is modelled as exactly one tick per side. On a stop run it is worse.
- No funding, no overnight margin, no taxes, no partial fills.
- Breakeven win rate assumes a fixed R multiple and no scaling out. Real exits
  are messier, which usually makes the required win rate higher, not lower.
