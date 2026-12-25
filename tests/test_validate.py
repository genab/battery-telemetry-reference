"""All examples in this suite are fabricated; no device or network is used."""

import copy
import tempfile
import unittest
from pathlib import Path

from validate import load_json, make_validator, read_records

ROOT = Path(__file__).resolve().parent.parent


class TelemetryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.validator = make_validator()

    def test_valid_examples(self):
        for record in read_records(ROOT / "examples/valid.json"):
            self.assertTrue(self.validator.is_valid(record))

    def test_invalid_examples(self):
        for case in load_json(ROOT / "tests/invalid.json"):
            with self.subTest(case=case["name"]):
                self.assertFalse(self.validator.is_valid(case["record"]))

    def test_local_schema_references_only(self):
        schema = load_json(ROOT / "schema/battery-telemetry.schema.json")

        def walk(value):
            if isinstance(value, dict):
                for key, child in value.items():
                    if key in ("$ref", "$dynamicRef"):
                        self.assertTrue(child.startswith("#/"))
                    else:
                        walk(child)
            elif isinstance(value, list):
                for child in value:
                    walk(child)

        walk(schema)

    def test_bad_calendar_timestamp(self):
        record = copy.deepcopy(read_records(ROOT / "examples/valid.json")[0])
        record["observed_at"] = "2026-02-30T12:00:00Z"
        self.assertFalse(self.validator.is_valid(record))

    def test_nonempty_records_required(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            path.write_text("[]", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_records(path)

    def test_reject_nonstandard_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            for document in ('{"x":NaN}', '{"x":Infinity}', '{"x":1e999}', '{"x":1,"x":2}'):
                with self.subTest(document=document):
                    path.write_text(document, encoding="utf-8")
                    with self.assertRaises(ValueError):
                        load_json(path)


if __name__ == "__main__":
    unittest.main()
