# Agent Reliability Card — Specification (ARC card-spec)

A machine-readable schema for the **specification** of an Agent Reliability Card (ARC): the structured, provenance-grounded description of what an AI agent *claims to be* — its autonomy level, operational design domain, action classes, and control envelope — before any benchmark is run.

> **Status: personal working draft (v1.0).** This is an early, unofficial draft shared for discussion. It is **not** an official MLCommons deliverable and does not represent an endorsed position of the MLCommons Financial Services Working Group or any institution. It builds on the concepts in the FS "Agent Reliability Card Architecture and Benchmark Factory" memo.

## The core idea: an ARC has an authored half and an earned half

An Agent Reliability Card, once issued, records both a *specification* (four axis values, permitted/prohibited actions, control envelope, scope, validity) and *earned results* (a graded per-evaluator scorecard, a cleared issuance floor, an accredited assessor).

This schema covers **only the authored half** — the part that can be drafted from a bank's existing documents and system configuration. It deliberately has **no fields** for grades, results, a cleared floor, or an issuing assessor. Those are earned by actually running the benchmark and belong to a separate issued-Card artifact.

That separation — the *authored / earned wall* — is enforced mechanically, not by convention:

- Every object sets `additionalProperties: false`, so an instance that tries to add a `results`, `summary_grade`, or `issued_by` field is **invalid**.
- A floor item's `test_status` has no "passed" or "cleared" value.
- `tier` cannot be `certified`.
- A mandatory `provisional_notice` watermark must be present on every instance.

The second principle the schema enforces is **provenance or nothing**: every substantive field carries a `source_type` and `status`, and is either grounded in citations or explicitly marked `unsupported` / `attested`.

## What's in this repo

```
arc-card-spec.schema.json      The JSON Schema (Draft 2020-12)
example-sdlc.json              Worked instance — coding-agent SDLC ODD
example-aml.json               Worked instance — AML alert-triage ODD
example-composite.json         Worked instance — multi-agent composite
ARC_Card_Spec_Field_Guide.md   Field-by-field guide and design rationale
validate.py                    Validates the examples + checks the wall holds
```

## Validate

Requires Python 3 and the `jsonschema` package.

```bash
pip install jsonschema
python3 validate.py
```

The script validates all three example instances against the schema and runs a set of "wall tests" that confirm the schema *rejects* attempts to smuggle in graded results, an issuing assessor, a passed floor, a `certified` tier, or a missing watermark.

## Using the schema

Point any JSON Schema validator at `arc-card-spec.schema.json` and validate your own card-spec instances against it. The three `example-*.json` files are the recommended starting templates — copy the one whose shape is closest to your system and edit.

## License

Licensed under the Apache License, Version 2.0. See [LICENSE](LICENSE).

## Feedback

Issues and pull requests are welcome. Because this is an early draft, the schema version (`card_spec_version`) and methodology alignment may change; treat `v1.0` as a discussion baseline rather than a stable contract.
