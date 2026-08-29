# 0012 — The exact core is Julia/Oscar (sympy demoted); cross-stack communication is structured-contract-only

**Status:** accepted
The exact-core and structured-contract decisions stand. The historical
rank-1--5 “83/83 unitary UMTC ROUNDTRIP_CONFIRMED” sentence is superseded by
ADR 0017 and the 2026-07-25 external-source audit: those rows are historical
pseudo-unitary-branch classifications with T-fingerprint candidate
corroboration, not compatible-unitarity proofs, S-matrix comparisons, or
object-identity edges.

**Accepted partial successor (2026-08-29):**
[ADR 0052](0052-python-first-control-plane-and-native-exact-backend-boundaries.md)
supersedes conflicting language-responsibility and migration-order rules while
preserving structured contracts, independent-oracle roles, and scientific
authority boundaries. Python is the default new control language; Julia is a
bounded exact/threaded/independent-compatibility implementation; solver
migration precedes verifier migration. This ADR remains governing only where
the decisions do not conflict.

**Scope clarification (2026-08-20):** “one exact core” identifies the owner of
the expensive exact algebraic kernels and reusable mathematical contexts for
their declared domains. It does not say that Julia replaces the Python
scientific-control plane, or that Python can replace those Julia kernels.
Python owns lossless source/occurrence accounting, typed contracts and failure
states, orchestration, cheap routing, and reference lookup. Proposition-
specific Python/SymPy and Julia/Nemo differentials remain qualification or
claim-selected evidence; they do not make the two stacks feature-equivalent,
and they need not both execute for every ordinary candidate.

**Date:** 2026-07-19
**Builds on:** [0006](0006-verification-engine.md) (propose/verify; exact→Lean; no external-DB dependency; the solver is untrusted), [0008](0008-layered-search-tooling-assurance.md) (tooling ladder; L0 exact substrate), [0009](0009-verifier-scope-and-phased-roadmap.md) (E-ladder: E2 exact / E3 cross-check / E4 Lean apex), [0011](0011-verifier-as-classifier-scope-hierarchy-julia-engine.md) (the Julia/Calcium exact engine; the classifier)

## Context

0011 settled that the exact-arithmetic **engine** is Julia/Nemo/Hecke/Calcium: a layered benchmark
showed the primitive-element number-field build for degree≥3 F-symbol fields stalls in BOTH sympy and
Sage (>200s), tool-independent, while Hecke's `compositum` does it in ~0.5s — and the full verifier
ladder + classifier now runs there with 0 ERROR on the rank-1..5 corpus (279 categorifications).

Two things then forced this follow-on decision:

1. **A demonstrated hard limit of sympy as an exact engine.** Extending the Singular-backend solution
   extraction to number-field ideals (a work-in-progress) hit the wall directly: sympy's `all_roots`
   raises `NotImplementedError: sorted roots not supported over ZZ[CRootOf(...)]` for **any** algebraic
   tower — it cannot even root-find over Q(√2)(x). Exact solving/verifying over number-field towers is
   precisely what the Julia migration was for. So sympy is **not** a co-equal exact engine; on every
   non-trivial case it would fall back to Julia. "Hybrid" (two peer exact engines) is a fiction.

2. **A cross-stack-communication hazard, stated as a principle (project lead).** Calls *between*
   different stacks are dangerous, and where such communication is unavoidable the data must be a
   **structure agreed in advance**, not an ad-hoc string one side parses out of the other's output. The
   codebase already carried two live instances of the hazard: (a) `singular_backend.py` shells out to a
   Singular **subprocess and parses its stdout strings** — whose monomial format is context-dependent
   (`x2` vs `x^2`), a silent-corruption surface; (b) the closed-loop matcher regex-scraped the twist
   fingerprint `twist_h=[...]` out of a **prose `detail` string** in the Julia verdict — the same
   anti-pattern, self-inflicted.

These refine 0011's engine choice into an architecture rule; they do not reverse anything.

## Decisions

### D1 — The exact core is Julia/Oscar, single-engine; sympy is demoted, not deleted

- **All exact arithmetic — verify (pentagon/hexagon/modular, done), classify (done), derive S/T (done),
  and solve (categorify/hexagon, the Stage-B frontier) — lives in ONE stack: Julia/Oscar.** Number-field
  and number-field-**tower** work (the frontier) is native there (Nemo/Hecke/Calcium; Oscar's Gröbner /
  msolve over number fields). Lean 4 remains the E4 apex above it.
  [Landed form: the exact core is the component set {Singular, Nemo, Hecke}, deliberately
  NOT full Oscar (Polymake precompile failure + unused trust surface; see AGENTS.md
  Environment, STATUS.md).]
- **sympy is retained strictly in non-exact-core roles:** (a) an **independent E3 regression oracle** —
  its *independence* from the Julia stack is its entire value (an independent reimplementation catches
  bugs the primary cannot self-detect); and (b) **glue / IO / recognition / prototyping** (DB parsing,
  numeric→exact recognition via PSLQ, equation construction, orchestration, reporting).
- **sympy is NOT a co-equal exact engine.** Keeping two peer exact engines doubles the correctness
  surface and maintenance for no capability gain — the "peer" one provably falls back on every hard
  case. The one real value of a second stack (independent cross-check) is fully captured by the demoted
  oracle role. This is a *de-facto full migration of the exact core*, with sympy kept only as oracle+glue.

### D2 — Cross-stack communication is structured-contract-only

The hazard is not "more than one stack exists"; it is **interleaved cross-stack calls inside a single
exact computation, exchanging unstructured strings.** The rule:

1. **No interleaved cross-stack string calls in an exact computation.** The Singular-subprocess-stdout
   pattern is banned from the exact core. Within Julia/Oscar, Singular is reached **in-process and
   typed** (Singular.jl under Oscar) — no subprocess, no string re-parse. [Landed form:
   Singular.jl as a direct component of the {Singular, Nemo, Hecke} core, not under full
   Oscar — see the D1 note.] Eliminating this boundary is a
   second, independent reason to migrate the solver to Oscar (beyond capability).
2. **Where a cross-stack boundary is genuinely necessary, it is ONE narrow, versioned, validated data
   contract** — a structure defined in advance, validated on both sides, never a shape one side infers
   from the other's incidental output. Minimize the number of such boundaries.
3. **A second stack may also be used as parallel independent recomputation, compared only at a
   structured verdict level** (the E3 oracle) — never as a mid-computation call. This is the safe way to
   get cross-check value from a second stack.

### D3 — The two live boundaries are named, versioned contracts

The system keeps exactly one narrow Python↔Julia handoff (Python does DB IO + untrusted recognition;
Julia does all exact work), expressed as two versioned structures validated on both sides:

- **`spec@v1`** (Python → Julia): `{ring, cat, labels, unit, N, F, R, unrecognised, multiplicity_free}`,
  where each F/R value is `{"rat":[p,q]}` or `{"coeffs":[ascending int minpoly], "re":.., "im":..}`
  (Julia rebuilds the algebraic number exactly). Recognition is untrusted (propose); the exact verify is
  in Julia.
- **`verdicts@v1`** (Julia → Python): a versioned envelope `{"schema":"verdicts@v1","results":{<file>:
  record}}`, each record `{verdict, detail, time, rank?, twist_h?, gauss?, pseudo_unitary?}`. The
  machine-consumed invariants are **structured fields** (`twist_h` is a JSON array, `gauss` is `[re,im]`);
  `detail` is a human-readable string and is **never** machine-parsed. The closed-loop matcher reads
  `record["twist_h"]` directly (the regex over `detail` is retained only as a legacy fallback).

The longer-term target narrows the boundary further (recognition moving into the Julia stack via
Nemo/Arb PSLQ), leaving Python as pure DB-IO + orchestration + the independent oracle.

## Consequences

- **Reverted** the number-field (`Q(a)`) extension of `singular_backend.lex_groebner` (an
  uncommitted WIP): it is an orphan on the demoted substrate — its only in-repo caller (the pentagon,
  integer-coefficient) never triggers it, and its exact consumption is blocked by the sympy tower wall
  (D1). Number-field solution extraction is rebuilt natively in the Oscar lane (Stage B, task #39).
- The **committed** Singular-subprocess code (`zero_dimensional_count` Q(a) count path, the rational
  `lex_groebner`) is working E3 tech-debt, slated for Oscar-native replacement during the solver
  migration; it is not a new exact-core dependency.
- The twist fingerprint is now a **structured** `verdicts@v1` field, removing the self-inflicted
  string-scrape in the closed-loop matcher.
- Both contracts are **enforced**, validated against ONE canonical schema file per contract
  (`prototype/schemas/{spec,verdicts}.schema.json`): the Python side is authoritative via `jsonschema`
  (`db_schema.py`) — the spec's PRODUCER (`export_spec`) validates before writing, the verdicts' CONSUMER
  (`db_roundtrip_julia` / `db_verify_julia`) validates on read; the Julia side does a defensive
  version-route + shape check (`jl/verify_batch.jl::spec_errors` → a malformed spec is `INPUT_INVALID`,
  a clean verdict, never a silent skip or a mid-verify crash). A regression test (`db_schema_test.py`)
  locks the positives and every off-contract mutation. Not yet done: full JSON-Schema parity on the
  Julia side (JSONSchema.jl) — the defensive subset is sufficient because the producer is authoritative.
- No change was made at that time to the historical verdict payloads: 83 rows carried
  `ROUNDTRIP_CONFIRMED` and 25 were classified beyond the external twist listing. Under the current
  contract, the former means T-fingerprint candidate corroboration on a historical
  pseudo-unitary branch; it does not prove unitarizability, S equality, or object identity.
