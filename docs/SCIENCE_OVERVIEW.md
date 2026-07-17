# Scientific overview

**Audience:** physicists and scientific developers
**Status:** active research-program overview
**Purpose:** explain the theory-first program and its evidence boundaries

autoTQFT asks a theory-first question: can we discover mathematically
consistent topological phases before committing to a microscopic realization,
then search for lattice models that realize them?

## From fusion rules to TQFT claims

A fusion rule is a compact starting point, not a complete theory. The project
keeps the following steps distinct:

```text
fusion-rule candidate
  -> based-ring consistency
  -> categorification witness or obstruction
  -> braided, ribbon or modular structure
  -> exact categorical/topological data
  -> typed TQFT construction
```

At each arrow, the input may fail to admit the requested structure. Such an
obstruction is a useful scientific result. If a search fails to find a witness
within a stated scope, the result remains unresolved unless a checked
certificate establishes impossibility.

The word “TQFT” is used with a type. A claim records the spacetime dimension,
tangential structure, anomaly or invertible data and the construction that
connects its categorical input to the field theory. A UMTC alone is not
silently treated as every TQFT it might help construct. The affirmative boundary
— what earns the type, the object/realization split, and the realization-evidence
grades — is fixed in
[ADR 0004](decisions/0004-tqft-boundary-and-realizations.md).

The "TQFT object" is a **typed, open, extensible family of profiles**, and the
long-term scope is every topological phase with a well-defined mathematical
definition, entered through its topological data ([ADR 0008](decisions/0008-layered-search-tooling-assurance.md) §1).
Concretely, in the **v1 scope** (ADR 0004/0005) the terminal object is the UMTC
together with its chiral central charge `c` — that pair is the "TQFT object" *in
v1*, the bootstrap profile; later profiles (fermionic/spin, non-unitary,
non-semisimple, higher-dimensional) extend it. A continuum action
is a *presentation* of the object (alongside the categorical data), **not** a
realization; the realization is a lattice model, which is the **primary target**
(what large-scale numerics verify and what materials realize). The knowledge base
is spined by the object, with presentations and realizations attached as
separately-graded claims ([ADR 0005](decisions/0005-realization-production-topology.md)).

## Exact verification

Exact consistency means that required equations are evaluated in exact
representations. Examples include integrality and duality conditions on fusion
rules, associativity, pentagon and hexagon equations, ribbon compatibility,
unitarity and non-degeneracy in the profiles where they apply.

The verifier decides four typed questions **from the axioms** — so it applies to
candidates *known and unknown*, never a catalog lookup — each graded and
certificate-backed: **consistency** (R2), **identity/equivalence** (R3),
**completeness** (R4) and **characterization** (R5). It certifies supplied data; it
does not search. Search proposes (untrusted); the verifier certifies (ADR 0006/0007).

Numerical solvers and computer algebra systems are valuable for finding or
reconstructing possible witnesses. Their output becomes an exact result only
after a declared exact checker replays the relevant equations. Lean 4 is the
intended highest assurance layer; smaller deterministic checkers may provide
useful intermediate assurance when their boundary is explicit.

Topological data such as quantum dimensions, twists, fusion matrices and
modular data are themselves claims. Each value records its premises and the
exact procedure that derived it.

## Reference examples before discovery

The first scientific dataset is a literature-grounded reference set. It will
contain familiar positive examples, negative examples and known obstructions,
with exact citations and a declared verification profile for every expected
fact. The first executable subset starts with exact fusion-rule and based-ring
data. Its source cases sit within the v1 scope — (2+1)d, bosonic, unitary,
semisimple ([ADR 0004](decisions/0004-tqft-boundary-and-realizations.md) §7);
later versions extend beyond it (fermionic/spin, non-unitary, higher-dimensional).

Source-level facts and executable expectations are kept separate. A paper may
justify entering an example into the source collection; the project verifier
must still produce its own replayable result rather than treating a copied
expected answer as proof.

The reference set serves three purposes:

- developing the scientific data model;
- testing and refuting verifier implementations; and
- detecting regressions as exact profiles expand.

Membership is versioned. Human curators may add, correct or remove entries
without erasing the history used by earlier evaluations.

## Candidate search

Once an exact slice works on known examples, bounded search can propose new
fusion rules and witnesses. Enumeration, constructive algorithms, stochastic
search, program evolution, LLMs and human insight are all
possible proposal methods.

Search may propose isolated objects or programs that generate candidate
families. A fitness score is only proposal feedback: it is neither exact
evidence nor a coverage certificate, and checking finitely many generated
objects does not prove a universal family claim. The experimental boundary is
defined in [Candidate search design](CANDIDATE_SEARCH_DESIGN.md).

Every proposal enters the same verifier path. Search strategy affects coverage
and priority, not the acceptance standard. The database retains accepted,
refuted and unresolved candidates together with their search scope and
provenance.

## Lattice realization

For a TQFT satisfying a declared exact profile, the project may propose one or
more lattice Hamiltonians. The evidence chain is:

```text
realization target
  -> canonical Hamiltonian specification
  -> implementation/construction conformance
  -> numerical runs
  -> versioned analyses
  -> comparison with target observables
```

Relevant comparisons can include ground-state degeneracy, gap and finite-size
scaling, topological entanglement signatures, modular or symmetry responses,
anyon-related observables and phase stability. The required set depends on the
target and numerical method; there is no universal deterministic classifier
for arbitrary finite data.

Numerical workflows must make Hamiltonian parameters, boundary conditions,
system sizes, solver settings, raw outputs, uncertainty and analysis choices
reproducible. Multiple analyses may disagree. The knowledge base records the
evidence and assumptions rather than collapsing them into an exact theorem.

## Future material layer

A future major version may connect lattice evidence to material candidates,
electronic-structure calculations and experimental constraints. The present
project preserves provenance and typed extension points for that work but does
not implement or claim material realization.
