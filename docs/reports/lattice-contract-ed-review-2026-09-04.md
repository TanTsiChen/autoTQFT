# Lattice contract and ED integration review

**Audience:** category, lattice-model, and numerical-method contributors
**Status:** dated review and provisional experiment proposal, 2026-09-04
**Purpose:** determine what the existing lattice work can contribute to the
first category-to-lattice ED study
**Scientific boundary:** [ADR 0055](../decisions/0055-category-to-lattice-research-and-incremental-ed-design.md)
and the [realization design](../design/realization-protocol.md)

## Conclusion and scope

The model definitions and several evidence-separation rules are useful inputs
to integration. A callable, qualified Hamiltonian-to-ED path is still missing.
Four reproduced defects in the experimental evidence code must be resolved
before the affected functions determine scientific acceptance. Passing the
existing structural and synthetic checks does not resolve these defects.

The reviewed source is `TanTsiChen/autoTQFT:hu/lattice-numerics-architecture` at
`8cda9f42a1b8332b2663c64b40b310a53e9949be`, confirmed against the remote
branch at review time. Every source path and line reference below refers to
that revision, including paths absent from the integration worktree.
The integration baseline is `09010fe4764658425975a3cee98497f6732a23f9`.

**Source-scope correction, 2026-09-04:** the remote check covered the upstream
repository's branch, not the latest branch in the contributor fork.
`liangdonghu/autoTQFT:hu/lattice-numerics-architecture` was subsequently
confirmed at `f76c64bd20ecd3c07d985f71fd58b497d2cf600e`, with nine follow-up
commits after fork head `3654381e`. Upstream PR #10 had imported that earlier
head as merge commit `8cda9f42`. The reviewed directories match between
`3654381e` and `8cda9f42`; comparing them with the fork tip changes 82 files
under `lattice_numerics/`.

An exact Git comparison found `lattice_contract/` and the F1–F4 function and
v2 claim-rule files unchanged, including their `HarnessTypes` dependency.
This preserves the local counterexamples' source basis; it does not establish
their reachability or handling in the added execution and reporting paths.
The fork adds method planning, runtime preparation, model acceptance,
low-energy manifold candidates, and numerical summary code that this report
has not reviewed. In particular, missing promoted ED entries must not be
equated with absence of execution through external packages or run-local
implementations. The implementation inventory and first-experiment proposal
below are historical to `8cda9f42`; review the fork delta before using them to
decide integration work.

The review follows the square-torus toric-code model through its direct
contract dependencies, implementation registries, spectrum metrics, local
projections, and claim aggregation. The two audited directories were archived
outside development worktrees; all 357 source files matched their pinned Git
blob identities after the probes. The branch was not merged or modified.
DMRG, the other built-in physical models, and the full modular extraction
pipeline remain outside this review's qualification scope.

## What is implemented

| Boundary | Evidence at the reviewed revision | Integration consequence |
|---|---|---|
| Hamiltonian semantics | The toric-code model binds the square geometry, square symmetries, and spin-one-half local space | Reuse the reviewed definitions as physical input |
| Model snapshot | `tools/model_source.jl` resolves sources and hashes the model plus its three direct contract dependencies | Reusable byte-binding mechanism; its heading/reference checks do not establish Hamiltonian conformance |
| Hamiltonian action and ED | The ED registry contains 16 `specification_only` capabilities and one experimental feasibility estimator | There is no promoted matrix-free action, sector basis, eigensolver, or reconstruction backend to connect |
| Common post-processing | The common registry contains 28 experimental and 11 specification-only entries; every one of the 29 callable entries across both registries matched its declared source hash | Callable code exists, with the defects below; a hash binds code rather than qualifying its science |
| Ground-group inference | The common `torus_ground_space_degeneracy` capability remains specification-only | `SpectrumMetrics.analyze_spectrum` consumes a supplied `q`; it does not discover the ground-group dimension |
| Toric-code smoke profile | `square_2x2_smoke.toml` selects `square_torus_three_cut_modular_s`, whose manifest declares `methods = ["dmrg"]` | The existing profile is not an executable ED calibration entry point |
| Category correspondence | The selected numerical path contains no reviewed consumer binding a verified category to numerical correspondence evidence | Select the smallest immutable theory boundary during the next increment |

Paths in this table are below `lattice_numerics/` unless otherwise stated.
The status declarations are generally candid: documents and environment files
do not pretend to provide a solver.

The toric-code definition already handles the circumference-two multigraph
correctly. Its eight edge objects at size two remain distinct even when
unordered endpoints coincide. The star/plaquette formulas, negative
coefficients for positive couplings, Pauli normalization, loop crossings, and
boundary reductions are explicit. The review found no contradiction in this
selected finite Hamiltonian. Broader geometry and symmetry qualification would
require additional cases.

## Findings that block scientific use of the affected code

### F1 — Missing coverage evidence defaults to complete

**Location:** `lattice_numerics/harness/src/campaign/SpectrumMetrics.jl:136`,
especially lines 140–144 and 176–183.

`analyze_spectrum([0.0, 10.0], [0.0, 0.0]; q=1)` returns
`coverage.complete = true`, an isolation status of `pass`, and gap 10.
No sector universe, global coverage guard, or convergence evidence was supplied.
The defaults supply empty sector lists, a true guard, and all states converged.

For the elementary counterexample `H = diag(0, 1, 10)`, the reported states
can both be exact eigenvectors while the first excluded state is missing.
The actual first gap is 1. The same reported pair is also compatible with a
missed ground-state partner in `diag(0, 0, 10)`. Residual accuracy alone
cannot establish ordering, multiplicity, or coverage.

**Required change before use:** require explicit coverage and convergence
evidence, or keep their absence unresolved. Bind any claimed indexed
eigenvalue bounds to the assumptions establishing the complete low-energy
ordering. A caller can already set the guard false, but an omitted argument
must not create positive evidence. The concrete evidence format remains open.

### F2 — Quantification loses unresolved alternatives

**Locations:** `lattice_numerics/harness/src/diagnostics/ClaimEvaluator.jl:36`
and `lattice_numerics/harness/src/diagnostics/ScopeResolver.jl:176`.

Two reproductions use actual v2 registry rules and selected eligible scopes:

- For `claim.finite_size_isolated_ground_multiplet` with `EXISTS`, one
  scope contradicts the ratio criterion and another leaves it unresolved.
  The result is `CONTRADICTED`. A negative at one scope does not settle the
  remaining existential alternative.
- For `claim.local_indistinguishability_established` with `EXACTLY_ONE`,
  one scope passes and a second is unresolved. Both scopes are selected, yet
  the result is `ESTABLISHED`. The registry requires exactly one selected
  scope; even under an exactly-one-satisfying-scope interpretation, the
  unresolved scope prevents uniqueness.

`aggregate_status` receives the quantifier but does not use it to decide
contradiction. `quantify_scopes` turns all non-established states into false,
which can make uncertainty disappear from a uniqueness decision.

**Required change before use:** preserve established, contradicted, and
unresolved possibilities through each quantifier. Check selection cardinality
separately when the registered rule requires exactly one selected scope.
Exercise mixed-status cases, empty scopes, and scope permutations using a
truth table derived from the chosen proposition.

### F3 — Solver-quality failure can refute a physical claim

**Location:**
`lattice_numerics/library/common/diagnostics/claim_registry_v2.toml:54`,
especially the `contradiction_criteria` at line 67, consumed by
`ClaimEvaluator.jl:27`.

With one eligible scope, all required criteria pass except
`spectrum.first_excluded_state_converged = FAIL`. The registered claim
“The evaluated finite size contains an isolated low-energy ground multiplet”
becomes `CONTRADICTED`. Residual-relative-to-gap and
residual-relative-to-splitting failures are also registered as contradictions.

These failures show inadequate numerical evidence, not the absence of an
isolated physical multiplet. If they conflict with an upstream validation
receipt, that conflict should invalidate the evidence rather than refute the
Hamiltonian. The distinction matters independently of F2.

**Required change before use:** keep operational state and numerical adequacy
separate from physical disagreement. Only a qualified observation that
contradicts an applicable physical prediction may supply the latter. Review
each contradiction list; the registry's existence is not sufficient
justification for its scientific rule.

### F4 — Local-projection normalization is singular at a valid zero projection

**Location:**
`lattice_numerics/harness/src/topology/LocalIndistinguishability.jl:78`,
especially lines 86–88. The result feeds the thresholdable
`local_indistinguishability.maximum_normalized_error` criterion.

The routine divides the norm of the nonscalar part of a projected operator
by the norm of that projected operator. For
`M = epsilon * diag(1, -1)`, it reports normalized error 1 for both
`epsilon = 1e-6` and `1e-12`, while exact zero reports 0.

A valid local operator can have zero projection onto the ground subspace.
The relevant exact condition permits any scalar, including zero:
`P O P = c P`. See Bravyi, Hastings, and Michalakis,
[arXiv:1001.0344v1](https://arxiv.org/abs/1001.0344v1), Section 2.2,
condition TQO-1.
`scientific-ref:Bravyi_Hastings_Michalakis_local_TQO@arxiv_1001_0344v1`

This is also visible in the finite toric-code probe: the largest absolute
nonscalar single-edge projection was about `5.2e-15`, while the largest
reported normalized error was about 1.073.

**Required change before use:** retain absolute deviations and use a declared
operator scale and numerical error budget that remain meaningful near a zero
projection. Normalization by the full local operator norm is one candidate.
The scalar-projection condition alone does not establish stability or category
identity; the cited stability result has additional hypotheses. The exact
normalization and acceptance threshold remain design choices to confirm.

## Bounded finite-model probe

A separate review program transcribed the displayed Hamiltonian for
`Lx = Ly = 2` and `J_e = J_m = 1`. It used the complete 256-dimensional
space, with no sector reduction or target-sized eigenspace request.
Kronecker products and a bit-action construction agreed entrywise.
Both constructions share the reviewed support lists, so this is an action
cross-check rather than two independent validations of a model compiler.

Exact binary support checks found four stars and four plaquettes, independent
ranks 3 and 3, the two global product identities, and the stated loop crossing
algebra. Full numerical diagonalization produced:

| Energy | Multiplicity |
|---|---:|
| -8 | 4 |
| -4 | 48 |
| 0 | 152 |
| 4 | 48 |
| 8 | 4 |

The ground-group dimension was measured from the full spectrum using the
explicit exploratory tolerance `100 * eps(Float64) * max(1, ||H||_inf)`,
approximately `1.78e-13`. The maximum eigenpair residual was about
`3.97e-14`; the observed next gap was approximately 4. These numbers are
review-probe observations, not a qualified numerical profile or a universal
threshold.

For construction context, see Kitaev,
[arXiv:quant-ph/9707021v1](https://arxiv.org/abs/quant-ph/9707021v1),
Section 1, Eqs. (1)–(2), the stabilizer relations, and the loop discussion.
The source motivates the known-model calibration; it does not validate the
transcription or numerical output.
`scientific-ref:Kitaev_toric_code@arxiv_quant_ph_9707021v1`

A separate local control pins six spins with onsite `-Z` terms and leaves
two free. It also has four ground states, but a single free-spin `Z`
has nonscalar ground-space projection of norm 1. This elementary control
shows why a measured four-dimensional low-energy group cannot alone support
the target interpretation.

All 24 single-edge Pauli operators were examined in the toric probe.
At circumference two, some two-edge supports are already noncontractible
loops; extending the local-operator family requires an explicit support
domain. No thermodynamic extrapolation, modular extraction, target receipt,
or automated model proposal was established by these probes.

## Proposed next increment for joint confirmation

**Proposed question:** can a minimal consumer faithfully encode this fixed
finite Hamiltonian, establish its full low-energy spectrum, and measure a
declared local-operator family that distinguishes it from a local-degeneracy
control, while preserving inadequate and unresolved outcomes?

| Proposed choice | Reason and confirmation boundary |
|---|---|
| A frozen verified toric-code target with explicit TQFT interpretation | Choose the actual complete theory artifact, identity scope, conventions, and public reader; the model name is not a target receipt |
| The reviewed two-by-two torus at unit couplings | Small enough to inspect every state; the probe establishes feasibility, while experiment selection remains provisional |
| Full-space dense ED for the first calibration | Gives explicit spectral coverage and a reference for later sparse methods; no new sectorization or iterative solver is required by this question |
| Explicit local terms with canonical edge labels | Reuse the physical contract; confirm the smallest executable representation without committing to a general Markdown compiler |
| Full spectrum, grouping uncertainty, and single-edge projected Pauli operators | Answer finite-system questions and expose the identified normalization problem; do not assert unique category identity |
| A local-degeneracy control plus deliberate missing-state, coefficient, and quality failures | Check both discrimination and honest failure handling; confirm precise mutations and expected scoped outcomes before implementation |
| A small reviewed output and comparison boundary | Preserve target, model, actual numerical inputs, raw observations, quality, and conclusion scope; select serialization only when this first case requires it |

Before accepting results from any reused evidence component, resolve the
corresponding F1–F4 defect and its focused counterexample. A larger numerical
study does not repair evidence logic. Geometry, language/package ownership,
concrete interfaces, final tolerances, and the control set are still subject
to confirmation under ADR 0055.

A successful calibration would qualify only the selected finite-model
measurement path. Category-conditioned proposal performance, stronger
finite-size support for the low-energy TQFT, and feedback effectiveness need
their own subsequent studies. Current order remains owned by the
[roadmap](../ROADMAP.md#parallel-category-to-lattice-development).

## Validation and reproducibility

- Julia 1.12.6, one Julia thread and one BLAS thread for numerical probes.
- All 357 archived source files matched the pinned Git blob identities.
- Every declared callable source hash in the two reviewed registries matched.
- The upstream knowledge-base validator passed: 327 numerical files,
  21 workflow manifests, and 54 JSON schemas.
- The upstream `harness/test/unit/science_modules.jl` suite passed all
  141 assertions in 13 test sets.
- Appendix A reproduced the four defects, including both quantifier cases.
  Its assertions intentionally characterize the reviewed behavior.
- Appendix B completed the finite-model and local-degeneracy controls.
- The full artifact/report integration suite was not run. JSON3 was unavailable
  in the selected runtime; no dependencies were installed. This is a limit on
  the review's coverage, not a physical conclusion.

To reproduce from a clone containing the pinned revision, create a disposable
source copy. Git initialization below is local to that copy and serves only
the upstream validator's root and file discovery.

```bash
review_dir="$(mktemp -d)"
git archive 8cda9f42a1b8332b2663c64b40b310a53e9949be lattice_contract lattice_numerics | tar -x -C "$review_dir"
git -C "$review_dir" init --quiet
julia --startup-file=no --threads=1 "$review_dir/lattice_numerics/tools/validate_knowledge_base.jl"
julia --startup-file=no --threads=1 -e 'using LinearAlgebra; BLAS.set_num_threads(1); include(ARGS[1])' "$review_dir/lattice_numerics/harness/test/unit/science_modules.jl"
```

Save the following listings outside the source copy as
`review_probes.jl` and `toric_review_probe.jl`, respectively, then run:

```bash
julia --startup-file=no --threads=1 review_probes.jl "$review_dir"
julia --startup-file=no --threads=1 toric_review_probe.jl "$review_dir"
```

### Appendix A — Evidence-function counterexamples

```julia
using LinearAlgebra, TOML, SHA
BLAS.set_num_threads(1)
const SOURCE = abspath(ARGS[1])
include(joinpath(SOURCE, "lattice_numerics/tools/model_source.jl"))
include(joinpath(SOURCE, "lattice_numerics/harness/src/campaign/SpectrumMetrics.jl"))
include(joinpath(SOURCE, "lattice_numerics/harness/src/topology/LocalIndistinguishability.jl"))
include(joinpath(SOURCE, "lattice_numerics/harness/src/diagnostics/Types.jl"))
include(joinpath(SOURCE, "lattice_numerics/harness/src/diagnostics/ScopeResolver.jl"))
include(joinpath(SOURCE, "lattice_numerics/harness/src/diagnostics/ClaimEvaluator.jl"))

for method in ("ed", "common")
    registry = TOML.parsefile(joinpath(SOURCE, "lattice_numerics/library", method, "implementations/registry.toml"))
    rows = registry["implementations"]
    statuses = sort(unique(row["status"] for row in rows))
    println("registry_", method, "=", [(status, count(row -> row["status"] == status, rows)) for status in statuses])
    for row in rows
        isempty(row["entry_point"]) && continue
        @assert bytes2hex(sha256(read(joinpath(SOURCE, row["entry_point"])))) == row["source_sha256"]
    end
end
source = ModelSource.resolve_model_source(SOURCE; kind="builtin", model_id="toric_code")
dependencies = ModelSource.discover_contract_dependencies(source.model_bytes)
@assert length(dependencies) == 3
@assert isempty(ModelSource.model_source_contract_issues(source.model_bytes, dependencies))
println("model_direct_dependencies=", length(dependencies), " structural_issues=0")

spectrum = SpectrumMetrics.analyze_spectrum([0.0, 10.0], [0.0, 0.0]; q=1)
@assert spectrum.coverage.complete
@assert spectrum.unique_ground_state_isolation.status == :pass
println("missing_coverage_evidence: complete=", spectrum.coverage.complete,
    " isolation=", spectrum.unique_ground_state_isolation.status,
    " reported_gap=", spectrum.bounds.gap, " true_gap_for_diag_0_1_10=1.0")
guarded = SpectrumMetrics.analyze_spectrum([0.0, 10.0], [0.0, 0.0]; q=1, global_guard_passed=false)
@assert !guarded.coverage.complete

for epsilon in (0.0, 1e-6, 1e-12)
    projected = LocalIndistinguishability.ProjectedOperator(
        "probe", "pauli", "one_edge", "small", 2,
        [epsilon 0.0; 0.0 -epsilon])
    metrics = LocalIndistinguishability.projection_metrics(projected)
    println("projection epsilon=", epsilon, " absolute=", metrics.deviation_norm,
        " normalized=", metrics.normalized_error)
    @assert metrics.normalized_error == (epsilon == 0 ? 0.0 : 1.0)
end

rules = TOML.parsefile(joinpath(SOURCE, "lattice_numerics/library/common/diagnostics/claim_registry_v2.toml"))["claims"]
function run_claim(id, states; role="spectrum")
    rule = only(filter(row -> row["claim_id"] == id, rules))
    scopes = Any[]
    snapshots = Any[]
    for (i, state) in enumerate(states)
        scope = "scope-$i"
        push!(scopes, Dict{String,Any}("scope_id"=>scope, "size_id"=>scope,
            "validation_ready"=>true, "validation_status"=>"PASS",
            "scientific_roles"=>[role], "ground_group_dimension"=>2))
        for criterion in rule["required_criteria"]
            status = get(state, criterion, "PASS")
            push!(snapshots, Dict{String,Any}("scope_id"=>scope,
                "criterion_id"=>criterion, "status"=>status))
        end
    end
    return ClaimEvaluator.evaluate_claim(rule, snapshots, scopes)
end
isolated = "claim.finite_size_isolated_ground_multiplet"
ratio = "spectrum.ratio_finite_size_screen"
exists = run_claim(isolated, [Dict(ratio=>"FAIL"), Dict(ratio=>"UNRESOLVED")])
@assert exists["status"] == "CONTRADICTED"
println("exists_fail_plus_unknown=", exists["status"])
quality = run_claim(isolated, [Dict("spectrum.first_excluded_state_converged"=>"FAIL")])
@assert quality["status"] == "CONTRADICTED"
println("solver_quality_failure=", quality["status"])
local_claim = run_claim("claim.local_indistinguishability_established",
    [Dict{String,String}(), Dict("local_indistinguishability.maximum_normalized_error"=>"UNRESOLVED")];
    role="competing_order")
@assert local_claim["status"] == "ESTABLISHED"
println("exactly_one_pass_plus_unknown=", local_claim["status"],
    " selected_scope_count=", length(local_claim["scope_selection_receipt"]["selected_scope_ids"]))
control = run_claim(isolated, [Dict(ratio=>"PASS"), Dict(ratio=>"UNRESOLVED")])
@assert control["status"] == "ESTABLISHED"
println("positive_existential_control=", control["status"])
println("review_reproductions=COMPLETE")
```

### Appendix B — Finite-model calibration probe

```julia
using LinearAlgebra
BLAS.set_num_threads(1)
include(joinpath(abspath(ARGS[1]), "lattice_numerics/harness/src/topology/LocalIndistinguishability.jl"))
Lx = Ly = 2
n = 2 * Lx * Ly
h(i,j) = mod(i,Lx) + Lx * mod(j,Ly)
v(i,j) = Lx * Ly + h(i,j)
stars = [[h(i,j),h(i-1,j),v(i,j),v(i,j-1)] for j in 0:Ly-1 for i in 0:Lx-1]
faces = [[h(i,j),v(i+1,j),h(i,j+1),v(i,j)] for j in 0:Ly-1 for i in 0:Lx-1]
mask(support) = foldl(xor, (1 << e for e in support); init=0)
a = mask.(stars)
b = mask.(faces)
@assert all(length(unique(s)) == 4 for s in vcat(stars,faces))
@assert all(iseven(count_ones(x & z)) for x in a for z in b)
@assert foldl(xor,a) == foldl(xor,b) == 0
function rank2(rows)
    pivots = Dict{Int,Int}()
    for raw in rows
        row = raw
        while row != 0
            p = trailing_zeros(row)
            if haskey(pivots,p)
                row = xor(row,pivots[p])
            else
                pivots[p] = row
                break
            end
        end
    end
    return length(pivots)
end
@assert rank2(a) == rank2(b) == 3
X = [0.0 1.0; 1.0 0.0]
Y = ComplexF64[0 -im; im 0]
Z = [1.0 0.0; 0.0 -1.0]
I2 = Matrix{Float64}(I,2,2)
tensor(support,op) = reduce(kron, [e in support ? op : I2 for e in n-1:-1:0])
H = -sum(tensor(s,X) for s in stars) - sum(tensor(s,Z) for s in faces)
Hbits = zeros(2^n,2^n)
for state in 0:2^n-1
    for x in a
        Hbits[xor(state,x)+1,state+1] -= 1
    end
    Hbits[state+1,state+1] -= sum(isodd(count_ones(state & z)) ? -1 : 1 for z in b)
end
@assert H == Hbits == transpose(H)
loops_z = [mask([h(i,0) for i in 0:Lx-1]), mask([v(0,j) for j in 0:Ly-1])]
loops_x = [mask([v(i,0) for i in 0:Lx-1]), mask([h(0,j) for j in 0:Ly-1])]
@assert all(iseven(count_ones(x & z)) for x in a for z in loops_z)
@assert all(iseven(count_ones(x & z)) for x in loops_x for z in b)
@assert [isodd(count_ones(x & z)) for z in loops_z, x in loops_x] == Bool[0 1; 1 0]
decomposition = eigen(Hermitian(H))
tolerance = 100 * eps(Float64) * max(1.0, opnorm(H,Inf))
q = count(e -> e - minimum(decomposition.values) <= tolerance, decomposition.values)
V = decomposition.vectors[:,1:q]
residual = maximum(norm(H*decomposition.vectors[:,i] - decomposition.values[i]*decomposition.vectors[:,i]) for i in eachindex(decomposition.values))
histogram = [(energy,count(e -> abs(e-energy) <= tolerance, decomposition.values)) for energy in sort(unique(round.(Int,decomposition.values)))]
local_absolute = Float64[]
local_relative = Float64[]
for edge in 0:n-1, op in (X,Y,Z)
    projected = V' * tensor([edge],op) * V
    metric = LocalIndistinguishability.projection_metrics(
        LocalIndistinguishability.ProjectedOperator(
            "edge-$edge","pauli","one_edge","2x2",2,projected))
    push!(local_absolute,metric.deviation_norm)
    push!(local_relative,metric.normalized_error)
end
@assert q == 4
println("geometry: edge_objects=",n," stars=",length(a)," faces=",length(b),
    " binary_ranks=",(rank2(a),rank2(b))," loop_algebra=PASS")
println("assembly_exact_agreement=",H == Hbits," full_dimension=",size(H,1))
println("spectrum_histogram=",histogram)
println("numerical_group_dimension=",q," next_gap=",decomposition.values[q+1]-decomposition.values[q],
    " max_residual=",residual," grouping_tolerance=",tolerance)
println("local_pauli_count=",length(local_absolute)," max_absolute_deviation=",maximum(local_absolute),
    " max_branch_normalized_error=",maximum(local_relative))
# Six pinned spins and two free spins: the same low-energy dimension can be local.
Hlocal = -sum(tensor([edge],Z) for edge in 0:n-3)
control = eigen(Hermitian(Hlocal))
qc = count(e -> e-minimum(control.values) <= tolerance,control.values)
W = control.vectors[:,1:qc]
local_witness = W' * tensor([n-1],Z) * W
deviation = opnorm(local_witness - tr(local_witness)/qc * Matrix{Float64}(I,qc,qc))
@assert qc == 4 && deviation == 1
println("local_degeneracy_control: q=",qc," gap=",control.values[qc+1]-control.values[qc],
    " one_edge_deviation=",deviation)
```
