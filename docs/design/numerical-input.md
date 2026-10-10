# Physical input for numerical consumers

`autotqft.lattice.numerical_input.prepare_numerical_input(document)`
prepares one consumer view of an existing `lattice-model@v2` definition. It
serves the [agent information boundary](realization-protocol.md#agent-roles-and-information-boundaries)
without adding fields to the physical contract or implementing a numerical
method. Its implementation depends only on the public lattice interpreter.

## Input and output

The trusted handoff side supplies the original physical model. The function
validates it, returns a separate v2 document and validates that document.
This return value and views generated from it form the physical numerical
input. A `prepare_proposal` envelope is not a physical model and must not be
passed through as one. General methods and research questions may enter through
the separate research packet below; preset target answers may not.

The transformation removes the optional model `id` and `source_map`. It
replaces user-defined identifiers and all their references with neutral,
scoped names, preserving declaration order:

| Definition | Transported binding |
| --- | --- |
| Lattice basis factors and local spaces | `b0`, `b1`, ... and `h0`, `h1`, ... |
| Local operators and occupation components | `o0`, ... and `c0`, ... within each local space |
| Finite local basis labels | Integer labels in the original ordered basis |
| Parameters, domains and fields | `p0`, ..., `d0`, ... and `f0`, ... |
| Domain member slots, entries and record values | `s0`, ..., `r0`, ... and `v0`, ... within each domain |
| Term IDs and occupation-state binders | `t0`, ... and the locally bound `q0` |

These names have no model-specific interpretation. Matrices, occupation
actions, coordinates, explicit reference order, parity, boundary maps,
ordered operator products, adjoints, parameters, fields, conditions and
retained/omitted coupling occurrences retain their mechanical meaning.
Pattern, occurrence and factor field keys are transported according to their
declared key type. No translation symmetry, short-range restriction, boson
cutoff, eigensolver, observable or expected degeneracy is introduced.

Reference-unit labels become `E0` and `a0` aliases for the original energy
and length units. Coefficients and distances are not rescaled. The source
record is necessary to recover the original unit labels for comparisons or
experimental interpretation. Exact JSON decimals are written as rational
expressions, avoiding conversion through binary floating point.

## Physical research conditions

The lattice model defines H and its physical coordinates. The lattice proposer
also states which physical problem it asks numerical research to study. This
scope is distinct from an optional symmetry reduction chosen for efficiency.
A product MPS's total charge is not evidence that its sector contains the
unrestricted ground state. A chemical-potential term belongs to H; it does not
impose fixed particle number.

The current finite, diagonal-charge profile is a small ordinary JSON object:

```json
{
  "charges": [
    {
      "sum": {"F": "n"},
      "value": {"multiply": [{"rational": [1, 3]}, {"extent": 0}, {"extent": 1}]}
    }
  ]
}
```

`F` references an existing local space and `n` one of its existing operators.
The sum includes every factor assigned that space; other spaces contribute
zero. Several local spaces may contribute to one sum. Several entries specify
simultaneous physical charges, such as N_up and N_down. Defining separate
local spaces permits separately selected layer/species charges; this profile
does not infer a support selector or a non-diagonal charge basis.

`value` uses the same closed scalar expressions as H, including parameters and
instance extents. The example fixes N to one third of the number of rectangular
unit cells, **not** one third of the site count. A constant fixes N itself.
Parameter and extent references are reevaluated for each finite instance; do
not round a nonintegral filling into a different physical problem. Existing
model `conditions`, boundary definitions and couplings retain their existing
meanings. They are not copied into a second constraint language. Exploratory
changes of physical parameters are explicitly different points, not implicit
permission inferred from a solver option.

An optional integer `modulus` greater than one specifies equality modulo that
integer. It applies to a sum of integer local charges; for example occupation
number modulo two selects fermion parity. The default/`modulus=1` is additive
U(1). `{"charges": []}` explicitly supplies no physical charge restriction;
it is different from fixing a charge to zero. Missing conditions in older
inputs do not certify either scope and must not be guessed from an unused
model parameter named N or from a prepared state.

`lattice.physical_conditions.resolve_charges(interpreted_model, conditions)`
resolves named local operators and returns plain `charges`, `target` and
`moduli` arguments, or `None` for the unrestricted case. Exact rational diagonal
charges such as Sz are converted to integer native units using their local
common denominator; a target is never rounded. Only local definitions are
read. No Hilbert-space enumeration, Hamiltonian matrix or commutator is built
by this resolver. Current support is finite local spaces and rational diagonal
charges; another representation is an explicit extension, not a guessed
projection of the supplied model.
Input validation and the short description inspect each local-space definition;
they do not construct the per-site native charge tables needed only when a
numerical consumer requests `resolve_charges`.

The existing numerical consumers own their mathematical premises: ED's
`Hamiltonian.sector` and MPO construction check H's conservation before using
charge blocks. Sector existence and the selected initial MPS's physical charge
are checked where that sector/state is constructed. Nonconservation does not
authorize silently replacing H by P H P. These checks do not select a ground
sector, tune a solver, or decide intrinsic order.

ED can directly consume `Hamiltonian(model).sector(**resolved)`. DMRG uses
the same resolved local charges/moduli for native site/MPO construction and
compares the chosen initial state's native physical charge to `target`.
Native charge labels may have been scaled for half-integer charges; physical
reports retain the original condition alongside the actual finite instance.
The study's neutral excitation gap and comparisons between physical charge
sectors remain different observations.

H and conditions use one identifier mapping in `prepare_numerical_study`.
Both parameter references in the value and local operator references are
rewritten. `describe_conditions` renders the transferred identifiers and actual
finite targets for the numerical role. Do not pass original-name prose as the
sole definition of a precise constraint or apply blind string replacement to
arbitrary prose. A general research question remains ordinary reviewed text;
additional references must use the transferred physical vocabulary and must
not contain preset TQFT answers. Filling and physical symmetry information
are necessary input, not answer leakage.

The lattice proposer supplies H and physical conditions. Full-chain prepares
their target-free view and returns observations to the correct candidate;
numerical research chooses sizes, computational sectors, ED/DMRG, initial
states, state counts and convergence controls within that physical scope.
No study-ID, job, resource scheduler or parent-session access is required by
this physical input. A numerical-only benchmark does not establish that the
actual lattice-proposer handoff preserves these meanings.

The actual lattice submission accepts a `physical_conditions` JSON draft or
resource. `proposal.prepare_proposal(..., physical_conditions=value)` stores the
same declaration in the candidate; exact written decimals retain rational
meaning. Independent product reading and checkpoint recovery preserve that
candidate. Missing historical declarations remain missing. Numerical preparation
uses `prepare_numerical_study` at a selected finite instance and saves its two
ordinary values, model and conditions, together in the research inputs.

`study_handoff.prepare_scientific_feedback` takes the original model file and,
when supplied by the candidate, its `physical_conditions` file. It checks both
against the initiating candidate and preserves their original references with
the reports. Each observation still identifies its actual finite point and
physical/computational scope; the join does not validate physical reasoning.
Retained H-only Study consumers reject imposed charge conditions they cannot
represent. Use the ordinary-file numerical entry for these problems; no old
Study schema or history migration is required.

## Responsibilities and limits

The caller retains the original model, source binding and target correspondence
outside numerical access. The aliases are reproducible from that retained
model's declaration order; they are not persistent identities across different
candidate versions. The router must bind each numerical request and returned
observation to its actual model version. This function supplies no new lineage
or feedback schema.

Model names that reveal a known answer, paper titles, benchmark labels and
answer-bearing descriptions also stay on the handoff/evaluator side. Removing
the structured identifiers does not sanitize a free-text question or reference;
the caller must review those inputs too. Preserve the complete physical
definition and necessary geometry, filling, symmetry and unit information.
An agent may recognize the Hamiltonian and develop a hypothesis from it, but
recognition does not replace the requested numerical evidence.

Validation happens on the trusted side: an invalid source can produce an error
containing its original names. Do not send those errors or the original input
path into the numerical context. The CLI refuses to overwrite an existing
output. See [operating commands](../INSTALL_AND_OPERATE.md#physical-input-for-numerical-consumers).

This transformation is not a filesystem sandbox. The separate numerical
session below supplies restricted tools, skills and catalogue access.
A Hamiltonian can reveal
familiar physics, and arbitrary physical data can encode information; neutral
names cannot establish adversarial secrecy or erase an agent's prior knowledge.
The checked information-flow property is that replacing only source metadata
and consistently relabelling a fixed definition leaves the exported input
unchanged. Equivalent Hamiltonians with different decompositions need not
produce identical documents.

The definition tests check physical-definition preservation, including independent
coordinate/bit-action formulas, mixed fermion/qudit reference ordering, boson
components and winding, field keys, exact decimals and failed bindings. They
perform no diagonalization or phase inference. Separate numerical-consumer
integration tests in `reference_study_test.py` feed this view to the existing
reference solver in a fresh process. They check payload/import separation,
finite spectrum and numerical quality, and verify that Hermiticity/projection
requirements remain consumer checks. This is not an OS sandbox or a qualified
blind-agent deployment. Contributors may implement and test several stages;
the module responsibilities and runtime information boundaries remain separate.
The separate role connects those physical inputs to a registered consumer.
The downstream [frozen comparison and continuation](lattice-proposer.md#frozen-comparison-and-proposer-continuation)
reopens the original proposal and all numerical attempts before joining the
target. Subsequent studies retain original numerical evidence. Research packets
must not supply preset topological answers or target-aware comparison feedback.

## Local resource planning

For the reconstructed ordinary-file path, use the
[numerical operations](../../prototype/autotqft/numerical/README.md) and the
[command interface](../../prototype/autotqft/execution/README.md). Scientific
requirements cover the selected command's simultaneous resident data and
workspace with reasonable runtime/allocator allowance. C consumes declared
occupation; research chooses work and concurrency. The Study/connection/preview
fields below describe retained predecessor consumers, not inputs or a required
compatibility layer for these independent operations. See the
[split receiving scope](../reports/numerical-contract-benchmarks-publication-2026-10-10.md).

Current connection authorization is operational input, distinct from immutable
research history. A trusted `numerical_jobs.authorize` update is exposed by
`describe`/`inspect` as `execution_authorization`; it may replace a previous
resource restriction without rewriting the Hamiltonian, states or analysis.
It cannot be inferred from larger observed capacity. Pending requests retain
their identity and record explicit authorization at admission; dispatched
allocations remain in force.

Per-job inspection uses the same effective ceilings as submission. It reports
the current caller ceiling `memory_capacity_bytes` (`null` means no additional
caller ceiling; the pool still governs admission), the immutable
`initial_memory_capacity_bytes`, and `execution_authorization` with the phase
`pending_execution`, `dispatched_execution` or `completed_execution`. A current
connection update can preview a pending job's next admission without mutating
its request; it cannot relabel an existing grant. `allocation` remains the
actual grant after dispatch. An archived collection reports its retained grant
and costs without reopening a retired execution or inventing its former ceiling.


The [mandatory double-precision contract](first-round-numerical-protocol.md#mandatory-numerical-arithmetic)
applies to every physical numerical method and adapter. Hardware availability
and resource limits never authorize lower precision or mixed-precision kernels.
Real symmetric Hamiltonians use real double eigensolves; complex Hermitian
Hamiltonians use complex double eigensolves. Numerical precision is a numerical
method invariant, not an optional field in the physical lattice contract.

Estimate **resource requirements** for a complete finite calculation: its
Hamiltonian, lattice geometry and size, ED/DMRG method and settings, and selected
measurements and postprocessing. Scientific requirements determine that work.
The estimates help arrange concurrent tasks without memory or CPU contention.
Call the components **memory estimates** and **thread requirements**, not
budgets, spending limits or a management policy.

The memory estimate is `max(stage_live_bytes) + headroom`. Each stage counts
the data and workspaces actually resident together, including retained states,
Hamiltonians, process overhead, decoded inputs and output construction where
they coexist. Assembly, solving, measurement and postprocessing usually run
in sequence: their separate peaks must not be added. Released solver workspace
does not coexist with later correlation analysis, but data or workspaces still
held by a live process do. Count genuinely overlapping workers together.
Estimate elapsed time separately; sequential durations can add even when their
memory peaks do not. Reasonable spare capacity covers uncertainty. A close
prediction of peak RSS is useful, not required; neither exact bounds nor
same-size calibration are prerequisites for computation.

Use the representation selected by the scientific request: ED sector dimension
and real/complex arithmetic, or the native MPS/MPO charge blocks. Unknown future
DMRG bond populations require bounds from physical sector dimensions and the
requested bond cap; a sparse initial product state is not a future saving
factor. Retained-state measurements instead use the saved block shapes and
site operators, read from metadata before deserialization. Dense intermediates
still count where the native algorithm actually creates them.

An ED estimate continues to cover the configured maximum low-energy window and
standard robust recovery. Destroyed solver bases and released assembly arrays
do not accumulate as live data across successive calls. Native allocators may
retain pages, so count an explicit shared allowance rather than assuming that
logical deallocation immediately reduces RSS. Measure representative larger
requests when correcting these allowances; do not require a new calibration
for each production size. These formulas remain one estimate per submitted
job, without per-window, per-sweep or per-contraction renegotiation. The
[native memory audit](../reports/numerical-memory-lifetimes-2026-09-30.md)
records the implemented scope and its finite validation evidence.

Planning follows the selected operation. Measuring retained ED states or an
MPS estimates loading and the requested measurement from actual saved shapes;
it does not run the completed solve's estimator and then subtract that cost.
After a DMRG job finishes, additional sweeps or a larger bond cap use an
ordinary continuation job with the previous MPS as its initial state. Estimate
that continuation's initialization, environments and new solve parameters,
including concurrently retained source/working states. At fixed bond bounds,
more sweeps chiefly increase time and retained statistics, not the principal
tensor/workspace footprint. A running job's already configured sweep and bond
schedule stays covered by its original estimate; no per-sweep admission is
introduced.

Stage-based release means retiring a completed stage's reservation, not
continually estimating memory from RSS, current bond populations or intermediate
state counts. Plan the stage requirements before execution. A reduction can
only follow a stage that has finished permanently within that job and whose
temporary storage is no longer needed; retain shared states and allocator
headroom, and cover the maximum of the remaining stage requirements. Do not
subtract sequential stage peaks from one another. An ED window return or a
DMRG sweep return is not such a boundary while expansion, recovery or further
sweeps remain possible. The current C implementation releases reservations on
job completion, with solves and retained-state measurements submitted as
separate jobs; it does not yet reduce reservations between stages inside a
running job. No live per-step re-estimation mechanism is implied by this rule.

Qualify the estimator's own elapsed time as well as its memory prediction.
Use representative small and larger dimensions/bonds, separating metadata I/O,
necessary Hamiltonian/MPO compilation, estimation and numerical execution.
Reuse counts within a planning call, plan repeated physical orders once, and
do not traverse state amplitudes or change their gauge to count storage.
Cheap metadata formulas do not warrant their own thread pool; parallel
estimation requires measured benefit after removing redundant work and
respecting data dependencies. These development controls are not a required
benchmark of every future production size.

Heavy work such as ED/DMRG uses this complete-task estimate at the existing
execution boundary. Ordinary correlation and structure-factor postprocessing
is lightweight work within the calculation: execute it directly without a
separate resource quota, submission or admission decision. Its costs belong
in the overall estimate and observed usage. This does not require a stage
scheduler, per-tool limits or a remaining-resource balance.

An estimate is neither permission to use memory nor an execution limit. An
estimate being exceeded does not justify refusing or terminating a calculation,
reducing its state count, precision, bond dimension or measurements, or changing
the scientific question. Correct the estimate and arrange concurrency around
the required work. Actual physical capacity and explicit user restrictions are
separate facts. A conservative estimate above capacity calls for examining the
real requirements; it is not by itself evidence that the calculation cannot fit.

The numerical agent owns scientific study choices. The execution runtime
supplies timestamped, sanitized observations for arranging their execution
alongside the memory estimates and thread requirements. The lattice
proposer supplies the physical model and permitted continuation intent, not
hardware settings, eigenpair counts or DMRG bond-dimension schedules. Hardware
facts and local settings do not enter the physical lattice contract.

The intended control loop is:

1. **Observe the actual execution environment.** Distinguish total RAM from
   currently usable memory, include active workers and pending reservations,
   and respect process/container/scheduler limits where present. Observe usable
   CPU capacity, scratch space and authorized accelerator memory when relevant.
   Export only allowed numeric/capability facts, their units and observation
   time; raw process arguments, environment dumps, paths and host identity need
   not enter the numerical session. Avoid counting the same occupied memory twice.
   For batch work, use the granted execution-node allocation and observations
   made inside it, not the agent or login host's idle resources. A request for
   more memory is not a larger granted allocation.
2. **Separate study capacity from immediate admission.** Derive the maximum
   authorized study allocation from declared limits and actual machine/process
   capacity, with the necessary runtime allowance. Use that stable ceiling to
   assess whether a method and size can fit on this host. Separately use current
   headroom, reservations and concurrency to decide when the selected job can
   start. Temporary competing work must not masquerade as an ED capability
   limit or silently reduce a research question's scope. The existing C view
   distinguishes `pool_capacity` from `available`; neither grants more than the
   user-authorized study allocation. Explicit hard limits remain distinct from
   soft planning targets. Development-machine capacities and spare-memory
   settings are neither portable production defaults nor permission to consume
   all idle RAM. Configure each deployment from its actual authorized allocation;
   do not copy a development pool's capacity as a production restriction.
3. **Estimate resource requirements.** The numerical backend supplies a
   reasonably conservative memory upper estimate from the actual representation,
   dimensions, solver workspaces, simultaneous copies and parallel configuration,
   with explicit headroom. Include decoded historical records, native site
   operators, serialization and copies as well as numerical arrays. Prefer a
   reasonably conservative upper estimate to a fitted average. Representative
   checks find omitted allocations; matching the exact RSS peak is not an
   acceptance condition, and tighter estimates are not an independent project.
   Estimate elapsed time separately for planning and review. Reuse an affordable
   full-spectrum pilot for spectral planning when suitable. Missing or stale
   resource information is not an invented capacity estimate.
   ED estimates cover the complete configured adaptive window for CSR, matrix-free
   and selected-sector actions, including standard recovery, retained native
   widths and auxiliary checks. Estimating only the initial block omits the
   larger request's requirements. Include selected subsequent measurements and
   postprocessing using the same stage-lifetime rule, and revise the estimate
   when the scientific task changes.
4. **Select and update numerical work.** The numerical policy chooses useful
   shapes and solver settings from the scientific question and actual physical
   capacity. Scientific effort and elapsed time may inform whether another
   experiment is useful; a memory estimate is not an effort allowance.
   Begin with affordable ED or compatible retained evidence; consider qualified
   DMRG for necessary larger scales when it can answer the selected question.
   A temporary admission wait alone does not select DMRG. Refresh observations
   before expensive growth;
   coordinate simultaneous jobs so they cannot all claim the same headroom.
   Record observed pressure at supported iteration/sweep checkpoints without
   treating an estimate overrun as a stop instruction. Explicit intervention
   uses the existing job-control boundary. Preserve completed work and original
   requests; a smaller run does not fulfill an unavailable larger one.
5. **Assess achieved quality separately.** Resource feasibility is not numerical
   convergence, spectral completeness or scientific adequacy. Retain actual
   settings, measured costs, convergence and missing coverage with every result.
   Do not loosen physical acceptance criteria to make a run fit the machine.

For ED, estimate basis/action construction, sparse entries or matrix-free
caches, live Krylov/returned vectors and subsequent state/observable storage.
The [numerical research contract](first-round-numerical-protocol.md#memory-and-low-energy-state-coverage)
owns the explicit-H and low-energy-window requirements.

Connected experiments distinguish the method's `resource_estimate` from the
`execution_resource_estimate` for one complete C job. The latter includes the
separate driver and supplied text-context allowance, and is the estimate to
compare with C's process-group observations and configured capacity. Native binary state inputs stay
within method accounting. The separate research agent is outside that job.
Each selected subsequent measurement or analysis reports
`resource_estimate.calculation`, taking the maximum of its live stage and the
known original source-solve peaks. It includes simultaneously loaded sources;
unknown historical estimates remain unknown. No cost is inferred for unselected
future observations. The current process baseline can use observed RSS, with a
catalogue/runtime fallback; it does not accumulate past theoretical solver
workspaces. Optional `memory_bytes` hints in these tools are not quotas.

The trusted study connection takes its execution capacity from the configured
C pool unless the operator supplies a separate restriction. The research-loop
CLI exposes that restriction as `--memory-capacity-bytes`; it never derives it
from the numerical policy's `memory_bytes` prior. The legacy `memory_bytes`
parameter of `numerical_jobs.prepare` denotes this trusted connection capacity,
not an agent's estimate. Default threads are resolved by C when submitting the
job, and an omitted thread ceiling is not an explicit restriction.

The legacy name is scoped to its interface; `None` is not interchangeable
across the numerical chain:

| Interface | Meaning and omission |
| --- | --- |
| `numerical_jobs --memory-bytes`, `prepare(memory_bytes=...)`, operator `AUTOTQFT_JOB_MEMORY_BYTES` | Optional additional connection ceiling. Omission is `None`; actual pool capacity still applies when a job is submitted. |
| `research_loop --memory-capacity-bytes` | The same optional connection ceiling, with an explicit name. |
| `numerical_program --memory-bytes`, policy and experiment `memory_bytes` | Optional numerical prior. Omit the field when unknown; a supplied JSON `null` is invalid. It does not grant or restrict capacity. |
| `low_energy.memory_bytes` and iterative ED options | Required positive prior in the current solver contract. It informs equivalent representation/cache choices, including CSR versus matrix-free; it is not a refusal threshold. Do not replace it with `None`. |
| `low_energy_run reopen/assess --memory-bytes` | Still a required numerical prior for the existing reconstruction/revalidation CLI. Connection omission does not change that interface or any archived solver options. |
| Native MPS and ordinary measurement priors | May be `None`; their estimators still return concrete requirements for supported calculations. |
| C pool configuration and `LocalExecution.prepare(memory_bytes=...)` | Required positive authorized capacity and job requirement, respectively. Neither may be `None`. The separate `memory_capacity_bytes` is the optional additional ceiling. |

Submission uses the computed whole-job estimate, or an explicitly revised
requirement; the existing fallback for an unavailable estimate is the explicit
connection ceiling or pool capacity. It never submits a null reservation.
An unknown cost does not become a measured or qualified estimate through that
fallback. Preview reports observations and the supplied instance's preflight;
it does not label a connection ready or waiting by comparing its ceiling with
free memory. Only submission performs admission for a selected job.

C retains the scientific request while an estimate above its configured study
capacity is reviewed (`PREPARED`, `memory_requirements_need_review`). Before
dispatch, `submit(experiment, memory_bytes=...)` can correct that estimate using the
same job; revisions are recorded separately from the original request bytes.
After dispatch its reservation stays fixed. Temporary contention leaves the
same request pending and the existing harness retries it. These are reservation
and concurrency controls, not OS-enforced RSS limits or a new scheduler.

The numerical agent reviews persistent waiting through those same interfaces.
Compare requirements and completed comparable costs with configured capacity,
other reservations and current host headroom before declaring a resource
impasse. A conservative estimate above an observation is not physical
infeasibility. Correct a demonstrated overestimate with spare capacity; do not
lower it merely to obtain admission. Continuing to wait should identify a
credible release condition or independent useful work. If no productive next
step remains, an explicit review can seek resources or defer an unstarted
attempt using `stop` with explanatory `review_notes`, then `collect`. Collection
keeps the operational nonresult and original request; it does not establish a
negative physical result. Analysis retains the missing evidence and next
question, and a later study can reuse the completed states. Requiring collected
attempts before final analysis protects evidence completeness; it does not
require every submitted calculation eventually to succeed. No automatic
timeout, forced scientific reduction or additional scheduling layer follows.

These explicit planning margins do not create runtime termination thresholds;
historical experiments keep their original cost scope. The
[native/job cost qualification](../reports/numerical-native-job-cost-2026-09-17.md)
records the observed underestimate, correction and representative real jobs.

For a later DMRG consumer, estimate local dimensions, actual MPS/MPO structure,
verified block sparsity, environments, local solves and measurements. Begin
with an affordable bond-dimension schedule and increase it using measured cost
and convergence information. Site/width growth changes the physical finite
problem; bond-dimension growth changes the approximation at a fixed problem.
Check bond-dimension convergence separately from finite-size trends, retaining
discarded weight, energy/observable changes and residual or variance checks
where available. A resource-limited bond dimension remains an accuracy limit.
[TeNPy's engine](https://tenpy.readthedocs.io/en/v1.1.1/reference/tenpy.algorithms.dmrg.TwoSiteDMRGEngine.html#tenpy.algorithms.dmrg.TwoSiteDMRGEngine.estimate_RAM)
already exposes approximate RAM estimation, bond-dimension schedules and resume
support. Its estimator is an input to this loop, not automatic host admission.

### Current implementation boundary

The received numerical consumers no longer use memory priors as compilation,
solve, measurement or adaptive-window refusal thresholds. Real supported-method,
precision, dimension and mathematical constraints remain. The legacy small-system
indexed-reference helper still accepts zero as an explicit opt-out; positive
hints do not disable the check. The retained-correlation consumer computes its
source/output estimate and runs directly; omitting its memory prior is valid.

The connected `execution_resource_estimate` covers the submitted solver job and
its driver/context. A subsequently selected measurement reports the complete
calculation's known stage maximum as described above; it cannot retroactively
reserve for previously unselected future work. Numerical methods owns estimate
components and lifetimes; full-chain owns their agent consumers. Keep the
existing job interface and improve accounting when real work exposes an omitted
component. Do not add a resource manager for each measurement or analysis.

Selected expensive retained-state measurements use the same C lifecycle as
solves. `estimate_measurement` accepts ordinary measurement parameters and
reads archive metadata before loading states; `submit(measurement=...)`
freezes that request and its original source bindings. C reserves threads and
estimated workspace, exposes progress, and preserves the request while waiting.
The compute producer calls the ordinary measurement implementation. `collect`
imports its unchanged scientific record and execution evidence, without a new
solve or a new physical-state identity. Use the returned job identifier for
inspection, review, retries and collection. Reconnection also needs the original
research checkpoint that owns those states. Native MPS dispatch currently
covers entanglement, TEE, MES and explicit mapping actions; small saved-matrix
and correlation postprocessing stays direct.

Measurement reuse binds the selected MES/sector evidence and its original
sources, not just their resource names or solver archives. Preparation and
collection share the source inventory: original experiment/model/run records,
spectra, prefixes, binary states and all partial-spectrum manifest members.
Collection checks those source files and selected MES/sector bindings against
the receiving context before initial acceptance or the already-collected
response. A session's cached objects do not establish continued file presence
or integrity. Each selected file is checked once by the collection's reader;
binary archives are streamed without loading states. Detached computation reads
its explicitly frozen inputs, while historical text remains backed by its bound
retained history container and historical state files keep their original owner.
Missing or changed dependencies prevent successful collection. Initial
collection remains pending; a failed repeat preserves the previously accepted
record without reporting current evidence as intact. Restoring the original
evidence permits retry with the same job. An older checkpoint without that evidence cannot collect the result;
continue from its original owning checkpoint. Unrelated new observations do
not invalidate recovery of the same prepared calculation. Sector comparisons
retain the source snapshot recorded when they were made, including pending
sectors; later spectra require a new comparison.

Preparation publishes only a complete frozen job. Collection validates the join
and installs all required evidence before marking the job collected. A
recoverable copy/write failure removes only that attempt's unaccepted files,
leaves the original C output unchanged, and keeps collection pending for review
and retry after reconnection. These boundaries do not provide arbitrary
host-crash recovery between filesystem operations.

At the 2026-09-08 source review, these mechanisms are available in separate
places, but the adaptive loop above is not connected to the current worker:

- Our `numerical_program` takes explicit dimension/cell/run/probe limits and
  records reference execution timings. It does not probe current host headroom
  or automatically derive size/eigenpair/bond-dimension choices from it.
- Hu's fork at `24acc8ccd0fd9921d3e36d7e6fe5e3f1fb6f513d` has a callable
  [resource probe](https://github.com/liangdonghu/autoTQFT/blob/24acc8ccd0fd9921d3e36d7e6fe5e3f1fb6f513d/lattice_numerics/tools/probe_resources.jl#L329)
  and [feasibility estimator](https://github.com/liangdonghu/autoTQFT/blob/24acc8ccd0fd9921d3e36d7e6fe5e3f1fb6f513d/lattice_numerics/harness/src/campaign/Feasibility.jl#L347).
  The probe's capacity hints use `Sys.total_memory()` and `Sys.CPU_THREADS`,
  alongside software checks; they do not measure current available RAM/load.
  The estimator accepts an available-memory input and supports vector/state
  storage floors, explicit estimates, safety factors and measured calibration.
  Connecting these requires truthful available-capacity input, not relabelling
  total memory as currently available memory.
- Xiao's `xiao_update` branch at `956ebb0e8d8de92c768cc77672266b8925722469` accepts an explicit
  [Dmax and builds a ramp](https://github.com/TanTsiChen/autoTQFT/blob/956ebb0e8d8de92c768cc77672266b8925722469/lattice_numerics/dmrg/DMRG_toric_code/dmrg_toric_code.jl#L32).
  It also reports peak RSS, but does not select Dmax from current host headroom.
  Its Dmax-to-thread rule is an example-specific policy, not a general contract.

The subsequent C connection supplies host-headroom admission, job reservations
and measured resource observations. The optional D policy adds solver-specific
estimates and window growth within a granted allocation. The resource preview now combines explicit local ceilings with C's numeric
headroom/reservation view, then preflights the supplied instance through the
existing numerical owners. The numerical agent chooses and preflights later
instances with individual experiments, retaining every requested size and refusal.
Selected experiments can then be submitted through C. See the
[resource preflight](first-round-numerical-protocol.md#resource-informed-size-preflight).
Whole-path cost calibration, autonomous scientific shape selection and
scaling-adequacy assessment remain pending. Reuse these mechanisms and package
estimators before adding another resource framework. The same ownership
supports DMRG later; no adaptive DMRG runner is connected.

## Numerical execution and scheduling

The numerical-methods development session maintains general solver capabilities
and C execution backends, resources, task lifetime and qualified recovery.
Full-chain integrates their research-workflow and historical-reader consumers.
Numerical methods may deliver justified interface or physical-representation
improvements through the [contract-evolution boundary](../FULLCHAIN_PARALLEL_WORK.md#public-contract-evolution).
Recovery ownership promises only the implemented and qualified failure model,
not new partial-solver resume or reboot survival. This
[development ownership](../FULLCHAIN_PARALLEL_WORK.md#objective-and-allocation)
does not grant either target-aware session authority to perform a candidate's
blind planning or initial analysis with its development context.

The numerical agent experiments and revises scientific work from physical inputs,
explicit hypotheses and original numerical evidence. C is a small job tool:
it records a concrete request, estimated requirements and execution resources,
admits and launches that job, exposes execution/logs and collects its outputs.
An ordinary numerical driver owns the job's declared scientific dependencies;
an existing batch backend can own dependencies between separate jobs. C does
not implement a workflow scheduler or an inference service.
ED/DMRG implementations perform the calculations and report method-specific
quality. Ordinary numerical workers do not each require an LLM, and this
execution responsibility does not introduce a scientific main agent or grant
the lattice proposer scheduling authority.

### Execution lifetime and backend choice

An admitted long calculation must run independently of the agent and its
control connection. Agent exit, plugin disposal, SSH loss, an LLM/API outage or
exhausted inference credits must neither stop it nor prevent its declared
numerical stages from progressing. This requirement belongs to numerical
execution; it adds nothing to the physical lattice contract.

The execution unit is a bounded numerical study or independently runnable part
of one, not a long-lived tool call. The agent prepares an experiment and uses short
submission, inspection, collection and job-control requests.
A persistent compute-side backend owns the job;
an ordinary numerical driver runs its declared stages within that allocation.
SSH is an optional control transport. PBS/Slurm are suitable backends, not
mandatory scientific interfaces.

| Environment | Preferred execution arrangement | Boundary |
| --- | --- | --- |
| A machine or cluster with a batch scheduler | A thin adapter to its existing noninteractive batch submission, accounting and cancellation mechanisms | Reuse site resource allocation and job ownership; do not build a competing global scheduler. |
| A standalone workstation | The local tmux job tool with explicit shared CPU/memory admission | A frozen driver owns the submitted computation, records and outputs independently of its caller. Temporarily deferred requests need explicit later submission; there is no background queue. |
| Short implementation checks | The existing synchronous reference worker | Its session-dependent lifetime does not qualify it for long unattended calculations. |

For example, ordinary PBS submission returns a job ID without waiting for the
calculation, and Slurm's batch submission likewise separates admission from
execution. Slurm transfers the script, not all its referenced files. See the
[PBS user guide, section 6.10](https://2021.help.altair.com/2021.1/PBSProfessional/PBSUserGuide2021.1.pdf)
and [Slurm batch documentation](https://slurm.schedmd.com/sbatch.html).
Before admission, stage and check the complete frozen numerical code, physical
inputs, numerical experiment and required environment/data on compute-side storage. Runtime
must not need an LLM, provider credentials, package downloads, agent heartbeats,
an agent-mounted filesystem or a live stdout consumer. Monitoring/notification
failure or backpressure must not block the computation. Keep logs, supported
checkpoints and results on compute-side storage for later collection. Export
only the required execution environment, not the agent's ambient credentials.

Freeze the selected calculation, not the shared pool configuration. Each job
records its own interpreter, numerical inputs, source and requested threads.
An omitted thread request remains `null` until admission selects a concrete
allocation in the existing reservation; preparing the request requires no host
observation. Explicit thread requirements remain unchanged.
Pool thread/memory capacity is current scheduling information: changing it
must not invalidate an already prepared or running calculation or its completed
output. Read current capacity at admission; an outstanding request that cannot
fit the current thread capacity stays prepared for review and later submission.
A reduced pool capacity does not change the environment or reservation of an
already dispatched job. There is no automatic queue or live thread mutation.
Original jobs keep their recorded interpreter even if a pool is reconfigured.

Connection and job preparation retain only explicitly supplied memory ceilings;
an omitted ceiling remains absent (`null`), rather than freezing today's pool
capacity. Preview preserves this omission for both threads and memory and
returns the unchanged numerical policy; observed capacity is not a requirement
prior. It can report that resources are currently unavailable while still
returning the requested policy. The same prepared job can be submitted
after capacity grows; explicit caller ceilings still apply. Establishing the
connection requires no live host observation. Execution ceilings do not seed a
numerical method's memory-requirement prior. Existing archived requests keep
their recorded restrictions and bytes.

Scientific bindings identify the physical model, selected states, MES/sector
dependencies, requested operation and retained result. Check them at the
owning execution, collection or evidence-read boundary, without repeating the
same full read inside that operation. A long execution's start/end checks and
checks before later stages protect its interval of use. Runtime reproducibility
checks apply to executing a prepared attempt; completed-result reads check the
original evidence without requiring equality with today's runtime or pool.
These checks establish provenance and identity, not numerical correctness.

Within the accepted experiment, deterministic pilot analysis, eigenpair/size growth,
later DMRG sweep schedules and eligible dependent work run on the compute side.
Their choices remain within granted resources and declared stopping rules.
For the first backend, prefer one bounded allocation with an ordinary driver;
split independent sizes into batch jobs when resource or throughput evidence
justifies it. Fixed dependencies can use scheduler facilities. A new scientific
decision or allocation outside the experiment may await an agent or operator, while
already admitted work finishes and retains its results. LLM interpretation can
wait; it is not a prerequisite for finishing deterministic numerical stages.

This independence concerns the agent/control network and inference services.
Execution-node, storage, cluster-fabric or scheduler failures remain compute
infrastructure failures with explicit outcomes and backend-supported recovery.
No batch adapter can promise immunity to every infrastructure interruption.

### Live supervision and interventions

Numerical execution must expose progress inspection and supported job controls
to the numerical agent. It can assess running work and request an
intervention. Supervision is optional for continued execution, not an omitted
capability. With no connection or response, the accepted experiment continues
under its existing authorization and stopping rules; it never waits for the agent
to renew permission. Receiving a valid intervention changes the experiment explicitly.

Expose bounded logs and consistent progress/diagnostic snapshots with the job,
attempt, active settings, observation time and iteration/stage identified.
Numerical implementations own the actual metrics: for example Ritz residuals
and spectral-window progress for ED, or sweep energies, truncation diagnostics
and achieved bond dimensions for DMRG. A progress percentage, process exit or
an agent's reading of an energy trend alone is not qualified convergence.
Monitoring stays read-only and cannot block the solver. Job-control requests
use a separate path and remain within the numerical role's authorized scope.

Aggregate `inspect` returns checked job observations independently of optional
pool/host resource diagnostics. An unavailable resource observation remains
explicit and supplies no inferred capacity; it does not hide valid job states,
prevent review or collection, or terminate automatic supervision. Errors reading
the jobs themselves still propagate. `submit` alone admits work against current
capacity and caller restrictions, retaining the same prepared request while
required host observations are unavailable. The harness retries that request;
it neither infers free capacity from missing diagnostics nor duplicates admission.

| Agent decision | Execution behavior |
| --- | --- |
| Continue | Leave the existing experiment running. No periodic approval or heartbeat is needed. |
| Stop after sufficient computation, defer or abandon the attempt | Request a supported safe stopping point and preserve the available state/diagnostics. Record the actual stopping reason separately from convergence and physical interpretation. An explicit scheduler cancellation may stop a job without a valid checkpoint; do not claim otherwise. |
| Change solver parameters | Apply a versioned change at a safe boundary only if the backend supports it. Otherwise prepare a distinct attempt, with a qualified saved state as initialization when compatible. Preserve the original settings, costs and outcomes; changing settings does not silently resume the identical experiment. |

Bind each intervention to the intended job/attempt and configuration, the
observations that motivated it and the proposed action. The compute side checks
capability, authorization, current configuration and allocation before acting.
Retain requested, accepted/rejected and actually applied outcomes, including
the safe point and effective settings. Lost acknowledgements require
reconciliation before repeating a control request. Agent/session failure never
becomes an implicit stop request or an incomplete update to running work.

The agent must not edit live solver files or memory, mutate frozen results,
silently relax convergence criteria, or introduce unrecorded research inputs
into a running study. Backend-supported exact resume and a new attempt warmed
from earlier states have different bindings. Live changes, restarts and
adaptive selection remain visible in the eventual study and size analysis.
These are numerical execution requirements, not new lattice-contract fields
or currently available numerical-program tools.

### Parallelism and lifecycle

Numerical method development and ordinary tests do not depend on C by default.
Selected real ED integration tests exercise C's allocation, contention,
concurrency, monitoring and collection behavior. Those controls supplement
scientific correctness and performance tests; they do not make an execution
framework a prerequisite for every solver experiment or small unit test.

Task parallelism and parallelism inside a solver share one resource allocation.
Coordinate process counts with BLAS/OpenMP/backend threads, memory and relevant
accelerator limits; several jobs cannot each assume the whole machine. Admission
must reserve capacity before simultaneous launches and release it only after
the owned process tree has actually stopped. Headroom observations alone do
not prevent competing launches. Calibrate throughput as well as per-job cost;
more threads or processes need not improve a memory-bandwidth-limited solve.

For the local adapter, distinguish three quantities: the configured shared-pool
ceiling, a job's frozen thread allocation, and its observed CPU consumption.
The preparation argument `threads` specifies a requirement; when omitted,
admission selects the available pool capacity from its current host observation
and outstanding reservations. The resulting reservation fixes the allocation
for every stage. Caller thread environment variables do not select or
override it. C translates it into `AUTOTQFT_EXECUTION_THREADS`
and the supported BLAS/OpenMP variables in a fresh environment for each compute
process, before importing native numerical libraries. This environment belongs
to the job and its descendants. C does not mutate the agent/caller environment,
the shared tmux server environment, shell startup files or system settings.
It does not promise that a BLAS call uses every allocated thread, or enforce a
CPU quota on an arbitrary process. Multiple worker processes or nested native
thread pools must share the job allocation; setting every pool to N can exceed
N active threads. Their division belongs to the numerical implementation, not
an additional C scheduler. Small blocks and narrow vector operations
can stay serial even when the full Hilbert space is large. Choose task versus
kernel parallelism from complete-path measurements for the actual backend,
shapes, real/complex arithmetic and workload. Do not install a universal
dimension threshold, a machine-specific core split or a single-thread gate.

The current local implementation observes usable logical CPU capacity, sampled
competing CPU load and available RAM through the pinned numerical runtime.
Existing reservations remain charged while their jobs are running or unknown;
owned CPU use is discounted from competing load. CPU samples never rewrite a
thread allocation. Omitted threads are resolved only on successful admission;
when all threads are reserved there is no concrete allocation yet. An explicit
allocation supports dividing capacity between independent jobs. Preparation
freezes the original request without sampling resources; submission alone
observes capacity and grants it. A preview is not a reservation. A request
beyond the configured pool remains prepared for requirement review. Temporary contention or an
unavailable host observation leaves the same request `PREPARED`, without a
reservation or terminal result. The agent may explicitly submit it later;
reading or reconnecting never starts it. Its request and inputs stay frozen;
after admission its concrete allocation also stays fixed.
The terminal execution result retains that concrete allocation alongside its
cost observations, so an independent export remains informative after the
original pool is retired.
Planning observations and the selected job's admission result remain separate.

The estimated idle CPU budget is a planning suggestion. Explicit allocations
are admitted against usable logical CPU capacity and the shared-pool ceiling,
with current contention recorded. A short busy sample cannot by itself veto a
job that fits those allocations. Both `resources().admissible_threads` and
`available.threads` use capacity minus explicit outstanding reservations.
This avoids turning a noisy utilization measurement into a single-core or
quiet-machine prerequisite.

Compute-side observations retain wall time, sampled RSS/peak RSS, process CPU
time, average active CPU cores per sample, process thread count and the
allocation. Thread count includes inactive native workers and is not active
CPU use. Sampled CPU totals can miss short-lived processes or their final
interval. Failed CPU/RSS telemetry and failed live-observation publication do
not abort the scientific calculation. Missing samples are not zero use;
process ownership must still be confirmed before capacity is released. Blind
views expose numeric measurements and status, without
process identifiers, arguments or host identity. Numerical quality still comes
from the existing archive readers and scientific assessors.

The pool charges outstanding reservations in full against its configured
capacity. Against fresh available RAM it charges only their remaining growth:
subtract observed private resident memory (USS), capped by the total charge,
from the outstanding charge. Raw RSS is not private-memory credit. When
cross-process USS access is restricted, an optional compute-side observer can
publish its own measurement. The reader checks live process identity, age and
resident-memory consistency; absent or invalid observations grant no credit.
Observation failures do not interrupt computation. Independent jobs must still
fit their aggregate pool reservations even when working sets are small.
A measured peak above the estimate increases the charge for additional work,
without rewriting the frozen allocation or stopping the running calculation.

### Cost estimates and numerical review

Memory estimates and CPU allocations come from the numerical workload before
submission. ED estimates account for the chosen representation, search and
returned vectors, workspace, preconditioners and simultaneous tasks. DMRG
estimates must bind the local dimensions, maximum bond dimension, update method,
MPO/MPS environments and workspace. Adaptive choices can stay within declared
maxima; unexpected use calls for checking the estimate or backend configuration.
Their purpose is the concurrent-execution planning described above. These
estimates do not define scientific scope, request-refusal thresholds, numerical
acceptance or process kill thresholds. An underestimated request remains the
same scientific task; correct its estimated requirements rather than requiring
a scientifically identical resubmission merely to increase an estimate.

Keep estimated peak demand, the authorized allocation and current free capacity
distinct. Temporary occupation changes admission, not the frozen experiment's
feasibility, size, precision or method. A feasible request may remain prepared
until resources are available. Preserve its task and C connection for explicit
resubmission; no failed scientific result follows from waiting.

Accuracy matters in both directions: an underestimate can exhaust memory,
while an overestimate can exclude useful experiments. Review the method's
`resource_estimate`, the whole-job `execution_resource_estimate` and observed
costs together. Retain the numerical dimensions, representation, precision and
completed stages when calibrating against comparable measured runs. A sampled
RSS peak can miss brief allocations, and an unfinished stage's low use does not
establish the full path's peak. Review components and margins before concluding
that a scientifically useful experiment is unaffordable. This is numerical
method work within the existing allocation, not a C cost-learning service or
permission to bypass resource authorization. Cost uncertainty remains explicit.

`wall_seconds` is an optional elapsed-time estimate. Unknown cost may remain
unknown. Comparable measured runs, with their dimensions, method, precision,
hardware/runtime and parallel settings, provide evidence for later estimates;
the current adapter does not invent an ETA or implement a learned cost model.
Exceeding estimated memory or time records `estimate_exceeded` and continues all
declared stages. There is no replacement implicit hard limit. Historical frozen
drivers and completed records retain their original behavior, bindings and
legacy `budget_exceeded` field where present.

Separate an individual job's elapsed-time estimate from the cost allowed for
one Hamiltonian's research episode. The numerical agent reviews cumulative
compute, remaining questions and expected value before submitting further
sizes, bond refinements or measurements. Queueing delay is not numerical work;
retain elapsed time together with actual CPU use and resource allocation when
comparing costs. Queueing, agent reasoning and tool round trips still contribute
to feedback latency and must remain visible when evaluating a scalable search.
There is no universal hours-per-Hamiltonian constant: an
initial assessment and a selected deeper study may warrant different budgets.
No new episode budget is implicitly authorized by an expiring estimate.

Staged screening should return reliable early feedback and reserve expensive
follow-up for informative questions. A supported finite conclusion or an
explicitly inconclusive assessment can finish the allocated episode; obtaining
a definitive phase label is not mandatory. Assess the chosen effort and its
scientific benefit across representative candidates before selecting deployment
time budgets. The current design introduces no global fixed-hour timeout.

Method choice and the decision to continue research belong to the numerical
agent. C supplies capacity, admission, execution and observations. It does not
interpret physics, decide ED versus DMRG or kill a job because its estimated
duration expired. The current shared tools expose ED and finite TeNPy DMRG
planning, execution, retained-state refinement and measurements, with scoped
qualification recorded in [status](../../STATUS.md). Connecting a research
task validates its resources without selecting or preflighting an experiment;
the agent's explicit experiment determines the method and actual compute estimate.

The independent C driver continues periodic process/resource sampling. Prepared
requests also have a review clock: elapsed waiting time, resource estimates,
scientific priorities and useful independent work may need reconsideration even
when state and logs have not changed. Admission immediately requests a startup
review, overriding any later waiting-review time: confirm driver and stage
launch, then inspect numerical initialization output and actual parameters.
Process launch alone is not successful numerical initialization. Routine review
has a configurable 300-second default cadence, independent of estimated finish
time. This is an attention interval, not a convergence parameter. `inspect`
retains a due startup/periodic review until an explicit review is recorded; a
missing agent does not cancel work, release capacity or permit duplicate launch.
Routine numerical `inspect` returns the latest applied review (by application
time), all interventions and unresolved or failed review requests. It reports
the number of earlier applied reviews omitted from this view; request
`include_control_history=true` to read the complete history for one or all known
jobs. This avoids repeating a growing review transcript on every status check.
C retains the full control records and uses them for the same review clock.

Numerical review belongs to the numerical agent, which has the solver context.
Use `progress` to inspect relevant stage output, including initialization and
earlier pages when the bounded inspect tail omits the evidence needed for a
decision. Record what was actually inspected and any gaps; a tail is not a
complete convergence history. Assess residuals, requested/returned counts, expansions,
stage movement and resources, preserving missing or ambiguous observations.
PRIMME candidate residual samples can refer to different Ritz candidates;
they are not a full-frame residual trajectory or a coverage certificate. Other
backends expose only their available counters and returned checks. DMRG review
uses retained sweep energies/changes, discarded weights, bond dimensions and
native stability/canonical-form diagnostics. Do not fabricate
unavailable solver diagnostics or infer a hang from elapsed time alone.

`control(action="review")` records inspected evidence, observations and the
reason for the next decision in `review_notes`, and schedules the next review
for a waiting or running job. The chosen interval is retained across reconnection
and also paces reminders when a due review is ignored. A terminal job can receive a final review note
without scheduling another review or changing its result. It does not alter
numerical settings. Confirmed failure or an
explicitly justified intervention uses the separate stop/cancel actions.
Full-chain agents consume numerical review outcomes for scientific planning;
they need not duplicate the solver-log review. The local API exposes durable
review reminders but does not itself launch an LLM or implement an always-on
agent dispatcher. The numerical agent or its existing harness decides when to
inspect, record a review or revisit a deferred request; process
sampling alone must never be reported as an agent's numerical assessment.

C retains structured job state, not an LLM conversation: frozen request and
stage identities, resource allocation and observations, output/log references,
review notes and the next review time. Numerical estimators supply the expected
memory use; C compares that request with the shared pool and current host
observations. Solver interpretation and scientific history belong to the
numerical agent and its retained study records.

The existing DSH run surface follows `next_review_at` while the numerical
agent is idle. It polls at most 30 seconds apart, retries unchanged requests
waiting for temporary resources, and prompts the same agent for due waiting,
startup, periodic or uncollected terminal review. A time-based review does not
require new output or a state change. The agent assesses progress or lack of
progress, elapsed time, requirements and research priorities, then records its
decision through
the existing tools. A shorter chosen review interval takes effect immediately;
an ignored unchanged reminder waits for the declared cadence instead of
spinning. Waiting for one experiment does not impose a dependency on other
experiments; choosing independent work remains the agent's decision. The harness
performs no scientific operation on the agent's behalf.
This is an active-session timer, not a service that restarts exited agents.
Provider failure ends the reviewing turn and retains the unfinished context;
accepted calculations continue independently. A trusted relaunch with the same
task, `--numerical-context` and original connection restores experiments, results and
observations into a fresh root. Completed analyses remain immutable history,
not mutable continuations. Scripted dense/partial C tests exercise startup,
periodic and terminal log review plus provider interruption; autonomous
scientific judgment needs separate physical qualification.

| Work | Parallelism and dependencies |
| --- | --- |
| Qualified ED sectors, independent instances or restarts | May run concurrently within the joint budget. Sectors require verified symmetries; retain all requested sectors and merge their qualified results. |
| Pilot-driven growth | A pilot and its analysis precede the decision it informs. Independently admitted later sizes may then run concurrently; do not launch dependent expansion before its evidence exists. |
| DMRG searches | Independent starts can run concurrently. Successive sweeps, warm-start stages and an excited-state solve that penalizes previously found states retain their actual dependencies. |
| Observable extraction | Independent consumers may read the same immutable qualified states, with their combined memory/I/O costs accounted. A numerical summary waits for required outcomes, including explicit unavailable/failed ones. |

The minimum execution obligations are:

- Bind each job to a frozen physical instance, implementation/environment,
  numerical settings, seed when used, prerequisite artifacts, resource request
  and distinct attempt/output location. Reuse the existing experiment/run identities
  and canonical artifact writers. Record why a job is ready or deferred; retain
  queued states when observed from a backend that owns an actual queue.
- Persist a submission request identity before dispatch and bind the scheduler
  job identity on admission. Lost acknowledgement means submission is unknown;
  reconcile compute-side receipts and scheduler records before any retry. An
  empty queue query alone does not prove a job was never accepted or completed.
  If absence cannot be established, leave the request unresolved instead of
  risking duplicate expensive work. Collection is repeatable without rerunning.
- A failed poll makes the observation unavailable; retain the last observed
  state and its timestamp. Caller timeout, agent exit and plugin cleanup never
  request job cancellation or release its reservation. Cancellation is an
  explicit authorized job action; confirm termination before releasing owned
  capacity. The numerical method may return at its declared convergence or
  iteration boundary without an agent. C never turns a memory/time estimate or
  an overdue review into a stopping rule. Preserve failed attempts and reasons.
  Resume only at an actually supported boundary; a worker ledger is not a saved
  Krylov space or an MPS checkpoint.
- Observe progress and cost without changing science in the watcher. Job
  control belongs to the execution layer under the policy. Recovery first
  reconciles live processes, reservations and durable artifacts; it does not
  assume an interrupted caller's work is finished or safe to launch again.
- Keep process completion, artifact validation, numerical quality and physical
  interpretation distinct. Completion order must not select favorable evidence.
  Collection preserves all required outcomes before a study freezes; an execution
  success flag cannot establish a gap, GSD or TQFT attribution.

Long jobs retain the existing
[frozen-source, progress and resume rules](../ARCHITECTURE.md#7-long-computation-progress-and-resume).
Job views and logs preserve the numerical role's input isolation; starting a
process does not grant the numerical agent unrestricted access to the repository,
host configuration or other roles' artifacts.

### Existing mechanisms and first implementation scope

Hu's reviewed `24acc8cc` source has a
[run lifecycle](https://github.com/liangdonghu/autoTQFT/blob/24acc8ccd0fd9921d3e36d7e6fe5e3f1fb6f513d/lattice_numerics/library/common/execution/run_lifecycle.md),
monitoring and transactional-output specifications, plus a callable
[acceptance driver](https://github.com/liangdonghu/autoTQFT/blob/24acc8ccd0fd9921d3e36d7e6fe5e3f1fb6f513d/lattice_numerics/tools/run_model_acceptance.jl).
The driver launches a child, requires a live local workspace-wrapper parent,
waits for exit and validates outputs; its smoke/target loops are sequential.
It kills a running child if that parent's lease is lost. This is a local
parent/lock check, not a network heartbeat. If reused, the wrapper and driver
must both live inside the scheduler-owned job, not under an ephemeral agent
client. Its workspace lease is not a shared CPU/memory reservation. Reuse the
suitable execution and artifact boundaries rather than treating the whole driver as an already
qualified concurrent scheduler. The disabled example Slurm profile declares
submit/query/accounting/cancel commands; it does not establish a connected
cluster executor in this integration.

Without a prepared persistent job, `numerical_program.run` executes the dense solve synchronously in
the DSH worker. The worker checkpoints its ledger after the verb returns. The
TypeScript bridge's request timeout/cancellation abandons that call and drops
a late reply; it does not itself cancel the numerical calculation. However,
plugin disposal invokes worker shutdown and ultimately aborts that child. The
existing worker is therefore not a qualified executor for unattended long
calculations. Keep its cleanup behavior for short synchronous work; route heavy
work to separately owned jobs.

The local connection uses `numerical_execution.LocalExecution` and
`numerical_jobs`. Trusted preparation binds the physical model, research budget
and optional research inputs/history to a local pool. It selects no experiment in the
ordinary route. The numerical role uses `create_experiment` after startup and submits
it with an allocation. Only that experiment's inputs, solver choices and source
freeze at submission. Subsequent experiments can respond to the results. The trusted
connection records original C job identities, outside the numerical input catalogue;
it is not a scheduler or scientific manager. Historical batch collections
remain readable; the retired recipe is not an executable continuation path.

A fresh context with the same task and connection restores original submitted
experiments and jobs. Collection checks and retains every producer's complete output,
ledger, arrays and original request. `study_handoff` binds each collection to
its exact experiment, physical input and terminal state, including failures. Requests
and runtime/source paths stay private; bound numerical evidence, measurements
and size analyses can enter study history with their original exposure. Historical batch collections retain
their producing assurance and original bytes. Reopening performs no ED and
never upgrades historical coverage.

The [minimal C review](../reports/minimal-numerical-execution-review-2026-09-11.md)
receives resource-accounting and observation corrections without adopting the
numerical delivery's cross-job queue or persistent LLM review service. Existing
frozen services keep their original owner and source. A legacy queued or
dependent request cannot be dispatched through this tool without its original
dependency policy; completed records remain historical evidence.
Only a frozen analysis can enter comparison. Operational success with no
feasible numerical attempts cannot manufacture that analysis.

The pool serializes its CPU/memory reservations and checks fresh host headroom.
Its progress is observational, and its reservation covers only its own jobs.
Each selected experiment, or explicitly prepared batch, is one stage;
`stop` requests completion at that boundary, while `cancel` terminates its
owned process group. A cooperating finite-DMRG worker can finish its stage
early: after a completed native sweep iteration, it uses TeNPy's stopping
criterion and ordinary cleanup to return and retain the current MPS. It
records `explicit_stop_at_native_checkpoint` separately from native sweep
stability. Initialization and an in-progress iteration finish first; the
configured native check interval still applies. This is an explicit decision,
never a response to a memory estimate, walltime or missing observation.
Other workers keep their whole-stage behavior. C acknowledges the completed
stage boundary, including a successfully finished last stage; only the
numerical result says whether an internal early return occurred. A subsequent
experiment can use the saved MPS through the existing warm-start interface.
If a single-stage driver dies before writing a terminal record, an explicit
`cancel` can finish only after the backend, driver lock and recorded driver/stage
processes establish that execution has stopped. C retains existing output as a
cancelled attempt, never as successful numerical evidence. Unavailable polling,
an unobserved stage or incomplete multi-stage process accounting leaves the
attempt unresolved and reserved; absence alone never authorizes redispatch.
Partial-iteration solver resume, changing live parameters, reboot recovery,
PBS/Slurm adapters and scientific size/window decisions are not implemented by
C. A new experiment has its own frozen numerical experiment and allocation; an uncertain status never creates one automatically. See the
[integration report](../reports/numerical-execution-integration-2026-09-09.md)
and the [local parallelism qualification](../reports/local-numerical-parallelism-2026-09-10.md).

Each additional backend must qualify its persistent execution through a
thin numerical adapter, reusing the existing experiment/run and artifact boundaries.
Use a site scheduler when available; do not require a cluster installation for
local framework tests or introduce a general distributed workflow service.
Durable compute-side ownership is required from the first long-job backend,
not an upgrade to an agent-owned queue later.

Qualify with small deterministic jobs: terminate the submitting client after
acceptance, dispose its session, lose a submission acknowledgement, fail polls
and make an LLM provider unavailable. Accepted work must still advance through
its declared dependent stages and write complete results; reconnect and collect
the same retained job without duplicate execution. Separately check shared
allocation limits, consistent intermediate observations, supported safe-stop
requests, rejected unsupported parameter changes, control acknowledgement loss,
explicit cancellation, attempt preservation and restart only where supported.
Use isolated fault injection, not changes to the user's
network or accounts. Mock lifecycle tests do not qualify a real scheduler;
exercise the selected backend before any long numerical launch.

## Numerical result and state lifecycle

Scientific result records and reusable state payloads have different lifetimes.
Retain the physical model, geometry/basis/JW conventions, selected parameters,
energies, numerical quality and spectral-coverage evidence, measurements,
analysis and negative outcomes needed to support the scientific conclusion.
An ED eigenvector archive or native MPS remains useful for new measurements,
state/subspace comparisons, solver initial states and independent rechecks.
Its retention depends on those uses, observed recomputation cost and storage
size. Neither fast computation nor a large file alone decides disposal. There
is no automatic age, walltime, size or memory-estimate deletion rule.

`study_handoff.export_numerical(run, output, physical, stage=..., retain_states=...)`
publishes an independent archive of the complete accepted scientific results:

- `retain_states=None` retains every currently available state.
- A list of existing experiment IDs retains those states. Historical IDs such
  as `history/s0001/p0001` use the same selection rule.
- `retain_states=[]` retains results without state arrays. All pending jobs
  must first be collected before making an explicit retention selection.

The destination must be outside the study and every referenced original owner,
including C outputs, source snapshots and historical frames. Check canonical
paths before creating staging directories, so aliases cannot produce a nested
export or recursive copying.

The exporter validates the original results and supplied states before making
the selection, copies retained arrays directly, and reopens the destination
before publication. It never copies an omitted array merely to delete it.
Missing or corrupt supplied states are errors even when the requested output
is results-only. Re-exporting an already valid results-only archive preserves
its explicit omissions; requesting an absent state cannot recreate it.

The small `state-retention.json` records intentional packaging omissions with
the original array bindings. It changes no experiment, measurement or scientific
claim. A missing retained payload remains evidence loss. Results-only readers
check the complete records and declared omissions; an operation requiring a
state refuses if that state was not retained. `describe` exposes current and
historical frame availability. New measurements and MPS warm starts still use
the ordinary bound state readers, never a substitute reconstructed from a
summary. Re-solving a degenerate Hamiltonian may choose a different eigenbasis:
old MES coefficients cannot simply be applied to that new frame.

The original owners remain untouched by export. After receiving the independent
archive, the creator may retire an old working owner only when its active jobs
and other consumers have finished or moved to an appropriate independent copy.
Export is not automatic cleanup authorization. In particular, a pending C job
still requires its original connection and pool. Archiving its accepted study
records does not migrate the execution. A completed results-only archive can
supply history for further spectral/measurement analysis or new experiments;
it cannot supply omitted state payloads. Completed scientific records remain
immutable.

Ordinary research continuation keeps one study owner and a fresh invocation
checkpoint, rather than copying the numerical tree. A process-held writer lock
prevents concurrent mutation; occupied invocation roots and stale checkpoints
are rejected before handover. Writes publish atomically. Unaccepted interrupted
writes stay separate from accepted evidence for scoped diagnosis. A calculation
receives its selected scientific dependencies, not the whole observation
catalogue. C collection validates original output before retaining its location.
An independent export removes that location dependency for collected results.
It also retains available original C source snapshots and checks them against
the existing execution request. Registered source snapshots cannot disappear
silently. Older archives containing only source bindings do not acquire a
claim that their original code was recovered. Direct in-process experiments
still require their creator to retain recoverable actual source and environment
information at work-unit closeout.

An invocation directory is not necessarily the scientific data directory.
Before creating a new task, invocation, execution connection, export, loop or
derived report, resolve the selected study's actual data and referenced C,
source and historical-frame owners. Independent outputs must remain outside
those directories, including through path aliases. Check before creating
parent/staging directories or acquiring a writer. Prepared numerical tasks
similarly identify any externally retained frames; a resumed invocation uses
its accepted study's locations rather than superseded task-frame locations.
The agent launcher uses the same read-only invocation check before creating
its workspace or DSH home; waiting for worker startup would already be too late.
The shared storage owner resolves these locations without scanning state files;
normal consumers still validate the original scientific bindings.
Resolve enclosures for every selected input, including the actual shared root
of a continued study and a physical model read from an older study. A history
argument is not required to protect the physical definition's original owner.
Historical frame locations also protect their enclosing original invocation,
independent archive and C job. A frame at `work/study/numerical` does not make
its sibling directories writable: C binds the full output and frozen inputs.
Resolve those containers from their existing checkpoint/job records along the
selected path; do not propagate a second ownership manifest. This lookup uses
directory metadata, not state scans. Output containment also compares existing
filesystem identities so spelling aliases on a case-insensitive filesystem
cannot bypass isolation. Distinct paths on a case-sensitive filesystem remain
distinct.
An ordinary request file does not own its whole parent directory: independent
outputs may share that parent. Explicit input tasks, selected frame directories
and registered C job trees do have directory ownership. Resolving a location
does not require a pending execution to have produced a result; its accepted
research records can still be exported if that execution becomes unavailable.
Retained-evidence isolation is separate from execution within a C job: its
frozen input and writable work directories have their existing separate roles.
The stage still writes its own outputs and validates its selected inputs.
When a calculation consumes frozen C inputs, protect the complete `input/`
and `source/` directories and retain that job's writable `work/`. Its execution
boundary ends at that C job even when the pool is hosted inside an invocation;
it must not inherit a blanket prohibition on its own work directory. Consuming
retained C output for an independent task or export protects the entire producer.

A C job becomes a location dependency when accepted for submission or
reconnection, including while prepared, queued, running or pending collection.
Registering its location does not accept its output. Collection retains its
existing checks and scientific accounting. The mutable C connection index may
be reused from an earlier invocation, but remains outside scientific data and
C job directories. Pending-job export preserves accepted research records; it
does not relocate the job, its connection or its execution lifetime.
The exported checkpoint retains each uncollected job's original location,
including completed-but-uncollected and cancelled jobs. Repeated export and
subsequent consumers preserve that dependency until collection is recorded.
An unavailable execution does not prevent retaining its known location. If
the location has been lost, reconnect the original C execution before export;
refuse the export before creating any parent or staging directory. Collected
results and their retained source become local to the exported archive, so they
no longer require that job's original pool. A mixed research checkpoint therefore
contains independent collected evidence alongside explicit live dependencies.
Continuation validates the collected evidence through the ordinary retained
reader, then restores its accepted job/request identity without reopening the
original C execution. Only uncollected entries reconnect to C. Aggregate
inspection must therefore remain usable when a collected producer has retired,
so a different pending job can still receive its due agent review.
Restored entries report `retained_collection`, not a new live observation.
They expose the original execution's allocation, elapsed time, sampled peak
memory and sampling limitations from its existing result record. Missing
observations stay missing; a sampled peak is empirical cost evidence, not a
guaranteed requirement for a later calculation. Reading these small execution
records does not load or scan numerical states. Their repeated submit/collect
acknowledgements do not rerun computation or
rescan already accepted states. Historical execution logs are explicitly
unavailable through that restored handle. Scientific records remain readable
through the ordinary evidence interface. Corrupt retained evidence and missing
pending executions still refuse restoration. If all jobs have been collected,
an unavailable old pool is an operational observation, not loss of the accepted
results; new execution needs an available connection.
Equality of reopened scientific records alone does not establish this execution
property: qualification also exercises operations from exported checkpoints and
verifies that original jobs remain usable and independent completed results
remain usable after their original owners are unavailable.

Continuation compares the complete accepted worker checkpoint, including failed
requests, before restoring numerical evidence or transferring ownership. The
restored view must bind those same checkpoint bytes. A checkpoint containing no
new scientific result can still be newer because it records a failed attempt.
This check applies to writer handover, not to ordinary historical-result reads.

State location and intentional omission are separate from payload validation.
Metadata and memory estimates read only required array/HDF5 metadata. Actual
ED/MPS state loading checks original payload bindings once and preserves the
model, basis, dtype and sector checks. MPS loading does not rerun the estimate.
Task preparation, portable intake, reopening and export each share their file
reader through nested producer and historical-result reads, so repeated
references within that operation do not rescan the same bound state. This reuse
ends with the public operation: later operations check again, and distinct
source/destination files are checked independently. A repeated point in one
ordered ED path reuses its already selected columns without changing the path.
An independent export still validates every selected output before publication
and does not turn missing or corrupt source states into deliberate omissions.

Scientific correctness determines required execution isolation. Numerical jobs
retain independent source/input snapshots and private writable outputs; agent
invocations retain separate contexts. Compatible, stable dependency installations
may be shared. Create an independent runtime when correctness requires it,
regardless of disk savings. Private filesystem clones may reduce duplicate
storage; ordinary copies are the fallback. Neither hardlinks nor reduced
precision replace isolation. All physical numerical arrays remain `float64` or
`complex128` as required by the represented action.

Large state arrays and scientific JSON payloads deserve size/lifetime review;
small source, binding and diagnostic records should not be sacrificed to save
negligible space. Required states for convergence, finite-size comparison or
future measurements are distinct from duplicate transport copies. This boundary
adds no global garbage collector, retention scheduler, scientific stopping rule
or category/lattice-proposer storage policy.

## Separate numerical session

[`numerical_program`](../../prototype/autotqft/realization/numerical_program.py)
prepares a fresh directory containing the normalized physical `model.json`
and a numeric `policy.json`: maximum cells, solved dimension and run count, plus
the requested numerical quality tolerance. The numerical role can choose
individual instances, methods and solver options within that research budget.
The [numerical research contract](first-round-numerical-protocol.md) governs
dense/partial solving, retained-state measurements and explicit size analysis.
C executes selected experiments; it does not choose a size schedule or a
measurement sequence. Smoke controls never replace requested scientific sizes,
and computed counts do not prove scaling. These are selected operational
budgets, not lattice constraints, production defaults or acceptance thresholds
for a phase. Original source/model correspondence stays with the trusted caller.
The input loader refuses extra files, links, source metadata and non-normalized
model identifiers inside the physical model. Optional `research.json` carries
one `question`, a `resources` mapping from flat text filenames to `{kind,
text}`, and `target_answers: not_supplied`. New research accepts general
`reference` resources only. Category, physical-interpretation and target-aware
resources stay with independent comparison. The standard handoff omits this
packet and never copies category answers, proposal rhetoric or comparison
feedback into numerical access. The supplier checks the entire question and
accessible references, including indirect answers; a declaration or resource
kind cannot certify arbitrary prose. No keyword classifier is used.

Public preparation and direct worker intake enforce the same restriction on
current packets and every included historical packet. Informed or unknown
history cannot become a new research input by omitting the current packet.
Existing evidence readers still retain original `supplied` or unknown exposure
and historical resource kinds; reading evidence is not permission to disclose
it to a research agent. There is no disclosure override or later target stage.
`describe.research` records exposure, and `research_question`/
`research_resources` expose the selected general text through exact selectors.
The numerical agent develops its own explanations from H, general physics and
observations; a hypothesis establishes neither coverage, GSD nor a gap.

These three explicit study limits have distinct purposes: `max_cells` checks
geometry before expanding it, `max_dimension` bounds the actual solved space
(the selected sector when one is explicitly supplied), and `max_runs` bounds
the number of committed executable experiments. A ready experiment commits one slot
when `run` or `submit` is called; a submitted task waiting for resources retains
that slot so concurrent submissions cannot overcommit the study. Repeated
submission, reconnection and collection of the same task use no additional
slot. An experiment whose frozen preflight is unavailable can be recorded as a
nonresult without using a solve slot, including when no solve slots remain.
An attempt admitted as ready still counts if its execution later fails or
returns unavailable. `describe.experiment_budget` and `guide.experiment_budget`
derive these counts from the original experiments, runs and jobs; historical records
are not rewritten. These limits are not memory estimates. C separately
reserves memory and CPU from its execution allocation; the numerical consumer
estimates the complete planned adaptive path. An experiment may choose new initial
and maximum state counts without changing the Hamiltonian or freezing the
remaining study. A requested experiment outside these limits remains recorded
as unavailable or pending, never as evidence against the physical model.

An unchanged-model continuation may additionally contain `history.json`.
The trusted `study_handoff` preparer reopens every original numerical artifact
before constructing this closed catalogue. It preserves each frozen initial
analysis, all experiments and attempts including failures, numerical text results,
raw-array references and their bindings. Earlier history forms a checked prefix;
it is not nested repeatedly or replaced by a new summary. The numerical loader
checks model correspondence, allowed resource names, bindings and complete
attempt accounting. It exposes the original text through `history/s...` resource
views. Every study retains its original `research.json` when supplied. The
current research packet can carry scoped feedback alongside the complete
original history; it never overwrites previous observations or analyses.

The same trusted preparer can supply `history_run`, the original completed
numerical run. It reopens that run and requires the exact complete study-history
export before copying its bound arrays into an optional `frames/` input
directory. The directory admits only arrays already named by that history;
it carries no arbitrary code, path access or additional scientific context.
Original C collections and partial-spectrum archives use their existing readers.
Copying preserves original bytes and can incur additional disk I/O and storage;
it does not repeat Hamiltonian assembly, an eigensolve or producer qualification.

`describe.history` lists computed frames and whether their states were supplied.
The existing `measure`, `compare_sizes` and `compare_sectors` tools accept
`history/s0001/p0001` alongside current `p0001` identifiers. A historical ID
denotes the original experiment, basis, sector, precision and coverage. Measurements
bind the original run and spectral evidence, and a new analysis remains separate
from every frozen predecessor. A text-only archive still supports spectral
comparisons; a missing state array is an unavailable capability, never a request
to recompute it. History sources cannot be submitted or executed as new experiments.
An explicit `max_runs: 0` allocation permits analysis and measurements of retained
data with no new ED runs. A complete bound history also permits a new frozen
interpretation with no new measurement or fit. The original analyses remain
unchanged, and the new interpretation can enter comparison and later history.
An analysis with neither attempted computation, observation nor complete study
history remains invalid. Old computations remain historical attempts and are
not recounted as new runs. Historical solver settings remain readable without
becoming executable settings of the new study.

The new numerical policy is supplied by the numerical side under its allocation.
Proposer `continue` requests further investigation without selecting instances,
methods, thresholds or expected multiplicities. A changed physical model starts
a fresh study; the earlier model's evidence remains in the research episode
and is not silently attributed to the successor. A note-only revision with the
same physical view may retain original history after its own source/model checks.
History access does not supply a new eigensolve, raw-state estimator, independent
confirmation or proof of upstream blinding. The source sessions need their own
qualified access isolation. Each new analysis binds its history input and every
current attempted run; freezing remains local to that study.

DSH serves `numerical-study` alone in a fresh home/session, with its own skill
and a fixed generic task. The scientific bundle disables automatic discovery
of user/project skills and ancestor AGENTS/CLAUDE instructions. Only the
selected skill copied into that fresh home is available. Its verbs are:

The live interface calls a concrete numerical calculation an **experiment**:
`create_experiment` returns `experiment_id`; `run`, `submit`, measurements and
comparisons select it through `experiment_id` or `experiment_ids`. A scan returns
`experiments` and `experiment_count`. MPS references and ordered transport/grid
inputs use `initial_experiment_id`, `orthogonal_experiment_ids`,
`candidate_experiment_ids`, `other_experiment_id`, `path_experiment_ids` and
`grid_experiment_ids`. These identify the existing calculation, not a new state
or research-strategy object. Selecting an ED state also requires its retained
column/subspace. The C `job` identifies execution separately.

The retained evidence format keeps its original `plan`/`plans` fields, `plans/`
paths and opaque `pNNNN` IDs. The numerical tool boundary exposes the current
names; `read` returns original artifact bytes. No archive is rewritten, no new
ID namespace is introduced, and the old tool/argument names are not live aliases.
This tool-argument migration does not rename the already prepared physical
parameter and operator identifiers. This preserves current
history and C-result consumers without a second archive format or migration.

| Verb | Responsibility |
| --- | --- |
| `describe` | List the physical inputs, operational policy and actual consumer capability |
| `read` | Read only a text catalogue entry, with pagination; never follow file paths, URIs or references |
| `guide` | List the retained attempts and available research operations |
| `create_experiment` | Freeze one instance, method, solver allocation and rationale |
| `run` | Execute one bounded dense or partial experiment; retain original arrays, quality, costs and prefix evidence |
| `submit` | Prepare/submit one selected experiment to C, or reconcile its existing identity |
| `inspect`, `progress`, `control`, `collect` | Observe, explicitly intervene in, and reopen known C jobs; no scientific judgment or research scheduling |
| `measure` | Reuse retained frames for selected states, local/region distinguishability, ordered products, EE/ES, finite TEE, MES, two/three-cut overlaps and conditional modular candidates, explicit physical actions or discrete subspace transport; retain source uncertainty and failures |
| `compare_sizes` | Freeze an explicit comparable size series, preserving missing sizes and candidates; fit only declared models, coordinates, ranges and remainder assumptions |
| `compare_sectors` | Combine retained spectra of one Hamiltonian using exact charge dimensions and scoped prefix/exterior evidence; preserve unresolved sectors and distinguish index/count checks from empirical support |
| `analyze` | Freeze the numerical interpretation with all attempts, measurements and size analyses; close further mutation |

Measurements declare one source: `experiment_id` for one ED/MPS run,
`sector_analysis` for a compared ED union, `candidate_experiment_ids` for an ordered
MPS span, or `mes_bases` for retained MES reuse. Union and MPS-span requests
do not repeat an anchor create_experiment. MES references supply the original frame,
candidate order, source count and cycles; the caller selects the basis and
column order without repeating an experiment, union, candidates or `qs`. Physical
actions, cycle actions and framing still require their explicit declaration.
Original records with redundant selectors remain readable as historical
evidence; the current producer does not create that ambiguity.

Plans cannot change local operators or interaction definitions. New microscopic
proposals return to the proposal side. Further numerical experiments or execution
after analysis freezes require a fresh session. A completed host turn without
a computed result or frozen analysis does not complete a numerical study.
Text reads return at most 8,000 characters per page, even for a larger request,
with the actual `next_offset` and total length. This prevents the pinned host
from replacing a large read with an inaccessible filesystem-spill preview;
following the offsets preserves access to the complete resource.

`dense_reference` is the existing finite-space consumer, now callable through
this live role. Its mathematical scope is unchanged: complete unreduced finite
tensor products, exact finite-H Hermiticity, real/complex double conversion, NumPy `eigh`
and full-eigenbasis quality checks. All prefix splittings and exterior gaps are
reported without selecting a target rank. New dense experiments freeze the effective
subspace tolerance. Their prefix catalogue reuses retained residuals,
conversion, orthogonality and covered gaps to estimate state leakage; a complete
full-rank frame spans the whole finite space without needing an exterior gap.
Old catalogues lacking an explicit precision policy remain unassessed and
reproduce unchanged. Error margins are floating-point diagnostics, not rigorous
interval certificates. Independent `measure` calls
reuse retained states for parity-even onsite/pair probes and bounded-region
distinguishability, explicitly ordered
products (including strings, loops and odd-odd correlations), and ordinary
EE/ES. Explicit orthonormal `state_coefficients` may select coherent combinations
inside one source prefix. TEE uses three explicit disjoint elementary regions
and a KP/LW construction; MES uses one cut and declared optimizer starts/seed.
Both reuse the same physical Schmidt convention. A finite TEE combination is
not a thermodynamic gamma, and MES optimizer convergence is not a completeness
or topological-order certificate. ED and MPS TEE records retain the measured
entropy terms and their finite combination. Target comparisons report the
predicted value and measured difference; they do not require a supplied state
trace-distance bound or label agreement using an entropy-continuity allowance.
State and measurement refinement, region geometry and size dependence inform
the physical interpretation. Native-MPS chain-prefix diagnostics use
native QR/SVD on a copy before reading Schmidt values: an active mixer can
leave a noncanonical returned state. This also applies to historical MPS
archives, preserving the original state and its convergence diagnostics.
`modular_s` reads two or three retained MES
measurements from the same span, with explicit branch/column selection and
oriented cycle conventions. This step uses saved coefficient matrices and,
for MPS, their consistent normalized-candidate Gram metric, without loading
states or repeating contractions. Missing historical metrics remain an
explicit unavailable result; incompatible coordinates or metrics are refused.
Physical-action projections still contract the actual states and operators.
Two-cut results retain the raw and conditionally
phase-fixed overlap with `S: null`: independent label permutations, the
vacuum/Abelian anchor and the cut interpretation remain unresolved.
`mapping_class` applies submitted parity-even unitary gates and factor
permutations, retaining the declared action or generator-product label,
cycle matrix, framing, phase and subspace leakage. Compressed frames support
physical factor permutations with fermionic signs and the full transformed
support; arbitrary local gates are not projected into a sector. A circuit
label does not prove its physical interpretation. Measurements describe requested returned
prefixes without certifying ground-manifold completeness, and bind original
spectral uncertainty and every contributing MES measurement.
Finite-size MES overlap remains measured data. Candidate bases retain their
Gram matrices, independence and repeat-discovery evidence; more isolated minima
than the span dimension produce multiple candidate bases. Three-cut S labels
finite-overlap estimates and retains overlap conditioning, unitarity and
symmetry errors. An unresolved inversion returns no S matrix.
Mapping-class projections distinguish finite MES overlap from rank loss,
normalization/Gram changes and actual subspace leakage. A preserved full-rank
span with normalized, nonorthogonal columns yields a finite-overlap estimate,
not a failed physical action or exact modular-data acceptance. Original columns,
raw overlaps and conditional vacuum choices remain unchanged.
For native MPS overlaps, cancellation in the squared leakage calculation may
leave a requested preservation check unresolved. `unresolved_projection_precision`
distinguishes that case from detected leakage; the floating lower/upper
estimates and raw action remain visible. It neither mandates another state
solve nor silently qualifies the modular interpretation.
For result inspection, `read.json_path` selects exact object keys and array
indices within one retained JSON resource. Pagination then covers that complete
selected value, retaining the original resource binding. This avoids scanning
long native iteration histories to find final quality, spectrum or costs;
whole-resource reads remain unchanged.
New measurement records carry `spectral_evidence_reference` to their own run's
original prefix file instead of repeating the entire spectrum/prefix view.
The source run also binds the original summary and array archive. Every
competing prefix, failure and uncertainty remains available in the same
catalogue; no target-conditioned subset or replacement assessment is created.
Reopening checks the measurement's experiment and exact spectral reference.
Historical inline `spectral_evidence` stays unchanged and readable. Comparison
uses the existing `handoff.json` numerical-resource map to find the referenced
bytes under its own read identifiers; study history retains original bytes.
Size comparisons also retain compact historical prefix catalogues: original
diagnostic margins and exterior coverage survive, while unrecorded heuristic
selection and prefix-basis metadata remain unknown. Coverage may come from
the bound original summary. Reading older data does not create a current
subspace-precision assessment, re-screen its spectrum or promote a smoke experiment
into a scientific size series.

ED can screen candidates before larger calculations without deciding a
thermodynamic phase at every accessible size. The initial numerical task
uses the physical input without supplied target answers; hypotheses develop
from the Hamiltonian and observed evidence. After its evidence freezes,
`target-comparison.compare_quantity`
can test a conditional closed-surface multiplicity on either an original
prefix catalogue or an original size analysis. It reports the proposed
prefix's internal splitting, exterior gap, ordered-spectrum support and state
precision separately. Every size in the selected study survives, including
unavailable instances; original competing prefixes remain bound. A size view
adds no fit or assumption equating different aspect ratios or boundaries.
The `candidate_q` allocation heuristic does not decide which hypotheses
may be examined. Accurate eigenstates are required for state observables,
not for an already supported ordered-energy estimate.

Target information supplies the separate comparison question and conditional predictions.
It does not establish spectral completeness or justify selecting favorable sizes.
A finite positive gap, missing spectrum, failed allocation heuristic or
requested multiplicity alone neither accepts nor rejects a TQFT candidate.
Further computation runs through a new numerical context with explicit inputs
and a separate analysis. Same-model data can be reused through `study_history`;
`blind_history` refuses supplied or undeclared packet exposure, while retaining general research explicitly declared without target answers. The frozen comparison
itself has no execution tool. No category or study prediction enters the
physical lattice contract.

The predicted TQFT state-space dimension is conditional on the physical regime,
surface and boundary/defect assumptions. It is not a demand for an exactly
degenerate finite-size ground level. For a proposed `q`, compare internal
splitting, isolation above the whole `q`-state subspace and their uncertainty
across physically comparable sizes. A larger isolated band can include ordinary
excitations; a smaller finite-size cluster need not identify another category.
Neither the largest returned spacing nor a single heuristic cutoff chooses GSD.
The category does not determine the microscopic gap scale or crossover length.
Those require model-specific evidence or explicitly stated physical assumptions,
so supplying the expected multiplicity alone cannot fix a finite-size fit.

For the present ED-before-larger-method scope, use the existing boundaries:

| Stage | Use of category information | Output and authority |
| --- | --- | --- |
| Initial numerical planning and analysis | Use the physical model, general knowledge, resource allocation and eligible original history; no supplied target answers | Competing finite subspaces, spectral/precision evidence and unresolved size dependence |
| Frozen conditional comparison | Use the predictions and assumptions relevant to the selected question; full category data remain available for correspondence questions | Evidence about each tested hypothesis, with the original observations unchanged |
| Further numerical research | Preserve eligible original numerical evidence through same-model continuation, without supplied target answers | New observations and agent-developed hypotheses; requested state count cannot establish achieved coverage or GSD |
| Decision about further research | The lattice proposer receives both the original numerical findings and separate comparison | Continue, revise, pause or stop the scoped research; inconclusive ED is neither automatic rejection nor an obligation to run a larger method |

These are context and evidence boundaries, not additional schedulers or a fixed
numerical scoring policy. Every targeted study preserves coverage,
precision and competing explanations instead of stopping when the expected
number of states appears. Larger-method planning remains numerical ownership;
usefulness for further investigation is distinct from TQFT identification.

With the optional numerical `low_energy` policy, the same role also uses the
qualified matrix-free D consumer. Compatible complete dense pilots can inform
its allocation; they are not a mandatory execution stage. Numerical policy
owns pilot compatibility, initial/max windows, solver allocations and any
explicit permission for empirical-subspace probes. The original D archive and
all failed attempts survive collection, frozen analysis and study history;
the role never relabels a partial frame as a complete spectrum. See the
[pilot connection](first-round-numerical-protocol.md#small-full-spectra-as-pilot-studies).
Explicit `compare_sizes` supports conditional scaling with declared models
and error assumptions. Unbounded-boson projection is deferred. Public discrete
subspace transport consumes retained frames on a supplied path with explicit
endpoint identification and original gap/state-quality evidence. Its
[contract](first-round-numerical-protocol.md#conditional-quantities) separates
the computed holonomy from path convergence, isolation between samples and a
physical modular interpretation. General adiabatic Dehn-twist qualification
and chiral measurements remain open. Conditional
modular kernels, public measurements and finite physical controls are recorded in the
[measurement implementation report](../reports/numerical-foundations-and-topological-measurements-2026-09-12.md).
The iterative route retains per-prefix subspace, exterior and
interval-count evidence. Its adaptive fallback and count budgets are owned by
the [D solver contract](first-round-numerical-protocol.md#adaptive-solver-and-candidate-evidence).
Applicable exact interval counts plus numerical subspace checks do not imply
coverage of every returned index or an exact ground-state degeneracy.

The actual CLI composition control checks fresh skills/context, denial of
other-role and filesystem tools, catalogue traversal and indirect-reference
refusals, real numerical execution, and immutable initial analysis. Target and
source canaries placed outside the catalogue do not enter the exported session.
An intentionally unsafe test overlay restores the native ambient loaders and
does expose the synthetic canary, checking that the detector is effective.
This qualifies the declared model-facing tool boundary with trusted host code;
it does not isolate a malicious host plugin or arbitrary user-written program
at the OS level. Such execution would require additional isolation before being
enabled. Model recognition from physical data remains possible.

Requests and observations use catalogue resource IDs relative to `numerical/`
inside the run root. The host records `numerical_study` separately from category
validation and lattice proposal. Initial analysis has no scientific admission
authority. See [operating instructions](../INSTALL_AND_OPERATE.md#independent-numerical-session).
