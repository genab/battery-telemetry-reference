"""Validate saved battery observation records without collecting or transmitting data."""

import argparse
import datetime as dt
import json
import math
import re
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent
CHECKER = FormatChecker()
TIMESTAMP = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}[Tt](?:[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]"
    r"(?:\.[0-9]+)?(?:[Zz]|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])"
)


@CHECKER.checks("date-time", raises=ValueError)
def ordinary_datetime(value):
    """Check ordinary RFC 3339 calendar timestamps, excluding leap seconds."""
    if not isinstance(value, str):
        return True  # The schema handles type validation.
    if TIMESTAMP.fullmatch(value) is None:
        return False
    return dt.datetime.fromisoformat(value.replace("z", "Z").replace("t", "T")).tzinfo is not None


def finite_float(value):
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("non-finite number")
    return result


def reject_nonfinite(_value):
    raise ValueError("non-finite number")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate object key")
        result[key] = value
    return result


def load_json(path):
    return json.loads(
        Path(path).read_text(encoding="utf-8"),
        parse_constant=reject_nonfinite,
        parse_float=finite_float,
        object_pairs_hook=unique_object,
    )


def make_validator():
    schema = load_json(ROOT / "schema/battery-telemetry.schema.json")
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=CHECKER)


def read_records(path):
    data = load_json(path)
    if isinstance(data, dict):
        return [data]
    if not isinstance(data, list) or not data:
        raise ValueError("expected one record or a non-empty record array")
    return data


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="local JSON object or non-empty array")
    args = parser.parse_args(argv)
    validator = make_validator()
    try:
        records = read_records(args.file)
    except (OSError, ValueError):
        print("Cannot read valid JSON record(s).", file=sys.stderr)
        return 2
    failed = 0
    for index, record in enumerate(records, start=1):
        errors = list(validator.iter_errors(record))
        if errors:
            failed += 1
            rules = ", ".join(sorted({str(error.validator) for error in errors}))
            print(f"Record {index}: rejected ({rules})", file=sys.stderr)
    print(f"{len(records) - failed}/{len(records)} records valid")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
