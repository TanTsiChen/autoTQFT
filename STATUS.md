# Project status

> **2026-08-29 search-layout and backend-boundary successor:** the human
> architecture review accepted [ADR 0052](docs/decisions/0052-python-first-control-plane-and-native-exact-backend-boundaries.md).
> Python is now the default for new search/control code; Julia remains a
> bounded exact/threaded/independent-compatibility implementation pending
> proposition-scoped successors.  The first real cutover is complete at the
> command-construction boundary: `prototype/backends/julia_process.py` owns
> configured Julia executable/project/sysimage resolution for the v2 proposal
> adapter, with caller-owned scrub, I/O, progress, failure, persistence, and
> scientific semantics unchanged.  Focused shape tests and a real Julia
> end-to-end v2 differential pass.  The active LLM/symmetry finite-family
> vertical now lives in `prototype/search/`, covering response validation,
> deterministic complete `N/F/R` constructors, matched evaluation, retained
> outcome, and the bounded pointed-quadratic campaign.  Two historical fixed
> calibration executors and their dedicated tests were removed; their closed
> results remain available at their bound commits.  This reduces live code
> rather than adding compatibility wrappers.  It grants no category,
> discovery, backend-equivalence, release, writer, product, or resume
> authority.  The next implementation order is real-model calibration when a
> provider is configured, continued symmetry-family development, fixed-input
> solver-backend experiments, demand-pulled Julia glue retirement, and the
> canonical verifier last.  Existing R4/A1 workers remain isolated historical
> calculations and do not block this development line.

> **2026-08-29 A1 four-edge evidence-join successor:** the existing
> construction-edge adapter still emits proposal-only Atlas claims whose
> retained proof replays structure rather than construction mathematics.
> Exact commit `1c906c33` adds the next separate boundary without mutating
> those claims.  One process-local capability accepts exactly four live edge
> packages plus the existing A1 typed transitive closure and, for each level
> 1--4, requires the identical finite-manifest member, construction-replay
> identity, complete `N/F/R` presentation bytes, and F/R SP2 output.  It binds
> the already independent q-integer/q-6j formula/general-verifier replay,
> independent C6 local validity, and independent C7 identity evidence without
> rerunning category algebra.  The exact immutable focused suite passed all
> positive and cross-level/partial/repeated/forged/replaced-validator controls;
> its 23-line, 2,618-byte transcript has SHA-256
> `242ec6d40a01ae4fe581bec0a1e464fbdbef79ad10173534cc16239746633730`.
> This closes the evidence connection only.  No proposal claim was replaced or
> admitted; selected-scope admission, global catalog conflict closure, P2
> adequacy, ADR-0050 projection, release, writer, product, and scientific
> authorities remain false.
>
> **2026-08-29 real pointed-V4 proposer boundary:** exact commit `aad50c27`
> adds a bounded, tool-free `experimental-propose-symmetry-parameter` kind.
> One accepted response contains exactly four codes from the frozen eight-point
> pointed-`V4` stratum; repeated codes remain visible proposal slots. A strict
> `openai-compat` manifest bridge freezes those four inputs beside the same four
> deterministic controls, then sends both arms through the existing
> method-neutral complete-`N/F/R` constructor, ordinary exact verifier, second
> logical replay, and SP2 identity route. Every terminal slot retains its
> complete exact presentation. The model cannot emit category coordinates or
> acquire validity, identity, novelty, admission, release, writer, product, or
> permanent-allocation authority. A shared manifest validator removes the
> duplicate reader from the earlier structured-ansatz bridge without changing
> its accepted envelope. Focused AgentSystem, response, materialization,
> terminal-binding, mutation, and prior-path regressions pass. The fake backend
> is hermetic transport evidence only and is rejected by the real bridge. No
> real model response or eight-slot runtime comparison has run; both remain
> pending a configured real endpoint and do not block deterministic or other
> symmetry development.
>
> **2026-08-28 architecture and execution successor (supersedes earlier
> current/next counts below):** the repository remains in rapid scientific
> development, not production release.  ADR 0051 keeps scientific coordinate
> and proposal mechanism orthogonal: category and symmetry coordinates are
> coequal, while deterministic, LLM, GAP, and literature-informed proposal
> methods are replaceable.  Every route is followed by complete exact
> materialization, canonical verification, and exact identity/equivalence.
> The repository-wide
> [Python/Julia/native-backend audit](docs/reports/python-julia-native-backend-architecture-audit-2026-08-28.md)
> and the then-proposed [ADR 0052](docs/decisions/0052-python-first-control-plane-and-native-exact-backend-boundaries.md)
> were explicit P0 work at that snapshot.  The 2026-08-29 successor above
> records human acceptance and the first active consumer cutover.  The former
> inactive shared-process adapter candidate was reviewable scaffolding and had to
> replace duplicated launch mechanics consumer by consumer rather than remain
> as an additional framework.  The audit's v2 AST refinement now records 349
> Python process callsites in 187 files: 93 callsites visibly contain a Julia
> or `.jl` token, while 256 remain backend-unresolved at the callsite.  Runtime
> reachability is unproved, so neither this nor the older 147-file lexical
> signal is a migration denominator.
>
> **2026-08-28 Z5 C7 provenance successor:** current persisted replay exposed
> that the historical exact-`e6b475d7` survivor-1-versus-10 bundle carries a
> false route label: its bounded permutation search found the exact witness,
> but the producer serialized `DIRECT_EXACT_WITNESS_REPLAY`.  The witness and
> its dual-basis exact replay remain useful historical mathematical evidence,
> but the mislabeled bundle is ineligible for current category-v2 handoff or
> partition evidence and is never repaired in place.  The producer now records
> direct, structured-permutation, and Gröbner routes separately; persisted
> replay recomputes the same deterministic direct/structured selector.  A new
> proved-parent entry byte-binds the exact pair and its two positive receipts,
> parses both presentations, skips only the already proved C1--C5 predicates,
> and freshly replays complete C7.  This is conservative proposition reuse,
> not resume, cache recovery, or permission to reuse a terminal database.
> Focused route and handoff controls pass.  Exact clean commit `f43d2c19` has
> now minted the corrected survivor-1-versus-10 root
> `cyclic-near-group-seed-survivor-equivalence-sha256-0726aa6af27a9fbfc7e908d3d0f6f0c83abc4314dcda706272792f2f86d24973`.
> The producer rejected all four direct routes, found the structured witness
> at relabelling 2 after 129 cumulative bounded proposals, and returned
> terminal `EQUIVALENT` without entering Singular.  A separate fresh
> proved-parent replay reproduced that route and emitted terminal category-v2
> pair disposition `CPD22-sha256-f4ec5c8b15ce8ed2447f15553a00aea1b8ec6997c7ca993ce535e2e3dba23c8b`.
> Its transcript contains no C1--C5 matrix predicate phase.  The full
> immutable safe-copy replay suite then passed `168/168` in `5m14.7s` with
> exit status zero and transcript SHA-256
> `35879f988b332bd42d62e81f8993dbf980ca5854e8a0a8392c0e2f7f7fe5da45`,
> closing the implementation-wide qualification gate for this change.
>
> Z5 now has ten complete current-reopened verifier-positive bundles.  The
> fresh immutable survivor-4 and survivor-7 runs at exact commit `35d5392d`
> each returned zero with `61,250/61,250` matrix pentagon predicates and a
> complete 26-artifact positive root.  These are ten valid presentations, not
> ten distinct categories.  The corrected current 1-versus-10 root and fresh
> category-v2 handoff close that selected equivalence edge at candidate-
> evidence scope; they do not quotient the remaining keys or establish a
> category identity.
> The A1
> levels-5-through-13 dense/path
> differential has a fresh same-campaign continuation: complete levels 5--12
> were imported and level 13 restarted whole; no old partial level-13 file is
> completion evidence.  Two R4 workers remain active—batch8-mstd and
> toric-v8fix—as generic enumeration/performance observations only; the
> verifier-PROVED A1-level-7 even-subcategory already closes the scoped
> `R4_005` existence question.
> A thin Z5 selected-partition planner now derives stable category-v2 subjects
> from complete positive verification roots and deterministically asks for one
> missing exact pair at a time.  It consumes only terminal `EQUIVALENT` or
> `DISTINCT` pair records, rejects contradictions and out-of-scope endpoints,
> and emits a terminal partition only from a sufficient equivalence spanning
> graph plus direct class-anchor distinctness proofs.  Partial pair work and a
> terminal partition are not resume inputs; all scientific, quotient, census,
> release, writer, and product authorities remain false.
> The production entry deeply reopens all roots and requires exact coverage
> of one common frozen inventory, including its declared denominator,
> contiguous ordinals, coordinate keys, and unique subjects, before calling
> the generic planner.  Focused mutation controls pass.  A clean-`409efdeb`
> call now reopened all ten positive roots, freshly replayed the corrected
> 1-versus-10 pair, and returned `PAIR_REQUIRED` with no partition.  The first
> complete-scope request is survivor 10 versus survivor 7.  Exact commit
> `e535c8e6` passed the full matrix-equivalence Julia battery, reproduced that
> planner request, and launched the pair from a fresh immutable root.  Four
> direct and 476 structured positive replays missed, after which the complete
> route entered coefficient-home construction; none of those observations is
> a negative verdict.  Exact commit `708c2fbd` now removes repeated QQBar
> `minpoly` work and exposes timed unique-value, cyclotomic, primitive merge,
> preimage, and descriptor stages.  Exact successor `4b2a6c48` reuses each
> classified minimal polynomial within that one call while preserving exact
> value order, admission, primitive-coefficient order, and descriptor
> semantics.  Exact successor `42f42fe0` splits candidate scaling and addition,
> generator/value minimal-polynomial work, number-field construction, field
> factorization, and exact embedding matching into paired verdict-inert events.
> Focused gates and the full immutable Python-plus-Julia matrix-equivalence
> battery pass.  On the same 2,994 values the older isolated run retained 66
> unique values and reached primitive merge 44/63.  A one-second read-only
> sample placed all 82 captured main-thread stacks in QQBar binary arithmetic
> over FLINT polynomial factorization before that candidate returned.  This
> strongly locates the current hour-scale wall in candidate-root arithmetic;
> it proves neither convergence, a universal backend limit, nor a speedup.
> Exact commit `f0bbf466` adds a non-default exact relative-extension
> candidate: certified complete-root overlap selects the embedded factor,
> Hecke constructs and absolutizes the relative field, exact isomorphisms
> transport all retained coordinates, and QQBar roots are enumerated only at
> the final descriptor boundary.  Every potentially long algebra transition
> has paired pre/post events at its call boundary.  Real, complex,
> already-contained, overlapping-subfield,
> broken-observer, exact-coordinate, and independent descriptor-replay controls
> pass, as does the immutable matrix-equivalence battery.  Exact successor
> `822505a2` gives the emitter the distinct
> `embedded_relative_candidate@v1` provenance label and passes the focused
> gate.  It is not selected by public `coefficient_home`, has no real Z5
> observation, and grants no speedup, pair, equivalence, or activation result.
> Exact commit `18207c40` now supplies the narrow read-only execution surface
> for that next observation.  It reuses the existing exact matrix parser,
> pair-value order, progress protocol, relative constructor, and public
> descriptor replayer; checks every constructed and reconstructed
> non-rational coordinate by exact QQBar equality; and binds unchanged input
> bytes before returning.  Its stdout summary contains subject and descriptor
> hashes, counts, degree, timings, and explicit false authorities, but not the
> descriptor itself, a pair/category verdict, a DB write, or resume state.  The
> A4 exact control passes 27 assertions and the CLI control observes 120 typed
> events over 246 values with a degree-four field.  This is control evidence,
> not a real Z5 timing or downstream disposition.
> Exact commit `bddda97c` now injects the candidate through the internal
> proved-parent pair path without changing the public pair entry, and its
> 31/31 focused controls plus the immutable full matrix battery pass.  Exact
> commit `7b1098c0` and test successor `eb421937` extend the existing Python
> snapshot executor and existing Z5 pair owner with one explicit
> `embedded_relative_candidate@v1` request.  The default command remains
> unchanged; complete request/observation evidence is fail-closed, including
> operational failures, and an experimental kernel is rejected as a default
> result.  A fresh exact A4 executor run reproduces the default terminal
> `DISTINCT` outcome and proof kind.  The immutable test returned zero with a
> 483-line transcript; this is downstream control evidence, not real Z5 timing,
> equivalence, speedup, or activation.
> Both live runs remain nonterminal.  Their subject
> keys, transcript hashes, terminal verification IDs, and nonclaims are in the
> [complete-inventory review](docs/reports/z5-complete-verification-inventory-and-next-pair-2026-08-28.md).
> The earlier eight-root survivor-10-versus-5 request remains diagnostic and
> is not scheduled.
> The next disjoint Python-control increment is also implemented without
> opening Z14: a read-only owner binds the preselected 125,205-byte target,
> its SHA-256 and domain-separated artifact ID, six cyclic unit parameters,
> 36 branches, and the 239-per-branch/8,604-total residual denominator under
> the existing schema and source firewall.  The real Z14 and generic Z5
> structural controls plus mutation tests pass.  It does not re-derive Julia's
> exact roots, import the inactive adapter, call a backend, freeze the later
> execution budget, or grant execution/resume/scientific authority.  ADR 0052
> remains proposed and ADR 0012 remains governing.
>
> Ordered next work is: continue the immutable planner-selected Z5
> 10-versus-7 pair and finish the isolated coefficient-home observation;
> after that duplicate releases its resources, use the existing Z5 owner from
> a fresh immutable clean commit containing `7b1098c0` and explicitly select
> `embedded_relative_candidate@v1` on the identical frozen pair.
> Compare exact per-value descriptor replay, downstream pair disposition, and
> phase/resource evidence rather than descriptor bytes; keep the old route as
> default until that differential and affected qualification close.  Then
> rerun the planner after each terminal
> pair until the ten-member equivalence scope closes; apply the now-accepted
> ADR 0052 through one selected, qualified backend cutover at a time;
> keep the A1 and two R4 computations
> dynamically monitored without blocking development; extend the shared Z14
> backend boundary only for a selected execution consumer; use the bound
> frozen target and
> freeze the backend profile, seed, progress, concurrency, resource, and
> conservative-resume bindings; then run
> the source-blind Z14 rapid-search loop.  Solver-backend experiments and
> demand-pulled Julia-glue retirement follow fixed exact controls; canonical
> verifier migration is last.  External-database reproduction, product
> release, and broad cleanup remain separate lanes and do not replace this
> scientific order.

> **2026-08-27 science/development successor:** the repository is still in
> development.  The immediate E0 node is the complete-category rapid search
> loop fixed by [ADR 0051](docs/decisions/0051-complete-category-proposal-portfolio-and-rapid-verified-search.md):
> replaceable answer-blind proposals, cheap exact filters, deterministic
> exactification/materialization, complete exact `N/F/R` for the first braided
> pilots, the canonical exact verifier, and exact identity/equivalence before
> retention.  The GAP finite-group control now passes this complete-data and
> general-verifier boundary for S3, order-22 D11, and A4 on a clean safe copy.
> S3 and order-22 D11 also close through the shared exact scalar SP2 identity
> route; A4 fails closed at the separately tracked general-matrix identity
> capability boundary after exact matrix verification.  A thin supplied-
> complete scalar outcome owner now composes the existing campaign,
> first-positive verifier/replay, and shared identity owners into one root-last,
> publicly reopenable retained outcome without adding another solver,
> verifier, database, or resume framework.  Its immutable exact-commit Z3
> integration returned zero with terminal complete verified identity
> `SP2-sha256-e5a37712d34189526cb7a64d909cefa1d072ebe6695db38547398af9ee5379d4`
> and a passing public reopen.  Exact commit `e014cb38` then added the thin
> finite-symmetry handoff into that owner.  Its immutable pointed-`V4` control
> returned zero with complete `16 N / 27 F / 9 R`, bridge
> `finite-symmetry-complete-scalar-braided-outcome-sha256-e9f1fdad1c0c3d3c8581159c1f1510bd8a5463e4d0bcb6aa8c5e95ca2403d39e`,
> retained outcome
> `complete-scalar-braided-candidate-outcome-sha256-7ad31f82bc2ef961f180c5d414265b67f885ec38aeee7ec122ba320a625ce280`,
> and exact identity
> `SP2-sha256-5ded8201242ff3bc88f1ad877f00988ebac6418d2de4b47a939b1e3404bd3d67`.
> A separate fresh process publicly reopened the root and reproduced the
> terminal summary byte-for-byte.  The run's 3,900 progress events exposed six
> repetitions of the 650-event identity-validation cycle.  Commit `52ebc874`
> therefore adds coarse outcome-owner phases and removes bridge-layer duplicate
> reopen requests while retaining one final public physical reopen.  Focused
> operation-count, tamper, interruption, and authority controls pass.  Its
> immutable same-input differential also returned zero: the complete proposal
> artifact, claimed candidate, terminal disposition, and SP2 identity are
> unchanged; only the expected code-snapshot-bound campaign/outcome/bridge IDs
> reminted.  The optimized bridge is
> `finite-symmetry-complete-scalar-braided-outcome-sha256-67cc2ed27c07b9f60aa96f27e49ae9221449f9dc778ab361a1a118d0959234b4`
> and its retained outcome is
> `complete-scalar-braided-candidate-outcome-sha256-f0be16510873575199d4c06c1699ac8ddae41f13dd9a8e1fd58575223e7a2831`.
> The exact identity work fell from six cycles to four, producing
> 2,600 inner events plus eight coarse stage events.  The non-isolated 280.42 s
> wall observation is operational context, not a controlled speed claim; the
> exact duplicate-work reduction is the qualified performance result.  A
> separate fresh-process public reopen returned zero, used exactly one
> 650-event identity cycle, and reproduced the optimized terminal summary
> byte-for-byte.
> Commit `bcb877c6` closes the next measured duplicate-work boundary inside
> the retained-outcome owner itself.  Its unpublished same-transaction staging
> validator now checks canonical bytes, topology, source bindings, the outcome
> join, and exact equality with the already validated producer returns without
> running the scientific validators again.  The final public reopen remains
> complete and unchanged.  Focused call-count, topology-tamper, interruption,
> authority, and bridge controls pass.  An immutable same-input run returned
> zero with the same source candidate, proposal artifact, claimed candidate,
> terminal disposition, and
> `SP2-sha256-5ded8201242ff3bc88f1ad877f00988ebac6418d2de4b47a939b1e3404bd3d67`;
> only the expected
> code-snapshot-bound campaign/outcome/bridge IDs reminted.  It emitted 1,950
> inner events plus the same eight coarse stages, exactly three 650-event
> cycles rather than four.  Its 221.36-second non-isolated wall observation is
> context, not a comparative speed claim.  A separate fresh-process public
> reopen returned zero, emitted exactly one 650-event cycle, and reproduced
> the terminal summary byte-for-byte.
> The selected pointed-`V4` quadratic-form compiler is now implemented rather
> than merely planned.  It enumerates the complete labelled source-parameter
> denominator `p0,p1 in Z/4`, `q01 in Z/2` (32 points), including 24 points
> with a nontrivial associator, and materializes complete exact
> `16 N / 27 F / 9 R` presentations with exact fourth roots.  Local exact
> controls check all 256 group-cocycle pentagons and both 64-equation abelian
> hexagon families at every point.  A canonical Julia-verifier control proved
> all 32 presentations and disproved one deliberately corrupted semion
> braiding; proposal-adapter and finite-symmetry bridge controls pass with all
> three supported families.  A fixed-denominator terminal campaign owner now
> binds the exact clean commit/tree, stratum, ruleset, 32 parameter/candidate
> byte pairs, and one complete bridge root per member.  It preserves only
> complete same-binding members across interruption, orphans incomplete bridge
> staging, rejects code/input/member drift, accounts every unresolved return,
> and publishes the exact SP2 partition plus `COMPLETE` only after all 32
> members reopen.  Synthetic fault injection, terminal-root rejection, and
> the real singleton/batch SP2 Julia controls pass.  Per-member exact input
> dimensions and elapsed time plus timed verifier/replay/SP2 phase returns now
> close its observability-before-launch boundary.  This closes campaign
> implementation and continuation qualification, not a terminal denominator.
> The first clean-commit one-member observability preflight failed closed
> before publishing any member or terminal document because the outer wrapper
> supplied an absolute candidate path to the bridge's safe-relative-path API.
> The preserved root contains only `PLAN` and materialized inputs, reports zero
> published members, and is ineligible for continuation after the code change.
> The wrapper now supplies fixed relative `CANDIDATE.json`, with a direct
> production-call regression locking that contract.  A new one-member
> preflight at exact commit `785b4611` returned a complete publicly reopenable
> bridge root.  The same fixed campaign then returned exit zero after
> publishing `RESULT`, the SP2 partition, and root-last `COMPLETE` and deeply
> publicly reopening all 32 members.  It has 32 terminal presentations, zero
> unresolved members, 10 exact selected-stratum SP2 classes, and 22 duplicate
> presentations.  This closes the fixed-denominator execution and inspection
> prerequisite, not global family coverage, external comparison or novelty,
> admission, release, writer, product, or resume authority.
> The frozen review measures ten exact identities among 32 selected-cover
> presentations, with 22 duplicate presentations, and the
> member/retained-outcome phase costs.  It
> selects the already frozen, unopened source-blind `Z14+14` cyclic near-group
> target behind terminal completion of the smaller `Z5+5` mechanical
> complete-`N/F` compile, canonical-verifier, and selected-equivalence
> calibration plus an explicit frozen Z14 execution budget.  Four current Z5
> verification bundles deeply reopen as `PROVED`.  At exact commit
> `e6b475d7`, the preselected survivor-1-versus-10 pair produced a replayed
> exact permutation-gauge witness; the current successor above explains why
> its mislabeled route makes that historical root ineligible for the current
> partition.  It never quotiented the ten keys or supplied a distinct-category
> count.  The detailed evidence and nonclaims are in the
> [calibration review](docs/reports/pointed-v4-terminal-calibration-and-next-stratum-selection-2026-08-27.md).
> The focused equivalence evidence and performance boundary are in the
> [Z5 pair review](docs/reports/z5-permutation-gauge-equivalence-optimization-2026-08-27.md).
> In the independent product line, exact commit `785b4611` rebuilt and
> publicly reopened the six-member qualification and 611-artifact package.
> Two fresh products agree at the ADR-0050 scope and P0/P1/P2, while each P3
> independently validates one generation-one transaction receipt. P3 equality
> was observed but is not required. Construction/relation-edge adequacy,
> selected-final-tip qualification, trust, immutable activation, and every
> released product authority remain open; this evidence does not block search.
> These known controls grant no discovery,
> novelty, release, or product authority.  The real generated-LLM matched pair
> is implemented but remains scientifically unrun until a real configured
> harness exists.  Visible `tmux` safe-copy computations in the A1,
> `R4_005`, and Z5 assurance lines remain nonterminal unless their own durable
> artifact closes; they neither receive an inferred percentage nor block E0
> development.  [ROADMAP section 5](docs/ROADMAP.md) and the
> [2026-08-27 repository audit](docs/reports/repository-science-code-and-documentation-audit-2026-08-27.md)
> supersede earlier live/current/next text below; this file retains phase
> history rather than owning the task queue.

> **2026-08-27 verifier-development checkpoint:** the candidate matrix
> verifier added literal-polynomial residual replay, an explicit
> `MATRIX_ASSOCIATOR_INVERTIBILITY` denominator, and an exact row-isometry
> sufficient certificate for large `spec@v3` associator blocks.  Focused exact
> positive, negative, legacy, first-failure, and progress controls pass.  In an
> immutable survivor-five target run, the complete 296-block associator phase
> returned in about 169.18 seconds with 295 determinants and one exact
> 30-by-30 certificate; the subsequent 61,250-predicate pentagon remains
> nonterminal.  A bounded diagnostic separately rejected the first three
> existing degree-sixteen literals as single generators for all 49 exact
> values.  These are phase/performance facts only—not a complete verifier
> result, category, negative field theorem, reusable cache, or resume state.
> The 2026-08-28 successor immediately below retains the exact-token engine for
> row-isometry but retires it from the pentagon hot path.

> **2026-08-28 pentagon-route successor:** a clean same-input control kept the
> literal-token loader and exact row-isometry certificate while selecting the
> direct-QQBar pentagon predicate.  Its first timed point tied the residual
> route (`26236/61250` at about 911.55 seconds versus `26208/61250` at about
> 905.70 seconds), but its second point reached `27048/61250` at about 1852.39
> seconds; the residual route reached only `26355/61250` at about 1827.99
> seconds and needed about 2792.33 seconds to reach `27097/61250`.  Current
> `main` therefore removes token-residual replay from the pentagon hot loop
> while retaining it for the row-isometry certificate.  Focused exact
> positive, mutation, first-failure, and progress controls pass.  The
> deliberately stopped diagnostic is local performance evidence only, not a
> terminal verifier/category result or a reusable/resumable unit.

> **2026-08-25 live operational and development successor:** development
> remains active on `main` while four scientific workers run in isolated,
> tmux-owned clean checkouts.  The A1 levels-five-through-thirteen
> dense-versus-path campaign has completed levels 5--10 and is in level 11's
> dense pentagon replay; its latest retained observation is 8,807,424 of
> 14,636,128 predicates (60.18%).  The current-source rank-eight representation-category
> C7 successor has now returned normally, durably archived, and publicly
> reopened: all three joint F/R replays agree with their independent SP2
> envelopes across 28 invariant candidates.  Its assurance ID is
> `category-l0-rank8-group-rep-independent-c7-sha256-f496c8505c14483432e7043d7b12a13fc2e79e055c862869cc63483da8344d5a`.
> Three `R4_005` exact-Gröbner arms remain CPU-active: the 8- and
> 16-generator arms expose changing Singular native transcripts, while the
> old-byte 4-generator arm remains inside a later `mstd` call with only worker-
> presence observations.  None of these four active computations has been
> interrupted or assigned a scientific verdict.  The completed C7 successor
> remains an authority-free bounded assurance, not novelty, admission, release,
> or rank-eight census authority.
>
> Future current-source independent-C7 replays now select the source-bound
> incremental exact gauge-kernel backend.  It maintains one unimodular left
> transform, then delegates canonical row-HNF and complete rank, annihilation,
> saturation, and canonicality checks to the existing implementation.  Small
> exhaustive, deterministic rectangular, sparse-tall, and real focused C7
> differentials reproduce the prior scientific bytes.  Single-run diagnostic
> controls observed 2.78x at 96x11 and 6.11x at 400x20; these are shape-specific
> performance observations, not a general speedup claim.  Prior C7 assurances
> remain bound to their historical source closures; no large current-source C7
> campaign has run with the new backend.
>
> The bounded proposal-method lane now has both direct-exact and structured-
> ansatz experimental routes.  The structured route freezes matched context-
> free and literature-informed plans, requires complete attribution coverage
> only on the informed arm, and delegates every candidate to the existing
> exactifier and whole-candidate outcome-resume campaign.  Its accounting
> reports verified-positive yield and distinct exact member references, not
> equivalence classes, novelty, completeness, or lifecycle authority.  Cheap
> tests are complete.  A fixed calibration materializer now prepares two
> rank-3/4 candidates per arm: cyclic-group N tensors for the context-free arm
> and formula-derived A1 level-2/3 N tensors for the informed arm.  All four
> pass the existing based-ring exactifier with no F/R coordinates supplied.
> The fixed 12-file input package now has a strict read-only reopen that
> reconstructs every plan, formula payload, candidate envelope, attribution,
> and batch ID while rejecting extra, noncanonical, altered, or symlinked
> leaves.  A thin `prepare`, `run-arm`, `reopen-arm`, and `compare` CLI delegates
> scientific execution and whole-candidate resume to the existing owners; it
> adds no second persistence framework.  The first real context-free candidate
> completed causal F/R production, two-path C6, independent C7, and their
> durable reopens, then failed closed before OUTCOME publication because the
> lane-neutral adapter retained each assurance archive's local profile-registry
> artifact even though neither registry belonged to the compiled member
> dependency graph.  The retained terminal transcript and a separate
> authority-free diagnostic reproduced exactly two extras and no missing
> artifacts (`108` stored versus `106` referenced).  The adapter successor now
> validates each source registry and excludes only those two archive-local
> validation artifacts; a physical-closure regression fails on the predecessor
> and passes on the successor.  At exact clean successor commit
> `978c6ac20d810c0cbbde74c30416888401aadc90`, both fixed arms then completed
> through the whole-candidate review/resume boundary and independently public-
> reopened.  The cyclic `Z3`/`Z4` control evaluation `a982c638...` and A1
> level-2/3 informed evaluation `a329b844...` each retained two of two
> `VERIFIED_POSITIVE_ARCHIVED` outcomes and two distinct member references.
> Comparison `7137f569...` observed zero cross-arm member-reference overlap,
> but equal inference/tool budget remains unattested and equivalence, novelty,
> admission, and proposer-role decisions remain false.  This closes the fixed
> route calibration; it does not show a proposal-method advantage.  The run
> also exposed a silent post-campaign deep-reopen/evaluation interval, so the
> current successor emits four fail-open, authority-free arm-stage events.
> Failed predecessor roots remain nonauthoritative.
>
> The generated proposal-method increment and its input bridge are implemented
> but remain real-unrun.
> A tool-free agent kind emits exactly two untrusted multiplicity-free scalar
> ansatzes, in fixed rank-four then rank-five order, under either a context-free
> arm that does not read the literature context or a literature-informed arm
> that receives the frozen inspected context.  Both arms use zero tools, zero
> feedback rounds, a 1,800-second configured wall budget, and a 4,096-token
> output ceiling.  Each run records its model, prompt/output hashes,
> configuration, and provider-reported token accounting when available, while
> explicitly refusing to attest equality of hidden inference compute.  Outputs
> contain no F/R coordinates and grant no scientific or lifecycle authority.
> The thin bridge now requires two exact accepted run manifests with the same
> backend, model, tool set, wall budget, output ceiling, and feedback count,
> while retaining distinct run/task identities and allowing separately
> reported token usage.  It freezes the two responses, two manifests, four
> payloads and ordinary theory-candidate envelopes, matched plans, and informed
> attributions in one strict finite topology, then deeply reconstructs them
> through the existing owners.  Focused controls exactify all four valid cyclic
> examples and reject a schema-valid unit-law fault before any solver call.
> A separate ephemeral review command now runs those four cheap exactifier
> probes in a temporary tree, reports exactified versus rejected rows and
> observation IDs, adds the existing source-blind F-coordinate/gauge/pentagon
> structural cost profile for each exactified row, and proves the frozen
> package remains byte-for-byte unchanged.  It writes no checkpoint, predicts
> neither runtime nor categorifiability, and grants no reusable evidence.
> The generated-arm wrapper preserves both proposed rows in the method
> denominator, sends only exactified rows (and the same-ordinal informed
> attributions) to the existing whole-candidate outcome/resume owner, and
> embeds that owner's unchanged evaluation in an in-memory arm observation.
> An arm with zero exactified rows creates no outcome directory and is not
> interpreted as nonexistence.  Paired comparison retains both rejection
> counts and still declines hidden-compute, equivalence, and novelty claims.
> No real generated-LLM pair or corresponding generated-arm complete outcome
> campaign has run.
>
> The fixed 38-candidate rank-eight outcome campaign now also has a
> conservative operational review boundary.  A caller may request a pause
> after an exact number of newly completed whole-candidate OUTCOME roots; the
> campaign then publishes no RESULT or COMPLETE, retains the full 38-candidate
> denominator, and later resumes only by deeply reopening those complete
> candidates.  A source-blind structural profile places the 38 inputs between
> 499 and 16,751 scalar F coordinates, 58,016 and 5,094,220 raw pentagon rows,
> and 8,640 and 6,213,870 structurally nonzero right-hand-side terms.  The
> existing order is broadly complexity-monotone; two tie groups admit a
> plausible richer ordering, but no schedule change is activated without real
> runtime evidence.  The first real run should therefore complete one current-
> order candidate, pause for a human performance/science review, and only then
> decide whether to continue the same campaign or separately qualify a new
> schedule.
> The proposal-method arm API now propagates that same review boundary without
> inventing a second checkpoint layer: a paused arm returns only an in-memory,
> authority-free observation and cannot publish its EVALUATION or paired
> COMPARISON.  Terminal arms retain the prior exact evaluation bytes and public
> reopen path.  This permits the four-candidate calibration to be reviewed one
> whole candidate at a time when it is eventually run in a safe copy.
> The fixed 7+38 rank-eight adapter now propagates the same option as well:
> its paused observation retains the exact `45 = 7 + 38` accounting and no
> yield or terminal claim.  The superseded 6+39 adapter is unchanged.
>
> **2026-08-24 live operational successor:** three scientific computations
> remain active in named tmux sessions.  A1 levels 5--12 are atomically
> complete and level 13 independent dense replay has reached 31,689,884 of
> 52,930,944 pentagon predicates.  The two `R4_005` exact-GB arms remain
> inside native Singular work and continue to emit changing transcripts and
> critical-pair queues; neither has a proposal, terminal attempt, verifier
> receipt, result, failure root, or COMPLETE.  These observations establish
> internal execution only, not percentages, ETAs, or scientific verdicts.
>
> The current-byte rank-eight incremental-associativity performance artifact
> is complete and publicly reopened.  On the fixed 61,523,269-node stress
> subtree the v2 baseline took 1,343.750190209 seconds and the incremental
> plan plus search took 979.418203500 seconds, with exact scientific
> projection equality.  The activation review recommended a separate
> versioned change.  Current main implements that change as an explicit v3
> execution profile in the existing resumable per-subtree engine; it builds
> the watch plan once per layout, preserves v2, and matches a complete rank-
> three v2 campaign subtree-by-subtree.  All persisted authorities remain
> false; this is based-ring search acceleration, not a rank-eight category.
>
> The optimized finite-Kac 121-pair campaign also completed and independently
> reopened.  All 121 primary and independent complete-N fibres agree; 19 are
> nonempty and 102 empty, with mapping-count histogram
> `0:102,2:14,4:2,8:1,22:1,32:1`.  A nonempty fibre remains unresolved until
> exact joint F/R C7, so no category equivalence, database disposition, or
> lifecycle authority follows.  The next heavy science gates are the A1
> family close and whole-family dense/path differential, terminal audit of
> both R4 arms, then a fresh same-profile resumable rank-four campaign.  The
> 45-item rank-eight realization queue remains available for subsequent exact
> F/R work and does not block continuing development.
>
> **2026-08-23 live operational successor (supersedes the current-status
> block immediately below):** two clean-copy, tmux-owned `R4_005` exact-GB
> arms are currently active.  The `incremental_std_v1` arm remains in its
> first 16-generator ideal-growth iteration and has advanced its retained
> native-protocol observation to 1,152,715 characters with a latest observed
> critical-pair queue of 1,055,966.  The `mstd_v5` arm is in its second
> iteration, starting that iteration from a retained basis of 10,727 and an
> 8-generator increment; its native observation has advanced to 755,994
> characters with leading-term degree 38 and a latest queue observation of
> 698,705.  Both workers are CPU-active, but neither arm has a proposal,
> terminal attempt, verifier receipt, result, failure root, or COMPLETE.
> These are verdict-inert internal-progress observations, not percentages,
> ETAs, or scientific conclusions.
>
> In parallel, the main development worktree now contains an uncommitted
> exact-scalar verifier observability successor: dense pentagon and hexagon
> loops expose exact denominators, dynamically throttled stderr events and
> first-failure coordinates without changing the default verdict path.  A1
> replay/path and category C4/C5 scalar-verifier call sites consume the same
> fail-open callback.  Focused real-Julia tests pass for the one-shot and
> persistent category verifier paths; the A1 scheduler/path and current
> Runtime/CR1 historical differential suites also pass after source rebinding.
> The matrix-multiplicity path now shares the same contract; a real C4 fixture
> reported an exact `MATRIX_PENTAGON 1846/1846` denominator while preserving
> its receipt.  This is implementation and qualification evidence only: the
> path candidate remains unactivated and the active R4 processes are
> unchanged.
>
> The generic durable supervisor remains retired.  Named tmux sessions plus
> immutable safe-copy checkouts own process survival and visibility, while
> claim-specific COMPLETE-last artifacts and conservative local resume own
> reusable computation.  The historical rank-four 44+1 v1 prefix remains
> ineligible; only COMPLETE rings from a future identical v2 campaign may be
> resumed.

> **2026-08-23 current operational successor (supersedes the 2026-08-22
> block immediately below):** the generic durable supervisor is retired and
> unavailable for future launches.  The active heavy task is one explicitly
> requested, visible-terminal, no-authority `R4_005` profiled-presolve
> diagnostic in an exact detached `b6124eb` checkout.  Its presolve reduced
> the fixed input to 121 variables and 5,504 solver generators; the child is
> still inside the opaque Singular `std` call.  It has published no proposal,
> result, failure, or diagnostic-complete leaf.  High CPU and native stack
> samples establish only that the process is executing, not convergence,
> completed fraction, or an ETA.  No ATTEMPT, verifier, SP2, category verdict,
> or lifecycle authority follows.
>
> Local commits through `02c3c21` separately fix an authority-free exact-GB
> profile pair (`std` versus `incremental_std_v1`) and route both arms through
> the existing single-F profiled session and ATTEMPT interface.  The existing
> arm runner now also provides the same durable archive, complete C4 replay,
> and public reopen contract for either exact-GB arm.  No exact-GB arm or
> backend differential has run.  The committed rank-four v2 local
> resume mechanism remains future-campaign-only: it may reuse only root-last
> COMPLETE rings from the identical campaign and cannot import the historical
> v1 44-complete-plus-one-intent prefix.  A fresh v2 rank-four campaign remains
> pending the solver-profile decision.

> **2026-08-22 current operational successor
> (supersedes the exact-commit `d23d397` operational status and
> supersedes every earlier live/current/next or rank-four/rank-five/A1-14
> execution-status statement below):** the old `a2791a5` rank-four process and
> old `feda521` finite-Kac process have exited; both termination causes are
> `UNKNOWN`, so neither exit is a PASS or a mathematical failure. Preserve both
> sites read-only. The old rank-four site contains 45 intents and 44
> deep-closed normal-return attempts. Old ordinal 45 is intent-only
> `NONTERMINAL`, with no validity result, result artifact, or SP2 execution.
> The old Kac baseline persisted no record checkpoint or result, so it contains
> zero recoverable scientific records.
>
> The independently qualified rank-four resume artifact is a plan validator
> only, not an executable resume. It fixes a future new attempt at operational
> ordinal 46, with a new nonce and `retry_of` old 45, mapped to scientific
> position 45; it has created no fresh output, published no retry, executed no
> remaining request, and run no final differential. All execution, result, and
> lifecycle authorities remain false. Commit `05c9eea` separately qualifies
> the durable supervisor with P0/P1=0: hash-chained state, heartbeat/wait
> status, and protected-root checks are operational integrity evidence and
> grant no scientific authority.
>
> The fresh full rank-four 10-record/214-row campaign,
> `rank4-full-05c9eea-20260821`, has now terminated operationally
> `INCOMPLETE`. The durable supervisor recorded `exit_code=1`; at the terminal
> boundary the sole active request was the `R4_005` fusion request, whose
> proposer had not returned a response. The preserved output contains exactly
> 45 intents, 44 complete canonical batch-plus-terminal closures, and ordinal
> 45 as intent-only. The child process group is drained. No validity freeze,
> final result, Julia SP2 artifact, PASS, database action, identity, novelty,
> admission, release, writer, or product authority exists. This establishes
> the terminal boundary, not the deeper cause: termination cause remains
> `UNKNOWN`, and the proposer-pre-response location is neither a mathematical
> failure nor a solver diagnosis. It neither invalidates nor authorizes reuse
> of the 44 closed operational units; preserve the exact worktree, output, and
> supervisor state read-only pending a separately reviewed continuation or
> fresh-rerun decision.
>
> On the symmetry coordinate of the shared search line, the singleton A1
> level-five real construction
> prerequisite completed and passed independent audit at exact clean commit
> `00d0d3d90246af90f6fbd45610300705391f018f`. Its durable supervisor exited
> zero with the child process group drained, and the public durable reopen
> passed. The canonical primary SHA-256 is
> `93fe6b7662eb496e8a8c65b7c15083cb518528eadb1a4bab49253e66a524a46d`,
> with exact N/F/R counts 56/633/45. One independent general-verifier replay
> passed the pentagon and both hexagons. This closes only the construction
> prerequisite: the path candidate was not invoked, its differential remains
> unqualified, and every higher scientific and lifecycle authority remains
> false.
>
> On the category coordinate of the shared search line, the complete
> source-derived rank-five
> 16-record/620-row synthetic focused test passes, while the real rank-five
> search remains UNRUN. The complete-N-fibre-to-F/R handoff is qualified:
> an empty fibre is only an exact necessary-invariant exclusion, and every
> nonempty fibre remains unresolved pending exact joint F/R C7. On the
> symmetry coordinate, the source-blind A1 level-14 A0 is qualified at 680
> nonzero N
> rows, 94,836 nonunit scalar F keys, and 651 nonunit scalar R keys. Its
> default-unrun real harness is independently qualified. Real level-14
> construction and Julia execution remain UNRUN. All serialized scientific and
> lifecycle authorities remain false; only a future successful complete run or
> durable reopen may mint the narrow registered, nonserializable, PID-bound
> process-local capability.
>
> Same rank or the same N never establishes a category match, and a nonempty
> relabelling fibre never establishes equivalence. The 426 finite-Kac
> category-reference roles remain unresolved and block terminal
> `THREE_DATABASE_UNMATCHED` wherever that complete scope is claimed. Kac next
> remains watched qualification, audited switch to watched-only, durable v2
> real execution over 11 records, then the separate complete 121-pair stage.
> Own-canon identity, three-database status, scoped novelty, admission, and
> release remain independent layers; none follows from the current operational
> campaign or from the other layers.

> **Superseded exact-commit `a2791a5` status (2026-08-21; retained as
> historical context and superseded by the current block above; it superseded
> every earlier
> overlay-in-progress and real-C7/connected-run-unrun statement):** commits
> `a997444` and `4a3119d` implement, qualify, and independently audit the
> exact historical rank-three level-two overlay and its connected consumer.
> The real connected execution then passed at exact clean computation commit
> `4a3119d7652704423c12ef22b29bcc30447c5e8c`. One four-level C7 capability
> produced one lane-neutral handoff with four R roots, eight F/R memberships,
> and 20 generated artifacts.
>
> The same sealed handoff validated the level-one braided theorem and existing
> rank-two overlay with two exact matches inside the unchanged 34,632-pair
> denominator. It then validated the levels-two-through-four theorem and
> historical rank-three overlay: candidate occurrences 3 and 8 each matched
> the common-mode Gannon--Höhn ordinal 2928 and finite-Kac ordinal 3458, giving
> four braided exact matches inside the unchanged 119,288-pair denominator and
> leaving 119,284 prior pair dispositions unchanged. Common-mode provenance is
> not independent corroboration. Both target database folds remain
> not-unmatched; neither gains `THREE_DATABASE_UNMATCHED` or novelty.
>
> Positive match authority existed only in sealed process-local theorem and
> overlay executions. Serialized controls remain nonauthoritative and no match
> artifact was persisted. The post-C7 boundary recorded zero action rebuild,
> action durable validation, complete-N fibre, C4, C5, Julia-SP2, construction,
> quotient, own-canon, admission, release, or writer entry. Product and other
> lifecycle authorities remain false. The connected harness reported 2,329.33
> seconds; `/usr/bin/time` reported 2,333.26 seconds,
> 1,193,279,488-byte maximum RSS, and zero swap. The old Kac run was concurrent,
> so these are verdict-inert non-isolated observations.
>
> Next run rank-four search, qualify/run its action, and build the level-three
> overlay; independently complete rank-five focused qualification and search.
> Preserve the established old-Kac evidence → Julia/G2 → watched-only switch →
> optimized eleven-record → separate 121-fibre order. These lines continue in
> parallel.
>
> **Superseded exact-commit `99564d7` status (retained historical context):**
> exact clean computation commit
> `b9cd285` passed Phase 1 historical validation-only replay of the frozen
> rank-three result: 1,763,993 bytes, SHA-256
> `e126b08103a7c6730cff1e4309a8594849474cde664f378415efb8ba2bfee2fb`, ID
> `causal-discovery-bounded-rank3-result-sha256-9a35801f85f331859fe3f24d2c4ce38926b911fac3e4d9ef71685d3878c35d4f`.
> The clean detached `1508504` public validator reopened its complete archive
> once, replayed all 31 Python identities in groups 16/6/6/3, and observed zero
> C4, C5, Julia-SP2, or fibre calls. The zero-authority receipt ID is
> `bounded-rank3-1508504-replay-sha256-fb35d59ab9f5f0e578cdf76fde98e2b03d8be451c6e11e1af4edec2015513009`;
> receipt and candidate capability remain process-local. Two earlier
> invocations failed before the historical child and were not scientific
> replay or action attempts.
>
> Phase 2 then passed the real versioned rank-three-by-three-database action
> and durable validation. Its atomic dossier is 2,775,663 bytes, SHA-256
> `33fde3bd33e703278a02f9ca64835d80abbbfa750a1b37c198d89b8704bcfb9b`, ID
> `bounded-rank3-historical-three-db-action-sha256-cd5c589cde16beb9e9da09ff456fdb0d171a3c11c144724b791eed25e5dc5df4`.
> Build and replay each reopened the candidate and frozen 3,848-row scope once
> and replayed 31 identities. All 119,288 ordered pairs are retained through
> 592 groups and 16 complete-N fibres: 12 empty, three one-map, one two-map.
> Dispositions are 81,499 rank mismatch; 1,683 empty-fibre exclusion; 735
> nonempty-fibre unresolved; 1,240 compatible-rank unresolved; 13,206 Kac-role
> unresolved; 682 no-exact-comparison unresolved; and 20,243 noncategory.
> Only the two scoped necessary-exclusion classes have scientific authority;
> exact-positive, equivalence, `THREE_DATABASE_UNMATCHED`, novelty, admission,
> release, writer, product, and broader benchmark authority remain false.
> Build and replay ran zero candidate C4, C5, or Julia-SP2.
>
> Historical replay observed 10.03 seconds/131,612,672-byte maximum RSS and
> action plus replay 163.54 seconds/1,548,222,464-byte maximum RSS, both with
> zero swap but non-isolated alongside old Kac and therefore verdict-inert.
> The exact legacy level-two overlay successor is in implementation and
> qualification; real C7 and overlay remain UNRUN. Rank-four, rank-five, and
> Kac order is unchanged and continues in parallel.
>
> **Superseded exact-commit `8d0d3a8` status (retained historical context):**
> commit `3aeb99e` qualifies only the rank-five runner contract
> over the frozen 16-record/620-nonzero-N source-A0 denominator. It preserves
> every normal F/R return, opens every PROVED F parent, retains every PROVED R
> occurrence, and routes the complete survivor batch atomically to SP2. Its
> scientific focused test, real rank-five run, and Julia execution are still
> UNRUN; it is not a rank-five scientific result. Commit `8d0d3a8` qualifies
> only the explicit default-unrun Kac v2 optimized-eleven integration harness.
> On a selected clean detached exact commit, that harness performs one public
> 11-record/44-proof-blob build, persists the canonical zero-downstream-
> authority bundle, then uses fresh primary and independent sessions for one
> public full reopen. The build accounts for 11 proposer and 11 validator
> executions; reopen repeats full validation without a proposer, and every
> complete-fibre entrypoint is monitored at zero. The capabilities are
> nonpersisted process-local values. No real Kac 11-record, Julia, or 121-pair
> execution has occurred.
>
> Kac production remains on the compatibility route. At that predecessor freeze,
> the recorded order was to preserve
> the old Kac evidence, run independent Julia plus the claim-scoped 115-ring G2
> differential, switch watched-only only after exact qualification, run the
> ready v2 real-eleven harness, then run all 121 pairs separately. The two-lane
> cache is unactivated and partial pair files have no final authority. In
> parallel: real rank-three action then level-two overlay; full rank-four then
> adapter/action, real dossier, and level-three overlay; complete the rank-five
> scientific focused qualification and full real run before any rank-five
> consumer. These qualified contracts mint no match, database fold, three-
> database status, category equivalence, benchmark completion, or novelty.

> **Superseded as the stage map (2026-07-20):** the canonical view of scope, stages, per-stage
> design anchors, status and todo now lives in [docs/ROADMAP.md](docs/ROADMAP.md). This file
> retains finer phase-level history; its P1/P2 framing predates the Julia exact-core migration
> (ADR 0012), the catalogue equivalence convention (ADR 0016) and the S-track (#46–#49).
> Consult ROADMAP first.

> **Repository-wide successor status (2026-08-21):** the current authoritative
> position is [ROADMAP section 5](docs/ROADMAP.md). The
> [science/code/documentation audit](docs/reports/repository-science-code-and-documentation-audit-2026-08-27.md)
> records the current point-in-time evidence.
> Complete three-database scientific capability validation and improved exact-
> verified category search/equivalence are parallel primary development lines.
> External records are validation targets, never proposal or
> solver answers; Stage-I activation still requires both this benchmark and a
> real database-answer-blind discovery that is a new internal product identity
> and exactly `THREE_DATABASE_UNMATCHED` in the frozen AnyonWiki, GHY, and
> finite-Kac category-reference scopes. This is not an absolute novelty claim.
> Open literature is an early proposal/theorem-strategy knowledge plane and is
> not an exhaustive admission gate.
> ADR 0046 now distinguishes the permanent untrusted-solver/exact-verifier
> boundary from development/release qualification of the verifier itself. One
> versioned, domain-qualified canonical verifier checks each ordinary
> production candidate completely; a second implementation or formal path runs
> per result only where the selected claim requires it. Fresh same-
> implementation replay remains lifecycle evidence, and existing external-
> error, exact-negative, formal, release, genesis, and first-discovery rules are
> not implicitly relaxed.
> This correction is operational for the current discover vertical. The
> source-blind high-throughput proposal-to-canonical-verifier path is built,
> and the first bounded multi-input pilot has passed with nine retained exact
> identities. Current work consumes those identities through reference
> comparison and expands search beyond rank two while profiling continues in
> parallel with the remaining external answer-key closure. It grants no
> novelty, release, writer, or product authority and cannot consume external
> rows; promotion-only equivalence, novelty, and selected independent/formal
> checks run only for surviving candidates. The
> [source-blind hot-path audit](docs/reports/source-blind-discover-hot-path-performance-audit-2026-08-20.md)
> now fixes the persistent proposer/verifier separation, full-key reuse,
> poisoned-worker failure boundary, telemetry, and successor order without
> granting novelty or product authority.
> The
> [discover E2E scientific review](docs/reports/source-blind-discover-e2e-scientific-review-2026-08-20.md)
> adds the executable review sequence: proposer/accounting, local validity,
> identity/internal deduplication, three-database disposition and selected
> assurance/admission, then one whole-chain review. A
> stage-local PASS cannot substitute for a connected E2E claim. Repository
> duplication is inventoried now, hot-path duplication is removed under exact
> differential as each stage lands, and broad structural cleanup follows a
> stable connected discovery baseline without suspending disjoint bounded
> search campaigns. Whole-chain review is reserved for changed whole-chain
> claims and shared milestones, not repeated after every local edit.
> The
> [theory-side development execution plan](docs/design/theory-development-execution-plan.md)
> now fixes the dependency graph and parallel waves. The active benchmark,
> category post-freeze wiring, symmetry common-trunk integration, and
> harness/performance lanes advance concurrently; early survivors are retained
> and may close category admission before external comparison. Only promotion
> to the selected `THREE_DATABASE_UNMATCHED` milestone waits for internal
> identity, complete three-database comparison, and selected assurance. The
> essential literature-knowledge lane runs throughout and carries no verifier
> authority.
> ADR 0048 now makes over-defense an explicit execution defect: exact local
> validity and exact equivalence remain absolute for their claims, while
> unrelated benchmark, literature, release, census, product, and compatibility
> closure cannot serialize search development. Tests and second routes are
> selected by proposition and dependency impact. Agent-search display tags are
> useful optional metadata and never a validity condition.
> The persistent canonical-verifier candidate is now implemented: one exact
> worker binds the primary and child runtime contexts and serves separately
> sealed immutable F/R batches while preserving full C1/C4/C5 execution. A
> four-request one-shot/persistent differential was scientifically identical
> and measured 42.597 versus 15.080 seconds. The registered braided successor
> now connects that worker to the real source-blind causal path: one complete
> F batch and every opened parent-bound R batch are verified without another
> verifier process, all returned members remain accounted, and an R producer
> stop remains unresolved. The current focused real-chain control passes in
> 64.67 seconds with 1,899,069,440-byte maximum RSS and zero swap, including
> the all-parent operational-stop
> adversary. Process telemetry is not persisted in candidate identity.
> A separate persistent untrusted proposer candidate now executes one complete
> direct F request and one complete dependent-R request in one Julia worker.
> Its exact outputs match the two one-shot requests byte for byte; the current
> differential measured 23.84 versus 12.14 seconds. The ordinary discover path
> now uses this worker: every request has a durable pre-dispatch intent, complete
> normal-return batch archive, and request-scoped terminal which explicitly
> does not claim process exit. Worker death leaves only a reopenable nonterminal
> intent and an operational-unavailable reason. The real F-to-R production test
> forbids the one-shot proposer and observes one proposer plus one verifier
> worker; the final current-byte success and operational-stop controls passed
> in 55.89 seconds at 1,785,085,952-byte maximum RSS with zero swap. Independent promotion replay,
> identity/internal deduplication, three-database status, qualification,
> release, writer, and product authority remain open.
> The first completed-attempt verifier handoff also now consumes the exact
> terminal-time fresh-loaded process-local capability once instead of reopening
> the same three archives immediately. The focused F-to-R chain drops from six
> to four complete attempt opens while preserving the two cross-attempt parent
> freshness checks, every C4/C5 evaluation, parent-corruption rejection, and
> final persisted-result validation. This is a proved load/parse reduction;
> current wall-time variation does not justify a separate speedup claim.
> One archive-qualified proved F-to-R survivor now also reaches one exact
> scalar braided SP2 identity without rerunning C4/C5 or importing a complete
> family/global-quotient quantifier. The older full-validity R path agrees on
> both F and R SP2 identities as development assurance. Shared scalar-orbit
> code is bound into the flat current component and Runtime closure; the broad
> numbered receipt-backed mega-test remains a historical differential and is
> not a production hot-path gate. A current own-canon successor now revalidates
> two real exact-rational F/R pairs through current C4/C5 and the shared SP2
> core: the source-blind rank-one survivor is an exact known match to the
> rank-one pair and exact-distinct from the rank-two control. This does not
> close the own-canon universe, approximate-root reminting, any external-source
> mapping, novelty, selected promotion evidence, admission, release, writer,
> or product authority.
> A complete current-v2 F/R action-plan successor is now focused-qualified on
> one immutable source snapshot. It accounts for 5,566 occurrences, retains 24
> historical negative assertions as non-reference source assertions, routes 25
> exact F and 35 exact R actions over ten N domains, and types the remaining
> 75 F and 166 R actions unresolved. One C4 batch, parent-grouped C5 batches,
> one captured-source Julia identity process, and occurrence-preserving O(1)
> identity buckets replace per-pair startup and whole-index scans. The exact
> committed 25F/35R requalification passed once in an isolated worktree in
> 507.19 seconds with 1,423,032,320-byte maximum RSS and zero swap; every one of
> the 35 batched R identities matched the singleton route. It remains claim-
> scoped, and all completeness, novelty, admission, release, writer, and product
> authorities remain false.
> A focused-qualified persistence successor now validates the live plan and
> complete index before writing one frozen occurrence-preserving reference
> scope. Reopen and the bounded-rank-two aggregate consumer perform no index
> rebuild and no C4/C5/Julia-SP2 replay; the aggregate does one keyed lookup per
> unique candidate identity, retains every occurrence, accepts positive exact
> equality as a known match, and keeps empty lookup pending. Exact detached
> commit `6b23d74` passed the real integration once: `R1_001` and two
> `R2_001` occurrences were exact known matches, while six occurrences remained
> `PENDING_REFERENCE_SCOPE_UNRESOLVED`. One index build and one scope reopen
> served all nine lookups, with zero post-build C4, C5, or Julia SP2 execution.
> The run observed 175.76 seconds, 1,430,290,432-byte maximum RSS, and zero
> swap; telemetry is verdict-inert. It grants no own-canon-universe,
> three-source, novelty, admission, release, writer, or product authority.
> The registered ordinary discover path now has an explicit action-local
> post-freeze identity successor. It canonically reloads and fully validates
> the durable parent result and archives before computing exactly one survivor
> SP2 identity, then writes and reloads an outer identity projection without
> rerunning C4, C5, or SP2. Focused execution passed in 43.26 observed seconds.
> Exact clean detached commit `062c97c` then passed the registered main-agent
> integration once in 40.99 observed seconds with 1,783,480,320-byte maximum
> RSS and zero swap; those resource observations are non-verdict telemetry.
> The projection explicitly lacks standalone durable identity and runtime-
> attestation authority, so production reference or three-database consumers
> remain open. The compact current-byte Vec(Z2) sentinel now exercises this
> real successor and uses only its later singleton own-canon construction and
> pair comparison as test-only logic. It passed in 72.83 observed seconds and
> ended at the exact own-canon rank-one known match, with all novelty,
> admission, release, writer, and product authority false. It proves the
> deployed identity transition and known-match composition, not finite-
> reference completeness or production reference disposition. The
> source-blind environment removes all seven external-source variables plus
> `KB_DIR` before proposal and survivor verification. No reliable maximum-RSS
> or swap telemetry was captured; telemetry is observational, not a verdict.
> Production rank-at-most-two identity now uses one atomic ordered SP2 batch;
> the singleton route is retained only as a G2 differential oracle. Exact clean
> detached commit `2ecedfae6582a74353bdb08ac42bf7dde1ee2ae3` passed the complete
> released-L0 `R1_001`/`R2_001`/`R2_002` cohort once: 5/5 proved F parents,
> 9/9 proved R occurrences retained as nine distinct SP2 identities, one
> persistent proposer and verifier, eight globally ordered requests, C4=5,
> C5=9, and nine identity evaluations. The live run observed one batch launch;
> that launch count is process-local topology evidence, not durable telemetry.
> It took 55.55 seconds with 1,792,868,352-byte maximum RSS and zero swap;
> persisted validation passed in 3.03 seconds with 76,988,416-byte maximum RSS
> and zero swap, replaying deep Python identity validation while rerunning zero
> C4, C5, singleton SP2, or batch SP2. Relative to the earlier same-cohort
> 142.72-second singleton run, this is one 2.57x/61.1% wall-time observation
> with essentially unchanged RSS, not a general complexity result. The whole
> normalized projections are not byte-equal: only the commit-bound validity
> artifact ID/hash differ, and every other projected scientific field is exact
> equal. The batch result keeps own-canon and all three databases not evaluated; all novelty,
> admission, release, writer, product, census, genesis, and standalone durable
> identity authority remains false.
> Exact detached commit `d9f0fe35194da3623b217ef074ec2d94969f12f3`
> passed the real ADR-0049 reference-scope freeze once, retaining all 3,848
> external occurrences in order: 2,745/677/426 by source; roles
> 2,659/110/653/426; capabilities 2,875/951/22; selector memberships
> 110/22/130; and rank-two action routing 655 rank-mismatch eligible, 2,092
> complete-N-fibre, 22 no-exact, 426 unresolved Kac, and 653 noncategory.
> A shallow-checkout attempt failed before output because required AnyonWiki
> history was absent; a full-history clean checkout passed and reopened the
> scope. The observed 64.37 seconds and 422,723,584-byte RSS were concurrent
> and verdict-inert. This is source-bound scope/routing evidence, not the
> 3,848-record native-full benchmark, candidate comparison, exact-positive,
> `THREE_DATABASE_UNMATCHED`, novelty, or lifecycle authority.
> Exact detached commit `1508504339bb44e4e4e0319eb43a4f08b4f6ca00`
> separately passed the complete released rank-three campaign once: all four
> records/44 nonzero N rows, four nonempty F attempts yielding 16/16 proved F,
> 16 R attempts split into 10 nonempty and six empty normal returns, and 31/31
> proved R occurrences retained as 20 distinct semantic subjects. One live
> atomic SP2 batch evaluated all 31 in order; its launch count is process-local.
> One persistent proposer and verifier made 20 proposer invocations and 14 verifier
> transports. The concurrent live observation was 131.20 seconds with
> 2,397,782,016-byte RSS; persisted validation passed in 7.57 seconds with
> 92,667,904-byte RSS and zero C4/C5/Julia-SP2 reruns. Own-canon and all three
> databases remain not evaluated; this is not a new-category verdict.
> The predecessor action attempt at `8a2423c` rejected stale derived invariant
> bytes before output; this remains fail-closed operational evidence only.
> Exact detached commit `f3d5fdfb976049792b8218cfa357895165d35795`
> subsequently passed the real current-root bundle and factorized rank-two
> comparison. The bundle persisted 2,745 AnyonWiki, 655 available GHY, and 426
> Kac invariant artifacts, with 22 GHY rows typed unavailable. The action
> accounted exactly once for all 9-by-3,848 = 34,632 occurrence pairs and ran
> five unique complete labelled-N fibres with mapping counts 1/1/0/0/1. The
> typed dispositions are 24,445 exact-rank-mismatch plus 104 empty-complete-
> fibre necessary exclusions; 5,877 noncategory pairs not applicable; and
> 67 compatible-rank/no-complete-N, 3,834 unresolved-Kac-role, 198 no-exact-
> comparison, and 107 nonempty-fibre pairs unresolved. It reran zero C4, C5,
> or Julia SP2. Bundle/action observations were 18.77/25.88 seconds and
> 434,946,048/263,979,008-byte maximum RSS while the Kac checkpoint was
> concurrent, so they are non-isolated and verdict-inert. Exact positive,
> `THREE_DATABASE_UNMATCHED`, novelty, admission, release, writer, and product
> authority remain false. At that factorized-comparison freeze, exact-
> presentation or theorem bridges for close fibres and Kac roles were next,
> while later bounded search, high-rank feedback, and internal deduplication
> continued in parallel.
> **Superseded rank-three/reference predecessor status (retained as evidence
> history; current authority is the `a2791a5` successor above):** high-rank
> external validation remains a parallel verifier/equivalence stress
> line. The AnyonWiki rank-nine external-feedback scaffold is now focused-
> qualified, but no real trio or full campaign has run. Its frozen reviewed
> selection is 9 records/31 physical S blocks/151 S+h assertions, while the
> registered profile trio is 3/18/111. The selection is not a source-universe
> selector. Production accepts only the live concrete parser sessions and
> checks the pinned source at runtime; the output retains process-local,
> non-durable provenance and persists neither the source-pin join nor an
> independently replayable execution route. All scientific and lifecycle
> authorities remain false. The Kac categorical-rank-15 scaffold is likewise
> focused-qualified: its frozen pinned-query selection has 11 full-fusion
> records, 7,948 ordered nonzero `N` rows, the `A1_14` source bridge,
> multiplicity-eight `E8_5`, and 121 required ordered fibres including the
> diagonal. The scaffold reuses and hard-binds the existing live source-replay
> and dual N-validity implementations; focused qualification did not execute
> the 11-record production computations. A real 11-record/121-fibre
> checkpoint on the pre-optimization `feda521` baseline was still running at
> this documentation freeze after more than three hours. That concurrent,
> non-isolated observation is operational only; no PASS, campaign-completion,
> or per-stage telemetry is recorded. Commit `c6eb483` removes duplicate
> canonical proof replay, reducing 12 checks to four per record; the focused
> exact differential found the certificate, proof blobs, and scientific
> projection unchanged. The optimized real 11-record run is unrun. Canonicalization is
> proposal-only,
> and the public route fails closed on one-point replacement of its captured
> production runner, source join, N-validity, proposal-only canonicalizer,
> complete-fibre implementation, or direct mathematical callpoint. The compact
> output has process-local provenance with no durable replay,
> execution-provenance, category-equivalence, or lifecycle authority. The
> later frozen cohorts are source-blind A1 level 14 and GHY rank-1024--2002
> streamed profiles. Pilot subsets only locate general hotspots; completion
> replays each full frozen cohort without weakening its denominator, exactness,
> or scientific proposition.
> Commits `594eea5` and `c54324a` now freeze and focused-qualify the complete
> rank-four search scope: ten released records and 214 nonzero multiplicity-one
> `N` rows, with one claim-neutral multi-rank runner and opt-in real harness.
> Independent review passes, but no real rank-four or Julia run has occurred.
> Commit `12b18ec` separately approves and implements only the braided-fusion
> A1 theorem bridge for the common-mode Kac `A1_1` and GHY `kmA1_1`
> occurrences. Serialized output remains a control with every match and
> downstream authority false; only the sealed process-local capability can
> carry the narrow theorem-match authority. Commit `fd20fe4` connects the real
> C7 handoff to that application and is structurally audited, but its real C7
> execution is unrun. Commit `30ac2e5` completes and focused-qualifies the
> occurrence-preserving sparse overlay; independent audit passes with P0=P1=0.
> Commit `65d46a8` connects it to the explicit opt-in harness; independent
> harness audit also passes with P0=P1=0. The qualified route expects two
> common-mode potential theorem edges as a
> two-slot delta inside unchanged 34,632-pair accounting. Because the real
> C7-to-theorem-to-overlay integration remains unrun, that expectation is not
> an observed candidate match or database-fold PASS. Serialized results remain
> controls, and positive match/fold authority remains sealed and process-local.
> Rank-four and later bounded search, the pending real A1 connected run, and
> optimized Kac/high-
> rank feedback remain parallel. Three-database closure does not block source-
> blind proposal, exact validation, or retention; it gates only the benchmark
> and claims that request the finite `THREE_DATABASE_UNMATCHED` status.
> **Superseded exact-commit `4a58d3a` status (2026-08-21; retained historical context):** commit `74b5e01`
> focused-qualifies the watched-only Stage-2 canonical-proof validator but does
> not activate it. Production retains the four-check naive/watched
> compatibility route. The existing 115-ring G1 already proves the released
> corpus/denominator and `direct↔compact↔exhaustive` agreement; it is not a
> ring-by-ring compatibility-vs-watched wrapper comparison. Independent Julia,
> the claim-scoped 115-ring wrapper differential at per-ring G2, the production
> switch, and the optimized real 11-record/121-fibre Kac run remain open. The
> G2 differential does not repeat G1. Commit `b60aff8` focused-qualified the
> rank-three action; exact clean computation commit `b9cd285` has now passed
> its historical replay plus real action and durable replay over all
> 31-by-3,848 = 119,288 occurrence pairs, four exact-N groups with occurrence
> multiplicities 16/6/6/3, 592 factorized groups, and 16 complete-N fibres.
> It supplies scoped necessary exclusions but no exact match or database fold.
> Commit `4a58d3a`
> focused-qualifies the braided-only levels-2--4 theorem decision/application
> for six GHY/Kac occurrences, common-mode in three level pairs. It has no
> candidate joins and no real C7 execution; serialized authority remains
> false outside the sealed process-local capability.
> Preserve the old `feda521` Kac output and terminal evidence before reclaiming
> its resources or starting a competing heavy real job in the same resource
> pool, without inferring PASS. This does not block code, harness, focused
> qualification, or isolated-resource work. The exact legacy level-2 overlay
> successor is being implemented and qualified against the passed rank-three
> dossier; real overlay and C7 remain unrun. Complete the rank-four campaign as
> resources permit. Level 3 requires, in order, the real rank-four result,
> production-bound rank-four adapter/action implementation and qualification,
> a real rank-four three-database dossier, and its overlay; scaffolding may
> proceed in parallel. Only after those consumers are ready, run one
> four-level C7/handoff capability through all level-1--4 theorem/overlay
> consumers in the same process. Do not pay for C7 once per level. Rank five
> and the level-4 candidate overlay follow later. Until these real runs and
> joins pass, no new exact match, per-database fold, aggregate, or
> `THREE_DATABASE_UNMATCHED` status is recorded.
> Python and Julia are complementary, not mutually substitutable. Julia owns
> the declared expensive exact kernels and reusable mathematical contexts;
> Python owns scientific control, source/occurrence accounting, contracts,
> failure typing, orchestration, cheap routing, and lookup. A cross-route
> comparison is development qualification or claim-selected result evidence,
> not a permanent double execution for each candidate.
> The active ordinary-push inventory now binds exactly 51 ordered G0/G1
> entries: 22 G0 and 29 G1, implemented by 48 Python commands, two shell
> commands, and one shared-process Julia aggregate containing four distinct
> module bodies. Fourteen entries are explicit transitions. The aggregate
> creates no shared verdict object, but Julia/package startup and runtime state
> are shared; module wrappers do not prove process isolation. The inventory has
> no semantic selection authority, and a coordinated shell/inventory change is
> human-reviewed rule evolution. The compact known-match sentinel replaces the
> predecessor proposal-adapter test in G1; the predecessor remains callable at
> G2. The full own-canon differential never enters ordinary pre-push.
> The scalar multiplicity-free lane now reaches a causal finite-family package,
> exact quotients, primary and independent C6/C7 evidence, lossless identity
> grouping, and a fresh durable qualification package. An authority-free
> current-view/common-writer candidate now passes the single-package Vec(Z2)
> vertical, including six exact records and interruption/retry/collision
> controls. Two separately qualified rank-one packages with equal mathematical
> identities and distinct memberships also extend the same two records through
> generation two, reopen, recovery, and deterministic clean replay. Release/
> bootstrap, canonical scientific-root comparison, symmetry-package routing,
> and activation remain open; unavailable or boundary-invalid package input
> now fails before creating product/archive state. Current category release
> packages now carry a content-bound exact profile descriptor: supported
> scalar F/R packages traverse the real writer, while a well-formed unsupported
> profile returns no-write `INDETERMINATE` after only the exact package root;
> the first package in the real generation-two control traverses this router.
> The main-agent proposal registry additionally contains an F-only causal
> candidate that archives the complete normal-return F batch and verifies all
> archived members in one homogeneous local process before selecting the first
> proved member. A separate source-blind action now runs a fresh
> `AtlasFIndependent` process over the exact selected F presentation, preserves
> explicit strict-unit coordinates, and emits an independent receipt. The
> exact committed main-agent proposal-to-replay integration passes. The
> immediate agent action executes the independent mathematics once and checks
> the returned exact structure without repeating the same implementation;
> persisted reuse still requires a fresh mathematical replay. The causal
> proposal subprocess also performs one complete archive reopen before return;
> its parent action checks exact self-contained bindings without repeating that
> reopen, while later consumers retain the full persisted validator. A separate
> registered braided successor now tries proved F parents in solver order,
> archives and verifies each opened dependent-R normal return completely in the
> same persistent canonical worker, and stops only after the first proved
> braided child. This closes the local F-to-R handoff, not independent R replay,
> identity, novelty, admission, release, writer, product, census, or genesis.
> Exact committed main-agent integration also passes in 38.32 observed seconds
> with 1,895,858,176-byte maximum RSS and zero swap; the source firewall and
> action-local no-duplicate-validation boundary remain intact. These resource
> observations are not acceptance limits.
> The current
> category-family and A1-symmetry independent-C6 transports now check any
> explicit strict-unit F/R coordinate exactly before normalized projection;
> valid redundant coordinates preserve the existing transport and
> contradictions fail before the Julia kernel. The frozen CR1 predecessor is
> not represented as an independent check and is not reminted without a
> selected current consumer. It carries
> no identity/equivalence, novelty, admission, release, writer,
> product, or genesis authority. The
> symmetry coordinate of the same search line has complete exact A1 levels
> 1--4, one full category
> cross-path, raw causal attempt/package archival, four typed construction-
> presentation memberships, lossless N/F/R transport, fresh subject-bound
> F-then-R validity, primary SP2 identities, and a separately implemented
> per-member local-validity replay. A candidate two-path C6 assurance join now
> binds exact primary/independent subjects and complete execution inventories
> without rerunning category algebra. Independent C7 now separately replays
> all eight F/R subjects for the four ranks, agrees with primary identities,
> quantifies all six cross-member pairs, and recovers the unique level-1
> cross-path match. A focused lane-neutral candidate handoff now binds each
> physical F/R presentation and its six receipts to the same logical N/F/R and
> SP2 identities, then builds the ADR-0042 F/R identities and membership parent
> chain without category algebra. The A1 adapter retains four braided roots,
> eight F/R memberships, 20 generated artifacts, all construction origins, and
> level-1-only crosspath support; a cross-rank physical/logical splice is
> rejected. Exact detached commit `29f11e1` then passed the real levels-1--4
> C7-connected handoff once: the same validated C7 capability produced four
> lane-neutral R roots, eight F/R memberships, and 20 generated artifacts while
> post-C7 algebra, quotient, reference, admission, release, and writer
> entrypoints remained unopened. The run observed 1,475.20 seconds,
> 1,183,219,712-byte maximum RSS, and zero swap. It remains candidate
> identity/membership evidence, not a category/family census or standalone
> durable, cross-lane, reference, admission, release, writer, product,
> own-canon, three-database, or novelty result.
> The
> new current88 observation has 88 profiles, 788 artifacts, and 4,251 typed
> occurrences; one current relation and all four retained admission receipts
> now pass the additive validator. All four real admission manifests also pass
> exact current Runtime/component, closed dependency-DAG, accounting, and six-
> occurrence replay. Full replay now fails closed later when the frozen Layer80
> release-route source-inventory validator rejects flat-current provenance
> profiles; no current88 closure receipt or authority exists.
> The GHY native-profile candidate has now completed streamed primary and
> independent replay for 677 legacy records plus 657 current validation-
> support annex profiles. The annex is not a fourth external database and has
> no union-membership authority. AnyonWiki passed streamed primary/
> independent source-local replay for all 2,745 records under the predecessor
> adapter-defined projection, including all 993
> aggregate F/pivotal/optional-R occurrences; missing optional R is preserved
> as source absence rather than a negative theorem. Kac now passes the same
> streamed two-implementation boundary for all 426 pinned query records, with
> finite query/data-depth scope explicitly non-capability-limiting. The no-
> dedup selector also passes a real 3,848-record replay with an independent
> ordered-membership oracle. The exact ordered selector now additionally
> drives one process-local streamed source-specific primary/independent replay
> for all 3,848 records: AnyonWiki 2,745, GHY legacy 677, and Kac 426. The run
> accounts respectively for 14,477 / 22,133 / 3,206 native items and 12,007 /
> 21,315 / 2,354 terminal raw occurrences, and mechanically excludes the 657-
> profile GHY annex. It writes no persistent artifact and every stronger
> authority remains false. Native-profile blind-product reproduction, the
> record assembler and five dispositions, mapping, source correctness,
> external-error adjudication, zero-unresolved union closure, release, writer,
> product, and genesis remain open.
> A successor source universe now binds all 353 AnyonWiki based-ring detail
> pages (5,393 source items total), and two implementations replay that
> universe. The lossless page inventory covers 3,531 field-family occurrences;
> exact integer N now has primary/independent native reconstruction. Separate
> validation-derived structural implementations, each consuming pinned exact N
> at its input boundary, agree for all 353 rings on the
> based-ring axioms, exhaustive basis-subset subrings, adjoint subring, upper
> central series, and universal grading. Exact comparison closes 723 displayed
> N-automorphisms, 1,145 proper subrings, 1,242 subring/adjoint links, all 353
> adjoint subsets, all 353 upper-central rank sequences, and all 353 grading
> partitions. All 284 upper-series ring-display tokens are retained, and two
> implementations construct complete exact factorized coordinate fibres for
> all 172 transitions. Fifty-three fibres are non-unique, but every compatible
> map has the same original-presentation subring image. This closes the
> presentation-independent comparison for all 47 multi-transition chains
> without claiming a unique generator presentation or display-name truth. This
> validates derivations after external-N input; it is not blind-product N
> generation. The
> three grading-table candidates now have content-bound primary
> and independent exact replay, 350 same-theorem sibling controls, exhaustive
> named-group/Cayley-table and relabeling checks, and strictly `PENDING`
> dossier candidates. Human review and record assembly remain open, with zero
> external-error verdicts. A separate Python/SymPy primary and Julia/Nemo
> replayer now close the candidate-level Frobenius--Perron comparison for all
> 353 pages: both bind the page fusion table to exact `multtab.csv` N, derive
> exact Perron roots, agree on 3,061 symbolic equalities, accept all 3,071 page
> and 3,071 CSV decimals only by strict unique-nearest half-ULP comparison, and
> retain the same ten exact symbolic conflict candidates. Two source-bound
> candidate certificates retain and freshly replay the complete 353-record
> projections, and a strict composer generates ten `PENDING` dossiers while
> preserving all 3,061 matching symbolic rows and 6,142 decimal controls. A
> separate [human scientific review](docs/reports/anyonwiki-fp-symbolic-assertion-human-review-2026-08-18.md)
> confirms all ten exact equalities false at assertion scope without rejecting
> any complete record or the database. The historical dossier bytes remain
> immutable `PENDING` evidence. Ten distinct successors now bind those bytes
> and the report's exact assertion manifest, carry new identities and review-
> confirmed events, and pass a real 353-record fresh-child route into ten
> `OPEN` candidate receipts. No external-error, source-correctness,
> disposition, reproduction, release, writer, or product authority follows.
> The first page-science
> candidate now passes primary and independent replay across all 353 pages:
> 1,500 assertion and 5,071 nonassertion items; 353 symbolic and 353 numeric
> page character-token sections; 346 standard `chars.csv` tables and seven
> unique lossless multiline token grids with zero lexical residual but
> unresolved numeric/character semantics; 307 source SL2-unavailable states.
> A separate 46-record lossless source-occurrence replay passes for 97 physical
> S blocks and 410 S+h ordinal pairings. Human review has accepted the explicit
> dual-first-index source convention. A versioned candidate contract now binds
> its separately audited fourteen-condition equation list, source and reference evidence, two separate
> propositions, full relabelling quantifier, and all-false authority ceiling.
> Corrected Python/SymPy and separate Julia/Nemo implementations now exact-
> join all 46 source-value projections; the replay exposed and repaired a
> primary canonical-root-order defect. The source-datum validity layer now has
> a complete exact primary PARI/GP-or-SymPy route and a separate Julia/Nemo
> route. Their targeted `FR_6_1_0_14` replay agrees on all fourteen equations
> and returns an assertion-level exact refutation candidate. The frozen current
> 410-pair campaign now passes exact primary/independent replay across all 46
> records and 97 physical `S` blocks, partitioning the assertion-level results
> into 382 proved self-consistency candidates, eight exact refutation
> candidates, and 20 typed-unresolved data. Separate Julia/Nemo and Python/
> SymPy paths now derive the exact source-blind modular projection; two finite
> algorithms independently enumerate the complete unit/dual-preserving based-
> ring-isomorphism fibre; and a two-path exact comparator retains all `S+h`-
> compatible maps. The first real sentinel exactly covers the two
> `FR_2_1_0_1` source rows by the anti-semion (`h=-1/4`, `c=7`) and
> semion (`h=1/4`, `c=1`) product subjects respectively and
> exactly rejects both crossed pairings. This remains process-local assertion
> evidence. The exact join also passes over the live causal product-projection
> execution and live primary/independent source-parser executions; the answer
> key opens only after the source-blind package and projections freeze. The
> complete current process-local product/source campaign now runs all 46
> records/410 assertions against the four-assurance denominator: 780 exact
> comparisons over 41 complete fibres return 2 covered, 388 with no isomorphic
> based ring in that denominator, and 20 typed source-exact-datum unavailable.
> An exact scheduling/reuse successor preserves every count and outcome while
> reducing observed wall time from 1734.43 to 935.78 seconds, with about 1.87
> GB maximum RSS and zero swap. Durable comparison closure, broader product
> coverage, and every source-correctness, database-error, record-disposition,
> release, writer, product, or union result remain open.
> Categorification states partition into 214 absent, 134 source
> criterion-negative, and five manual/positive residuals. Exact raw accounting
> is 351 records with five attachments and two with six. This closes source-
> local token/availability/polarity inventory only: character or SL2 truth,
> manual claims, multiline-grid numeric semantics, source correctness, reproduction, and
> disposition remain open.
> ADR 0045's v2 item candidate returns `OPEN` without any record disposition,
> and its real `FR_6_1_2_1` complete-N noncommutativity replay passes. The typed
> external-error admission route passes its synthetic fixture and the real FP
> assertion-scoped successor route. All grading dossiers and the historical FP
> predecessor bytes remain `PENDING`; ten distinct FP successors produce only
> `OPEN` candidate receipts and cannot enter the assembler. Released
> authenticated human-review identity, external-error admission, primary/
> independent execution, route/runtime closure, source inventory/profile, and
> five-disposition assembly remain six explicit blockers.
> The legacy all-entry boundary gate is restored. Its claim-scope successor is
> exact only relative to caller-declared boundary IDs and edges; typed subject
> schemas and deterministic dependency compilers are not human-frozen. It
> therefore reports unresolved `scope_policy`, is never launch-ready, and is
> an explicit pending decision rather than a closed production gate.
> The active order is parallel rather than benchmark-first. After the exact-
> commit connected identity integration, bounded verified search starts and
> retains exact valid identities. At the same time, external-benchmark
> profile/comparison completeness, released item evidence, five-disposition
> assembly, exact product scopes, source-blind genesis, zero-unresolved three-
> source validation, and the independent repeat continue as the benchmark and
> three-database-status workstream. High-rank replay continuously feeds
> verifier/equivalence performance work; complete authenticated comparison is
> required for `THREE_DATABASE_UNMATCHED`, not for starting the pilot.
> The older 690-, 85-profile, 1,015-artifact, and fresh 1,019-artifact numbers
> below are valid point-in-time artifacts, not current aggregate status.

> **Claim-scoped validation checkpoint (amended 2026-08-15):** ADR 0044 separates
> repository/current-kernel development validation from current-provenance,
> explicit migration/archive, scientific-milestone, and production-activation
> propositions. The one vendor-neutral push entry now contains repository
> checks plus a fixed cross-cutting scientific kernel; focused changed-surface
> tests remain mandatory before commit. Unreleased candidate versions are not
> compatibility obligations, and whole-repository provenance SHA chains are
> reminted only for the milestone/release claim that owns them. The
> harness-specific 900-second cutoff has been removed. A previously overbroad
> run was interrupted as operationally `INCOMPLETE` after 89,978.33 seconds in
> final assembly/state identity revalidation, after its new receipt-ordering
> controls had executed. The isolated v1/v2/v3 receipt-ordering control now
> passes in 3.53 seconds without changing the downstream scientific replay
> requirement. The latest direct scalar/A1 route capture remains frozen
> diagnostic evidence (690 artifacts and 6,615 typed occurrences); its
> mathematical routes and independent C7 controls pass, while C8, current
> canon, uniqueness, release, writer, product, external-union, and genesis
> authority remain false. Its current provenance successor is a milestone task,
> not an ordinary-push compatibility requirement.

> **Solver-verifier full-validation safepoint (updated 2026-08-08):** the
> complete current scalar/A1 proposition chain and ADRs 0039--0042 were
> re-audited before the changed 85-profile full vertical. The audit found no
> defect that invalidates an existing local category-validity or mathematical-
> identity result, but corrected incomplete R-to-F origin-support coverage,
> optional Layer-B construction coupling, an incomplete downstream no-algebra
> guard, an under-bound Julia archive-root projection, downstream N-replay
> ownership, route-schema field ownership, and historical/current Runtime
> selection in the independent reader. The corrected fourth full vertical
> passes in 8,183.01 seconds with maximum RSS 1,139,916,800 bytes and zero
> swaps. It is qualification/regression evidence for the named rank-two
> multiplicity-free scalar/A1 case, not the production per-candidate hot path
> and not evidence
> for matrix, high-rank, census, external-union, writer, or genesis authority.
> See the
> [full audit report](docs/reports/solver-verifier-chain-and-plan-pre-full-validation-audit-2026-08-07.md).

> **Post-validation outbound science audit (2026-08-08):** the subsequent
> repository-wide review repaired three release-boundary defects: legacy
> short-spine mutation is now restricted to an explicitly injected isolated
> temporary fixture with explicit `VALID` evidence; the 18 historical
> `UNDER_REVIEW` NOCAT propositions have no restoration target and must be
> independently re-adjudicated; and the unavailable public native writer now
> rejects before all algebraic preflight. Python/Julia resource exhaustion or
> interruption is no longer converted into scientific certificate rejection
> on the audited replay paths. The process-local v1-to-v2 proposal bridge also
> passed independent adversarial review, but proves neither producer execution
> nor durable/arbitrary-interruption losslessness. The later amended D5 policy
> is accepted, but its causal attempt/topology and production transaction are
> not implemented. Immutable activation, current view, writer, product,
> novelty-v2 activation, external union, and genesis remain open. See the
> [outbound science audit](docs/reports/theory-outbound-science-audit-2026-08-08.md).

> **GAP/decision-audit checkpoint (2026-08-08):** the first proposal-only GAP
> 4.16.0 baseline independently replays the complete exported weighted
> character tables for fixed `Rep(S3)`, order-22 `Rep(D11)`, and `Rep(A4)`
> controls and exhausts their complete unit-preserving full-N isomorphism
> sets. Reported class orders, conductors, probes, relations, packages, and
> executable provenance remain explicit no-authority observations. A second
> faithful-coloured-graph differential matches
> the repo's exhaustive `Aut(N)` oracle element for element on `Vec(Z4)`,
> `Vec(V4)`, `Rep(A4)`, and `Vec(S3)` (16/16 permutations and all 408 dense
> coefficients); feature omissions fail closed and backend misses remain
> nonterminal. A third fixed `V4` F/R orbit/stabilizer differential reconstructs
> the complete six-element action, proves all 108 right-action equations, the
> three-point orbit and two-element stabilizer, rejects 54 wrong-action
> equations, and replays all 18 edges through the repository Julia paths.
> These proposal trials supply no general category, equivalence, release,
> writer, product, runtime, or executable-source-binding authority. Separate read-only
> audits show that literal volatile-completion retention cannot be proved by
> root-last rerun; a synchronous journal proves only an acknowledged prefix,
> not every complete table that existed before acknowledgement. The amended
> human D5 decision accepts `normal_return_batch_archive_atomic@v1` as the
> common floor, conditionally requires an acknowledged prefix or smaller
> atomic batches for non-replayable routes, and keeps C8 checkpoints separate.
> Its category and raw A1 causal attempt/package paths now pass their declared
> deterministic scopes; durable acknowledged-prefix support for any selected
> non-exactly-replayable route and immutable production activation remain open.
> The novelty path needs source-specific category-reference
> roles plus invariant/profile conventions before own-canon-v2 release and a
> typed consumer. The independently reviewed release-unit audit further
> separates the mandatory exact-byte portable package from its external trust
> anchor, requires independent authority-acceptance, execution-influence,
> source, and occurrence closures rather than
> treating “85 profiles” as a release projection, and keeps D5 as a gate only
> for production-transaction/origin-handoff/writer authority. The D5 choice
> and the amended first scalar/A1 scientific release scope are now recorded.
> `complete` is one-presentation completeness, not a scalar/A1 census; any
> future matrix release must prove either a disjoint genuine-multiplicity
> domain or exact compatibility on scalar overlap. RU-A-prime is now accepted:
> it projects only the selected authority while preserving all broader
> candidate work and requires a direct common-engine bootstrap plus four
> independently reconstructed closures. Novelty-v2 and the external trust
> record remain explicit human decisions. The first authority-free checkpoint
> mechanically rejects the current 151-module adapter closure because it
> reaches Runtime-v10--v12 and the matrix adapter. A persisted exact descriptor
> snapshot and a stdlib-only independent reader both derive all 85 profiles
> from one typed root with zero authority. A second exact binding plus
> independent reader accounts for all 170 callback definitions and their 15
> repo-local source files, including factory-local functions and lambdas
> without pretending they are importable top-level symbols. The fixed direct
> compiler now reconstructs the exact 85 descriptors and 170 callback bindings
> without importing the historical compiler, matrix adapter, or
> Runtime-v10--v12. Its static graph has 114 modules, 483 import edges, and 16
> declared dynamic resolver sites. Exact registry resolution expands this to
> 120 modules and 17 entrypoint roots; its dependency rules name 284 files,
> while syntax finds 266 existing repository paths and 68 reference-only gaps.
> None of those differences is called dormant. The combined direct compiler
> plus 105 callback-definition seeds conservatively reaches 911 functions in
> 77 modules through 1,883 resolved body-call edges. It classifies 1,245 exact
> runtime leaves, retains 2,740 unresolved dispatch sites, and proves one
> exact-`None`-guarded callable parameter unexecuted only in its positively
> resolved contexts; upstream unresolved dispatch prevents a global
> non-reachability claim. Fixed propagation proves 101 file reads, including
> 36 old-table omissions. Eighty-six fixed path names remain distinct evidence;
> 12 old omissions have path-name but not target-byte influence. Twenty path
> roles remain outside selected reads, 12 explained only by the separate CLI
> graph and eight by neither selected nor CLI fixed-read proof.
>
> The context-sensitive import audit separates 1,115 lexical imports into
> 1,100 module-initialization sites, one positively reached body import, and 14
> not-yet-positively-reached body imports. Its selected local graph has 114
> modules and 478 edges. Seven hundred four selected initialization calls add
> 53 functions outside the callback graph, giving 964 combined positive
> callables and 109 fixed reads while preserving the same 36 old-table
> omissions. All 318 unresolved external-call sites retain 19 exact lexical
> import associations: 201 are stdlib roots in the audit interpreter and 117
> are non-stdlib roots (`jsonschema` 115, `sympy` 2). Runtime target identity,
> protocols, transitive package/native bytes, and environment closure remain
> false. The ten exact main-guard calls remain a separate six-entrypoint CLI
> capability with 13 reads, including the 12 script-only residual paths.
>
> The conservative repository-byte envelope mechanically unions the 284-file
> registered projection with all 266 mechanical references. It independently
> reconstructs and binds 352 exact files (5,994,625 bytes): 86 registered-only,
> 198 common, and all 68 reference-only files. It is a fixed repository
> inventory, not an execution allowlist or a source-closure claim. Its current
> identity is
> `scalar-a1-release-repository-byte-envelope-sha256-3d489025ca73f5da83acee44a48047698594cf382e2ce5543defb53e9c9fbc42`.
> The standalone component and effective projection bind the direct compiler,
> descriptor/callback evidence, gap audit, and independently reconstructed
> envelope, resolve exactly one role/scope, and inherit neither v23--v25,
> matrix, nor Runtime-v10--v12. Their identities are
> `scalar-a1-release-profile-component-sha256-f99e7c377826a3818097066bc2dca6fb6c2ea82f0e4713978040ef686bdba709`
> and
> `scalar-a1-release-profile-effective-sha256-7ba276e2e5738888e6e8f0c13e6274bd1da96619221d7a7e3b1b03197b53a86c`.
>
> A reviewed no-authority semantic seed now fixes the accepted two-route F/R
> proposition, complete-N multiplicity-free eligibility, exact identity and
> equivalence profiles, three adapter stages, 15/16 route roles, four required
> closures, and every deferred claim class without a rank or resource
> threshold. Its identity is
> `scalar-a1-release-semantic-seed-sha256-781c6482279072b745f20248da19bf0c85a7321a17fb68c9b531f92741e14a25`.
> The direct Runtime binds that seed as a tenth exact root alongside
> identity-v19, the stable 85-profile/677-edge graph, and its bootstrap
> sources. Its known repository surface covers 126 local static modules, 535
> import edges, 16 still-open dynamic sites, and 298 mechanical paths. Runtime
> opening validates once and snapshots immutable roots; route retrieval does
> not rerun the audit. The Runtime identity is
> `scalar-a1-release-runtime-sha256-d0658240f267f4b357af375d3339c8fae5cfe3e8d119629a3ee0cee81c2aa638`.
> The successor authority-acceptance audit now binds all ten Runtime roots, 85
> profile nodes, 677 type-acceptance edges, 170 callback slots, all three
> direct adapter stages, and the observed terminal graph's 179 selected
> instance edges. Its identity is
> `scalar-a1-release-authority-acceptance-v2-sha256-a1d752b9ec97c244447f6d3357364d2e09ef934974640f678f6dd9f937de373b`.
> A separate stdlib-only replay now independently reconstructs the two
> Runtime root/component inventories, 85-profile/677-edge graph, 170 callback
> slots, three adapter AST boundaries, the structurally closed and typed
> 1,015-artifact/6,639-occurrence terminal DAG, and the exact 179-edge positive
> acceptance subset. Its receipt is
> `scalar-a1-release-authority-positive-independent-replay-sha256-73a126756cd08df8470dd832064ed0d803d7fe241377dc8a8c84687e9fe7350d`.
> This repairs the predecessor's missing direct-stage evidence; it does not
> turn a terminal occurrence graph or positive-set equality into a complete
> authority graph. The terminal manifest does not carry all payload bytes;
> twelve negative boundary classes still lack persisted complete fresh
> replay, complete independent authority-graph reconstruction remains open,
> and
> `authority_acceptance_graph_established=false` remains exact.
> The later post-Layer-85 audit now seeds execution from all three accepted
> adapters rather than reporting the profile-compiler audit as the whole
> chain. Candidate
> `scalar-a1-release-direct-chain-execution-sha256-11061b152e67fb1a5c99d116115e1547077b119fe9a1aef058828519210e4d4e`
> binds 132 static and 138 registered-dynamic modules, a 389-file mechanical
> repository safety union, 1,154 positively reached functions, and 3,587
> unresolved dispatch sites. The prior 352-file compiler envelope is a strict
> subset with 37 exact supplemental files. Independent receipt
> `scalar-a1-release-direct-chain-execution-independent-replay-sha256-4c4d0b2ba415037df6963366c9ed19d438fb4fd923de9e145e063f43e777364c`
> exactly reconstructs the static, registered, and repository-file sets. It
> does not independently reconstruct the diagnostic call graph or establish
> execution influence, source closure, package, trust, release, or authority.
> A source-level phase audit further shows that these three adapters start the
> downstream acceptance transformation, not the full scientific computation:
> the historical vertical that supplies their inputs imports Runtime-v11/v12
> and performs the primary category algebra first. The 389-file set is
> therefore retained only as a downstream sub-boundary. The next execution
> gate is a direct full-release driver with explicit primary-mathematics,
> downstream, independent-replay, archive, and package-verifier roots, followed
> by mechanical per-phase closure derivation before any access enforcement.
> The first direct-phase refactor now preserves the evidence-bound 83/85
> projector byte for byte and reconstructs the exact historical 80-profile
> ancestor through a separate additive projector. It proves a 176-module
> initialization closure that excludes Runtime-v10/v11/v12, the matrix
> pair/profile path, and historical downstream adapters. The new direct
> validation candidate selects only those direct roots. It is not a full
> producer or release driver: its input routes are still fixture-backed. The
> next bridge at that checkpoint had to consume a freshly frozen source-blind
> `R2_001` whole-category solve, retain both F and all four joint F/R results,
> and only then
> map the unique A1 intersection into exact proposal/receipt/CR-1 bytes.
> That post-freeze interface now exists at additive no-authority candidate
> scope. It freshly validates the promoted source-blind release, retains its
> complete tree plus campaign-manifest bytes, changes only route-local `cat`
> while preserving every mathematical field, mechanically rebinds all F/FR
> orbit, verdict, path, label and unique-intersection metadata to the frozen
> result/comparison sources, verifies all two F and four joint F/R siblings,
> and closes only the unique pair-4 scalar root and the independent A1 root.
> Its hardened control passed in 473.25 seconds at 1,461,174,272-byte maximum
> RSS with zero swap/block I/O. It remains a promoted-release replay rather
> than a fresh N-only producer run; typed release-profile/occurrence binding,
> every sibling receipt, transitive source closure, and every authority remain
> open.
> Separately, the fixture-input-backed direct validation entrypoint has now
> completed the selected 80/83/85-profile release, qualification, and
> origin-support vertical for both scalar and A1 routes. It passed four fresh
> independent Julia origin projections and the final A1 construction binding
> while excluding Runtime-v10/v11/v12 and the matrix candidate. The run used
> 8,203.42 CPU seconds (8,031.83 user plus 171.59 system), reached
> 1,141,637,120-byte maximum RSS, and performed no swap or block I/O. Its
> 19,675.68-second elapsed time includes host sleep and is not a performance
> baseline. This run did not consume the post-freeze handoff and did not rerun
> the N-only producer, so the two passed checkpoints must still be composed in
> one exact execution before any producer/release closure claim.
> The predecessor direct Runtime completed the two-route scalar/A1 vertical in
> 8,007.45 seconds with 1,138,065,408-byte maximum RSS and zero swap. The
> semantic-seed-bound current Runtime `...d0658240` has now independently
> completed the same full current-byte vertical in 8,394.56 seconds with
> 1,139,163,136-byte maximum RSS, zero swap, and zero block I/O. For both
> scalar-two-receipt and A1-shared-receipt routes, the old and direct adapters
> agreed exactly on pure spec/category/membership output; route and assurance
> evidence reminted under the direct roots; replaying the unchanged old
> transform against those roots equalled every direct output and assignment.
> The current run passed the 80/81/83/85-profile closures, Runtime-v12
> partition qualification, four fresh Julia archive projections, crossed-route
> rejection, and the separately ordered optional A1 Layer-B fresh-C7 one-use
> construction binding. Current-byte route-output execution is therefore
> closed at candidate scope for `...d0658240`; this grants no release
> activation or broader claim.
> A separate normal-return run then published the terminal
> `closed-artifact-closure-manifest-sha256-f9952be06b2c7437952c385f0cbab04e9fb0107f92fc2e8d798c5a30489b57e0`
> archive object-first/root-last: 1,015 artifact payloads, 6,639 typed
> occurrences, no links, and approximately 36 MB on this filesystem. It
> completed in 8,304.96 seconds with 1,146,798,080-byte maximum RSS, zero swap,
> and zero block I/O. The archive remains owner-writable and therefore is
> durable local evidence, not an authenticated immutable package.
> A fresh direct-only replay of those exact bytes produced
> `scalar-a1-release-clean-direct-terminal-replay-sha256-b1509ceddcede1ddb0341cd8bf3453d7e702bd7f2f37b610f14e3662af9af3e6`
> in 1,483.08 seconds with 187,596,800-byte maximum RSS, zero swap, and zero
> block I/O. It selected the direct 85-profile compiler, replayed the terminal
> qualification/origin joins, recovered category-coordinate scalar origins and
> symmetry-coordinate A1 origins, and guarded all 31 registered algebra/search
> entrypoints (31 loaded, zero unguarded). That finite entrypoint inventory is
> expressly incomplete: other threads, subprocesses, hostile code copying,
> complete execution influence, exact source closure, independent
> reconstruction, portable packaging, trust, fresh release replay, and all
> authority remain false.
> The first additive independent-Julia successor now preserves the historical
> 30-profile reader unchanged and recompiles the next seven profile
> descriptors. Against the same terminal archive it hash-checked all 1,015
> physical artifacts, generically replayed all 6,639 declared occurrences,
> independently validated the 904 artifacts and exactly reproduced the 822
> occurrences whose dependent profile lies in the first 37 profiles. The
> resolved checks bind both adapter routes and F/R parents through their exact
> source receipt, assembly, state, runtime root, legacy root, based-ring and
> compact semantic-subject joins. The persisted no-authority receipt is
> `scalar-a1-release-independent-layer37-replay-sha256-eb336e46b8144bea5d1c9d51c1f0bd663d54fc879334d3853cc3ac26a86ebaa9`;
> a final idempotent write-once replay completed in 10.05 seconds with
> 834,174,976-byte maximum RSS and zero swap/block I/O. Independent Python and
> Julia controls reconstruct the exact 904/822 projection from the committed
> 1,015/6,639 terminal manifest and reject reminted semantic mutations. This
> closes only the 30-to-37 layer: C7 kernel mathematics, the remaining 48
> profiles, implementation-source influence, all four complete closures,
> portable packaging, trust, fresh release replay, and every authority remain
> false.
> The second additive independent-Julia successor now closes the exact
> 37-to-49 layer without editing either predecessor. It recompiles the twelve
> C6/C6-assurance descriptors, locally validates all 24 added artifacts,
> reconstructs complete N/F/R logical-coordinate universes and deterministic
> transports, replays the resolved wrapper and F-to-R parent joins, and checks
> the primary/C6 assurance cross-lane projection. Together with the predecessor
> this independently validates 928 artifacts and exactly reproduces 1,557
> typed occurrences. The write-once receipt is
> `scalar-a1-release-independent-layer49-replay-sha256-4b5ad2166860779530c9b4aa78bbdeb20f07765ad7a2d8a844a8fd45351c71b2`;
> the final idempotent replay completed in 14.24 seconds with 980,893,696-byte
> maximum RSS and zero swap/block I/O. Python and Julia controls reconstruct
> the exact terminal projection and reject reminted cross-route adapter and
> support substitutions. The receipt deliberately distinguishes validating
> archived C6 mathematical-replay evidence from rerunning the C6 kernel:
> `c6_mathematical_kernel_recomputed=false`. It also records that this
> historical C6 transport profile requires `multiplicity_free=true`, so
> general multiplicity coverage remains false. The remaining 36 profiles,
> implementation-source influence, all four complete closures, packaging,
> trust, fresh release replay, and every authority remain open.
> The third additive Julia successor now closes 49-to-58 without changing the
> 30-, 37-, or 49-profile readers. It recompiles the nine native N/context
> descriptors, validates all 23 added artifacts, and exactly reproduces the
> cumulative 951-artifact/1,905-occurrence projection. In addition to exact
> subject, relation, admission, compatibility-root, and F/R claim joins, this
> reader independently recomputes the complete based-ring axioms, canonical
> based ring, and finite `Aut(N)` action including identity, closure, inverses,
> tensor preservation, and exact order. The write-once receipt is
> `scalar-a1-release-independent-layer58-replay-sha256-f7d7fa4eff5fde19baf031598441420b0df061b4fd0e02961bd46578b6306d6e`;
> its final driver replay completed in 113.15 seconds with 1,518,878,720-byte
> maximum RSS and zero swap/block I/O. Portable Python projection/schema
> controls and Julia mathematical and crossed-route mutation controls pass.
> The reader validates retained E3 evidence but does not replay the E3
> certificate, and it does not recompute F/R category algebra or any global
> quotient.
> The fourth additive Julia successor now closes 58-to-62. It recompiles the
> four presentation-candidate-admission descriptors and validates the one
> Runtime, four assurances, four receipts, and 307 added typed occurrences.
> The cumulative projection is exactly 62 profiles, 960 artifacts, and 2,212
> occurrences. Both route-local F-to-R parent chains and Runtime-v20 source
> bindings are reconstructed. The terminal graph contains zero physical
> candidate-admission-manifest instances, so the receipt explicitly records
> `candidate_admission_manifest_instance_replayed=false`; synthetic F-only and
> F/R manifest controls test the validator without converting absence into
> evidence. Receipt
> `scalar-a1-release-independent-layer62-replay-sha256-c3cb8a4026341885c1d941f3083b7903f06bfd714d6c1d323fb42642fb6f91c0`
> was produced by a 170.74-second write-once replay with 1,856,110,592-byte
> maximum RSS and zero swap/block I/O.
> The fifth additive Julia successor now closes 62-to-66. It recompiles the
> four category-membership descriptors and validates one Runtime, four
> assurances, four receipts, four manifests, and 340 added occurrences. For
> each route it reconstructs the exact SP2 identity from the retained semantic
> subject, joins the admitted presentation to that identity, and proves the
> braided identity's exact F projection and receipt parent. The cumulative
> projection is 66 profiles, 973 artifacts, and 2,552 occurrences. Receipt
> `scalar-a1-release-independent-layer66-replay-sha256-4a964ef858e184a7360a081b9e5a6515eeddf921bfb26fd9317d08de2604aee0`
> was produced by a 226.41-second write-once replay with 1,855,012,864-byte
> maximum RSS and zero swap/block I/O. This is candidate SP2 membership, not a
> rerun of category algebra or a proof of global category uniqueness; release,
> current-view membership, all four complete closures, packaging, trust,
> fresh replay, and every authority remain open. Its predecessor meaning stays
> immutable in the following 66-to-70 successor.
> The sixth additive Julia successor now closes 66-to-70. It recompiles the
> four independent-C7 descriptors and validates the archived 65-file
> mathematical implementation, one Runtime, four replay records, four closed
> manifests, and 414 added occurrences. A third mathematical path exhausts
> each canonical-label minimizer fibre, reconstructs the scalar F and joint
> F/R character matrices, proves every recorded row-Hermite basis is the
> complete saturated integer left kernel, reevaluates every invariant monomial
> in exact QQBar arithmetic, and remints each SP2 envelope. The cumulative
> projection is 70 profiles, 983 artifacts, and 2,966 occurrences. Receipt
> `scalar-a1-release-independent-layer70-replay-sha256-5bb09e7a9cbd1fe210449c1f90bfb50d73b395c5ee84a91aefc79092ac8ab02b`
> was produced by a 305.02-second write-once replay with 2,146,172,928-byte
> maximum RSS and zero swap/block I/O. This closes independent-C7 assurance
> only for the retained complete multiplicity-free scalar/A1 presentations.
> Multiplicity-bearing `equivalence@v2`, F/R category algebra, family
> exhaustion, global quotient or braiding enumeration, C8, global uniqueness,
> release/current-view membership, the four complete closures, packaging,
> trust, fresh release replay, and every authority remain open. Continue
> additively at 70-to-80 without changing any predecessor meaning.
> The seventh additive Julia successor now closes 70-to-80. It preserves the
> complete layer-70 mathematical replay, recompiles the ten release-basis
> descriptors, and validates 24 added artifacts with 3,207 typed occurrences.
> The new reader independently proves both route-local source manifests are
> exact closed projections of the layer-70 graph, recompiles the native
> 80-profile registry, reconstructs all four canonical `spec@v3` transports
> from complete logical N/F/R presentations, and validates the recorded exact
> Runtime. It then keeps membership as a pure presentation-to-mathematical-
> identity proposition while separately replaying all four route/evidence
> assurance joins. Two distinct R presentations remain two memberships but
> have the same complete multiplicity-free mathematical identity; the exact
> pair and one-class partition cover only the explicitly supplied two-member
> scope. The cumulative projection is 80 profiles, 1,007 artifacts, and 6,173
> occurrences. Receipt
> `scalar-a1-release-independent-layer80-replay-sha256-84080e10c8b23428f74e9d3de444fdefde02a8ce5f478544a927917f841b3e48`
> was produced by a 306.74-second write-once replay with 2,250,833,920-byte
> maximum RSS and zero swap/block I/O. It does not rerun category algebra or
> establish multiplicity-bearing `equivalence@v2`, assurance qualification,
> proposal-origin support, current/domain closure, census completeness,
> novelty, global uniqueness, release/current-view membership, packaging,
> trust, fresh release replay, or authority. Continue additively at 80-to-83.
> The eighth additive Julia successor now closes 80-to-83 without changing
> the layer-80 mathematical propositions. It recompiles three candidate
> assurance-coverage descriptors and validates one qualification Runtime, one
> pair-support record, one partition-support record, and 406 added typed
> occurrences. The Runtime has 388 selected archived source components plus
> three typed root occurrences; every selected component byte and the
> base/effective/identity/profile roots are rebound independently. Its fixed
> loader reference is deliberately outside the self-addressed archive, so its
> bytes, independent source-inventory completeness, package, and trust remain
> false. Exact support joins cover both pair/scope memberships with matching
> candidate assurances and the retained partition proof with its pair support.
> They do not consume fresh released assurance or establish released
> qualification. Receipt
> `scalar-a1-release-independent-layer83-replay-sha256-a03c72045f9e704f9fe9bb6b09f5123da39d69a90e4756feb52a859534fa75b2`
> binds 83 profiles, 1,010 artifacts, and 6,579 occurrences. Its final
> write-once replay took 300.71 seconds with 2,198,814,720-byte maximum RSS and
> zero swap/block I/O. Proposal-origin support, current/domain closure, census,
> novelty, global uniqueness, multiplicity-bearing equivalence, fresh release,
> and every authority remain false. At that checkpoint the next additive task
> was 83-to-85; the following paragraph records its completion.
> The ninth additive Julia successor now closes the fixed 83-to-85 terminal
> projection. It recompiles the two selected-proposal origin-support
> descriptors, validates four membership/assurance support records plus one
> partition support record, and exactly reproduces all 60 added typed
> occurrences. From each route source closure it independently validates the
> complete proposal-bundle owner map, excludes origins belonging only to
> unselected proposals, joins the selected proposal to the membership, C7,
> claim/support, and presentation-evidence chain, and derives the four exact
> F/R obligations from the qualified R rows and their required F parents.
> Receipt
> `scalar-a1-release-independent-layer85-replay-sha256-7c5b4299a30b99fbc46a735293b3b6e40a14701682901174c7bf27c388411e6c`
> binds all 85 profiles, 1,015 artifacts, and 6,639 occurrences. The complete
> write-once replay took 315.47 seconds with 2,264,580,096-byte maximum RSS and
> zero swap/block I/O. This closes the fixed terminal *profile projection*,
> not the release unit: proposal origins remain operational provenance rather
> than scientific construction claims, released origin support remains false,
> and independent equality of the authority-acceptance, execution-influence,
> exact-source-byte, and artifact/occurrence closures is still required before
> packaging, external trust, or fresh release replay.
>
> A stdlib-only lightweight record reader now recognizes the canonical selected
> Runtime bytes and exact open/authority fields without importing the full
> Runtime/component/solver stack. It exposes no capability or resolver and does
> not replace full Runtime validation before scientific execution. A separate
> no-authority execution-boundary candidate fixes six roles -- orchestrator,
> producer, single-object verifier, set/equivalence certifier, independent
> replayer, and typed receipt join -- plus immutable canonical-byte handoff,
> fully bound sealed-worker reuse, fresh independent/release replay, isolated
> Python/Julia invocation policy, no truncation, and NONTERMINAL resource
> stops. Its identity is
> `scalar-a1-release-execution-boundary-sha256-9e3f1d7875a8741672546ed13b6192286f7102d0f8a3432b6baf7db380347d45`.
> A path-free current-environment inventory now binds nine logical roots with
> 15,298 entries: 13,060 regular files, 2,151 directories, 87 relative links,
> and 1,189,855,728 regular-file bytes. It separates the nine verifier-core
> Python distributions from the two producer-only SAT distributions and
> retains all 2,808 installed `RECORD` file occurrences. It also binds the
> conservative Julia application, package, artifact, and scratchspace trees
> plus the two native SAT-evidence executables. A distinct stdlib-only fresh
> process reconstructed the trees with `os.walk`, rebuilt Python ownership
> directly from installed `RECORD` CSV files, and matched every byte,
> occurrence, summary, and identity. The primary implementation, independent
> implementation, and schema source bytes are themselves part of the
> inventory identity, which is
> `scalar-a1-release-external-runtime-inventory-sha256-71737ef75c6c3e1a640652456d18a063ab5397adc9bbd7391de76d73417b1195`.
> It is deliberately a machine-specific observation, not the portable
> package: no machine path is persisted, but the current venv launcher and
> control bytes remain relocation-dependent, the Julia version selector is
> not selected, co-present depot bytes are not an allowlist, and excluded
> caches are not yet proved unreachable. The isolated replay also confirmed
> that CPython 3.12 with `-S` does not expose the venv dependency prefix, so a
> sealed verifier must explicitly inject only its bound read-only dependency
> root; that mechanism remains unimplemented rather than being inferred from
> the successful development run.
> The current all-in-one regression and direct terminal replay remain candidate
> evidence rather than a release trust boundary: producer/verifier process and
> dependency separation, causal archive-aware handoff, independent exact
> reconstruction of the complete authority/execution/source/occurrence
> closures, complete external loader/system bytes, portable-package
> replay, out-of-package trust, and every scientific or release authority
> remain open. A separate environment audit rejects reuse of the
> coding-agent sandbox as the verifier release environment: its network,
> optional workspace, machine-local image, mutable build inputs, and default
> resource stops have the wrong trust frame. Only its generic fail-closed,
> digest-selected, empty-environment, and read-only-mount mechanisms are
> candidates for a distinct no-network verifier profile. Historical CR-1 Julia
> runtime-byte measurements are reusable machinery, not a portable or complete
> Python/Julia package closure.
> See the
> [GAP audit](docs/reports/gap-capability-audit-2026-08-08.md),
> [D5 audit](docs/reports/adr0039-d5-retention-decision-audit-2026-08-08.md),
> [novelty-v2 audit](docs/reports/stage1-novelty-v2-activation-audit-2026-08-08.md),
> and [route-scoped release-unit audit](docs/reports/scalar-a1-route-scoped-immutable-release-unit-decision-audit-2026-08-08.md).

> **Solver/verifier preactivation focused controls (2026-08-08):** the
> normal-return archive candidate now binds the complete direct-route bridge,
> publishes objects first and its root last, physically reloads the whole
> closure for every selection, and derives the complete selected-owner set
> from archived v2 bytes. Independent review found and then confirmed repair
> of a blocking private-token defect: a purely in-memory closure can no longer
> mint archive facts, and archive persistence/observation plus every causal,
> scientific, identity, release, writer, and product authority remains false.
> The committed positive archive vertical is fusion-shaped; fixed braiding,
> A1, and empty-return regression controls remain before an all-three-route
> claim. Separately, the real source-blind A1-level-one constructor and scalar
> Julia N-to-F-to-R route intersect at one frozen 298-byte N/F and 377-byte
> N/F/R presentation while retaining both complete two-proposal scalar batches
> and distinct CR-1 roots/origins. After adding the missing unselected-R
> deletion fault, the final focused test passed in 274.25 seconds with maximum
> child-process RSS 1,590,231,040 bytes and zero swap/block I/O. It proves only
> this process-local two-route exact intersection and CR-1 provenance: no
> independent C6/C7, membership, assurance, equivalence, durable retention,
> ADR-0042 release closure, or activation follows. Both controls are now in the
> common pre-push gate. See the
> [normal-return retention audit](docs/reports/successful-normal-return-batch-preselection-retention-audit-2026-08-08.md)
> and
> [two-route intersection audit](docs/reports/scalar-a1-two-route-identical-presentation-preactivation-audit-2026-08-08.md).

> **ADR-0042 selected-proposal origin-support candidate checkpoint
> (2026-08-07):** D11 Layer A is implemented as an additive, authority-free
> proposition rather than as part of category or membership identity. Identity
> registry v19 adds only the `ROS` membership-origin-support and `ROQ` exact
> partition-coverage domains. The 85-profile registry preserves the complete
> 83-profile assurance-qualification predecessor and adds exactly those two
> profiles. The Python projector derives the full selected-proposal owner set
> from the exact CR-1 route source and joins it through membership, assurance,
> admission, primary-presentation, independent-C7, bundle, and origin
> references; callers cannot supply origins or a projection cache. The
> partition support derives every direct selected-scope obligation plus its
> exact `R`-to-`F` membership/assurance parent and coalesces only an identical
> pair. The current scalar/A1 matched case must therefore retain four typed
> `F/R` supports, not only the two selected `R` supports. A separate
> Julia fresh process reopens the fixed 30-profile CR-1 archive, independently
> validates its owner map, derives the selected subset, and grants no
> scientific-construction or activation authority. Structural Python controls
> and Julia subset/superset/crossed/stale mutations pass. Runtime-v12 remains
> the immutable predecessor: the complete current-byte scalar/A1 vertical,
> reviewed typed replay binding, successor Runtime/package authentication,
> and every immutable/current-view/writer/product/genesis authority remain
> open. Layer B mathematical construction edges remain separate claims.

> **ADR-0042 assurance-qualification candidate checkpoint (2026-08-07):**
> The separate D7/D8 support proposition is now implemented without changing
> the pure membership, pair, selected-scope, or partition identities. Identity
> registry v18 adds only the `RPQ` and `RSQ` support domains; the 83-profile
> registry retains the complete 80-profile scalar/A1 base and adds one typed
> Runtime profile plus pair- and partition-qualification profiles. Component
> v25, effective v25, Runtime-v12, and a fixed noncopyable capability-bound
> adapter require at least one matching assurance for every exact member and
> one qualification for every retained partition pair proof. Missing,
> duplicate, crossed, unrelated, collision-bearing, and caller-substituted
> support fails closed. The fresh-process twelve-test aggregate gate passed in
> 1,565.63 seconds with maximum RSS 194,953,216 bytes and zero swaps; these are
> diagnostics, not limits. This closes only the candidate implementation
> blocker. Fresh released assurance, identical-presentation multi-origin
> qualification, authenticated immutable activation, current scope, writer,
> product, external-union, genesis, and general matrix authority remain absent.
> The complete current-byte scalar/A1 vertical subsequently exited zero in
> 18,727.87 seconds with maximum RSS 1,138,475,008 bytes and zero swaps. Both
> scientific routes, the 81-profile common category-v2 closure, the 80-profile
> release-basis closure, and the final Runtime-v12-bound 83-profile partition-
> qualification closure passed. The final sole root covers both exact
> membership assurances and the retained equivalent pair proof without
> changing any pure claim identity. These measurements are diagnostics, not
> limits. The fixed candidate Runtime intentionally retains its current-byte
> activation blocker; this external execution record must be reviewed during
> immutable activation rather than mutating candidate bytes in place.

> **ADR-0042 scalar/A1 release-basis candidate checkpoint (2026-08-06):**
> The science-first post-implementation audit corrected the ADR-0041
> candidate before immutable activation. Mathematical category identity is
> route/environment independent. A membership is now the pure proposition
> `(presentation, mathematical category identity, categorical profile,
> ruleset, exact F parent)`; assurance, runtime, evidence, and origin are
> separate exact support records. Distinct equivalent presentations retain
> distinct memberships to one category identity, while byte-identical scalar
> and A1 presentations must retain one membership plus both assurances and
> all proposal origins. Pair and partition operations use the mathematical
> identity and membership propositions only and run with category algebra
> disabled. Their pure claim identities remain evidence-independent, but a
> separate assurance-qualified pair/partition release bridge is now an
> explicit activation blocker.
>
> Identity registry v17, the scalar/A1-only 80-profile registry, component
> v24, effective v24, and Runtime-v11 are fixed respectively at
> `f543ede0e609f5081fc6bf3c52c5b699c76d000fbff7ab6327a399caaef51e96`,
> `closed-artifact-profile-registry-sha256-5447e7b259dec77d6876ed04ff37633cb33d5a3650e3ff4d5c1187da51e07b81`,
> `4cbb680861d054aa877f1deb37e07db7be6613d4d968470f9d8e1f4ccfd6103d`,
> `719a6f425071be7a30d7a25ecdede2beb966f3467baafb0985a993b648f41ecd`,
> and
> `5d4d964f183f2a73476a9d916029d4a184bec116c314af0ada01c9a16445f3f5`.
> Focused identity, profile, component/runtime, capability, collision, pure-
> membership, singleton-partition, and no-authority gates pass. A 7,451.95-
> second complete run passed every route-local gate and exposed an incorrect
> final singleton expectation: the real scalar and A1 outputs are distinct
> exact presentations with one common mathematical category identity. A
> second 7,413.76-second run closed the corrected pair and partition, then
> exposed a test-only access to `body` instead of
> `canonical_identity.payload`; the focused schema gate now covers that
> reference. The final current-byte rerun exited 0 in 7,534.18 seconds with
> maximum RSS 1,140,375,552 bytes and zero swaps. It retains two memberships,
> two route assurances, disjoint category/symmetry origins, one terminal
> `EQUIVALENT` pair, and one two-member class; all cross-route evidence
> substitutions are rejected and category-algebra entrypoints remain fatal.
> These resource observations are diagnostics, not constraints. Immutable
> release, current scope, writer,
> product, external-union, genesis, and general matrix identity authority all
> remain false or separately deferred.

> **Category-v2 candidate checkpoint (2026-08-06):** ADR 0041's separated
> evidence, membership, three-valued pair, selected-scope, and partition
> records are implemented for the scalar category-coordinate and A1 symmetry
> routes, with an authority-free fresh-replay matrix pair adapter. The exact
> 81-profile closure, component/effective v23, and Runtime-v10 focused gates
> pass. The complete current-byte scalar/A1 vertical also joins the frozen
> source-blind `R2_001` pair-4 output and A1 level one as two exact-presentation
> memberships, one terminal equivalent pair, selected scope, and one-class
> partition under all 81 profiles; cross-route evidence is rejected. The
> 6,981.70-second diagnostic used at most 1,139,212,288 bytes of resident
> memory and recorded no swaps. These observations are not resource limits.
> This is candidate infrastructure, not release or production activation.
> Current-byte matrix and matched scalar/A1 replay pass; fresh release
> assurance, released identities/profiles, independent matrix assurance and
> stable matrix identity where applicable, current/common assembly, the
> guarded writer, external-union qualification, and clean genesis remain open.

> **NOCAT authority correction (2026-08-05):** later statements here calling
> C4 closed or the 18 historical NOCAT rows definitive are superseded. The
> callable campaign binds witness hashes but does not independently replay
> witness content; harvest is disabled and current coverage admits none of the
> 18 until content replay plus remint. A row with no applicable evidence event
> derives `NOT_ESTABLISHED`, never
> `VALID`; the dedicated historical-NOCAT
> recertification disposition reports these 18 as `UNDER_REVIEW`. The Julia
> spine candidate minter rejects their old rows, and the generic short-spine
> mutating entry point is compatibility-only with no writes.
> This prevents a downstream
> consumer from bypassing the harvest gate. Six positive counterexample
> invalidations remain valid and separate.

> **Legacy KB/current-scope correction (2026-08-05):** all 5,560 current KB
> rows are historical `debug` records; the validity registry contains only six
> explicit invalidations and supplies no generic positive baseline. The old
> snapshot assembler and braiding-log writer are now compatibility-only, and
> the historical braided campaign scope is explicitly calibration/reconciliation,
> not a released current-product selector. Cheap routing/full-identity checks
> remain useful for migration tests, but local category receipts, C7 membership,
> release admission, current-scope assembly and the single atomic guarded writer
> are still required before any product row or spine can be current.

> **Integrated Stage-I theory activation correction (2026-07-28):** the
> candidate-scoped discovery gate described below is necessary but does not by
> itself activate the theory product. Activation is conjunctive: it also
> requires a repeated empty-state source-blind product build and complete
> post-freeze validation against the authenticated record-level union of
> AnyonWiki, Gannon--Hoehn--Yamauchi, and finite versioned Kac. Scope expands
> only for that frozen union, a released finite-window/family manifest, or the
> selected discovery claim; this is not an absolute-census mandate. The current
> source-local and dual-lane implementation state lives in ROADMAP, not in the
> historical phase narrative below.

> **Exact balanced local-validity checkpoint (2026-07-29):** the proposal-only
> content-bound lane now binds one complete dense twist presentation to one
> replayed exact R parent, checks every double-braiding block, retains balanced
> non-ribbon children, and derives the complete pivotal presentation through
> the fixed Drinfeld convention. It then replays the pivotal proposition and
> requires ribbon duality to agree with sphericality of that same derived
> presentation. Semion, pointed `Z3`, and genuine-multiplicity `Rep(A4)`
> controls pass. No balanced, ribbon, or induced-pivotal semantic subject is
> minted; scalar child identity, compatible unitarity, global enumeration and
> quotient, general matrix equivalence, release, admission, and product
> authority remain open. Static immutable registry predecessors are now bound
> once by complete canonical document bytes plus fixed schema/version/digest;
> this does not cache or bypass any mathematical proposition replay.

> **Scalar balanced-child/lineage checkpoint (2026-07-29):** a separate
> proposal-only successor now identifies one proved-valid complete
> multiplicity-free balanced presentation under the exact stabilizer of its
> braided parent, identifies its verifier-derived pivotal child under the
> exact fusion-parent stabilizer, and binds the exact Drinfeld lineage.
> Spherical and ribbon-v2 wrappers are minted only for the same child when
> ribbon duality and induced sphericality agree. Local ribbon and non-ribbon
> `Z3` inputs reproduce the byte-identical identities in the persisted global
> refinement bundle; a `V4` control distinguishes six fusion stabilizers from
> two braided stabilizers and balanced/pivotal orbit sizes two/three. The
> registered component closes only the scalar balanced subject role. The
> differently shaped claim-runtime additional-artifact relation validator,
> global child enumeration and quotient, independent mathematical replay,
> matrix equivalence, compatible unitarity, release, admission, and product
> authority remain open. See the
> [focused audit](docs/reports/balanced-scalar-subject-and-lineage-audit-2026-07-29.md).

> **Scalar compatible-unitarity checkpoint (2026-07-29):** a proposal-only
> successor now binds canonical dense exact Gram bytes to one proved scalar
> balanced presentation and the exact existing ribbon-v2 child. Its
> proposition freshly replays the balanced/Drinfeld subject path, every parent
> `F/R` metric isometry, and the same-child Galindo theorem application.
> Positive `Rep(Z2)` is `PROVED_VALID`; its negative-dimension ribbon sibling
> is `PROVED_INVALID`; rejection of one complete positive candidate metric is
> only `UNRESOLVED`. Exact nonreal as well as nonpositive real ribbon
> dimensions are theorem-level child obstructions. A non-unit-modulus `Z3`
> gauge passes with the transformed metric, while non-ribbon and genuine-
> multiplicity inputs fail closed at this scalar profile boundary. Candidate
> components cover parser, primary artifact, proposition, and subject roles;
> the differently shaped claim-runtime relation role remains open. No metric
> existence search, metric quotient, global child census, independent replay,
> matrix child identity, release, admission, writer, or product authority is
> claimed. See the
> [focused audit](docs/reports/compatible-unitarity-content-boundary-audit-2026-07-29.md).

> **Atlas artifact-policy and assurance checkpoint (2026-07-29):** accepted
> ADR 0032 and subject/artifact proposal registry v10 separate semantic role
> coverage from artifact-instance
> count. Every required role needs at least one validated instance with no
> arbitrary upper bound; every distinct supplied instance is retained and
> checked; coalescence merges only exact repeated obligations; witness parents
> and connected extras cannot replace coordinate anchors; and absence of a
> positive witness is nonterminal. Role applicability is value-scoped: a
> positive UMTC's mechanically compiled effective roles explicitly contain
> balanced coordinates and the compatible-unitary metric, while a proved
> negative requires affirmative negative evidence rather than that witness.
> The proposal CL runtime now rejects missing roles, duplicate exact
> references, wrong-subject artifacts, witness/extra substitution, and
> disconnected extras while retaining all distinct validated alternatives.
> It also enforces conjunction polarity: positive UMTC requires both exact
> same-child parents true, whereas negative UMTC requires at least one exact
> same-child parent false. V2 CL/AS/AT records now each bind one proposal-only
> assurance bundle. AB v1 binds the exact assertion and outcome to one
> self-contained complete proof-artifact package, freshly replays its bytes,
> proves the evidence/replay bijection, and checks layout-neutral support
> accounting. These remain caller-supplied proposal callbacks; the AB does not
> prove expected-run output completeness. Released content-bound
> coordinate/metric/relation and assurance validators, expected-run receipts,
> guarded admission, writer, migration, and product authority remain open.

> **Atlas admission/state checkpoint (2026-07-29):** the proposal-only MC-4
> mechanism now has content-derived validation-suite, admission-receipt,
> monotone closed admission-manifest, dependency-impact, validity-event,
> lifecycle-event, and state-fold identities. Event absence is never a validity
> baseline: an exact receipt is required. Required-profile and premise
> dependencies close mechanically; every validity transition has one explicit
> predecessor, rejects no-ops and sibling heads, and carries complete impact
> accounting for an exact manifest. A later manifest may add receipts but
> cannot remove inherited ones, and a current fold requires impact to be
> recomputed for newly admitted dependents. Lifecycle retraction, timeout, and
> nominal supersession have no implicit scientific-invalidity authority.
> Transaction-local memoization compares complete canonical bytes and is
> discarded after each public validation. All receipts and folds still say
> proposal-validated/not-released; released content-bound validators, actual
> guarded admission, released assembly authority, and the product writer remain
> open.

> **Atlas post-admission gate checkpoint (2026-07-29):** proposal-only
> expected-run manifests now bind an independently replayed exact root set and
> complete logical CL/AS/AT closure; the completion receipt freshly unpacks a
> physical bundle and compares both sets exactly. Availability and
> current-policy coverage have separate scope-specific predecessor events and
> deterministic folds. Missing events are `NOT_ESTABLISHED`, no-op/sibling
> histories reject, and neither axis changes scientific validity. Availability
> requires every admitted historical claim and its complete resource closure;
> policy coverage retains every active effectively valid record—including
> records later found to carry unequal exclusive values—and checks a
> complete required/optional claim-key partition. Tests cover omitted logical
> items, root/closure mismatch, partial observations, retracted-but-valid
> claims, blocked gates, and sibling histories. All outputs still deny product
> authority; released components and product authority remain open.

> **Atlas assembly checkpoint (2026-07-29):** proposal-only MC-4 now has a
> typed current-conflict fold, complete assembled-spine revision, independently
> replayed release-scope manifest, and nonmutating guarded-writer proposal.
> Policy coverage retains and covers all ACTIVE/effectively-VALID records;
> equal values retain every independent proof, while unequal exclusive values
> form typed conflict groups and block assembly without changing scientific
> validity. Assembly mechanically proves that every admitted CL and in-scope
> AS/AT key belongs to the policy scope, that policy current claims are exactly
> the full active/effectively-valid state set, and that expected receipts,
> availability, normalized-edge history, artifacts, and supersession closure
> are complete. The blind scope callback fixes the exact expected spine set;
> the writer check requires exactly one active assembled revision per expected
> spine and returns `NO_WRITE_PROPOSAL_ONLY`. Full adversarial replay passes;
> released content-bound validators and an actual product writer remain open.

> **Typed-edge and global catalog checkpoint (2026-07-29):** MC-5 now has a
> proposal registry for eight exact role-typed construction, reverse, Deligne-
> product, and external-validation profiles. The edge key is the MC-4 claim
> subject, its positive role-typed result is the exact claim value, and the CL
> remains the edge-record identity. Structural controls retain Deligne factor
> multiplicity, replay reverse involution rather than inferring it from a name,
> reject wrong endpoint/equivalence levels and shortcut evidence, keep failed
> candidates as AT records, retain independent equal proofs, and type unequal
> outputs as conflicts. The A1 level-1 integration binds a fresh complete
> `N/F/R` construction and ordinary exact verifier/identity path to a real
> construction-edge proposal. Per-spine conflict folds were found insufficient
> when a disputed output could select a different spine, so ADR 0033 adds an
> independently replayed finite selected-run scope and one global edge-catalog
> fold. Every selected edge key requires exact CL/AS/AT disposition; all current
> values for that key meet in the same conflict report; product construction/
> relation edges and external validation-annex mappings are disjoint; and a
> nonmutating writer requires one global active revision. This closes proposal
> mechanism semantics, not universal relation enumeration or product authority.
> Released content-bound profile witnesses, real reverse/Deligne validators,
> lossless historical migration, and actual product/annex writers remain open.

> **Legacy-disposition and public-view checkpoint (2026-07-29):** MC-6 now
> has a proposal-only mechanism over ADR 0023's single all-root universe. Every
> MUI is independently typed as an identity or semantic occurrence, receives
> one immutable evidence-bound disposition, and enters an exactly-once
> manifest. The identity and semantic vocabularies cannot authorize one
> another; current/regenerated/reminted/annex dispositions require an exact
> successor reference, but no migration link supplies product coverage or
> current authority. A separately replayed query scope classifies product,
> assessment, and annex records, and a deterministic fold exposes mutually
> scoped `current_admitted`, `historical_asserted`,
> `nonterminal_assessments`, and `validation_annex` views. Migrated successor
> links never populate the current view. Snapshot counts require an explicit
> finite subject domain and separate proved true, proved false, unknown, and
> conflict; false needs current admitted support and absence stays unknown.
> A content-bound proposal policy registry fixes the admissible classifier,
> disposition, record, scope, routing, and count semantics; unregistered
> caller-selected profile meanings fail closed. The registry does not release
> the callback implementations or prove domain membership and claim/support
> correspondence.
> Omission, duplicate, cross-kind authorization, missing-successor,
> annex-to-current leakage, cross-view duplication, and undeclared-denominator
> controls pass. This closes proposal mechanics only. The complete real-root
> census and dispositions, released content-bound components including the
> count domain-membership/claim-state/support validator, citable views,
> three-campaign validation sandwich, clean genesis, and product/annex writers
> remain open.

> **Category-coordinate release checkpoint (2026-07-28):** clean snapshot
> `703d0b8` generated and freshly replayed the complete declared
> multiplicity-free ranks-1--7 based-ring window. Counts are
> 1/2/4/10/16/39/43; the 115-ring cross-rank artifact has
> `REPLAYED_FINITE_WINDOW_EXHAUSTION`, and three replay paths produced identical
> canonical release bytes. The release-only single writer has now promoted the
> seven `rings@v2` files and published `category-l0-canon@v1` last; product
> intake and the historical braided calibration campaign, reconciler, and dashboard all
> fail closed unless that complete manifest-bound canon validates. Adversarial
> file-universe, digest, release-binding, and no-legacy-fallback controls pass.
> This closes the declared based-ring first quantifier, not categorification,
> higher multiplicity/rank, absolute census, or Stage-I product activation.

> **Symmetry-coordinate release checkpoint (2026-07-28):** clean snapshot
> `613ebcf` ran and freshly replayed the complete finite simply connected,
> positive-chiral A1 S1 manifest at levels 1--4. The dedicated writer promoted
> 18 canonical files under `symmetry/a1_s1_levels_1_4_release_v1/`; the family
> replay has `FAMILY_PARAMETER_COVER_REPLAYED`, binds artifact-set SHA-256
> `6c9ce5347db6761d276d5dc7671ef4d9e2af6f0a5951f43b6b6da0d441ec9e77`,
> and was independently regenerated again before promotion. Every member has
> complete exact N/F/R, one unique released-L0 based-ring leaf, and the ordinary
> scalar F/joint-FR spine identity. This is not a category-equivalence inference
> from ring equality and grants no unlisted level, broader family, compatible
> unitarity, microscopic realization, rank census, or product activation.
> Subsequently, clean snapshot `56b25b5` solved the matching released
> `R2_001` leaf from N-only input without reading the symmetry release. The
> strict category path replayed complete global coverage and quotienting for 2
> F orbits and 4 joint F/R orbits; only after freezing that evidence did the
> comparison load A1 level 1. Fresh general verification found exactly one
> joint-F/R identity match, pair 4. A second full solve reproduced scientific
> projection SHA-256
> `7c56d4b6c849ff532cd0635ead11a33debd84a1bb6d81fac442f13e6a9a2ddb7`
> before writer-only promotion with `FULL_CATEGORY_CROSSPATH_REPLAYED`. This
> closes the concrete cross-path proposition only. Lossless scalable
> based-ring identity remains required before high-level expansion.

> **ADR-0047 successor correction (2026-08-20):** the 2026-07-27 discovery
> correction below is retained as phase history. The active finite status is a
> new internal product identity plus `THREE_DATABASE_UNMATCHED` over the frozen
> AnyonWiki, GHY, and finite-Kac category-reference scopes, with claim-selected
> assurance. Open literature is agent proposal/theorem-strategy knowledge, not
> an admission gate or a universe that must be exhausted.

> **Current discovery-milestone correction (2026-07-27):** the active Stage I
> theory milestone is candidate-scoped, not a universal classification claim.
> It closes on at least one previously uncatalogued complete exact category at
> its claimed profile, independent replay, exact candidate-specific
> equivalence, and a scoped novelty dossier. Historical global
> completeness/classifier language below belongs to the retained census and
> genesis program and is not an admission prerequisite for that first
> discovery. Current gates and order live in ROADMAP §5.1--5.3 and the
> [Stage-1 capability-boundary audit](docs/reports/stage1-theory-capability-boundary-audit-2026-07-27.md).

> **Claim-lane correction (2026-07-27):** ADR 0024 preserves one exact
> verifier authority but rejects an unconditional linear verifier ladder.
> Blocking work is compiled from the categorical profile and scientific claim
> scope. Optional stronger data, multiplicity, and implementation reach do not
> by themselves request solver exhaustion, a global quotient, refinement
> census, or genesis. The planning registry is implemented; campaign,
> candidate envelope, and candidate-scoped no-ingest contract are implemented.
> The first-positive exact route, fresh replay, candidate-centered scalar
> equivalence, fail-closed novelty dossier, and claim-gated scheduler actions
> are implemented. This is launch infrastructure, not a novelty result. The
> dossier deliberately cannot establish a known match until a released
> replayer authenticates at least one source-record-to-presentation mapping
> that is then proved exactly equivalent. Scoped novelty has the strictly
> stronger finite-database requirement: released replayers must close the
> own-canon and all three external-source universes, authenticate every
> mapping, and reproduce every terminal exact distinction. Open literature is
> handled only after a positive is frozen by a documented candidate-bound
> review of identified plausible matches; database or search absence is never
> novelty evidence, and no exhaustive literature universe is claimed.

> **Completeness-semantics correction (2026-07-25):** historical statements below that call
> the legacy Python `completeness.py`, `braid_completeness.py`, or `discover.py` paths
> `COMPLETE` are milestone history, not current database authority. Zero-dimensionality does
> not certify exhaustive solver enumeration, and failure to find a gauge witness does not
> prove distinctness. Those paths now fail closed unless the distinct count, all strata, and
> the relevant equivalence quotient are certified. Current authority is the Julia exact-core
> pipeline plus replayable coverage and quotient contracts.

> **Theory-audit correction (2026-07-25):** historical `UMTC` and
> `MTC_nonunitary` counts below are not current profile counts. Pseudo-unitarity
> does not prove compatible unitarizability, and bare non-pseudo-unitary
> `(N,F,R)` does not supply pivotal/ribbon data. The external “union” artifacts
> are T/signature corroboration indexes, not object-level unions. Ranks 1--7
> have deterministic enumerator run records, not replayed exhaustion
> certificates. The relative R gauge character in the historical spine mint
> was inverted; all 199 R-spines are quarantined pending remint, while the 98
> F-spines remain valid. Current blockers and order are authoritative only in
> ROADMAP §5 and the task ledger.

> **Coverage/source correction (updated 2026-07-26):** the current audit is RED with
> 325 audit-set leaks, all entries outside current spine membership. All 18
> historical NOCAT assertions are now `UNDER_REVIEW`: their compact grades do
> not supply consumer-side certificate-content replay, and no NOCAT spine may
> be minted from them.
> Only 98/297 spines are current; 199 historical
> R-spines and 4848 otherwise uncovered entries are named-deferred. The old
> 1012/5235 GREEN result is not current evidence. Likewise, the historical
> 46/46 Verlinde fixture checked only the first S block of each successfully
> parsed S-bearing ring, and `KacReference@v0` collapsed T-coincident source
> records. Both require pinned, lossless regeneration before source re-closure.

> **Scope decision (2026-07-25, ADR 0018):** fusion parents retain every
> pivotal/spherical child and braided parents retain every balanced/ribbon child;
> compatible unitarity is a separate proved axis. For the rank-at-most-6 external
> reproduction slice, a pinned lossless census determines `m_external`. The current
> evidence `max N=2` is provisional only. After external re-closure the project expands
> above `m_external`; no finite multiplicity cap is a permanent theory boundary.

> **External membership correction (2026-07-26):** the external validation
> union contains three databases: online AnyonWiki, online
> Gannon--Hoehn--Yamauchi, and the versioned local Kac database generated from
> pinned software and a finite query manifest. Common-mode generation changes
> corroboration independence but never deletes source membership.

> **Discovery/external-error correction (2026-07-26):** ADR 0019 requires two
> independent production discovery coordinates: category-coordinate L0 and
> symmetry-coordinate construction. Neither is a fallback or optimization for
> the other. Historical “corpus error,” `DISPROVED`, and refutation counts below
> are not current external-error verdicts; each must migrate to
> `external-error-dossier@v2`, bind the pinned source/version/record and exact
> theorem, pass the full interpretation audit, replay independently, and
> receive expert confirmation. `FR_7_1_2_12` therefore remains a blind N-only
> solver obligation as well as an external mismatch candidate.

> **Agent/schema correction (updated 2026-07-27):** the committed agent loop
> retains deterministic FIFO execution/adjudication as the fallback beneath
> `main-agent-action@v1`. The main agent now nominates one content-bound
> eligible action, and the kernel rechecks source/snapshot/accounting/
> capability state before lease. `T-AI-PROPOSE` will decide experimentally whether candidate
> generation should remain with the main agent, use on-demand workers, or gain
> a permanent topology-specialist subagent. Separately, the opaque
> `characterization`/`derived` destination is not closed: `T-KB-CHAR` must
> separate intrinsic/refinement claims, construction lineage, and external
> source labels before genesis.

> **Braided coefficient-field correction (2026-07-27):** historical phase
> notes below that describe a small-cyclotomic or Hecke tier-2 scalar
> coefficient-field wall are superseded. The multiplicity-free hexagon solver
> now falls through from its small-cyclotomic performance route to the exact
> embedded primitive field generated by all displayed F-values. The route
> ceiling does not truncate equations or solutions, and witness replay
> reconstructs its declared field independently of that ceiling. This is
> distinct from the versioned fusion-multiplicity `max N` window.

**Audience:** current scientific and engineering contributors
**Status:** historical phase detail; superseded as the coordination view by docs/ROADMAP.md
**Purpose:** show what is complete, what is active, what comes next and what is blocked

This is a historical phase record: current coordination lives in
docs/ROADMAP.md (the canonical stage map) plus the tasks/ ledger. It summarizes
design direction only to orient execution and links to the documents that own
the underlying principles, capability order and scientific meaning. It creates
no scientific verdict.

There is no separate `TODO.md`. The operating machine-readable task ledger lives
at [`tasks/`](tasks/README.md) (append-only `TaskStateRecord` events + the resumable
checkpoint, written via `scripts/task_ledger.py`); it records execution state.
Coordination — accepted current work and its order — is owned by
docs/ROADMAP.md plus the tasks/ ledger; this file is finer phase history. Git versions
each state of this file. The task ledger is not the future authoritative
released-science ledger or its one-time genesis; those remain separate deferred
contracts. The old plan to generate this historical prose view from a future
ledger is retired.

## Historical at a glance (superseded by ROADMAP section 5)

| Field | State at the recorded phase |
|---|---|
| Stage at last phase-history update (live position: docs/ROADMAP.md §5) | **Historical P1/P2 frame:** P1 (Bar 1) complete; P2 (E3 + reach) was in progress. ADR 0009 unified the four scientific decisions, but ADR 0039 supersedes its one-process topology with solver, closed-object verifier, set/equivalence, state, and writer boundaries. The historical classifier, exact-number-field, and validation evidence recorded below remains point-in-time evidence; it is not the current Stage-I blocker list. |
| Active scientific task | **The verifier as a CLASSIFIER over the categorifiable region** ([ADR 0011](docs/decisions/0011-verifier-as-classifier-scope-hierarchy-julia-engine.md)). Scope is a hierarchy — `topological matter ⊋ TQFT ≈ (broadly) categorifiable ⊋ v1 (fusion/modular = (2+1)d topological order)`; **theory** (classified) vs **model** (physical); ceiling = any well-defined topo matter ↔ its theory. `DISPROVED` = **inconsistent only**; every self-consistent object is **classified** (R5 first-class), never rejected for being off one profile. **Done:** `verify_modular` is a classifier — ranks 1–5 (279 categorifications) classified with **0 DISPROVED, 0 ERROR** (83 UMTC / 66 pre-modular / 49 fusion / 31 symmetric / 25 MTC_nonunitary / 11 premodular_nonunitary / 2 fusion_nonunitary / 11 INCOMPLETE / 1 UNSUPPORTED), central charges matching physics. **Closed loop — Stage A DONE** (ADR 0010 linchpin): `db_closed_loop.py` / `db_roundtrip_julia.py` read the Julia classifier's derived twist fingerprint (`twist_h`, emitted per braided object) and match it against the DB's own S/T (AnyonWiki `twistfactors`). Ranks 1–5 (279 categorifications): **83/83 unitary UMTC → ROUNDTRIP_CONFIRMED** (our exact (N,F,R)→S/T derivation reproduces the DB's own listed S/T), **25 non-unitary MTC → derived beyond the DB** (AnyonWiki lists only unitary/pseudo-unitary modular data; our exact Yang–Lee derivation `h=4/5=−1/5` verified against M(2,5)), **0 unitary mismatches**; the only DB structures not reproduced (`FR_5_1_0_10`) sit behind the recognition frontier (11th-root field > `recognize_minpoly_hp` maxdeg 8 → honestly INPUT_INCOMPLETE, upgradeable). **Stage B in progress:** the Oscar/Singular-native **categorification solver** (`prototype/jl/src/Solve.jl`) is BUILT — solves the pentagon in-process via Singular.jl `std` (no subprocess; ADR 0012) + Nemo QQBar recursive-triangular root extraction, then hands each candidate to the exact checker (propose→verify); validated on **Fibonacci (2: φ + Yang–Lee) and Ising (2), all checker-PROVED**. Next: complete MISSING F/R for the **20 rank-8/9 DB rings that ship N + S/T but no F/R** → emit `spec@v1` → verify → match the DB's S/T. **DB-pipeline reality:** AnyonWiki self-checked + Kac-verified modular-data union (`verified_local_db`, evidence-tagged) is a DIFFERENT object set from the classified F/R categorifications — Stage A joins the *shipped-F/R* corpus to its own S/T, not yet the union DB; Gannon–Höhn (2nd independent source) still pending. **Engine finalised** ([ADR 0012](docs/decisions/0012-exact-core-julia-oscar-and-structured-cross-stack-contracts.md)): exact core is ONE stack, Julia/Oscar — sympy is not a co-equal exact engine (empirically it cannot root-find over an algebraic tower: `NotImplementedError` even over Q(√2)), demoted to independent E3 oracle + glue; **cross-stack communication is structured-contract-only** (no interleaved cross-stack string calls in the exact core; `spec@v1` / `verdicts@v1` versioned validated contracts, `twist_h` a structured field not a scraped string). **Scope & path fixed** ([ADR 0013](docs/decisions/0013-scope-axes-v1-deliverable-master-ordering-and-certificates.md), refined by ADR 0018): ultimate scope = **three axes** (object breadth × verification depth × autonomy); **v1 deliverable = a certified-complete classification catalogue** (rank ≤ 6 only within explicitly declared and certified multiplicity windows; ranks 7–9 graded coverage; no finite multiplicity cap is permanent); theory-side completion bar INCLUDES **multiplicity N>1** + the productized **autonomous search loop** (NOVEL beyond the published/corpus (rank, multiplicity) frontier); then the **realization side first** (Levin–Wen model factory from verified (N,F) → numerical (S,T,c) extraction identified by the Stage-A fingerprint matcher → chiral later), theory extensions **demand-pulled** (fermionic expected first); **E4 via single-field integer certificates** (Hecke compositum → `Z[a]/(minpoly)` identities → Lean `native_decide`) — which decouples trust from stack choice; at the completion gate a **stack review** (trusted base → minimal `{Lean kernel + cert checker}`; engineering layers → OPTIMAL path by maintainability/extensibility/community/upgrades; **multi-stack coexistence when safe**: contracts + provenance + upgrade re-validation). Architecture: L0 substrate / L1 registry / L2 classifier / L3 KB / L4 model→theory. In parallel: complex-recognition tail, rank 6 |
| Last completed milestone | On `main` (pushed): **the FULL verifier ladder ported to Julia/Nemo/Hecke/Calcium** ([ADR 0011](docs/decisions/0011-verifier-as-classifier-scope-hierarchy-julia-engine.md)) — `prototype/jl/` pentagon (`verify_fusion_category`) → hexagon (`verify_braided`) → modular (`verify_modular`), exact over `QQBar`; a **layered benchmark** settled the engine (Hecke `compositum` builds the degree-6 field in ~0.5s where **sympy AND Sage both stall >200s**), so the **degree≥3 casus-irreducibilis frontier is broken end-to-end** (FR_3_1_0_3 verified a UMTC ~11s; central charge matches Vec c=0 / semion c=1 / Ising c=1/2). **High-precision recognition** (`recognize_minpoly_hp`, real+complex) + the **general DB framework** (`db_verify_julia.py`): a full **ranks 1–5 run** = 279 categorifications, 0 TIMEOUT, **83 verified UMTCs** (pinned Julia env `c5687c2`). Lean stays E4; sympy → E3 oracle. A latent bug it surfaced (FP vs categorical dims → false-DISPROVED non-unitary MTCs) drives the **verifier-as-classifier** reframe. Prior: P1 complete (L5 unitarity, R5, R4 stratification), Singular-as-solver, is_zero on QQbar (`15c391a`) |
| Released scientific capability | None; the slice is a prototype, not release-graded (no authoritative-source curation or independent review yet) |
| Blockers | See ROADMAP §5. C4 computation produced 18 candidate `EMPTY` artifacts and six exact invalidations, but NOCAT authority is reopened: consumer-side content replay, fresh whole-set replay, and successor-profile remint remain required. The full-ideal surviving child-chart route and constructed exact survivor are implemented; later blockers include governed positive-strata evidence, braided field/count closure, unitary/refinement scope, released matrix `equivalence@v2`, external object mapping, and final spine/current-view remint. |

## Completed work

### D0 repository foundation

D0 established the project and repository floor:

- the project principles, scientific and system overviews, capability roadmap
  and Project Continuity mechanism;
- a documentation hierarchy with explicit audiences, status and purpose;
- a lightweight deterministic privacy lint, focused synthetic test and short CI
  workflow;
- commit, push, privacy-remediation and documentation policies; and
- a private remote with successful repository-check CI for the milestone.

Evidence: commits `b061b0b` and `212ec71`, the versioned scripts and workflow,
and the corresponding remote repository-check results. D0 produced engineering
evidence only; it released no TQFT verifier, reference set or scientific claim.

### Post-D0 design review

The project reviewed program-evolution search as a later proposal method,
defined its separation from exact verdicts and completeness certificates, and
audited the repository-wide documentation structure. The result is the
[candidate-search design](docs/CANDIDATE_SEARCH_DESIGN.md) and clearer document
authority routing.

Evidence: commit `014f255`. The search design remains a hypothesis to test only
after T0 and the first exact verifier slice.

### Based-ring prototype vertical slice

A thin end-to-end scientific slice now exists, built as a user-directed tracer
bullet ahead of the formal `TASK-0001`/`TASK-0002` scoping:

- an exact `BasedRingProfile@v1` engine (`prototype/verify_based_ring.py`)
  returning PROVED / DISPROVED / INPUT_INVALID / INPUT_INCOMPLETE with a
  localized counterexample, at `EXACT_CERTIFIED`;
- a Lean 4 counterpart (`prototype/lean/BasedRing.lean`) certifying the same
  axioms in the kernel (`decide` / `native_decide`), which raises a presentation
  to `VERIFIED` for the theory lane; reproducible `lake` target, toolchain pinned;
- an 11-example test set (7 positive, 2 refutation, 2 input-failure) spanning the
  physics-chosen cases, each with the expected outcome and replayable;
- a pre-ledger content-addressed store, append-only records and replay
  (`prototype/store.py`, per [ADR 0003](docs/decisions/0003-pre-ledger-persistence.md)),
  with one query/dossier.

Evidence: commits `35e4a21`, `78bb39b`, `ff78f90`, `94af487`.

This is a PROTOTYPE, not a released capability. Still owed for release grade:
authoritative-source locators and independent curation review for the fixtures
(`TASK-0002`), the formal T0 scope document (`TASK-0001`), the UNSUPPORTED /
non-simple-unit boundary, and the release admission bar. The two engines check
the same axioms and agree on their overlap, so the `EXACT_CERTIFIED` → `VERIFIED`
elevation is sound for the based-ring layer.

### Categorical ladder to the UMTC (exact / E2)

The exact verifier ladder now runs from a based ring up to the terminal object of
[ADR 0004](docs/decisions/0004-tqft-boundary-and-realizations.md) — a unitary
modular tensor category (a (2+1)d TQFT object) — each rung a necessary condition
checked before the next:

- `verify_fusion_category.py` — the pentagon equations (F-symbols); domain
  arithmetic in the F-symbols' number field + fusion pruning; multiplicity N>1 → UNSUPPORTED;
- `verify_braided.py` — the two hexagon equations (R-symbols), with the same pruning;
- `verify_modular.py` — derives the quantum dimensions, twists, S-matrix and the
  chiral central charge `c` (Gauss sum) from `(N, F, R)` and checks modularity, as
  **exact arithmetic in the modular data's number field** (`numberfield.Field`).

All zero tests are **exact** — `numberfield.is_zero` via the minimal polynomial / a
fixed algebraic-field domain — never a numerical threshold (ADR 0006 §7).

Validated on four UMTCs with the physical invariants reproduced exactly: Fibonacci
(`S = (1/D)[[1,φ],[φ,-1]]`, **c = 14/5**), Ising (`d_σ = √2`, `θ_σ = e^{iπ/8}`,
**c = 1/2**), the semion (`θ_s = i`, **c = 1**) and the toric code (**c = 0**);
plus a symmetric category Rep(Z₂) → `NOT_MODULAR` (degenerate S), and
pentagon/hexagon refutations → DISPROVED with localized residues. The Ising and
toric-code F/R data were pinned by solving the pentagon/hexagon with the checkers
used as an oracle — no external input.

Alongside the ladder, the TQFT boundary and realization design were fixed:
[ADR 0004](docs/decisions/0004-tqft-boundary-and-realizations.md) (object = UMTC + c;
lattice = the primary realization; action = a field-theory presentation) and
[ADR 0005](docs/decisions/0005-realization-production-topology.md) (parallel
discovery streams joining at the object; identity/realization factorization),
with the `EFT_CORROBORATED` / `EFT_DERIVED` non-Lean rungs added to
[credibility grading](docs/CREDIBILITY_GRADING.md) §4.

Evidence: commits `a2d02c4`, `9ba0d9a`, `509972d` (ladder), `ca31935`, `19a81ad`
(thickened fixtures), and `66c80e9`, `dd677ec`, `354c73b` (design — ADR
0004/0005/0006). Still a prototype: the E4 (Lean) lane covers only the based-ring
rung; the categorical ladder above it is E2 (exact, sympy). Owed: the E4 climb
above based-ring, productizing the categorification solver (ADR 0006), the L3
lattice lane, and sourced curation.

### Verification-engine design and the categorification solver

The long-term verification architecture is fixed by
[ADR 0006](docs/decisions/0006-verification-engine.md): a solver *proposes*
(untrusted, any method) and a checker *certifies* (trusted, exact → Lean); no
external database is ever a dependency; certificates form a cascade graded by
trust basis; completeness and highest-credibility are graded "highest-reachable +
blocker" targets, lane-relative; and the lattice realization stays the primary
target (ADR 0004/0005). A **categorification solver** (`categorify.py`: fusion ring →
F-symbols, by solving the pentagon) is prototyped and productized behind the checker:
from the Fibonacci fusion rules alone it returns the two categorifications — unitary
Fibonacci and non-unitary Yang–Lee, a Galois orbit — each independently
checker-verified; cheap obstructions (`obstructions.py`) can refute categorifiability first.

### Discovery engine: identity, completeness, exact substrate

[ADR 0007](docs/decisions/0007-discovery-engine.md)/[0008](docs/decisions/0008-layered-search-tooling-assurance.md)
fix the discovery engine (two coupled search+verify loops; the verifier's four
decisions R2/R3/R4/R5; the layered L0–L3 search; the tooling ladder; the object as a
typed profile family). Built on `main`:

- **R3 object identity** (`identity.py`) — the linchpin: fusion-ring isomorphism
  (`canonical_form` join key), modular-data refinement (compare twists), and an
  explicit gauge-equivalence witness, validated against hand-derived automorphism groups;
- **Historical R4 Python milestone** (`completeness.py`) — Gröbner zero-dimensionality
  of the gauge-fixed pentagon ideal plus a Singular radical count recovered the fixture
  counts Vec 1 / Fibonacci 2 / Z₃ 3 / Ising 2. This did not yet certify the complete
  gauge quotient; the active correction at the top of this file supersedes the old
  `COMPLETE` wording.
- **exact number-field arithmetic** (`numberfield.py`) — the exact `is_zero` substrate
  the whole ladder rests on (the old numerical zero test is gone).

Evidence: commits `0214935`, `39883f5`, `2f56f8c`, `d307329`, `0f105cc`, `9e50e52`,
`9dc7d9f`. Prototype, not release-graded. Owed: the layered search L0/L2/L3,
multiplicity (N>1), richer/extended profiles, and the E4 (Lean) climb.

### The four verifier decisions, verified unitarity, and R5 (P1 / Bar 1)

[ADR 0009](docs/decisions/0009-verifier-scope-and-phased-roadmap.md) historically
pinned one semantics for **four certified decisions**. ADR 0039 later
superseded the monolithic process topology with solver, closed-object verifier,
set/equivalence, state, and writer boundaries while preserving those
scientific questions. At this point in the history all four had exact,
E-graded, certificate-bearing implementations:

- **R2 consistency** — the exact rung ladder `verify_based_ring` → `verify_fusion_category`
  (pentagon) → `verify_braided` (hexagon) → `verify_modular` (UMTC);
- **R3 identity** (`identity.py`) — R3a fusion-ring iso / R3b modular-data / R3c gauge
  witness; dedup at the **(S,T)** level, with the Mignard–Schauenburg
  necessary-not-sufficient caveat surfaced (an (S,T)-collision is a lower bound on distinct
  UMTCs, not a proof of equality);
- **Historical R4 enumeration work** (`completeness.py` pentagon +
  `braid_completeness.py` hexagon) — the
  COUNT is certified via Singular `vdim_radical` (the number of DISTINCT solutions):
  `k == vdim_radical` → **E3**; `vdim_radical > k` PROVES sympy under-enumerated → **UNRESOLVED**
  (never a silent short count); a missing count is now `UNRESOLVED`, and categorification
  `COMPLETE` additionally requires lower-stratum coverage and a complete gauge quotient;
- **R5 characterization** (`characterize.py`) — Tier A invariants (rank, FPdim, D, central
  charge, (S,T), quantum dims, twists, R3a fusion fingerprint) + Tier B type-flags (pointed
  / abelian / (weakly-)integral / self-dual / has-fermion / has-condensable-boson) + Tier C
  relations (Deligne primality via a Müger-centraliser search, named-family placement with a
  **NOVEL** flag, cyclotomic Galois orbit). Tier C-hard (Drinfeld-center recognition,
  gauging / anyon-condensation edges) is deferred (ADR 0009 D3).

**Historical unitarity framing — superseded by ADR 0017.**
The paragraph below records the old milestone and must not be used for current
classification or release counts. The current terminal tag is
`MTC_pseudounitary` with unitarizability unresolved unless a compatible
positive dagger/metric witness is independently proved.

**Unitarity became a verified classification predicate** (historical framing
rewritten per ADR 0011: the verifier CLASSIFIES; PROVED does not imply unitary —
unitarity is a classifier axis, and non-unitary objects are catalogue entries).
`verify_modular` evaluates two gauge-invariant tests and records them as the
pseudo-unitarity flag: `pseudo_unitary` — the categorical |d_a| (read from the F-bubble
`[F^{a a* a}_a]_{1,1}` product, which cancels the gauge factor) equals the Frobenius–Perron
dim; and `unitary_braiding` — the monodromy `|R^{ab}_c R^{ba}_c| = 1`. A PROVED modular
result is a verified MTC whose unitary/non-unitary placement the flag records;
`data.assumptions` no longer claims
pseudo-unitarity, only a residual caveat that the checks are read in the presented gauge
(full unitarizability of an arbitrary presentation is not separately certified). Complete
consistency = the axiom set L0–L4 (the RT bridge holds on the unitary branch:
UMTC + c ⟺ (2+1)d unitary TQFT); L3 ribbon is partial; unitarity is the
classification axis.

The Singular backend now supports **number-field (algebraic-coefficient) ideals** — a Q(a)
ring with a primitive element and minimal polynomial (`singular_backend.py`) — so
radical-coefficient hexagon counts reach E3. Historical `discover` rank-2 candidate counts were
cross-confirmed, but the driver now withholds a classification-complete claim until its
equivalence quotient is certified. The
E-ladder: E2 exact is solid; E3 is via Singular `vdim_radical` on both rational **and**
number-field ideals; E4 (Lean) remains the based-ring rung only.

`discover.py` historically recovered the rank-2 RSW candidate set and the rank-3 Ising
sector, but it is now explicitly a candidate-cover driver: it reports unresolved if a
count or the exact equivalence quotient is not certified. The acceptance manifest
(`run_manifest.py`) runs every designed
example through its rung — 26/26 fixture cases matching expected outcome, plus the
R3/R4/R5 generative self-tests.

Historical milestone label: P1 (Bar 1) was recorded as **COMPLETE** under ADR 0009:
(a) Singular number-field
support, (b) L5 unitarity verification, (c) R5 Tier C, (d) R4 completeness stratification
(`46bcd4a` — F_i=0 is gauge-invariant, so the transverse slice is complete across strata iff
each `(eqs+<F_i>)` saturated is empty/dim −1, checked via Singular), and (e) `run_manifest`
test-set closure — all done under that milestone definition. The current catalogue-level
completeness bar is stricter and remains open; see ROADMAP I.f and the correction above.

### P2 (Bar 2 — E3 + reach): DB-as-verifier-test, and the number-field frontier

Reframed (this stage's driver): **the external DBs are a graded ANSWER KEY to TEST our
verifier, never a deliverable.** Built on `main` (pushed):

- **Mechanical DB validation** (`db_anyonwiki.py`, `db_crosscheck.py`): a deterministic parser
  for the AnyonWiki machine-readable corpus (a LOCAL third-party input via `ANYONWIKI_DIR`, never
  vendored) + a reproducible self-check — **353/353 fusion rings PROVED valid based rings by our
  exact `verify_based_ring`**, and all 46 modular entries pass S unitary / S²=C / Verlinde /
  Gauss + (ST)³ central charge. The checks are committed code, never an LLM comparing numbers.
- **Historical external signature index** (legacy filename
  `verified_local_db.py` + `gen_kac_reference.py`): the old artifact bucketed
  rows by twist fingerprints and described the buckets as a deduplicated
  object union. That interpretation is withdrawn. The current code preserves
  source-local IDs and calls Kac agreement signature corroboration only;
  category identity/equivalence and object-level source coverage remain open.
- **Multi-dimensional test campaign**: `verifier_test_harness.py` (feed each DB ring's exact tensor
  to the solver; capability / correctness / completeness / stability vs the answer key),
  `metamorphic_test.py` (relabel / gauge / conjugate invariance — **18/18** hold), `negative_test.py`
  (axiom-breaking perturbations must be rejected — **80/80**, 0 checker holes, and a valid
  alternative ring correctly PROVED). Finding: the verifier is CORRECT + ROBUST where it solves;
  the dominant capability wall is the **number-field DEGREE of the quantum dims, not rank**.
- **Number-field-degree frontier broken at categorification**: two precisely-diagnosed walls
  (faulthandler) — (1) `obstructions`/`verify_modular._quantum_dims` used `sympy.eigenvects` → nested
  radicals → `minimal_polynomial` blow-up ⟹ now **CRootOf** (Perron root of the integer char poly),
  cheap zero/sign in any-degree fields (`9428bc6`); (2) `sympy.groebner` stalls on the 64-variable
  cubic pentagon ⟹ route to **Singular `stdfglm` + shape-position solution extraction**
  (`singular_backend.lex_groebner`, `completeness._solutions_from_lex_gb`; exhaustive only
  conditional on the certified shape-position basis and distinct-count gate)
  (`08f59a8`). The historical run recovered 3 FR_3_1_0_3 candidate categorifications and
  cross-confirmed the raw count at E3; it did not by itself certify the gauge quotient.
  Bonus: Fibonacci categorify 22s→0.6s, Ising 1.4s, toric 11s. `lex_groebner` extended to Q(a)
  and the braid hexagon 0-dim check routed through Singular (`b741727`).
- **Closed-loop round-trip campaign — the capability envelope** (`verify_db_roundtrip.py`): feed each
  DB ring's recognised F/R, run the full exact VERIFY (pentagon → hexagon → modular), derive S/T, and
  match the DB's own twist multiset. **Ranks 1–5 (26 rings / 95 categorifications): 27 ROUNDTRIP_CONFIRMED**
  (closed loop end-to-end on rational/quadratic-field rings, FR_1_1_0_1 … FR_6_1_0_1), **14 REJECTED**
  (historical: includes false-DISPROVED valid non-unitary MTCs at the then-L5 gate — the
  defect that produced the ADR 0011 classifier reframe), **16 MULTIPLICITY** (R matrix-valued, the N>1
  boundary), **31 TIMEOUT** + 4 UNRECOGNISED + 3 UNRESOLVED — **no false PROVED; honest graded
  degradation; the ledger only goes up.**
- **is_zero on Sage QQbar; the VERIFY-path field-build frontier characterised** (`15c391a`): migrated
  the trust-core exact `is_zero` onto **Sage QQbar** (battery-validated, sympy fallback), dissolving the
  number-field-**TOWER** `is_zero` where sympy's `minimal_polynomial` stalls. The round-trip TIMEOUTs are
  the **degree≥3 F-symbol frontier on the VERIFY path** — distinct from the SOLVER path (Singular Q(a)
  Gröbner already handles it): here the wall is **building a primitive-element number field for the
  pentagon's exact arithmetic, and `sympy.primitive_element` AND Sage's `number_field_elements_from_algebraics`
  BOTH stall (>200s), tool-independent.** QQbar `is_zero` does NOT reach it, and many F-symbol values
  lie outside the tested small cyclotomic home (7/15 FR_3_1_0_3 values ∉ Q(ζ₇)); this does not prove
  that they are globally non-cyclotomic. The fix is a **focused effort**
  (algdep-lightweight algebraic-number reps — validated ~1–4s — + per-ring field structure), not a
  substrate swap. (An earlier "QQbar branch bug" in this investigation was a double-precision
  misdiagnosis; coercion is faithful.)
- **Closed loop on the Julia engine — Stage A joined** (`db_closed_loop.py`, `db_roundtrip_julia.py`,
  `verify_batch.jl` twist fingerprint): the sympy round-trip's number-field TIMEOUTs are gone — the
  Julia/Hecke/Calcium classifier verifies all **279 rank-1..5 categorifications with 0 ERROR** and emits a
  derived twist multiset (`twist_h`, `h_a = arg θ_a/2π mod 1`) per braided object; a matcher compares it
  against the DB's own `twistfactors`. **83/83 unitary UMTC → ROUNDTRIP_CONFIRMED** (our exact
  (N,F,R)→S/T reproduces the DB's own S/T), **25 non-unitary MTC → derived BEYOND the DB** (AnyonWiki
  lists only unitary/pseudo-unitary modular data; the Yang–Lee twist `h=4/5=−1/5` matches the M(2,5)
  minimal model, so the derivation is correct and the DB is simply silent), **0 unitary mismatches**, and
  every DB-listed structure reproduced except `FR_5_1_0_10`'s (blocked at the recognition frontier — an
  11th-root field beyond `recognize_minpoly_hp` maxdeg 8, honestly INPUT_INCOMPLETE). The DB stays a
  regression ORACLE, never a dependency; a mismatch is a FINDING. Report: `prototype/fixtures/db_roundtrip_julia_report.json`.
  This is the SHIPPED-F/R half of [ADR 0010](docs/decisions/0010-db-answer-key-closed-loop-and-tower-frontier.md) D2; **Stage B** (the solver completing DB entries with no F/R) is the other half.
- **Stage B solver — built Oscar/Singular-native** (`prototype/jl/src/Solve.jl`): the categorification
  solver moved onto the Julia exact core (ADR 0006 propose/verify; ADR 0012 D1). From a based ring
  (N, unit) alone it PROPOSES F-symbols — builds the pentagon ideal over `Singular.QQ`, gauge-fixes to
  0-dim (Nemo `rref` on the gauge-action matrix), computes the lex Gröbner basis with **Singular.jl
  `std` in-process/typed (no subprocess-string, the ADR 0012 D2 win over `singular_backend.py`)**, and
  extracts every solution by a general **recursive-triangular** solve (substitute solved higher
  variables → a univariate over QQBar → branch on its roots; handles branching at ANY level, e.g.
  Ising's √2 at a middle variable), each an exact QQBar algebraic number.  Every candidate is emitted as
  a `spec@v1` and CERTIFIED by the exact `verify_fusion_category` (trust rests on the checker).
  Validated: **Fibonacci → 2 (φ=1.618 + Yang–Lee 1−φ), Ising → 2, all checker-PROVED.**  The exact-core
  dep set is `{Singular, Nemo, Hecke}` — NOT full Oscar (its Polymake dep fails to precompile on macOS
  and is unused trust-surface; cf. task #40).  **Ranks 1–3 answer-key validation PASSED**
  (`prototype/jl/solver_validate.jl`, baseline
  `prototype/fixtures/solver_validation_r13.json`, corpus pinned at SHA
  `a3cdcd4`): all 7 rings solved from N alone, **zero misses, zero false solutions** (every corpus
  F-class found, every candidate exact-certified); the historical frontier ring **FR_3_1_0_3 (64-var
  cubic pentagon): direct lex std ground >15 min → `stdfglm` (degrevlex+FGLM, in-process) solves it in
  1.1 s** with exactly the corpus's 3 categorifications; 2× overcounts on two rings = residual discrete
  gauge in the slice (bookkeeping; R3c gauge-dedup is the known follow-up).  Next: ranks 4–5 validation,
  then the 20 rank-8/9 rings that ship S/T but no F/R → round-trip the derived S/T against the DB
  (closes Stage B).

**Remaining in P2 / the linchpin ([ADR 0010](docs/decisions/0010-db-answer-key-closed-loop-and-tower-frontier.md)):** the **closed-loop DB→object** (complete + round-trip verify → certified object),
which needs **object-level (S/T) input** (typed-open), the **number-field-TOWER `is_zero`** (the cubic
braid blocker), and **full Kac data (S, N)** in the local DB; plus multiplicity N>1 and Gannon–Höhn.

*Historical (early-stage guidance; the stage map is docs/ROADMAP.md — retained as record).*

## Current execution direction

- Build known examples before novel search. The
  [capability roadmap](docs/ROADMAP.md) owns this dependency.
- Coordinate T0, a minimal knowledge record and a Lean-backed based-ring
  verifier as one end-to-end scientific slice rather than three disconnected
  frameworks, following the [capability roadmap](docs/ROADMAP.md). The name T0
  refers only to the reference asset.
- Keep literature facts, curated expectations and verifier-produced evidence
  independent (boundary stated in the [scientific overview](docs/SCIENCE_OVERVIEW.md);
  released semantics live in contracts).
- Treat Lean 4 as the highest planned exact authority while allowing explicitly
  lower-assurance auxiliary tools. The
  [system overview](docs/SYSTEM_OVERVIEW.md) owns the component boundary.
- Learn replaceable schemas and mechanisms from real T0 cases while preserving
  identity, provenance, versioning and migration boundaries from the start, as
  guided by [Project Continuity](PROJECT_CONTINUITY.md).

## Stage at the time of this section: T0 and the first exact slice (historical)

The `TASK-000x` ledger below tracks the **release-grade** admission of the
based-ring slice (formal T0 scope, sourced curation, independent review) — a
distinct axis from the verifier's exact-capability phasing (P0–P4, ADR 0009).
The prototype has already advanced well past based-ring in capability (the four
decisions, up to the UMTC, are built); these tasks gate when that work counts as
a *released* scientific capability, not whether the code exists.

T0 will be a versioned, literature-grounded collection of well-established
positive, negative and boundary examples. It is not conceptually limited to
bosonic theories; the first executable subset will focus on fusion rules and
based rings. Source assertions, curated expectations and observed verifier
results remain separate. The minimal knowledge record and verifier are
coordinated deliverables of the same stage, but they are not themselves T0.

The milestone is not complete as a RELEASED capability. A prototype exact
verifier, a Lean certificate lane and an 11-example fixture set now exist (see
the completed-work entry above), but they are not yet release-graded: the formal
T0 scope, authoritative-source curation and independent review remain owed. The
prototype was built as a vertical slice ahead of the formal task dependency
order; `TASK-0001`/`TASK-0002` will retro-fit it toward release grade.

## Ordered work

This order was authoritative until the 2026-07-20 supersession (current
execution order: docs/ROADMAP.md §5 + the tasks/ ledger); it is retained as
history. Source discovery could run alongside `TASK-0001`, but no fixture was
admitted before the T0 contract defined its requirements.

| Order | ID | State | Outcome | Depends on | Done when |
|---:|---|---|---|---|---|
| 1 | `TASK-0001` | `queued` | Define and review the T0 v0 scope and stage exit criteria | — | The document selects the reference roles, executable based-ring scope, source and convention requirements, positive/negative/boundary coverage, versioning rule, coordinated slice boundary and explicit exclusions |
| 2 | `TASK-0002` | `queued` | Curate the initial source inventory and select seed cases | `TASK-0001` | Every selected case has an authoritative exact source and locator, assumptions and object type, recorded conventions, an independent curation review and a declared collection role |
| 3 | `TASK-0003` | `in_progress` | Define the canonical based-ring input and first exact verification profile | `TASK-0001`; iterates with `TASK-0002` | Applicable exact obligations, convention choices, supported scope, input failures, refutations and unresolved outcomes are explicit and scientifically reviewed; success is not promoted to a fusion-category or TQFT claim |
| 4 | `TASK-0004` | `in_progress` | Produce the first executable T0 snapshot | `TASK-0002`, `TASK-0003` | One versioned manifest separates the broad inventory, executable fixtures and challenge or unsupported entries; every executable or derived fixture binds its applicable exact payload, source or derivation, convention translation and atomic curated expectation |
| 5 | `TASK-0005` | `in_progress` | Implement the Lean-backed based-ring verifier slice | `TASK-0003`, `TASK-0004` | Representative acceptance, exact-refutation, malformed/input-failure, incomplete and unsupported/nonapplicable cases replay deterministically with the correct scoped outcome, while the boundary between Lean authority and auxiliary computation remains explicit |
| 6 | `TASK-0006` | `in_progress` | Define and implement the minimal knowledge record, one query and one dossier | `TASK-0002`, `TASK-0003`; iterates with `TASK-0004` and may run alongside `TASK-0005` | Records bound to the same T0 snapshot distinguish candidate identity, source fact, curated expectation, observed evidence, verifier identity, profile, status and history; one query and one provenance-linked dossier use those records |
| 7 | `TASK-0007` | `queued` | Complete and review the end-to-end stage milestone | `TASK-0004`, `TASK-0005`, `TASK-0006` | A fresh snapshot replay reaches stored evidence, query and dossier across acceptance, refutation, malformed/input-failure, incomplete and unsupported/nonapplicable paths; authority and limitations are explicit, all declared validation passes, and the milestone is pushed with successful CI |

`TASK-0003`–`TASK-0006` are `in_progress` because the prototype vertical slice
advanced their substance ahead of the formal `TASK-0001`/`TASK-0002` scoping (see
the completed-work entries above); the states track *release-grade* completion,
which those tasks still gate.

## Open decisions

These are inputs to the tasks above, not current blockers or settled design:

- the exact seed examples and structural-coverage matrix for the first T0
  executable subset;
- the first supported applicability boundary for the based-ring profile;
- the concrete division between Lean definitions or certificates and any
  auxiliary exact computation;
- the initial machine-readable representation and storage mechanism;
- the amount of independent fixture reconstruction required for the first
  executable snapshot; and
- the minimum admission evidence required before the exact slice may be called
  a released scientific capability rather than a prototype;
- ~~the first slice's **minimum viable persistence**~~ — RESOLVED by
  [ADR 0003](docs/decisions/0003-pre-ledger-persistence.md): the prototype stores
  based-ring claims in a migratable pre-ledger form (content-addressed artifacts,
  append-only records, replay), deferring the full write protocol and one-time
  genesis; and
- the **north-star success metric** for the autonomous goal — for example
  verified entries per human-review-hour, the fraction of entries at their
  reachable ceiling, and human events per entry trending to zero.
  *[DECIDED 2026-07-24 (lead ruling): the metric is fixed in ROADMAP §3 — per-lane
  "saturation x autonomy" (100% of entries at their reachable state under the
  released library, zero non-gate human events), with progress = the ceiling
  rising. This example list is historical.]*

Exploratory design documents contain candidate answers. An item becomes current
direction only when its owning task reviews and adopts it.

## Recognized later work

After the current slice, the [roadmap](docs/ROADMAP.md), aligned with the phased
plan of [ADR 0009](docs/decisions/0009-verifier-scope-and-phased-roadmap.md)
(P1 exact-complete → P2 E3 + reach → P3 Lean apex → P4 open scope, with
realization a parallel track), orders R4 stratification, bounded fusion-rule
search, richer categorical and typed-TQFT profiles, catalog and query growth,
lattice realization and numerical evidence (realization is now Track R inside
Stage I, per the ROADMAP stage ruling). New profile instances (fermionic /
non-modular / non-semisimple / higher-dimensional; non-unitary is already
classified in v1 per ADR 0011) plug in without
rewriting the existing ones (ADR 0009 D4); material proposals remain a
future-major-version extension. These are recognized dependencies, not active
tasks in this status view.

## Maintenance rules

- Task IDs are stable and never reused. A material change of outcome creates a
  successor task rather than silently changing the old task's identity.
- Task states are `queued`, `in_progress`, `blocked`, `done` and `superseded`.
- `done` records completion evidence. `blocked` records the blocker and the
  condition that would remove it. `superseded` records its successor or reason.
- Tasks are never silently deleted. When completed detail makes this page hard
  to use, move it losslessly into a milestone record and retain a visible link.
- Update this page when milestone, ordering, task state, blocker or completion
  evidence changes materially; do not turn it into a command-by-command log.
- External issue trackers, agent plans and session notes are working views. They
  do not replace this repository state unless their changes are reconciled here.
