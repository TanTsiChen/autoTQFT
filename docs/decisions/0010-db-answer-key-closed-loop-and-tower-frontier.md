# 0010 — DBs as a graded answer key; the closed-loop DB→object; the number-field-tower frontier

**Status:** accepted
The per-wall sympy→Singular escalation note superseded by ADR 0011 D4 (Julia engine); D1/D2/D4/D5 stand.
The historical `verified-local-DB` name and the claim that the shipped-F/R
AnyonWiki lane already closed D2 are superseded by the 2026-07-25 theory audit
and ADR 0017. The current artifact is an external modular-signature index:
finite-decimal twist rows propose T candidates, rank-plus-signature joins do
not establish source-object identity, and the old lane did not compare S.
D2 remains the target contract and is not closed until a pinned, lossless
source inventory assigns every source-local row a native claim profile and
reproduces every authenticated assertion from a complete exact blind-product
subject. ADR 0031 clarifies that this reproduction edge is not automatically
an exact category mapping; exact mappings and object-union counts remain
separate stronger claims.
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

### D1 — External DBs are graded ANSWER KEYS, never the product

The goal is not to repair or publish a more complete external DB; it is to build our own blind,
certified product DB and use the external union to test the producing chain. The external
validation union has three
membership sources: AnyonWiki and Gannon--Höhn--Yamauchi are online external
databases, while Kac is a local external database generated from a pinned
official program and a versioned finite query manifest. All three are
**untrusted, graded regression
oracles** (ADR 0006 §2): we cross-check them mechanically (committed code, never an LLM
comparing numbers), recompute the reference set ourselves deterministically (a published table is a
common-mode risk), and feed their data to the verifier to test its **capability, correctness, and
stability**. Independence of the corroboration edges is unequal and a "consensus" is only as strong
as its weakest edge: our-verifier ↔ anything (strongest, exact, from-scratch) > Kac ↔ DB (Kac
computes from affine-Lie-algebra data) > DB ↔ DB (classification DBs may share literature
provenance; **Gannon–Höhn's `km*` entries are themselves Kac-generated** → NOT independent of our
Kac recomputation — do not double-count). The artifact historically named
`verified-local-DB` is therefore a broad-coverage modular-signature test index
with per-source provenance/confidence, not a verified category set or an
object-level union — verification is the verifier's job. The object-level
external union is formed from all three databases after lossless source-local
enumeration and exact entity resolution. Common-mode generation affects the
independence weight of a comparison, not whether the Kac or Gannon--Höhn row
exists, is retained, or must receive a terminal disposition.

The data model has three non-interchangeable layers. `external-source capture`
records exactly what a pinned source supplied, including raw tokens, absent
fields and parse state. `validation-derived` records contain our exact
recognitions, completions and checks, linked to the immutable source record.
The `product DB` is generated blind and contains neither external bytes nor
external source tags. In particular, reconstructing missing topological data
does not “complete” the external DB and must never alter its source record.

### D2 — The linchpin: source claim → separate reconstruction → round-trip validation

Verifying only the part a DB gives is **necessary but not sufficient**: a set of modular data can
satisfy every S/T-axiom (Verlinde, S²=C, Gauss) yet not be categorifiable. The real proof — and the
mechanism by which our product eventually supersedes answer-key dependence — is the closed loop:

> immutable source record (whatever N/S/T/c/F/R it actually supplies) → create a separate exact
> validation candidate → **reconstruct** missing F/R in that derived layer → **verify** the full
> object under the applicable typed profile → derive its observable data and require an exact or
> precision-certified match to the source claims actually present → emit a validation edge to an
> independently certified product object.

This does two things at once: a constructive existence proof (not just admissibility), and the
strongest validation of our own solver+verifier (the DB's S/T is the oracle for our solved result;
a mismatch begins an our-side-first investigation, not an error verdict). It is the concrete form
of ADR 0009 D1 ("completion IS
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

### D4 — Kac source capture is lossless; exactification and self-checks are separate

For every point requested by the versioned finite query manifest, the local
external Kac DB records the official program output actually requested and
received: source-local query identity, raw central-charge and conformal-weight
tokens, raw S entries, raw Fusion rows, explicit field-presence/parse states
and a content digest. The released source capture asks Kac for its **S-matrix**
and **fusion rules N** wherever the query manifest declares those fields. It
does not replace Kac decimals by affine-formula rationals, derive quantum
dimensions and call them source fields, or synthesize any field Kac did not
emit.

A separate validation-derived artifact may reconstruct exact c/T/S candidates,
parse integer N, and assert relations such as Verlinde(S)=N,
Gauss(T,d)=c and |p₊|=D. Those checks test both our chain and the source claim;
they do not rewrite the source DB. This lifts validation from c-level to the
full object-data level without crossing provenance layers. Kac supplies
object-level data from the queried families, never F/R; our F/R reconstruction
remains validation-derived and our product DB remains blind. The finite query
manifest defines only this version of the local external DB, not Kac's
capability boundary.

### D6 — A claim that an external record is wrong is itself a certified result

Missing source fields, parse failures, unresolved exact recognition, bounded
search misses and one-convention mismatches remain nonterminal. A source-error
claim requires a machine-generated dossier binding the source bytes and
version, source-local object and challenged field/relation, the applicable
theorem, exact substituted values, an independently replayed contradiction,
complete relevant convention/entity-resolution checks, and controls. The
verdict is scoped to precisely that record and claim. A typo-like causal
signature strengthens attribution but is not logically necessary: a systematic
defect can be claimed if it survives the same theorem-level procedure; diffuse
unexplained disagreement remains unresolved. Human review confirms or rejects
the finished dossier and never supplies a missing proof.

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
