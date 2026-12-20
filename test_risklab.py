import unittest
from types import SimpleNamespace
import time
from portfolio import Plan
from simulation import Life, replay
from behavior import record, export
from scenarios import parse_csv, HEADER
from goals import funding
from report import pdf


class Checks(unittest.TestCase):
    def test_paths(self):
        for years in (5, 10, 20):
            for name in ("Percorso A", "Percorso B", "Percorso C"):
                p = Plan(years=years, scenario=name)
                a, _ = replay(p, [])
                self.assertEqual(len(a.history), years * 12 + 1)
                self.assertEqual(len(a.due), 2)
                self.assertGreaterEqual(a.cash, 0)
                if years == 20:
                    self.assertAlmostEqual(a.debt, 0)
                self.assertAlmostEqual(
                    sum(a.assets), p.invested + a.market + a.paid - a.forced
                )

    def test_difference(self):
        p = Plan()
        a = Life(p)
        s = SimpleNamespace(life=a, logs=[], entered=time.monotonic())
        for m in range(60):
            if m == 15:
                record(s, "Vendi", 2000)
            if m == 19:
                record(s, "PAC", 0, split=(50, 50, 0))
            if m == 25:
                record(s, "Osserva", emotion=8, note="=test")
            a.advance()
        self.assertAlmostEqual(replay(p, s.logs)[0].net(), a.net())
        self.assertAlmostEqual(
            replay(p, s.logs, 0)[0].net(), replay(p, s.logs[1:])[0].net()
        )
        self.assertIn(b"'=test", export(s.logs))
        self.assertTrue(pdf(a, replay(p, [])[0], s.logs, "Demo").startswith(b"%PDF"))

    def test_shortfall(self):
        a = Life(Plan(income=0, other=0, invested=100, cash=0))
        a.advance()
        self.assertGreater(a.unpaid, 0)
        self.assertEqual(sum(a.assets), 0)
        self.assertAlmostEqual(a.cash, 0)

    def test_allocations(self):
        a = Life(Plan())
        self.assertAlmostEqual(sum(x[3] for x in funding(a)), 60000)
        n = a.net()
        a.act("Vendi", 3000)
        a.act("Acquista", 1000, 1)
        self.assertAlmostEqual(a.net(), n)
        with self.assertRaises(ValueError):
            a.act("Acquista", 15000)
        with self.assertRaises(ValueError):
            a.act("PAC", 200, split=(60, 50, -10))

    def test_csv(self):
        rows = parse_csv((HEADER + "\n-2,5;0;0;0;0;1").encode(), 1)
        self.assertEqual(rows[0][0], -0.025)
        with self.assertRaises(ValueError):
            parse_csv(HEADER.encode(), 60)
        with self.assertRaises(ValueError):
            parse_csv((HEADER + "\nnan;0;0;0;0;1").encode(), 1)

    def test_fixed(self):
        p = Plan(rate=0, fee=0, term=60, custom=[(0,) * 6] * 60)
        a, _ = replay(p, [])
        self.assertAlmostEqual(a.debt, 0)
        self.assertEqual(a.market, 0)
        self.assertAlmostEqual(
            a.net(),
            Life(p).net()
            + 60 * (p.income + p.other - p.expenses)
            - p.income * 0.6 * 4
            - 2000
            + a.car
            - p.car,
        )


if __name__ == "__main__":
    unittest.main()
