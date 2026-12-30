"""Regression cases for cutoffs."""

import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory

import rankperturbatlas as tool

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def load(name="cutoffs"):
    return json.loads((EXAMPLES / (name + ".json")).read_text(encoding="utf8"))


def check(**changes):
    return tool.analyze({**load(), **changes}, EXAMPLES)


class CutoffsTest(unittest.TestCase):
    def test_example_and_cli(self):
        payload = load()
        expected = load("cutoffs.report")
        self.assertEqual(tool.analyze(payload, EXAMPLES), expected)
        self.assertEqual(payload, load())
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(tool.main([str(EXAMPLES / "cutoffs.json"), "--json"]), 1)
        self.assertEqual(json.loads(output.getvalue()), expected)

    def test_unrepresentable_input(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "input.json"
            for invalid in ("1e999", "[" * 10000 + "0" + "]" * 10000):
                path.write_text(
                    json.dumps(load())[:-1] + ', "extra":' + invalid + "}", encoding="utf8"
                )
                stderr, stdout = io.StringIO(), io.StringIO()
                with redirect_stdout(stdout), redirect_stderr(stderr):
                    self.assertEqual(tool.main([str(path), "--json"]), 2)
                self.assertFalse(stdout.getvalue())
                self.assertIn("input error:", stderr.getvalue())

    def test_swapped_head(self):
        result = check()
        self.assertEqual(result["summary"]["retention"], 1)
        self.assertEqual(result["summary"]["failed_cutoffs"], 1)
        self.assertEqual([x["pass"] for x in result["details"]["cutoffs"]], [False, True])

    def test_incremental_overlap_oracle(self):
        for after in permutations("abcx"):
            result = check(after=list(after))
            for row in result["details"]["prefix"]:
                depth = row["depth"]
                self.assertEqual(
                    row["overlap"], len(set("abcd"[:depth]) & set(after[:depth])) / depth
                )

    def test_intersection_of_policies(self):
        floors = [{"depth": 2, "min_overlap": 1}]
        self.assertTrue(check(cutoffs=floors)["ok"])
        self.assertFalse(check(cutoffs=floors, after=list("baxy"))["ok"])

    def test_invalid_cutoffs(self):
        floor = {"depth": 2, "min_overlap": 0.5}
        for values in (
            [],
            None,
            [floor, floor],
            [dict(floor, depth=True)],
            [dict(floor, depth=5)],
            [dict(floor, min_overlap=-0.1)],
        ):
            with self.assertRaises(ValueError):
                check(cutoffs=values)
