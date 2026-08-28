# kb/ — the structured debug knowledge base

Current product and external-validation status are owned by
[ROADMAP section 5](../docs/ROADMAP.md). The
[2026-08-27 repository audit](../docs/reports/repository-science-code-and-documentation-audit-2026-08-27.md)
records the current point-in-time evidence.

**Status: `phase = debug` — a debug-phase snapshot, NOT a released scientific capability.**
The verifier is still being validated against three external answer keys:
online AnyonWiki, online Gannon--Hoehn--Yamauchi, and the versioned local Kac
database. None is scientific authority. At **ledger genesis**, every identity
and semantic occurrence here is dispositioned as history; no entry is
automatically re-graded or promoted into the product. Genesis is the human gate
at ROADMAP I.h:
after the enumerator, constructive completeness certificates, multiplicity,
pre-genesis three-source route qualification, and the end-to-end clean-room
replay, rules are frozen, history is dispositioned without erasure, and the
product is independently generated from an empty state under ADR 0030.
ADR 0031 additionally requires every product category exactly once under its
released equivalence and keeps source-record native-profile reproduction
separate from exact external category mapping.

The new scalar causal qualification path does not make this legacy tree the
product current view. An authority-free common-writer candidate passes one
complete causal Vec(Z2) package and a real two-package rank-one extension
through generation two. The package-bound current scalar F/R route and the
early no-write `INDETERMINATE` route for every other well-formed profile have
passed. The exact six-member factorized-siblings/A1 category/symmetry package
now also crosses the common writer, and its ADR-0050 two-clean development
trial closes P0/P1/P2 plus independent run-local P3 receipt mechanics.
Release/bootstrap, edge adequacy, selected-tip qualification, trust, and
activation remain open;
none writes this legacy tree. The 18 historical C4/EMPTY NOCAT rows remain
`UNDER_REVIEW` until their certificate content is independently replayed and
reminted; manifest and witness-hash binding alone grants no product authority.
A red legacy coverage audit blocks claims that include its records, not
disjoint discovery or family claims.

## What this is

One historical or current candidate record per materialized
presentation (`objects/<ring>__<cat>.json`, schema
[`kb-entry@v2`](../prototype/schemas/kb_entry_v2.schema.json) — live entries stamp v2;
[`kb-entry@v1`](../prototype/schemas/kb_entry.schema.json) is historical) (current entries are pre-dedup slice
candidates; genesis item-accounts their historical identities while the blind
product independently mints `Aut(N) ⋉ Gauge` orbit entries per ADR 0016 D7 and
ADR 0030) + an
[`index.json`](index.json):

- the **full exact data payload** — fusion ring `N`, F/R symbols as exact algebraic numbers
  (minpoly + root, the `spec@v1` convention) — *in* the record, regardless of origin;
- **derived invariants** (twist multiset `h_a`), the **classification** on the
  type lattice (ADR 0011), and historical **grades** and candidate matches
  against external answer keys;
- **provenance** — where each datum came from (`recognized` from a corpus's numerics, pinned by the
  corpus git SHA + the spec's sha256, or `solver`-produced by our engine) and the engine pin.

This debug tree is not coverage-complete and its files are not yet one-per-equivalence-class.
External corpora stay local; entries cite them by pin. A recognized minpoly/root can define an
exact candidate that our checker proves is internally consistent, while equality to the external
finite-decimal source remains unproved unless separate source-identity evidence is attached.
Some v2 braided children normalize their F table through a
payload-hash-pinned parent reference, so self-containment is defined over the
validated parent chain rather than each file in isolation.

The current 69 `characterization.families` values are legacy GH
fingerprint-match annotations. They are validation-annex material, not blind
product characterization. Genesis must route them out of product entries and
independently build any internal construction lineage under
[`T-KB-CHAR`](../docs/design/characterization-and-construction-lineage.md).

`index.json` is a historical curated view with 514 entries; it is not an index of all 5,560
object files and currently omits ranks 6--7. The derived SQLite index can be rebuilt from the
canonical text, but current rebuilds deliberately quarantine all 199 historical R-spines because
their joint F/R gauge action used the wrong relative R character. The 98 F-spines remain valid.
R-spines re-enter only after remint under `equivalence@v1-joint-fr-gauge@2`.

## Dynamic semantics (the living database)

The KB is DYNAMIC, not a snapshot: run artifacts flow in as incremental upgrades via
`prototype/kb_ingest.py`. Every change appends an event to [`events.jsonl`](events.jsonl)
(committed; run-pinned by artifact sha256) and the touched entries accumulate `history` items —
**supersession, never erasure**. Ingestions are idempotent and deterministic given the same
artifact sequence. `kb_assemble.py` remains the from-scratch snapshot builder; the union ledger and
baselines are derived views. At genesis this event log is replayed for exact
historical accounting and successor links. It is not replayed as an answer
stream into the empty product; every current product claim must be generated
and admitted independently under the frozen successor rules.

Later evidence can also invalidate the evidence path of an immutable historical assertion.
[`validity_events.jsonl`](validity_events.jsonl) is the append-only registry for that orthogonal
state. Consumers fold it by exact subject ID and payload hash; an identity mismatch, changed
evidence byte, noncontiguous sequence, or malformed event is an integrity failure. An
`INVALIDATED` object remains available as audit history but is excluded from current scientific
coverage and product views.

Validity events are written only through the narrow committed writer
`prototype/kb_validity.py`. Its current NOCAT action requires a same-ring, same-`N` exact
positive witness and its family-specific exact verification before appending an idempotent,
content-derived event. A witness may be a complete F-symbol fixture checked by Julia or a
constructive fusion-category realization whose parent fusion rules and tensor-closed simple set
are recomputed exactly. The `R6_013` and `R6_026` F-symbol events and the `R6_015`
`Rep(D(S3))` realization correct false historical NOCAT assertions without editing or deleting
the original objects. The `R6_026` table was recovered during a no-ingest audit; the later
`MEM_BUDGET` operational stop under the soft 8 GiB theory profile cannot undo the already
verified existential counterexample.

## Storage architecture (ADR 0014)

Canonical = THIS git-text ledger (objects + state events + validity events: audit, diffs, replay,
exact payloads).
Query = a DERIVED SQLite index (`index.sqlite`, gitignored, deterministically rebuilt; the
relational skeleton only). Audits and the autonomous loop query the index; every assertion cites
the canonical records. Binary-as-canon is rejected (kills diff/audit/merge; native types cannot
hold minpoly+root payloads).

The current `index.json`, SQLite `class_type`/`class_type_asserted` columns,
and arbitrary read-only SQL are historical/debug interfaces, not a public
science API. ADR 0030 requires separate snapshot-bound
`current_admitted`, `historical_asserted`, `nonterminal_assessments`, and
`validation_annex` views; no flat effective class string has successor claim
authority.

The successor validation-annex view also separates native claim profiles,
field-level exact or precision-certified comparisons, reproduction edges,
exact category mappings, compatibility-fiber status, scientific-error
dossiers, and source-integrity dispositions under ADR 0031. None can merge or
duplicate product category spines.

## Regeneration (deterministic)

This command rebuilds the **historical debug/validation KB** and may attach
external-answer-key provenance. It is not the final product-DB generator. The
genesis clean-room product run leaves all external variables unset and emits no
external bytes, source tags, or answer-key scheduling influence.

Before that blind run, a separate no-ingest qualification campaign must route
every record in all three authenticated source inventories through every
legitimately supported solver/verifier path. It may expose and help repair
chain defects, but it has no product writer and supplies no product row or
coverage claim. After the blind product is frozen, the validation annex makes
the record-level union comparison; any product defect forces a new empty-state
run rather than a patch.

That final comparison is native-profile relative: every authenticated source
assertion must be rederived from a complete exact blind-product subject and
matched under its declared exact or numerical semantics. Exact category
mapping remains a stronger separate claim, and every unresolved record still
blocks the gate.

```
python3 prototype/kb_assemble.py <specs_dir> kb
  env: CORPUS_SHA (AnyonWiki git SHA), REPORT (closed-loop report), GANNONHOEHN_DIR (optional)
```

Sorted keys, content-derived hashes, no timestamps — re-assembly of unchanged inputs is a zero-diff.
Evidence-commit cadence: debug phase = stable checkpoints only; post-genesis = every completed run
(append-only supersession, errata not erasure).
