"""Check deviation decisions independently of any particular board or supplier."""

import importlib.util
import io
import json
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from itertools import product
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    "tradeoff",
    Path(__file__).resolve().parents[1] / "skills/pcb-routing/scripts/tradeoff.py",
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def deviation(**changes):
    row = {
        "kind": "recommendation",
        "impact": "quality",
        "likelihood": "low",
        "scope": "release",
        "evidence": "The measured noise floor is 6 dB below the application limit.",
        "check": "Repeat the noise measurement at both supply limits.",
        "margin": "bounded",
        "reason": "Move the sensor to clear the enclosure rib.",
    }
    row.update(changes)
    return row


class TestTradeoff(unittest.TestCase):
    def test_placeholders(self):
        for value in ("TBD", " N/A ", "pending", "-", "unknown"):
            self.assertEqual(module.assess(deviation(evidence=value)), "hold")
            self.assertEqual(module.assess(deviation(check=value)), "hold")
            with self.assertRaises(ValueError):
                module.assess(deviation(reason=value))

    def test_decision_table(self):
        # Each entry names the outcome with a check, in likelihood order.
        # The left column has evidence and bounded margin, the right lacks one or both.
        likelihoods = ("low", "medium", "high", "unknown")
        hold = ("hold",) * 4
        table = {
            ("bench", "damage"): (hold, hold),
            ("bench", "intermittent"): (("trial", "hold", "hold", "hold"), hold),
            ("bench", "quality"): (
                ("accept", "hold", "hold", "trial"),
                ("trial", "hold", "hold", "trial"),
            ),
            ("bench", "comfort"): (
                ("accept", "trial", "trial", "trial"),
                ("trial",) * 4,
            ),
            ("release", "damage"): (hold, hold),
            ("release", "intermittent"): (hold, hold),
            ("release", "quality"): (("accept", "hold", "hold", "hold"), hold),
            ("release", "comfort"): (("accept", "hold", "hold", "hold"), hold),
        }
        cases = product(
            ("required", "recommendation", "preference"),
            table,
            enumerate(likelihoods),
            ("bounded", "unknown", "violated"),
            ("", "Worst-case simulation"),
            ("", "Compare against sample"),
        )
        for kind, pair, (index, likelihood), margin, evidence, check in cases:
            scope, impact = pair
            row = deviation(
                kind=kind,
                impact=impact,
                likelihood=likelihood,
                scope=scope,
                evidence=evidence,
                check=check,
                margin=margin,
            )
            supported, unsupported = table[pair]
            column = supported if evidence and margin == "bounded" else unsupported
            expected = column[index] if check else "hold"
            if kind == "required":
                expected = "required"
            with self.subTest(row=row):
                self.assertEqual(module.assess(row), expected)

    def test_blanks_do_not_substitute_for_evidence_or_check(self):
        for blank in (" ", "\t\n", "\u00a0"):
            with self.subTest(blank=blank):
                self.assertEqual(module.assess(deviation(evidence=blank)), "hold")
                self.assertEqual(
                    module.assess(deviation(check=blank, scope="bench")), "hold"
                )
                self.assertEqual(
                    module.assess(
                        deviation(evidence=blank, scope="bench", impact="intermittent")
                    ),
                    "hold",
                )
                with self.assertRaises(ValueError):
                    module.assess(deviation(reason=blank))

    def test_required_or_dangerous_still_requires_a_well_formed_record(self):
        for row in (
            deviation(),
            deviation(kind="required"),
            deviation(impact="damage"),
        ):
            for key in row:
                missing = row.copy()
                del missing[key]
                with self.subTest(key=key, row=missing), self.assertRaises(ValueError):
                    module.assess(missing)
                for invalid in (None, True, 1, 0.0, [], {}):
                    with (
                        self.subTest(key=key, invalid=invalid),
                        self.assertRaises(ValueError),
                    ):
                        module.assess({**row, key: invalid})

    def test_malformed_records_and_vocabulary(self):
        for row in (None, True, 2, "release", [], list(deviation().items())):
            with self.subTest(row=row), self.assertRaises(ValueError):
                module.assess(row)
        for key in ("kind", "impact", "likelihood", "scope", "margin"):
            for invalid in ("", " ", "low-risk", "other"):
                with (
                    self.subTest(key=key, invalid=invalid),
                    self.assertRaises(ValueError),
                ):
                    module.assess(deviation(**{key: invalid}))
        with self.assertRaises(ValueError):
            module.assess(deviation(reason=""))

        with self.assertRaises(ValueError):
            module.assess(deviation(unreviewed="extra key"))

    def test_named_reviews_reject_silent_overwrite_and_empty_inputs(self):
        row = json.dumps(deviation())
        invalid = (
            "{}",
            "[]",
            '{" ": ' + row + "}",
            '{"same": ' + row + ', "same": ' + row + "}",
            '{"item": {"scope": "bench", ' + row[1:] + "}",
            '{"good": ' + row + ', "malformed": null}',
        )
        for text in invalid:
            with (
                self.subTest(text=text),
                patch.object(Path, "read_text", return_value=text),
                patch.object(sys, "argv", ["tradeoff", "review.json"]),
                redirect_stderr(io.StringIO()),
                redirect_stdout(io.StringIO()) as output,
                self.assertRaises(SystemExit) as caught,
            ):
                module.main()
            self.assertEqual(caught.exception.code, 2)
            self.assertEqual(output.getvalue(), "")

    def test_named_reviews_return_nonzero_for_any_open_decision(self):
        for name, row, outcome in [
            ("secondary", deviation(), "accept"),
            ("retention", deviation(scope="bench", evidence=""), "trial"),
            ("tolerance", deviation(kind="required"), "required"),
            ("rail", deviation(impact="damage"), "hold"),
        ]:
            records = {"supported": deviation(), name: row}
            expected = {"supported": "accept", name: outcome}
            with (
                self.subTest(name=name),
                patch.object(Path, "read_text", return_value=json.dumps(records)),
                patch.object(sys, "argv", ["tradeoff", "review.json"]),
                redirect_stdout(io.StringIO()) as output,
            ):
                self.assertEqual(module.main(), 0 if outcome == "accept" else 1)
                self.assertEqual(json.loads(output.getvalue()), expected)
