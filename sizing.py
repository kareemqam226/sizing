"""Position sizing with real costs, at a fixed risk unit (B3).

The question: at a 250-dollar risk per trade, how much room does each
instrument actually give me once commission and slippage are paid?

Costs are stated assumptions, not quotes from a broker: commission per side
per contract, plus one tick of slippage on entry and one on exit.
"""
from __future__ import annotations

from dataclasses import dataclass

RISK_UNIT = 250.0          # dollars risked per trade
COMMISSION_PER_SIDE = 1.25  # assumption, dollars per contract per side
SLIPPAGE_TICKS_PER_SIDE = 1


@dataclass(frozen=True)
class Contract:
    symbol: str
    name: str
    dollars_per_point: float
    tick_size: float

    @property
    def dollars_per_tick(self) -> float:
        return self.dollars_per_point * self.tick_size


CONTRACTS = {
    "NQ": Contract("NQ", "E-mini Nasdaq 100", 20.0, 0.25),
    "MNQ": Contract("MNQ", "Micro E-mini Nasdaq 100", 2.0, 0.25),
    "GC": Contract("GC", "Gold", 100.0, 0.1),
    "MGC": Contract("MGC", "Micro Gold", 10.0, 0.1),
}


def round_trip_cost(contract: Contract, contracts: int = 1) -> float:
    """Commission both sides plus one tick of slippage on each side."""
    commission = 2 * COMMISSION_PER_SIDE * contracts
    slippage = 2 * SLIPPAGE_TICKS_PER_SIDE * contract.dollars_per_tick * contracts
    return commission + slippage


def stop_points_for_risk(contract: Contract, risk: float = RISK_UNIT, contracts: int = 1) -> float:
    """How far the stop can sit, in points, after paying the costs."""
    room = risk - round_trip_cost(contract, contracts)
    if room <= 0:
        return 0.0
    return room / (contract.dollars_per_point * contracts)


def stop_ticks_for_risk(contract: Contract, risk: float = RISK_UNIT, contracts: int = 1) -> int:
    return int(stop_points_for_risk(contract, risk, contracts) / contract.tick_size)


def risk_for_stop(contract: Contract, stop_points: float, contracts: int = 1) -> float:
    """Total dollars at risk for a given stop distance, costs included."""
    move = stop_points * contract.dollars_per_point * contracts
    return move + round_trip_cost(contract, contracts)


def contracts_for_stop(contract: Contract, stop_points: float, risk: float = RISK_UNIT) -> int:
    """Whole contracts that keep the total risk at or under the risk unit."""
    n = 0
    while risk_for_stop(contract, stop_points, n + 1) <= risk:
        n += 1
        if n > 10_000:
            break
    return n


def breakeven_win_rate(contract: Contract, target_r: float, risk: float = RISK_UNIT,
                       contracts: int = 1) -> float:
    """Win rate where expected value is zero, costs included.

    A loss costs 1R plus costs, a win pays target_r*R minus costs.
    """
    cost_r = round_trip_cost(contract, contracts) / risk
    return (1.0 + cost_r) / (1.0 + target_r)


def cost_in_r(contract: Contract, risk: float = RISK_UNIT, contracts: int = 1) -> float:
    return round_trip_cost(contract, contracts) / risk
