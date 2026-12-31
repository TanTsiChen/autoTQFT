# Machine-readable schemas (draft stubs)

**Audience:** schema, verifier and knowledge-base implementers
**Status:** draft exploratory stubs; not released
**Purpose:** turn the first prose contracts into real machine-readable artifacts that reality-test the ontology

These are early exploratory schema examples, not the current theory interface.
They make a proposed vocabulary executable against one example and expose where the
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
  ($`\tau\otimes\tau=\mathbf 1\oplus\tau`$) as a concrete instance that must validate
  against the based-ring schema.

## Format choice and its limits

JSON Schema (draft 2020-12) is chosen for portability; it is a stub decision, not
a project commitment to JSON as the canonical wire format. Two limits are
explicit, not hidden:

- **Canonical bytes for these stubs are not settled here.** The future proposal
  in [WRITE_PROTOCOL_AND_INTEGRITY.md](../docs/WRITE_PROTOCOL_AND_INTEGRITY.md)
  §7 does not replace any current format's actual byte contract. A
  JSON Schema validates shape, not canonical form; ordering/uniqueness rules noted
  in the schemas are canonicalization requirements a checker must enforce
  separately.
- Numeric interoperability must be explicit. The stub uses nonnegative integer
  fusion coefficients; an implementation must preserve their exact values.
  Current F/R inputs already use exact rational/algebraic encodings through the
  category contract below, not floating-point surrogates. These stubs do not
  postpone that implemented capability or define its encoding.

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

## Current scientific interfaces

Use the [actual stage owners](../docs/ARCHITECTURE.md#one-complete-category-through-the-actual-owners),
not this stub registry. `prototype/autotqft/evidence/category_contract.py`
validates current exact `spec@v3` scalar and multiplicity-bearing coordinates;
`spec@v1` remains a selected external-recognition input. Shape checking does not
prove complete coherence. `verification.receipt` and the complete-proof/category
readers own the current evidence joins. Physical consumer contracts remain
under `harness/contracts/` with their own interpreters.

The old flat `db_schema.py`, whole ring-result and KB-grade/ingestion protocols
are retired, not current compatibility APIs. Historical data and schema files
retain their recorded meaning; a filename under `prototype/schemas/` alone
does not establish a live consumer or acceptance authority. The
[KB boundary](../kb/README.md) records their scientific dispositions. No schema
stub, validator or green shape test releases a writer or proves a category.
