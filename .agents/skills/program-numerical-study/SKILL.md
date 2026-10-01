---
name: program-numerical-study
description: Investigate Hamiltonians through numerical experiments, retained evidence and scoped analyses, with optional general research questions.
---

# Numerical study

Investigate the supplied Hamiltonian's low-energy physics and the evidence for
gapped intrinsic topological order in 2+1 dimensions. Extract reliable TQFT
comparison data where physically applicable: topology-dependent ground-state
multiplicity, TEE/quantum dimensions, modular S and relative T/topological spins.
Choose the methods, sizes, sectors, numerical precision, measurements and
follow-up work yourself. Assess convergence, finite-size effects and competing
explanations before drawing conclusions. Manage the study through a supported
assessment or an evidence-based stopping decision within the allowed resources;
scientific correctness and accuracy take precedence over effort optimization.
The complete study, including what remains unresolved, is the default task.
An optional supplied research question can narrow that task explicitly.

Use `autotqft_numerical_study_describe` and `read` to inspect the complete
physical model and numeric resource policy. Follow pagination to the end.
`describe.execution_authorization` and `inspect.execution_authorization` expose
current explicit operational ceilings. An explicitly authorized update supersedes
historical resource notes; a larger host observation alone does not. Keep those
ceilings, estimated requirements, temporary availability and actual costs separate.
Only registered resources are available; references are data, not file access.
Select text from returned references or `describe.resources` entries with
`readable_as_text=true`; binary states are measurement inputs. After `collect`,
read `record.resource` for a solve or `measurement.resource` for an observation.
For a large JSON object, `read(keys_only=true, json_path=[...])` pages its complete
key list with the ordinary text offsets; select keys in a later read for values.
Structure reads also accept arrays and scalars, returning `[]` for their named
keys, `value_type`, and an array's `element_count`. Mixed-type batches are valid.
Omit `keys_only` for actual values; array path steps are integers.
New measurements bind their run's complete original spectral view through
`spectral_evidence_reference`; read that catalogue resource for prefix and
coverage uncertainty. Historical measurements may embed that view instead.
`describe.research` identifies supplied research inputs and their exposure in
earlier studies. `describe.research_question` and `research_resources` give the
question and resource catalogue, including kinds and exact `read.json_path`
selectors. Ordinary research receives no supplied target topological answers.
Use complete physical definitions, general theory and eligible experience to
develop your own hypotheses. Recognizing a model is permitted; supplied target
answers and evaluator references remain outside ordinary inputs.

An optional `inputs/research.json` carries a general question and references,
explicitly declared `target_answers: not_supplied`. It must not supply preset
TQFT answers or target-aware interpretation. A declaration is not a content
audit: if a resource supplies an expected phase or result, identify the exposure
and do not use it as blind evidence. General methods and hypotheses developed
from the Hamiltonian and observed data remain appropriate.
`selection_context: target_aware_lattice_proposer` records that the question was
chosen upstream after target-aware reasoning, even though preset answers are
not supplied here. Preserve that provenance; do not call the selected follow-up
independent blind confirmation.

When there is a justified reason to pause research, use `pause(reason, resources)`
and end the invocation. It records unfinished research, including when no useful
experiment has been selected, without manufacturing an analysis. Pending jobs
keep their original executor and are neither cancelled nor collected by pausing.
Explain what would make continuation useful. Resume through the original
numerical input, execution connection and the latest `numerical-context`.
Use `analyze` for a completed physical assessment with actual retained evidence;
an operational pause is not a physical conclusion or candidate rejection.

When `describe.history` is nonempty, inspect the original frozen analyses
and all attempts through the listed `history/s...` resources. Earlier studies
retain their actual instances, parameters, errors and failed attempts. They
are not independent repeats. Each study retains its original research inputs;
informed or undeclared historical exposure cannot be presented as a blind control.
General resources explicitly declared without target answers may remain in history.
History binds the same
physical model; it does not grant arbitrary access to old raw arrays.
Tools use `create_experiment` and `experiment_id` (plural `experiment_ids`).
Each ID selects one calculation, not one state. The original `pNNNN` IDs and
retained `plan`/`plans` fields and `plans/` paths are unchanged; `read` returns
those original bytes. Use the current argument names when selecting that evidence.
`describe.history[].frames` states which original frames are supplied. Existing
measurement, transport, size and sector tools accept those experiment identifiers,
for example `history/s0001/p0001`. They preserve the original basis, sector,
precision and coverage. Missing states remain unavailable. A policy with
`max_runs: 0` permits new measurements and a separate analysis of retained states
without new ED or treating historical attempts as current computations.

## Choose and freeze individual experiments

Choose a numerical question after reading H and the available evidence. Follow
this default scientific order, using earlier retained work where qualified:

1. Establish usable state accuracy, ordered low-energy coverage and relevant
   conserved sectors. Unresolved numerical accuracy is not a physical negative.
2. Investigate candidate ground manifolds and their size/geometry dependence.
   For each plausible q, distinguish internal splitting `E_(q-1)-E_0` from
   exterior separation `E_q-E_(q-1)`. A closing first level spacing need not
   mean a gapless bulk. Exact finite-size degeneracy is unnecessary; torus
   multiplicity requires the appropriate boundaries and sectors. Different
   aspect ratios of the same topology need not have different topological GSD.
   Start from affordable small instances or qualified retained evidence, then
   use each result to choose the next informative size or geometry. Track
   filling, spectral domain, commensurability, aspect ratio and shortest
   periodic length: fixed-width growth alone is not a two-dimensional limit.
   Compare trends even when the data do not justify a scaling fit; declare
   the physical assumptions of any fit rather than impose a universal form.
3. Test the physical origin of a candidate multiplet before calling it
   topological. Use full projected local operators `P O P`, not just diagonal
   expectations, and relevant order/correlation evidence. Equal diagonal
   values can hide locally distinguishable states; q=1 scalar projections
   supply no such test. Resolve conventional-order contributions without
   excluding possible coexistence with intrinsic order.
4. For a promising candidate, assess applicable TEE/quantum-dimension, S and
   relative-T measurements and choose those that address the remaining
   physical questions. MES constructs useful bases; it is not a topological
   invariant or a phase gate. Neither TEE nor MES must precede S/T. Retain
   region, sector, action, basis and finite-size qualifications; an ordinary
   entropy or entropy minimum alone is not topological evidence.

For a candidate supported by the earlier screening, plan the extraction of each
applicable comparison quantity: topology-conditioned ground multiplicity,
TEE/entropy-derived total dimension, individual dimensions, S and relative
T/topological spins. Assess concrete region/cut or physical-action routes and
perform useful feasible measurements; finding one successful quantity does not
complete the others. In particular, S-derived dimensions do not replace an
independent entanglement measurement. Lack of an asymptotic region or size
sequence does not by itself justify skipping a useful finite measurement, but
retain its limited interpretation. If a quantity cannot usefully be extracted,
identify the actual missing state, geometry, scale separation or physical
operation, and consider whether a justified change can resolve it. An
untried route is not evidence that the quantity is unavailable. Do not invent
a result or grow the calculation indefinitely to fill a list; scientific
premises and the information the next calculation can provide govern the work.

After each result, distinguish support for deeper extraction, credible contrary
evidence at the stated scope, and insufficient evidence. Contrary evidence may
justify stopping this candidate without a compulsory TEE/MES/S/T calculation.
For unresolved premises, compare the information and complete cost of useful
follow-ups before selecting one or stopping with an unresolved assessment.
A next calculation can materially reduce uncertainty without establishing a
thermodynamic phase by itself. A list of future questions or a finite-size
caveat does not establish that further work lacks value. Do not equate a small
system's absent multiplet with absence of intrinsic order. Useful finite
measurements may resolve an earlier uncertainty, while unreliable selected
states or a missing physical operation prevent the corresponding
interpretation. Keep numerical accuracy, conditional finite interpretation
and a bulk-phase claim separate.

ED and DMRG share these questions, not an identical execution sequence. A
single DMRG state does not establish complete GSD; qualified cylinder entropy
can be useful without first obtaining every ground sector. Edge excitations
on open geometries do not alone establish a gapless bulk.

Use the same research loop for every supported model: identify an uncertainty
that matters to the physical conclusion, check which applicable observations
could distinguish the explanations, choose justified work, inspect its result,
then revise the question or freeze a scoped analysis.
Choose and explain accuracy goals from the physical distinction and the
sensitivity of its extraction. State precision and final-data resolution need
not coincide. Compare complete added costs at the needed precision, including
missing states, sectors or sizes.
Start with the supplied numerical defaults. Change a relevant solver or
measurement setting when the results identify a reason, and explain that reason
in the existing request. Solver accuracy, optimizer stopping, projection
resolution and empirical observable agreement answer different questions;
parameters named `tolerance` are not interchangeable between tools. Diagnose
whether the limitation comes from the source state, the measurement calculation
or finite-size physics before choosing a refinement. Native adaptive solver
rules remain part of the selected algorithm.
Preserve raw values and source diagnostics when assessing a finite result.
An unresolved numerical resolution estimate does not demonstrate a physical
failure, and agreement within a chosen physical discrepancy does not establish
computational accuracy. A changed tolerance alone cannot repair inconsistent
evidence. Use the physical distinction and observed refinement to judge when
further work is informative, rather than seeking a passing label.
Retained spectroscopy, direct physical actions, fixed-region entropies,
within-span MES optimization and new path/geometry solves are work choices,
not compulsory stages. Reuse states and measurements at their supported scope
before extending size or ending with unresolved questions. A justified direct
modular action may be cheaper than TEE; existing MES/path frames can make their
further analysis inexpensive. Complementary noncontractible MES cuts do not
require a square torus or a rotation symmetry. Check the actual retained-state
cut/action prerequisites before treating missing rotational symmetry as a
reason to grow size or stop S extraction; this does not invent a T operation.
An unavailable prerequisite remains an open question, not a model refutation.
Use existing `reason` and analysis fields to explain the choice and what the
result changes; no model-name recipe, fixed cost score or target disclosure is
required. Detailed maintained rationale is in the
[screening order](../../../docs/design/first-round-numerical-protocol.md#observable-inputs-and-spectral-scope)
and [measurement costs](../../../docs/design/first-round-numerical-protocol.md#cost-of-topological-measurements);
these repository links are not registered numerical resources.
`create_experiment` freezes the shape, boundaries,
declared parameter values, method and rationale for one experiment. Omitted
instance values retain the supplied values. Definitions and local operators
cannot change here. Choose candidate multiplicities from the physical problem
and measured spectra; test competing q and explanations when unresolved.
A hypothesis does not establish coverage, a ground manifold or an exterior gap. Report supported finite findings and useful next questions;
neither blanket uncertainty nor premature phase identification substitutes for
assessing the available evidence.

For an ordinary size/geometry scan, pass `instances: [{shape, periodic}, ...]`
to `create_experiment`, with shared parameters, method and low-energy options. It returns
ordinary experiment identifiers for independent execution; no per-size algorithm or
rationale is required. A shared reason can state the physical question.
Additional instances and measurements remain available after inspecting results.

For ED, `method` is `auto`, `dense`, `sparse` or `matrix_free`. A `low_energy` object selects the
initial/max counts, solver and memory options for this experiment; otherwise
the policy defaults apply. Iterative execution requires explicit low-energy
allocations. After any complete small pilot, `auto` chooses CSR when its
assembly and native workspace upper estimates fit; otherwise it retains tensor
action. Explicit `sparse` and `matrix_free` select the full-space representation.
Both use the same adaptive algorithm and physical ordering. Inspect the actual
representation and full costs in the result. The complete dense reference checks exact Hermiticity, residuals
and the full eigenbasis. The low-energy consumer retains returned pairs,
independent starts, expanded-block and spectral-count evidence. All physical
floating work uses float64/complex128 and the Hermitian solver appropriate to
H. A partial frame never becomes complete by relabelling it.

`method: "dmrg"` selects finite native two-site DMRG. Supply `mps_options`
with explicit `trunc_params.chi_max` and `max_sweeps`; supported native
tolerances, mixer, local diagonalization and Lanczos settings appear in the
tool schema. An optional `seed` selects a product start. Additive/parity sectors
use the same physical charge definitions as ED; translation-sector MPS is not
supported. Its requirements use tensor/workspace estimates, independently of
ED's full-vector `max_dimension` scope. `auto` continues to select ED.

DMRG returns one variational MPS, its energy, native sweep/truncation/canonical
diagnostics and chain-prefix entropies. Native stability is distinct from state
or observable accuracy. In the qualified TeNPy backend, live `S`/`max_S` are
statistics of its approximate bond-entropy diagnostics; `Delta_S` is the change
of their mean per sweep, not the change of a selected physical region's entropy.
`max_S_err` tests absolute `abs(Delta_S)`; `max_E_err` tests
`abs(Delta_E / max(E, 1.0))`, using the native energy convention. These are
stopping criteria, not promised errors of the state or measured observables.
Judge further effort by the uncertainty in the intended measurement: drifting
fixed-bond sweeps, finite-bond error, inaccurate local solves and independent
low-energy basins call for different checks. Close energies alone do not settle
state or observable agreement. Compare an informative retained-state refinement
or smaller matched ED control with the cost of a larger solve; neither variance
nor one native flag is a universal stopping gate.
First-sweep energy change is undefined. The binary HDF5
state remains bound in the original run and history, outside the text catalogue.
`dmrg_krylov_warning` exposes a native warning about the reconstructed local
solver vector's norm before renormalization. Its values remain in
`diagnostics.krylov_reconstruction_norms`; they are distinct from final MPS
canonical precision and zero discarded weight.
In the qualified TeNPy Lanczos backend, `lanczos_params.E_tol` compares the
previous minus current lowest Ritz energy with a threshold in energy units;
`P_tol` bounds the squared Ritz-residual/local-gap estimate. Neither is a requested
number of accurate digits. A scalar MPO shift can affect floating-point
resolution but does not turn `E_tol` into a relative tolerance. Distinguish
these local criteria from sweep convergence and measured state/observable
accuracy; simultaneous changes of local tolerances and sweep effort do not
isolate the cause of an improvement.
`N_cache` defaults to `N_max`. Reducing it can require replay of evicted
Krylov vectors and also limits local reorthogonalization to retained vectors.
For refinement, `create_experiment.initial_experiment_id` selects a current or supplied historical
MPS of the identical physical Hamiltonian, geometry and sector; choose explicit
new native settings. It copies the completed state and preserves the original.
It does not resume a partial sweep or continue an environment cache. Use a
fresh `seed` in a separate experiment when an independent product start is informative.

`create_experiment.orthogonal_experiment_ids` optionally supplies current or historical MPS of the
identical physical model and native sector as explicit orthogonality references.
These are frozen job inputs, separately from an optional `initial_experiment_id`.
The native engine projects against them; a recorded scalar energy shift keeps
excluded zero modes above the allowed spectrum for dense and Lanczos local
solves. Reported physical energies and progress undo that shift. Raw native
sweep statistics retain their documented shifted convention. Costs include all
references and overlap environments. Final normalized overlaps are diagnostics,
not proof of an eigenvalue index or complete low-energy manifold: inaccurate
references can bias an otherwise well-converged constrained result.

For MPS, `measure` accepts ordinary `products`, `entanglement` (all chain
prefixes or explicit physical `regions`), and `mps_comparison` with
`other_experiment_id`, `energy_tolerance` and `observable_tolerance`. A comparison may
also select `products`. Omit ED `qs`. Selecting ordered `candidate_experiment_ids` for
`products` measures all transition matrix elements, the actual candidate Gram
metric and scalar deviations within a resolved span. `connected_split` then
measures the complete physical product and its factors; intermediate
subspace projections are not inserted. Dependent candidates retain raw
matrices without an invented full-rank ensemble. Omit `experiment_id` for that route;
all candidates must share a physical model and native sector.

Separate finite MPS routes also support `tee` with three disjoint physical
regions and a KP/LW `construction`; `mes` with one region, `mes_options` and
explicit `candidate_experiment_ids`; and conditional `modular_s`/`mapping_class` using
retained MES bases or an explicitly justified physical circuit. A torus-cut
`boundary_cycle` is needed for later MES interferometry. The current gate
route requires contiguous, parity-even, native-charge-preserving unitaries;
general adiabatic MPS transport is unavailable. Region rearrangement and
candidate sums can increase bonds; memory estimates include this added work.
For a declared native charge sector, estimates use its complete physical
Schmidt dimensions through each rearrangement; a full-space rank forecast is
unnecessarily pessimistic for, for example, a low fixed particle number.
These tools retain finite-state, candidate-span, geometry and operation
limitations. Their availability does not establish complete ground-space
coverage, observable convergence or a physical modular interpretation.

For a small-system ED/DMRG comparison, use `kind: "ed_overlap"` with an MPS
`experiment_id`, an ED `other_experiment_id`, and explicit ED prefix counts `qs`. It returns
normalized overlaps, distance to each selected span, projected weight and
reference rank/Gram diagnostics. Both states use the identical physical
Hamiltonian and geometry; original ED sector/coverage evidence remains bound.
Membership in a selected span does not identify that span as the physical
ground manifold. The comparison contracts the original ED physical coordinates
and retains the weight outside them without expanding the full physical ket.
Its estimate includes native tensors, coordinate-prefix batches and ED/SVD
workspace; a small ED sector therefore remains useful for an MPS benchmark.

`compare_sizes` and `compare_sectors` retain their ED spectral meaning.
Before relying on larger DMRG calculations, use a matched affordable ED/DMRG
instance or compatible qualified calibration to check energies, the relevant
state/span and selected observables. Reuse that calibration at its scope;
each new size does not need another solver benchmark. Let observed bond and
observable convergence inform the next MPS request and its cost. One larger
DMRG state does not independently establish a phase or replace size trends.

`analyze_correlations` is lightweight postprocessing of one saved `products`
measurement; execute it directly without a separate resource allocation or
admission step. Select onsite `operators` (one `{factor_index, operator}` per
site), `state: {state_index: 1}`
for a pure column/candidate or `{q: 2}` for an actually measured ED prefix or
resolved complete MPS span. Supply `momenta` as reciprocal-lattice fractions
and `reason`. Optional `memory_bytes` is a prior memory-requirement estimate;
omit it when no prior estimate is useful. It is not an execution limit.
The returned estimate includes decoded source records, outputs and spare
capacity for arranging concurrent tasks. A smaller prior estimate does not
change the requested science. It retains raw and connected matrices, mean-field
contributions and finite structure factors normalized by the selected site
count. Missing first moments or pairs, including onsite squares, remain missing.
To measure a complete selected support economically, `measure(kind="products")`
accepts `correlation_operators` instead of a manually enumerated `products`
list; the saved request contains every literal single and pair word.
Analysis currently supports parity-even Hermitian onsite channels. Optional
`second_moment: {peak: [...], axes: [...], channel: "connected", assumptions: "..."}`
(or `channel: "raw"`) estimates finite directional second moments from the peak
and both neighboring momenta. It requires repeated channel support and a valid
periodic momentum grid. Zero/constrained modes, nonpositive ratios, masked
supports or open axes leave the length unresolved. A computed conditional
length does not establish exponential decay, transverse/bond convergence,
absence of competing order or the scale hierarchy required for TEE.
Prioritize cross-size gap, internal-splitting and candidate-manifold analysis
over correlation-length estimation. Use the latter only for a specific useful
diagnostic question; it is not a default measurement or a prerequisite for
spectral scaling or TEE region/size assessment.

`compare_measurements` reuses saved ED/MPS region entropies or finite TEE
subtractions, including text-only history, without loading or recomputing states.
Select `quantity: "entropy_nats"` (von Neumann), `"renyi2_nats"` (Renyi-2),
or `"gamma_estimate_nats"` and `samples` with
each `measurement` reference and one-based `state_index`; entropy samples also
need a zero-based `region_index` (a prefix index for default MPS cuts).
`comparison: "refinement"` holds geometry, sector and regions fixed;
an accounted complete sector partition has the same physical domain as its
unsplit space, with original coverage and precision kept separately.
`"region"` holds the actual measured state fixed; `"size"` preserves separate
boundary families and requires `sector_sequence` for restricted states.
State the physical region/state `correspondence`. Optional `tolerance` reports
empirical agreement over all selected values, not an error bound or convergence
certificate. Different bases or sectors can give different pure-state entropies.
Parity-unresolved solver columns and MPS are still pure states. Their retained
Schmidt diagnostics remain separate from physical fermionic entropy; a missing
physical value is not a zero entropy or a negative phase result. This parity
restriction does not extend automatically to ordinary N, Sz or momentum labels.
Geometry grouping does not establish fixed filling, adequate widths or
correlation-length separation; finite TEE agreement is not thermodynamic gamma.
Missing historical Renyi-2 values remain unknown. Assess state and entropy
accuracy from the retained solve diagnostics and actual refinement comparisons.

For a justified entropy area-law question, optional `area_law` on a region or
size comparison of `entropy_nats` or `renyi2_nats` accepts `boundary_lengths`
in sample order and `assumptions` explaining the physical length, cuts, sectors
and regime.
Use one boundary family and distinct lengths. It fits `S(l)=alpha*l+constant`,
reports residuals, conditioning and range sensitivity
under `drop_smallest` (default `[0,1]`). Two points determine a line but give no
residual test of the model; missing values and insufficient ranges stay visible. This empirical intercept
is not automatically gamma: account for the entropy definition, cut/sector
conventions and finite-size corrections. Fit quality does not establish the
physical premises or replace state/observable refinement. Choose whether this
analysis is informative; it is not a mandatory measurement or scaling law.

For complete complex comparisons of a physical action in two retained MES
frames, use `compare_measurements` with `quantity: "action_matrix"`,
`comparison: "refinement"`, and exactly two `samples: [{measurement}, ...]`
(reference first). Both measurements must use the same physical Hamiltonian,
geometry, cut, oriented cycle and ket action. Supply `overlaps` with saved
`ed_overlap` or `mps_comparison` measurements covering the original frame
columns; candidate Gram matrices supply overlaps already measured within a
frame. A plain `mapping_class` measurement without MES/state selection can
also supply its retained source Gram in those original coordinates.
Missing overlaps are not assumed zero. This postprocessing loads no
states and requests no solve. It derives a column permutation and individual
phases from actual physical overlaps, then compares the original complex
matrices and Gram metrics. No target matrix, arbitrary basis mixing or
orthogonalization is used. Read the matching ambiguity, ray distances and
original leakage/status alongside the optional empirical `tolerance` result.
Agreement does not resolve ground selection, spectral coverage, physical
modular applicability, vacuum labels or common framing phases.

For final refinement of two saved `U*S^-1` decompositions, the same entry
accepts `quantity: "modular_s"` for complete complex S-entry differences or
`quantity: "relative_twists"` for phase ratios. Twist tolerance is complex-plane
chord distance between unit phases; wrapped angular differences are reported
separately. Every original vacuum branch is compared using the physical ray
correspondence. Inspect the full-action and source diagnostics as well: stable
ratios do not certify accurate states or modular applicability. This test neither
selects a vacuum nor changes a forward/inverse twist convention.

For two-/three-cut measurements, `quantity: "modular_s"` also supports
same-geometry `comparison: "refinement"`. It matches physical rays separately
for each unchanged region/cycle before comparing raw-overlap conventions.
Read each cut's matching ambiguity and ray distances. Two-cut results remain
overlaps with unresolved S identification. Across sizes, use `comparison:
"size"` and a caller-justified `basis_column_orders` for every later sample;
there is no physical overlap between different Hilbert spaces. See the
[cut-comparison contract](../../../docs/design/first-round-numerical-protocol.md#retained-cut-refinement).

For relative twists or saved generator S candidates across sizes, use
`quantity: "relative_twists"` or `"modular_s"` and `comparison: "size"` with the reference
sample first. It has only `measurement`; each later sample also supplies
`column_order`, mapping each reference column to an original column of that
sample. Justify this correspondence independently of agreement with a target
or the measured twists. The tool checks the Hamiltonian/couplings, boundary
family, MES cycle and action direction, but it cannot verify physical sector
identity. Restricted sources also need `sector_sequence` explaining charge or
filling and sector correspondence. Do not supply cross-size `overlaps`: these
states occupy different Hilbert spaces. All vacuum branches, source quality
and finite discrepancies remain; geometry grouping distinguishes fixed width
from growth in both directions. Agreement under the declared correspondence
does not certify convergence or bulk modular data. S comparison keeps every
complex entry in each saved `U*S^-1` vacuum gauge and applies the same declared
permutation to both indices; its tolerance is the maximum complex entry
difference. It performs no additional phase fitting or matrix repair. This
route does not align independently phased two-cut MES overlaps or select a
vacuum. Same-geometry state/observable refinement and physical applicability
remain separate checks.

When count evidence is absent, inspect the effective `count_max_sectors` and
the retained count attempts before choosing another solve. Zero disables the
check; an enabled but inapplicable or unresolved check is a different outcome.
A new experiment can change these check settings within the authorized study. Applicable
interval counts constrain spectral coverage; they do not choose physical GSD.

Estimate requirements for the complete finite calculation: H, geometry/size,
ED/DMRG settings and selected measurements/postprocessing. Use the maximum
simultaneously resident data and workspace across stages, plus headroom;
sequential solving and analysis peaks do not add. Include states or process
workspace that actually remain resident, and update the estimate as the work
changes. Use it to arrange heavy tasks through C; routine lightweight analysis
needs no separate quota. An estimate overrun alone does not justify stopping
or refusing work. See the
[resource contract](../../../docs/design/numerical-input.md#local-resource-planning).

Connected experiments report `execution_resource_estimate`, including the separate C
driver and supplied text context. Later measurements/analyses report
`resource_estimate.calculation`: the maximum of their stage and the known source
solve estimates, not their sum. Unknown historical estimates stay unknown.
Future observations that have not been selected are outside that cost scope.
The separate research agent is outside the C job. Live process RSS may inform a
later stage's resident baseline; released prior solve estimates are not added.

`create_experiment`, solver and measurement `memory_bytes` fields are prior estimates, not
limits. Measurement and correlation estimates may be omitted. Small priors do
not refuse contractions, shorten an adaptive spectral window or change the
model. Explicit method, state-count, dimension and solve-count scopes still
apply. ED/MPS overlap uses the declared `max_dimension` for its retained ED
coordinate count; ordinary MPS contractions do not. Keep a failed/unsupported representation
separate from a scientific conclusion or a lightweight correlation calculation.

For a convergence study, `create_experiment.quality_tolerance` can request a stricter
positive threshold than the study requirement. It applies to that experiment's
dense or iterative quality checks and survives ordinary C submission and
reconnection. The original study requirement remains unchanged; a looser
experiment threshold is refused. This changes convergence checks, never the
float64/complex128 arithmetic. Keep original forward-error/reference criteria
when comparing stricter reruns, and retain unresolved subspace precision.

An explicit `create_experiment.sector` selects exactly conserved diagonal charges in the
same physical factor order. Supply `charges: [{kind, local_values}, ...]` and
`label: [integer, ...]`; `kind` is an integer `sum` or a `product` of local
parities ±1. Each `local_values` lists one value for every local basis state
of every expanded factor. The compiler verifies conservation before restricting
H. State coordinates remain original physical product indices, including JW
signs. Dense ED may complete a small sector while partial ED uses the same
adaptive solver on larger sectors. Memory and dimension planning use the actual
selected block. All other sectors remain unsolved: a fixed-filling ground state
and its gap do not establish the unrestricted ground state or charge gap.
Optional `translation: {axes, momenta}` selects ordinary characters on periodic
axes, jointly with the diagonal charges; empty `charges`/`label` are permitted
for translation alone. Exact Hamiltonian and charge invariance is checked.
The archive separately records the solver dimension and restored physical
charge-support coordinates. Open axes and unproved magnetic translations are
not ordinary momentum generators.
Local/product/entropy/TEE/MES measurements consume these compressed coordinates
directly. Physical factor permutations also consume compressed coordinates,
retaining transformed indices and aligning frames before overlaps. General
local-unitary gate expansion on compressed coordinates remains unavailable;
do not project such a gate into the original sector and discard leakage.

`compare_sectors(experiment_ids, qs, memory_bytes, reason)` combines retained spectra of
one identical Hamiltonian using one common charge definition. It counts every
nonempty sector exactly and retains omitted, failed and incomplete sectors.
Complete checked spectra establish full finite index coverage. Qualified partial
prefixes can establish a smaller union prefix when every required nonempty
sector's retained exterior bounds exclude uncomputed lower levels. Inspect
`lowest_indices_checked_through_count`, `empirically_supported_through_count`
and omitted or unresolved sectors separately; sorted supplied levels alone do
not establish either claim. Requested
prefix gap and state-precision estimates remain separate, including degeneracy
across sectors. The operation loads no states, runs no solver and chooses no
ground-manifold dimension. Optional `charge_label` compares all momenta within
explicit fixed charges. Its result can be selected with `measure.sector_analysis`
for local/products, entropy, TEE, MES and physical-action measurements. The
measurement restores the selected columns from their original archives, without
superposing or averaging them. Explicit coefficient selection and MES are
separate basis operations; spectral comparisons alone do not require either.
No combined eigensolve or stronger coverage assertion is implied. Ordered
parameter paths/grids currently require individual retained frames.

Compatible complete dense spectra can inform the initial low-energy count,
including through bound history. Keep every pilot prefix and competing
cluster. This is an allocation heuristic, not proof of later multiplicity or
commensurability. The solver can expand within its frozen maximum. Inspect
failed starts and expansions even when earlier returned pairs passed checks.
An unresolved window, failed experiment or resource deferral does not prevent
a separately justified next experiment. The agent chooses that follow-up;
`guide` lists operations and attempts without choosing a research strategy.
`describe.experiment_budget` and `guide.experiment_budget` distinguish committed
solve slots from recorded preflight nonresults. A ready run or submitted job
commits one slot, including while it waits for resources; runtime failures
still count. An unavailable preflight consumes no solve slot. Reconnection,
resubmission and collection of the same job never consume another slot.

Use synchronous `run` only for bounded experiments. A tool timeout or cancelled
request does not acknowledge that computation stopped, and plugin disposal
terminates its worker. A worker ledger is not a solver checkpoint.

## Persistent execution through C

When `describe.persistent_experiments` is true, trusted preparation has connected
this research context to a local C pool. It has not selected any experiment.
Use `submit` with a known `experiment_id` and optional threads, memory, wall-time estimate
and review interval. The submitted instance, solver options, source and job
thread settings are immutable. Before dispatch, a `PREPARED` job may be
resubmitted with a corrected `memory_bytes` requirement, supported by inspected
cost evidence. This reuses the same frozen scientific request and records the
revision; it does not grant more physical capacity. After dispatch the
reservation is fixed. A subsequent experiment can make different choices.
Use the job's recorded thread allocation. C sets each compute process's thread
environment before numerical libraries load; changing the agent's environment
does not resize a prepared job. See the
[parallelism boundary](../../../docs/design/numerical-input.md#parallelism-and-lifecycle).
For a retained-state measurement with substantial workspace, use
`estimate_measurement` with the ordinary `measure` parameters, then pass that
same request as `submit.measurement`. ED measurements and native MPS
entanglement, TEE, MES, mapping actions and energy variance use their existing implementations.
Preflight reads saved dimensions/bonds and archive metadata without loading
the states. Variance planning also compiles the physical MPO, with compiler
progress; the potentially long double-MPO contraction runs in the detached job.
Collection adds the producer's unchanged measurement; it does not
solve again or consume a solve slot. Small postprocessing, including overlaps
of saved MES matrices and correlation analysis, stays direct.

Use `inspect`, `progress`, `control` and `collect` with a submitted `job` or solve `experiment_id` identifier;
`inspect` without one lists this context's jobs and numeric resource view.
No tool accepts paths, supplied code, arbitrary stages or another task's jobs.

A session can end pending. The trusted launcher can restore its checkpoint
with `--numerical-context` into a fresh run root under the same task. This
preserves unsubmitted experiments, completed attempts, measurements and size analyses;
read their original resources before selecting further work. Restoration
also exposes inherited request errors through `describe.prior_request_errors`;
they are historical failures, not additional errors in the current worker.
For a large JSON result, `read` accepts `json_path`, an explicit list of object
keys and array indices, such as `["quality"]` or `["costs", "operator"]`.
Inspect the energies, coverage, precision and cost fields relevant to the
question without paging through unrelated native iteration history. The
selected value retains the original resource binding and complete pagination;
raw whole-resource reads remain available for a deeper audit.
The C connection
alone restores submitted job identities, not the complete research context.
An unfinished C job also requires the same trusted connection. Inspect
or repeat `submit` for that same job to reconcile; never create a replacement
because the acknowledgement was lost. A deferred `PREPARED` request is not
queued. The existing harness retries it when resources were temporarily
unavailable; a restored session can also repeat `submit`. Do not spin on
submission. Keep the same task, experiment and C connection while waiting;
temporary occupation is not a reason by itself to shrink the physical study,
lower precision, change methods or reject a candidate. A pending checkpoint
retains this work for a later research turn. Collection preserves the complete
original output. Failed or
cancelled jobs remain operational nonresults and allow independent follow-ups.
`memory_requirements_need_review` is a pending estimate/capacity question, not
a terminal refusal. Inspect components and measured analogues, correct an
overestimate when justified, or retain the task for a suitable execution host.
An unchanged `waiting_for_resources` observation also needs this review: compare
the selected requirement, authorized capacity, competing reservations and host
headroom. A conservative estimate above observed headroom does not prove that
the calculation is physically infeasible. Do not lower an estimate merely to
fit; use the actual representation, workspace lifetimes and comparable completed
jobs, retaining spare capacity and the original scientific settings.

Collect every submitted job's result or operational nonresult before freezing
analysis. This is an evidence-completeness requirement, not an obligation to
wait indefinitely for a submitted calculation. If useful independent work is
exhausted and no credible release condition is known, decide whether to review
the requirement, seek a suitable allocation, or defer that unstarted attempt.
For explicit deferral, withdraw the unstarted attempt with
`control(action="stop", review_notes="...")`, then `collect` its
nonresult. Retain the missing scientific evidence in `limitations` and the
concrete continuation in `next_questions`. Completed states and observations
remain usable; a later study can select the deferred measurement from them.
Deferral neither refutes the candidate nor substitutes for a feasible necessary
calculation that an erroneous estimate is obstructing.

Review initialization promptly after submission: read allocation, driver/stage
movement and numerical output, not just process liveness. `progress` paginates
numerical events; use `next_offset` to investigate the relevant intervals,
including earlier stages when needed. The bounded `inspect` tail is a preview.
For a completed job, start with its retained quality, diagnostics and measurement
results; investigate iteration logs for a specific question or anomaly. Complete
log retention does not require reading every page into the agent context, and
draining logs is not a prerequisite for collection or scientific assessment.
Inspect residuals, expansions, counts,
method movement and resource use. Native candidate residual samples are not
full-frame convergence or coverage checks. Unparsed lines stay in operator
logs; missing diagnostics cannot imply successful initialization or convergence.
The existing run harness follows up when C reports a due review or an
uncollected terminal job. It polls operational state while the agent is idle;
it never records an assessment for you. Review waiting and running work on time
even without new output. Reassess elapsed waiting/computation time, requirements,
scientific value and useful independent work; submission order does not create
a scientific dependency. Preserve accuracy and the request's scientific
content while making those decisions. Record the evidence, decision and next interval.
Admission requests a new startup review even after a longer waiting interval;
use short intervals until numerical initialization is confirmed. A longer wait
should have an expected source of progress, such as a running job releasing its
allocation. Merely repeating an unchanged refusal and lengthening its review
interval is not a research decision. Useful independent work need not wait
for an unrelated job; a true prerequisite can justify waiting. Failed inference
is retried by the host while accepted computations continue. After recovery or
a trusted relaunch, inspect retained state before issuing new work.

`control` records `review`, requests `stop` at a whole-stage boundary, or
explicitly `cancel`s the job's owned processes. Finite DMRG also honors an
explicit stop after a completed native sweep iteration, performs native
cleanup and saves the current MPS. Initialization and the active iteration
finish first. Read `termination_reason` and the retained diagnostics: this
return does not establish convergence or ground-state accuracy. The existing
warm-start interface can refine it later; other methods retain whole-stage
stopping. C's boundary acknowledgement alone does not prove an early native
return, and cancellation still promises no saved MPS. Bind `observed_at` to the
observation and include inspected pages, observations, limitations and the
reason for the next decision in `review_notes`. Waiting jobs accept reviews too.
The same notes can explain an explicit stop or cancellation. Only `review`
schedules a next inspection. Choose `review_after_seconds` or retain
the prepared interval (default 300 seconds). Startup often needs closer review.
C records reminders and process samples. Restored collected jobs expose their
retained elapsed time, sampled peak and sampling limitations through `inspect`,
including after the original execution directory retires. These are empirical
cost evidence for comparable work, not an exact upper bound for another request.
The numerical agent or its existing harness owns follow-up timing and scientific
interpretation. There is no C LLM
service, solver resume, live parameter edit or reboot recovery. Missing review
or exceeding memory/time estimates never independently justifies cancellation.
An optional `wall_seconds` is a cost estimate and may be unknown. Small kernels
may use fewer threads than their grant; assess actual cost and numerical output.
Before treating a cost estimate as a reason to abandon an experiment, inspect
its method and whole-job components and any comparable measured costs. Sampled
RSS and partial progress are not full-path peak guarantees. Arrange execution within the
configured capacity and explicit restrictions, and retain an unresolved resource requirement
when no feasible next observation is available. Resource nonresults do not
refute a physical candidate.

## Observe retained states and compare sizes

Declare exactly one measurement source: `experiment_id` for a single ED/MPS run,
`sector_analysis` for an ED union, `candidate_experiment_ids` for an ordered MPS span,
or `mes_bases` for reuse of saved MES bases. MES references already bind the
source frame and state count; omit `experiment_id`, `candidate_experiment_ids` and `qs` when
using them. Coverage remains separate from the selected state's source precision.
One saved MES basis can supply products, entanglement or TEE in ED and MPS,
preserving its original normalized rays and finite nonorthogonality. These
measurements need no boundary-cycle claim; modular interpretation still does.

Read each run's summary, quality, costs and all relevant `prefixes.json` pages.
Distinguish pair convergence, subspace accuracy, lowest-index/multiplicity
coverage, finite splitting/exterior gap, asymptotic assumptions and phase.
A stable Ritz frame can still have unresolved coverage. Never borrow coverage
from a smaller full pilot. Keep all competing candidate dimensions visible.

Report requested k, returned m and selected q separately. Use the
[spectral terminology](../../../docs/design/first-round-numerical-protocol.md#spectral-failure-terminology):
window truncation, manifold-selection error, lowest-k spectrum error, partial
return/nonconvergence, state/subspace precision failure or unverified lowest-k
correctness. A correct request with k smaller than a ground manifold differs
from replacing a required ground state by an excited state at the same k.
Do not diagnose either from a generic unresolved coverage field, or describe
near-degenerate vector inaccuracy as evidence of a missing eigenvalue.

Use `measure` on a computed, retained create_experiment. Explicitly choose `qs`, `kind`
(`local`, `local_regions`, `products`, `entanglement`, `tee`, `mes`, `modular_s`,
`mapping_class`, `transport` or `chern`), `memory_bytes` and a numerical reason.
Local probes accept `factor_indices` and `pairs`; entanglement accepts physical
`regions` as sets, canonicalized in chain order while preserving the outer region
order (including A/B/C for TEE). Products require an explicit ordered list of local operator IDs and
physical factor indices. Repeated factors, odd-odd fermion correlators, string
and loop supports are allowed; the rightmost operand acts first. An optional
`connected_split` separates the word into A and B for the connected correlation.
The tool acts with AB in the full Hilbert space before projecting into the
retained frame. Never substitute the product of two projected matrices.
Distinguish pure-state connected correlations from those of the normalized
subspace projector P/q. Mixing can cancel opposite pure-state correlations or
add classical covariance of the individual one-point expectations. Retain both
before interpreting an apparent long-range signal as physical order.

`local_regions` tests the complete parity-even Hermitian algebra on explicitly
declared `regions`, using all transition density matrices between states. It
reports a Hermitian witness, its scalar deviation, and an upper estimate over
all norm-one local operators. Equal diagonal density matrices of individual
states can hide off-diagonal transitions; inspect the whole span. The induced
Hilbert-Schmidt norm is invariant under a unitary change of frame. A q=1 test
is vacuous. These are finite-frame observations; source subspace precision,
other supports and size scaling still need separate evidence.
Defaults cover the existing full local/pair or standard-cut set;
select narrower supports when the scientific question only needs those.
These tools reuse the original arrays without diagonalization. They observe
the requested numerical prefixes even when ground-manifold coverage is
unresolved, and retain the source's spectral/subspace error scope. Read the
returned resource; a computed observation does not certify its prefix as a
complete ground space. Pair/onsite probes use the qualified parity-even local operator basis;
q=1 scalar projection is vacuous. Ordinary EE/ES include fermionic grading;
an entanglement spectrum alone does not establish an edge CFT. Ordered products preserve complex and parity-changing
matrix elements, without making a parity-breaking expectation physically
applicable. A string or loop expectation alone is not phase identification.

For specified physical states within one retained prefix, supply
`state_coefficients: {real, imaginary}` with orthonormal columns and one `qs`.
This preserves coherence and source uncertainty. General combinations are not
automatically eigenstates. Resolve fermionic total parity before interpreting
pure-state entropy; a parity-mixed diagnostic is not a physical measurement.

`tee` takes three disjoint `regions` and `construction` (`kitaev_preskill` or
`levin_wen`). It computes finite entropy combinations. The KP disk and LW thick
annulus require an independently justified geometry, nonempty exterior and
regions large relative to the correlation length. Inspect shape and size
dependence; the tool leaves thermodynamic gamma unset.
Even a positive finite KP combination can occur in a short-range entangled
state. It is not by itself evidence of topological order. Torus MES entropy
differences also do not replace a disk or annulus TEE construction.

`mes` takes one region and explicit `mes_options` (`starts`, `seed`, optionally
`tolerance` and `max_iterations`). It searches Renyi-2 minima in one chosen
span and retains every attempt, isolated minimum and assembled candidate basis.
Inspect stationarity, curvature, repeat discovery and ambiguity, then change
search effort or cut when justified. A flat minimum manifold is unresolved;
one candidate basis does not prove exhaustive search or complete ground coverage.
Distinct isolated minima can have finite overlap. Inspect the retained Gram
matrix and singular values; do not orthogonalize the minima to make them pass.
Shallow minima also require direction precision: inspect `direction_error_estimate`
and each basis's independence margin. If stationarity limits a resolved curved
minimum, a tighter `mes_options.tolerance` on the same retained span and cut can
help. A direct/cached purity discrepancy instead concerns measurement
calculation, and a flat direction need not have an isolated minimum. Additional
independent starts address missing basins; keep earlier attempts when changing
search settings.
For an individual minimum's other measurements, select its single normalized
coefficient column. More minima than the span dimension retain multiple possible
bases, which require further physical and search evidence.
On a torus, retain the oriented primitive `boundary_cycle` for that physical cut.

`modular_s` consumes two or three retained `mes_bases`, each identified by
`measurement`, `basis_index` and complete `column_order`. They must refer to
the same physical source prefix and span. Current and bound historical MES
records are reusable. The first two cycles have oriented intersection +1. Two cuts
retain the raw and phase-fixed finite overlap, label/anchor ambiguity and unset
S; this is already useful conditional information. The three-cut route also
requires the third cycle to be their sum and each first column to be an Abelian
MES. It can return a conditional S estimate without identifying a vacuum.
Both routes retain their assumptions and measurement dependencies. A third cut
is not a prerequisite for every finite modular observation. Different branches require
separate analysis, not silently choosing the preferred matrix.
Measurements from earlier studies use their registered
`history/sNNNN/measurements/mNNNN.json` resource. The original physical frame,
prefix, basis choice and bytes remain bound; new ED or MES optimization is not
required merely to derive another observation from those same results.
Saved MPS coefficient and Gram matrices suffice for this overlap analysis,
including text-only history. Physical-action projection still needs the states.
For `modular_s`, `overlap_tolerance` (default `1e-7`) describes the finite
MES Gram-defect diagnostic. Source normalization/rank, phase anchors and
overlap solves retain their numerical defaults independently. Changing this
diagnostic changes neither the physical matrices nor their input validity;
it is not a physical error bound or a criterion for topological order.
Finite MES overlap produces a labelled finite estimate, with the original Gram
matrices, overlap conditioning and modular consistency errors. A poorly
conditioned overlap inversion is unresolved. Size/cut stability remains necessary
before interpreting that estimate as modular data.

`mapping_class` projects an explicitly supplied physical `action`: an ordered
list of factor permutations or parity-even unitary matrices on selected factors.
Steps act on ket columns in their listed order. In `factor_permutation`,
destination factor `i` receives source factor `order[i]`. Invert a geometric
old-to-new site map before supplying this array; otherwise it applies the
inverse permutation. The projected matrix is `V† A V`. Read the returned
`action_convention` and relate that actual action to the oriented cycles;
historical results without the field retain their original implementation and
convention evidence. Endpoint actions in `transport` use the same convention.
Declare `mapping_class` (including an explicit composite word when appropriate),
the integer `cycle_action` and `framing`.
One optional retained `mes_bases` selection reports the action in that MES
frame, including its finite Gram defect. This works for any supplied physical
action; it does not require a generator-decomposition hypothesis.
Gate matrices and physical states use the same graded factor order. Explicit
gate supports use increasing `factor_indices`; native MPS gates also require
contiguous supports. Reordering gate indices requires changing the matrix's
tensor coordinates as well; this is different from specifying a region set. Full
product-space frames support parity-even local
unitaries and permutations; compressed frames currently support permutations.
Inspect the MES Gram defect, actual leakage outside its span and raw overlap unitarity
separately. An SVD defines the span for the leakage diagnostic only; it does not
orthogonalize the reported minima or repair their raw matrix. A label does not prove
that the circuit realizes that mapping class. Phases are preserved; ordinary
overlaps and S alone do not determine T.
For an action physically justified as U*S^-1, `generator_product: 'U*S^-1'`
with exactly one retained `mes_bases` selection evaluates V† A V in that same
MES frame. It retains every possible vacuum-anchor decomposition and the
diagonal-U/positive-vacuum-row assumptions. Relative twist candidates leave the
common phase, framing, anyon labels and physical vacuum unresolved; top-level
S/T stay unset. Failed finite-frame checks remain diagnostic decompositions.
For a physically justified direct S action, `generator_product: 'S'` instead
fixes the same MES phases and one common action phase from each possible
positive vacuum row. It retains complete complex S and conditional dimension
candidates, with all original defects and vacuum choices. It supplies no
relative T or spins. These interpretations and raw actions share the existing
measurement, refinement, cross-size and separate target-comparison routes.
Establish the action direction explicitly: an overlap with the transformed
frame on the bra side uses the inverse ket action. Do not silently replace a
rotation by its inverse to match an expected matrix.

`transport` consumes ordered `path_experiment_ids`, starting with `experiment_id`, and one common
`qs` prefix. Each experiment must already have a computed frame in the same physical
factor basis, geometry and selected sector. Vary declared physical parameters
through ordinary experiments. Repeat the initial experiment to close an identity loop; a
distinct endpoint requires an explicit physical `action` identifying its frame
with the initial coordinates. Compressed coordinates support identity closure
and physical-permutation endpoint actions, with all transformed support retained.
Optional `state_coefficients` supplies a complete unitary change of the initial
frame, for example a qualified orthonormal MES basis in that same span. It
cannot truncate the span or orthogonalize nonorthogonal minima. Intermediate
frames remain in their original gauges; the holonomy transforms covariantly.
The optional `tolerance` (default 1e-7) selects the link/closure and sampled
state-precision assessment; it does not loosen the unitary-gate checks.
Inspect every link's singular values, endpoint leakage, each sample's retained
gap/coverage and residual-based state-precision estimate. No polar completion
fills a singular overlap or hides endpoint leakage. A computed discrete holonomy
does not establish a gap between samples: compare independently refined paths,
then investigate the physical size/geometry limit and any nonuniversal phase.
An optional S/T interpretation requires `mapping_class`, `cycle_action` and
`framing` together on a two-dimensional torus. These declarations neither
prove endpoint Hamiltonian intertwining nor identify a mapping class.
No benchmark construction or answer is supplied.

`chern` consumes rectangular `grid_experiment_ids`, two ordered `grid_parameters`, their
positive exact-expression `periods`, and one common `qs` prefix. Coordinates
increase within one period, with `experiment_id` at the first point. The grid varies only
those parameters within one physical family, basis and sector. Sampled periodic
seams require exact identity of H under a parameter period; no repeated endpoint
ED is needed. The result retains determinant-link conditioning, plaquette
phases, discrete integrality and sampled gap/subspace support. Grid convergence,
continuum Chern number, Hall conductance and chiral central charge are separate;
the tool does not infer them from its discrete integer.

Use `compare_sizes` with explicit distinct-instance `experiment_ids`, optionally `qs` and
`finite_size` assumptions. It requires the same definitions and parameters and
keeps different boundary conditions in separate families. Include requested but
unavailable sizes to expose missing coverage. A fit selects one boundary family.
Without `qs`, every returned prefix enters the comparison. Without declared
length coordinates, models, ranges and remainder bounds, no scaling fit is
performed. The result is conditional on those assumptions and the actual
spectral errors. Neither a fit nor finite gaps establish a bulk phase. `guide`
and `analyze` do not repeatedly refit a stored assessment.
Use `experiment_ids` for individual spectra and an ordered `sector_analyses`
list for retained unions, including through `history/sNNNN/`. Both lists can
contribute distinct sizes to the same comparison: a smaller full-charge ED
and a larger momentum union need no artificial wrappers or member anchors.
Each source retains its physical instance and original spectral coverage;
omitted momentum sectors do not become complete through this composition.

For a restricted-sector fit, also declare `sector_sequence`: explain how its
charges and labels vary with size (for example fixed filling or fixed particle
number). Inspect every stored selection. Those are different limits; no sector
label alone establishes global ground-state ordering. Compare restricted and
unrestricted spectra separately when fitting.

Follow internal splitting and the gap above every relevant candidate manifold
separately. `manifold_changes` reports finite differences with their numerical
uncertainty; overlap is not a plateau and decrease is not a gapless limit.
`finite_size.quantity` selects `exterior_gap` (default) or `internal_splitting`;
use a justified model for that quantity, not one shared by assumption with the
other scale. Exponential tunneling need not follow an inverse-power ansatz.

For two-dimensional questions compare growth in both physical directions with
fixed-width and other aspect-ratio sequences. Inspect the physical metric,
shortest periodic cycle, parity and commensurability. A positive fixed-width
limit is not a two-dimensional bulk gap. On cylinders, distinguish boundary
excitations and boundary-dependent degeneracy from bulk evidence. Keep
competing q, locally distinguishable symmetry-breaking states and insufficient
width visible; neither one spectrum nor a gap ratio determines physical GSD.

## Freeze the analysis

Use `analyze` to record observations, limitations and next questions. It binds
all attempted runs, separately requested measurements and size analyses,
including failures, and closes mutation in this context. Complete supplied
history also supports a new interpretation without another run or measurement;
retain its original evidence and make the absence of new observations clear.
An input without any study evidence cannot freeze an analysis. Later experiments
need a fresh context with the complete original history and explicit research
inputs. Distinguish hypothesis-conditioned interpretations from numerical
facts. Frozen evidence goes to a separate comparison that retains the original
target and exploratory alternatives. The analysis
changes no numerical quality or coverage and admits no phase or database record.
This authority boundary does not prohibit a positive scientific conclusion.
State when the evidence supports gapped intrinsic topological order or a
particular low-energy TQFT, with the physical parameter regime, geometries,
precision and remaining alternatives. Distinguish that interpretation from
automatic certification or database admission. A thermodynamic proof, complete
microscopic F/R reconstruction or new categorical sewing construction is not
a prerequisite for a supported finite-size interpretation. Conversely, ground
multiplicity and a finite gap alone do not exclude conventional order.
Assess evidence for intrinsic topological order separately from identification
of its specific TQFT. Supported intrinsic order with the type unresolved is a
valid numerical conclusion: deliver the measured data, uncertainty and physical
assumptions without requiring a category name or catalogue match. Do not extend
the numerical study solely to complete a category classification or construct
exact F/R data; hand those mathematical questions to the existing comparison
and theory follow-up. Finding no match in an incomplete catalogue establishes
neither absence of intrinsic order nor a new TQFT. An unresolved type does not excuse
omitting useful applicable measurements or weakening their scientific checks.
Explain the screening decision and its evidence. When the candidate warrants
topological extraction, give a quantity-by-quantity account of ground
multiplicity, TEE/entropy-derived total dimension, individual dimensions, S and
relative T: the actual measurement and its supported scope; an attempted but
unresolved extraction; a specifically justified inapplicable route; or an
unperformed measurement that remains open. For any omitted applicable quantity,
explain the concrete route considered and why further work would not currently
resolve a useful physical question. Do not silently skip useful available
measurements, use a generic finite-size caveat in place of assessing them, or
count dimensions inferred from S as independent TEE. If earlier screening
justifies stopping, state that shared reason without performing an unnecessary
topological measurement bundle. This uses the existing analysis fields and
does not assign an automatic phase verdict.

When physical evidence identifies a vacuum convention for an extracted modular
measurement, supply `modular_interpretations` to `analyze`: each entry names
`measurement`, its zero-based `vacuum_column`, and a `reason` explaining the
physical basis, action and vacuum identification. The tool delivers that
measurement's complex S, available relative twists and S-derived dimensions
in the frozen analysis. It neither refits the matrix nor upgrades its original
quality. Historical measurement IDs are accepted without reloading states.
Leave an unresolved vacuum unselected and explain the remaining alternatives;
do not choose by resemblance to an expected category. A direct S or three-cut
S measurement supplies no relative T. Raw candidate records keep all branches
and their diagnostics even when the analysis supports a particular branch.
