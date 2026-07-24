# Classifier and framework registry — design sketch

Companion to [ADR 0011](../decisions/0011-verifier-as-classifier-scope-hierarchy-julia-engine.md). A
concrete sketch of the L1 profile interface and the L2 classifier, so a new mathematical framework
plugs in without touching the exact substrate (L0) or the classifier driver (L2). This is a design
note (not a decision); the current fusion/modular region is the first registered profile.

## The profile interface (L1)

A **profile** registers one mathematical framework. It is a module exposing:

| field / op | meaning |
|---|---|
| `representation` | what data defines an object (fusion: `labels, unit, N, F, R`; SPT: a group `G` + cocycle `ω ∈ H^{d+1}(G,U(1))`; …) |
| `parse(input) → object \| INPUT_INVALID` | typed input → internal object; malformed/incomplete input is flagged, not classified |
| `consistency(object) → :consistent \| (:inconsistent, reason) \| (:unresolved, state)` | the framework's axioms (pentagon+hexagon; cocycle condition; …). **`:inconsistent` is the only source of `DISPROVED`**; `:unresolved` covers TIMEOUT / unsupported input / implementation failure and NEVER maps to `DISPROVED`. |
| `classify(object) → (type_tag, invariants)` | place a *consistent* object in this framework's type lattice + compute its invariants |
| `type_lattice` | the enumerable classes (nodes) and their partial order |
| `invariants` | the graded characterisation (R5): central charge, rank, number field, Galois orbit, named-family / NOVEL |
| `grade(check) → :E2 \| :E3 \| :E4` | the trust basis of each check (exact / cross-checked / Lean) |

**Invariant:** `consistency` decides *categorifiable-or-not* (well-defined vs inconsistent);
`classify` never emits `DISPROVED` — a self-consistent object always lands on a node.

## The classifier (L2)

```
classify(typed_input):
    P   = route(typed_input.type_tags.framework)     # pick the registered profile
    obj = P.parse(typed_input)                        # -> INPUT_INVALID / INPUT_INCOMPLETE on bad data
    c   = P.consistency(obj)
    c.tag == :inconsistent && return DISPROVED(c.reason)   # the only DISPROVED
    c.tag == :unresolved   && return OPERATIONAL(c.state)  # TIMEOUT / UNSUPPORTED /
                                                           # implementation failure
    (type, inv) = P.classify(obj)                     # place in the lattice
    return certificate(type, inv, grade)              # E2/E3/E4 per check; Lean apex
```

Only `:inconsistent` returns `DISPROVED`; `:unresolved` returns the operational verdict —
invariant 3 (no verdict collapse, AGENTS.md): TIMEOUT, unsupported input and implementation
failure are operational states, never refutation or acceptance.

Grading, Lean (E4), and propose/verify are orthogonal to the framework — they wrap every profile.

## First registered profile — fusion/modular (the current region)

- **representation:** `(labels, unit, N, F, R)` — AnyonWiki NumericCategories, recognised at full
  precision to exact QQBar (`prototype/export_spec.py` + `db_numeric_categories.recognize_minpoly_hp`).
  Caveat: recognition-from-external-numerics is a VALIDATION-side tool (answer-key/annex lane);
  production entries carry `f_r_origin=solver` (kb-schema-and-implementation.md ruling 2026-07-20).
- **consistency:** pentagon (`verify_fusion_category`) + hexagon (`verify_braided`) + a non-degenerate
  F-bubble. Exact over Nemo `QQBar`.
- **type_lattice** (finite, enumerable — the point of scoping to categorifiable + semisimple +
  multiplicity-free data):
  ```
  fusion ──(braiding)──▶ braided ──(twist)──▶ [ braided_nonribbon | ribbon ]
                                    ribbon ──(det S)──▶ { symmetric | pre-modular | modular }
      every node × { unitary | non-unitary }        (pseudo-unitary gate: d_cat == d_FP)
  ```
  det-S gate, split criterion: symmetric vs pre-modular is decided by the Muger center
  (symmetric = EVERY object transparent; pre-modular = a proper transparent subcategory);
  det S ≠ 0 → modular.
  Axis gate, labeled honestly: the implemented flag is PSEUDO-unitarity
  (`d_cat == d_FP`, gauge-invariant); unitarizability ("a unitary structure EXISTS") is a
  strictly stronger claim not decided by this flag (cf. docs/THEORY_AND_REALIZATION_CONTRACTS.md).
- **classify:** `prototype/jl/src/Verify.jl::verify_modular` — categorical dims `d_cat = 1/[F^{a a* a}_a]_{1,1}`
  → twist → S-matrix → tag. `MTC (unitary) = UMTC` is the v1 terminal (ADR 0004); non-unitary /
  pre-modular / symmetric / braided-non-ribbon / fusion are the other nodes.
- **invariants (R5):** central charge `e^{2πic/8}` (Gauss sum), rank, number field, Galois orbit,
  named-family / NOVEL.
- **grade:** E2 (exact QQBar) now; E3 (sympy cross-check) available; E4 (Lean) the apex.

## Adding a framework (illustration, not implemented)

**SPT / invertible (SPT, TI):** `representation = (G, ω)`; `consistency` = the cocycle / cobordism
condition; `type_lattice` = the cohomology / cobordism classes; `invariants` = the class + partition
function on generating manifolds. Different math framework (cohomology / K-theory), NOT fusion
categories — plugs in at L1, reusing L0 (exact substrate) and L2 (the driver). See ADR 0011 for the
scope hierarchy (topological order → UMTC; SPT/invertible → cobordism; SET → G-crossed; fermionic → K-theory).

## Boundaries preserved

- **L0** exact substrate (Julia/Nemo/Hecke/Calcium + Lean) is framework-agnostic and shared.
- **`DISPROVED` = inconsistent** (fails the framework's own axioms), never "off one profile".
- The registry classifies **theories** (math objects); **models** (physical lattice realisations) are
  L4, a separate realization map.
- Design the seam now; **implement only the current region** (no empty framework stubs).
