# Symmetry-native structured proposals and realization seeds

**Status:** architecture draft with a proposal-only exact `A1` S0 vertical
slice. The two-coordinate/non-replacement boundary is fixed by the project
lead; the first released family manifest, complete `A1` `F/R`, and the generic
quantum-group constructor remain open rule-evolution decisions.

**Scope:** Track-T production proposals, their exact admission path, and the
typed realization seeds that they may supply to Track R. This document does not
turn the external Kac database into a producer.

## 1. Two required discovery coordinate systems

The project must build both of the following as complete production lanes:

| lane | primary coordinates | scientific strength | unavoidable limitation |
|---|---|---|---|
| category-coordinate | categorical rank, fusion multiplicity, then every admissible structure constant | replayable, unbiased completeness over a declared finite categorical window | reaches large-rank structured families only after traversing the intervening combinatorial space |
| symmetry-coordinate | root datum, level, global form, extension/condensation/coset data, and other construction parameters | reaches high-rank, physically interpretable families directly and retains a construction lineage | complete only inside the named family and parameter manifest; cannot prove that no other categories exist |

These are two different ways of organizing the scientific landscape, not a
primary lane plus an optimization or fallback. Both are required Track-T
deliverables, both get an independent first quantifier and coverage
certificate, and neither may silently inherit the other's completeness claim.
They meet only at exact category equivalence.

The symmetry-coordinate lane cannot replace category-coordinate L0: without
L0 the catalogue loses its finite-window global completeness claim. L0 cannot
replace the symmetry-coordinate lane as a discovery strategy: ordering solely
by categorical rank and maximum fusion multiplicity biases the frontier toward
small abstract tables rather than toward families with a known algebraic or
physical mechanism.

The pinned Kac validation capture illustrates the difference without supplying
production input. Its finite 168-point single-factor WZW manifest already
contains `SU(9)_8` with 12,870 primaries. Within the much smaller source-depth
window for which fusion was requested, `(E8)_5` has 15 primaries and printed
fusion multiplicity as large as 8. These are external-validation observations,
not internal construction certificates, but they falsify any intuition that
low categorical rank or `max N <= 2` is a representative route through the
symmetry-organized landscape.

## 2. Three meanings of “symmetry”

A safe implementation keeps three notions separate:

1. **Construction symmetry:** a finite or Lie group, affine Lie algebra,
   root datum, quantum group, current algebra, or related representation
   category used to define topological data.
2. **Categorical/topological symmetry:** invertible objects, simple-current
   actions, braided autoequivalences, categorical group actions, defects, or
   MPO symmetries of a tensor-network presentation.
3. **Microscopic physical symmetry:** on-site, spatial, antiunitary, subsystem,
   or higher-form symmetries of a specific lattice Hamiltonian, including their
   projective/fractionalization and anomaly data.

An affine `G_k` label establishes construction symmetry. It does not by itself
establish a microscopic `G` symmetry, a symmetry-enriched topological order, or
an anomaly-free on-site action in a proposed lattice model. Every bridge
between these meanings is an explicit, graded edge rather than an implicit
inheritance rule.

## 3. Production topology

The production and validation paths are:

```text
versioned internal family manifest
  -> exact construction producer
  -> partial or full typed category candidate
  -> independent exact checker/classifier
  -> typed exact origin gate
  -> exact equivalence and product-spine merge
                    |
                    +-> optional construction-lineage / realization-seed pair
                        -> Track-R proposal and adjudication

pinned Kac source capture
  -> separately linked validation-derived reconstruction
  -> post-freeze one-by-one comparison only
```

The internal producer contains no external record ID, bytes, ordering, answer,
or source-dependent scheduling decision. It must run with every external-source
environment variable unset and produce the same internal artifacts. Kac is a
useful development answer key and later validation source; it is never the
implementation of this lane and never a source of product candidates.

The symmetry-coordinate lane is a fourth producer at the common typed intake,
alongside category-coordinate L0, external validation adapters, and
hand-authored candidates. Unlike an external adapter, it is a production
producer. Unlike L0, its exhaustion claim is family-relative.

## 4. Exact theory contract

Each symmetry-coordinate proposal binds:

- a versioned family definition and finite parameter manifest;
- complete algebraic parameters, including global form and discrete data when
  they affect the category;
- a canonical enumeration of simple objects;
- exact coefficient-field and root-of-unity conventions;
- the construction algorithm and its version;
- the exact data actually present (`N`, `S/T`, `F/R`, and refinements);
- a construction certificate or theorem binding;
- a declared completeness scope;
- a deterministic content digest independent of execution order; and
- zero claims inferred from a missing constructor result.

The admission grades remain deliberately distinct:

| state | established proposition | product consequence |
|---|---|---|
| `FAMILY_PARAMETER_COVER_REPLAYED` | every parameter point in the declared family manifest was accounted for | family-relative coverage only |
| `EXACT_N_ST_PRESENT` | the supplied fusion and modular data passed their exact layer checks | partial candidate; not a fully presented category |
| `CONSTRUCTION_PRESENTATION_BOUND` | a named mathematical construction was bound to the parameters, but complete project-native `F/R` data were not replayed | presentation/annex evidence; no full-category admission |
| `FULL_CATEGORY_REPLAYED` | every required `F/R` coefficient and refinement in the declared profile was represented and independently checked, with the exact quotient closed | eligible for the ordinary product-spine merge |

Eligibility is still fail-closed at the merge. A symmetry origin binds exact
canonical identities for the family manifest, family member, and construction
replay, and a released construction validator must reconstruct the same
canonical based-ring identity as the spine. The product writer supplies one
frozen category-coordinate L0 window. An in-window symmetry object must also
bind a matching authorized L0 accepted leaf; an outside-window object records
the exact rank and maximum fusion multiplicity and inherits no L0-completeness
claim. The origin cannot choose a smaller window, and assertion fields inside
either replay do not self-authorize.

The current project contract is not weakened: exact `N/S/T` or a family name
does not substitute for complete `F/R` data. A future compact or lazy
algorithmic representation may be admitted only through a separate
rule-evolution decision proving that it is lossless, total over every required
coefficient, independently replayable, and semantically equivalent to full
materialization. It may not be introduced merely to save time or memory.

No family-relative cover certificate supports a negative statement outside
that family. Failure at one parameter point is `UNRESOLVED`, `UNSUPPORTED`, or
an operational state unless an exact local inconsistency certificate exists.

## 5. WZW/quantum-group constructor stack

The first construction stack should separate what is already algorithmically
well-defined from the genuinely hard categorical layer.

### S0 — simple affine WZW object data

For a simple root datum and admissible level:

1. enumerate integrable highest weights exactly;
2. compute fusion coefficients by an exact representation-theoretic route such
   as Kac--Walton;
3. compute conformal weights, a WZW chiral-central-charge lift, topological
   twists, and the anomaly phase exactly;
4. compute Kac--Peterson `S` as an exact cyclotomic Weyl sum;
5. check modular identities and exact Verlinde reconstruction; and
6. bind all object labels and conventions canonically.

Kac's program computes fusion through Kac--Peterson plus Verlinde. Using
Kac--Walton for the internal primary fusion route gives a useful
implementation-level cross-check rather than duplicating the same numerical
route. The common underlying mathematics is still recorded; agreement is not
described as fully independent theory.

S0 produces exact partial candidates and high-rank characterization data. It
does not yet produce a full category entry.

The current proposal pilot implements the simply connected, positive-chiral
`A1` construction at the explicit level set `{1,2,3,4}`. This is a structural
test window, not a permanent level boundary. It uses labels `0,...,k`, the
closed exact `A1` fusion rule, and `Q(zeta_(8(k+2)))` in a dense reduced power
basis. The field is deliberately large enough to contain the exact anomaly
phase `exp(2 pi i c/8)`, not merely `S` and the topological twists.

The Python producer exactly replays the based-ring axioms, fusion dimensions,
symmetry and square of unnormalized `S`, fusion diagonalization, balancing,
the modular `ST` identity, both Gauss sums, and compatibility of
`c=3k/(k+2)` with the anomaly phase. A separate Julia/Nemo implementation
reconstructs the declared standard primitive root as an exact `QQBar` value,
repeats those identities, and proves that the phase selects the positive total
quantum dimension in the standard embedding. Fresh-process controls produce
byte-identical artifacts with all external-source environment variables absent
or poisoned. Expanding the finite level manifest preserves the intrinsic data
of every old coordinate, while coverage-lineage identities correctly change
with the manifest.

This slice has grade `EXACT_N_ST_PRESENT`. Its manifest and candidate both
declare `F`, `R`, categorical refinements, and microscopic realization absent;
the proposal origin adapter honestly returns the partial grade and is rejected
by the product-origin boundary. The implementation is in
`prototype/symmetry_a1_s0.py`, its manifest is
`prototype/campaigns/symmetry_a1_s0_pilot_v1.json`, and the independent replay
is `prototype/jl/symmetry_a1_s0_replay.jl`.

One scaling obligation is already visible. The shared proposal based-ring
identity currently minimizes over every unit- and duality-compatible
relabeling. That exact generic algorithm is tractable for the small pilot but
grows factorially for an all-self-dual `A1` label set. Before using S0 as a
high-level producer, replace that implementation with a lossless canonical
labeling algorithm or certificate that reproduces the same canonical tensor.
Do not hide the problem behind a permanent level cutoff or a
presentation-dependent identity.

### S1 — complete `F/R` construction

The full lane needs the semisimplified root-of-unity quantum-group category,
not a generic high-rank Groebner solve:

- exact intertwiner bases for every multiplicity space;
- root-of-unity truncation and negligible-morphism quotient;
- recoupling/quantum `6j` data in a declared gauge;
- the ribbon or universal-`R` structure in the same conventions;
- exact basis-change laws for multiplicity;
- complete pentagon, hexagon, rigidity, refinement, and compatible-unitarity
  replay; and
- exact merging under the ordinary joint equivalence convention.

`A1` is the correct pilot because exact `q`-`6j` and `R` formulae exercise the
entire route while remaining multiplicity-free. Higher Lie types are not a
mechanical parameter substitution: multiplicity spaces, basis conventions,
root-of-unity semisimplification, and coefficient fields are first-class
design problems.

### S2 — closure operations

After the simple-factor constructor is trusted, add independently certified:

- Deligne products and reverse/conjugate categories;
- simple-current extensions and quotients;
- condensations, equivariantizations, de-equivariantizations, and gaugings;
- conformal embeddings and selected cosets; and
- other proof-carrying families already named by the discovery architecture,
  including pointed, Tambara--Yamagami, near-group, and double constructions.

Simple-current and coset labels are not sufficient data. Locality/anomaly
conditions, fixed-point resolution, field identification, branching
multiplicity, and the resulting `F/R` basis all have to be represented and
checked. This is where structured operations may produce scientifically novel
objects rather than merely re-enumerating familiar WZW families.

## 6. The realization-seed advantage

The symmetry-coordinate producer may co-emit a **realization seed** because its
construction lineage can constrain microscopic proposals. This is a genuine
advantage over an anonymous fusion table, but the seed is not realization
evidence.

A realization seed records:

- the exact target theory or construction candidate;
- which notion of symmetry is used at each step;
- a microscopic Hilbert space, geometry, and declared physical symmetries;
- local Hamiltonian terms or a parameterized construction template;
- the controlled limit or effective-theory derivation, with a grade per hop;
- locality, anomaly, and Lieb--Schultz--Mattis-type consistency checks where
  applicable;
- the predicted phase region and quantized fingerprints;
- explicit falsifiers and known failure modes; and
- the missing steps between the proposal and a verified thermodynamic phase.

The seed grades are:

| grade | meaning |
|---|---|
| `REALIZATION_SEED` | a typed, falsifiable microscopic proposal exists |
| `HAMILTONIAN_STRUCTURE_CHECKED` | locality, Hermiticity, and nominated symmetry relations were checked mechanically |
| `EXACT_FACTORY_CONSTRUCTED` | a theorem-backed factory produced exactly the object that the factory actually realizes |
| `REALIZATION_VERIFIED` | the Track-R adjudication bar was met; this is the only generic model-to-theory realization verdict |

The exact factories must state their target precisely:

- Levin--Wen/string-net applied to a compatible unitary spherical fusion
  category `C` realizes `Z(C)`, generally the doubled, Witt-trivial phase; it
  does not realize an arbitrary chiral WZW category `C` itself. A non-unitary
  algebraic input does not automatically define a Hermitian physical model.
- Walker--Wang produces a theorem-backed higher-dimensional Hermitian bulk
  scaffold from compatible unitary braided/ribbon `F/R` data. A boundary
  Hamiltonian and its phase still require the separately graded
  boundary-identification step. Non-unitary catalogue entries remain
  theory-only under the current realization scope.
- A nonzero chiral central charge rules out a strictly two-dimensional
  commuting-projector realization. Coupled-wire, parton, conformal-block/FCI,
  or chiral tensor-network constructions therefore remain proposal/EFT routes
  until their lattice phase is adjudicated.
- Even `c = 0` does not by itself prove Witt triviality or Levin--Wen
  reachability.

The symmetry-coordinate lane is especially useful for coupled-current and
parton templates: the representation content constrains allowed local channels
and gapping interactions, while the affine/Chern--Simons presentation supplies
a testable predicted topological fingerprint. Those constraints make proposals
traceable; they do not prove the gap, suppress gauge fluctuations, or establish
the thermodynamic phase.

Track T may preserve these seeds while Track R is frozen. They enter the
realization proposal queue only after the Track-T DONE gate, and no seed may
affect theory admission.

## 7. Completeness, identity, and novelty

The two first quantifiers remain separate:

- category-coordinate L0 earns **global finite-window completeness** over
  declared categorical rank and multiplicity coordinates;
- the symmetry-coordinate lane earns **family-parameter completeness** over a
  declared construction manifest, including parameter points far outside the
  L0 rank window.

Both feed the same exact equivalence resolver at the **categorical** layer. A
category reached by two Lie presentations, by a structured construction and
L0, or by two closure operations is one category spine with multiple
construction edges. Neither modular data nor a family label is an identity
certificate.

At least one typed exact origin is required for admission, but merging does not
discard other independently replayed discovery paths. Additional family
members and a matching L0 path remain content-bound construction or coverage
edges attached to the one category spine.

The category merge does not erase TQFT-presentation data. A WZW/Chern--Simons
construction also carries chiral-central-charge lift, global form, discrete
theta/spin structure, and anomaly information. Two presentations can share a
braided-category spine while differing by an invertible phase such as an `E8`
stacking or by another profile datum. They merge as full TQFT objects only
under the equivalence relation for that richer profile. Realization seeds
attach to the precise construction/TQFT-presentation edge and are not
automatically transferred across a category-only equivalence.

“Novel” has three independent questions:

1. Is there no equivalent object already in our product DB under exact R3?
2. Is there no equivalent object in the pinned external validation union after
   exact entity resolution?
3. Is there no known equivalent construction in the literature after a
   versioned novelty audit?

Only the first is an internal mathematical fact. External-database absence is
not a proof of novelty, and even all three checks do not replace expert review
of a publication claim. Basic WZW families are expected calibration and
coverage objects; the stronger discovery opportunity lies in systematically
composing extensions, condensations, gaugings, cosets, and realization
constraints while retaining exact lineage.

## 8. Release sequence and falsifiers

1. Review and freeze schemas for the family manifest, structured candidate,
   construction certificate, typed origin, and realization seed. The
   proposal-only S0 schema and external-source firewall now supply local
   evidence; no product rule has been released.
2. Complete the `A1` pilot over a versioned finite level manifest. Exact S0
   `N/S/theta` and anomaly data exist for levels 1--4. Next produce exact
   `q`-`6j` `F/R`, replay every pentagon and hexagon independently, register
   only that complete S1 validator, and merge through the normal spine.
   Generate only correctly scoped LW/WW and coupled-wire seed records.
3. Generalize exact `N/S/T` to all simple root data and replay a frozen internal
   manifest. Only after production artifacts are frozen, compare one by one
   with the pinned Kac source/derived artifacts. Include high-multiplicity
   controls such as `(E8)_5`; a disagreement first indicts our implementation.
4. Extend full `F/R` construction to higher-rank Lie types, first through
   multiplicity-free controls and then through the released multiplicity
   contract and `equivalence@v2`.
5. Add closure operations one at a time, each with positive controls,
   deliberately invalid controls, exact construction/replay certificates, and
   cross-path equivalence tests.
6. At the clean-room restart, run L0 and every released symmetry manifest
   independently, merge only by exact equivalence, then perform external
   validation. Structured scheduling must remain independent of external rows.

Release is blocked if any of the following occurs:

- an external ID, byte string, or source ordering appears in a production
  artifact;
- exact `N/S/T` is promoted to a complete category without complete `F/R`;
- an algorithmic presentation cannot enumerate every required coefficient;
- a family-relative cover is reported as global categorical completeness;
- a symmetry origin selects its own L0 window or replay assertion fields are
  treated as authority without the released validator;
- an affine/categorical symmetry is silently called a microscopic symmetry;
- an LW doubled realization is attributed to its undoubled chiral input;
- a realization seed upgrades theory evidence or is reported as a realized
  phase; or
- a missing constructor result becomes a negative scientific claim.

## 9. Open rule-evolution questions

The following must close before implementation is called production-ready:

1. scientific review and release disposition for the proposal `A1` S0
   manifest and `Q(zeta_(8(k+2)))` coefficient convention, followed by a
   versioned expansion policy that never treats levels 1--4 as permanent;
2. whether a future total algorithmic `F/R` presentation may be a canonical
   product representation, or whether every release must also materialize the
   full table (the current default is full replay/materialization);
3. the generic quantum-group intertwiner and multiplicity-basis convention;
4. the first closure operation after simple factors;
5. which symmetry-to-lattice templates are admitted as typed seed generators;
6. the independent replay and eventual Lean certificate boundary for each
   construction theorem beyond the current Python/Julia S0 controls; and
7. a lossless scalable based-ring canonical-labeling implementation that
   reproduces the exact proposal identity without factorial enumeration.
