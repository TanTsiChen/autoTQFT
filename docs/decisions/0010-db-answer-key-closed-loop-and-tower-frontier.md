# 0010 — DBs as a graded answer key; the closed-loop DB→object; the number-field-tower frontier

**Status:** accepted
The per-wall sympy→Singular escalation note superseded by ADR 0011 D4 (Julia engine); D1/D2/D4/D5 stand.
The historical `verified-local-DB` name and the claim that the shipped-F/R
AnyonWiki lane already closed D2 are superseded by the 2026-07-25 theory audit
and ADR 0017. The current artifact is an external modular-signature index:
finite-decimal twist rows propose T candidates, rank-plus-signature joins do
not establish source-object identity, and the old lane did not compare S.
D2 remains the target contract and is not closed until a pinned, lossless
source inventory maps each source-local row to a reconstructed exact spine.
Historical `UMTC` wording is also read under ADR 0017: compatible
unitarizability needs its own witness.
**Date:** 2026-07-18
**Builds on:** [0006](0006-verification-engine.md) (propose/verify, no external-DB dependency), [0008](0008-layered-search-tooling-assurance.md) (tooling ladder; reproduce known DBs before novelty), [0009](0009-verifier-scope-and-phased-roadmap.md) (four decisions; "completion IS verification"; phased roadmap)

## Context

P1 (Bar 1) is complete: the verifier makes all four certified decisions R2–R5 over L0–L5 with
unitarity verified, exact + E-graded. Executing P2 (E3 + reach) surfaced, in dialogue, four
decisions worth recording precisely — how the external DBs relate to the verifier, what "using a
DB entry" actually requires end-to-end, and where the exact-arithmetic capability boundary now sits.
These refine ADR 0006/0008/0009; they do not change direction.

## Decisions

### D1 — External DBs are a graded ANSWER KEY that TESTS the verifier, never a deliverable

The goal is not to build a trustworthy external DB; it is to build our verifier, whose certified
output (the ledger) is the deliverable. AnyonWiki / Gannon–Höhn / Kac are **untrusted, graded
regression oracles** (ADR 0006 §2): we cross-check them mechanically (committed code, never an LLM
comparing numbers), recompute the reference set ourselves deterministically (a published table is a
common-mode risk), and feed their data to the verifier to test its **capability, correctness, and
stability**. Independence of the corroboration edges is unequal and a "consensus" is only as strong
as its weakest edge: our-verifier ↔ anything (strongest, exact, from-scratch) > Kac ↔ DB (Kac
computes from affine-Lie-algebra data) > DB ↔ DB (classification DBs may share literature
provenance; **Gannon–Höhn's `km*` entries are themselves Kac-generated** → NOT independent of our
Kac recomputation — do not double-count). The artifact historically named
`verified-local-DB` is therefore a broad-coverage modular-signature test index
with per-source provenance/confidence, not a verified category set or an
object-level union — verification is the verifier's job.

### D2 — The linchpin: the closed-loop DB→object (complete + round-trip verify → certified object)

Verifying only the part a DB gives is **necessary but not sufficient**: a set of modular data can
satisfy every S/T-axiom (Verlinde, S²=C, Gauss) yet not be categorifiable. The real proof — and the
mechanism by which our ledger eventually supersedes the DBs — is the closed loop:

> DB entry (N + S/T/c, no F/R) → **complete** the missing F/R (the solver) → **verify** the full
> (N,F,R) is a consistent UMTC → **derive** its S/T and require it to **reproduce the DB's S/T
> exactly** → emit a certified object.

This does two things at once: a constructive existence proof (not just admissibility), and the
strongest validation of our own solver+verifier (the DB's S/T is the oracle for our solved result;
a mismatch means our bug or the DB's). It is the concrete form of ADR 0009 D1 ("completion IS
verification; solving is the sparse-input case") applied to real external data. **Not yet built.**
It requires D3–D5 below; each missing piece is where the loop currently breaks.

### D3 — The exact-arithmetic frontier is the number-field DEGREE, and now the TOWER

The dominant capability wall is not rank but the **degree of the quantum dimensions' number field**.
Fixed this stage at the categorification/pentagon layer: quantum dims via **CRootOf** (the Perron
root of the integer characteristic polynomial — cheap zero/sign in any degree, replacing the
`eigenvects`→nested-radical→`minimal_polynomial` blow-up), and the pentagon solve routed to
**Singular `stdfglm` + shape-position extraction** (replacing sympy's stalling Groebner). The **next
foundational piece is number-field-TOWER arithmetic**: for a cubic ring the braid/hexagon solves
over Q(a) (Singular gives the shape-position basis, e.g. FR_3_1_0_3 → 2 solutions), but the solutions
live in a tower Q(a, ζ) and exact `is_zero` on composite tower elements blows up in sympy's
per-element minimal polynomial. Decision: implement **fixed-primitive-element (or Singular/PARI)
tower `is_zero`** — the same "right representation makes it cheap" lesson as CRootOf, one level up.
Tooling escalation stays per-wall (ADR 0008): sympy core → Singular for ideals/solve → tower field.

### D4 — The local DB stores the FULL Kac-computed modular data (S and N), with self-checks

The deterministic Kac recomputation must be complete, not partial: beyond c + conformal weights +
quantum dims, store the **S-matrix** and the **fusion rules N** (Kac's `S` and `Fusion` commands),
re-derive and assert the internal relations (Verlinde(S)=N, Gauss(T,d)=c, |p₊|=D) rather than trust
the printout. This lifts the answer key from "c-level" to "full S/T-level" — the level the D2
closed-loop must match against — and cross-checks our verifier's derived S and N, not just c. Scope
caveat: Kac gives **object-level (S,T,N,c), never F/R**, and covers only the WZW-reachable family;
it enriches the object oracle but never supplies the categorical (gauge-level) data, which stays the
solver's job.

### D5 — Typed-open input includes object-level (S/T) as a first-class entry point

ADR 0009 D4 fixed typed-open I/O. Concretely, the verifier must accept **object-level modular data
(S/T/c/dims) as an input type** and make "is this a consistent MTC's modular data?" a first-class
decision — today only the mechanical `db_crosscheck` checks the necessary S/T-axioms, and the main
engine requires (N,F,R) or solves from N. Object-level input is the DB's native shape and the head of
the D2 loop.

## Consequences

- **P2's spine is D2 (the closed loop), which pulls D3 (tower `is_zero`) + D4 (full Kac S/T) + D5
  (object-level input).** Multiplicity N>1 and a second DB (Gannon–Höhn) extend reach in parallel.
- No change to ADR 0006's rule: the DB is never a verification dependency; the closed loop uses it
  only as an oracle/answer key, and the certified object rests solely on our exact checkers.
- The [roadmap](../ROADMAP.md) ("cross-checking and reach") and the [Project Status](../../STATUS.md)
  own the live ordering; this ADR owns the four decisions behind it.
