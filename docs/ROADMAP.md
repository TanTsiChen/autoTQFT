# Capability roadmap

**Audience:** scientific and engineering contributors
**Status:** active direction; detailed sequencing remains revisable
**Purpose:** order project capabilities by scientific dependency

This roadmap describes scientific outcomes and their important dependencies.
It is not a fixed implementation script: experiments may begin early, while an
authoritative capability is promoted only after its own contracts and evidence
are ready. [Project Status](../STATUS.md) separately owns which stage and task
are active, completed or blocked now.

The settled affirmative design — the **v1** terminal object (a UMTC + chiral
central charge `c`; the bootstrap member of an open, typed profile family, revisable
per [ADR 0004](decisions/0004-tqft-boundary-and-realizations.md) §7), the
object/presentation/realization split, and lattice as the primary realization — is
fixed in ADR 0004 through
[ADR 0006](decisions/0006-verification-engine.md); the discovery engine (two coupled
search+verify loops), the layered search and the tooling ladder are fixed in
[ADR 0007](decisions/0007-discovery-engine.md)/[ADR 0008](decisions/0008-layered-search-tooling-assurance.md);
and the verifier's four certified decisions (R2/R3/R4/R5), the requirement that
unitarity be **verified** not assumed, and the phased build order are fixed in
[ADR 0009](decisions/0009-verifier-scope-and-phased-roadmap.md). This roadmap orders
the capabilities that build toward the goal; the long-term scope is every
mathematically-well-defined topological phase, not UMTC alone.

The capability ordering below aligns with the [ADR 0009](decisions/0009-verifier-scope-and-phased-roadmap.md)
phases: **P0** architecture (fixed) → **P1** the v1 verifier exact-complete (the four
decisions, L0–L5 with unitarity verified, R4 stratified, at E2) → **P2** cross-checking
and reach (E3 wherever feasible, search past the current Gröbner frontier, multiplicity
N>1) → **P3** the Lean apex (E4 per rung) → **P4** open scope (new profile instances).
Realization is a parallel track. [Project Status](../STATUS.md) owns which phase and
item are active, done or blocked now.

## Foundation: repository D0

D0 establishes the documentation and repository floor needed to develop the
scientific system:

- a clear document hierarchy and Project Continuity mechanism;
- concise principles, scientific/system overviews and roadmap;
- a lightweight repository privacy lint with a focused synthetic test;
- a short CI workflow that runs the same privacy test and repository/history
  scan; and
- documented commit/push discipline using standard Git.

D0 exits when those documents are coherent, the focused privacy test and
declared worktree/index/reachable-history profile pass, the foundation commit
is coherent, and the milestone push has successful CI. D0 produces no
scientific TQFT verdict. Its actual completion evidence belongs in Project
Status.

## First scientific slice: known examples and exact based rings

### Literature-grounded reference set (T0)

Build a versioned source collection of well-known, strictly established
examples with primary literature references. It includes positive cases,
negative cases and obstructions, and is not conceptually limited to bosonic
theories.

The first executable subset will target fusion rules and based rings. Source
facts, curated expectations and verifier-produced results remain distinct.

### Minimal knowledge record

Use T0 to implement the first end-to-end record for candidate identity, claim,
evidence, status, citation, verifier identity and history. Provide one query and
one generated human-readable dossier. This real workload will test the data
model before a general database implementation is fixed.

### Lean-backed based-ring verifier

Define canonical exact inputs and verify the initial fusion-rule/based-ring
obligations. The slice must produce replayable acceptance and refutation
evidence and pass both positive and negative T0 fixtures. Lean 4 is the highest
assurance target; auxiliary code may propose or compute data but cannot replace
the checked result.

## Then: discovery and richer exact structures

### Layered generative search

The object search is layered ([ADR 0008](decisions/0008-layered-search-tooling-assurance.md) §3),
each layer an untrusted solver + exact verification + completeness: **L0** enumerate
fusion rings from integer bounds (deduped by fusion-ring isomorphism) → **L1**
categorify → **L2** braid → **L3** invariant index. The coupled complete-and-verify
engine now drives all four decisions (R2/R3/R4/R5); `discover` already reproduces the
rank-2 RSW classification (four UMTCs, fully E3 cross-confirmed) and the rank-3 Ising
sector of the 16-fold way, characterizing each distinct object. Three entry points (a
given fusion rule / integer constraints / a target invariant) enter at the matching
layer. The search is **coupled** to the verifier — its localized residue is the
search's fitness and its identity verdict the novelty signal (ADR 0007 §4) — so
search quality is bounded by verifier quality, not the other way round.

Every candidate goes through the same exact verifier; accepted/refuted/unresolved
results are stored with search provenance. Only an independently checked enumeration
certificate supports completeness within declared bounds (R4); the P2 reach beyond the
current Gröbner frontier (Singular as primary solver, higher rank, multiplicity N>1)
extends this. **Gating milestone: reproduce the known low-rank classifications
(AnyonWiki / Gannon–Höhn / small-rank fusion-category data, used as non-authoritative
regression oracles) before asserting any new object** — the genuine frontier is
mid-to-high rank, where no complete classification exists. The experiment hypotheses and
non-adoptions are recorded in [Candidate search design](CANDIDATE_SEARCH_DESIGN.md).

### Fusion categories and braided profiles

The categorification witnesses and obstructions, and the braided and modular
(UMTC) profiles, are built: the pentagon, both hexagons and modularity are verified
exactly (E2), and **unitarity (L5) is verified, not assumed** — the categorical
quantum dimensions are certified equal to the Frobenius–Perron dimensions via the
gauge-invariant F-bubble product, and the braiding monodromy is certified unitary
(ADR 0009 D2). The ribbon/pivotal rung (L3) is partial. R5 characterization
(invariants, type flags, and Deligne-primality / Galois-orbit / named-family
relations) certifies what each verified object is. Ongoing work extends these
profiles and the regression sets, and stratifies the R4 completeness count, as each
case becomes executable.

### Exact topological data and typed TQFT constructions

The modular checker already derives the exact topological data — quantum
dimensions, twists, the S-matrix and the chiral central charge `c` — from
`(N, F, R)` with explicit premises. Extend this to register constructions that
state spacetime dimension, tangential structure and anomaly information rather
than equating a category with an unspecified TQFT.

### Catalog and query capabilities

Grow the knowledge base to support equivalence claims, novelty relative to
snapshots, dependency-aware invalidation, dynamic collections, schema
migration, APIs and generated dossiers.

## Later: lattice realization

### Hamiltonian specification and implementation conformance

Represent a lattice proposal independently of the program that simulates it.
Test that implementations realize the declared Hamiltonian before interpreting
their numerical output.

### Numerical evidence

Run reproducible finite-system calculations and compare target-relevant
observables under versioned analysis plans. Preserve raw data, uncertainty,
finite-size assumptions and competing interpretations. The outcome is scoped
evidence, not exact proof.

### Complete realization studies

For selected verified TQFT targets, combine exact data, one or more Hamiltonian
proposals, implementation evidence and numerical analyses into queryable
scientific dossiers.

## Scale and future extension

Only after the vertical slices work should the project optimize broad search,
parallel verification, independent implementations, large numerical studies,
disaster recovery and public release qualification.

The roadmap decomposes into two enterprises that scale differently and are
planned separately: **populating the database to the current ceiling** — an
automated activity bounded by compute once the rules exist — and **raising the
ceiling** by authoring new profiles and formal checkers, a human
formal-methods effort. The reachable verification level of any result equals the
coverage of the released rule and checker library, so building that library is
the critical path, not compute or candidate volume (ADR
[0001](decisions/0001-design-review.md) D6).

A future major version may add material proposals. The current system preserves
the provenance and type boundaries needed for that extension but does not
implement material search, synthesis ranking or experimental claims.
