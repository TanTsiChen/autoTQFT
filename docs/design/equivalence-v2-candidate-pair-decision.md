# equivalence@v2 candidate-pair orbit decision — design

**Audience:** theory-track builders; the D3 station owners
**Status:** implemented, claim-scoped research contract for a sound, partial
candidate-pair procedure, available through `compare_matrix` and the retained
pair/partition readers. Its existing `@proposal` ruleset identifiers do not
grant a catalogue identity, exhaustive classification or product rule release.
They do not block current research use. Current execution priority is owned by the
[roadmap](../ROADMAP.md). Anchors: `docs/design/multiplicity.md` D3.1/D3.4,
`docs/reports/multiplicity-d3.4-quotient-route-audit-2026-07-27.md` Section 3
route 3, ADR 0016 D6, ROADMAP I.g/T-49.

**On this page**

- [1. Scope — one selected pair, not a global quotient](#1-scope--one-selected-pair-not-a-global-quotient)
- [2. The decision semantics](#2-the-decision-semantics)
- [3. The polynomial system](#3-the-polynomial-system)
- [4. Verdicts and certificates](#4-verdicts-and-certificates)
- [5. Integration surface](#5-integration-surface)
- [6. Literature validation (the known example)](#6-literature-validation-the-known-example)
  - [6.1 Historical receipt-consuming regression evidence](#61-historical-receipt-consuming-regression-evidence)
- [7. What this closes and what stays open](#7-what-this-closes-and-what-stays-open)

## 1. Scope — one selected pair, not a global quotient

Deciding whether TWO given multiplicity-bearing exact parents are the same
category is a scoped part of the stronger D3.1 catalogue-identity problem.
The audit's Section 3 route 3 fixes the admissible pairwise
decision: *"Candidate pairs can then be decided by the full polynomial system
for the gauge matrices with every determinant inverted: nonempty proves
equivalence and a replayed unit ideal proves inequivalence."*

This design implements the exact full-gauge proposition and proof-carrying
terminal branches for one frozen candidate and one frozen reference at the
`fusion_category` or `braided_fusion_category` profile, with exact-root `spec@v3`
matrix parents. Reading a recorded old parent envelope is not fresh acceptance
of the retired `spec@v2` input. It is not a total decision algorithm: the bounded positive
witness proposer may return `INDETERMINATE` on a proper ideal. Deliberate
non-claims:

- NO global quotient, census, exactly-once count, or catalogue re-key.
  Of the audit report's Section 4 "Required exact construction" items,
  none is claimed closed by this lane: items 4–9 stay open, item 2 (the
  strict-unit-to-full-G convention bridge) is deliberately BYPASSED here
  rather than proved (Section 2 below). Item 3's full-stabilizer statement is
  not imported: the search needs only the explicit scalar-coboundary subgroup.
  The ADR 0016 D6 re-key is untouched.
- NO matrix solver claim (D3.3 stays open).
- NO product rule release: every emitted matrix artifact carries a `@proposal`
  ruleset tag. Complete scalar SP2 identity rejects matrix coordinates; a
  matrix pair is never silently routed through scalar equivalence. The
  rule-evolution human gate remains separate from the implemented research verb.
- Failure to extract a witness or to finish a Gröbner basis is
  `INDETERMINATE`, never a refutation or acceptance (no verdict collapse).

The research consumer reads two complete positive category products at the
explicit NF/NFR scope. The mathematical route takes only their exact input
bytes and requested profile, reconstructs complete matrix coordinates, and
executes C7. Product references are joined at the Python consumer boundary,
not parsed by a second native parent-receipt protocol. In particular, it does not replay
either endpoint's C1--C5 based-ring, coordinate-completeness, pentagon or
hexagon validity predicates. This is reuse of proved dependencies, not a
weaker pair proposition: a terminal branch needs a checked global necessary
invariant exclusion, an exactly replayed gauge witness, or the required
exhaustive unit-ideal evidence. When no earlier proof applies, C7 exhausts
every unit-fixing based-ring map and constructs its full determinant-inverted
gauge system. The historical standalone route,
which verifies both endpoints before the same pair engine, remains the
differential/full-verification oracle.

The research verb selects two `presentation_ids`: proved candidate IDs from
the current run, including different served programs, or original result IDs
from permitted retained proof roots. The existing retained owner reads those
complete proofs; a category summary cannot reconstruct a missing closure.
Fresh category validity remains owned by the independent verifier. Same-run candidates keep their original
candidate/construction/proof joins; retained endpoints keep their original
proof and subject, without copying the parent or adding a candidate occurrence.
Comparison and recorded reading use the same parent-selection owner and C7
engine. Method feedback includes touching comparisons while its selected-partition
denominator remains that method/version. Original roots must remain available
and authorized for recorded reads. No arbitrary host-path permission, new
global identity or cross-run partition is introduced.

The retained comparison binds exactly these two original positive parents,
not an ambient family manifest. Adding or removing an unrelated supplied parent
cannot change the pair proposition or its evidence. The selected partition
and global quotient separately own their complete finite member denominators;
they still check every selected parent and reject out-of-scope pairs. Current
comparison records use this direct two-parent join. Earlier family-bound
envelopes remain readable at qualified source `e657bcb8`; no
completed evidence is rewritten and no permanent compatibility branch is added.

The comparison operation retains its exact result and replay. The research
consumer checks complete positive parents and every selected comparison
before calling `autotqft.identity.selected_partition` for finite
graph planning. The category-v2 identity/registry/archive protocol is retired;
its completed archives use qualified pre-cut `4c798992`, without current-main
compatibility branches or data migration. Scientific views do not replace the
original evidence dependencies. Current SP2 and independent C7 remain separate;
this contraction does not change C7 mathematics or grant released identities.

Selected partition planning uses all supplied equivalence components. A proved
distinct pair between any two components separates them: if their anchors were
equivalent, the retained equivalence paths would contradict that pair. Retain
the actual separating edge and spanning proofs, not an invented anchor-pair
certificate. Missing separation still requires an exact pair; any distinct edge
inside an equivalence component rejects the entire supplied graph. All subjects
must have the same profile and ruleset. This does not exhaust any larger domain.

## 2. The decision semantics

Fix two proved parents A (candidate) and B (reference) at the requested
profile, both with complete matrix coordinate universes determined by their
fusion tensors. Their finite object-label bases are independent presentation
data and may even be disjoint. Monoidal (resp. braided) equivalence of the
skeletal parents is equivalent to: there exists a unit-fixing based-ring
isomorphism `sigma: labels(A) -> labels(B)` and a full gauge
`U = {U^{ab}_c in GL(N_A^{ab}_c)}` over all nonzero target fusion spaces
(unit-adjacent spaces INCLUDED) with

    F_A = U_left · F_B^sigma · U_right^{-1}      (blockwise, checker convention)
    R_A = U^{ab}_c · R_B^sigma · (U^{ba}_c)^{-1} (braided profile only)

- scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
  (gauge orbits are exactly the fibers of the equivalence quotient for fixed
  fusion data; relabelling by the finite based-ring group completes it)
- scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
  (its simultaneous F/R gauge action and based-ring-relabelled orbit
  description support the braided terminal semantics, not a claim that
  scalar coboundaries exhaust the stabilizer)

The search anchors use only the explicit subgroup
`U^{ab}_c = zeta(a) zeta(b) / zeta(c) I`. Both triple-tree prefactors are
`zeta(a) zeta(b) zeta(c) / zeta(d)`, and the two R prefactors agree, so
these gauges fix every F/R table in this convention. This local cancellation
does not identify the full stabilizer. In particular, on V4 the normalized
two-cocycle `alpha(x,y)=(-1)^(x_1 y_2)` fixes F but is not a coboundary:
it is nonsymmetric whereas every scalar coboundary on this abelian group is
symmetric. Its effect on R is a separate equation. The complete native V4
control exercises these distinctions. Neither the full-gauge decision nor
its replay assumes a stabilizer dimension, component count or exhaustive
anchor slice; failed witness proposal remains unresolved.

Every persisted map has the explicit direction
`candidate_target_labels_to_reference_source_labels`. The separate exact
`MatrixGaugeWitnessDualBasis` adapter validates both label bases, both units,
the two complete fusion tensors and this complete bijection; it then pulls the
source F/R keys onto the target object-label basis and invokes the landed
same-basis `GaugeClasses.verify_matrix_parent_gauge_witness` core. This is
search-independent witness replay, not implementation-independent assurance.
The Hom-basis multiplicity indices are not object labels and are not
permuted: non-unit target-indexed GL blocks are the arbitrary changes from
pulled source Hom bases
to target Hom bases, while the explicitly supplied unit-adjacent blocks are
the convention-fixed identities required by the landed positive checker. The
matrix orientation remains source-basis rows, target-basis columns,
`R' = U_ab R U_ba^{-1}`, with the `equivalence@v1-joint-fr-gauge@2`
convention.

**Strict-unit bridge avoidance.** The open
`NO_STRICT_UNIT_FULL_G_THEOREM_BRIDGE_VERIFIED` obligation is not consumed:
the polynomial system quantifies over the FULL gauge group. Spec parents keep
unit-slot blocks implicit at the canonical scale-1 identity (normative
contract, `docs/design/multiplicity.md` D3.2); the system therefore also
generates every unit-involving F block equation with the implicit identity
blocks substituted on both sides, through the same general blockwise
transform. Preservation of the unit blocks is then a mechanical consequence
of the equations, not a theorem assumption.

## 3. The polynomial system

Variables, per nonzero target fusion space `(a,b,c)` with `n = N_A^{ab}_c`
(`sigma` transports its object labels to the reference): the entries of `U^{ab}_c`
(n×n) and of an adjoined inverse `V^{ab}_c` (n×n). Generators:

1. `U^{ab}_c V^{ab}_c - I` and `V^{ab}_c U^{ab}_c - I` (invertibility as
   exact localization, the `MatrixFusionScheme` house pattern);
2. for every `(a,b,c,d)` over ALL labels with nonempty path spaces:
   `F_A-block · U_right - U_left · F_B^sigma-block = 0` entrywise
   (inverse-free clearing of `U_right^{-1}`; unit-involving blocks use the
   implicit canonical identity);
3. braided profile: `R_A-block · U^{ba}_c - U^{ab}_c · R_B^sigma-block = 0`;
4. one variable `z` with the minimal polynomial of the exact coefficient
   field generator (`coefficient_home` prefers `cyclotomic@v1`, then uses
   the general exact relative-extension constructor). The resulting simple
   field descriptor still records its minimal polynomial and exact embedded
   root; descriptor replay does not depend on the construction algorithm.
   Every exact F/R value
   is mapped losslessly to a polynomial in `z`; the whole system lives in
   `QQ[z, U, V]`.

The `sigma` loop is the complete exhaustive unit-fixing based-ring
isomorphism enumeration already used by the candidate-equivalence driver
(colour pruning + complete recheck).

## 4. Verdicts and certificates

The proved-parent entry also accepts one supplied full exact `(sigma, U)`.
The caller names which selected parent is the target; canonical unordered
pair ordering may require inverting both the bijection and the corresponding
gauge blocks. The existing dual-basis adapter checks the complete map, both
fusion tensors, every invertible block including unit channels, and every
requested F/R equation. A positive witness is existential evidence: exhaustive
map enumeration, coefficient-home construction and gauge solving are not
required to check it. The route is `SUPPLIED_EXACT_WITNESS_REPLAY` over exact
QQBar arithmetic; `based_ring_isomorphism_count` is null (not zero or one).
Persisted replay records `supplied_witness_only: true` and a null recomputed
map count. A malformed or failed witness stays nonterminal and does not start
a fallback search. It cannot refute equivalence or either complete parent.

**Global self-braiding obstruction.** At the braided profile, first count the
multiset `(N_aa^c, tr(R_aa^c))` over every nonzero self-fusion channel, including
the implicit unit channel. The displayed full gauge law makes each such R a
conjugate matrix, so its trace is unchanged for arbitrary complex GL bases;
object relabelling merely permutes the multiset. Different exact counts prove
complex-linear braided inequivalence without enumerating any label maps.
The evidence stores one count mismatch and its exact algebraic trace; replay
recomputes the complete multisets. It uses the existing result/replay contracts,
not a hash fingerprint, ribbon-structure claim or classification engine. Map count
is null, not zero. Arithmetic/replay share their implementation and do not claim
independent assurance. Equal multisets prove nothing and continue to the
existing routes. In particular, `tr(R_ab^c)` for `a != b` is not used, and this
branch is forbidden at the fusion-only profile. Neither semilinear/Galois
equivalence nor equivalence after reversing the braiding is decided by it.

Other negative branches below retain their complete map/certificate denominator.

Per `sigma`, the ideal `I_sigma` is consistent over `QQbar` iff a gauge
exists for that relabelling (Hilbert Nullstellensatz over the rational
presentation; the adjoined `z` makes the coefficient field explicit and the
Galois action permutes embeddings without changing consistency).

- **EQUIVALENT** — terminal only with a supplied or extracted exact witness
  `(sigma, U)` that the separate exact dual-label-basis adapter replays through
  the landed same-basis `verify_matrix_parent_gauge_witness` core
  (`:PROVED`). The adapter is independent of the witness search but shares the
  landed matrix-equation checker and is not implementation-independent. It
  reconstructs and validates the label transport; it
  does not accept a source table already renamed by the proposer. The current
  extractor searches strict-unit gauges directly; it does not extract a full
  gauge and then invoke `normalize_matrix_gauge_units`. Witness search order
  (all proposer-only, misses nonterminal): (i) the identity gauge; (ii) before
  constructing the coefficient home or invoking Singular, a deterministic
  exact search that changes one multiplicity-greater-than-one fusion-space
  basis at a time through its nonidentity permutation matrices, under one
  pair-wide proposal cap (`STRUCTURED_PERMUTATION_WITNESS_LIMIT`, currently
  512); and (iii) the strict-unit slice with deterministic torus anchors and,
  on retry, extra deterministic linear slicing down to dimension zero, then
  exact triangular extraction over `QQbar`. Every permutation proposal is a
  complete full-gauge candidate with identity on the other fusion spaces and
  becomes positive only after the separate dual-basis exact witness replay.
  The permutation search is deliberately incomplete, and its cap or a miss
  has no negative meaning. The polynomial retry count is a separate DECLARED
  proposer-only search control (`WITNESS_SLICE_ATTEMPTS`, currently 3): it
  bounds only the later positive-witness search, and a complete miss is
  `INDETERMINATE` — never a negative premise.
  The evidence names the actual search route. A direct pulled-back identity
  match records `DIRECT_EXACT_WITNESS_REPLAY`; a bounded exact permutation
  hit records `STRUCTURED_PERMUTATION_THEN_EXACT_WITNESS_REPLAY`; both use
  exact QQBar arithmetic only. A witness obtained after the polynomial search
  separately records the QQ Gröbner step. Artifact provenance therefore never
  implies that a solver ran on either fast path. Persisted replay checks the
  supplied complete label bijection, invertible gauges and every F/R equation.
  It does not enumerate other maps or reconstruct the producer's first hit,
  structured search order, or slicing policy. Route and arithmetic observations
  describe the original execution; witness validity does not prove those
  observations. A fresh positive replay therefore reports no recomputed
  exhaustive map count.
- **DISTINCT** — terminal through a complete necessary-invariant exclusion
  (self-braiding at the braided profile, or nonisomorphic based rings), or
  when EVERY remaining `sigma` produces the unit ideal,
  each certified by an exact cofactor identity `1 = sum c_i f_i`
  (a sparse tracked standard basis is computed only after the ordinary basis
  has established the unit ideal) and replayed without the Gröbner engine by
  exact sparse polynomial arithmetic over `QQ`. Every tracked row is first
  checked directly against the original generators in Singular. The replay
  freshly rebuilds the generators from the frozen inputs, but it uses the
  same audited proposition compiler as the proposer; it is engine-independent,
  not implementation-independent. An engine's empty-variety report without a
  replayed identity is NOT a verdict.
- **INDETERMINATE** — an unfinished basis or a nonunit ideal with no
  extractable witness. Operational interruptions likewise remain nonresults,
  never mathematical negatives. The public `seconds` budget covers runtime
  observation, native decision and serialized certificate replay in one bounded
  native invocation; the worker records an unfinished
  comparison as `unresolved`. A budget does not truncate the equations or
  convert partial map coverage into `DISTINCT`.
- **UNSUPPORTED / INPUT_INVALID** — capability and contract failures, as in
  the v1 driver.

These terminal semantics are identical on the standalone and proved-parent
decision entry points. A frozen parent receipt never substitutes for any C7 evidence:
an exhaustive enumeration with no completed based-ring map gives an exact
necessary-invariant exclusion; unequal self-braiding trace multisets similarly
exclude every map without enumerating it. Otherwise `EQUIVALENT` requires a
replayed exact witness, while `DISTINCT` requires a replayed unit-ideal certificate
for every exhausted map. Any remaining map with neither proof keeps the pair
nonterminal.

The proved-parent persisted entry is deliberately narrower than resume.  Its
exact pair and two positive receipt identities are byte-bound to the same
presentations and requested profile; both presentations are still fully parsed
and exact values reconstructed.  Only the already proved object predicates
C1--C5 are skipped. A supplied positive witness receives the full exact
check above, without unrelated exhaustive search, as does a search-generated
positive witness. Self-braiding exclusions receive fresh exact multiset
reconstruction, and other negatives receive exhaustive
map and certificate replay. A historical terminal pair or database is not eligible merely
because it contains the same presentation values.

The Python boundary checks the exact result, original parent bindings and
optional coefficient-home observations. The native mathematical replay checks
the fields of the applicable witness or obstruction, not equality of its entire
outer evidence dictionary. Extra execution observations cannot invalidate a
proof, and cannot replace any missing mathematical field. Exact inner
certificates, all-map negative coverage and F/R profile boundaries remain checked.

A multiplicity-free pair is decided by the same code path; the released
scalar `equivalence@v1` invariants stay authoritative in the SP2 identity owner and
serve as the embedding cross-check in tests.

A step-by-step account of how a pair is judged, with the soundness
argument for each verdict, is
`docs/reports/equivalence-v2-pair-decision-technical-summary-2026-08-04.md`.

## 5. Integration surface

- `prototype/jl/src/MatrixGaugeWitnessDualBasis.jl` — separate exact positive
  target/source label-basis validator and exact F/R pullback adapter over the
  unchanged landed same-basis checker; search-independent but not
  implementation-independent. Ruleset:
  `equivalence@v2-matrix-gauge-witness-dual-basis@proposal-v1`.
- `prototype/jl/src/MatrixEquivalence.jl` — system builder, decision,
  certificate emission, engine-free unit-ideal replay. Ruleset tag:
  `equivalence@v2-candidate-pair-orbit-decision@proposal-v2`. This successor
  supersedes the historical same-label-domain proposal without reinterpreting
  its artifacts. Every valid-profile
  call with readable inputs binds both by exact SHA-256/byte count before computation,
  rechecks them afterward, and emits those bindings in
  `matrix-equivalence-pair@proposal-v3`. Unit-ideal certificates use
  `matrix-equivalence-unit-ideal@proposal-v2`, name the exact
  target-to-source map and declare that their polynomial coordinates are on
  the candidate target basis. A detected replacement is
  `INDETERMINATE`. The mathematical function accepts caller-owned input paths;
  the Python operation stages private immutable input bytes for its native
  lifetime. Neither path requires a research occurrence or source-version lock.
- `MatrixEquivalence.compare_inputs` — conditional exact mathematics over two
  complete inputs. It reconstructs exact coordinates and calls the pair engine
  without endpoint C1--C5 verification, parent receipts or research membership.
  Its optional coefficient-home constructor remains available for mathematical
  experiments; this does not require another process or receipt protocol.
  The standalone `decide_pair` remains a full-verification differential oracle.
- `prototype/jl/category_compare.jl` — one native lifetime for conditional
  decision, serialization and complete certificate replay, with actual runtime
  information. It does not supply category-validity authority.
- `prototype/autotqft/identity/presentation_pair.py` — runs that conditional
  comparison under an optional whole-process deadline. Complete publicly checked
  category products are joined by `comparison_record`; `read_comparison` reads
  the resulting original record without algebra. Supplied witnesses, exact
  input/profile bindings, negative certificates and typed nonresults retain their
  mathematical scope. The retired receipt-family executor and dedicated native
  driver are not alternate fresh paths.
  Original `read_matrix_pair_evidence` remains a separate historical reader
  resolving full original parent proofs. No completed evidence is rewritten.
  Known-long callers retain recoverable actual source/environment and use a
  frozen checkout. Content binding and replay are not independent assurance.
- `prototype/jl/src/MatrixEquivalencePersistedReplay.jl` — conditional exact C7
  mathematics for the checked Python boundary, not a standalone category or
  saved-evidence reader. Both exact presentations are reconstructed once;
  the complete positive dual-label witness, independent searched ring-map
  enumeration and every required engine-free unit-ideal identity remain.
  Supplied witnesses and global self-braiding obstructions skip map enumeration.
  The latter recomputes complete trace counts; no serialized count is trusted.
  The kernel returns only its
  replay state, diagnostic and complete C7 proof facts. It neither re-proves
  C1--C5 nor constructs a retained receipt. Verdict-inert stderr progress covers
  coordinate loading, self-braiding traces, map enumeration, gauge checks and each negative
  certificate. The polynomial compiler and parent loader remain shared, so
  the negative compiler is not implementation-independent.
- The Python operation checks its unchanged staged inputs, native return shape,
  exact subject/profile bindings and complete C7 replay facts. Operational
  failures remain `UNRESOLVED`. Positive category premises belong to the
  consumer's already checked original NF/NFR products, not to native metadata.
  Finite selected partitions belong to the existing research consumer and graph
  owner, not a second receipt-based partition interface.
- `prototype/jl/matrix_equivalence_parent_receipt_test.jl` retains the native
  full-verification differential, absence of repeated endpoint validity,
  supplied witness and coefficient-home mathematical controls.
  `prototype/autotqft/identity/presentation_pair_test.py` checks the current
  direct comparison with complete current parents, operational/semantic adverse
  cases and original pair reads from captured original producer bytes.
  Actual method/Worker selected-partition tests check the consumer, complete
  scope and no repeated parent verification. Original-read qualification does
  not remint current records into old receipts.
- `prototype/jl/matrix_equivalence_persisted_replay_test.jl` — serialized-certificate
  battery for all native terminal proof kinds, exact route accounting,
  cross-profile rejection, equal-rank nonisomorphic ring exhaustion and
  complete multi-map unit-ideal coverage. Envelope, duplicate-key, byte-binding,
  parent/authority and staged-cleanup controls are at the actual Python
  receiving boundary in `presentation_pair_test.py`, alongside original-record
  and real complete-parent consumers. Every certificate is reparsed and both
  parents reconstructed; the actual single native lifetime is checked by the
  current comparison and Worker integration controls. There is no claim of
  algorithmic independence from an extra interpreter process.
- `prototype/jl/matrix_equivalence_driver.jl` — a dedicated proposal driver
  (candidate, reference, profile, output).
  `autotqft.identity.presentation_pair` owns matrix pair execution and evidence
  assembly. Complete scalar comparisons use `identity.complete_scalar` and
  its existing SP2/native kernel, including ordered N/F and N/F/R batches.
  The separate scalar native pair driver and exclusive execution controls
  are retired; their records use qualified `dc8e779f`. Earlier standalone
  Python records use `259c5da6`. Neither protocol requires completed-data
  rewriting or perpetual compatibility in current main. Based-ring canonical
  identity/bijections retain N-only necessary exclusions, which are not
  complete-category proofs. Complete scalar scientific and progress controls
  belong to `complete_scalar_test` and the native scalar-identity tests;
  canonical pair, matrix and independent C7 controls retain their owners.
- `prototype/jl/matrix_equivalence_test.jl` — complete mathematical pair
  controls (Section 6), already included by `development_push_scientific_kernel.jl`.
  The redundant source-string inspection/launcher is retired. The separate
  `prototype/jl/matrix_equivalence_parent_receipt_test.jl` remains directly
  runnable for conditional comparison, no repeated endpoint verification and
  coefficient-home claims. No mathematical
  case or independent checker is removed, and no extra solver run is added
  to the ordinary gate. Scientific reference binding retains its existing
  `scripts/scientific_reference_check.py` owner.

## 6. Literature validation (the known example)

The Rep(A4) near-group ring (`Z3` invertibles + one object `3`,
`3⊗3 = 1 + 1p + 1pp + 2·3`, genuine `N^{3,3}_3 = 2`) with its TWO committed
exact parents:

- scientific-ref: EGO_corollary_7_4_n3@arxiv_math_0304194v2 — exactly two
  monoidal classes for this ring; the repository's
  `a4_neargroup_classification_certificate.json` binds the hypotheses.

Tests, all exact and self-contained:

1. **Positive, genuinely nonabelian:** `representations.alternating_four()` vs itself
   pulled back by the nontrivial ring automorphism `1p <-> 1pp` and gauged by
   a non-diagonal `GL(2)` change on `Hom(3⊗3,3)` plus non-unit scalars
   elsewhere → `EQUIVALENT`, and the emitted witness replays through the
   separate exact dual-basis adapter after every reference label, including the
   unit, is renamed. Run at both profiles (F-only and joint F/R).
2. **Negative, literature-anchored:** `representations.alternating_four()` vs
   `representations.alternating_four(twisted=True)` (the strictly `Z3`-invariant nontrivial
   `H^3(V4,U(1))` class) → `DISTINCT` at the fusion profile, with BOTH
   `sigma`s' unit-ideal cofactor identities replayed engine-free. Cross-check:
   this agrees with the pinned EGO two-class theorem certificate and the
   opposite pivotal indicators (+1 / −1).
3. **Mult-free embedding regression:** pointed `Z2` (trivial vs the
   nontrivial cocycle under a disjoint reference label basis → `DISTINCT`
   with replay), pointed `Z3` (a gauged automorphism
   pullback → `EQUIVALENT`; the nontrivial cocycle vs trivial →
   `DISTINCT`; the inversion acts on `H^3(Z3,U(1))` by squares, hence
   trivially, so the pullback stays in the same class), and pointed `V4`
   under an order-three pullback and disjoint source labels, where the two
   cocycles sit in different gauge classes without relabelling, so the
   discovered witness must carry a nontrivial `sigma`. The correct
   target-to-source composition proves while its inverse fails. Every verdict
   is cross-checked against the
   released scalar `equivalence@v1` classification on the same tables.
4. **Fail-closed controls:** an incomplete coordinate universe or a braided
   request without complete R data → a nonterminal outcome, never a
   verdict; rank-mismatched or repeated-image maps, a fusion-nonpreserving or
   unit-changing bijection, source-keyed gauges, missing or singular target
   gauge blocks, a single mutated transported R coordinate, reversed
   mapping-direction tags, an unknown profile, tampered cofactors, rulesets,
   and generator encodings are rejected. The unchanged same-label core also
   replays a legacy identity witness. Result envelopes bind the frozen input
   bytes.
5. **Persisted replay controls:** non-diagonal multiplicity-two Rep(A4)
   witnesses survive exact fresh-process replay; semion/anti-semion is
   fusion-equivalent but braided-distinct and rejects profile relabelling;
   equal-rank `Vec(Z4)` versus `Vec(V4)` exhausts nonempty candidate choices to
   no completed map; and the nontrivial-versus-trivial `Z3` cocycle requires
   exactly two distinct map certificates. Missing, duplicate, mutated,
   cross-profile, wrong-route, and nonterminal persisted artifacts reject.

### 6.1 Historical receipt-consuming regression evidence

The recorded 2026-08-16 integration snapshot produced the following observed
results. They are retained focused evidence, not current project status, a
release, a full-suite pass, a performance budget, or an operational limit:

- `prototype/jl/matrix_equivalence_parent_receipt_test.jl`: 16/16 passed.
  In that run, the positive standalone/receipt-bound observations were
  2.83 s/0.072 s, and the negative observations were 1.15 s/0.145 s. The
  timings demonstrate the removed duplicate endpoint work for these fixtures;
  they make no asymptotic or machine-independent performance claim.
- `prototype/solver_verifier_matrix_equivalence_executor_test.py`, since retired: passed,
  including exact frozen-parent/receipt closure, the C0-to-C7 trace, terminal
  witness replay, the genuine A4 nontrivial-cocycle `DISTINCT` route with both
  required unit-ideal certificates, and absence of C8/global-quotient,
  identity, admission and writer authority. The changed Python files also
  passed `py_compile`.
- The pre-existing exact battery, invoked through
  `prototype/matrix_equivalence_test.py --julia`, remained green:
  operational 2/2, result 10/10, pointed Z2 18/18, pointed Z3 10/10, pointed
  V4 10/10, A4 positive 26/26, A4 negative 7/7, and fail-closed 8/8.
- `prototype/jl/matrix_equivalence_persisted_replay_test.jl`: 157/157 passed
  in 6 min 55.4 s, preserving the standalone persisted-replay oracle and its
  fail-closed controls while mechanically checking one complete endpoint load
  per side and the new verdict-inert phase stream.

## 7. What this closes and what stays open

Provides the scoped candidate-pair `Aut(N)`-then-`prod GL` research capability in
D3.1/T-49: the full necessary polynomial proposition is constructed, and both
terminal outcomes require exact replayable evidence independently of arbitrary
object-label names. The proved-parent surface removes repeated endpoint C1--C5
work from the candidate-specific hot path without changing that proposition.
It does not provide independent matrix assurance, C8 family exhaustion, a
global quotient, or stable category identity. It does **not** close a
total pair-decision capability because witness extraction is intentionally
incomplete, and the negative certificate replay does not yet have an
implementation-independent proposition compiler.

Stays open: total pair adjudication; an implementation-independent reconstruction of the negative
proposition; rule-gate release of `equivalence@v2`; the D3.4
global quotient, census and exactly-once counting; the strict-unit-to-full-G
scheme bridge for the QUOTIENT presentation; the D3.3 matrix solver; braided
extension proof for the full released child-profile breadth (the braided
pairwise convention here is the accepted
`equivalence@v1-joint-fr-gauge@2` orientation lifted blockwise, exactly the
landed witness-replayer equation).

The current research policy already preserves `INDETERMINATE` as unresolved
identity. None of these stronger obligations automatically blocks retaining a
complete valid category or using a proved selected-pair result. They become
requirements only for a claim or product scope that needs them.
