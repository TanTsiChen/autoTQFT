# 0020 — Exact algebraic-root identity and `spec@v3`

Status: accepted (rule-evolution decision, 2026-07-27)

**Implementation correction (2026-08-18):** an AnyonWiki primary source parser
incorrectly treated one library's nonreal-root iteration order as the public
global `(Re, Im)` order. The implementation now performs an exact resultant-
projection ordering and agrees with a separately written Julia/Nemo replay over
the complete current 46-record `S+h` domain. Affected primary-only candidate
identities are superseded; the decision itself was correct. See the
[correction and independent-replay report](../reports/anyonwiki-sl2-canonical-root-order-correction-and-independent-replay-2026-08-18.md).

Builds on: [0012](0012-exact-core-julia-oscar-and-structured-cross-stack-contracts.md),
[0014](0014-kb-storage-canonical-text-ledger-plus-derived-query-index.md), and
[0016](0016-catalogue-equivalence-convention.md)

## Context

Legacy `spec@v1` and `spec@v2` identify a non-rational algebraic candidate by
an integer polynomial and a pair of binary64 approximations `(re, im)`. The
Julia verifier reconstructs every exact `QQBar` root and accepts the unique
root inside a fixed numerical ball.

That is fail-closed, but it is not an exact identity format. Two exact roots
can be closer than the fixed separation radius, and the serialization of an
internally known exact value needlessly passes through `ComplexF64`. Tightening
the radius moves the boundary without removing it. Library root-iteration
order is also not a public portable identity.

This matters before an autonomous database run because generated `F` and `R`
tables, KB payloads, and content-derived spine keys must preserve the exact
algebraic value across processes and machines.

There is a second byte-boundary ambiguity. Ordinary JSON parsers commonly
retain either the first or last occurrence of a repeated object member. A
document containing two `schema`, `F`, or nested algebraic-value fields can
therefore denote different materialized objects under different parser
policies even when every downstream algebraic operation is exact. Exact value
identity requires an unambiguous document before object materialization.

## Decision

### D1. Release `spec@v3` as the production exact-value contract

The top-level field

```text
indexing = scalar@v1 | multiplicity@v2
```

states whether `F` and `R` keys use scalar or matrix indexing. This removes
the need to infer the indexing convention from a version number or key shape.

Rational values use one reduced pair with positive denominator:

```json
{"rat": [p, q]}
```

A non-rational value uses:

```json
{
  "coeffs": [c0, c1, "...", cd],
  "root_order": "real_imag_lex_exact@v1",
  "root_index": 1
}
```

The coefficient list is ascending and must be the primitive,
positive-leading, irreducible integer minimal polynomial. `root_index` is
one-based in the exact lexicographic order of `(real(root), imag(root))`.
Both comparisons are exact algebraic comparisons in `QQBar`; no numerical
approximation participates in identity.

Every specification byte reader rejects a repeated JSON object member at any
nesting depth before selecting either value. A duplicate is `INPUT_INVALID`;
first-wins or last-wins parser behavior is never part of the scientific
contract. Programmatic validators continue to validate already materialized
objects, but production file inputs must enter through the duplicate-rejecting
byte loader.

### D2. New producers emit only v3

The exact Julia solver serializes every internally known `QQBar` value directly
to v3. It does not emit a binary64 approximation and then ask a later reader to
recover the value.

The scalar and multiplicity Julia checkers accept the matching v3 indexing
form. KB ingestion and spine reconstruction preserve and read the exact value
object without converting it to a legacy selector.

### D3. v1 and v2 remain compatibility inputs, not production output

Existing source-recognition artifacts and historical evidence remain readable
under their frozen contracts. They retain their fail-closed separation test.
Compatibility does not authorize a new production writer or a final product
release to emit a finite-decimal selector.

An exact migration of a legacy artifact means:

1. reconstruct the one candidate selected under the frozen legacy contract;
2. serialize that exact `QQBar` value as v3;
3. rerun the relevant exact verifier;
4. bind the old and new bytes in migration evidence.

Such migration proves equality to the selected exact candidate. It does not
prove that an external finite-decimal source intended that candidate.

### D4. Canonical identity artifacts are reminted before genesis

Changing the canonical algebraic-value serialization can change
content-derived spine keys even when the mathematical value is unchanged.
No existing debug spine ID is silently reinterpreted.

Before the clean product calculation:

- solver-produced specs are regenerated as v3;
- retained legacy positive witnesses are migrated or explicitly marked
  compatibility-only;
- all `F` and joint `(F,R)` spines are reminted from exact values under the
  released encoding;
- old-to-new identity edges are retained as migration history where an old
  debug artifact was externally referenced; and
- the full equivalence and membership replay is rerun.

This remint is coordinated with the already required corrected joint
`(F,R)` gauge remint. A v3 byte conversion alone cannot inherit an old
equivalence certificate.

### D5. External recognition remains epistemically separate

AnyonWiki or another finite-decimal source may still yield a v1/v2 candidate
through an untrusted recognition lane. Increasing recognition degree, height,
precision, or tolerance cannot turn the source decimal into exact truth.
Source identity remains governed by the external-source dossier and exact
reconstruction policy.

### D6. Platform qualification is implementation evidence, not scientific scope

The pinned Darwin arm64 environment under the recorded CPython requirements
lock and Julia Manifest is the initial replay-qualified platform. This names
the first environment on which the cross-process byte and exact-root contract
has been replayed; it does not restrict the mathematical contract, catalogue
scope, or admissible future production hosts.

Before another operating system, architecture, or dependency graph is added
to the supported implementation matrix, it must pass the same empty-depot,
fresh-process exact-root and byte-stability replay. Failure or absence of that
replay means only that the implementation platform is not yet qualified. It
cannot narrow a scientific claim or invalidate an exact object already
replayed under a qualified environment.

## Rejected alternatives

- **Smaller floating tolerance:** still a finite-resolution identity and can
  reject sufficiently close roots.
- **Root-array position returned by a library:** iteration order is not a
  versioned mathematical convention.
- **Store both exact index and decimal selector:** duplicates authority and
  permits disagreement.
- **Use an isolating box immediately:** exact rational boxes are viable, but
  the exact total order already supplies a smaller deterministic contract.
  A future successor may add isolators if independent replay or formalization
  makes them preferable.

## Required evidence for acceptance and rollout

Replayed before the 2026-07-27 rule decision:

1. Python schema and cross-field validation reject reducible, nonprimitive,
   negative-leading, noncanonical-rational, malformed-order, and
   out-of-range inputs. Both Python and Julia production byte readers reject
   top-level and nested repeated JSON members before object materialization.
2. Julia scalar tests distinguish roots closer than the legacy separation
   radius and reject malformed exact identities.
3. Julia matrix tests prove the same genuine-multiplicity control under
   legacy v2 and exact v3.
4. Solver emission, scalar verification, KB ingestion, and spine reading form
   one v3 end-to-end regression.
5. Legacy v1/v2 positive and negative compatibility tests remain green.
6. A clean-environment replay confirms byte-stable v3 output and exact
   root identity on the initial replay-qualified platform; every additional
   supported platform is named and replayed before admission.

Before genesis:

7. The migration/remint campaign has complete item accounting and no
   unresolved identity row before genesis.

## Consequences

After acceptance, the old numerical root-selection radii are compatibility
controls only. They cannot be described as production truncation parameters
and cannot affect an autonomously generated database object.

Likewise, an exact verifier result applies only to the unique parsed object.
Ambiguous repeated-member bytes have no verifier-selected interpretation and
cannot be admitted as compatibility evidence.

The scientific lead accepted this rule prospectively on 2026-07-27. Acceptance
does not edit `autotqft-rules@0.2`, reinterpret a current KB entry, or grant an
old debug identifier the new semantics. The item-accounted migration,
coordinated F/joint-FR remint, independent replay, and clean genesis remain
separate mandatory events.
