# Machine-readable schemas (draft stubs)

**Audience:** schema, verifier and knowledge-base implementers
**Status:** draft exploratory stubs; not released
**Purpose:** turn the first prose contracts into real machine-readable artifacts that reality-test the ontology

These are the project's first machine-readable schemas. They exist to make the
prose contracts executable against a real example and to expose where the
ontology is under- or over-specified before more is built on it. They are **not**
released contracts: no claim, view or acceptance may cite them as authoritative
until a released version and its conformance evidence exist.

## Files

- `based_ring.schema.json` — `BasedRingPresentationSpec@v1` input payload, from
  [THEORY_AND_REALIZATION_CONTRACTS.md](../docs/THEORY_AND_REALIZATION_CONTRACTS.md)
  §3.1. It encodes the **input**, not the `BasedRingProfile@v1` checks (finiteness,
  unit, associativity, duality, Frobenius reciprocity), which are the verifier's job.
- `scientific_claim.schema.json` — the `ScientificClaim` envelope, from
  [CORE_MODEL.md](../docs/CORE_MODEL.md) §2. Faithful to the current field list; it
  does **not** add fields (the grading "achievable ceiling + blocker" of
  [CREDIBILITY_GRADING.md](../docs/CREDIBILITY_GRADING.md) §6 is a proposed CORE
  extension, deliberately not injected here).
- `registry.json` — a stub of the schema-ownership registry described in
  [CORE_MODEL.md](../docs/CORE_MODEL.md) §1, binding each type id to one owner and
  schema file.
- `examples/fibonacci.based_ring.json` — the Fibonacci fusion ring
  ($\tau\otimes\tau=\mathbf 1\oplus\tau$) as a concrete instance that must validate
  against the based-ring schema.

## Format choice and its limits

JSON Schema (draft 2020-12) is chosen for portability; it is a stub decision, not
a project commitment to JSON as the canonical wire format. Two limits are
explicit, not hidden:

- **Canonical bytes are not settled here.** Integer encoding, member ordering and
  duplicate-key rules that make a payload content-addressable are owned by
  [WRITE_PROTOCOL_AND_INTEGRITY.md](../docs/WRITE_PROTOCOL_AND_INTEGRITY.md) §7. A
  JSON Schema validates shape, not canonical form; ordering/uniqueness rules noted
  in the schemas are canonicalization requirements a checker must enforce
  separately.
- JSON has no exact-rational or arbitrary-precision integer type. The based-ring
  payload uses only nonnegative integers, so this is safe here, but later exact
  algebraic-number payloads (F/R symbols over a number field) will need an exact
  representation, not raw JSON numbers.

## Open design questions surfaced by this stub

These are recorded so the schema is not mistaken for settled:

1. **Fusion coefficients**: sparse list of `{a,b,c,n}` (zeros omitted, `n≥1`) vs a
   dense 3-index array. The stub uses sparse with a canonical lexicographic order.
2. **References**: by label string (used here, unambiguous because labels are
   unique) vs by basis index. Both need a canonical rule.
3. `ScientificClaim` marks few fields required; the true required/optional split
   depends on `claim_class` and epistemic route and belongs in CORE, not here.

Reality-test outcome so far: the based-ring payload encodes Fibonacci cleanly; the
`ScientificClaim` envelope is large enough that a stub cannot yet resolve its
conditional-required rules — evidence that CORE §2 needs a per-claim-class
required-field table when it is released.

Live contracts of record: the versioned schemas under `prototype/schemas/` — compatibility-only
legacy spec@v1/v2 and the accepted production exact-root spec@v3
(`db_schema.py` validates all three; ADR 0020 was accepted on 2026-07-27), the ring-specific
and rule-gate-pending
`a4-neargroup-classification-certificate@proposal-v1`, the proposal-only D3.4
common source
`matrix-fusion-scheme-and-gauge-action@proposal-v1`, verdicts@v1, ring_result@v2
(v1 remains historical-readable), kb-entry@v2
(`kb_entry_v2.schema.json`; its historical rules@0.2 C4 NOCAT shape remains
parseable, but all 18 surviving NOCAT rows are `UNDER_REVIEW` because
consumer-side certificate-content replay and successor remint are absent;
kb-entry@v1 remains for explicitly stated compatibility) —
enforced producer-side and defensively consumer-side (ADR 0012 D3). This directory
remains exploratory stubs. A proposed schema does not become released
authority merely because its validator and tests exist.
