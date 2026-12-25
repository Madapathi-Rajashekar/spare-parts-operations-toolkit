import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from spare_parts_toolkit import (  # noqa: E402
    Part,
    abc_classification,
    dead_stock,
    load_parts,
    reorder_point,
    safety_stock,
    supplier_coverage,
)


def part(sku, cost, demand, stock=10, moved=date(2026, 12, 1), suppliers=()):
    return Part(sku, sku, cost, demand, stock, moved, suppliers)


class TestToolkit(unittest.TestCase):
    def test_abc_ranks_by_consumption_value(self):
        parts = [part("BIG", 100, 100), part("MID", 10, 100), part("SMALL", 1, 10)]
        classes = abc_classification(parts)
        self.assertEqual(classes["BIG"], "A")
        self.assertEqual(classes["SMALL"], "C")

    def test_safety_stock_grows_with_service_level(self):
        low = safety_stock(2.0, 10, 0.90)
        high = safety_stock(2.0, 10, 0.99)
        self.assertGreater(high, low)
        self.assertAlmostEqual(safety_stock(2.0, 10, 0.95), 10.4, places=1)

    def test_reorder_point(self):
        self.assertEqual(reorder_point(5.0, 10, 10.0), 60.0)

    def test_dead_stock_needs_stock_and_idle_time(self):
        parts = [
            part("DEAD", 10, 5, stock=4, moved=date(2026, 1, 1)),
            part("ALIVE", 10, 5, stock=4, moved=date(2026, 12, 20)),
            part("EMPTY", 10, 5, stock=0, moved=date(2026, 1, 1)),
        ]
        dead = dead_stock(parts, date(2026, 12, 25), idle_days=180)
        self.assertEqual([p.sku for p in dead], ["DEAD"])

    def test_supplier_coverage(self):
        parts = [part("A", 1, 1, suppliers=("S1", "S2")), part("B", 1, 1, suppliers=("S1",))]
        coverage = supplier_coverage(parts)
        self.assertEqual(coverage["S1"], 1.0)
        self.assertEqual(coverage["S2"], 0.5)

    def test_sample_data_loads(self):
        parts = load_parts(Path(__file__).parent.parent / "data" / "sample_parts.csv")
        self.assertEqual(len(parts), 20)


if __name__ == "__main__":
    unittest.main()
