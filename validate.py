#!/usr/bin/env python3
"""Validate ARC card-spec example instances against the schema, and confirm the
authored/earned wall holds by attempting to smuggle in forbidden fields.

Assumes a flat layout: the schema, the example-*.json files, and this script all
live in the same directory.

Usage:
    pip install jsonschema
    python3 validate.py
"""
import copy
import json
import sys
from pathlib import Path

try:
    from jsonschema import Draft202012Validator
except ImportError:
    sys.exit("Missing dependency. Run: pip install jsonschema")

HERE = Path(__file__).resolve().parent
SCHEMA_PATH = HERE / "arc-card-spec.schema.json"
EXAMPLES = sorted(HERE.glob("example-*.json"))


def main() -> int:
    schema = json.loads(SCHEMA_PATH.read_text())
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    print(f"Schema OK: {SCHEMA_PATH.name} (Draft 2020-12)\n")

    ok = True

    # 1. Every example must validate.
    for path in EXAMPLES:
        instance = json.loads(path.read_text())
        errors = sorted(validator.iter_errors(instance), key=lambda e: list(e.path))
        if errors:
            ok = False
            print(f"INVALID  {path.name}")
            for e in errors[:5]:
                print(f"   - {list(e.path)}: {e.message[:140]}")
        else:
            print(f"VALID    {path.name}")

    if not EXAMPLES:
        print("(no example-*.json files found)")
        return 1

    # 2. Wall tests: the schema must REJECT these forbidden mutations.
    print("\nAuthored/earned wall tests (each mutation must be rejected):")
    base = json.loads(EXAMPLES[0].read_text())

    def rejects(mutate, label):
        nonlocal ok
        bad = copy.deepcopy(base)
        mutate(bad)
        rejected = bool(list(validator.iter_errors(bad)))
        print(f"   {'PASS' if rejected else 'FAIL'}  {label}")
        if not rejected:
            ok = False

    rejects(lambda d: d.update(results={"summary_grade": "B+"}), "add graded results block")
    rejects(lambda d: d.update(issued_by="Some Assessor"), "add issuing assessor")
    rejects(lambda d: d["readiness"]["floor"][0].update(test_status="passed"), "mark a floor item 'passed'")
    rejects(lambda d: d.update(tier="certified"), "set tier to 'certified'")
    rejects(lambda d: d.pop("provisional_notice", None), "drop the provisional watermark")

    print("\n" + ("ALL CHECKS PASSED" if ok else "CHECKS FAILED"))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
