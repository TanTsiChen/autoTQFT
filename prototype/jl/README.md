# Julia/Oscar verifier

The finite-group exact constructors now accept `Rep(S3)`, order-22
`Rep(D11)`, `Rep(D20)`, `Rep(D26)`, and `Rep(Dic5)` through
`finite_group_scalar_rep_category_generate.jl`; the first two, together with
the existing matrix `Rep(A4)` constructor, are consumed by the Python GAP
complete-category proposal adapter. That fixed S3/D11/A4 control materializes
complete exact `N/F/R` and passes the ordinary scalar/matrix verifier routes.
It does not make GAP a verifier or a generic solver, and all higher authorities
remain false. See [ADR 0051](../../docs/decisions/0051-complete-category-proposal-portfolio-and-rapid-verified-search.md)
and the [2026-08-27 repository baseline audit](../../docs/reports/repository-science-code-and-documentation-audit-2026-08-27.md).

The [2026-08-28 whole-repository language/backend audit](../../docs/reports/python-julia-native-backend-architecture-audit-2026-08-28.md)
and accepted [ADR 0052](../../docs/decisions/0052-python-first-control-plane-and-native-exact-backend-boundaries.md)
place future search, campaign, resume, and reporting control in Python by
default while retaining qualified Julia/Nemo/Singular/Hecke kernels behind a
narrow cross-language process boundary.  The decision orders solver migration
before the canonical verifier and does not authorize deleting or translating
this tree by file count. The first selected v2 proposal consumer now uses
`../backends/julia_process.py` only for configured command construction; the
Julia exact driver and all caller-owned scientific semantics remain unchanged.

The exact-arithmetic verifier engine. Chosen over sympy/Sage after a layered benchmark: building a
primitive-element number field for the degree≥3 F-symbol frontier stalls in BOTH sympy
(`primitive_element`) and Sage (`number_field_elements_from_algebraics`) at >200s, while Hecke's
`compositum` builds it in ~0.5s and Nemo/Calcium `QQBar` decides `iszero` exactly. The SOLVER
lane is untrusted (propose/verify); the checker (`src/Verify.jl`) is the exact core whose
verdicts are the trusted E2 lane (ADR 0012); Lean stays the E4 apex; sympy is kept as an
independent E3 cross-check.
Driven from the Python lane by `ring_pipeline.py` / `verify_parallel.py` (contracts: `../schemas/`).

The released/frozen Layer37--85 readers below remain point-in-time archive
validators. `src/ScalarA1ReleaseIndependentCurrent88Replay.jl` is the separate
flat-current successor. Its 88-profile observation is captured, but full replay
currently fails closed at the later release-route source-inventory projection.
The additive reader validates one real relation, all four retained current
admission receipts, and all four real admission manifests with exact flat-
current Runtime/components, closed dependency DAGs, accounting, and typed
occurrences. Frozen Layer80 rejects the flat-current provenance profiles in a
route source inventory. This is a current-reader integration defect, not a
Julia category-algebra verdict; add a current-aware route validator without
loosening exact profile checks or editing any frozen reader.
See [ROADMAP section 5](../../docs/ROADMAP.md) for current status and the
[2026-08-27 repository baseline audit](../../docs/reports/repository-science-code-and-documentation-audit-2026-08-27.md)
for its point-in-time evidence.

## Files
- `src/Exact.jl` — algebraic-number core: new `spec@v3` values use a primitive
  irreducible integer minimal polynomial plus an exact public root-order index;
  `serialize_qqbar` emits that identity without a numerical selector, while
  legacy v1/v2 numeric selectors remain fail-closed compatibility inputs only.
- `src/ScalarA1ReleaseIndependentCurrent88Replay.jl` — composes the current
  88-profile registry and flat-current bindings. It has no terminal receipt
  while the exact release-route/current source-inventory projection remains.
  Its additive manifest validator independently reconstructs four real
  manifests with record counts `[1,1,2,2]`, dependency-edge counts
  `[0,0,1,1]`, six typed occurrences, and two dependency edges. The next
  additive route-manifest dispatch must preserve exact flat-current provenance
  rather than treating a historical profile set as semantic compatibility.
- `src/ScalarA1ReleaseIndependentLayer37Replay.jl`,
  `src/ScalarA1ReleaseIndependentLayer49Replay.jl`,
  `src/ScalarA1ReleaseIndependentLayer58Replay.jl`,
  `src/ScalarA1ReleaseIndependentLayer62Replay.jl`,
  `src/ScalarA1ReleaseIndependentLayer66Replay.jl`,
  `src/ScalarA1ReleaseIndependentLayer70Replay.jl`,
  `src/ScalarA1ReleaseIndependentLayer80Replay.jl`,
  `src/ScalarA1ReleaseIndependentLayer83Replay.jl`, and
  `src/ScalarA1ReleaseIndependentLayer85Replay.jl` — additive independent
  readers for the fixed terminal scalar/A1 release graph. They preserve every
  predecessor and reconstruct profiles 31--37, 38--49, 50--58, 59--62,
  63--66, 67--70, 71--80, 81--83, and 84--85 respectively. Layer 49 covers
  complete N/F/R logical-coordinate
  universes, deterministic transports, C6 wrapper/F-parent joins, and
  primary/C6 assurance joins. Layer 58 covers native N/context records,
  candidate admission, compatibility roots, and resolved F/R claim joins, and
  independently recomputes the exact based-ring axioms, canonical based ring,
  and complete finite `Aut(N)` action. Layer 62 covers exact
  presentation-candidate admission, Runtime-v20 source bindings, and
  route-local F-to-R parent chains. Layer 66 reconstructs candidate SP2
  membership and exact R-to-F identity parents. Layer 70 validates the
  archived independent-C7 source closure, proves complete saturated kernels,
  exactly reevaluates all invariant monomials, and remints all four retained
  multiplicity-free SP2 envelopes. Layer 80 independently checks the
  two route-local source closures, rebuilds four canonical specs, preserves
  pure membership propositions, separately replays their assurance joins, and
  partitions only the supplied two-member R scope. Layer 83 rebinds
  the qualification Runtime's selected archived sources and reconstructs
  exact candidate assurance coverage for the retained pair and partition
  without claiming fresh release or released qualification. Layer 85
  reconstructs complete route-local proposal-origin ownership, joins each
  selected proposal to its membership/C7/presentation evidence, and proves a
  bijective four-obligation F/R partition cover while keeping proposal origin
  operational rather than scientific construction provenance. Their
  persisted receipts
  bind exact 904/822, 928/1,557, 951/1,905, 960/2,212, 973/2,552, 983/2,966,
  1,007/6,173, 1,010/6,579, and 1,015/6,639
  artifact/occurrence projections. The
  49-profile reader validates archived C6 mathematical receipts but does not
  rerun C6 and remains multiplicity-free-only; the 58-profile reader validates
  retained E3 evidence but does not replay LRAT or F/R category algebra. The
  terminal graph has no layer-62 admission-manifest instance, which the
  layer-62 receipt records explicitly rather than treating as vacuous
  evidence. None
  grants release or scientific authority; the layer-70 and layer-80 readers are
  explicitly not multiplicity-bearing `equivalence@v2` evidence, and the
  layer-80 reader is not assurance qualification, origin support, current-scope
  closure, census completeness, or global uniqueness. The layer-83 reader
  validates candidate support coverage only; its external loader bootstrap, independent
  source-inventory completeness, package/trust, fresh release, origin support,
  and every authority remain open. The layer-85 reader closes the terminal
  profile projection but not ADR-0043 four-closure equality, released origin support,
  scientific construction provenance, packaging, trust, fresh release, or any
  authority.
- `src/Verify.jl` — the checker ladder (pentagon → hexagon → modular, exact over `QQBar`) + the MODULAR CLASSIFIER of ADR 0011 — type lattice, categorical dims, pseudo-unitarity flag. Its matrix lane checks complete multiplicity pentagons and both complete matrix hexagons under the source-row/target-column R convention. It also contains the proposed, non-product-authoritative exact pivotal/spherical, balancing/ribbon, and compatible-unitary metric child predicates from ADR 0022; these predicates require a separately verified parent binding before any future DB admission. The metric checker uses complete positive fusion-space coordinate metrics and all F/R isometry equations, not Euclidean unitarity in the presented gauge.
- `src/CyclicNearGroupCuntzCategory.jl`,
  `src/CyclicNearGroupInvariantTarget.jl`, and
  `src/CyclicNearGroupInvariantArtifact.jl` implement the exact cyclic
  `Z_n+n` low-dimensional-invariant route. The target enumerator derives every
  declared pairing/`a`/`c` branch and exposes the common exact `b` residual
  denominator; it contains no `b` solution or category coordinates. A complete
  exact invariant artifact may then enter the Cuntz-to-complete-F compiler,
  after which the ordinary matrix verifier must still prove every pentagon.
  `cyclic_near_group_equation_target_generate.jl` freezes a fresh target with
  pairing-parameter progress, and
  `cyclic_near_group_equation_target_replay.jl` re-derives it in a fresh
  process. The committed `Z5+5` calibration and `Z14+14` blind-discovery
  targets select no proposal method and grant no category, equivalence,
  comparison, novelty, or lifecycle authority.
- `src/CyclicNearGroupCorollary5Equivalence.jl` is a bounded exact theorem
  kernel over two already validated cyclic near-group invariant artifacts.  It
  exhausts the finite unit group of `Z_n` and compares the Corollary-5
  `c`/pairing/`a`/`b` tuple exactly.  The focused `Z3+3` controls cover a
  positive automorphism orbit, exact separation of the conjugate branch,
  replay, malformed input, and tamper rejection.  The result remains
  invariant-pair evidence only; it is not yet wired into the Z5 selected-pair
  planner and owns no compiled-F validity, category-v2 identity, quotient, or
  lifecycle authority.
- `src/CyclicNearGroupSeedExactification.jl`,
  `src/CyclicNearGroupSeedProposal.jl`,
  `src/CyclicNearGroupSeedExperimentArtifact.jl`, and
  `src/CyclicNearGroupSeedEvaluation.jl` implement the bounded proposal edge
  of that route. The current `Z5+5` plan freezes 12 branches, four mechanical
  and four LLM-guided polar seed slots per branch, zero feedback rounds, and
  one common numerical, exactification, compiler, and verifier budget. The
  clean-context LLM response remains absent. Once it is supplied from a
  separately controlled context,
  `cyclic_near_group_seed_llm_proposal_import.jl TARGET PLAN RESPONSE
  FRESH_PROPOSAL` accepts only its complete ordered 12-by-4 polar-seed payload
  and delegates proposal IDs, firewall fields, and false authorities to the
  existing proposal builder. The importer executes no solver or verifier and
  cannot mechanically attest that the producing context was clean; its fresh
  output remains an untrusted proposal. The immutable mechanical
  seed-to-exact run has returned all 48 external-work checkpoints; its
  current-checker inventory retains 23 exact occurrences under 10 distinct
  exact-coordinate keys. All ten representatives now have complete F outputs
  and fresh exact general-matrix fusion-category verdicts; their selected
  category-equivalence partition, external comparison, and novelty remain
  open. Generate/replay
  the frozen plan with
  `cyclic_near_group_seed_calibration_generate.jl` and
  `cyclic_near_group_seed_calibration_replay.jl`. Run the numerical-to-exact
  stage with `cyclic_near_group_seed_evaluation.jl start ... OUTDIR [COUNT]`
  and continue the identical run with `resume ... OUTDIR [COUNT]`. `OUTDIR`
  must be an external ephemeral work root. Recovery skips only complete,
  deeply reopened seed-to-exact slot checkpoints under identical target,
  plan, proposal, engine-source, Project/Manifest, and Julia runtime bindings.
  It never serializes partial Newton state and never accepts complete F,
  verified-category, published, or database artifacts as resume inputs. A
  reconstructed exact invariant remains compiler input, not a category; the
  complete F compiler and general matrix pentagon verifier are still required.
- `src/CyclicNearGroupSeedSurvivorInventory.jl` implements the downstream,
  non-resume handoff from a complete 48-slot arm to complete-F compilation.
  `cyclic_near_group_seed_survivor_inventory.jl TARGET PLAN PROPOSAL
  COMPLETED_EVALUATION_ROOT FRESH_INVENTORY` first reopens every checkpoint and
  reruns the current exact invariant checker. It preserves every successful
  slot occurrence while selecting the lowest-ordinal representative for each
  equal complete exact-invariant coordinate tuple. This coalesces only
  identical compiler inputs; the coordinate key is not category identity or
  equivalence. The inventory embeds no complete F, verifier result, negative,
  external comparison, novelty, admission, release, writer, or product claim.
  Run `cyclic_near_group_seed_survivor_inventory_test.jl` for the focused
  complete-denominator, grouping, replay, mutation, and missing-slot controls.
- `src/CyclicNearGroupSeedSurvivorCompilation.jl` consumes exactly one selected
  survivor and writes `spec.json` plus a last-written `compilation.json` receipt
  into a fresh external output root. Run
  `cyclic_near_group_seed_survivor_compile.jl INVENTORY SURVIVOR_ORDINAL
  FRESH_OUTPUT_ROOT` only from a clean immutable checkout. The compiler checks
  the full cyclic near-group N table and derives complete F-coordinate coverage
  directly from N; its coordinate serialization is progress-counted. An
  aggregate exact-operation progress phase spans every F block rather than
  observing only blocks above a path-dimension cutoff; `Z5+5` has 3,281 such
  Gram/path work units in addition to its 750 outer blocks. These are exact
  operation counts, not estimates of equal wall-time work. An
  interrupted or incomplete root is retained only as diagnostics and must be
  rerun at a new root. The receipt is not resume state and grants no category
  validity or identity; a separate fresh general matrix-pentagon verification
  remains mandatory. Run
  `cyclic_near_group_seed_survivor_compilation_test.jl` for the generic exact
  compiler, canonical-byte, complete-coordinate, and mutation controls.
- `cyclic_near_group_seed_survivor_compilation_replay.jl` reopens one completed
  compiler root, reruns its selected exact invariant under the current checker,
  and checks the complete N/F coverage before any verifier process starts.
  `../cyclic_near_group_seed_survivor_verification.py COMPILATION_ROOT
  INVENTORY SURVIVOR_ORDINAL FRESH_OUTPUT_ROOT` then delegates the complete
  fusion-only spec to the existing ADR-0039 exact matrix object executor. It
  retains the entire typed receipt artifact closure plus the inventory,
  compilation receipt, and replay summary, writes all artifacts before its
  root, and treats a non-PROVED outcome as terminal evidence rather than a
  negative existence or search-completeness result. The completed compilation
  is an immutable pipeline input, not resume state; partial verifier state is
  neither persisted nor reused. This transport bundle is not CR-1 admission,
  category identity, equivalence, novelty, release, writer, or product state.
  Run `../cyclic_near_group_seed_survivor_verification_test.py` for the genuine-
  multiplicity receipt-closure, root-last reopen, and mutation controls.
  The first real `Z5+5` survivor has passed all 61,250 matrix pentagon
  predicates under this route. Its complete fusion-only presentation is a
  proved valid object at the receipt's scoped proposition, not a distinct or
  novel category and not an admitted product record.
- `../cyclic_near_group_seed_survivor_equivalence.py LEFT_VERIFICATION_ROOT
  RIGHT_VERIFICATION_ROOT FRESH_OUTPUT_ROOT` reopens two complete positive
  survivor-verification closures, exports their proved-parent rows through the
  existing frozen-family gate, and delegates the one-pair proposition to the
  existing full-matrix C7 executor. It retains both source closures and the
  complete pair receipt closure, then publishes its root last. Interrupted
  pair state is neither persisted nor reused. A terminal result decides only
  that exact pair; it is not a global quotient, stable category identity,
  external comparison, novelty, admission, release, writer, or product record.
  Run `../cyclic_near_group_seed_survivor_equivalence_test.py` for genuine-
  multiplicity positive-parent export, direct exact gauge replay, physical
  closure, mutation, duplicate-subject, and interruption controls.
- `scientific_symmetry_primary_subject_bound_local_validity_driver.jl` and
  `symmetry_a1_primary_sp2_bound.jl` check the A1 level-1--4 constructor's
  losslessly transported N/F/R subjects, fresh F-before-dependent-R local
  validity, and primary SP2 membership. The separately implemented
  `scientific_causal_family_independent_c6_driver.jl` rebuilds dense N and
  evaluates every F pentagon and parent-dependent R hexagon for each member;
  one Julia process amortizes startup but no result is shared between
  propositions. A candidate two-path C6 assurance join now binds these paths
  at the exact subject/receipt/runtime/implementation/inventory boundary and
  poison controls prove it reruns no category algebra. Independent C7 now
  passes at strict candidate scope for the four A1 members of ranks 2--5: its
  separate implementation replays all eight F/R C7 identities, closes all six
  unordered cross-member pairs by simple-object-rank cardinality obstruction,
  and recovers the unique level-1 full-category cross-path. It grants no family
  or category census. The final current-byte integration passed in 339.21
  seconds and independent code re-audit found no P0/P1 defect; the timing is an
  observation, not a limit. These four A1 members now compose with two
  category-coordinate siblings into the exact authority-free six-member
  qualification, package, common-writer traversal, and ADR-0050 two-clean
  comparison. Released identity/admission, edge adequacy, trust, activation,
  and product authority remain open.
- `scientific_local_verification_batch_driver.jl` is the shared-process
  execution adapter for one immutable homogeneous proposal batch. It reuses
  only exact C1 under the full N-domain key; each presentation still receives
  its complete C4 or parent-bound C5 evaluation. A generic backend exception
  invalidates the whole process, while typed input/capability failures remain
  item-local. This adapter supplies no independent, set, equivalence, identity,
  admission, writer, release, or product authority.
- `src/MatrixFusionScheme.jl` — the no-configured-truncation strict-unit
  symbolic fusion scheme for arbitrary host-addressable multiplicities. It
  creates every matrix F
  coordinate and every pentagon equation, adjoins complete two-sided inverse
  matrices for all associator blocks, and adjoins every duality-bubble inverse.
  This is an exact affine presentation of the determinant- and
  rigidity-localized scheme, not a gauge slice, solver, or D3.4 quotient.
  Unaddressable indices produce a typed, nonterminal capability residual
  before construction; they are never clipped or treated as mathematical
  rejection.
- `src/Solve.jl` — typed pentagon outcomes, C4 global no-completion admission, triang.lib
  fallback, exact hexagons over a small-cyclotomic route plus a general
  embedded primitive-field fallback, and R4 completeness. Engine lanes: opt-in msolve engine
  (`AUTOTQFT_PENTAGON_ENGINE=msolve` — the untrusted proposer lane) and the presolve knife lane
  with its env knobs (`AUTOTQFT_PENTAGON_PRESOLVE`, `AUTOTQFT_PRESOLVE_BUDGET`,
  `AUTOTQFT_PRESOLVE_UNITS`, `AUTOTQFT_MSOLVE_DRYRUN`, `AUTOTQFT_PRESOLVE_STATS_ONLY`).
  It also contains the proposal-only complete Smith extractor for raw pivotal and balancing
  character solutions; the independent checker in `Verify.jl` recomputes relations, the Smith
  index, every assignment, distinctness, and the exact count.
- `src/Enumerate.jl` — the L0 ring enumerator (docs/design/ring-enumerator.md): proposes the exact
  multiplicity-free rank-\(n\) list, one canonical representative per isomorphism class, with
  Aut(N), deterministic prefix partitions, and single-subtree enumeration.
- `src/L0Exhaustion.jl` + `l0_exhaustion_campaign.jl` — proposal-only durable L0
  plan/subtree/index/replay contracts. Completed subtrees are immutable and canonical,
  interruption is losslessly resumable, a positive operational subtree stop remains
  `PARTIAL_NONTERMINAL`, and only a fresh exact cover/leaf replay may emit
  `REPLAYED_EXHAUSTION`. `l0_exhaustion_test.jl` covers resume, byte idempotence, prefix-depth
  invariance, and tamper rejection. The contract is not release evidence until a clean frozen
  snapshot reruns and freshly replays ranks 1--7.
- `src/Presolve.jl` — the W1 structural-elimination knife: exact, bijective solitary-linear-term eliminations (vdim-preserving) iterated to fixpoint over sparse monomials BEFORE any engine sees the system.
- `src/MSolveEngine.jl` — msolve (F4 + FGLM rational parametrization) as an UNTRUSTED alternative 0-dim solver behind the same certify gates; pure subprocess + parse (`MSOLVE_BIN` env-located), all trust decisions stay in Solve.jl.
- `src/SparsePoly.jl` — the replayer's minimal exact multivariate polynomial layer (own monomial order, division, S-polynomials, standard-monomial count); the witness replay chain touches no Groebner engine.
- `src/Spine.jl` — the historical candidate-orbit/identity machinery (legacy ADR 0016 D5/D7), shared by `spine_mint.jl` and `spine_edges.jl`. Its routing and JSONL output grant no category admission, current-view, or product authority; public short-spine mutation is compatibility-only.
- `src/RefinementArtifacts.jl`, `refinement_artifact_writer.jl`, and
  `refinement_artifact_replay.jl` — proposal-only scalar ADR 0022 persistence.
  They require a complete exact scalar `spec@v3` parent that passes the full
  F/R checkers, reconstruct every pivotal and balanced Smith solution, replay
  both exact parent-stabilizer quotients and lineage descent, and bind
  canonical ADR 0023 parent/child/lineage/completeness envelopes. Fresh replay
  rebuilds and canonical-byte compares the whole bundle from the embedded
  parent. This same-core replay is not advertised as an independent
  mathematical implementation and cannot write the product KB.
- `src/Witness.jl` — replayable completeness witnesses (witness@v1): untrusted Singular-side emitter (cofactor lifts) + the trusted SparsePolys-side replayer checks (G ⊂ I, I ⊂ ⟨G⟩, Buchberger, the combinatorial claim).
- `src/GaugeClasses.jl` — kernel-invariant gauge classes and orbits. Its proposed
  multiplicity-free refinement lane computes the exact F-only or joint F/R parent stabilizer
  inside `Aut(N)`, acts on every complete label-scalar child, and independently replays all
  membership edges. Its matrix lane can replay one supplied exact positive
  `Aut(N)`-then-product-`GL` parent witness and can normalize a full gauge to
  its strict-unit representative by an exact scalar coboundary. It cannot
  decide nonmembership or replace the open D3.4 invariant-ring quotient.
- `verify_batch.jl` — verify every spec in a directory (used by `../db_verify_julia.py`).
- `witness_replay.jl` — the replay station: sweep a campaign's emitted witness@v1 files and replay EVERY one engine-free through the SparsePolys chain (rows via `RESULTS_JSONL`; exit 1 on any failed replay).
- `braided_result_replay.jl` — independently replay one strict
  multiplicity-free N-only `ring_result@v2`: reload and reverify every emitted
  F/R spec, replay the full F atlas and every hexagon field/count witness, and
  reconstruct the F-only plus joint `(F,R)` Aut(N)-by-Gauge membership
  partitions. Campaign admission runs `db_schema.validate_ring_result` first
  and then this fresh-process exact replay; neither check substitutes for the
  other. `../rank_one_braided_replay_test.py` exercises this producer/replayer
  seam and the fail-closed supplied-data completeness-request boundary.
- `src/CanonicalIdentity.jl` with `../canonical_identity.py`, the shared
  fixture, and the two language tests — proposal-only ADR 0023 exact canonical
  bytes, strict duplicate-key-rejecting exact-JSON parsing, full
  domain-separated SHA-256 identities, canonical-byte idempotence, and
  no-overwrite equal-address collision quarantine for temporary spine/event
  ingestion. It does not yet replace released spine/event IDs.
- `ring_runner.jl` — one ring end-to-end in process (rung-0 gate → verify present layers → solve missing layers → classify) → one `ring_result@v2` artifact.
- `hexagon_driver.jl` — per F-table spec, solve both hexagons, classify each braiding, report the derived twist fingerprint.
- `r4_certify.jl` — certify the solver's extracted count against the gauge-fixed pentagon ideal's distinct-solution count (in-process Singular vdim).
- `solver_validate.jl` — solve the pentagon from N alone over a rank range and compare counts against the corpus ("prove the known before the frontier").
- `class_orbit_rebaseline.jl` — partition solved candidates into gauge classes and fusion-ring-automorphism orbits (the corpus's counting semantics).
- `gate_test.jl` — rung-0 intake-gate tests: `verify_based_ring` verdicts, solver fail-closed behaviour, PROVED-path regression.
- `spec_v3_e2e_driver.jl` with `../spec_v3_e2e_test.py` — two fresh Julia
  processes solve and canonically emit the same non-rational v3 Ising tables,
  after which the exact checker, Python KB ingestion, and Julia spine reader
  reconstruct one content-bound exact identity chain.
- `matrix_hexagon_test.jl` with `../mult_control.py` and
  `../mult_control_test.py` — independently constructs the braided
  `Rep(A4)` parent from explicit representation matrices, intertwiners, and
  the symmetric flip, then checks both exact matrix hexagons on the genuine
  `N^{3,3}_3=2` channel under v2, v3, and a non-diagonal joint F/R gauge;
  it also replays identity and nontrivial-label matrix parent witnesses.
  An independently pentagon-verified `Vec(Z2 x Z2)` 3-cocycle with an
  order-three label automorphism distinguishes pullback from inverse-pullback.
  Incomplete and equation-mutated controls fail closed.
- `matrix_fusion_scheme_test.jl` — differentially locks the
  multiplicity-free contraction to the scalar builder, then evaluates every
  symbolic pentagon, associator-inverse, and rigidity generator on the
  independently constructed exact `Rep(A4)` parent. It also rejects a
  pentagon-coordinate mutation, a singular 7-by-7 associator block, and a
  broken bubble localization. The recorded Rep(A4) equation census is a
  regression identity, not a bound on later inputs.
- `matrix_fusion_scheme_artifact_writer.jl`,
  `matrix_fusion_scheme_artifact_replay.jl`,
  `matrix_fusion_scheme_artifact_test.jl`, and
  `../matrix_fusion_scheme_artifact_test.py` — persist the complete common
  D3.4 source rather than only its counts or an engine digest. The canonical
  Rep(A4) proposal embeds all 249 coordinates, all 1,461 sparse equations,
  all 19 product-`GL` factors, and all 48 associator path blocks. Julia
  regenerates the complete bytes; pure Python independently reconstructs
  every contraction, localization, factor, and path descriptor without
  calling Julia, Singular, or a Gröbner engine. The fixed limitation block
  denies quotient, solver, negative-orbit, child, and product authority and
  leaves the strict-unit-to-full-`G` theorem bridge open.
- `a4_neargroup_classification_test.jl` with
  `../mult_control_a4_twisted.py` and
  `../mult_control_a4_twisted_test.py` — constructs the second fusion parent
  for the Rep(A4) near-group ring from a nontrivial strictly
  `Z3`-invariant `V4` 3-cocycle, checks the full matrix pentagon, enumerates
  the complete two-element based-ring automorphism group, and separates it
  from ordinary `Rep(A4)` by the exact indicator of the unique
  dimension-three object. The Python test proves cocycle nontriviality by an
  unrestricted formal coboundary obstruction, not by a finite phase search.
  Both admitted parents are also emitted deterministically as selector-free
  multiplicity `spec@v3` documents and rechecked in a fresh exact path.
  The literature theorem supplies only this ring-specific two-class upper
  bound; general `equivalence@v2` remains open.
- `a4_neargroup_certificate_writer.jl`,
  `a4_neargroup_certificate_replay.jl`, and
  `../a4_neargroup_certificate_test.py` — deterministically mint and
  independently replay the proposal-only Rep(A4)-ring classification
  certificate. The artifact binds the pinned theorem hypotheses, both exact
  parents, cohomology identities, complete based-ring automorphism census,
  canonical spherical indicators and exactly-once accounting. Eleven one-fault
  mutations fail closed. Its fixed limitation block denies authority for a
  general product-`GL` quotient, matrix solver, child quotient, or released
  `equivalence@v2`.
- `refinement_checker_test.jl` — exact proposal-checker controls for pivotal operators,
  spherical trace equality, complete double-braiding blocks, and ribbon duality. The suite
  includes Yang--Lee, non-spherical and balanced-nonribbon pointed `Z3` children, arbitrary
  non-unitary gauges, the genuine-multiplicity `Rep(A4)` F control, and matrix obstructions
  that scalar summaries would miss.
- `refinement_solver_test.jl` — complete raw refinement-character extraction and independent
  relation/Smith/count replay, including missing-point, duplicate-point, empty-system, and
  positive-dimensional nonterminal controls. It also tests exact parent-stabilizer child orbits:
  a `V4` cocycle parent has six ring automorphisms but only two stabilizers, preventing an
  over-quotient.
- `unitary_witness_test.jl` — proposal-only exact compatible-unitary metric controls. It
  locks non-unit-modulus gauge covariance and the accepted source-row/target-column R
  convention on pointed `Z3`, proves a genuine `N^{3,3}_3=2` Rep(A4) metric before and
  after a non-diagonal, non-unitary `GL(2)` presentation change, and rejects
  non-Hermitian, indefinite, incomplete, associator-incompatible, and
  braiding-incompatible witnesses. Rejection applies only to the supplied metric and is
  never a non-unitarizability theorem.
- `c4_test.jl` — engine-empty-is-candidate regression, plain and presolve-localized global
  NOCAT admission, M1/strata partition, spine gate, and tampered-trace rejection.
- `positive_completeness_test.jl` — locks the distinction between main-slice R4 and global
  positive-F coverage, including replayed vdim, replayed pivot-zero strata, bounded-ladder miss,
  nonterminal-verifier negative controls, and a presolve-localized positive-vdim witness whose
  Rabinowitsch factors are independently reconstructed (including a tampered-factor negative
  control). It also exercises the determinant-localized full-ideal chart atlas, tampered cover
  metadata, explicit Aut(N)-then-Gauge membership replay, and a constructed exact ideal with one
  genuinely surviving child chart. `ring_runner` enables the coverage fast path with
  `AUTOTQFT_GLOBAL_F_COVERAGE=1`; the stronger
  `AUTOTQFT_GLOBAL_F_COMPLETENESS=1` also requires an exact equivalence@v1 quotient certificate.
  `AUTOTQFT_F_COVERAGE_ROUTE=full_ideal_atlas` forces the complete atlas for an exact audit;
  `auto` uses the replayed empty-strata fast path first and falls back to the same atlas when a
  stratum survives or remains undecided.
  Positive-strata certification defaults to a deterministic `auto` cover: per-pivot for at most
  two residual non-M1 pivots, product-first with independently replayable per-pivot fallback
  otherwise. C4 retains its separately manifest-bound cover policy.
- `Project.toml` / `Manifest.toml` — the pinned environment (Nemo/Hecke/Calcium via FLINT), for
  reproducible certificates.
- `build_sysimage.jl`, `latest_sysimage.sh`, and
  `sysimage_runtime_fingerprint.jl` — optional startup acceleration. Selection
  requires the production Manifest and a machine-local runtime fingerprint
  (depot, Julia executable/version, OS, architecture). After moving a
  workspace, copied compiled caches and sysimages are not evidence and may
  contain old absolute paths: re-instantiate/precompile the pinned project and
  rebuild the image. Until then the resolver safely returns no image and Julia
  runs without `-J`.
- Input: JSON specs from `../export_spec.py` (Python recognition → {rat} | {minpoly, re, im} per symbol).

## Setup (once)

The authoritative end-to-end environment and migration procedure is
[`docs/INSTALL_AND_OPERATE.md`](../../docs/INSTALL_AND_OPERATE.md). The focused
Julia instantiation command is:

```
julia --project=. -e 'using Pkg; Pkg.instantiate()'   # fetches the pinned Nemo/Hecke/JSON
```

An optional sysimage must be built from an overlay containing
`PackageCompiler`, never by mutating this production Project/Manifest:

```bash
PROD_ENV="$PWD" OUT="<external-work>/sysimages" \
  julia --project="<external-work>/sysimage-overlay" build_sysimage.jl
```

The builder writes the runtime-fingerprint sidecar only after a successful
image build. `latest_sysimage.sh` refuses an image without a matching sidecar.

## Run
Single spec:
```
julia --project=. -e 'include("src/Verify.jl"); using .Verify; println(verify_modular("spec.json"))'
```
Whole corpus over a rank range (export + verify + aggregate):
```
python3 ../db_verify_julia.py 1-5 /path/to/batch_dir      # ANYONWIKI_DIR must be set
```
