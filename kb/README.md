# Debug knowledge base

`kb/` is a pre-release, historical/debug scientific data surface. It is not
the live search evidence store, product current view, or public writer.
Current product work is later priority; see [Status](../STATUS.md) and the
[Roadmap](../docs/ROADMAP.md).

The [theory package's scientific products](../docs/ARCHITECTURE.md#theory-package-boundary)
include current complete category results, research findings and method source.
That direction does not reactivate this debug tree or select a new DB schema;
the reconstruction study preserves its original data and historical authority.

## Contents

- `objects/`: materialized presentation records, including exact payloads and
  provenance at their historical schema version;
- `spine/`: historical identity/relation views;
- `events.jsonl`: append-only debug events;
- `index.json`: a curated materialized index, not a complete object census;
- `validity_events.jsonl`: six exact-counterexample invalidations, bound to
  their original subjects and evidence.

External source bytes remain outside Git. Records cite pinned source identities
and do not make an external database authoritative.

## Scientific boundary

The tree preserves presentations and historical assertions. It does not imply:

- one record per category-equivalence class;
- complete rank/family/source coverage;
- current verifier qualification;
- current category identity or novelty;
- product admission, writer activation, or release.

Matching fusion rules, modular summaries, or family annotations is not category
identity. Historical characterization labels are validation-annex material
until independently reconstructed as intrinsic claims or construction lineage.

## Immutability and revision

Do not edit a scientific payload in place. A correction creates a new artifact
or claim and an explicit relation to the predecessor. Historical bytes remain
reopenable even when a later result invalidates or supersedes their use in a
current view.

Materialized indices and SQLite projections are rebuildable views. They do not
own scientific identity. A generated view may be replaced after replay; the
canonical artifacts and append-only events are preserved.

The old debug validity writer/fold, SQLite index builder, fixed-union coverage
report and dashboard are retired together. Their qualified implementation is
recoverable at Git revision `2f4b2097`; it is not a current search or admission
service. All original assertions, invalidations and positive counterexamples
remain unchanged. The 18 non-invalidated historical NOCAT assertions remain
`UNDER_REVIEW`; six exact-positive counterexamples remain `INVALIDATED`.
Retiring the reporting tools neither discharges those open proof obligations
nor revives a disproved assertion. Missing events never establish validity.

## Product separation

Accepted ADRs 0028--0033 define a future normalized claim/relation model,
assembled views, migration disposition, external-source reproduction, and
genesis validation. No current theory result automatically activates that
system.

A future product must independently admit exact current claims under its
released identity/equivalence and trust policy. It may retain this tree as
historical assertions or validation annexes, but cannot replay it as an answer
stream into an allegedly source-blind product.

## Validation and regeneration

Use the producing Git revision's validator or builder recorded by the claim;
there is no supported “edit JSON until it passes” workflow. Before regenerating
a view, authenticate every source artifact and run focused tests for the
changed schema/derivation.

Never run broad regeneration merely to make a repository refactor green.
Preserve historical data and their producing implementation. If a current
consumer needs different packaging, convert the selected data once and check
complete scientific values, proof subjects and actual reads. Do not add a
permanent old-format reader; missing proof or changed mathematical conventions
are not packaging differences.

Current complete categories are read through their retained evidence owner,
not this historical KB, its derived index or an old green coverage report.

See [Knowledge-base governance](../docs/KNOWLEDGE_BASE_AND_GOVERNANCE.md) and
[Write protocol](../docs/WRITE_PROTOCOL_AND_INTEGRITY.md).
