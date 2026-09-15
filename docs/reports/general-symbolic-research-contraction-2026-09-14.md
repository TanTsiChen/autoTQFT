# General symbolic research: design, contraction and receiving

## Scope and decision

The selected scientific role is an optional collection of mathematical tools
for lattice construction research. Keep derivation, representation changes,
independent checks and learned-method reuse. Stop treating the separate
fixed-field symbolic program and its complete-spectrum roadmap as a necessary
research architecture. The [maintained design](../design/symbolic-study.md)
defines the resulting boundaries.

This work started from main `5d24b312`, which already contains PR #39. The
compatibility review first used integration `689b1784`, then received its
reviewed successor `0cbcaa02`. The complete consumer cut at `0593ada5` is now
received into the integration branch. Theory and numerical worktrees remain
independently owned and are inspected without modification.
The original PR #37 and #39 author contributions remain in Git ancestry; this
is not an attribution-erasing rewrite or an automatic revert of either PR.

The audit examined the integration implementation and real research artifacts.
The completed P0 work qualifies general finite operator expansion, binary
research receiving and physical retirement of the duplicate producer. The
allocated P1-1 construction/reuse experiments and P1-2 full-chain receiving are
also complete. Their actual results below are distinct from the software
qualifications; neither establishes a new phase or a general constructor.

## Scientific findings governing the cut

1. **The public field restriction is structural.** Native scalar arithmetic and
   interchange assume four coordinates in `Q(zeta8)`. Even `sqrt(3)` and an
   ordinary order-three clock coefficient cannot pass that conversion. Local
   matrices and geometry are fixed before research; only selected coupling
   coefficients become parameters. The older Python checker also imposed
   unrelated dimension/factor/span whitelists. These are not a general research
   design merely because unsupported inputs are labelled honestly.
2. **The old request receipt can overclaim.** Nonrelation operations can receive
   `relations` or `unknown` fields that are not evaluated, while the host labels
   the whole request passed. The audited `I=0` control fails under `check` and
   is ignored under `stabilizers`. This is a request-fidelity defect, not a proof
   of the false relation. The cut first corrected that producer boundary;
   historical receipts retain their original scope and require the audit's
   qualification, not retroactive claims about the corrected implementation.
3. **Binary feedback is a real consumer gap.** `lattice_research_resources`
   decodes every retained artifact as UTF-8, but the symbolic numerical verb
   writes an NPZ eigensystem. The audited actual numerical/reopen attempt fails
   there. Preserve original artifacts and represent readable/binary resources
   explicitly during the receiving cut; do not silently discard results.
4. **Complete finite spectral solving has not justified its priority.** Exact
   free-fermion spectra or all stabilizer characters can be legitimate selected
   calculations. They do not generally solve interacting construction problems.
   In the integration pilot, lattice research had already derived the proposed
   toric-field coefficients before symbolic checking. Independent confirmation
   was useful, but was not discovery of a new construction or demonstrated
   fresh-session reuse of the symbolic tool.
5. **A virtual-path sum needs its exact claim.** The integration-only
   `projected_paths` computes specified path contributions. It does not include
   every term of a general effective Hamiltonian. For `H0=diag(0,1)` and `V=X`,
   the lower eigenvalue is `-lambda^2 + lambda^4 + ...`; the corresponding simple
   repeated-resolvent paths alone miss the fourth-order term. Global resolvent
   existence and a controlled low-energy approximation are separate obligations.

These findings do not revoke unrelated numerical dtype/Hermiticity fixes,
valid finite mathematical controls, or original author credit.

## File and consumer disposition

| Original source / surface | Final disposition | Preserved obligation |
| --- | --- | --- |
| `backends/operator_algebra.py` | Keep the existing general finite tensor mechanism; remove artificial size whitelists and expose expansion. Implemented in this increment. | Preserve relation/linear-span semantics, residuals, exact scalar parsing and confined lattice research calls. |
| `lattice/model.py`, `lattice/operators.py` | Keep physical matrix/action and parity semantics. No change here. | Independent column action remains the physical reference; do not insert another JW string into an already graded input. |
| `realization/lattice_program.py`, `lattice_research.py`, construction-principle/program retention | Reuse research selection, calculation, records and feedback; add no parallel symbolic history. | Qualify actual retained output and subsequent reads, then actual lattice proposer use. |
| `realization/symbolic_input.py` | Removed. A finite-Hamiltonian conversion is at most an optional adapter for a calculation needing it. | Physical coefficient conditions remain in the physical model; no fixed field is added to its contract. |
| `realization/symbolic_program.py` | Removed with duplicate orchestration and its numerical entry. | `realization.symbolic_evidence` preserves historical reading and scope audits. Existing lattice research and check owners receive original binary evidence. |
| `backends/symbolic.py` | Removed after cutting over its continuing consumer. | The native Pauli reference call moves to `realization.pauli_count.native_reference`. The symbolic-only dense decomposition route retires; general numerical solving remains. |
| `SymbolicScalars.jl` | Fixed-field producer removed with its dependent symbolic kernels. | Domain/restriction reasoning remains useful through established mathematical libraries; completed source-bound results retain their original bytes and meaning. |
| `SymbolicParameters.jl` | Removed with its exclusive ordering machinery. Affine elimination and feasibility remain valid mathematical ideas. | A future selected calculation can use established libraries and must preserve exceptional cases; no new parameter framework is introduced. |
| `SymbolicOperators.jl` | Duplicate finite algebra and narrowly encoded transformations removed. | General expansion/checking retains its existing owner. Additional transformations need a real construction question and assumption/residual qualification. |
| `SymbolicPaulis.jl` | Dedicated complete-spectrum and projected-path producers removed. | The shared numerical Pauli primitive remains. Historical path sums are readable without becoming complete effective-Hamiltonian results. |
| `SymbolicQuadratics.jl` | Dedicated full quadratic-spectrum feature and live producer removed. | JW applies to interacting models and does not justify retaining this specialized solver. A future quadratic calculation can use an established library when needed. |
| `PauliAlgebra.jl`, `pauli_reference_driver.jl`, former `backends.symbolic.pauli_reference` | Native sources unchanged; Python invocation received by the existing numerical owner. | Pauli phases, signed dependencies and interval-counter controls agree on eleven complete native/Python cases. Complete spectral enumeration is not compulsory. |
| `dense_reference.py`, numerical precision controls | Symbolic-only decomposition coupling and its exclusive fixture removed. Numerical ownership remains separate. | Complete physical reconstruction, double precision and Hermiticity improvements remain; affected controls pass. |
| DSH `symbolic-study` manifest/profile, `dshworker.py`, bundle launch/worker/policy and exclusive tests | Duplicate live role, flags, schema entries and exclusive tests removed together. | Normal lattice/numerical launch, context separation and historical evidence reading pass affected consumer checks. |
| Phase PRDs, ADR and qualification reports | Preserve historical decisions and original results; remove their active-roadmap authority. | The maintained design and roadmap state the current direction. Historical tests are not evidence of general construction yield. |

Paths in this table are relative to `prototype/autotqft/`, `prototype/jl/src/`
or the named integration surface as appropriate. The dedicated native
scalar, parameter, operator, Pauli and quadratic symbolic producers, their
driver and exclusive tests are removed. The shared numerical Pauli sources
are distinct and remain. Historical reports retain their then-current paths.

## Initial operation qualification before the consumer cut

`algebra_expand` returns named ordinary tensor expressions with explicit basis
matrices and support. It reuses the existing kernel and confined research
writer, and refuses relations/unknowns instead of ignoring them. This exposes
graded-to-ungraded conversion without a new JW-specific language or dependency.
The previous limits of local dimension 8, 32 factors and 64 real coefficients
are removed; the existing visible work budgets remain.

All 13 focused tests pass in 1.633 seconds (whole invocation 2.032 seconds):

- eleven finite-algebra tests, including exact comparison of interacting
  four-mode expressions against independent occupation-basis action;
- the actual confined lattice-program expansion and incompatible-request
  control; and
- the existing confined check/linear-solve and retained-source consumer.

The interaction controls include density-density, four-operator pair transfer
and six-operator density products. Adjacent and periodic-closing hopping keep
their correct support; removing the middle string changes the actual matrix.
An exact `sqrt(3)` coefficient, a 9-dimensional local operator, 33 ordered
factors without a many-body matrix, and a redundant 65-coefficient span exercise
the former restrictions. The largest allocated Hilbert matrix is 16 by 16.

These initial tests confirmed finite expression semantics and confined tool
access. They did not establish family-size theorems, microscopic TQFT claims,
autonomous research yield or full producer retirement; the later consumer
qualification below covers that retirement. A reverse fermion-word interface
is not implemented by this work.

Before retirement, the native producer was corrected to refuse unconsumed request fields and extra
relations/unknowns in nonrelation operations before entering algebra. The host
retains this as an unsupported request, not a failed physical assertion.
All 129 native operator assertions pass in 20.235 seconds. One actual confined
worker query with `I=0` under `stabilizers` returns `invalid_input`; its frozen
receipt reopens as unsupported. That test passes in 25.165 seconds. The first
native rerun exposed an old transformation fixture carrying unrelated solve
fields. The corrected fixture selects the transformation alone and keeps the
original transformation checks plus an explicit rejection of the old request.

Structural lifecycle, development-entry, validation-policy and ledger checks
pass. The 20-case privacy scanner self-test and changed-file privacy/link
checks pass. The affected-consumer follow-through also passes:

| Consumer | Result | Whole invocation |
| --- | --- | --- |
| Lattice program | 18 tests, including the new expansion and existing authoring/feedback consumers | 3.467 s |
| Native sector decomposition | 38 assertions | 12.444 s |
| Native quadratic representative controls | 48 assertions; the larger optional quadratic suite was not selected | 15.280 s |
| Native stabilizers | 486 assertions, including the existing complete 256-state reference | 16.656 s |

Together with the finite-algebra and rejected-receipt checks above, this is
30 distinct Python tests and 701 native assertions. Repeated focused calls
are not counted twice. These old-consumer checks preserve behavior during the
cut; they do not restore the retired feature roadmap's scientific priority.

Concurrent theory work advanced to `6ce99d3b` with a further staged
coverage refactor; it was inspected without editing or importing its private
code. This increment changes no category interface or interpretation.

## Binary receiving

The binary receiving increment now preserves arbitrary reference bytes as
opaque `.bin` inputs while category, brief and checker contracts remain text.
Confined lattice calculations can consume those bytes; construction-history
preparation retains them without treating them as executable programs.
Forty focused Python tests pass in 3.603 seconds. An actual old four-state
numerical artifact reopens with its original `float64` energies and states;
the receiving probe substitutes only a controlled matching physical-candidate
association and performs no new eigensolve. Evidence is retained under
`WORK/symbolic-rebuild-w2yij8lu`.

The same receiving probe reopens all 13 original research records and four
projected-path records from the earlier lattice pilot. None of those ten
checks carries the ignored extra `relations`/`unknown` fields. The separate
old adversarial probe does: its stabilizer report retains the historical
`passed` label despite an unconsumed false relation. Original bytes are not
rewritten. The historical reader exposes that scope defect rather
than transferring the label as a current complete-request guarantee. The three
path checks remain formal path sums, not complete effective Hamiltonians.

## Consumer cut and current receiving

The implementation now receives the current full-chain consumers from
`0cbcaa02` at `23b5d6ef`, retaining both histories and every task event through
the committed ledger writer. The dedicated symbolic DSH role, manifest,
profile, launcher/worker/policy branches, fixed-field scalar/parameter/operator/
quadratic/stabilizer producers and exclusive tests are physically removed.
The integration-only projected-path producer retires with them. Its completed
source-bound results remain readable; it is not relabelled as a full effective
Hamiltonian method.

The read-only `realization.symbolic_evidence` owner preserves completed ledgers,
requests, implementations, outputs, original checked reports and context.
Receiving audits expose known unconsumed obligations and separately state that
old mathematical labels have not been requalified. No compatibility wrapper or
new symbolic research scheduler remains. Existing lattice calculation,
independent check, principle/program retention and continuation are the live
research path. Binary references now traverse both roles and their continued
research, with typed briefs/subjects still textual.

The shared `PauliAlgebra.jl` source and native driver are unchanged. Their one
live invocation moves to `realization.pauli_count.native_reference`. All eleven
native/Python complete numerical comparison cases agree, including signed
relations, zero/negative couplings, complete-count refusal and binary local
spaces: Python 0.108 seconds, Julia 49.450 seconds including process startup,
447,709,184 bytes peak sampled native RSS. No runtime-default change is made.
The old symbolic-only dense sector-export consumer and its exclusive precision
fixture retire. General dense solving, exact Hermiticity, full reconstruction,
real/complex binary64 validation and the separate numerical sector facilities
remain in numerical ownership; the affected precision tests pass.

The final focused Python invocation passes 89 tests in 5.926 seconds, including
both-role binary calculation, original-resource check routing, exact interacting
JW expansion, arbitrary dimensions, historical scope-defect receiving and
explicit native failure without fallback. TypeScript build and eleven selected
policy tests pass. Source lifecycle, development-entry and validation-policy
inventories and scientific-reference checks pass. Frozen source `0593ada5` subsequently passes complete native G0/G1 in
237.652 seconds, the four selected real DSH/bundle/worker compositions in
35.048 seconds, and actual runtime preflight in 0.807 seconds. The four
scripted-model cases cover changed-candidate checks, numerical execution,
comparison/continuation and lattice authoring/feedback; they are not actual
LLM construction evidence. The exact source is fast-forward received into
`integration/session-closeout-20260914`. No remote publication is performed.

A further audit fixes generic symbolic pivot overclaiming in the public Python
linear kernel. Equivalent parameterized local matrices and coefficient spellings
expand identically. A parameterized linear solve needing rank strata remains
unresolved; independent specializations demonstrate the different nullities at
the degenerate and ordinary points. The follow-through also checks the operator
image rank after solving coefficients: `Q=c a X` with `[Q,X]=0` has one free
coefficient for every `a`, but its operator space has dimension zero at `a=0`
and one otherwise. Constant constraint rank does not settle that second rank.
Both ranks now refuse unsupported parameter coverage. Internal coefficient
coordinates use fresh symbolic identities so a physical parameter named `c0`
cannot collide with the first search coordinate. The two new controls reproduce
the former overclaim/internal error before the fix; all 90 affected Python
tests then pass in 6.030 seconds. This is not a fixed coefficient-field
restriction or a general parameter solver. General derivations use established
libraries through confined calculations with explicit conditions.

The physical coupling-condition lesson from integration is preserved in the
research design: formal algebra, physical domains and chosen specializations
remain distinct. Removing its narrow adapter does not remove physical model
conditions or make incomplete substitutions valid. No category interface,
lattice contract, numerical exposure policy or scientific-admission rule changes.

The follow-through at `c934b679` passes frozen native G0/G1 in 228.883 seconds,
TypeScript build in 0.660 seconds, the four selected DSH compositions in
33.572 seconds and runtime preflight in 0.669 seconds. It is fast-forward
received into the local integration branch. The two construction experiments
below remain on their original immutable `0593ada5` source. Their generated
Fraction/SymPy calculations do not call the corrected parametric linear solver;
they are not described as runs at `c934b679`.

## Actual construction research and method transfer

All scientific roles use the shared model interface with `gpt-6-astra`, effort
`max`, and private local authentication. The local driver configuration and
credentials are not repository artifacts. Results live under
`WORK/symbolic-rebuild-w2yij8lu`; the earlier scope audit and original failures
remain unchanged.

### An interacting candidate and finite perturbation mathematics

The actual category proposer selects a complete pointed bicharacter input
(`V4`, matrix code `0100`). Its one candidate reaches a positive verified
identity terminal with no worker errors. The category role takes 72.566 seconds,
including launch; the public downstream reader reopens the retained result.
This is a known-category control, not new-category discovery.

The actual lattice proposer selects an edge-qubit torus Hamiltonian with star
and plaquette terms and both onsite X and Z fields. At the submitted point,
`J=1`, `hx=1/10`, `hz=1/8`; its microscopic terms do not all commute. It writes
its own 10,037-byte finite perturbation program and retains its source,
conventions, results, construction principle and independent-check request.
No dedicated symbolic program or new native kernel is invoked.

The program uses exact rational Pauli-word accounting through third order on
3x3, 3x4 and 4x4 tori. At the commuting anchor it obtains the four-dimensional
ground space and gap `4J`. The first-order projected contribution vanishes;
the second-order contribution is scalar. Third-order noncontractible terms
occur when a cycle has length three. The program explicitly leaves higher
orders, folded terms outside its stated order, remainder estimates and a
quantitative phase-stability statement unresolved.

An independent-context checker builds a different signed Fourier-orbit action
on the anchor ground space. It compares complete four-by-four logical matrices,
not spectra alone, and exercises wrong denominator, multiplicity and cycle
controls. Its selected finite results agree. A toy case with nonzero `PVP`
detects omission of a required third-order folded term. An initial metadata
accounting defect is corrected in a separately retained checker revision; the
original calculation remains available. The final report has 26 rows, including
unsupported stability/remainder claims and incomplete source-conformance scope.
The check role takes 1171.892 seconds; its four calculations each take under
two seconds. Role wall time must not be presented as kernel execution time.

A separate developer audit executes the retained original program and checks
withheld 4x3, 3x5, 5x3 and 4x5 instances against an independent closed-walk
count. These pass without allocating their many-body Hamiltonians. That audit
qualifies the selected finite formulas; it is not autonomous method reuse.

The lattice proposer then reads the independent feedback, retains the useful
principle and submits the noncommuting microscopic candidate. This feedback
role takes 534.440 seconds, following the 932.753-second initial lattice role.
The optional unresolved perturbation proof does not force a research-only
terminal. Independent candidate checking and numerical routing are recorded
separately below; no finite-size phase evidence follows from these formal
calculations.

### Changed category and a changed research method

A fresh lattice proposer receives the complete six-object metaplectic input
with 58 N, 725 F and 47 R entries, together with the preceding retained
principle, program, original evidence and independent feedback. The category
and its separately qualified physical interpretation are existing public
inputs. They are reopened, not newly searched or reverified in this experiment.

The model chooses not to run the old Pauli perturbation program on the new
category. It retains the channel/support accounting lesson, writes a new
12,998-byte diagnostic, and executes that diagnostic on both actual category
inputs. This is actual method revision and cross-target use, not literal reuse
of the earlier program or discovery of a general constructor. Initial research
takes 703.514 seconds; the diagnostic calculation takes 0.335 seconds.

The proposed construction route investigates a connected algebra `1 + epsilon`,
its local modules, and an Abelian effective parent. It retains an explicit
three-channel F block; reducing that block to its vacuum channel loses
unitarity. The new coefficients involve `sqrt(5)` and fifth roots, outside the
retired public `Q(zeta8)` restriction. The experimental programs have explicitly
limited scalar decoders for their selected inputs. Those restrictions are not
installed as a public mathematical tool or a category eligibility rule.

The proposed Abelian parent has the A4 Cartan K matrix, determinant five and
signature four, with a chosen discriminant-group generator whose quadratic
form is `q(n)=exp(2*pi*i*3*n^2/5)`. This is an effective-theory construction
step, not a microscopic Hamiltonian. The local-module dimension formula
requires a nondegenerate category and a connected etale algebra; it is not
just division of two dimensions. See
[Davydov, Mueger, Nikshych and Ostrik, Corollary 3.32](https://arxiv.org/html/1009.2117v2).
The metaplectic gauging theorem supplies a possible categorical relation to a
cyclic parent, with a remaining gauging choice; it does not supply the required
microscopic couplings. See
[Ardonne, Cheng, Rowell and Wang, Theorem 3.2](https://arxiv.org/html/1601.05460v1).

An independently written checker completes 29 scoped rows: sixteen passed,
seven deliberately false control propositions failed, four applications or
claims remain unsupported, and two remain unchecked. The positive finite rows
cover the algebra, fixed-gauge module actions and locality, conditional
five-simple exhaustion, indexed roots, and the even discriminant form. The
module actions are `+i` and `-i` in this gauge, not ordinary sign actions; the
corresponding wrong-real-action control fails. A reduced invariant match does
not determine the fixed-action product labels or complete inverse-gauging data.
The report retains those distinctions and requires separate qualification;
an independent context alone is not a canonical mathematical verifier.

The actual lattice proposer responds to every row, then extracts and reuses
three helper definitions from its retained program in a new 12,290-byte
diagnostic. It computes all sixteen ordered pairs of the four nontrivial local
modules, with eighty candidate balanced-map/right-linearity systems, and
retains chosen maps and projection residuals. The calculation takes 0.462
seconds and also checks the old category's inapplicability to this fixed-object
branch. Wrong crossing, missing-coordinate and algebra-rephasing controls are
retained. This later calculation is unqualified author research; the earlier
independent report is not a check of this new code. It does not supply daughter
coherence maps or a complete gauging construction.

The episode ends in an explicit research pause without a physical candidate.
The stated scientific obstacle is the missing microscopic symmetry,
Hamiltonian and low-energy construction. The exhausted independent-follow-up
allocation is separately recorded as operational. No TQFT nonexistence or
phase rejection follows. The complete research invocation takes 2599.094
seconds after input preparation; the outer driver separately includes its
initial wait. All three actual roles terminate normally.

Public receiving at `c934b679` reopens the six original research records, five
feedback records and all 29 check rows. Preparing another research task
preserves both program byte strings among 216 bound resources, in 0.216
seconds. It launches no further model and grants no new mathematical validity.
The delivered capability is consequential method revision, actual helper reuse
after criticism, and retained explicit nonresults. This single episode does
not establish a statistical efficiency gain, a new phase, or autonomous
discovery of a general lattice construction framework.

## Actual numerical receiving

The interacting candidate's independent definition/source check completes
27 rows in 1207.484 seconds. Its complete physical definition and source
coefficients pass; the public interpreter agrees on sixteen selected complete
columns. Those sampled columns alone do not qualify every interpreter input.
Full microscopic category correspondence and endpoint phase stability remain
unsupported, and original external references remain unchecked. Eight
calculations retain one undeclared-output execution failure and its subsequent
successful control run. The lattice proposer continues the unchanged candidate;
one rejected request for an absent JSON key remains in its feedback ledger.

The actual numerical role then completes in 908.745 seconds. It receives the
physical Hamiltonian and numerical policy, with no supplied target answers or
research-history packet. Its recognition of the star/plaquette structure and
general-theory reasoning are explicitly recorded; absent target context is not
a claim that the model lacks prior knowledge.

The original two-field 3x3 instance has full dimension 262144 and is refused
under this test allocation's dimension limit. The numerical agent chooses
distinct auxiliary parameter points with `hx=0`. The plaquette charges then
commute with H; their all-positive block has dimension 1024 with neither
logical loop fixed. Four independently submitted and collected C jobs compute
the complete selected-sector spectra using `scipy.linalg.eigh`, `float64`,
512 MiB and two threads each. No full 262144-dimensional matrix is materialized.
No numerical solver or scheduler code changes in this work.

| Auxiliary `hz` | `E4-E1` | `E5-E4` | Complete block solve time |
| --- | --- | --- | --- |
| 1/8 | 0.00953621058 | 3.07641342329 | 2.697 s |
| 1/16 | 0.00112115978 | 3.54666025416 | 2.687 s |
| 1/32 | 0.00013802685 | 3.77541769376 | 2.794 s |
| 0 | unresolved at numerical precision | 4.00000000000 | 1.374 s |

These are observed finite low-energy cluster splittings and exterior gaps in
one selected block. Each solve returns all 1024 states; the diagnostic prefix
size four is not its requested eigenpair count. The numerical role retains
competing prefixes and distinguishes the unique finite ground state at nonzero
field from a separated four-state cluster. Five further measurements examine
physical loop actions and complete local operator algebras in the retained
subspaces. A separate sector audit retains the unsolved sectors. Four computed
attempts, one unavailable attempt and all derived observations are frozen.

The numerical analysis explicitly states that none of these auxiliary results
is a spectrum of the original two-field point. There is no unrestricted
sector ordering, size scaling, thermodynamic gap, TEE or modular-matrix result.
Field-dependent splitting at fixed 3x3 geometry is not finite-size scaling.
The target-aware comparison completes in 968.692 seconds, retaining fourteen
comparison rows and four deterministic quantity comparisons. Its original-point
summary is `INSUFFICIENT_DATA`, `NO_DIRECTIONAL_EVIDENCE`, `NO_VALID_COMPARISON`
and `NOT_ASSESSED` robustness. Auxiliary finite-anchor, dressed-cluster and
unique-block-ground-state explanations receive separate scoped assessments;
none identifies an alternative TQFT. The original-point nonresult, all raw
dependencies, competing prefixes and lack of size scaling survive receiving.
Two invalid requests are retained: an absent JSON key and missing row citations
for an alternative hypothesis. The model corrects the latter before freezing
its assessment.

### Numerical feedback triggers a new finite analytical argument

The lattice proposer reads both frozen analyses and authors a 6,643-byte
diagnostic and a self-contained compression/min--max argument. It changes no
Hamiltonian and performs no numerical eigensolve. For a complete rank-m anchor
projector P, it uses scalar compression `PVP=cP` and a lower bound on
`Q(V-cI)Q`, with `Q=I-P`. Min--max then bounds the m-th eigenvalue using P and
the next eigenvalue using Q, without requiring either subspace to be invariant
under the perturbed Hamiltonian. A separate cross-block norm bounds the
lowest-band width. The statement is a general finite-dimensional lemma; its
Pauli diagnostic is a selected application.

For the original 3x3 two-field point, the proposed exact lower bound after the
fourth level is `4-9*sqrt(41)/20`, approximately 1.1185940932; a separate
bandwidth upper bound is approximately 0.3205115612. The previous two-sided
Weyl bound remains correctly nonpositive. The improvement uses the additional
compression premise, not different parameters. The same criterion gives a
positive bound on 3x4 and no separated-band inference on 4x4. It scales with
volume and supplies no thermodynamic gap or exact finite-field degeneracy.

The existing research loop uses its last allocated independent-check round.
The checker reconstructs the source and all 54 Pauli coefficients, builds
exact actions on the full four-dimensional anchor frame, reviews the general
proof, and checks six complete public action columns. The final report has
28 rows: sixteen passed, nine deliberately false controls failed, one retained
implementation failure, one unresolved extra 4x4 claim, and the separate
qualification requirement left unchecked. The first calculation's incomplete
scalar decoder is corrected in a new retained version. A rejected absent-key
read also remains visible. Six calculation records and original inputs are
preserved; the complete check role takes 1139.477 seconds.

Positive rows include the original full-space finite bound and finite path,
the complete anchor leakage identity, and a separate auxiliary `hx=0` argument
excluding other plaquette sectors from the lowest four levels. The last
argument does not locate the fifth level or turn an in-block gap into a global
gap. The old numerical flags and comparison remain unchanged. Wrong scalar
compression, an incomplete anchor projector, coincident error syndromes,
inconsistent signed constraints and applying auxiliary sectors at the crossed
fields all have explicit false controls. The report retains
`qualification=required_separately`; it does not create a canonical verifier
or a phase certificate.

The initial numerical-feedback role completes in 656.365 seconds. The final
post-check lattice role completes in 576.787 seconds, retaining an updated
construction principle and a response addressing all 28 rows. It pauses the
unchanged candidate with no further numerical or check request. Two independent
research rounds have been consumed; that operational limit is separate from
the still-open phase and original-point numerical questions. The entire open
research invocation completes in 8540.266 seconds, after the actual category
stage and preparation.

Cold public receiving at `c934b679` reopens the original complete episode and
its later checked-research continuation in 1.026 seconds. It verifies the
original numerical arrays, both feedback responses, the later check inputs and
all 28 rows, and the final unchanged-model join. The first response's research
decision and the later pause remain distinct. Every original numerical array
uses `float64`, with integer physical indices. No additional eigensolve or
scientific qualification is performed by receiving.

### Separately seeded finite numerical calibration

The known-model calibration uses the committed v2 edge-qubit example and
records its deterministic seed origin. An initial mistaken choice of the
historical-format example is refused before any model call; its records remain
unchanged. The v2 successor's actual independent check completes 23 rows in
957.823 seconds; the lattice proposer continues it in 419.803 seconds. All
subsequent scientific roles use `c934b679`. This calibration does not measure
autonomous initial construction or new-phase discovery.

The numerical agent independently selects five runs, six state measurements,
two size comparisons and one sector audit. All five C jobs succeed and are
collected. No selected target hypothesis is supplied; the agent records its
recognition of the physical star/plaquette Hamiltonian and the timing of its
predictions. The zero-field and equal-field observations are distinct:

| Shape and fields | Computed space | Four-state width | Exterior gap |
| --- | --- | --- | --- |
| 2x2, zero fields | all 256 states | unresolved at numerical precision | 4 |
| 3x2, zero fields | all 4096 states | unresolved at numerical precision | 4 |
| 3x3, zero fields | all 1024 states in the selected plaquette sector | unresolved at numerical precision | 4 within the sector |
| 2x2, `hx=hz=1/10` | all 256 states | 0.0572588727 | 3.4284803682 |
| 3x2, `hx=hz=1/10` | all 4096 states | 0.0608298715 | 3.3011068693 |

The unrestricted references use `numpy.linalg.eigh`; the selected-sector
reference uses `scipy.linalg.eigh`. The physical definitions are exactly real
and the eigensolves use real double arithmetic. Complete dense archives include
both the Hamiltonian and eigenvectors; their file size is not a measurement of
solver peak memory. The numerical role completes in 1019.877 seconds, including
its study design, measurements and analysis.

The complete unrestricted spectra support fourfold lowest-energy multiplicity
within numerical precision at zero field on the two small tori. At nonzero
fields the finite ground state is unique; a separated four-state cluster is
different from an exactly degenerate ground space. Both size comparisons retain
the fixed width of two and perform no extrapolation. The single 3x3 block has
255 omitted sectors. An analytic commuting-involution lower bound is retained
as a separate theoretical argument, not relabelled as numerical sector coverage.

Complete local operator-algebra measurements distinguish short winding supports
from contractible regions. For example, a two-edge support that winds around
the 2x2 torus can act nontrivially on its lowest span; enlarging the corresponding
cycle removes that winding support. At nonzero fields, selected one-edge
operators have resolved nonscalar action on the four-state cluster, including
off-diagonal transitions missed by diagonal expectations. These are finite
state/geometry diagnostics, not TEE or modular-matrix measurements.

The target-aware comparison completes in 976.431 seconds with nineteen rows:
six compatible, two in tension, eight unresolved and three not measured. Its
summary records `SUPPORTS_TARGET` within the stated finite scope,
`COMPATIBLE_WITH_MULTIPLE_HYPOTHESES`, `INSUFFICIENT_DATA` and `NOT_ASSESSED`
robustness. Five alternatives retain their own scopes, including a tested
local-order explanation, fine tuning, field continuation and unresolved other
long-distance behavior. Their rows do not count toward the original target's
direction. The assessment does not identify the complete category or admit a
phase. An absent JSON-key request and an attempted theory-prediction citation
as numerical evidence are rejected and corrected before completion.

The final lattice proposer completes in 382.326 seconds with one retained
feedback assessment and an explicit pause of the unchanged candidate. It reads
both frozen analyses, preserves the finite support and limitations, and does not
reinterpret the pause as candidate abandonment or phase rejection. No further
research round was allocated to this separate calibration. The entire seeded
research invocation completes in 3765.325 seconds.

Cold public receiving at `c934b679` reopens the complete category, physical
proposal, independent check, all five numerical attempts, original arrays,
nineteen-row comparison and bound final response in 1.904 seconds. Archive
headers confirm `float64` Hamiltonians, energies and state arrays, with integer
sector indices. No new numerical kernel or model is executed by receiving.

## Design conclusions from the executed research

The useful PR #39 ideas are explicit algebraic questions, exact residuals,
representation changes, independent controls and retained programs. Their live
home is the existing construction-research loop. The experiments use that loop
both before a Hamiltonian exists and after an interacting candidate is proposed.
Neither case needs a fixed coefficient field, a separate symbolic agent or a
mandatory spectral calculation.

General tools do not require every generated research program to solve every
category. They require that a case program's explicit mathematical domain does
not become a public eligibility restriction or an undisclosed approximation.
The changed-category episode provides a concrete example: the lattice proposer
rejects direct use of a Pauli calculation, carries over its accounting lesson,
authors a different program and later reuses its helpers after criticism. That
is evidence of a functioning research/retention mechanism. It is not evidence
that one finite experiment has produced a universal construction method.

No additional public kernel is justified by this unit. The exact interacting
JW/tensor expansion remains a qualified available operation; the actual research
episodes do not invoke JW, so their outcomes are not evidence of its autonomous
selection. A future inverse adapter or reusable categorical construction tool
needs an actual question and a reviewed implementation. The open obstacle in
the nonpointed episode is the microscopic construction and correspondence, not
the absence of an exact quadratic eigensolver.

Whole-role cost and kernel cost remain separate observations. Here, generated
finite algebra calls take seconds or less and selected numerical solves take
roughly seconds, while actual research/check/comparison roles take minutes.
One episode cannot establish a general bottleneck or a causal reuse gain. Future
capability comparisons should measure completed construction progress and total
research cost; a faster isolated spectrum calculation is not sufficient evidence
of a faster category-to-lattice research chain.

Concurrent theory advances through `4a0e6fc9` were reviewed without modifying
that worktree. Its earlier `279f1759` adds optional exact double-braiding data to
the public category view, while later changes contract completion/archive
consumers without changing that view. The optional arithmetic optimization does
not restrict accepted complete category inputs. Receiving it, and the numerical
delivery at `a18eac10`, remains a separately scoped public-interface checkpoint;
neither is silently imported into these immutable experiments.

## Completed allocation and next research

P0-1, P0-2, P0-3, P1-1 and P1-2 are complete within their selected scopes. The
three actual experiments finish normally: nineteen model roles comprise one
category role, nine lattice roles, five independent-check roles, two numerical
roles and two comparison roles. Nine numerical solves and one allocation
nonresult remain visible. Both complete numerical episodes and the nonpointed
research-only episode reopen through the existing public readers. A research
pause is not a failed launch, a negative phase verdict or execution of a stage
that was never reached. No active task in this allocation remains.

The final documentation/reference, source-lifecycle, gate-policy and ledger
checks pass, as do the privacy scan and its twenty-case self-test. Both producing
snapshots remain clean. The final increment changes documentation and task
evidence only; the executable tree remains the qualified `c934b679` tree.

The next scientific work is an unanswered microscopic construction or
correspondence question, using the retained methods when relevant. The new
balanced-map program still needs independent checking before its mathematical
claims receive stronger authority. The compression argument offers a useful
finite research principle, with explicit volume and qualification limits.
Neither result justifies a new symbolic platform or establishes general
construction discovery or a statistical efficiency gain.

Review pending theory/numerical public deliveries at their own receiving
checkpoint, then prepare scoped publication of the accepted integration. This
work records local implementation and receiving; it does not publish a branch,
activate a database writer or admit a scientific phase.
