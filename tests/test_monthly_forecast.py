"""Artificial numeric inputs are unit tests only, never research evidence."""
import unittest
from research.monthly_forecast import backtest, forecast, metrics, validate_panel

def panel():
    return {"TEST-A#":{f"2020-{m:02d}":(10.,"COMPANY_ATTESTED") for m in range(1,13)},
            "TEST-B":{f"2020-{m:02d}":(20.,"COMPANY_ATTESTED") for m in range(1,13)}}

class MonthlyForecastTests(unittest.TestCase):
    def test_constant_series(self):
        for p in forecast([10.]*8):
            self.assertAlmostEqual(p,10.)
    def test_common_holdout_and_no_deployment(self):
        r=backtest(panel())
        self.assertEqual(len(r["predictions"]),40)
        for m in r["metrics"].values():
            self.assertEqual(m["n"],8)
            self.assertAlmostEqual(m["mae"],0.)
        self.assertFalse(r["scientific_validation"])
        self.assertFalse(r["auto_reorder"])
        self.assertFalse(r["auto_deploy"])
    def test_missing_month_rejected(self):
        g=panel()
        del g["TEST-A#"]["2020-06"]
        with self.assertRaises(ValueError):
            validate_panel(g)
    def test_zero_denominator(self):
        self.assertIsNone(metrics([(0.,1.)])["wmape"])
        self.assertIsNone(metrics([(0.,1.)])["bias"])
    def test_future_actual_cannot_change_earlier_forecast(self):
        g=panel()
        a=backtest(g)["predictions"]
        g["TEST-A#"]["2020-12"]=(999.,"COMPANY_ATTESTED")
        b=backtest(g)["predictions"]
        self.assertEqual([r["prediction"] for r in a],[r["prediction"] for r in b])

if __name__=="__main__":
    unittest.main()
