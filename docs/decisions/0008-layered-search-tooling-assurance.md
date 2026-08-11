# ADR 0008 — Layered search, the tooling ladder, and assurance refinements

**Audience:** search, verifier, tooling and assurance designers; scientific leads
**Status:** accepted (refines ADR 0002/0004/0006/0007; a design-alignment record)
§5 tooling default (sympy core) superseded by ADR 0011 D4 + ADR 0012 (Julia exact core); §1's 'non-unitary out of v1 scope' superseded by ADR 0013 D2 (in scope, classified). The layered search structure remains governing.
**Purpose:** pin down, concretely, three things left implicit after ADR 0007 — the
*layering* of the search, the *tooling* posture, and a *refinement of the
assurance model* — and re-state the object scope and the verifier's job so they
are not silently narrowed.

## Context

ADR 0007 fixed the discovery engine as two coupled search+verify loops. In use,
three things needed to be made concrete and were agreed: how the object search is
*layered*, which *tools* compute what (and on what trust footing), and how
*cross-checking* actually earns trust. This ADR records those, and corrects two
recurring narrowings (object = UMTC; cross-check = permanent architecture).

## Decision

### 1. The object is an open, typed profile family — UMTC+c is only v1

The "TQFT object" is a **typed, open, extensible family of profiles**, not a fixed
structure. The ultimate scope is **every topological phase of matter that has a
well-defined mathematical definition, entered through its topological (TQFT) data,
iterating as the field's understanding grows**. **UMTC + chiral central charge `c`
is the v1 *bootstrap* profile** ((2+1)d, bosonic, unitary, semisimple), chosen
because it is the most tractable place to start and yields staged results — it is
**not** the definition of "TQFT object". Unitarity and non-degeneracy are
**profile-specific**, not universal requirements (e.g. non-unitary MTCs such as
Yang–Lee are a planned profile, out of v1 scope). Nothing in code or docs may
hardcode "TQFT = UMTC". Extensions were planned from day one (SCIENCE_OVERVIEW,
[ADR 0004](0004-tqft-boundary-and-realizations.md) §7): non-unitary, fermionic/spin
(super-MTC), non-modular, non-semisimple, higher-dimensional.

### 2. The verifier's job — four decisions, from the axioms

The verifier is the trusted kernel that decides, **from the axioms** (so it works on
candidates *known and unknown*, never a catalog lookup), at the highest reachable
credibility, four typed questions — each graded, certificate-backed, and
blocker-recording:

- **R2 consistency** — does the presented data satisfy the profile's axioms?
- **R3 identity/equivalence** — same object as another, or new?
- **R4 completeness** — is a given family the complete list (or a non-existence certificate)?
- **R5 characterization** — the full invariant set and relationships.

It **certifies given data; it does not search**.
[§2's "certifies given data; does not search" is superseded by ADR 0009 D1:
the solver and the verifier are one engine.]

### 3. The search is layered, with three entry points

The object search (Loop 1) is organised in layers, each *untrusted solver +
verifier certification + completeness*:

- **L0 — enumerate fusion rings.** Input: integer constraints (rank, multiplicity /
  total-dimension bounds, duality). Output: fusion-rule integer tables satisfying
  the based-ring axioms within the bounds, deduped by **fusion-ring isomorphism**
  (`identity.canonical_form`). *(not yet built)*
- **L1 — categorify.** Fusion rule → all F-symbols (`categorify`, with completeness
  `completeness`). *(built)*
- **L2 — braid.** (N, F) → all R-symbols → braided/modular. *(solver not yet built;
  verifier exists)*
- **L3 — invariant index.** Catalog keyed by the invariants (c, S, d…); query by
  target invariant. *(not yet built)*

**Three entry points** map to layers: a given **fusion rule** enters at L1; given
**integer constraints** enters at L0; a given **target invariant** is an L3 query.
The search and verifier are **coupled** (ADR 0007 §4): the verifier's localized
residue is the search's fitness and its identity verdict is the novelty signal.

### 4. Near-term milestone: reproduce existing databases before claiming novelty

Small-rank fusion-category / MTC classification is done by the community (complete
to rank ≈5–6 in general; special sub-classes further; **high rank is open**). Public
data — **AnyonWiki**, small-rank unitary-fusion-category datasets — are
**non-authoritative regression oracles**, never dependencies. The concrete gating
milestone for the generative loop is: **reproduce the known low-rank classifications
(L0→L1) before asserting any new object**. The genuine frontier is mid-to-high rank,
where no complete classification exists.

### 5. The tooling ladder — pure-Python core, per-wall escalation, untrusted backends

> **Superseded operational note (2026-07-25):** this section records the historical
> Python-era ladder. ADR 0011/0012 and the current completeness rule replace it:
> select the most scientifically capable exact backend for the full obligation.
> “Lightest” and pure-Python availability are not selection criteria when they
> reduce theorem scope, completeness, or replay strength. Efficiency only orders
> semantically equivalent exact routes.

CAS tooling is a **pluggable ladder, decided per wall**:

- **Default: sympy** — the core verifier runs on pure Python, so results stay
  replayable anywhere (an E1+ requirement). Minimalism here is about *replayability*,
  not package size.
- **Escalate only on a measured wall** (capability or performance) to the *lightest*
  tool that clears it — a tree, not a line: polynomial/ideal (Gröbner, primary
  decomposition) → **Singular** (installed, `singular_backend.py`); deep number
  theory → PARI/GP; groups → GAP; **Sage** only to *integrate* several at scale
  (Sage's value is integration — it runs Singular/PARI/GAP internally, so
  Sage-vs-Singular is not an independent cross-check).
- **Every backend is UNTRUSTED and pluggable** (propose/verify): it cross-checks or
  emits a certificate the exact checker re-verifies; it never issues a verdict alone.
  Absent, the caller falls back to the pure-Python path and records the missing
  capability as a first-class blocker, so installing the backend auto-raises the
  reachable rung.

`GAP` in this ladder is a capability-audit candidate, not a current dependency or a
verdict authority.  Before expanding native finite-group/group-theoretical category
constructors, broadening the symmetry lane into a selected higher-Lie or finite-group
manifest, or replacing the existing exact `Aut(N)`, group-action/orbit,
representation, or character-table machinery, execute `T-GAP-CAP-AUDIT`.  That audit
must map each exact repository obligation to the relevant GAP core or package
operation, inspect its mathematical contract and hypotheses, pin the core and package
versions, and compare representative exact inputs against the current independent
implementation.  Adoption may mean using a backend, borrowing an algorithm, or
rejecting both; performance may choose only between scientifically equivalent exact
routes.  Any GAP output remains an untrusted proposal or certificate input and gains
no validity, completeness, equivalence, identity, admission, writer, or product
authority until the repository's independent exact checker replays the claimed
proposition.  See the [official GAP project](https://www.gap-system.org/) and its
[reference manual](https://docs.gap-system.org/doc/ref/manual.pdf).

### 6. Assurance refinement — cross-check is scaffolding; the encoding audit is the floor

N-version cross-check across *independent implementations* (the E3
`EXACT_CROSS_CHECKED` rung) is a **development-stage error-correction scaffolding**,
not a permanent architectural requirement. A truly reliable, eventually Lean-verified
verifier does not need redundant paths to hold it up. Two things are **permanent**:

- a reliable verifier **climbing the E-ladder to Lean (E4)**; and
- a **separate, per-profile audit of the encoding common-mode** — the semantic
  crosswalk from the intended mathematics to the checked predicate. This is the
  **irreducible trust floor no tool removes**: feed every backend the same wrong
  encoding and they all agree on the wrong answer. It is a standing gate,
  *independent of the rung achieved*, not merely the residual at the Lean apex.

**Independence has levels** — implementation < algorithm < **formulation** — and a
cross-check's value is bounded by the shallowest common mode (the encoding). The
project's own **object/presentation/realization multiplicity** (a UMTC checked via
F/R, via modular data, via a lattice) is the deepest, formulation-level cross-check
available and is the right place to invest, over piling up interchangeable CAS
backends. E3 is currently realized by **Singular's `vdim`** confirming R4
completeness counts.

## Consequences

- **Docs must not hardcode UMTC as the object** nor present cross-check as permanent
  architecture; the profile family, the four verifier decisions, the layered search,
  the tooling ladder, and the encoding-audit-as-permanent-gate are the reference.
- The **ROADMAP re-orders**: the E2 categorical ladder, categorification (L1),
  obstructions, R3 identity, R4 completeness, exact number-field arithmetic and the
  Singular E3 tier are **delivered**; L0/L2/L3, multiplicity, richer profiles, the
  reproduce-low-rank milestone and the Lean climb are forward.
- The **encoding common-mode audit** becomes a first-class, lane-general gate in the
  credibility model, distinct from the (retirable) cross-check rung.

## Revisit trigger

When L0/L2 land; when a second independent primary-decomposition backend is added;
when the first non-v1 profile (non-unitary or fermionic) is opened; or when the
encoding-audit gate is formalized in the registry.

Links: [ADR 0002](0002-candidate-search.md), [ADR 0004](0004-tqft-boundary-and-realizations.md),
[ADR 0006](0006-verification-engine.md), [ADR 0007](0007-discovery-engine.md),
[CREDIBILITY_GRADING](../CREDIBILITY_GRADING.md).
