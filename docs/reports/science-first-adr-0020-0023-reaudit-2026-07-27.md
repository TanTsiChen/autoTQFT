# Science-first re-audit: ADR 0020 through ADR 0023

**Date:** 2026-07-27
**Status:** current audit pass complete; implementation-status and
persistence-boundary defects corrected, assurance and rollout gates remain
open
**Authority:** this report grants no database write, product activation,
migration disposition, remint, campaign harvest, or completeness claim

## 1. Supreme criterion

Every project decision is subordinate to:

```text
scientific correctness, accuracy, completeness, and rigor
    >> runtime, memory use, throughput, and implementation convenience.
```

An accepted ADR is not exempt from review. This audit treats ADR 0020 through
ADR 0023 as falsifiable scientific and protocol claims and asks, separately:

1. Is the mathematical object or proposition well defined?
2. Are all theorem hypotheses and quantifiers explicit?
3. Can any finite degree, height, rank, multiplicity, time, memory, platform,
   route, or representation limit silently narrow the scientific claim?
4. Are soundness, existence, enumeration completeness, equivalence
   completeness, and database coverage kept distinct?
5. Does an untrusted producer remain unable to change a terminal exact
   verdict?
6. Do failures of implementation capability remain `UNRESOLVED` instead of
   becoming false mathematical negatives or invalid-input claims?
7. Is the current implementation authority no stronger than its replayed
   evidence?

“Efficient but incomplete” is not an optimization under this criterion.
Performance work is admissible only when exact semantics and independently
replayed evidence remain unchanged.

## 2. Current disposition

| Decision | Scientific-design assessment | Current implementation authority | Re-audit disposition |
|---|---|---|---|
| [ADR 0020](../decisions/0020-exact-algebraic-root-identity.md) | A primitive positive-leading irreducible minimal polynomial plus an exact public real/imaginary root order identifies one algebraic number without a finite-resolution boundary. Duplicate-key rejection makes the byte input unambiguous | Exact v3 production and compatibility readers have strong local evidence. Migration and coordinated identity remint remain open | **Design passes. Rollout remains gated.** Native-integer and catch-all-exception misclassifications were found and corrected during this re-audit |
| [ADR 0021](../decisions/0021-nonradical-child-chart-point-count.md) | In characteristic zero, trace-pairing rank gives the geometric-point count of a finite commutative quotient, while `vdim` retains scheme length. The direct equality path is also a theorem and does not assume radicality | Exact emitter/replayer paths and mutation controls exist. A separate Python/SymPy multiplication-matrix differential now agrees on six radical/nonradical controls. Artifacts minted under the old semantics remain ineligible until the strict campaign reruns | **Design and local theorem implementation pass. Old artifacts remain blocked pending rerun.** |
| [ADR 0022](../decisions/0022-exact-categorical-refinement-child-contract.md) | Parent/child separation, complete pivotal and double-braiding blocks, induced-pivotal lineage, child-specific compatible unitarity, full character systems, and parent-stabilizer equivalence are the correct non-shortcut boundaries | The convention-locked induced-pivotal primitive, exact scalar stabilizer forgetful inclusion/action-equivariance/orbit descent, and positive-dimension unitary-ribbon theorem application pass. A proposal-only scalar bundle now persists exact parent, child, lineage, and completeness identities and freshly regenerates every mathematical claim. Compatible-metric existence, direct atomic child witnesses, multiplicity `equivalence@v2`, profile release, and product wiring remain absent | **Accepted design only; product activation remains RED.** The parent-only campaign firewall is mandatory |
| [ADR 0023](../decisions/0023-collision-safe-canonical-scientific-identity.md) | Full exact envelopes, a canonical saturated gauge-character lattice, exact reference closure, object/record separation, and manifest-scoped migration prevent probabilistic or presentation-dependent equality from acquiring authority | Canonical bytes and the gauge lattice have independent Python/Julia controls. Exact R-parent, event-v3, and nineteen-entry registry controls pass locally; four profiles now bind scalar pivotal/balanced children, lineage, and completeness. Normalized OR/PV/MB/RL/RC/SR proposal controls close edge endpoints, multi-origin assembly, typed conflicts, and immutable supersession. The proposal all-root mechanism closes complete logical-root snapshot, exactly-once file classification, format-aware exact item scan, scanner replay, and item-accounting semantics locally. Registry/profile release, product persistence, a real-root released manifest, dispositions, and independent remint remain open | **Accepted design only; product activation remains RED.** Legacy identities and the current KB are unchanged |

The distinction between “design passes” and “product activation passes” is
substantive. ADR 0022 and ADR 0023 remain scientifically safe precisely
because their unimplemented obligations block authority rather than being
reinterpreted as optional optimizations.

## 3. ADR 0020

### 3.1 Correctness and exactness

For an algebraic number over `QQ`, the primitive positive-leading
irreducible integer minimal polynomial determines its finite conjugate set.
Exact lexicographic ordering by real part and then imaginary part is a total
order on that set, so the one-based index selects exactly one conjugate.
No numerical tolerance or library root-iteration order enters the identity.

The rational branch is also unique because the denominator is positive and
the pair is reduced. Repeated JSON members are rejected before
materialization, so parser first-wins/last-wins policy cannot choose the
scientific object.

### 3.2 Completeness and limit audit

- Legacy finite-decimal radii apply only to frozen v1/v2 compatibility
  inputs. They cannot enter a new product object.
- The v3 contract has no polynomial degree, coefficient height, or root
  separation cutoff.
- Platform qualification limits implementation support, not the mathematical
  object or catalogue scope.
- Migration from a legacy decimal selector proves equality only to the exact
  root selected by the frozen compatibility rule. It does not assert the
  intention of an external decimal source.

### 3.3 Corrected implementation defects

The Julia specification loader stored fusion multiplicities in native `Int`.
It previously classified a mathematically valid nonnegative multiplicity
outside that address range as `INPUT_INVALID`. That confused a machine
capability with the scientific input grammar.

The loader now raises a typed capability residual and the public verifier
returns `UNRESOLVED`. `prototype/jl/gate_test.jl` includes a rank-two
associative based-ring control

```text
x tensor x = 1 + n x,  n > typemax(Int),
```

and proves that the result is a capability boundary, not invalid input.
This correction changes no accepted mathematical semantics.

The same loader also caught every exception not already typed as a capability
residual and returned `INPUT_INVALID`. That was too strong: a missing file,
unexpected exact-backend exception, parser implementation failure, or resource
failure does not prove that the intended scientific object violates the input
grammar.

The byte and value validators now raise dedicated input-contract exception
types only after an explicit contract check. Known malformed JSON syntax and
duplicate members remain `INPUT_INVALID`; a native-addressability residual,
missing file, or unclassified implementation/backend exception is
`UNRESOLVED`. Cancellation and process-level memory exhaustion propagate to
the operational supervisor and cannot become verifier rows. Regression
controls inject the classifiable cases and cancellation. This is deliberately
asymmetric: an unknown failure may delay a verdict, but it cannot manufacture
a false scientific invalidation.

### 3.4 Remaining assurance and rollout gates

1. The item-accounted v1/v2-to-v3 migration and coordinated F/joint-FR remint
   remain mandatory.
2. Fresh-process replay currently exercises the same Julia exact-root core.
   A second algebra-system implementation or an independently checkable exact
   root-order certificate would reduce common-mode risk. This is an assurance
   question for the final genesis bar, not evidence that the exact encoding is
   mathematically ill posed.

## 4. ADR 0021

### 4.1 Correctness and theorem hypotheses

For a finite commutative algebra `A` over a characteristic-zero field `K`,
`K` is perfect. The radical of the trace pairing is the nilradical, and the
rank of the trace form equals the `K`-dimension of `A_red`. After base change
to an algebraic closure this is the number of geometric points, including all
residue-field embeddings and excluding nilpotent multiplicity.

The direct path is also rigorous. Each pairwise distinct terminally verified
exact assignment contributes at least one to scheme length. Therefore
`extracted == vdim` proves both exhaustion and absence of residual
multiplicity without presupposing radicality.

### 4.2 Completeness and limit audit

- `vdim`, `distinct_points`, and `extracted` remain separate fields.
- Positive-dimensional leaves, failed exact extraction, unavailable trace
  arithmetic, changed coefficient fields, and replay disagreement all remain
  `UNRESOLVED`.
- Atlas leaf counts are raw geometric points on a proved disjoint cover. Only
  the later exact equivalence quotient owns child-orbit counting.
- Conversion or addressability failures do not authorize a point count.
- The strict campaign rerun is a semantic migration, not optional
  performance work.

### 4.3 Independent assurance increment

The emitter adapter and witness replay both ultimately use the audited
`SparsePoly` trace-form routine, although replay reconstructs the quotient
from the serialized complete basis and does not trust the emitted count.
`prototype/trace_form_independent_test.py` now supplies the missing
implementation differential. It uses SymPy Groebner reduction, independently
enumerates standard monomials, constructs every multiplication matrix, and
computes `T[i,j] = Tr(M_i M_j)` directly.

Both the Julia production formula and the separate SymPy implementation now
run the same six mathematical controls:

- `QQ[x,y]/(x^2,y^2)`: length four, one geometric point;
- `QQ[x]/(x^2+1)`: two non-rational geometric embeddings;
- `QQ[x]/(x^2(x-1))`: length three, two points;
- `QQ[x]/((x^2-2)^2)`: length four, two conjugate points;
- a reduced three-point split quotient; and
- one nilpotent direction times three reduced points.

A positive-dimensional control is rejected rather than assigned a finite
count. The full Julia positive-completeness regression also passes after this
differential.

## 5. ADR 0022

### 5.1 Correct scientific boundaries

A primary-source recheck confirms the abstract theorem boundaries used by the
decision: Bartlett's Theorem 5.4 characterizes pivotal structures through the
canonical pivotal operators, while Galindo's Theorems 3.2 and 3.5 establish,
respectively, automatic unitarity of a braiding on a unitary fusion category
and uniqueness of the unitary ribbon structure. None of those theorems chooses
the repository's F/R, duality, dagger, or Drinfeld coordinate conventions.
ADR 0022 correctly leaves those coordinate laws, induced lineage, and exact
child identification as independent replay obligations.

The decision forbids every tempting but unsound shortcut:

- balancing never substitutes for parent pentagon/hexagon verification;
- traces, determinants, spectra, or sampled entries never substitute for a
  complete block identity;
- a producer-supplied pivotal operator or induced pivotal value has no
  authority;
- parent unitarizability never promotes every refinement child;
- failure of one metric or bounded search never proves non-unitarizability;
- tensor-character torsors never replace the exact parent-stabilizer quotient;
  and
- multiplicity-free `equivalence@v1` is never extrapolated to nonabelian
  multiplicity `equivalence@v2`.

No finite order, coefficient height, search count, elapsed time, memory
envelope, or selected-character subset appears in the mathematical child
definition. Operational failure leaves a resumable unresolved obligation.

### 5.2 Product authority remains correctly blocked

The first three scalar persistence mechanisms from the earlier audit are now
closed locally at proposal scope: exact child/lineage/completeness identities,
parent binding, and fresh identity-bound replay exist. They are not released
product profiles, and the fresh Julia replay uses the same exact mathematical
core. Current scientific product gaps are:

1. human review and release of the scalar child, lineage, completeness, and
   product-storage profiles, together with a decision on whether an additional
   independent mathematical implementation is required;
2. a typed atomic unitary-child/theorem artifact, complete parent-metric and
   child-compatible-unitarity existence semantics, and cross-path replay;
3. the multiplicity-bearing parent stabilizer and
   `equivalence@v2` child quotient/persistence;
4. historical diagnostic-field migration and clean-genesis remint; and
5. product integration that retains the parent when the child set is empty or
   unresolved and never upgrades a proposal identity by implication.

Until these close, the strict F/R campaign may emit only independently
verified fusion and braided parents. This is the scientifically correct
interpretation of the accepted ADR.

### 5.3 Convention and child-unitarity audit increment

The accepted Drinfeld profile now fixes the abstract formula and its repository
coordinates separately:

```text
u_X =
  (ev_X tensor id_X**) compose
  (c_X,X* tensor id_X**) compose
  (id_X tensor coev_X*),

u[a]
  = fusion_dimension[a]
    * fair_F[a,a*,a; a,unit,unit]
    * fair_R[a,a*; unit]
  = pivotal_indicator[a] * fair_R[a,a*; unit],

gamma_induced[a] = u[a] * theta[a].
```

This is derived from
[EGNO (8.30)](https://math.mit.edu/~etingof/egnobookfinal.pdf), the already
accepted source-row R gauge law, and the same Bartlett fair pairing basis used
by the pivotal checker. It is not
reverse-engineered from the legacy canonical-twist diagnostic. The
implementation retains the full diagrammatic factor and requires exact
agreement with the pivotal-indicator form.

The controls were chosen to distinguish convention errors, not merely to
increase example count:

- pointed `Z3` detects reversing the Drinfeld braiding/composition;
- semion detects omission of the self-dual pivotal indicator;
- Fibonacci checks the nontrivial fusion-dimension and fair-F factor rather
  than relying only on pointed `d=1` examples;
- a non-unit-modulus duality-vertex gauge proves that F, R, and induced
  pivotal coordinates move together and the final child is unchanged;
- both exact `Rep(Z2)` ribbon twists survive lineage replay; and
- symmetric multiplicity-bearing `Rep(A4)` checks the matrix-parent boundary.

The combined theorem-application predicate also closes the earlier
parent-versus-child semantic bug locally. It never copies a parent metric to
all children. Exact nonpositive ribbon dimension is a child-level
obstruction. Exact positive dimensions establish compatibility only after a
complete supplied parent Gram/F/R witness passes;
[Galindo Theorem 3.2, Proposition 3.4, and Theorem 3.5](https://arxiv.org/abs/1209.2022)
then identify that exact enumerated child as the unique unitary ribbon child.
A rejected metric remains `UNRESOLVED`.
`Rep(Z2)` mechanically produces the required positive-child `PROVED` and
negative-child `DISPROVED` separation.

The scalar stabilizer and lineage composition now also pass a separate exact
audit. The quotient layer reconstructs both complete parent stabilizers and
proves the joint F/R stabilizer is included in the F stabilizer by the
identical label maps. The verifier independently rechecks the complete
balanced Smith count, derives every `u` and `gamma`, rechecks the complete
pivotal Smith count, and verifies every action square. The orbit compositor
then recomputes both quotients and proves that each balanced orbit has one
well-defined induced pivotal-orbit target.

Pointed `Z3` exercises all six raw action squares before and after a
non-unit-modulus gauge. A pointed `V4` parent with trivial F and a
coordinate-distinguishing bicharacter has six fusion stabilizer actions but
only two braided stabilizer actions; its three balanced orbits descend to two
pivotal orbits. Thus the control tests a proper inclusion and legitimate
many-to-one forgetful behavior, not only the degenerate case where the two
stabilizers coincide. Missing raw children and altered inclusion or
orbit-lineage edges fail exact replay.

This audit also found a pre-existing partial-key admission risk in the scalar
quotient API. Certified F and joint F/R quotients now reconstruct the complete
coordinate universe from `N`, canonicalize caller key order, and reject every
missing, repeated, extra, or table-absent coordinate. An abstract
two-coordinate torus example remains a valid low-level signature test but can
no longer return a certified scientific parent quotient.

The audit found and corrected one misleading implementation docstring that
called the Gram checker a child predicate. It is now explicitly a parent
witness. No finite search, time, RAM, degree, order, or selected-child cap was
introduced. No external database enters either predicate. Both return only
in-memory evidence relative to supplied F/R; neither can mint a child, edge,
theorem certificate, or product record.

Therefore this increment strengthens ADR 0022 without weakening any of the
four accepted decisions. ADR 0020 and ADR 0021 semantics and rollout gates are
unchanged. At this increment the coordinates still had no persistent identity;
the following persistence increment supplies proposal-only full-envelope
identities without changing the ADR 0023 release or migration gates.

### 5.4 Cross-decision re-audit of the scalar-lineage increment

- **ADR 0020:** every F, R, twist, Drinfeld, and pivotal comparison remains
  exact `QQBar` equality. No decimal selector, finite root radius, degree cap,
  or coefficient-height cap enters the action or orbit proof.
- **ADR 0021:** raw-child completeness is proved by the complete Laurent
  character system and exact Smith index. Scheme length is not substituted
  for distinct children, and deleting one exact child is rejected.
- **ADR 0022:** every coordinate allowed by `N`, every raw child, every
  stabilizer action, and every orbit-lineage target participates. The
  strict-inclusion `V4` control prevents replacing the parent stabilizer by
  all of `Aut(N)`, while the partial-key mutations prevent narrowing the
  proposition through a caller-selected coordinate set.
- **ADR 0023:** in-memory array indices are explicitly diagnostic and never
  become child or edge identities. This lineage increment minted no product
  key, released profile, migration disposition, or current KB row. Its
  successor persistence step is audited separately below.

The increment therefore closes a local mathematical mechanism while leaving
every unmet authority and migration gate visible. It introduces no time,
memory, sample-count, order, or search limit.

### 5.5 Cross-decision re-audit of the scalar persistence increment

The new persistent scalar bundle was reviewed against all four accepted
decisions rather than only ADR 0022:

- **ADR 0020 — exactness and input identity:** only exact scalar `spec@v3`
  parents are admitted. Both full parent checkers run before refinement
  construction. Every F, R, pivotal, twist, and induced coordinate is a
  `QQBar` value serialized through the exact polynomial/root-index language.
  No floating selector, tolerance, recognition window, degree cap, or
  coefficient-height cap enters identity or replay.
- **ADR 0021 — distinct complete children:** pivotal and balancing systems are
  reconstructed in full and every proposed point is checked against every
  character row. Exact Smith invariants prove the number of distinct points;
  deletion and duplication fail. Direct pivotal enumeration must equal the
  complete induced-pivotal set. A mathematically complete empty set is
  representable and is not confused with failed enumeration.
- **ADR 0022 — parent/child and completeness boundaries:** the embedded parent
  independently passes pentagon and both hexagons. The builder recomputes the
  two parent stabilizers, their exact inclusion, every raw action square,
  both child quotients, and lineage-orbit descent. It persists balanced
  non-ribbon and pivotal nonspherical children rather than filtering them.
  Raw indices remain diagnostic. Rank-one empty F/R coordinate universes are
  valid, and no parent is rejected merely because an exact child set could be
  empty.
- **ADR 0023 — scientific identity and reference closure:** child identity
  binds the complete F or joint F/R parent envelope and the complete sorted
  child-coordinate orbit under every canonical parent-signature minimizer.
  No arbitrary tie map, selected representative, short digest, or address-only
  comparison is accepted. Lineage and completeness identities embed complete
  endpoint envelopes through the content-bound nineteen-profile proposal
  registry. Equal IDs are compared through full canonical bytes.

Pointed `Z3` has three raw children of each kind and two exact quotient
identities. Non-unit-modulus gauge and complete label rename/reorder preserve
all parent, child, lineage, and completeness identities. Conjugating the
braiding retains the F parent but changes the R parent and every balanced
child identity, proving parent binding. Removed children, changed coordinates,
lineage mutations, partition errors, registry drift, and full-envelope
mutations fail.

Fresh Julia replay regenerates the entire bundle from its embedded exact
parent and canonical-byte compares the result. Independent Python code
separately replays the strict schema, exact-root syntax, registry profiles,
full-reference closure, partitions, counts, and classifications. This is an
independent persistence implementation, not an independent derivation of the
Drinfeld theorem; the assurance distinction remains explicit for the future
human rule gate.

This re-audit found two places where that independent persistence statement
was initially too broad. The Python validator separately accepted a valid F
identity and a valid R identity without proving that the former was the exact
F-parent embedded by the latter, and it did not require the exact certified-
claim key set or mutually bind every Smith count, stabilizer order, action
graph, forgetful edge, and orbit-lineage edge. Fresh Julia regeneration would
still have rejected every changed bundle, but that is not an excuse for a
weaker independently advertised boundary. The validator now recomputes the
R-to-F parent identity, independently canonicalizes the parent-spec based
ring, enforces the exact claim set and Smith cardinalities, replays both finite
permutation groups, and checks the complete Drinfeld action and quotient-
lineage graphs against exact child coordinates. Reminted internally
consistent mutations prove that these are semantic checks rather than only
digest failures.

No time, memory, rank, child-count, root-order, or search budget was introduced
by the artifact. The implementation therefore passes the science-first audit
at proposal scope. Product authority remains RED because profile release,
multiplicity `equivalence@v2`, compatible-metric existence, atomic
unitary-child evidence, migration, and clean remint remain open.

## 6. ADR 0023

### 6.1 Correctness and completeness

- The digest is only a portable address. Exact envelope bytes decide
  idempotence, and equal-address/different-envelope cases quarantine.
- The based-ring key minimizes the complete tensor over every compatible
  relabeling; sparse-row sorting alone is insufficient.
- On a fixed nonzero support, the saturated integer left kernel of the scalar
  gauge-exponent matrix is the complete character lattice of the quotient
  torus. Its unique released row-Hermite basis is complete, not a sparse
  approximation.
- The support pattern separates zero strata. Exhaustive canonical-ring
  automorphism minimization removes ambiguity among minimizing based-ring
  maps.
- The scalar-torus theorem is explicitly confined to
  `equivalence@v1`; general linear multiplicity gauge requires its own
  `equivalence@v2` quotient.
- Factorial reference canonicalization defines exact semantics but is not a
  rank cutoff. A future scalable implementation must reproduce that same
  minimum on exact differential tests.

### 6.2 Closed local increments

1. Python/SymPy and Julia/Nemo independently compute and validate the
   canonical saturated gauge-character lattice. They check annihilation,
   rational nullity, saturation, row-Hermite form, arbitrary exact gauge
   invariance, non-orbit separation, relabeling, and intermediate
   unimodular-basis mutation.
2. The successor lattice path is isolated, so every legacy BR/F/R/NOCAT
   fixture identity remains unchanged before migration.
3. An R spine now embeds its full expected F-parent envelope. The validator
   recomputes that envelope from the R identity and rejects a wrong but
   genuinely present F record.
4. Evidence event v3 embeds the complete subject identity, resolves and
   byte-compares it, loads the cited bytes, verifies SHA-256, runs the
   registered replay profile, and repeats those checks in the log consumer.
   Sequence position stays outside event identity and duplicate occurrences
   are rejected.
5. A proposal-only identity-domain registry now binds the exact canonical
   bytes of nineteen successor surfaces: BR, NOCAT/F/R SP, event v3, five
   immutable edge kinds, SR, MRS/MSR/MUI/MUM migration identities, pivotal
   and balanced children, balanced-to-pivotal lineage, and scalar refinement
   completeness.
   Python and Julia independently validate the
   same registry digest and exact entries; reject duplicate JSON keys,
   noncanonical bytes, unordered or duplicate profiles, reused domains,
   unregistered caller choices, runtime mutation, and proposal-as-released
   use; and preserve every existing BR/F/R/event-v3 fixture address.
   Scientific mint/validate calls recheck the content binding rather than
   trusting a mutable object loaded once. The path is repo-relative and the
   digest binds file content, not a machine location.
6. A genesis-ready migration plan must now resolve each embedded target
   envelope byte-for-byte in a closed target set. Missing or different
   targets fail, and a historical event may not enter genesis through the
   compatibility-only v2 event profile: it must target event v3 with an exact
   subject envelope. The local target set is only a mechanism control; it is
   not the still-missing released all-root manifest or a real disposition.
7. The normalized-record proposal now separates immutable OR/PV/MB/RL/RC
   edges from the SP mathematical identity and assembles their exact
   canonically ordered references in immutable SR revisions. Every endpoint
   resolves against complete envelope bytes; every edge artifact is loaded,
   hashed, and replayed as the exact assertion; unknown evidence, endpoint,
   source-domain, and edge profiles fail closed. Category and symmetry origins
   coexist, and an in-window symmetry revision requires the separate exact
   category edge promised by its L0 cross-check. Membership and realization
   correspondence carry mandatory same-layer exclusivity semantics, while
   profile validators can state further exact exclusive keys. Conflicting
   independently valid values raise `ScientificRecordConflict`; adding
   compatible evidence creates a new SR revision with exact `supersedes`
   references. The closed revision graph is acyclic and exposes one active
   head per spine. Presentation-local fields stay in scoped edge context and
   cannot enter the assembled record.
8. The all-root proposal mechanism content-binds eleven required genesis
   surface classes, logical-root declarations, complete directory snapshots,
   exactly-once classifications for every regular file, registered
   content-bound root-scanner and format-validator profiles, format-aware
   complete semantic scans, all MUI item envelopes, and complete
   MRS scan envelopes in one MUM manifest. Runtime validation recomputes every
   snapshot and scanner output; released validation cannot omit that replay.
   Scanner-time mutation, extra or omitted files, unknown formats/surfaces,
   missing required surfaces, changed replay, and incomplete item accounting
   fail closed. Physical paths remain resolver-local. Byte-identical distinct
   logical roots are retained as different provenance occurrences rather than
   content-deduplicated; only two logical IDs resolving to the same physical
   directory are rejected as aliases. The aggregate item hash is an integrity
   summary, not a substitute for the embedded exact item and scan envelopes.

### 6.3 Still-open correctness gates

- the locally replayed identity-domain registry is explicitly
  `proposal-only`; no human-reviewed release manifest yet fixes and activates
  its exact bytes or the edge-profile validator sets as product profiles;
- normalized membership and realization-correspondence references now close
  locally, but real migration still lacks a released manifest-bound target set
  and item-specific dispositions across every authoritative root;
- the normalized multi-origin record implementation remains proposal-only and
  is not yet the product persistence/snapshot writer; independent
  cross-language remint of its new OR/PV/MB/RL/RC/SR envelopes also remains
  required;
- the all-root mechanism has only synthetic roots and proposal surface/format
  profiles; it has not scanned or published a released manifest over every
  real authoritative canon and reference root; and
- no item-specific scientific disposition or independent full remint exists.

These remain blockers. They are not downgraded because the local primitive
tests pass.

### 6.4 Science-first audit of the accepted record decision

The newly accepted D5 decision was re-audited before and after implementation
against the same four priorities as ADR 0020--0023:

- **Correctness:** SP equality remains purely mathematical; record evolution
  cannot re-key an object, and equal-address/different-envelope collisions
  remain distinct from incompatible valid scientific claims.
- **Accuracy:** no detached ID or digest establishes an endpoint or an edge
  claim. Complete envelopes are recomputed and byte-compared, and evidence
  replay must return the exact assertion rather than a generic success flag.
- **Completeness:** all five mutable-looking relationship classes are modeled
  as immutable typed edges, both discovery coordinates can coexist, every
  reference set is losslessly canonicalized after validation, and conflicts
  block the active snapshot instead of selecting a first or last writer.
- **Rigor:** all validator registries default to empty; unknown profiles,
  missing roots, changed bytes, wrong exact targets, suppressed mandatory
  exclusivity, open supersession history, cycles, and multiple active record
  heads fail closed under explicit tests.

No part of this decision uses RAM, runtime, corpus frequency, ingestion order,
or implementation convenience to weaken a mathematical or evidentiary
obligation. The normative decision therefore passes the science-first audit,
and the local mechanism now passes its proposal controls. Product status stays
RED until released validators/registry, independent remint, product writer,
real dispositions, and a replayed released real-root manifest exist.

### 6.5 Science-first audit of the all-root migration mechanism

The accepted ADR 0023 D8 migration obligation was audited again at the point
where its local mechanism became executable:

- **Correctness:** a digest never establishes a scientific assertion. Every
  semantic item retains its exact source claim, registered format validation
  must reproduce the complete exact item list, and manifest consumers compare
  full scan identities after replay. The aggregate item digest is only a
  redundant integrity check.
- **Accuracy:** the manifest stores logical root IDs and portable relative
  paths, not machine locations. It binds complete tree snapshots and per-file
  classifications, hashes the exact bytes supplied to validators, and rejects
  a root that changes before or during scanning.
- **Completeness:** every regular file is classified exactly once; every
  registered required surface must occur; every embedded item must be
  accounted exactly once downstream. The first implementation incorrectly
  rejected different logical roots with equal snapshots. That would have
  erased legitimate source provenance, so the rule was removed: distinct
  roots remain distinct occurrences through their `root_id`.
- **Rigor:** unregistered scanners, formats, surfaces, caller-supplied format
  implementations absent from the content-bound registry, missing roots, physical
  aliases, unsafe delimiter-bearing paths, stale snapshots, changed scanner
  results, omitted/extra items, and proposal-as-released consumption all fail
  under targeted controls. A released validation additionally requires root
  resolution and full scanner replay.

No rank, time, memory, item-count, or file-count budget appears in this
mechanism. Its local controls therefore pass the science-first audit. This
does not certify that the proposed eleven-surface registry is complete for the
real product: that claim is made only after the real authoritative roots and
released format validators are reviewed and the released manifest replays.

### 6.6 Science-first audit of the multiplicity common-source increment

The next D3.4 implementation increment was audited under the same accepted
principles before it was allowed into the boundary registry:

- **Correctness:** the persistent proposal embeds the complete canonical
  strict-unit coordinate set, every retained exact pentagon/inverse/rigidity
  polynomial, and every product-`GL` factor and associator path basis. It does
  not replace the source scheme by traces, sampled invariants, a sparse subset,
  or an observed orbit list.
- **Accuracy:** the initial theorem records incorrectly named nonexistent v2
  arXiv versions. Primary-source review corrected them to
  `1305.2229v1`, `1509.03275v1`, and ENO v11 Theorem 2.28 before the fixture
  was reminted. The artifact fixes those source versions and locators, but
  explicitly sets theorem-hypothesis verification to false.
- **Completeness:** fresh Julia regeneration and an independent pure-Python
  construction agree on every coordinate, polynomial, factor, and path
  descriptor. For Rep(A4) this means 249 coordinates, 1,461 equations,
  19 full-group factors, and 48 complete action blocks. These are exact
  fixture identities, not permanent bounds. Missing rows, changed
  coefficients, factor deletion or reordering, and authority overclaims fail.
- **Rigor:** the artifact states that no quotient, solver, negative orbit
  decision, quotient point count, child extension, or product authority has
  been established. It now names the strict-unit-to-full-`G` theorem bridge
  as an explicit missing obligation. A host-index overflow was also changed
  from a generic argument rejection to a typed capability residual; the input
  remains mathematically unresolved and is never clipped or disproved.

No rank, multiplicity, equation, degree, term, time, memory, or pilot budget
enters the source proposition. Sparse serialization is lossless and embeds
the full system; it is not a time-for-space approximation. This increment
therefore passes the science-first audit at proposal scope while leaving
general `equivalence@v2` and every product gate RED.

## 7. Cross-decision conclusion

The four accepted decisions are compatible with the science-first principle
at the level of their amended normative semantics. None authorizes a
performance budget, empirical threshold, finite compatibility window, or
implementation platform to narrow a mathematical result.

The implementation is not yet uniformly at that bar. This re-audit found and
corrected two verifier status-semantic defects, a further capability-boundary
defect in the new D3.4 constructor, two independently advertised
scalar-persistence closure gaps, and two incorrect literature-version pins.
It closed the ADR 0021 common-mode trace assurance gap with an independent
implementation and records one open assurance decision for ADR 0020. Most
importantly, it preserves the RED product gates of ADR 0022 and ADR 0023.

The desired ADR 0020 second-implementation assurance bar remains an explicit
scientific-lead decision; current work may continue, but genesis cannot
silently resolve that question by omission.

## 8. Mechanical closure of this audit pass

The rule-evolution dossier, roadmap, boundary registry, checkpoint, handover,
installation guide, prototype map, decision index, constitution, continuity
guide, and ADR 0023 implementation-status paragraph now carry the same
design-versus-activation boundary.

The complete pre-push suite passed after the status fixes. Focused replays also
passed for:

- exact-root scalar/matrix parsing, duplicate-key rejection, native-integer
  capability handling, missing-file/unknown-backend status, and cancellation;
- the full positive-completeness suite and the six-case independent trace-form
  differential;
- canonical gauge-lattice, spine, R-parent, event-v3, closed-set publication,
  nineteen-entry proposal identity-domain registry, scalar
  child/lineage/completeness bundle, normalized immutable edge/record
  revisions, migration-inventory, all-root mechanism, and collision controls;
- the complete D3.4 matrix-fusion common-source artifact under fresh Julia and
  independent pure-Python reconstruction, including theorem-version and
  capability-boundary mutations; and
- the 56-entry theory-boundary registry and its launch disposition.

The task ledger validates with 194 append-only events. The current KB, released
ruleset, legacy identifiers, migration dispositions, and product writers were
not changed by this audit pass. Future evidence can reopen any conclusion:
the permanent rule is auditability, not one-time certification.
