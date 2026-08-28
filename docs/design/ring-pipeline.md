# The ring pipeline — one mechanical chain from intake to DB

Status: agreed design (2026-07-20). The legacy debug orchestrator v0 was built
(`prototype/ring_pipeline.py` + `prototype/jl/ring_runner.jl`) and historically
smoke-validated end to end (N-only intake -> 4 certified F-classes -> R4
certificate -> 2 gauge classes -> 16 classified braidings -> 20 debug KB
entries; gate-failure intake -> quarantine; re-run fully idempotent). That
historical write result is not current product authority. Public legacy
category/NOCAT/spine mutation now fails closed; the content-closed successor,
released admission/current view, and product activation remain open. An
authority-free common-writer candidate passes the scalar controls and the
exact six-member category/symmetry package. Its package-bound router sends
registered scalar F/R and six-member category/symmetry packages to the writer
and returns nonterminal no-write `INDETERMINATE` for other well-formed
registered profiles before full package replay, product/archive layout,
locking, or writer invocation. The ADR-0050 two-clean development trial closes
P0/P1/P2 equality and independent run-local P3 receipt validation.
Construction/relation-edge adequacy, fresh selected-tip qualification,
release/bootstrap, trust, and activation remain open. Unavailable or boundary-
invalid release-package input still fails before product/archive layout
creation. Batch parallelism landed
(`ring_pipeline --jobs`, ring-grain worker pool with a serialized ingest tail). Not yet
wired: ledger/report refresh station, F_PRESENT-lane ingest. Governing rule
(the mechanization ruling): the entire data path is mechanical — no human and no LLM plays any role
inside it, **including data transfer**. Stage boundaries are versioned structured artifacts
(compatibility-only legacy `spec@v1/v2`, accepted exact-root `spec@v3`,
`verdicts@v1`, and the KB contracts),
never prose or logs.

**Current authority correction (2026-08-05):** `EMPTY` in `ring_result@v2`
is producer evidence, not a theorem admitted by a downstream consumer. Native
NOCAT ingest is disabled; historical compact grades are `UNDER_REVIEW`; and
the spine minter fails closed until a successor adapter independently rebuilds
and replays certificate content and remints the exact subject. Likewise,
positive scalar results remain result artifacts but cannot mint KB categories
until the successor profile/ruleset/current-view contract is released.

## The interface

One typed intake, four producers:

- **search enumerator** (production mode) — proposes new based rings `N`;
- **symmetry-coordinate construction generator** (production mode) — proposes
  exact family-derived candidates from versioned internal parameters
  (WZW/quantum-group, pointed, TY, doubles, extensions, condensations, gaugings,
  and related proof-carrying constructions); its family-relative assurance and
  optional realization-seed boundary are specified in
  [symmetry-native-proposal-lane.md](symmetry-native-proposal-lane.md);
- **external answer-key adapters** — AnyonWiki and Gannon--Hoehn--Yamauchi are
  online external databases; Kac is a local external database generated from a
  pinned official program and finite query manifest; all three supply
  source-local membership records;
- **human** — hand-authored candidates.

A producer's only obligation is to emit a valid, possibly **partial-layer** specification (any of
`N` / `N+F` / `N+F+R` / object-level `S,T`) with a source stamp. Legacy external recognition and
the compatibility N-only exporter still emits `spec@v1`. The exact Julia solver and the prepared
strict own-canon braided campaign emit accepted `spec@v3`; legacy v1/v2 output remains confined
to compatibility and untrusted external-recognition lanes. Schema validation is the first
door: malformed input bounces as `INPUT_INVALID` and never enters the chain. Source-local rows
remain distinct at intake. A rank-plus-signature or T-fingerprint collision is not an object
identity proof. Processing may cache byte-identical inputs, but scientific R3 dedup happens only
after reconstruction, using a versioned exact spine and a certified equivalence witness.

For an external adapter, that typed spec is a **validation-derived candidate**,
not the source record itself. The adapter first emits an immutable
external-source capture containing raw tokens, source-local identity, field
presence and parse state. It may then emit a separately linked exact candidate.
An absent source field remains `SOURCE_FIELD_ABSENT`; reconstructed N/S/T/F/R
never appear under a source-field key. Product computation is a third
provenance layer, on a union-blind path that emits neither source bytes nor
external provenance.
The symmetry-coordinate generator belongs to that product path: it consumes
only internal family manifests, never Kac output or an external source row. Its
family cover is not an L0/global completeness certificate, and exact `N/S/T`
without replayed complete `F/R` remains a partial candidate. Category-coordinate
L0 and symmetry-coordinate construction are both required scientific
coordinates inside one production search line; neither is an optimization or
fallback for the other, and neither is a proposal method or lifecycle lane.

### Blind-product launch authority

`production-campaign@v2` remains the autonomous own-canon launch contract. Its
historical validator is the restored legacy v1 all-entry gate, which binds the
complete `theory-boundary-registry@v1` bytes and fails closed on every non-
retired entry. A separate structural claim-scope candidate now rejects
missing, duplicate, stale, cyclic, and cross-registry selected dependency
closures and blocks every selected open gap. It is exact only relative to
caller-declared roots and edges: typed clean-product/external-validation
subject schemas and deterministic scope compilers are not human-frozen.
Consequently its `scope_policy` is unresolved, `ready` is always false, and it
cannot replace v1 or authorize autonomous launch. The pending human decision
must freeze those subjects and compilers so every transitive boundary actually
consumed by the product or final-validation proposition appears and blocks
while open, while unrelated gaps gain no authority.

`ops launch production` accepts no free-form item list. It requires a committed
manifest and its exact generated spec directory, verifies both against a clean
HEAD snapshot, then copies only the manifest-bound bytes into the frozen
snapshot. Before each initial or resumed worker wave it reruns the boundary
registry closure check, removes every registered `AUTOTQFT_*` solver control,
all external-source variables, and all thread overrides from the ambient
shell, and installs the manifest values. Consequently neither an external
answer key nor an unrecorded local threshold can change the blind computation.
The wave always runs no-ingest with an isolated staging `KB_DIR`; current debug
entries are neither inputs nor write targets. Per-ring success cannot write
the product. A complete-set validator and dedicated one-shot writer must first
prove the exact target/result partition, independent replay, zero operational
residual, coverage, and manifest identity.
The present registry still contains blockers, so only
`development_candidate` emission is valid today.

### Claim-calibrated execution lanes

The complete chain below is the fixed-`N` census/genesis runner.  It is not a
universal prerequisite for candidate discovery.  Under
[ADR 0024](../decisions/0024-claim-calibrated-verification-lanes.md), the separate
first-positive route may stop after one complete presentation for the selected
profile has passed the exact verifier and fresh replay.  Such an artifact has
existence authority only: a miss is `UNRESOLVED`, and the route emits no
`EMPTY`, all-solutions, quotient-completeness, novelty, ingest, or writer
claim.  Conversely, once a manifest selects the census/genesis chain, every
chart, terminal table, and quotient obligation below is mandatory.  The two
lanes share exact builders and verifiers but do not inherit one another's
claim scope.

### Qualified canonical production verifier

[ADR 0046](../decisions/0046-qualified-canonical-verifier-and-claim-scoped-independent-evidence.md)
separates three operations that this pipeline previously described with the
same replay language. Every proposed presentation still crosses the permanent
untrusted-solver to exact-verifier boundary. Before activation, the verifier
implementation and its semantic domain receive the required differential,
mutation, adversarial, certificate, or formal qualification. The ordinary
production hot path then applies that qualified canonical verifier once per
candidate. A second verifier implementation remains per-result work only when
the selected category, equivalence, external-error, release, or genesis claim
explicitly requires it. Fresh same-implementation replay authenticates a
persisted result or transaction but is not counted as algorithmic independence.

This does not change the chain below, its exact predicates, or its set-level
quantifiers. It changes execution topology after qualification: development
oracles need not remain in every candidate loop, and verdict-changing changes
to the canonical implementation or supported domain trigger affected-scope
requalification before production resumes.

## The chain (verify-first, propose/verify at every layer)

```
intake: schema gate -> source stamp -> R3 dedup
  |
  v
verify the PRESENT layers                      <- nothing is trusted, layer 0 included
  N        : rung-0 based-ring axioms (unit, pairing/duality, associativity, Frobenius)
  +F       : pentagon + M1 associator invertibility
  +R       : both hexagons
  exact S,T only : modular-data admissibility (no F/R to check yet)
  decimal/signature row : preserve the source row; propose exact candidates or stay unresolved
  any present layer fails -> intake-DISPROVED (see verdict semantics)
  |
  v
solve the MISSING layers, certifying each proposal before the next layer solves
  no F : pentagon solver  -> checker certifies every candidate F   -> R4 completeness certificate
  no R : hexagon solver (per certified F) -> checker certifies every R -> classifier (type lattice)
  exact S,T only : Verlinde -> N -> the two solves above -> ROUND-TRIP: derived S/T must match input
  decimal/signature row : candidate comparisons are corroboration only; never an identity edge
  (the solvers themselves are fail-closed: they refuse an N the rung-0 checker has not passed)
  |
  v
mathematical tail: classifier verdicts -> R4 -> R3 exact joint F/R quotient
      -> local validity receipt -> exact C7 category-membership candidate
product tail (OPEN): released admission -> complete current-scope assembly
      -> one atomic guarded writer -> immutable current head / ledger refresh
legacy debug ingest is calibration/migration archaeology and currently refuses
      public category, NOCAT and short-spine mutation
```

The historical external “union” grouped source rows by rank and twist/signature fingerprints.
That is useful calibration, but it is not the tail's R3 operation. The current external-source
gate therefore requires lossless row enumeration, pinned provenance, and one
immutable native claim profile per record. After blind genesis, complete exact
product subjects must rederive every authenticated source assertion before a
native-profile reproduction edge can close. Exact source-record-to-category
mapping is a separate stronger claim and cannot be inferred from that edge.
The record union contains all three external databases; the two-online subset
remains a useful view, and Kac/common-mode provenance changes corroboration
independence rather than membership. None of this relaxes the tail's own R3
contract: every released product category appears exactly once under the
declared exact equivalence.

## Verdict semantics (two very different "negatives")

- **intake-DISPROVED** — the data violates an axiom of a layer it claims: not a well-defined
  object. Goes to the **annex/quarantine**, attributed to its source (search bug evidence /
  external-DB finding / report back to the human). Never product content.
- **completion-EMPTY** — a valid based ring with a globally certified empty categorification
  locus: a **theorem** ("this ring admits no categorification") and first-class **product**
  content. An engine-side inconsistent pentagon ideal (`dim = -1`) is only the candidate that
  starts this proof route.
  **C4 ruling (lead, 2026-07-24; ledger T-ASYS4 seq 89):** `EMPTY` is admitted only from a
  globally scoped, independently replayed no-completion certificate. A bare engine `dim=-1`,
  msolve UNSAT, or presolve contradiction is candidate evidence and routes to `UNRESOLVED`;
  only a certificate-capable branch materializes typed `PentagonEmptyCandidate` for admission.
  No engine status is itself product evidence. The same rule applies to the historical
  full-system lane and the knife lane.
- **NOCAT-COUNTEREXAMPLE** — in an explicitly frozen N-only NOCAT audit, one emitted F-table
  with an exact `PROVED` fusion-category verdict refutes the existential negation being audited.
  This is a terminal result for that proposition, but it is neither an enumeration of all
  F-symbols nor an F-completeness, braiding, or catalogue claim. The runner stops before R4 and
  every hexagon stage, records `pipeline_status=COUNTEREXAMPLE`, and never offers the artifact to
  production ingest. Historical correction proceeds only through an exact-evidence-bound,
  append-only validity event.
- **UNSUPPORTED** in the legacy scalar runner (including multiplicity greater
  than one there) and **UNRESOLVED** (budget/frontier walls) are honest,
  resumable lanes — never silent drops. This is not a repository-wide claim
  that multiplicity is absent: exact matrix local verification, a genuine
  multiplicity-two Rep(A4) control, and candidate-specific matrix equivalence
  exist, while the general matrix solver, product-GL quotient, multiplicity
  L0, child quotient, and released `equivalence@v2` remain open.

Completions are a **set** with two separate proof obligations. R4 counts the solutions in one
declared gauge chart; global F completeness proves that the chart cover reaches every
nondegenerate solution. "All k completions" is a claim the pipeline proves, not asserts. The KB
records parent -> children.

### Positive-F completeness: slice count is not global coverage

For the multiplicity-free gauge torus, `gauge_fixed_keys` selects independent rows of the
integer gauge-character matrix. Over an algebraically closed field, the resulting monomial map
onto those independent characters is surjective even when the selected character sublattice has
finite index. Therefore every solution on which all selected pivot coordinates are nonzero can
be moved to the main slice `pivot=1`. This statement does not cover a solution with a zero
non-M1 pivot: gauge rescaling preserves whether an individual F-symbol is zero.

The artifact contract consequently separates:

- `r4.scope=main_gauge_slice`: a local count only. `trust=witnessed` additionally means that the
  vdim witness was replayed independently, but does not enlarge the scope.
- `f_completeness.coverage.scope=all_nondegenerate_gauge_orbits`: a surjective-coverage claim.
  It is certified only when the slice count replays, every extracted point has a terminal
  exact-verifier verdict, and the gauge cover is exhaustive.
- `f_completeness.quotient`: the separate exactly-once claim under
  `equivalence@v1 = Aut(N) semidirect Gauge`. Overall `f_completeness.certified` is true iff both
  coverage and quotient are certified. A complete cover with an unattached quotient remains
  incomplete catalogue evidence.

There are two lossless ways to populate the local R4 field.  The ordinary
route independently rebuilds the solver's declared main slice (or its exact
all-M1 localization when the presolve trace is available).  On a forced,
nontrivial full-atlas run, that reconstruction is deferred: the atlas orders
the proposer-selected exact gauge complement first, so its unique first
all-nonzero full-rank leaf fixes the same gauge-character basis and then
localizes the complete set of associator-block determinants.  After the
entire atlas and its leaf witnesses replay, that determinant-open preferred
leaf may be projected into R4 with
`route=full_ideal_atlas_preferred_chart` and its exact leaf ID, counts,
witness, and replay receipt.  This is a category-relevant local chart
certificate, not a count of the larger raw algebraic slice and not a global
coverage theorem.

The boundary validator binds every projected field to that unique leaf, and
the release-facing fresh-process replayer reconstructs the atlas before
checking the same binding.  If atlas coverage does not certify or the local
projection binding cannot be constructed, the runner falls back to the
ordinary independent R4 computation.  Thus the reuse removes
one subsumed Gröbner/replay calculation only after the stronger global route
has closed; it neither drops an unresolved obligation nor permits an atlas
failure to inherit local trust.  Historical full-atlas artifacts with their
separately computed R4 remain valid under the compatibility contract.  The
fresh replayer enforces simultaneous absence of both route fields for those
artifacts but does not serialize a new non-applicable check into their
historical `braided-result-replay@v1`; route-bearing artifacts must serialize
and pass the exact atlas-leaf binding check.

The current coverage fast path uses `main_slice_plus_empty_pivot_strata`. Pivots in the M1 set
are nonzero on every category. For each remaining pivot, a replayed emptiness identity for the
bubble-nondegenerate pivot-zero locus proves that no valid category was missed. These stratum
systems may fix an independent basis of gauge characters represented by M1-backed coordinates:
because those coordinates are globally nonzero, the partial slice still reaches every
nondegenerate gauge orbit. The product-zero certificate may cover the union in one identity.
The deterministic `auto` policy uses per-pivot systems for at most two residual pivots and tries
the product first for three or more; the artifact records both the requested policy and the
effective cover. If any locus survives or remains undecided, the result stays `main_slice_only`;
it is not a negative theorem and it is not global coverage.

The exact quotient path partitions terminally certified F tables first by zero pattern and the
complete integer-left-kernel monomial invariants of the gauge-character matrix, then by the
exhaustively enumerated unit-fixing automorphism group `Aut(N)`. Immutable exact signatures are
hash-indexed; hash collisions still invoke exact QQBar equality. The artifact records the
gauge-class partition, automorphism manifest, and final orbit partition. The Python boundary
independently checks both partitions, verifies every listed permutation against the fusion tensor,
and re-enumerates `Aut(N)` to reject an omitted automorphism.

The general fallback is a deterministic zero/nonzero chart tree. Each child records its complete
premise history; zero and nonzero children are disjoint and exhaustive. A nonzero child may
normalize an independent gauge coordinate, while a zero child may use only gauge characters that
remain nonzero on that stratum. Every surviving child solves the **full chart ideal** (or a
localized reduced ideal with a bidirectionally replayed elimination trace). Generator cores may
prune an empty child but never enumerate a nonempty one. Exact tables are checker-certified and
then quotient-deduplicated across charts and fusion-ring automorphisms with explicit witnesses.

### Braided completeness: raw hexagon solutions are not catalogue entries

For one displayed F-table, an admitted hexagon count proves that every raw R-table in that
presentation was extracted. It does not quotient the residual vertex gauge that preserves that
F-table, and it does not identify pairs related by a fusion-ring automorphism carrying one
F-representative to another. Global braided completeness is therefore the conjunction of:

1. certified global F completeness;
2. an admitted exact raw-solution count for every certified F-table;
3. a terminal exact classifier verdict for every retained `(F,R)` pair; and
4. an exhaustive joint `Aut(N) semidirect Gauge` quotient over all pairs.

The coefficient-field representation is not a fifth scientific quantifier.
The emitter first tries a small cyclotomic home as a performance route and,
on any miss, constructs the exact embedded primitive number field generated
by all displayed F-values. The parameter
`cyclotomic_route_max_conductor` controls only that first routing attempt; it
does not truncate the hexagon equations or solution set. Witnesses bind either
`QQ`, an exact cyclotomic field, or a general primitive field by its monic
irreducible polynomial and an exact root-order index. Replay reconstructs the
declared field and embedding from the witness, proves every input coefficient
belongs to it by exact QQBar equality, and rebuilds the complete generator
hash. It does not consult the emitter's route ceiling.

The raw-count station now has two exact, replayed presentations. General polynomial systems use
the complete-ideal Groebner witness and, when needed, the characteristic-zero trace-form
distinct-point count. If every hexagon variable has its explicit inverse equation and every
complete generator is monomial/binomial, the same ideal is a Laurent-character system. Exact
integer relations decide consistency; a full-rank Smith lattice index counts all geometric points
and equals scheme length in characteristic zero. Replay binds every original generator, checks
the all-unit and binomial hypotheses, then directly verifies the contradiction relation or the
complete relation lattice plus Smith invariants. A non-binomial generator forces the general
route. This structural route changes neither the raw solution set nor any quotient obligation.

The joint character matrix uses the checker convention
`F' = F u_ab^e u_ec^d/(u_bc^f u_af^d)` and
`R' = R u_ab^c/u_ba^c`, bound in artifacts as
`equivalence@v1-joint-fr-gauge@2`. The strict test mode is
`AUTOTQFT_GLOBAL_BRAIDED_COMPLETENESS=1`; an open parent, raw count, verifier row, automorphism
image, or joint quotient makes the ring `UNRESOLVED`.

For `ring_result@v2`, terminal pair accounting is fail-closed. The current
allowlist is `MTC_pseudounitary`, `premodular`, `symmetric`,
`nondegenerate_braided_nonunitary`,
`degenerate_braided_nonunitary`, and `symmetric_nonunitary`. Each row must
carry the profile-axis and Müger-center evidence required by that exact tag.
An unknown or future string is unresolved until a versioned contract change;
it can never be counted as a positive classification merely because it is
nonempty text.

The exact routing vocabulary is versioned as
`ring-result-v2-braided-terminal-routing@v1`. A cross-language gate compares
the Python validator, Julia producer, and independent Julia result replayer as
canonical JSON; a set or version mismatch is fatal. This is deliberately a
compatibility boundary for the historical `ring_result@v2`, not the final
content-closed product result contract. Adding a classifier tag therefore
requires a new reviewed contract version and its complete evidence semantics,
not an unversioned union of strings.

The native scalar debug-KB adapter consumes only exact `spec@v3` bytes. It
freshly replays N/F/R validity and classification, requires complete parent
joins and exact logical tables, and treats rounded displays and producer prose
as non-authoritative. Producer gauge/completeness summaries, producer-declared
source stamps, and ambient external-database twist matches remain in their
result/validation artifacts; none becomes an entry grade, identity, provenance,
or completeness claim at this boundary. The current ruleset name is accepted
only when its strict-JSON body matches the immutable scientific digest.

After exact replay, the public path currently returns
`CATEGORY_CONTRACT_NO_INGEST` before planning or writing: immutable rules@0.2
does not contain the current six-tag/`pentagon_PROVED` vocabulary, and legacy
`umtc-v1` cannot truthfully type every F-only or braided/nonmodular payload.
`phase=debug` is not a safety boundary because legacy consumers do not all
filter it. An append-only successor ruleset plus profile-typed scalar payload,
admission, and current-view contracts are therefore release blockers; lossy
mapping to `UMTC`/`MTC_nonunitary` is forbidden.

The retained candidate transaction mechanism puts existing parents in an
exact read set and new objects in a no-clobber manifest. Durable intent precedes publication,
both manifests are rechecked before completion, and an interrupted prefix is
recoverable only under the same sequence and exact bytes. Batch
classification uses one final write rather than rewriting the growing result
after every row; no mathematical check is removed. This mechanism is exercised
only by isolated fault-injected tests while the public no-ingest gate is shut.
It is not release-atomic: legacy readers can see a published prefix before the completion
event, and its lock is not yet the repository-wide guarded writer. Genesis
requires readers to consume only a completed manifest/atomic head plus closure
of the final recheck-to-completion race.

Legacy `spec@v1/v2` inputs remain compatibility-only. A current
`multiplicity@v2` presentation is exact verifier input but is not writable as
the scalar `umtc-v1` payload: it fails closed until a matrix-native result
contract, payload profile, classifier ladder, `equivalence@v2`, spine, and
current-view vertical are all released. A genuine `N>1` `Rep(A4)` control
locks this representation boundary; a rank-one matrix label alone is not a
positive multiplicity end-to-end test.

Witnessed hexagon completeness has three mutually exclusive exact replay
routes: a standard-basis/trace-form point count, a Laurent-character analysis,
or an ordinary cofactor proof that the complete hexagon ideal is the unit
ideal.  The cofactor-empty route is admissible only with its generator
encoding, complete generator hash and count, variable count, exact coefficient
field, independently rebuilt bubble, and replayed cofactor identity all bound;
its declared dimension is `-1` and both `vdim` and `extracted` are zero.  It is
not a failed solver or a zero-dimensional positive count.

### Parent-bound exact verifier reuse (implemented 2026-07-30)

The scalar multiplicity-free verifier is a monotone loaded-object ladder.
Standalone `verify_braided` and `verify_modular` parse their specification
once, then run all required lower rungs on that exact in-memory object. The
strict N-only runner also retains a process-local fusion-parent proof state
after the complete based-ring, rigidity, invertibility, M1, and pentagon
checks succeed. All emitted R children of that parent are parsed once and
must match its labels, unit, complete `N`, and complete `F` table by exact
algebraic equality before any parent result is reused. Each child still
independently checks the R contract, both hexagons, and the complete modular
classification ladder.

The proof state is neither an artifact nor an ingestible claim. It has no
serializer, no stable identity, and no authority across processes. The
strict braided-result replayer starts in a fresh process, reparses and exactly
reverifies every F parent once, reconstructs a new process-local proof state,
then reparses and rechecks every R child against that state. A parent that is
not `PROVED`, a child whose N/F data differ, a malformed exact value, or any R,
hexagon, or classifier failure remains fail-closed. Thus the reuse removes
duplicate work inside one exact proof DAG; it does not omit a scientific
predicate, persist a trust token, introduce a truncation, or change the fresh
replay boundary.

The relative R sign was reversed in the historical spine implementation. The
historical F-orbit/equivalence computation remains usable candidate evidence,
but neither it nor its short spine address is admitted/current product state.
All pre-correction R-spines and their relation edges are quarantined and must
be reminted before braided identity or entry-level coverage can be claimed.

Until a positive-completeness ruleset is released, KB ingest retains R4 only as
`grades.slice_completeness`; it must not populate the global completeness grade or a witnessed
global window. `AUTOTQFT_GLOBAL_F_COVERAGE=1` is the current strict coverage test mode;
`AUTOTQFT_GLOBAL_F_COMPLETENESS=1` additionally requires the exact equivalence quotient and fails
closed whenever either layer remains open.

### Full-ideal child atlas (implemented 2026-07-26)

The general positive route is now implemented in `ChildCharts.jl`. Starting from the exact
independent M1 gauge rows, it builds a deterministic zero/nonzero decision tree on gauge-character
rows. A nonzero branch adds one rank-raising character to the active chart; a zero branch adds the
corresponding exact coordinate equation. Full-rank leaves are gauge charts. If no remaining
nonzero coordinate can raise the rank, the rank-deficient residual leaf must replay as empty;
otherwise the whole atlas is `UNRESOLVED`.

Every leaf uses the complete original-coordinate Pentagon generator ideal, its chart equations,
and separate Rabinowitsch equations for every unfixed M1 coordinate and every distinct nontrivial
F-block determinant. A full-rank leaf is admissible only when it is empty or zero-dimensional,
every exact QQBar point is extracted, scheme length and distinct-point count are recorded
separately, every point satisfies
the complete chart system exactly, and the emitted Gröbner/cofactor witness independently replays
through `SparsePolys`. When scheme length exceeds the number of extracted distinct points, the
exact rank of the characteristic-zero quotient trace form must equal the extracted count and must
replay independently under the point-count model accepted in ADR 0021. Positive-dimensional
leaves, failed trace counting, failed extraction, failed replay, or a nonempty rank-deficient
residual remain explicit unresolved cases.

The tree metadata and every leaf witness are replayed as one exhaustive cover. All chart outputs
then pass through the ordinary exact fusion checker and one shared `Aut(N) semidirect Gauge`
quotient. That quotient now emits a class-by-automorphism membership edge for every exact image
and replays the complete edge set; the artifact names the subset whose source and target originate
on different chart leaves.

There is no mathematical chart, branch, degree, time, memory, or solution cap in this route.
Eight GiB remains only an optional theory-side pressure profile. An outer resource stop is
resumable operational evidence and cannot change chart coverage, exactness, or admission.
`AUTOTQFT_F_COVERAGE_ROUTE=full_ideal_atlas` forces this route for audit runs.

Within each complete leaf, the current default computes the lexicographic
Groebner basis with Singular's exact `stdfglm` route and falls back to an
exact direct-lex standard basis when FGLM is inapplicable or fails.  This is an
internal lossless computation route, not a search cap, theorem
specialization, or user-facing scientific option.  The returned engine basis
has no authority by itself: witness emission reduces it, lifts it against the
complete original generator ideal, and the independent sparse replayer checks
both ideal inclusions, Buchberger's criterion, dimension/count semantics, and
the complete chart context.  The direct route remains available only for
exact differential controls and fallback.

The 2026-07-30 differential compared both routes leaf by leaf on the full
Fibonacci atlas and compared a real `R3_002` N-only strict run against the
saved direct-lex baseline.  All non-operational artifacts and the normalized
scientific `ring_result` projection were byte-identical; fresh-process replay
closed every F, R, atlas, hexagon, terminal-pair, F-quotient, and joint-F/R-
quotient check.  End-to-end wall time changed from 10,855.62 seconds to 905.74
seconds.  These timings motivate the route but carry no scientific authority.

The producer performs one algebra replay of each emitted leaf, inside the
complete atlas replay.  That replay checks every leaf count and witness and
also binds the deterministic cover, leaf metadata, and total count.  An older
immediate per-leaf replay performed the same SparsePolys calculation before
the atlas replay and supplied neither an independent implementation nor a new
process boundary, so it has been removed.  The release-facing
`braided_result_replay.jl` still reloads and replays the complete atlas in a
fresh process; this independent boundary is mandatory.

Witness-reference hashes are computed as byte streams rather than by loading
a second full copy of an artifact.  Reference binding still precedes the
mathematical replay, and the replay now rejects every witness claim kind other
than the exact `empty` and `vdim` contracts.  A second real `R3_002`
differential found all 30 non-operational artifacts byte-identical and the
normalized scientific result identical; current-schema validation and all 21
fresh-process braided-result checks passed.  Two repeated runs completed in
525.17 and 536.51 seconds.  The spread is reported as ordinary runtime
variation, not scientific evidence or a promised performance bound.
The sole theorem-level specialization is the rank-one tensor-unit category:
its Pentagon coordinate set is empty, so the exact `trivial` route already
proves the complete full ideal and no artificial chart artifact is created.
The default `auto` retains the cheaper replayed-empty-strata proof when it
closes and otherwise invokes the atlas.

### R4 under the presolve knife: localized completeness (implemented 2026-07-24)

The pointed-sector knife (Presolve.jl unit-binomial rule) enumerates solutions of the pentagon
ideal **localized at the unit variables** U = {1x1-admissible-block F-symbols}. The plain
`vdim(full ideal) == extracted` certificate then honestly degrades (extracted omits degenerate
branches counted by vdim), so the certificate MIGRATES to the reduced ring via this chain:

1. **M1-unit theorem** — on every genuine fusion-category solution every 1x1-block F-symbol is
   invertible (the checker's M1 predicate), hence nonzero: localizing at U loses NO category
   solution; what it removes is exactly the degenerate material M1 rejects (and bubble
   saturation removes today).
2. **Exactness chain** — every knife elimination (solitary-linear or unit-binomial) is a
   bijective solution-set transformation over the localization, realized constructively by the
   reverse trace. Denominator clearing multiplies generators only by M1-unit monomials. The
   implementation propagates the nonvanishing of **every original** M1-backed 1x1 coordinate
   through the entire trace; it does not assume that multiplying only the units which survived
   presolve is sufficient.
3. **Sparse Rabinowitsch model** — after common monomial factors and scalar duplicates are removed,
   let `p_1,...,p_r` be the final nonvanishing conditions in kept coordinates. The polynomial
   ideal `K = <J, z_1 p_1 - 1, ..., z_r p_r - 1>` is scheme-isomorphic to the required
   localization, with each `z_i` uniquely determined. Separate inverse variables avoid expanding
   a potentially exponential product.
4. **Certificate on the reduced ring** — completeness is
   `vdim(K) == #distinct localized solutions`. The witness binds the trace, independently rebuilds
   `J` and every `p_i` from `N`, checks the Groebner/cofactor identities and Buchberger criterion,
   and re-derives the standard-monomial count without a Groebner engine. When multiplicity makes
   `vdim(K)` larger than the extracted distinct count, it builds the exact quotient-algebra trace
   pairing and replays its rank. In characteristic zero this is `dim(K/rad K)`, so an engine
   radical calculation is only a proposer/diagnostic and cannot support admission by itself.
5. **Per-solution trust unchanged** — every extended solution is checker-certified
   individually; a zero under a negative trace exponent marks the candidate spurious, and any
   table with a zero M1-backed 1x1 coordinate is dropped before counting. Neither case can remove
   a fusion category.

Trust ordering remains witness-replayed > engine-cited > untrusted-corroboration. The current
20-ring structural audit found at most three final localization factors with at most six terms,
even though intermediate traces contained non-monomial eliminated-unit expressions. A medium
99-to-26-variable case used one factor, enumerated 20 points, and emitted/replayed the certificate
at about 1.52 GiB peak RSS. A historical 106-variable extractor wall reduced to 21 variables plus
three inverse variables, produced 64 checker-certified points and four exact
`Aut(N) semidirect Gauge` orbits at about 1.61 GiB peak RSS. These are engineering scale cards,
not admission evidence for an unreleased campaign.

Known property, not a bug: knife floors are greedy-order-dependent
(R3_003: 64->19 linear-only vs 64->27 with units enabled — different fixpoints, identical
certified content), so the floor is an engineering number, never a semantic one.

### C4: proof admission for localized EMPTY (ruled and implemented 2026-07-24)

Write `I` for the ungauged pentagon ideal, `U` for the M1-backed 1x1-block variables,
`P` for the gauge pivots, `J` for the denominator-cleared reduced ideal, and `Lambda`
for the product of the kept variables used by the localization. Two global proof routes
are admissible:

1. **Ungauged localized route:** replay `Lambda^s in J`. No gauge-stratum obligation remains.
2. **Gauge-slice route (the current production route):**
   - replay `1 in J`, or `Lambda^s in J` when saturation is required;
   - pivots in `P intersect U` are nonzero by M1;
   - for every pivot in `P minus U`, replay emptiness of
     `{pentagon, pivot=0, bubble!=0}` on either the ungauged system or a globally covering
     partial gauge slice that fixes only independent M1-backed coordinates. The frozen C4
     manifest uses the latter. Bubble nondegeneracy is conservative but sound: every genuine
     category lies in it.

For the knife route the witness stores the exact elimination trace in original variable
indexing. The replayer independently rebuilds the original generators from `N`, verifies every
solitary-linear or M1-unit-binomial elimination, checks that every Laurent denominator is an M1
unit, reconstructs and hash-binds `J`, then checks the membership identity. Thus a presolve
contradiction may prove EMPTY only through the same replayed identity; the raw flag never
promotes itself.

The C4 EMPTY route may use a smaller kept-unit saturation element: proving that broader open set
empty is conservative and therefore sound. Positive enumeration cannot use that shortcut; its
Rabinowitsch witness reconstructs the images of all original M1-backed coordinates exactly.

The bounded proposer may find the identity on a generator core `K subset J`. This is sound only
in the EMPTY direction: `Lambda^s in K` implies `Lambda^s in J`. The emitted sparse cofactor row
uses indices in the **complete** generator list, the hash binds that complete list, and replay
checks the identity against every generator rebuilt from `N`. A core miss falls through to the
remaining exact routes and has no scientific meaning; a core solution says nothing about a
solution of the full ideal. Positive F-symbol enumeration, dimension, vdim, and decomposition
therefore remain full-ideal operations on every nonempty chart.

The production chart need not use the first deterministic gauge basis. Starting from the exact
independent M1 rows, the cost-aware selector admits a non-M1 row only after finding an exact
candidate for its zero stratum, then selects a full-rank complement by exact gauge-character
linear algebra. Structural one- or two-generator identities are scanned before bounded Gröbner
fallback. This selects a chart but proves no theorem: every chosen row must still emit its full
cofactor identity and independently replay. The selected complement is encoded in the main-slice
and stratum witnesses; resume rejects cross-chart or wrong-pivot files. If bounded proof-friendly
hints do not span, the route uses the deterministic exact full-rank complement and retains all of
its lower-stratum proof obligations. Only malformed configuration, exact-rank failure, or an
implementation error is `UNRESOLVED`.

Exact direct discovery currently recognizes `Lambda^s = q g` and
`g = u x`, `f = t + x h`, with `u` and `t` supported on inverted variables. The engine checks the
constructed equality before serialization, and the sparse replayer checks it again from `N`.
These paths avoid building a full Singular ideal when the two generators already supply the
identity. Full ideals remain mandatory for positive extraction and for any dimension, vdim,
decomposition, or unbounded-fallback claim.

The finite exponent ladder is likewise proposal-only. When an exact principal saturation proves a
localized ideal empty, Singular's stabilization exponent is retained and used directly to extract
`Lambda^s in I`, even when it exceeds the configured `witness_smax`. The identity and independent
replay, not the search ladder, determine admission.

The production gauge-slice route also has an exact **full-determinant toric** proposer. It works
on the complete presolved pentagon generator list and localizes at both:

- every original M1-backed 1x1 coordinate; and
- the determinant of every distinct nontrivial multiplicity-free associator block.

This is the actual fusion-category open set: an associator is an isomorphism, so retaining only
M1 nonvanishing would admit degenerate pentagon solutions. Common monomial factors may be removed
only when every removed coordinate is already a proved unit. Non-monomial determinant conditions
receive independent Rabinowitsch variables; no determinant is silently replaced by one of its
entries.

The localized unit-supported binomials are exact character equations. Smith normal form changes
their integer character coordinates, detects incompatible constants, eliminates only invariant
one coordinates, and retains every finite-torsion equation `y^d = q`; taking a radical or choosing
one root is forbidden. If the redundant binomial list would make the square left Smith
transformation pathological, the implementation selects an exact rational row basis for the
coordinate transformation and retains **every** unselected binomial as an ordinary generator.
This is an exact change of presentation, not a truncation.

After exact zero elimination, the proposer may exhaust every zero/nonzero
branch of the remaining nonunit coordinates up to the manifest-bound limit. A branch closes only
from an exact unit-monomial or character-relation contradiction at this structural stage. A
survivor may then be presented as its complete, canonically normalized localized ideal: zero
coordinates are substituted, nonzero coordinates are declared units, and only common monomial
content supported on those units is removed. A bounded Gröbner proposer may search that complete
branch ideal for `b^s = sum c_i f_i`, but only the stored exact identity closes the branch.
Any miss, excessive branch count, inapplicable structure, or checker error falls through to the
general full-ideal route; it is never itself an emptiness result.

There is a second exact closure shape when the residual branch count is too large to materialize.
An ordinary cofactor identity in the **complete transformed localized ideal** proves all coordinate
values impossible simultaneously. `toric-branch-witness@v3` records this as global membership,
not as fictitious branch enumeration. Its replay contract intentionally has
`branch_partition_exhaustive=false`, together with
`binding_global_membership_scope=true`, `global_localized_ideal_closed=true`, and a replayed
nested cofactor identity. The schema makes this route mutually exclusive with the v1/v2
exhaustive-branch route. Thus a false branch-exhaustiveness declaration is semantically correct
only when the independently reconstructed complete ideal is globally closed.

Finite-field arithmetic may reduce the support of a candidate global identity, but it is never
evidence. The fixed-prime calculation proposes only original generator columns. Those columns are
re-solved over `QQ`; the resulting exact rational identity is checked before emission and replayed
against the independently rebuilt complete transformed generator list. A bad prime, modular
accident, or incomplete proposed support can only cause a miss and fallthrough.

Routing is structure-first: a native sparse scan tries the exact one-generator and localized
two-generator cofactor patterns before any determinant construction; only a miss invokes the
full-determinant toric analysis, and only a toric survivor reaches bounded Gröbner search. A sparse
hit is reconstructed over Singular and checked as an exact identity before it becomes a candidate.
This order preserves identical replay contracts while avoiding a measured multi-fold toric-first
slowdown on rings already closed by a one-row identity. A direct miss constructs no CAS ring,
ideal, or duplicate generator list.

Here “sparse” and “Gröbner” name different axes. Sparse representation stores only nonzero
monomials and their nonzero exponents; it represents the same exact polynomial and ideal as a
dense coefficient/exponent encoding. A Gröbner basis is an inference and elimination algorithm
on that ideal, and it may itself use sparse storage while still suffering degree growth and
fill-in. The toric route avoids Gröbner search only when exact character structure plus exhaustive
branching already proves emptiness. It does not replace the full ideal for nonempty solution
enumeration.

`toric-branch-witness@v1` contains a compact recomputable structural analysis and is retained for
cases in which character arithmetic closes every branch. `toric-branch-witness@v2` additionally
embeds a `witness@v1` cofactor identity for each structural survivor. Replay independently
rebuilds the full pentagon system from `N`, checks the presolve trace, reconstructs all
associator determinants, repeats the localization, Smith reduction and exhaustive branch
partition, rebuilds each normalized surviving branch, binds its complete generator hash and
localization monomial, and checks every cofactor identity without running Gröbner search.
`EMPTY` is admitted only when the structural closures and replayed membership closures cover the
entire partition exactly once. Thus sparse storage, degree bounds, and proposer-side caching do
not weaken the proposition or add a new trusted engine.

`toric-branch-witness@v3` uses the same independently reconstructed determinants, localization,
Smith coordinates, retained torsion equations, and complete transformed generator list, but
checks one global `1 = sum c_i f_i` identity instead of materializing a branch table. Its
canonical generator hash is streamed over the byte-for-byte historical serialization; this
changes object lifetime only, not canonical ordering, digest, or proof semantics.

The typed boundary is:

- `PentagonSolved(solutions, evidence)`;
- `PentagonEmptyCandidate(evidence, proof_context)`;
- `PentagonProvedEmpty(global_proof)`;
- `PentagonUnresolved(reason, evidence)`;
- `PentagonInvalidRing(outcome, detail)`.

`ring_result@v2` permits a producer to report `pipeline_status=EMPTY` only with
`pentagon.status=PROVED_EMPTY`, global scope, an exhaustive **gauge-pivot** partition, and declared
replay/witness references. Within the main toric witness, the schema admits exactly one of two shapes:
an exhaustive v1/v2 residual-coordinate branch partition, or a v3 global membership identity in
the complete transformed localized ideal. Schema validation checks this producer envelope; it is
not an independent content replay. The general native adapter therefore returns the typed
`NOCAT_NO_INDEPENDENT_REPLAY` disposition before any event or object write and cannot mint a
no-categorification theorem. A separate content-replaying C4 adapter and writer are required but
are not yet implemented. The callable `nocat_recert` path
validates the manifest, envelope, and witness byte hashes only; its mutating harvest mode is now
disabled before any ruleset or object write. Historical NOCAT records remain audit evidence, but
final genesis must exclude or downgrade them until certificate content is independently replayed
and each admitted theorem is reminted; schema or legacy validity state alone cannot bootstrap
product authority. Their effective validity is `UNDER_REVIEW`, both the Julia
spine minter and generic spine writer reject the compact grade, and `coverage_audit` keeps this entire
admission set open in the meantime.

**2026-08-05 authority correction.** Earlier text and campaign reports described the 18 retained
EMPTY artifacts as independently replayed and the C4 harvest as closed. The current callable code
does not support that statement: it accepts arbitrary witness bytes with the declared digest and
does not reconstruct the cofactor or membership identity from those bytes. The frozen
calculations and witness files remain candidate evidence, and the six positive-counterexample
invalidations remain logically separate, but the 18 negative theorems are not current product
authority until the missing replay/remint vertical is implemented and run.

The historical upgrade is a two-phase committed campaign, not an ad-hoc sweep.
`c4_nocat_v1` remains immutable audit history for the original 24 assertions; its first frozen
wave stopped fail-closed without harvest. Exact positive F-symbol evidence later invalidated the
historical `R6_013` NOCAT assertion. An independently reconstructed tensor-closed
`Rep(D(S3))` subcategory likewise invalidated `R6_015`. The append-only validity registry
preserves both objects and binds their current `INVALIDATED` states to the exact positive evidence
bytes. A later e52 no-ingest audit produced 24 exact `R6_026` F-tables before its downstream
R4-completeness phase crossed the soft 8 GiB memory envelope and was recorded as `MEM_BUDGET`;
all 24 passed the independent fusion-category verifier. One
canonical exact table is retained as regression evidence and binds a third invalidation event.
The unfinished count or quotient cannot weaken this existential counterexample.

The later `R7_038` transition diagnostic similarly found a nonempty zero-dimensional
all-M1-localized Pentagon ideal and extracted 256 exact tables. A retained table passes both the
Julia/QQBar and Python/SymPy fusion checkers, including every associator determinant and rigidity
bubble. The diagnostic process later reached `MEM_BUDGET` while doing downstream hexagon
completeness, but that operational exit cannot weaken an already verified existential
counterexample; a fourth append-only event invalidates the historical NOCAT assertion.

The subsequent `R7_016` audit bypassed the expensive ideal route after an exact structural
recognition: its entire fusion tensor is `K_0(Rep(D_11))` for the order-22 dihedral group.
The constructive verifier rebuilds the seven representations over `Q(zeta_11)`, checks the
group law, character orthogonality, irreducible-dimension census, every tensor-character
decomposition, and all 343 target coefficients. A fifth append-only event binds that
categorification to the historical object.

The corrected `c4_nocat_v2` therefore fixes a disjoint partition: 18 active
ring/spec/N-payload identities and six exact validity-event-bound exclusions. `ops launch nocat`
scrubs ambient solver and
diagnostic variables, pins Julia and BLAS/OpenMP to one thread, snapshots `HEAD`, and runs with
ingestion disabled. The manifest also pins `stop_after_fusion_counterexample=true`; resolution
requires every active input to be N-only, and the worker stamps the corresponding audit mode.
If an exact checker proves one extracted F-table, the resulting `COUNTEREXAMPLE` fails the
all-`EMPTY` harvest barrier by construction and is retained only as correction evidence.
The R7_038 and R7_027 end-to-end regressions realize this route after one checked table out of
256 exact extractions each, with no post-Pentagon fields and respective 3.612 GiB and 4.423 GiB
peak child RSS under the reference profile.

The remaining `R7_029` transition diagnostic closes by the v3 route. Its complete transformed
localized ideal has 71 variables and 12,491 generators after exact determinant localization and
Smith-coordinate reduction. Although it has 32 residual nonunit coordinates, a replayed
23-support rational cofactor identity proves the whole ideal is the unit ideal without asserting
the \(2^{32}\) branch partition. The one-ring no-ingest pressure run finished in 123.72 seconds
at 6.177 GiB peak child RSS under the soft 8 GiB profile. The later frozen campaign first
recorded `MEM_BUDGET` at 8.132 GiB and emitted no result for this ring. A same-snapshot resume
with a 10 GiB soft envelope skipped the 17 existing terminal artifacts and recomputed only
`R7_029`, which finished with driver-recorded peak child RSS 7.839 GiB and the same exact replay
contract. The variability reinforces that 8 GiB is a pressure profile, not a scientific gate.

The historical harvest was refused unless the active 18 artifacts were present exactly once,
every witness hash, global pivot manifest, and N payload passes validation, all six excluded
targets are still bound to their current validity events, and the partition equals the historical
NOCAT set. That campaign passed its then-current envelope/hash barrier, after
which the historical writer marked all 18 active entries admitted under
`autotqft-rules@0.2`. The current authority correction at the top of this
document supersedes that admission: the consumer did not replay certificate
content, so all 18 rows are `UNDER_REVIEW` and must be reminted through the
successor profile/current-view/writer path before any product claim.
Resume uses the same snapshot and run directory. The already-running e52 snapshot still treats
`R6_026` as active, so its whole-set barrier is permanently red; it may yield audit evidence but
cannot be harvested.

The corrected v2 manifest also pins deterministic 120,000 queue-pop budgets for the initial and
fallback presolve passes, calibrated after `R7_029` passed 100,000 pops before its exact fixpoint.
Each stopped prefix is still an exact replayable transformation; the pop count selects a
reproducible proposal state, while the wall-clock limit remains only a host-protection backstop.
Neither 120,000 nor any future calibration is a completeness bound, and any downstream miss must
continue to a general exact route or remain explicitly unresolved. Setting either
presolve limit to zero disables it; this changes proposer cost only.

## Exact-theory reference-machine pressure profile

Exact-symbolic theory stations are designed under a soft 8 GiB physical-RAM reference profile.
This is a diagnostic for algorithmic time/space complexity, representation,
and object-lifetime quality. It is not an optimization objective or a hard
scientific gate:

- investigate asymptotic time and space, repeated work, and explosive branching before
  treating high RSS as an isolated memory-management problem;
- prefer Pareto improvements in wall time and peak RSS; do not accept a substantial stable
  slowdown for a small memory saving;
- remove dense sparse-data encodings, repeated full systems, quadratic queues, and overlapping
  proposal/replay working sets before considering time-for-space exchanges;
- use one exact worker and one within-worker thread as the baseline; admit additional ring
   processes only from measured per-worker-process-tree RSS and a host reserve;
- leave measured host headroom when practical and record both time and memory;
  no RSS band is an implementation target or acceptance condition;
- keep operational watchdog limits host- and campaign-specific. A resource kill is a resumable
   verdict, never evidence about the mathematical claim. The portable watchdog uses a
   conservative sum of sampled RSS across the Julia worker and all observed Singular
   descendants; fork-shared pages may therefore be counted more than once. This deliberate
   host-protection bias is operational only, can be overridden or disabled for a governed
   retry, and cannot narrow a theorem or turn a resource stop into a negative result;
- treat wall-clock limits the same way: a positive per-item limit is an optional
  host-protection watchdog, while `--budget 0` disables it. A campaign may keep
  isolation, resume, and exact admission without imposing an arbitrary deadline.

`ops campaign resume` therefore accepts explicit budget, job-count, and memory-envelope
overrides while preserving the same frozen code snapshot and run directory. Omitted flags inherit
the registered values; `--budget 0` disables the wall-clock limit and
`--mem-envelope-gb 0` disables the soft memory watchdog. These are operational
escalation mechanisms for `TIMEOUT_BUDGET` and `MEM_BUDGET`, not ways to alter
theorem scope or proof admission.

Observability must remain lower-order work. Resource watchdog samples update
current and peak state in memory and persist only terminal summaries. The S2
driver drains child output through a pipe and retains only a bounded diagnostic
tail in memory. It does not persist algebraic inner-loop or per-sample RSS
events.

This numeric reference applies only to the theory-side exact-symbolic pipeline. Numerical
realization tasks, including exact diagonalization and tensor networks, declare separate resource
profiles from Hilbert-space dimension, sparsity, target eigenpairs, bond dimension, precision, and
hardware backend. They inherit the general correctness, isolation, telemetry, and admission rules,
not the 8 GiB number.

The 8 GiB profile is specifically a development pressure test. Once the theory
rules, algorithms and source contracts are frozen for the final clean-room
regeneration and three-external-database validation, the campaign default
relaxes or disables that envelope. The final phase continues to record peak RSS,
worker counts and host stops, but it prioritizes completing the unchanged exact
validation contract over further nonessential memory tuning.

## Modes

- **production**: search `N` in; no recognition station anywhere (solver output is born exact);
  every product entry self-justified by our chain, `f_r_origin=solver`.
- **answer-key**: external numerics -> recognition -> exact comparison against our own results;
  everything lands in the **validation annex** (union ledger, grade fixtures, reports), never the
  product DB. Its artifacts are typed as either immutable external-source
  capture or validation-derived reconstruction; the latter links to, but never
  mutates or backfills, the former.

## Parallelism (agreed rules, 2026-07-20)

**The rules are GENERAL — stated in execution-model terms, independent of any particular DB's
structure, any particular stage, and of the theory/realization split.** Current drivers are
INSTANTIATIONS of these rules and must cite this section; new structures (multiplicity lanes,
the realization side's tensor-network jobs, future external DBs, the search enumerator) get new
instantiations of the SAME rules, never new rules.

**Priority order (lead's ruling): scientific correctness strictly dominates runtime,
memory, and throughput; these are not weighted trade-offs.** An optimization may preserve
or strengthen the scientific contract, never narrow it. Resource exhaustion remains an
operational outcome, not a reason to lower the evidence bar. Parallel execution runs ONLY
through committed rule-embodying machinery — never ad-hoc per-occasion orchestration. The
project-wide owner is [Project principles](../PROJECT_CONSTITUTION.md).

The general rules:

1. **Parallel unit = dependency-DAG independence.** Two work items may run concurrently iff
   neither consumes the other's outputs and they share no mutable state. The DAG — not any
   corpus's file layout — defines the unit.
2. **Serial unit = trust edges.** A proposal is consumable downstream only after its
   certification; certificates ARE the DAG edges. (Verify-before-consume, whatever the layers
   of the profile at hand are.)
3. **Isolation grain = evidence, not assumption.** Any engine with global mutable state gets
   OS-process isolation (Singular's kernel today; any future CAS or TN library is analyzed the
   same way before threading is ever considered).
4. **Partition safety.** Disjoint + exhaustive partition of the work set, asserted BEFORE
   launch; at merge, every item's result present EXACTLY once (overlap = hard error, missing
   coverage = hard error); failed workers name themselves; partial artifacts survive.
5. **Set-level operations are barriers.** Any statement quantifying over a whole set
   (completeness certificates, class partitions, dedup, ledgers, reports) waits for its full
   input set.
6. **Ordered mutable sinks have a single writer.** Append-only logs / seq-numbered stores are
   written by one serialized writer; workers produce immutable artifacts only.
7. **Determinism.** Results must be invariant under chunking choice, scheduling order, and
   worker count; anything order-dependent is canonicalized before emission.
8. **Boundary contracts.** Every parallel boundary passes schema validation, exactly like every
   serial one.
9. **Stations are BORN parallel (with explicit resource policy).** A new
   mechanical station that sweeps a corpus (mint, certify, replay, classify,
   ...) is implemented against the committed campaign driver from its FIRST
   full run — per-item process isolation, an explicit optional per-item
   wall-clock limit, resume markers, fragment sinks, and single-writer merge.
   A zero time limit means disabled, not ungoverned: process identity, host
   safety, resume, and terminal accounting remain mandatory. A bare serial
   sweep is permitted only as a smoke test
   on validation-scale inputs; launching one against a full corpus is a rule violation, not a
   shortcut. (Observed failure that fixed this rule: the first spine mint ran serial with no
   isolation, no progress visibility, and no resume marker, and one ring ground
   a single core for about two hours.) The construction
   plan names each step's execution harness EXPLICITLY — "which driver" is part of the design,
   never an at-launch improvisation.
9a. **Memory is an explicit host-protection resource, like wall-clock.** During
   algorithm-development pressure runs, each campaign class may carry a
   per-worker-process-tree RSS envelope from its own telemetry; admission sets
   jobs = min(cpu rule, floor((total RAM - system reserve) / envelope)); workers get a GC
   heap-size hint; and the driver's WATCHDOG samples the aggregate RSS of each Julia worker
   and its exact-engine descendants -- a tree breaching its
   envelope is killed into an honest, resumable MEM_BUDGET row (the TIMEOUT lane's sibling;
   solo retry with the full-machine envelope), and a breached global available-memory floor
   PAUSES admission, never kills. Forced by the 2026-07-22 OOM crash that took the whole
   machine and every running campaign with it: a global catastrophe becomes a per-item named
   verdict. A zero envelope disables this soft diagnostic, particularly for
   final validation, while ordinary host-safety controls and telemetry remain.
9b. **A step "closes" at its QUANTIFIED claim, counted in the finest unit.** "29/30
   rings" hid 19.3% entry-level spine coverage (one ring held 81% of all entries). Progress
   accounting uses the deliverable's own quantifier -- entries, not containers -- and a step
   with ANY residue stays OPEN; residues move to named walls but never flip the step's state.
   Accounting green is necessary but not sufficient: resource-stopped and other
   named-deferred items remain scientific obligations, and whole-set closure requires
   their count to be zero.
10. **Campaign isolation.** Long-running campaigns launch from CODE SNAPSHOTS pinned to a commit
   (`git archive <sha>`), never from the mutable working tree — a multi-phase campaign's later
   phases start fresh processes that would otherwise load mid-edit code, silently mixing two code
   versions inside one evidence artifact. Environment mutation (any package operation) happens
   only in campaign-free windows, and only on OVERLAY copies of the env (the production
   Project/Manifest never mutates while anything runs under it). Output files are exclusive to
   one campaign generation: on relaunch, the previous detached process group, including every
   exact-worker descendant, is confirmed dead before a results file is reused, and a
   mixed-generation file is truncated, never merged. Stop/kill acts on that validated process
   group; signalling only the Python leader can orphan a Julia worker and is forbidden.
   Every campaign artifact records the code snapshot's commit sha. The governed
   positive-strata launcher additionally compares every regular file and
   executable bit under the extracted `prototype/` tree with that commit,
   binds the Git tree object into every result row, requires the exact ordered
   manifest spec set, and rejects a result sink carrying another generation or
   input binding before resume.
   HOST-SIDE ADDENDUM (2026-07-21, empirically forced): the agent host's task tree reaps
   long-running background tasks on events unrelated to the task (observed: 16-min tasks
   killed while a 3.4h sibling completed; no OS memory kills logged). Campaigns expected to
   run beyond ~10 minutes therefore launch DETACHED from the host task tree (nohup/setsid,
   reparented to init) with a re-armable sentinel for self-monitoring; host-tree background
   tasks are for short jobs only. The resume machinery (markers, exclusive sinks) makes any
   surviving kill a bounded single-item loss, never a campaign loss.

Current instantiations (examples, not the rules): the categorification ladder's parallel unit is
`object × branch` with the trust chain serial within a branch (rules 1–2); R4/gauge-class are
within-ring barriers (rule 5); `ring_pipeline --jobs` = ring-grain worker pool with a serialized
ingest tail (rules 3, 6); `prototype/verify_parallel.py` + `merge_verdicts.py` = partitioned
batch classify with coverage-checked merge (rule 4).

## The autonomy loop and the only human gates

Final coupling: the search enumerator may read only a **released current
frontier** to choose its next proposals — search -> intake -> exact receipts ->
admission/current assembly -> guarded product head -> search. Legacy debug-KB
rows may be used only by an explicitly historical calibration/migration lane;
they cannot silently become the frontier. Anomalies flag-and-continue into
quarantine; the pipeline never halts for a human. Exactly two gates live
OUTSIDE the data path:

1. **rule/semantics evolution** — human-gated, version-stamped; the pipeline never silently
   changes its own judgment criteria;
2. **genesis/activation** — empty-state successor assembly followed by atomic
   publication of the complete frozen current head. The legacy debug KB may be
   reconciled as migration evidence, but is never promoted directly.

## Stations (mathematical/debug chain built; product authority still open)

| station | code |
| --- | --- |
| intake schema gate | `prototype/db_schema.py` (compatibility-only legacy spec@v1/v2, accepted exact-root spec@v3, verdicts@v1) |
| rung-0 based-ring gate | `prototype/jl/src/Verify.jl` `verify_based_ring` (+ fail-closed in both solvers) |
| pentagon solver | `prototype/jl/src/Solve.jl` `solve_pentagon` |
| F certification | `Verify.verify_fusion_category` (rung 0 + pentagon + M1) |
| hexagon solver | `Solve.solve_hexagon` (exact Laurent-character contradiction prepass; small-cyclotomic routing tier plus general exact embedded primitive-field fallback over the same complete ideal) |
| R certification + classifier | `Verify.verify_modular` and parent-bound `Verify.verify_modular_children` (same exact type lattice, ADR 0011; process-local fusion-proof reuse only) |
| strict braided independent replay | `prototype/jl/braided_result_replay.jl` (current multiplicity-free N-only lane; all F/R specs, F atlas, field/count witnesses, terminal rows, F and joint quotients, after Python contract validation) |
| R4 completeness | `Solve.pentagon_completeness` (in-process vdim / radical) |
| R3 gauge/orbit identity | `prototype/jl/src/GaugeClasses.jl` (kernel invariants, orbits) |
| historical R5/debug assembly | `prototype/kb_assemble.py` (compatibility-only; public mutation refuses) |
| producer-result replay / historical storage | `prototype/kb_ingest.py` (exact replay is retained, but positive and NOCAT product minting refuse; successor guarded writer open) |
| historical short-spine migration mechanics | `prototype/kb_spine.py` (compatibility-only; public mutation refuses; routing is not admission) |
| product admission/current-view/write | **not released**: content-closed local receipts + exact C7 membership + release admission + current-scope assembly + one atomic guarded writer required |
| ledger / report | `prototype/union_ledger.py`, `prototype/gen_verifier_report.py` |
| batch envelope | `prototype/jl/verify_batch.jl` (verdicts@v1) |

## The orchestrator — built; standing execution targets

`ring_pipeline`: one command running the loop body above with a killable per-ring process
budget, stage heartbeats, quarantine, idempotent resume, and native JSONL artifacts at the
durable boundaries. The C4 bounded Gröbner proposer additionally runs in a forked Singular
child under a manifest-bound operational deadline; expiry destroys only that proposal and
continues to the general exact fallback. The outer watchdog accounts for the Julia worker and
its descendants, and both memory and ring-time stops clean the exact worker tree.

This is one deliberately isolated optional stage, **not** a generic per-stage-budget
framework. Other Singular calls can still consume the remaining ring budget. Heartbeats for
those calls remain diagnostic telemetry, and no document or campaign may describe the whole
pipeline as having per-stage budgets. Any further optional proposer that must fall through to
a general exact route needs the same child-process boundary. The first real campaign execution happened on `FR_7_1_2_12`
(N-only intake; honest TIMEOUT at budget, resumable — and the run that established corpus
finding #2's constructive-truth lane); the standing execution targets are the answer-key
adapters and the E2E clean-room replay (#45).
