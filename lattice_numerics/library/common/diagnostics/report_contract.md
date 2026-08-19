# Comprehensive Diagnostic Report Contract

## Purpose and authority

The comprehensive topology report is an objective, mechanically rendered view
of criterion records, a rule-evaluated claim ledger, missing-data actions, and
source-artifact provenance. It does not replace these structured artifacts and
does not infer a phase from prose, a filename, a candidate topology, or a
benchmark match.

## Output set

Each run or campaign writes the applicable files below
`outputs/diagnostics/`:

```text
model_input.json
single_particle_band.json
ed_execution.json
spectrum_per_size_<size-id>.json
spectrum_cross_size.json
local_indistinguishability.json
boundary_twist_flow.json
entanglement_entropy.json
mes.json
modular_s.json
modular_t.json
tee.json
reproducibility.json
claim_ledger.json
comprehensive_report.json
comprehensive_report_zh.md
rendering_receipt.json
```

An omitted optional observable still emits its diagnostic JSON with all suite
criteria present as `NOT_EVALUATED`, `NOT_APPLICABLE`,
`INSUFFICIENT_DATA`, or `UNRESOLVED`, as appropriate. Benchmark diagnostics
are emitted only in a separate post-seal appendix.

## Structured report

`comprehensive-topology-report-v1` records the report ID, model snapshot hash,
run or campaign IDs, observable-diagnostic references, claim-ledger artifact
ID, missing-data ledger, artifact ledger, post-seal benchmark appendices,
rendered Markdown path, and rendered Markdown hash. Its envelope status reports
successful report generation, not a physical conclusion.

Every observable diagnostic records the suite ID and version, all criterion
records, exact counts by status, and coverage with registered and emitted
counts, missing and unexpected IDs, and a Boolean completeness result.
Acceptance requires no missing or unexpected criterion IDs and complete
coverage, including criteria whose status is not evaluated.

The claim ledger contains only registered claims and registered decision
rules. Each claim stores its required and optional criteria, the exact
criterion-status snapshot, and one of `ESTABLISHED`, `CONTRADICTED`,
`INSUFFICIENT_EVIDENCE`, `NOT_EVALUATED`, `NOT_APPLICABLE`, or `UNRESOLVED`.
A criterion failure contradicts a claim only when that claim explicitly names
the criterion in its contradiction set and selects a contradiction rule.

## Markdown structure

The first page contains only model ID, model snapshot hash, run or campaign
IDs, method, system sizes, neutral resource profile and probe IDs,
implementation hashes, report schema, generation status, and criterion counts
by status. It contains no conclusion-first narrative.

The report then renders:

1. the complete criterion-status legend;
2. one or more criterion tables for each observable;
3. the missing-data ledger;
4. the claim ledger;
5. a separate post-seal benchmark appendix when present; and
6. the artifact ledger.

Every criterion table uses these columns:

| Criterion ID | Scope | Status | Raw result | Derived metric | Threshold / rule | Threshold origin | Uncertainty | Data sufficiency | Source artifact |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

Every row is rendered from one JSON criterion record. Raw matrices are shown
in compact form or linked through their bound payload path; they are never
silently replaced.

The missing-data ledger uses:

| Criterion ID | Missing input | Observed | Required | Status | Next executable action |
| --- | --- | ---: | ---: | --- | --- |

The next action must be deterministic, such as computing two additional
shape-compatible sizes, one state above a selected multiplet, or a specified
U(1) twist path. Speculative advice is forbidden.

The claim ledger uses:

| Claim ID | Status | Decision rule | Required criteria | Observed criterion statuses |
| --- | --- | --- | --- | --- |

## Objective-language rule

Blind reports state observed values, criteria, thresholds, statuses, data
sufficiency, and explicit reasons for missing evaluation. The objective-
language linter rejects registered speculative English and Chinese phrases in
blind report prose. Stable technical identifiers, including fields containing
the word `candidate`, are not prose and are not rejected solely by their
identifier. Numeric benchmark comparisons are permitted only in the post-seal
appendix; unsupported physical interpretation remains forbidden there.

## Benchmark separation

Benchmark criteria require a sealed raw artifact, a post-seal oracle-load
receipt, and explicit allowed equivalences. They are excluded from blind
observable summaries and from every blind claim decision. A benchmark pass
cannot establish a blind scientific claim or change a raw artifact.

## Deterministic rendering receipt

`report-rendering-receipt-v1` records the source report JSON hash, template
version, renderer source hash, Markdown output hash, criterion row count,
claim row count, language, and objective-language lint result. Rendering the
same validated JSON with the same template and renderer must produce identical
bytes. The validator checks row counts and the Markdown hash before accepting
the receipt.
