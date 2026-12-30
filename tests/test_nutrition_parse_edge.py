"""营养表字符串的缺失值、异常行和单位解析。"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from mcd_send.fixtures import NUTRITION  # noqa: E402
from mcd_send.tools import parse_nutrition_text  # noqa: E402


class TestNutritionParseEdges(unittest.TestCase):
    def test_missing_values_remain_unknown(self):
        meal = NUTRITION[0]
        text = (
            "[1]{productName,energyKcal,sodium,protein,fat}:\n"
            f"{meal['name']},{meal['energy']},null,,{meal['fat']}"
        )
        row = parse_nutrition_text(text)[0]
        self.assertEqual(row["energyKcal"], meal["energy"])
        self.assertIsNone(row["sodium"])
        self.assertIsNone(row["protein"])
        self.assertEqual(row["fat"], meal["fat"])

    def test_malformed_text_and_short_rows(self):
        self.assertEqual(parse_nutrition_text("not a nutrition table"), [])
        text = (
            "[2]{productName,energyKcal,sodium}:\n"
            "incomplete,12\n"
            "unknown,not available,--"
        )
        rows = parse_nutrition_text(text)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["name"], "unknown")
        self.assertIsNone(rows[0]["energyKcal"])
        self.assertIsNone(rows[0]["sodium"])

    def test_missing_row_values_do_not_affect_other_meals(self):
        first, second = NUTRITION[:2]
        text = (
            "[2]{productName,energyKcal,sodium}:\n"
            f"{first['name']},{first['energy']},null\n"
            f"{second['name']},{second['energy']},{second['sodium']}"
        )
        rows = parse_nutrition_text(text)
        self.assertEqual([row["name"] for row in rows], [first["name"], second["name"]])
        self.assertIsNone(rows[0]["sodium"])
        self.assertEqual(rows[1]["sodium"], second["sodium"])

    def test_units_and_decimals(self):
        text = (
            "[1]{productName,energyKcal,sodium,protein,fat}:\n"
            "sample,538kcal,978mg,28g,12.5g"
        )
        row = parse_nutrition_text(text)[0]
        self.assertEqual(row["energyKcal"], 538.0)
        self.assertEqual(row["sodium"], 978.0)
        self.assertEqual(row["protein"], 28.0)
        self.assertEqual(row["fat"], 12.5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
