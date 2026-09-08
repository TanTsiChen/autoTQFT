# Project status

Last state and structural-inventory review: 2026-09-08.

autoTQFT is in rapid scientific development, not production. It has an
executable complete-category search loop but has not produced a new-category
claim. External-database exhaustion, public writer state, and product release
are not current completion claims. The [roadmap](docs/ROADMAP.md) owns work
order.

The current design budget is approximately 32 GB per complete heavy task,
with small controlled overruns and aggregate host-headroom review. The 8 GiB
toy profile is a lightweight preference, not a hard constraint. Previous
3/8/12-GiB benchmark outcomes below remain historical measurements, not current
launch vetoes. The [operating policy](docs/INSTALL_AND_OPERATE.md#memory-budget-and-host-safety)
replaces the mistaken dependency on recovering those smaller targets.

## Current code state

Search, completion, verification, identity and evidence have explicit Python
owners. The live Python graph has no flat owner, predecessor-wrapper chain,
cross-stage private call or package-path mutation. Selected native exact
kernels remain; not every claim-scoped operational dependency is resolved.

The category-to-lattice integration line has delivered the initial physical
contract and its interpretation, using existing ED/DMRG work as consumers.
Current work connects category evidence to proposal and study inputs. The scientific goal
remains verified categories, lattice candidates, and finite-size evidence for
the intended or another legitimate low-energy TQFT. Known verified categories
are sufficient for the initial chain; novel category production is not a
prerequisite. The [realization design](docs/design/realization-protocol.md) and
[scientific audit](docs/reports/realization-scientific-correctness-and-target-bootstrap-audit-2026-09-04.md)
retain the construction branches, unbiased assessment, and interpretation limits.

The design now makes experiment-facing knowledge a scientific output, with
distinct real-material and quantum-simulator paths and separate claims for
state preparation, dynamics/operations, and low-energy Hamiltonian physics.
[Knowledge governance, Section 16](docs/KNOWLEDGE_BASE_AND_GOVERNANCE.md#16-experimental-connections-and-future-material-extension)
owns these requirements. This is a documentation scope clarification; no
experimental integration or result is implemented. Material modeling through
DFT and strong-correlation methods remains outside the current design version.

The [lattice package](prototype/autotqft/lattice/__init__.py) now implements
independent geometry/support expansion, local operator interpretation, coupling
resolution, and a unified entry point with a generated English view. The
[v2 contract](docs/design/lattice-model-contract-draft.md) defines one
executable format for conventional local tensor products. Compact patterns
and explicit records share the same action path; nonuniform couplings,
disorder, exceptional long-range terms, pairing, mixed local dimensions and
ordinary-boson actions need no model-name dispatch. The model carries its
operator definition, not stability proofs, exhaustive symmetry classifications,
solver controls, or phase acceptance fields.

The [first executable release](docs/design/lattice-model-v2-release.md) uses
`lattice-model@v2`, a JSON grammar and the authoritative interpretation CLI/API.
Five v2 examples preserve the physical definitions of their candidate inputs,
with new generated views and an optional complete support/contribution view.
Source-bound predecessor inputs, views and reports remain unchanged. The
original interpreter suite covers 19 tests, including independent source actions,
six existing geometries, mixed parity/order, projection, and malformed
bindings. Additional action checks cover the actual hu anonymous numerical
worker and xiao edge-qubit formula. These are bounded definition/conformance
checks, not eigenproblem or low-energy results.

The release-specific checks additionally compare compact patterns, explicit
records and expanded adjoints against the square formula on all 64 basis
states; six valid-but-changed transcriptions produce different actions.
The review view now names actual field-key rules, offset versus absolute-cell
definitions, winding and per-term counts. String-valued basis lists are
rejected, and interpretation snapshots caller inputs to prevent later caller
mutation from changing the resolved action or displayed definition. CLI,
schema-versus-semantic validation, malformed bindings and predecessor
compatibility have focused acceptance checks. No autonomous formula converter
or general numerical adapter was introduced.
All 42 focused interpreter, target/request and release tests pass. The 30
interpreter/release tests also pass in an isolated copy with no theory sources;
its project imports are confined to the lattice package. The
[release validation record](docs/design/lattice-model-v2-release.md#validation)
states the tested scope and environment.
The ordinary G0/G1 development gate and scoped documentation/privacy reviews
also pass; this closes the initial executable contract, not a numerical
realization study or scientific database release.

The [consumer review](docs/reports/lattice-interpreter-consumer-review-2026-09-07.md)
checks hu's fork at `7c6329ed`, xiao's `xiao_update` at `956ebb0e`, and pinned
TeNPy/QuSpin sources. Hu's ED registry still distinguishes specification-only
capabilities from executable planning/diagnostics and run-local workers;
missing promoted solvers do not imply that numerical execution is impossible.
The earlier [fork execution review](docs/reports/lattice-ed-fork-execution-review-2026-09-04.md)
retains its scoped findings at `f76c64bd`; this new review does not requalify
that entire numerical branch. No ED/DMRG solver or package adapter was added.

A [concrete ED input probe](docs/reports/lattice-ed-input-conformance-2026-09-07.md)
now maps a [binary-cell candidate](docs/design/examples/binary-cell-model.md)
to hu's pinned anonymous worker. Three tiny cases pass 12 original/diagnostic,
diagonal/dense executions. Complete Hamiltonian comparisons check basis order,
local normalization and exact-to-Float64 conversion; 11 controls distinguish
unsupported consumer input and incorrect mappings. This is a claim-scoped
handoff example, not a general ED adapter or a low-energy TQFT result. It
requires no additional physical-model fields.

The older source-bound geometry/action examples and dated reports retain their
original meaning. V2 supplies executable semantics alongside the unchanged
historical structural v1 schema. It reads the named candidate predecessor
without silently changing its input version; opaque v1 strings require actual
definitions before conversion. Automatic formula conversion and a qualified
general proposal-to-ED run remain open. The
[consumer requirements](docs/design/lattice-contract-consumer-requirements.md)
and [roadmap](docs/ROADMAP.md#parallel-category-to-lattice-development) own the
conditional observations and next integration work.

The [target-to-lattice walkthrough](docs/design/examples/pointed-target-study.md)
exports two selected complete pointed category records through public readers,
with N/F/R, construction parameters, exact evidence and an explicit positive ribbon
interpretation. It connects the `Vec(Z2) -> Z(Vec(Z2))` reference construction
to an explicit edge-qubit candidate and a separate staged numerical request.
The [handoff review](docs/reports/category-target-lattice-handoff-2026-09-07.md)
records the original two complete source-action comparisons and six boundary
controls. The [entropy and boundary review](docs/reports/lattice-target-observable-boundaries-2026-09-07.md)
adds target-derived `gamma=ln(D)` and an independent conditional TEE request,
with explicit state/region/scale prerequisites. Both paired targets have
`D=2`, so TEE does not discriminate them. These 12 target/request tests join the
19 interpreter tests and the v2 release checks. Physical model files and
interpreter semantics were unchanged by
these target and request extensions. The [observable capability audit](docs/reports/numerical-observable-capability-audit-2026-09-07.md)
now checks the same contributor tips and pinned package interfaces. Isolated
source controls confirm entropy normalization/state-dispatch differences,
xiao's four-state MES restriction, and modular/transport convention boundaries.
The [worked state/region handoff](docs/design/lattice-contract-consumer-requirements.md#worked-pure-state-and-region-handoff)
now specifies pure-state columns in the physical reference basis and a
literal two-factor region, with total von Neumann entropy requested per state.
The exporter checks its factor binding and dimensions. An exact synthetic
state control distinguishes correct physical membership from taking the
first sites in a different backend order; malformed factor and state/entropy
conventions are rejected. Hu's tested worker still supplies no reusable state
payload; xiao retains MPS but its Renyi-2 MES calculation is not a TEE estimate.
Numerical stages of that frozen entropy request remain unrun, and no new
physical-model field was added. The initial
scope remains anyon/ribbon evidence, with absolute chiral response and full
physical TQFT identification unresolved.

The reusable [category input exporter](docs/design/category-proposal-input.md)
now consumes the public retained-result reader independently of those two
record IDs. JSON and Markdown preserve complete N/F/R, construction
parameters, candidate origin, scoped identity and evidence references.
Physical interpretation remains explicitly unassessed by this generic view;
the existing pointed interpretation is a separate consumer. Real strict
pointed, nontrivial-associator quadratic and braided-TY inputs exercise the
boundary. Historical v2 and current v3 records also export without changing
their original bytes or starting a native process. Complete matrix, F-only
and external-native input adapters and general automated model
proposal/normalization remain open. All 10 focused export tests
pass, including protection against output inside the evidence root. The
[integration record](docs/reports/full-chain-integration-2026-09-08.md) states
the checked scope alongside the ordinary G0/G1 gate.

The [finite reference study](docs/reports/full-chain-reference-study-2026-09-08.md)
now connects actual category verification and retained inputs, the existing
checked pointed interpretation, a conditional construction choice, reviewable
proposal/assembly, exact finite source-action checks, complete NumPy spectra
and states, and hu's unchanged `SpectrumMetrics` module at `7c6329ed`.
Three dimension-256 controls retain all 768 spectrum-prefix analyses before
target comparison. The reference selects q=4; the perturbed point selects both
q=1 and q=4; the product control selects q=1. Both targets share the conditional
torus count, so the spectral comparison does not distinguish their twists.
Single-site Pauli projections are measured with explicitly limited scope.
The original category roots remain unchanged; completed-input reuse starts
no native category process. All 54 focused realization/lattice tests and the
ordinary G0/G1 development gate pass.
This is a bounded reference consumer and finite feedback control; general
proposal generation, production ED adaptation, size scaling, TEE and S/T
measurements remain open. The lattice contract and theory owners are unchanged.

A [second construction review](docs/design/examples/cyclic-double-proposal-review.md)
now generates order-two and order-three cyclic-double physical definitions
without loading a Hamiltonian template. The selected rank-nine `p00-q1` input
passes the existing complete verifier/identity/retention path. Exact independent
group-action comparisons cover all 256 and 6561 basis columns; the retained
`p11-q0` category remains valid but does not match the selected construction.
The complex target also exercises the already documented modular-generator
convention that the real V4 control cannot distinguish. The
[qualification report](docs/reports/cyclic-double-proposal-review-2026-09-08.md)
records these results. This is a claim-scoped sample awaiting joint construction
review; no live proposer promotion or new eigenproblem study is claimed.

PR #31 merged the scientific/refactor checkpoint `46f2f586` and remote
checkpoint `40c3f749` into main at `8a2fcf38`, preserving both histories.
PR #32 then merged the published lattice release `9fc7f8b0` into main at
`d6ddd5a2`. This full-chain branch incorporates that shared baseline and keeps
the additional category, proposal and numerical reference consumers described
above. The lattice package, v2 grammar and examples retain the published bytes.
Existing theory, numerical and lattice worktrees remain independent.
The [integration review](docs/reports/remote-main-integration-review-2026-09-07.md)
records native differentials, eight complete F-only cases, DSH keyless checks
and unchanged reopening of a remote-produced v2 result. The executable
inventory includes DSH and the lattice interpreter; use the current lifecycle
inventory for counts rather than the pre-integration totals in dated reports.
The 300-source / 120,000-line maintainability ceilings remain unmet.
Classification is not a reason for permanent retention or a completed refactor.

ADR 0054 (2026-09-06) adopts the external DeepSeek Harness, pinned at
`dsh-v0.1.2-rc.1`, as the proposal host. The integration under `integrations/dsh/` has, as of 2026-09-07, durable exit
evidence for ADR 0054 Phase 1 and PRD Phases 1 through 5 (dated report
`docs/reports/dsh-phase-exit-2026-09-07.md`): one bundle (worker bridge,
program tools, native firewall with task-slot, validation, and allocation
budgets, accounting, an accounted run surface whose manifest the worker
checks against its contract, and the browser surface), eight program
manifests (`finite-symmetry`, `extension`, and `stacking`
constructor-backed; `rings`, `symmetry`, `gauging`, `orbifold`
proposal-only; `free-exploration` with quarantined program proposals), the
frozen S1 request shared byte-for-byte with the standalone tool-free runner
and pinned by a G1 control, a composition smoke that boots the real profile
with a scripted model and demonstrates `profile_drift`, the yield report by
method label, and the allocation controller (ADR 0051 D3) whose first
allocation change (1 deterministic, 3 model-selected slots of 4) rests on
two four-slot calibration runs and was enforced in a third. Accounted
evidence runs of finite-symmetry, extension, and free exploration completed
inside named tmux sessions with retained roots kept. Phase 2 (one stacked
candidate through the full chain) is met as well: after four exact,
qualified replacements in the identity kernel (pruned canonical layout on
the Julia and Python sides, deduplicated orbit signatures, pivot-proved
saturation), an accounted stacking run took the rank-16 Deligne product of
the V4 root with itself to a retained root reopened by the evidence owner. No dsh-side output carries scientific,
execution, resume, writer, or product authority.

PR #31 review also found inherited DSH limitations outside those positive
controls: completion failures can be labelled verifier rejections; admitted
off-stratum attempts and repeated validations can be undercounted; recursive
stacking loses its label structure; construction summaries read the wrong
specification level; and disposable-home cleanup uses an unsafe path-prefix
test. Repair those paths before relying on automated allocation/negative
feedback or cleanup. Direct retained-result readers remain the downstream
integration boundary. These are implementation defects, not category
refutations or failures introduced by the history merge.

The retained implementation has:

- one rank1/rank2/rank3/rank4 cohort executor, conservative whole-ring recovery
  and complete historical-result reads;
- one scalar/A1 proposal adapter, without a v2 predecessor wrapper;
- one scalar F-only/braided identity owner, preserving noncommutative rings,
  zero F support, exact lattice checks and selected independent C7;
- one Python scalar/matrix closed-object executor and receipt/kernel join;
- one native `SpecIO.jl` owner for duplicate-rejecting JSON, exact values,
  scalar envelopes, canonical proposal writers and finite progress; and
- existing exact constructor, solver, verifier and identity kernels, with
  qualified shared coefficient-field arithmetic.

The latest input/output cut replaces `ScalarSpec.jl` and removes its copies
from `Verify.jl`/`Solve.jl`: a net **451 executable lines**, no net file reduction.
Cyclic artifact, survivor compilation and source-orbit consumers no longer
load the solver for serialization. Matrix GL equivalence genuinely solves
algebraic equations; `Spine.jl` still uses solver-owned pentagon enumeration.
Public complete matrix proposal/identity/result assembly and further whole-
consumer cuts remain open. This is not a blanket Julia-to-Python rewrite.

Thirteen complete before/after cases agree on whole inputs, kernels, plans,
profiles and outcomes. Fresh Rep(A4) N/F/R and Z3 Cuntz N/F files are byte-
identical; 325 historical retained files reopen unchanged without current-
source checks or new processes. Nine affected regression stages pass. The
first ordinary gate catches a stale current boundary-index location; the
index is corrected, not weakened. Final parser controls, all 170 persisted-pair
assertions and the corrected G0/G1 gate pass. The gate takes 343.078 seconds,
recorded RSS 3,068,248,064 bytes, zero swaps. All 621 executable source bytes
match that final frozen copy. Of 6,390 non-task JSON files, only the maintained
boundary index changes; scientific data is unchanged. Detailed results are in the
[input/output and R4 report](docs/reports/localized-elimination-and-exact-io-contraction-2026-09-07.md).

The earlier shared execution cut fixes a demonstrated proof-join gap: a
reminted PROVED receipt cannot contradict its referenced DISPROVED kernel,
use the wrong route or omit braiding. New public v3 results retain all proposal
bytes, construct once and reopen without algebra. Historical v2 retains its
original read contract. Completed databases, schemas and retained scientific
artifacts are not rewritten. The current boundary registry is a maintained
code index, not a completed database.

Earlier full consumer/mathematical qualification remains in the
[post-P2 audit](docs/reports/post-p2-scientific-performance-and-architecture-audit-2026-09-07.md),
[time-first review](docs/reports/time-first-whole-repository-performance-review-2026-09-07.md),
[cohort cut](docs/reports/r4-terminal-and-cohort-contraction-2026-09-07.md),
[proposal cut](docs/reports/fixed-source-completion-and-proposal-contraction-2026-09-07.md)
and [execution cut](docs/reports/closed-object-execution-and-proof-join-contraction-2026-09-07.md).
These retain full low-rank comparisons, independent assurance and failures;
historical source need not remain as duplicate live code merely for evidence.

This increment's bounded R4 experiment ended without a complete basis, and
all its qualification workers/watchers have ended. Old long R4/Z5 tasks have not
been restarted. Other worktrees are outside that process statement.
No uncommitted work from another worktree was included, and no product
activation or completed-database rewrite is part of this work.

## Scientific state by lane

### Rapid LLM-compatible symmetry lane

The common vertical accepts a method-labelled finite-symmetry parameter,
materializes complete exact `N/F/R`, runs the qualified exact verifier,
computes SP2 identity, retains the result atomically, and reopens it through
the public evidence path. Proposal origin never changes the scientific
acceptance boundary.
This live entrypoint is scalar. The complete large-matrix experiment uses a
separate claim-scoped assembly through the existing closed-object executor.
The qualified public retained-result path now calls outer completion once per
run and never on reopen. Scalar/matrix execution now shares one owner; the
complete public matrix proposal/identity/result assembly and internal repeated
small-family construction remain open. The large constructor must not be
connected without qualifying that complete consumer boundary. This is not a
need for a new resume framework.

The completed matched calibrations establish the following bounded facts:

- on pointed V4, the four local-Codex slots yielded two distinct terminal
  identities and the four deterministic slots yielded one, with one shared;
- on held-out `Z/2 x Z/4`, both four-slot arms yielded four distinct terminal
  identities, with two shared and two arm-only per arm;
- complete `Z/3 x Z/3`, braided-TY `E3=(Z/2)^3`, and fixed
  odd-metaplectic `so(5)_2` routes qualify non-pointed/odd-root construction
  and stress controls but have deterministic orbit or invariant floors strong
  enough to keep them out of an LLM campaign; and
- on the source-blind `Z3+3` near-group seed surface, mechanical and
  local-Codex arms each exactified 8/24 slots, produced four complete
  verifier-positive presentations, and reached the same two exact
  Corollary-5 classes at comparable residual cost.

These observations neither establish general model advantage nor assign a
permanent proposal share. The model-visible coordinate must be able to change
completion success, cost, or distinct complete identity yield beyond a strong
deterministic floor before another arm is admitted.

The original and corrected Z14 P2-A cohorts are closed. The corrected model
arm has 4/8 complete positive proposals and 8/16 positive routes; the
deterministic arm has 3/8 and 6/16. Their union and intersection are both
**one scoped C* identity**, not two new categories. Fourteen positive routes
retain one cold construction and thirteen whole-input-equal parent reopens;
all eighteen coarse misses remain. The original provider-warning rejection
and delayed same-response correction are preserved, without additional model
calls. Original interleaving was lost; no model-advantage or strict latency
claim follows.

The subsequent fixed-branch method derives both complete inputs by exact
linear/quadratic elimination, with both signs and excluded zero strata
checked. All 239 source equations and 28 b coordinates replay; it is integrated
in the existing target/artifact owner. This closes one branch, not all Z14.
Further model allocation on that closed branch is not justified.

The fresh complete cold consumer in `cold-unit-8traid/cold-02` returns:

| Complete stage | Parent-monotonic seconds | Recorded peak RSS (bytes) |
| --- | ---: | ---: |
| Derive both source inputs | 245.800 | 4,545,314,816 |
| Construct all N/F | 2,123.379 | 11,472,404,480 |
| Verify all matrix predicates | 2,081.475 | 8,781,643,776 |
| Replay source orbit / identity join | 120.036 | 3,315,007,488 |

All stages return with zero swaps. Complete 239 N terms and 57,738 F
coordinates, 3,977 invertibility blocks, 13,371,512 pentagons, 239 source
equations and six automorphisms are accounted for. Entire scientific output
and the scoped canonical tuple match the previous complete reference. This
is a complete fusion category of rank 15 and multiplicity 14, without R,
novelty, general GL equivalence or census authority.

The matched last-three-stage cost is 4,324.890 versus 10,274.657 seconds,
57.91% less in one complete observation. New source generation is separate;
this is not a repeated timing study or a gain from the later Python refactor.
Old 3/12-GiB benchmark failures and raw clock discrepancies remain in the
[complete-cold report](docs/reports/closed-object-execution-and-proof-join-contraction-2026-09-07.md#concurrent-science-and-next-mathematical-question)
and [scientific audit](docs/reports/scientific-implementation-and-structural-cost-audit-2026-09-06.md).
A complete mathematical output may receive downstream verification despite a
producer cost failure; incomplete output or a failed scientific child may not.
Other symmetry coordinates, generic R4, physical contraction and realization
interfaces remain independent obligations.

Development proposal execution uses an ephemeral local Codex process in a
fresh empty workspace with invocation-only guidance/memory/skill limits and
disabled plugins, hooks, agents and web search. The actual no-model context
diagnostic, existing proposal controls and G1 pass; generic Codex runtime
instructions remain and zero observed tool use is still required.
A local ignored command list orders the configured
Codex commands and advances only on explicit quota failure; the repository
never reads or copies local authentication. Release API transport and
credentials remain a later product/release qualification.

Detailed denominators, exact identities, runtimes, and nonclaims remain in the
[V4 calibration report](docs/reports/pointed-v4-terminal-calibration-and-next-stratum-selection-2026-08-27.md),
[S2 control report](docs/reports/pointed-z2-z4-pre-s2-control-2026-09-02.md),
[Z3 matched report](docs/reports/z3-near-group-matched-s3-calibration-2026-09-04.md),
[Z14 PRES6 report](docs/reports/p1-a-z14-shared-coefficient-evaluator-differential-2026-09-05.md),
and
[Z14 PRES7 report](docs/reports/p1-a-z14-complete-rho-orthogonality-differential-2026-09-05.md).

### Z5 near-group lane

Ten selected complete F presentations have current positive general-matrix
verification evidence. They are presentations, not yet ten distinct
categories.

The source-level Evans--Gannon equivalence kernel and the minimal exact
invariant-to-complete-F byte bridge remain available. The Z3 bridge control
passed 24/24. The interrupted survivor-10-versus-7 calculation reconstructed
both presentations and entered exact relabelling/tracked-basis work, but
returned no terminal pair disposition. It is stopped, not an active watcher
task. Positive-verifier-parent joins and the selected partition remain open.
Dirty-worktree provisional pair documents and partial Singular state are not
current equivalence evidence or resume units.

### Rank-four category lane

The scoped `R4_005` existence question has a complete positive A1-level-7
even-subcategory witness: N/F/R counts 30/335/23, ordinary exact verification,
independent C6 and exact SP2. This is not generic N-to-F/R completion,
enumeration or an all-rank-four census. See the
[positive-resolution report](docs/reports/r4-005-a1-level7-even-positive-resolution-2026-08-28.md).

Generic R4 remains a high-priority mathematical algorithm problem. The new
bounded same-ideal unit-normalization comparison is finished; no R4 search
worker remains. The old batch8, toric and fallback workers remain stopped;
their partial Singular state is not resumable, and their specialized campaign
implementations were retired at P1-R122 with producing revisions preserved.

The bounded evidence currently rules out easy substitutions:

- Matched batch-4/batch-8 runs both expand until the same 30-CPU-minute boundary;
  neither returns complete accounting. No winner or full-ideal speedup follows.
- The normalized primal graph remains dense with heuristic induced width 109.
  Simple variable ordering is not a standalone breakthrough.
- R4_005 has trivial ring automorphism group. Its 335 F coordinates have
  gauge-character rank 20: 14 M1-backed and six non-M1 chart directions.
  The proof-friendly direct chart trades fewer terms for more variables and
  greater graph width; it is not globally established as the faster chart.
- The direct chart has a strong local prefix-8 signal, but both charts fail
  the prefix-12 budget. Same-presentation `std`/`slimgb` and projection onto
  the 39 actually used variables do not cross that frontier. Chart-specific
  prefixes and differently normalized CAS inputs are not comparable full ideals.
- The twelve selected binomials have 13 proved M1 units and 26 nonunits.
  They form one coupled component, with only four coprime toric-form binomials.
  Treating every nonunit as invertible would discard scientifically required
  zero strata. Exact support logic leaves 7,438,284 of 67,108,864 assignments
  and a 543-cube cover, only for twelve of 5,542 selected reduced equations.
  This is not a practical decomposition or solution count.
- Exact full-M1 Rabinowitsch localization also fails the bounded immediate-
  solvability test. The installed Singular library audit identifies no ready
  specialized replacement; GAP is not a generic pentagon solver.

The retained exact projection, unit-content normalization, Smith/character
mathematics, complete verifier controls and read-only stage observations keep
their own scopes. An empty proposal stream, timeout, proper prefix subideal
or failed operational task is never category nonexistence. Progress reports
separate current worker stage from an older native sample and cannot supply a
global completion fraction or ETA.

Next implementation requires a theory-motivated exact cellular/decomposition
argument, complete zero-stratum accounting and reverse replay against the same
M1-localized presentation. An alternative engine must first preserve low-rank
complete results and then return terminal accounting on the fixed R4
denominator. No longer timeout, batch sweep, engine toggle or new wrapper is
currently justified. R4 does not gate P2 or whole-repository contraction.
The [complete-system terminal comparison](docs/reports/r4-terminal-and-cohort-contraction-2026-09-07.md)
closes the first bounded split experiment on the same 5,458-generator
default-slice localized system. Original and inverse-backed nonzero systems
both reach their 300-second diagnostic limit; the zero stratum returns `[1]`.
An exact two-generator unit identity, independently replayed over QQ, proves
the selected coordinate invertible in this quotient algebra. All 792 divisions
can preserve the ideal and its multiplicity without another inverse variable.
This is not a generic solve, gauge-cover proof or complete enumeration. A
diagnostic binomial closure finds 31 provable units. It is now implemented as
an opt-in full-ideal normalizer with an independent Witness reconstruction;
the default route is unchanged pending a complete performance result. Full
C4 controls pass, including positive completeness replay and nilpotent/zero-
stratum controls. Independent Python/Fraction replay checks all 5,458 inputs,
18 unit implications and 1,470 divisions, leaving 5,427 generators in the same
122 variables. The first comparison preparation exposed a witness Tuple-key
compilation bottleneck before any standard-basis call; exact string keys fix
that representation cost. A subsequent wall-clock discrepancy invalidates the
first timing pair, not the algebra checks. In the corrected monotonic-budget
pair, both full ideals reach the 300-second basis limit without a terminal
result. Whole durations including preparation/cleanup are 319.470/319.683
seconds; sampled group RSS is 2,733,670,400/2,346,336,256 bytes. This establishes
neither a solver-time improvement nor generic completion. The default remains
unchanged. Both normalized-comparison arms, the three earlier split arms and
their certificate probe are terminal.

The next [post-localization experiment](docs/reports/localized-elimination-and-exact-io-contraction-2026-09-07.md)
reuses existing Presolve and independently replays all 44 eliminations,
retained generators and nonzero conditions. The complete presentation shrinks
from 122 to 79 variables but maximal degree grows from 78 to 110. The full
5,273-generator basis call again reaches 300 seconds, without a complete basis
or native movement beyond the start event. No generic category verdict or
speedup follows; defaults remain unchanged. Nilpotent-length, zero-component,
altered-trace and omitted-nonzero-condition controls pass.

The residual unit-only relations have 24 unit coordinates (including the
inverse), 21 binomials of exponent rank 19, all nonzero Smith factors one and
all constants one. A five-coordinate unit torus is a concrete next reduction
target, not an implemented full-system map. Degree/support cost and complete
forward/reverse substitution must be checked before another bounded basis
call. No longer timeout sweep follows.
The comparison's 8-GiB sampled RSS stop was an overstrict local experimental
choice, not the intended toy-profile policy. No arm reached it: sampled peaks
were 2,477,801,472, 1,323,286,528 and 2,153,988,096 bytes. The two unresolved
arms stopped on time, not memory. Future selected comparisons use the current
development budget and a separately justified host-safety policy; the old
launcher and its measurements remain immutable, not a default to restart.
Detailed bounded measurements and producing revisions remain in the
[scientific audit](docs/reports/scientific-implementation-and-structural-cost-audit-2026-09-06.md#r4-and-refactor-consequences),
the [roadmap](docs/ROADMAP.md#p1-c--resolve-the-practical-rank-four-computation-boundary)
and task ledger.

### Generic scalar category completion

A bounded architecture experiment showed that Python-owned exact request and
origin accounting can drive the existing Julia `N -> F` / `N/F -> R` kernel.
Fixed source-blind `R2_001` predecessor/candidate outputs were byte-identical
and verifier-positive; an explicitly closed local batch also returned 16
distinct `R3_001` N/F/R presentations with 16/16 positive complete-object
verdicts. These are retained experimental findings, not a current completion
owner or a rank-wide census.

The consumer audit found no bounded cluster that the Python-control experiment
could replace. Publishing its approximately 860-line module/test pair would
therefore have created a second framework without retiring a predecessor; the
unconsumed source was removed before promotion. The earlier standalone
`first_positive` owner, Julia runner/replay, private schemas, and sole test are
now also retired as one self-consuming wrapper cluster. Its historical
candidate proposition remains in Git and the ledger, while the retained causal
category attempt owns complete normal-return proposal archiving and batch
verification and the exact solver/ring runner remain available. The smaller
shared completion contract remains live through the finite-symmetry path. A
future generic cutover starts only after naming one whole replaceable consumer
cluster and reruns the exact differential. Parent-F proof reuse and global
`R3_003`/`R3_004` coverage remain open.

### A1 symmetry verification

The exact-`769664a` levels 5--13 campaign and path differential finished with
process exit 0. All nine candidates were exact-equal to their dense
full-verifier results and full-positive; levels 5--12 were independently
reopened complete units and level 13 ran in the resumed differential. The
P1-R97 candidate removes that completed experiment's current executable
manifest/run/resume wrapper and level-specific replay adapter after their three
focused controls pass. Git and the immutable external result roots retain the
historical computation. The general A1 constructor and independent formula
replay remain, as does the complete verified R4_005 level-7 even-subcategory
path. No release, product, admission, identity, or census authority follows
from the historical levels-5-through-13 result.

### Z14 and external sources

The [targeted external FP replay](docs/reports/targeted-external-fp-validation-2026-09-07.md)
passes on six explicit records in the reviewed AnyonWiki snapshot: 22 symbolic
equalities, ten previously confirmed field contradictions and 64 decimal
comparisons. Both exact implementations agree on all selected record results.
The existing entrypoint now supports record selection, boundary progress and
an optional comparison file; no new owner/schema/version was introduced.
Focused controls and the frozen-source ordinary development gate pass; the
selected comparison took 10.66 seconds. Its worker and watcher have ended.
This bounded check is not a new 353-record run, complete-category result or
whole-record disposition. The source-data validity S+h campaign remains
historical evidence pending a selected current consumer, not an already
restored executable path.

The frozen mechanical plan has 144 slots over 36 labelled branches. Its first
four directions completed as bounded coarse numerical misses; the other 140
directions of that historical plan remain unopened. The current eight-plus-eight
P2 cohort is a separately frozen experiment, described above. Exact cyclic automorphisms map the
branches into twelve solver orbits without retrospectively changing that
denominator. A matched diagnostic found five phase-route versus three direct
linear-first numerical survivors; the latter lost two phase survivors.
This motivates testing phase basin finding plus linear-space refinement, not
assuming that fewer numerical evaluations improve complete-category yield.

One formal, deeply reopened exact invariant artifact passed the complete
239-residual checker. Its 7,032-byte file has SHA-256
`6bf811bc00b201314a331b328d8f6081974ce66dbd6963e8cd97f5b721d300f0`.
Its fixed producer uses constrained phase refinement alone; the proposed
phase-to-linear hybrid is not the producer of this artifact.
The same implementation's fresh-process replay establishes persistence, not
independent algorithmic qualification. Earlier unretained diagnostic results
do not acquire formal evidence status through this later run.

The ordinary `6e008955` and grouped `4bd09738` compiler runs were interrupted
without complete output or a valid resume unit. Their failures remain
historical evidence. The later complete N/F construction, positive matrix
verification and fixed-parent identity join are closed; exact current costs
and the original/corrected P2 cohort boundary have one account above. The
target is a complete fusion `N/F` category, not automatically braided `N/F/R`.

Detailed route evidence is in the
[trial record](docs/reports/z14-seed-trial-readiness-2026-09-01.md),
[constrained-route audit](docs/reports/z14-constrained-seed-route-audit-2026-09-02.md),
[relative-tower differential](docs/reports/p1-a-z14-relative-tower-propagation-differential-2026-09-05.md),
[retained range differential](docs/reports/p1-a-z14-signature-local-streaming-accumulation-differential-2026-09-05.md),
and [current implementation audit](docs/reports/scientific-implementation-and-structural-cost-audit-2026-09-06.md).

External-source reproduction remains a parallel benchmark/evidence program,
not a prerequisite for trial search. Complete verifier-positive Z14 fusion
data now exists, but no novelty or all-Z14 family census claim is established.

## Active-mainline extraction and repository-contraction status

M0 established the stage-shaped live vertical, narrowed the selected Julia
closure, classified every executable source, contracted the ordinary gate, and
reconciled current documentation. It was an extraction and qualification
boundary, not completion of physical repository contraction.

The local contraction and scientific controls through the native I/O cut are
committed in `46f2f586`. The physical inventory above remains
well above the 300-source and 120,000-line maintainability ceilings.
Classification prevents dependency drift but is not permission for deletion.

Each further cut must select a whole obsolete consumer or one fixed-workload
kernel cutover, establish that the retained current owner is not scientifically
weaker, run proposition-sized controls and the complete safe-copy gate, then
remove the predecessor without a compatibility wrapper. Released data,
historical evidence, dated reports, and exact producing revisions are outside
the deletion boundary. Python/Julia changes follow the same rule.

The [current consumer audit](docs/reports/localized-elimination-and-exact-io-contraction-2026-09-07.md)
records the latest cut. Earlier contraction evidence remains in the dated P1-R
reports and append-only task ledger rather than this current-state owner.

## Nonclaims and known gaps

- No current result establishes a new category.
- No selected family census, global equivalence quotient, or external novelty
  claim is complete.
- Development-local S1 and held-out S2 are terminal bounded calibrations, but
  neither establishes model advantage, a permanent LLM allocation, or a
  release-API transport qualification.
- The `Z/2 x Z/4` S2 trial sampled eight slots from 29 eligible held-out orbit
  representatives; it is not a full-domain SP2 partition or novelty result.
  Its rank/`N` external comparison leaves the sole nonempty compatible
  AnyonWiki fibre unresolved and grants no exact-positive equivalence.
- The completed finite G5 package and independent receipt remain named by
  exact IDs and reports, but a current project-storage audit did not locate
  their 4,666-byte and 2,614-byte canonical files. The package-specific
  Layer-37-through-85 executable replay is now retired; reopening that
  historical result requires its producing Git revision plus restored archive
  bytes. This is an explicit current-capability deferral and artifact-
  availability gap, not a refutation of the recorded finite computation or a
  template for future G5 claims.
- Identity implementation provenance is not yet packaged as a release artifact.
  Current identity kernels receive independent Python checks of the complete
  coordinate domain, canonical gauge lattice, and SP2 envelope binding, but
  not an independent exact reevaluation of every invariant value. Release
  review must select the final implementation/evaluator binding and any
  claim-required independent C7 replay.
- The stopped R4 toric-v8 and bounded-v9 observations have no terminal result,
  proposal, verifier output, or controlled performance claim. Their dormant
  specialized implementations are retired; reopening generic R4 requires a
  new theory-motivated exact decomposition rather than reviving those intents.
- The proposal-only Atlas MC1--MC4 profile/subject/claim/component registry
  cluster is retired. Its later 47-descriptor frozen artifact remains
  historical evidence at its producing revision, not a current component
  registry or writer path. Selected N callbacks are direct, E3 binds its exact
  current implementation closure locally, and a fresh composite E3 native
  result still requires configured LRAT producer/reference executables.
- The generic category experiment has passing R2 predecessor/candidate and
  R3_001 source-blind exact-output observations, but its unconsumed cutover
  source was rejected rather than retained as a parallel framework. There is
  no current verifier cutover or rank-wide braided census; global low-rank
  fusion coverage for `R3_003` and `R3_004` remains open.
- The two complete Z14 source/N/F inputs and the exact closure of one source
  branch do not establish all-Z14 coverage, braiding, general GL equivalence
  or novelty. The fixed linear/quadratic source reduction is integrated in its
  existing target/artifact owner. One full new-arithmetic cold consumer now
  completes within the current budget and matches its entire reference
  output. This does not expand that fixed-branch scope; the old construction
  RSS target is not a blocker.
- Claim-scoped code volume remains large. Classification alone is not a
  maintenance or retention result: obsolete owner/backend/glue/test chains
  must be physically removed after proposition-scoped non-weakening and
  source-binding review, while selected independent implementations remain
  separate.
- Product L0/L1/L2, signatures, admission, writer, and database release remain
  inactive pending human review.

## Compact milestone history

- July 2026: exact based-ring, category, identity, evidence, and KB contracts
  were established; see ADRs 0001--0038 and dated reports.
- Early August 2026: lossless proposal accounting, closed artifact references,
  released-category identity layers, and claim-scoped gates were established;
  see ADRs 0039--0046.
- Mid-August 2026: external-source roles, search-mainline separation, and
  relative comparison scope were corrected; see ADRs 0047--0050.
- 27--29 August 2026: complete-category rapid search, Python-first control, and
  whole-repository contraction were accepted in ADRs 0051--0053.
- 30 August 2026: the active vertical and Julia kernels were contracted,
  lifecycle/gate boundaries strengthened, temporary worktrees reduced, all
  current documentation received a second canonical-owner review, and the
  coherent M0 tree passed clean Z5/Z14 controls plus the frozen safe-copy
  development gate.

Detailed exact-commit and artifact chronology remains in `docs/reports/`,
`tasks/ledger.jsonl`, and Git history. Those records are historical evidence;
they do not override this current status or [the roadmap](docs/ROADMAP.md).

## Maintenance rules

1. Update current execution order only in `docs/ROADMAP.md`.
2. Update live system ownership only in `docs/ARCHITECTURE.md`.
3. Add milestone outcomes here as compact facts, not repeated transcripts.
4. Put detailed one-off results in a dated report.
5. Never rewrite released database or historical artifact bytes to match new
   code.
6. Run known long tests from frozen safe copies and keep core development in
   the main worktree.
