"""B3 numbers: what a 250-dollar risk unit buys per instrument, after costs."""
import json

from sizing import (CONTRACTS, RISK_UNIT, breakeven_win_rate, contracts_for_stop,
                    cost_in_r, risk_for_stop, round_trip_cost, stop_points_for_risk,
                    stop_ticks_for_risk)

STOPS = [5, 10, 15, 20, 30, 50]


def main():
    rows = []
    for symbol, c in CONTRACTS.items():
        rows.append({
            "symbol": symbol,
            "name": c.name,
            "dollars_per_point": c.dollars_per_point,
            "tick_size": c.tick_size,
            "dollars_per_tick": round(c.dollars_per_tick, 2),
            "round_trip_cost": round(round_trip_cost(c), 2),
            "cost_in_r_pct": round(100 * cost_in_r(c), 2),
            "stop_points_at_1_contract": round(stop_points_for_risk(c), 2),
            "stop_ticks_at_1_contract": stop_ticks_for_risk(c),
            "breakeven_1r_pct": round(100 * breakeven_win_rate(c, 1.0), 2),
            "breakeven_2r_pct": round(100 * breakeven_win_rate(c, 2.0), 2),
            "breakeven_3r_pct": round(100 * breakeven_win_rate(c, 3.0), 2),
            "contracts_by_stop": {
                str(s): {"contracts": contracts_for_stop(c, s),
                         "risk": round(risk_for_stop(c, s, max(contracts_for_stop(c, s), 1)), 2)}
                for s in STOPS
            },
        })
    out = {
        "risk_unit": RISK_UNIT,
        "assumptions": {
            "commission_per_side": 1.25,
            "slippage_ticks_per_side": 1,
            "note": "commission and slippage are stated assumptions, not a broker quote",
        },
        "instruments": rows,
    }
    with open("results.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)

    print(f"risk unit {RISK_UNIT:.0f} USD, commission 1.25/side, slippage 1 tick/side")
    print(f"{'sym':<5}{'cost':>8}{'cost %R':>9}{'stop pts':>10}{'ticks':>8}{'BE 1R':>8}{'BE 2R':>8}{'BE 3R':>8}")
    for r in rows:
        print(f"{r['symbol']:<5}{r['round_trip_cost']:>8.2f}{r['cost_in_r_pct']:>8.2f}%"
              f"{r['stop_points_at_1_contract']:>10.2f}{r['stop_ticks_at_1_contract']:>8}"
              f"{r['breakeven_1r_pct']:>7.1f}%{r['breakeven_2r_pct']:>7.1f}%{r['breakeven_3r_pct']:>7.1f}%")
    print()
    for r in rows:
        line = "  ".join(f"{s}pt:{r['contracts_by_stop'][str(s)]['contracts']}" for s in STOPS)
        print(f"{r['symbol']:<5} contracts allowed by stop size: {line}")


if __name__ == "__main__":
    main()
