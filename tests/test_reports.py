import tempfile
import unittest
from pathlib import Path

from reports import calculate_build_price, get_statistics, export_report


class ReportsTests(unittest.TestCase):
    def setUp(self):
        self.components = [
            {"id": 1, "category": "CPU", "name": "CPU A", "manufacturer": "Brand", "price": 100},
            {"id": 2, "category": "GPU", "name": "GPU B", "manufacturer": "Brand", "price": 250},
        ]
        self.builds = [{"id": 1, "name": "Test PC", "components": {"CPU": 1, "GPU": 2}}]

    def test_build_price(self):
        self.assertEqual(calculate_build_price(self.builds[0], self.components), 350)

    def test_statistics(self):
        stats = get_statistics(self.components, self.builds)
        self.assertEqual(stats["component_count"], 2)
        self.assertEqual(stats["build_count"], 1)
        self.assertEqual(stats["catalog_value"], 350)
        self.assertEqual(stats["average_price"], 175)
        self.assertEqual(stats["cheapest"]["name"], "CPU A")

    def test_empty_statistics(self):
        stats = get_statistics([], [])
        self.assertEqual(stats["component_count"], 0)
        self.assertEqual(stats["average_price"], 0)
        self.assertIsNone(stats["cheapest"])

    def test_export_report(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "report.txt"
            export_report(self.components, self.builds, path)
            content = path.read_text(encoding="utf-8")
            self.assertIn("ОТЧЁТ", content)
            self.assertIn("CPU A", content)
            self.assertIn("Test PC", content)


if __name__ == "__main__":
    unittest.main()
