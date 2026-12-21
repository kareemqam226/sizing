import unittest

from sizing import (CONTRACTS, RISK_UNIT, breakeven_win_rate, contracts_for_stop,
                    cost_in_r, risk_for_stop, round_trip_cost, stop_points_for_risk,
                    stop_ticks_for_risk)


class TestCosts(unittest.TestCase):
    def test_nq_round_trip_cost(self):
        # 2 sides * 1.25 commission + 2 sides * 1 tick * 5 dollars
        self.assertAlmostEqual(round_trip_cost(CONTRACTS["NQ"]), 2.5 + 10.0)

    def test_mgc_cost_is_smaller_than_gc(self):
        self.assertLess(round_trip_cost(CONTRACTS["MGC"]), round_trip_cost(CONTRACTS["GC"]))

    def test_cost_scales_with_contracts(self):
        self.assertAlmostEqual(round_trip_cost(CONTRACTS["NQ"], 3), 3 * round_trip_cost(CONTRACTS["NQ"]))


class TestStopForRisk(unittest.TestCase):
    def test_nq_stop_after_costs(self):
        # (250 - 12.5) / 20
        self.assertAlmostEqual(stop_points_for_risk(CONTRACTS["NQ"]), 11.875)

    def test_ticks_are_whole(self):
        self.assertEqual(stop_ticks_for_risk(CONTRACTS["NQ"]), 47)

    def test_zero_room_when_costs_exceed_risk(self):
        self.assertEqual(stop_points_for_risk(CONTRACTS["NQ"], risk=5.0), 0.0)


class TestContractsForStop(unittest.TestCase):
    def test_nq_wide_stop_allows_no_contract(self):
        self.assertEqual(contracts_for_stop(CONTRACTS["NQ"], 20.0), 0)

    def test_mnq_wide_stop_allows_several_contracts(self):
        # 20 points * 2 dollars = 40 per contract, plus 3.50 of costs
        self.assertEqual(contracts_for_stop(CONTRACTS["MNQ"], 20.0), 5)

    def test_risk_includes_costs(self):
        self.assertAlmostEqual(risk_for_stop(CONTRACTS["NQ"], 10.0), 200.0 + 12.5)

    def test_sizing_never_exceeds_risk_unit(self):
        for symbol, c in CONTRACTS.items():
            for stop in (2, 5, 10, 25, 50):
                n = contracts_for_stop(c, stop)
                self.assertLessEqual(risk_for_stop(c, stop, n), RISK_UNIT)


class TestBreakeven(unittest.TestCase):
    def test_costs_raise_breakeven_above_fifty_percent(self):
        p = breakeven_win_rate(CONTRACTS["NQ"], 1.0)
        self.assertGreater(p, 0.5)
        self.assertLess(p, 0.6)

    def test_bigger_target_needs_smaller_win_rate(self):
        self.assertGreater(breakeven_win_rate(CONTRACTS["NQ"], 1.0),
                           breakeven_win_rate(CONTRACTS["NQ"], 3.0))

    def test_cost_in_r(self):
        self.assertAlmostEqual(cost_in_r(CONTRACTS["NQ"]), 12.5 / RISK_UNIT)


if __name__ == "__main__":
    unittest.main(verbosity=2)
