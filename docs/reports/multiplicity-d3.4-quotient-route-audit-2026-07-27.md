# Multiplicity D3.4 quotient-route audit

**Date:** 2026-07-27
**Scope:** the continuous nonabelian gauge quotient for fixed
multiplicity-bearing fusion data
**Status:** quotient semantics fixed by theorem; the common strict-unit
equation source and complete product-`GL` factor/path census now have a
versioned proposal artifact with fresh Julia regeneration and an independent
pure-Python reconstruction. The artifact verifies no quotient-theorem
hypothesis and leaves the strict-unit-to-full-`G` theorem bridge explicit.
The Rep(A4)-specific classification route separately has a deterministic,
independently replayed proposal certificate for its two exact parent classes.
Both remain proposal-only; the general quotient presentation and released
`equivalence@v2` remain open, so there is no D3.4 product-completeness claim

## 1. Result

The terminal D3.4 object is the exact geometric quotient, not an empirical
matrix normal form and not a finite collection of convenient trace words.
The theorem fixes the scientific semantics; it does **not** yet select a
unique computational presentation.

For a based ring `(R,B)`, let `X(R,B)` be the characteristic-zero fusion
scheme cut out by the complete pentagon and unit equations, with every
associator determinant inverted. Let

```text
G = product over nonzero fusion spaces Hom(a tensor b,c)
    of GL(N^{ab}_c)
```

act by simultaneous changes of trivalent bases. The relevant primary results
are:

1. Etingof--Nikshych--Ostrik, arXiv `math/0203060v11`, Theorem 2.28,
   prove Ocneanu rigidity and, in particular,
   finiteness of the equivalence classes realizing fixed fusion data:
   [On fusion categories](https://arxiv.org/abs/math/0203060).
2. Davidovich--Hagge--Wang, arXiv `1305.2229v1`, Section 4.1, identify the
   stabilizer of a fusion system under
   the full gauge group with the scalar coboundary subgroup
   `g^{ab}_c = zeta(a) zeta(b) / zeta(c) * identity`. It is independent of the
   point. Consequently all gauge orbits have the same dimension and are
   closed:
   [On Arithmetic Modular Categories](https://arxiv.org/abs/1305.2229),
   Section 4.1.
3. Hagge--Titsworth, arXiv `1509.03275v1`, then apply reductive geometric
   invariant theory. Their Theorem 1.5 gives a geometric quotient

   ```text
   X(R,B) -> Y(R,B) = Spec(O(X(R,B))^G)
   ```

   whose set-theoretic fibers are exactly gauge orbits. Quotienting the
   resulting finite scheme by the finite based-ring automorphism group gives
   monoidal-equivalence classes:
   [Geometric Invariants for Fusion Categories](https://arxiv.org/abs/1509.03275).

This is stronger than the earlier design concern about arbitrary nonclosed
orbits: on the valid fusion-system locus the cited stabilizer theorem supplies
the closed-orbit hypothesis. It also applies before imposing unitarity and
therefore preserves the project's unitary and non-unitary scope.

## 2. What the theorem does and does not give us

The theorem gives the correct mathematical quotient for arbitrary fusion
multiplicity. It does **not** by itself give autoTQFT a computational
completeness certificate or show that explicitly materializing the complete
invariant ring is the best algorithm.

In particular:

- Ocneanu rigidity proves finiteness of quotient points; local tangent
  vanishing alone does not enumerate them.
- Existence of a finite separating set does not identify a complete,
  efficiently computable set for a particular input.
- The multiplicity-free monomial-kernel implementation is one special case.
  It cannot be transplanted to a product of nonabelian general linear groups.
- Ordinary traces of blocks between independently gauged spaces, arbitrary
  singular values, and an experimentally sufficient set of trace words have
  no terminal authority.
- A supplied exact gauge witness proves one positive orbit membership. Failure
  to find such a witness does not prove nonmembership and does not count the
  quotient.
- A nonradical quotient scheme can have vector-space degree larger than its
  number of closed points. Exactly-once catalogue counting needs the distinct
  support, with a characteristic-zero trace-form or an equivalently exact
  replay, not an admitted radical-engine count.

Hagge--Titsworth's practical monomial construction is specifically
multiplicity-free. Their arbitrary-multiplicity result establishes existence
of a finite separating invariant family but does not provide a comparable
production algorithm. Treating that existence theorem as a mandate to
materialize a potentially enormous invariant ring would be an unjustified
algorithm choice.

## 3. Admissible exact presentations

The following presentations may enter the Rep(A4) mini-trial. None is
terminal without the listed proof obligations.

1. **Invariant algebra.** Compute the complete localized invariant ring, or a
   theorem-backed separating family, then solve its zero-dimensional quotient
   support. Generator/separation completeness and every elimination identity
   must replay.
2. **Orbit-component decomposition.** Because there are finitely many closed,
   irreducible gauge orbits, the reduced support of the fusion scheme is a
   finite disjoint union whose irreducible components are precisely those
   orbits. A localized minimal-prime decomposition can therefore present the
   same quotient, provided primality, radical/support exhaustion, and the
   identification of every component with a gauge orbit are independently
   certified. An engine-reported primary decomposition is not enough.
3. **Exhaustive slice atlas plus complete orbit decision.** A finite,
   determinant/rank-stratified gauge atlas may enumerate representatives if
   its opens and residual strata form a proved cover. Candidate pairs can then
   be decided by the full polynomial system for the gauge matrices with every
   determinant inverted: nonempty proves equivalence and a replayed unit ideal
   proves inequivalence. Local transversality, dimension equality, or failed
   witness search is not a cover or a negative decision.
4. **Ring-specific classification theorem.** For a named control ring, a
   published characteristic-zero classification may present the finite
   quotient support directly if autoTQFT mechanically checks every theorem
   hypothesis, constructs and independently verifies one exact representative
   of every listed class, proves the representatives distinct under the
   theorem's equivalence relation, and replays the complete finite relabelling
   quotient. This is a valid control presentation for that ring. It is not a
   general matrix quotient algorithm and cannot be extrapolated to another
   fusion tensor.

These are exact presentations of the same geometric quotient. A
hybrid is allowed, for example component decomposition for discovery,
invariants for durable identity, and explicit matrix witnesses for positive
edges. The mini-trial should select by proof completeness first and practical
feasibility second; it must not make 8 GiB or a wall-clock observation part of
the scientific proposition.

## 4. Required exact construction

For each fixed fusion tensor, a terminal `equivalence@v2` computation must
bind and independently replay all of the following.

1. **Fusion scheme.** Rebuild the complete original-coordinate pentagon ideal,
   unit equations, rigidity/nonvanishing conditions, and determinant
   localizations from the fusion tensor. Sparse storage is allowed only as a
   lossless representation of this full scheme.
2. **Convention bridge.** Prove that the strict-unit `spec@v2` coordinates and
   unit-adjacent identity gauges used by the checker present the same quotient
   as the full fusion-system convention in the theorem. This cannot be left as
   an implicit normalization assumption.
3. **Gauge representation.** Rebuild the complete product-`GL` action,
   including the accepted matrix-index convention, and verify the effective
   scalar-coboundary stabilizer/kernel statement in the admitted theorem
   domain.
4. **Quotient presentation.** Identify which admissible presentation from
   Section 3 is used and carry its theorem-specific completeness evidence.
   A bounded search that merely separated observed samples is nonterminal.
5. **Quotient equations or cover.** Retain the full exact elimination,
   component, or chart-cover identities that an independent replayer can
   reconstruct. Prove that the orbit space has finite support or return
   `UNRESOLVED`.
6. **Distinct quotient points.** Count and extract the exact closed points,
   retaining nonreduced structure separately from the distinct-support count.
7. **Representative lift.** Lift at least one complete exact F-table from each
   quotient point, pass the independent matrix pentagon/rigidity checker, and
   bind every lift to its quotient coordinates.
8. **Exactly once.** Prove that every quotient point has one emitted parent and
   no two emitted parents share a quotient point. The geometric-quotient
   theorem supplies the orbit interpretation only after all of its
   characteristic, invertibility, closed-orbit, and convention prerequisites
   are checked.
9. **Finite relabelling quotient.** Enumerate all unit-fixing automorphisms of
   the complete fusion tensor, replay every action on quotient points, and
   emit one deterministic representative per resulting orbit.

The source constructor and its persistence boundary now close item 1 locally
for the strict-unit presentation. The proposal artifact embeds every
coordinate and every retained sparse polynomial, rather than only counts or
an engine-dependent ideal digest. On the Rep(A4) control it contains:

- 123 F coordinates, 123 uniquely determined associator-inverse coordinates,
  and three rigidity-bubble inverse coordinates;
- 1,250 pentagon, 208 two-sided inverse, and three rigidity equations;
- all 19 nonzero fusion-space `GL` factors, partitioned into 12 strict-unit
  variable factors and seven unit-adjacent identity factors; and
- all 48 associator blocks with both complete path bases.

A fresh Julia/Singular path regenerates the canonical artifact bytes from the
embedded canonical based ring. A separate pure-Python implementation, which
does not call Julia, Singular, or a Gröbner engine, independently reconstructs
the coordinate set, every contraction and localization polynomial, and every
factor/path descriptor. Relabelling, monomial-order, missing-coordinate,
missing-equation, coefficient, factor, theorem-overclaim, quotient-overclaim,
duplicate-key, and noncanonical-byte controls fail closed.

This closes neither item 2 nor items 4--9. In particular, the artifact records
the cited full-gauge theorems but sets
`theorem_hypotheses_verified_by_this_artifact=false` and carries
`NO_STRICT_UNIT_FULL_G_THEOREM_BRIDGE_VERIFIED`. The existing normalization
primitive proves supplied positive convention bridges; it is not yet a proof
that the complete strict-unit source scheme and full theorem convention have
the same geometric quotient. No theorem binding may become terminal until
that bridge and every other hypothesis are mechanically verified.

The persistent identity must be derived from a versioned exact quotient
presentation, not from a lexicographic minimum over an infinite raw gauge
orbit. Chosen separating generators, normalized component ideals, or another
proved quotient coordinate system become part of the declared
`equivalence@v2` ruleset and therefore require compatibility/re-key handling
when the ruleset changes.

## 5. Rep(A4) mini-trial

Rep(A4), with `N^{3,3}_3 = 2`, remains the first nonabelian-gauge control.
There is an important correction to the earlier one-known-orbit framing:
this fusion ring has **two**, not one, monoidal categorifications over the
complex numbers.

Etingof--Gelaki--Ostrik classify fusion categories whose invertible objects
form a cyclic group of order `n` and which have one noninvertible object of
dimension `n`. Their Corollary 7.4 gives exactly two classes for `n=3`; the
construction is the `Z3` action on `V4` with the two invariant classes in
`H^3(V4,C*)`:
[Classification of fusion categories of dimension pq](https://arxiv.org/abs/math/0304194).
Evans--Gannon independently treat the same `Z3+2` near-group fusion rule and
record the two C-star categories:
[Near-group fusion categories and their doubles](https://arxiv.org/abs/1208.1500).

The current exact control layer now establishes:

- the complete exact braided F/R parent passes matrix pentagon and both matrix
  hexagons and realizes the trivial cohomology class, namely `Rep(A4)`;
- a second constructor retains the same explicit representation spaces and
  intertwiners but inserts a normalized, strictly `Z3`-invariant
  `U(1)`-valued 3-cocycle on `V4`. Its nontriviality is not inferred from a
  bounded cochain search: on the order-two subgroup generated by `(1,0)`,
  `omega(g,g,g)=-1`, while the formal factors of every normalized
  2-coboundary cancel at `(g,g,g)` and give `+1`. The cocycle equation,
  normalization, strict action invariance and this unrestricted obstruction
  are exhaustively replayed on the finite group;
- the resulting 123-entry exact F-table passes the independent matrix
  pentagon checker. It differs from the ordinary parent in 22 exact
  coordinates; changing its duality-bubble coordinate back to the ordinary
  value fails the pentagon checker;
- the ring hypotheses are reconstructed from `N`: the three invertibles form
  `Z3`, `3` is the unique noninvertible object, and
  `3 tensor 3 = 1 + 1p + 1pp + 2(3)`;
- the complete unit-fixing based-ring automorphism group has two elements,
  identity and `1p <-> 1pp`, and both fix the unique object `3`;
- both parents carry an exactly checked positive-dimension spherical pivotal
  structure. The reconstructed indicator of `3` is `+1` for `Rep(A4)` and
  `-1` for the nontrivial-cocycle parent. This is a separating control in
  this theorem-exhaustive two-class case; it is not declared to be a complete
  invariant for arbitrary fusion rings;
- the complete fixed-`N` strict-unit fusion scheme is now rebuilt without a
  configured rank, multiplicity, equation, degree, term, runtime or memory
  truncation. Unaddressable matrix indices produce a typed capability
  residual before construction rather than a clipped scheme or mathematical
  rejection.
  On Rep(A4) it has 123 F coordinates, 123 uniquely determined
  associator-inverse coordinates and three rigidity-bubble inverses; all
  1,461 retained exact generators vanish at the independently constructed
  parent;
- a non-diagonal `GL(2)` change of basis remains valid;
- a full gauge multiplied by arbitrary scalar coboundaries produces the same
  parent, and the exact strict-unit bridge reconstructs a representative whose
  unit-adjacent matrices are identities; inconsistent unit gauges are rejected;
- the nontrivial fusion-ring automorphism `1p <-> 1pp`, followed by that
  `GL(2)` change, is replayed by the exact positive parent-witness checker;
- an independently pentagon-verified `Vec(Z2 x Z2)` 3-cocycle and an
  order-three ring automorphism distinguish the declared pullback direction
  from its inverse, which the involutive Rep(A4) automorphism cannot test;
- missing, singular, misdirected, and mutated witnesses fail closed.

The theorem plus these controls give a sound route to the **combined
gauge-and-relabelled quotient support** for this ring: the theorem supplies
the upper bound of two monoidal classes, while the trivial and nontrivial
cohomology constructions supply two exact classes. This corrects the earlier
plan to test only the known `Rep(A4)` orbit.

The repository now carries the versioned machine-readable proposal artifact
specified by this mini-trial:

1. it pins each theorem version and locator and binds the classification
   hypotheses to independently reconstructed ring facts;
2. it embeds both selector-free exact-root `spec@v3` representatives, their
   canonical content identities, positive spherical data and opposite
   canonical indicators;
3. it records the two cohomology-class identities and the complete finite
   ring-automorphism action;
4. its independent replayer reconstructs both parent lifts, distinctness and
   exactly-once accounting. Eleven one-fault controls cover an omitted class,
   duplicate class, identity misbinding, theorem-version or authority change, incomplete
   automorphism census, false indicator, false cohomology restriction,
   altered exact lift, false exactly-once count and a general-quotient
   overclaim;
5. its schema and fixed limitation statement mark it
   `PROPOSAL_ONLY_RULE_GATE_REQUIRED` and explicitly deny a general
   product-`GL` quotient or matrix-solver claim.

The artifact is
`prototype/fixtures/a4_neargroup_classification_certificate.json`; its
deterministic writer, structural validator and independent Julia replayer are
the adjacent `a4_neargroup_certificate*` programs. This bar is stronger than
gauge covariance and avoids replacing the second class by a synthetic gauge
family. It closes only the Rep(A4)-ring support mini-trial. Promotion into a
released rule still requires the scientific rule gate and cannot substitute
for the general D3.4 quotient.

## 6. Braided and refinement extension

The first implementation target is the fusion-parent quotient. The cited
literature states that braiding and pivotal data are algebraically acted upon
and that analogous invariant functions exist, and the arithmetic modular
formulation treats modular systems. autoTQFT nevertheless covers braided,
premodular, symmetric, and non-unitary children more broadly. Before
`equivalence@v2` is released, the project must therefore supply its own exact
extension proof or a source whose hypotheses match the full released child
profiles.

Operationally, child enumeration should first bind a certified fusion-parent
quotient point. It may then quotient child data by that parent's exact
stabilizer. Quotienting children by every automorphism of the bare fusion ring
would over-identify them; the existing parent-stabilizer controls remain
applicable.

## 7. Implementation order

1. Keep the supplied positive matrix parent-witness checker as an auxiliary
   replayer, explicitly outside terminal deduplication.
2. Treat the common-source artifact as locally closed mechanism evidence, not
   quotient evidence. Prove the complete strict-unit-to-full-`G` scheme and
   quotient bridge, including all hypotheses of the pinned theorem bindings.
3. Submit the landed Rep(A4)-specific proposal certificate to the scientific
   rule gate while running exact feasibility pilots from the common artifact
   on the three general
   algebraic presentations in Section 3. Operational stops remain nonterminal
   and are recorded separately from proof obligations, runtime and memory
   telemetry; no pilot budget narrows the source scheme or supports a general
   quotient-exhaustion claim.
4. Select or hybridize only after one presentation can support quotient
   exhaustion, exact lifts, negative orbit decisions, and independent replay.
5. After rule-gate review of the closed Rep(A4) support mini-trial, freeze only
   the ring-specific rule it proves; do not freeze the general
   `equivalence@v2` contract until its general quotient obligations are met.
6. Extend the theorem-backed quotient to braided/refinement children.
7. Start the general matrix F/R solver only after the quotient certificate can
   consume its complete solution locus.

No presentation becomes terminal merely because it is faster: the terminal
object is the complete geometric quotient or a mechanically proved equivalent
presentation.
