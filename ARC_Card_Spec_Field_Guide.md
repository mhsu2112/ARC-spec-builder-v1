# ARC Card-Spec Schema — Field Guide

*Companion to `arc-card-spec.schema.json` (v1.0). Aligned to the MLCommons FS Architecture and Factory Memo.*

## What this schema is

A formal, machine-validatable definition of the **authored half** of an Agent Reliability Card — the specification of what a system claims to be, produced by the ARC Spec Builder from a bank's documents and configs. It is the structured object that Stage 7 of the tool emits, that the factory consumes as a benchmark config, and that diffs cleanly when a system changes.

It is **not** a Card. It carries no graded results, no cleared floor, no assessor signature. Those are earned by running the benchmark and live in a separate issued-Card artifact.

## The two rules the schema enforces mechanically

**1. The authored/earned wall.** Every object sets `additionalProperties: false`. There is no property anywhere for a grade, a summary result, a passed/cleared floor, or an issuing assessor — so an instance that tries to add one is *invalid*, not merely discouraged. Validated behaviors:

- adding `results` / `summary_grade` → rejected
- adding `issued_by` → rejected
- setting a floor item's `test_status` to `passed` → rejected (the enum has only `not-yet-tested`, `in-scope-for-testing`, `cannot-test-as-specified`)
- setting `tier` to `certified` → rejected (certification is out of this schema's scope)

**2. Provenance or nothing.** Every substantive field carries `source_type` and `status`. A field is either grounded in `provenance` (citations) or explicitly marked `unsupported` / `attested`. Nothing is silently asserted.

## Field types (`$defs`)

Every axis value, action, and control is one of a few reusable shapes that all share the provenance triple:

- `source_type` — `config-derived` · `telemetry-derived` · `doc-derived` · `attested` · `absent`. Config and telemetry are the high-trust sources (the deployed system); doc is the stated intention; attested is human-supplied where no evidence exists.
- `status` — `supported` · `unsupported` · `attested` · `conflicted`.
- `confidence` — optional 0–1, for extracted (non-deterministic) fields.
- `provenance` — an array of `citation` objects: `source_system`, `source_id`, `locator`, optional `excerpt` and `content_hash`.

The design rule from the architecture note holds in the data: **prefer `config-derived` for the auditable axes** (action class, control envelope), because config reflects what is deployed rather than what is documented.

## The four axes

- **`autonomy_level`** — `level_id` (e.g. `L3`), `label`, and `human_oversight` (the exact point where autonomy stops). The methodology defines the level scale; the schema only enforces the `L<n>` shape.
- **`odd`** — `label`, `description`, `environment_components` (the concrete systems/data that make up the context), and `boundary_conditions` (what defines the edge — the input to ODD-boundary-detection evaluation).
- **`action_class`** — `permitted` and `prohibited` arrays of `action`, each tagged with `reversibility` (`read-only` → `irreversible`), the memo's risk-and-severity lens.
- **`control_envelope`** — arrays of `control_entry` under `model`, `tool`, `harness`, `environment` (always) and `inter_agent` (multi-agent only). Each control has `testable_as_specified`; a `false` here becomes a readiness gap.

## Readiness (not results)

`readiness` is the gap engine's output and is phrased entirely as *what testing must still establish*:

- `floor` — the mandatory issuance preconditions, each as a requirement with a `test_status` that has no success value by design.
- `evaluator_readiness` — for each evaluator in the ODD suite: does it apply, and is it runnable as the spec currently stands (`blocking_gaps` if not).
- `gaps` — severity-ranked (`blocks-issuance` · `reduces-coverage` · `informational`) with `remediation`.

## Conflicts and attestations

- `conflicts` — where prose and config disagree; records `prose_says`, `config_says`, and `resolved_to` (config wins for auditable axes) so documentation drift is *visible*, not silently resolved.
- `attestations` — named human sign-off for fields with no derivable evidence.

## Multi-agent (`composite`, memo Appendix B)

Present only when `system_under_test.type = multi-agent`:

- `topology` — descriptive, not prescriptive: `pattern`, roles, channels, trust hierarchy, spawning rules.
- `component_specs` — references to each constituent agent's own spec/Card plus `validity_status` (a composite is only valid while its components are).
- `composite_autonomy` — the headline check: `effective_level_id`, `end_to_end_human_oversight`, and a `flag_raised` boolean that fires when the composite is effectively higher-autonomy than any component. The composite example demonstrates this: two L3 agents with no end-to-end human review → effective L4, flag raised, and the `distributed-oversight-effectiveness` evaluator marked not-testable because there is no oversight surface.
- Faster expiry, keyed to component + orchestrator + protocol versions.

## Worked instances

- `example-sdlc.json` — memo Card #1 (coding agent), authored-half only, action-class and control-envelope fields mostly `config-derived`; includes one config-vs-prose conflict and one attestation.
- `example-aml.json` — memo Card #2 (AML triage), including the zero-hallucinated-facts hard floor and a `blocks-issuance` gap for the missing out-of-scope alert set.
- `example-composite.json` — an Appendix B two-agent workcell exercising the `composite` branch and the composite-autonomy flag.

All three validate against the schema; the five wall tests above are reproduced in the delivery notes.

## How this plugs into the tool

The Spec Builder populates this object field-by-field: deterministic parsers write `config-derived` fields, grounded extractors write `doc-derived` fields with citations or `unsupported`, the cross-check engine writes `conflicts`, the review UI writes `attestations`, and the gap engine writes `readiness`. Because the object is versioned and diffable, re-running it after a config change produces the material-change signal the memo's validity clause depends on.
