import importlib.util
from pathlib import Path
from unittest import TestCase

SOURCE = (
    Path(__file__).resolve().parents[1]
    / "skills/enclosure-design/scripts/check_leads.py"
)
spec = importlib.util.spec_from_file_location("check_leads", SOURCE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def example():
    return {
        "units": "mm",
        "drawing": "Example A p1",
        "assembly": "prototype 2",
        "source_datum": "seal exit",
        "drawing_end": "wire_entry",
        "length": 14,
        "minus": 2,
        "plus": 2,
        "numerical_error": 0.01,
        "leads": {
            "return": {
                "source": [0, 0, 0],
                "entry": [12, 0, 0],
                "routes": {
                    "short": [[0, 0, 0], [12, 0, 0]],
                    "nominal": [[0, 0, 0], [0, 0, 1], [12, 0, 1], [12, 0, 0]],
                    "long": [[0, 0, 0], [0, 2, 0], [12, 2, 0], [12, 0, 0]],
                },
            }
        },
    }


class Leads(TestCase):
    def test_entry_and_double_subtraction(self):
        case = example()
        self.assertTrue(all(r["passes"] for r in module.review(case)))
        case["body_projection"] = [3, 3, 3]
        with self.assertRaises(ValueError):
            module.review(case)

    def test_tip_uses_opposing_corners(self):
        case = dict(
            example(),
            drawing_end="plug_tip",
            length=18,
            minus=1,
            plus=1,
            body_projection=[3, 4, 5],
        )
        self.assertTrue(all(r["passes"] for r in module.review(case)))
        case["body_projection"] = [3, 4, 6]
        self.assertEqual(
            [r["passes"] for r in module.review(case)], [False, True, True]
        )

    def test_hidden_slack_and_shift(self):
        case = example()
        lead = case["leads"]["return"]
        lead["routes"]["long"] = lead["routes"]["nominal"]
        self.assertEqual(module.review(case)[2]["excess_mm"], -2)
        lead["routes"]["short"] = [[0, 1, 0], [12, 1, 0]]
        self.assertFalse(module.review(case)[0]["passes"])

    def test_incomplete(self):
        for key, val in (
            ("drawing_end", "housing"),
            ("length", float("inf")),
            ("leads", {}),
            ("numerical_error", 2),
            ("assembly", ""),
        ):
            with self.assertRaises(ValueError):
                module.review(dict(example(), **{key: val}))
        case = example()
        del case["leads"]["return"]["routes"]["long"]
        with self.assertRaises(ValueError):
            module.review(case)
