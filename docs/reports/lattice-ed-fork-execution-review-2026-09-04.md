# Lattice ED execution review of the contributor fork

**Audience:** category, lattice-model, and numerical-method contributors
**Status:** dated, scoped source review and provisional integration proposal, 2026-09-04
**Purpose:** assess the contributor fork's added execution and reporting paths
before selecting the first category-to-lattice ED increment
**Scientific boundary:** [ADR 0055](../decisions/0055-category-to-lattice-research-and-incremental-ed-design.md)
and the [realization design](../design/realization-protocol.md)

## Conclusion

The fork contains useful execution planning, runtime preparation, candidate
enumeration, and reporting mechanisms. The absence of promoted eigensolver
entries does not mean it cannot run numerical calculations: external packages
and reviewed run-local implementations are explicit execution paths. Reusing
selected mechanisms is more justified than building another general framework.

Two reproduced reporting problems still weaken the scientific evidence
boundary: unresolved spectral coverage can produce a definite displayed
lowest-level multiplicity, and one passing S branch can hide an unresolved
sibling from the primary S result. The workspace cleanup policy also conflicts
with retaining successive realization studies. These are reasons to adapt
specific boundaries, not to discard the entire contribution.

This review does not qualify a category-to-lattice realization, an ED backend,
MES or modular extraction, the full acceptance driver, or the whole branch.
The next design decision remains one bounded calibration study.

## Source identity and scope

The source is the contributor fork
[`liangdonghu/autoTQFT:hu/lattice-numerics-architecture`](https://github.com/liangdonghu/autoTQFT/tree/f76c64bd20ecd3c07d985f71fd58b497d2cf600e),
at **`f76c64bd20ecd3c07d985f71fd58b497d2cf600e`**. The remote branch
was checked at the start of this review. All fork source paths below refer
to this immutable revision, not files installed in the integration worktree.

The [earlier review](lattice-contract-ed-review-2026-09-04.md) examined the
same-named upstream branch at `8cda9f42`. Its merge imported fork head
`3654381e`; the current fork contains nine subsequent commits. The two tips
have one upstream-only and nine fork-only commits, rather than a simple
ancestor relationship. Their audited directories differ in 82 files, all
under `lattice_numerics/`. The model contracts and the earlier F1–F4
function/rule files are unchanged.

Review was performed from an external archive of the two audited directories.
All 395 source files matched their pinned Git blob identities after testing.
The integration baseline was `0de2aa88`. The theory worktree, remote branches,
and fork source were not changed; only integration review documents were edited.

The bounded review follows model snapshotting, capability planning, runtime
preparation, the acceptance entry point, spectrum-to-candidate enumeration,
candidate follow-up, and numerical summary assembly/rendering/validation.
S, T, fusion, and size-series code was inspected for evidence routing and
ambiguity handling; their complete scientific algorithms were not qualified.
DMRG and the other built-in model implementations remain outside scope.

## What can be reused

Paths starting with `tools/` are relative to `lattice_numerics/`; source-module
paths are relative to `lattice_numerics/harness/src/`.

| Boundary | Current mechanism | Remaining trust obligation |
|---|---|---|
| Model input | `tools/model_source.jl` snapshots the model and directly cited contract files with byte identities | Review the actual Hamiltonian, basis, geometry, and correspondence to the target; reference validation alone does not do this |
| Method selection | `campaign/MethodPlanning.jl` generates capability-based alternatives; `campaign/Feasibility.jl` checks observables, reconstruction, resource floors, and measured smoke results | Capabilities and independent checks must be established for the chosen model and implementation |
| Runtime | `runtime/RuntimeEnvironment.jl` records native environment resolution, import checks, and a functional check; it distinguishes missing software from a scientific result | Trusted test code and a checked numerical method remain necessary; an isolated environment is not a code sandbox |
| Execution transaction | `tools/run_model_acceptance.jl` closes preflight, seals plans, runs declared smoke/target/validation/render commands, and checks output identities and hashes | Commands and scientific validators come from a reviewed request; `COMPLETED` means the declared transaction completed |
| Low-energy candidates | `campaign/LowEnergyManifoldCandidates.jl` enumerates measurable prefixes under declared policies, preserves rejected/unresolved candidates, and creates separate ground-space parents | A producer must substantiate low-energy coverage; numerical equality is not automatically exact multiplicity |
| Follow-up | `execute_candidate_branches` checks common-basis states, cuts, and resources; the summary retains results per candidate dimension | Resource and implementation failures must remain distinct from a physical failure |
| Presentation | `reporting/NumericalSummary.jl` and its renderer/validator separate finite-matrix equality, candidate manifolds, S, T, and fusion results | Fix the two findings below before using the affected presentation as scientific evidence |
| Theory boundary | No reviewed consumer in this path establishes verified-category-to-model correspondence | Select one immutable verified target and a public reader during the first calibration increment |

The ED implementation registry still has 16 specification-only entries and
one experimental entry. The common registry now has 35 experimental and 11
specification-only entries. All 36 nonempty entry-point hashes across these
registries matched source bytes. These are implementation inventory facts,
not a count of qualified numerical methods.

The fork includes an anonymous
[`planned_execution_summary.jl` integration](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_numerics/harness/test/integration/planned_execution_summary.jl):
generated numerical workers solve a small diagonal occupation model, compare
against an independent tensor-product construction, and feed production
summary entry points. This is a concrete implementation example. It was
inspected, not executed in this review, and is not a topological-model
qualification.

## Earlier findings in the new paths

| Earlier finding | Result at the fork revision | Scope of the remaining problem |
|---|---|---|
| F1: omitted coverage/convergence arguments imply success in `analyze_spectrum` | Direct counterexample still reproduces. The new candidate entry explicitly defaults missing coverage to unresolved and binds supplied controls to the spectrum | Candidate follow-up is protected against this omission. Other callers still need review, and a recorded guard Boolean is not independent proof of coverage |
| F2: quantified claims collapse unknown scopes incorrectly | Direct `EXISTS` and `EXACTLY_ONE` counterexamples still reproduce | The comprehensive claim path remains affected. The default numerical-summary path does not call `ClaimEvaluator`; N2 below is a separate ambiguity problem |
| F3: solver-quality failure becomes physical contradiction | Direct v2 claim-rule counterexample still reproduces | Applies when the comprehensive claim ledger is used. New candidate enumeration instead leaves insufficient convergence unresolved |
| F4: normalization divides by a nearly zero projected operator | Direct counterexample still reproduces | The default concise summary does not consume this local-operator diagnostic. It remains a blocker for the proposed local-indistinguishability measurement, not a demonstrated input to the new S summary |

Consequently, the earlier report's counterexamples remain valid locally,
while its implementation inventory and description of missing ground-group
inference do not describe the entire latest fork. The new candidate mechanism
is a substantive addition; it still needs coverage and multiplicity semantics
appropriate to its claims.

## N1: unresolved coverage is lost in the displayed lowest-level multiplicity

**Source:** [candidate enumeration](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_numerics/harness/src/campaign/LowEnergyManifoldCandidates.jl#L78),
[ground projection](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_numerics/harness/src/reporting/NumericalSummary.jl#L1650),
and [ground rendering](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_numerics/harness/src/reporting/NumericalSummaryRenderer.jl#L306).

The enumerator counts stored eigenvalues within the fixed equality tolerance
before checking coverage. It always writes this count to
`exact_ground_eigenspace.multiplicity`. Ground projection copies the value,
even when the size row is `UNRESOLVED`; the candidate renderer does not show
that row's status beside the multiplicity.

For `H = diag(0, 0, 10)`, retain the exact eigenpairs with energies `[0, 10]`
and omit coverage evidence. The true finite-matrix ground multiplicity is 2,
and both stored residuals are exactly zero. The candidate validator correctly
replays an unresolved candidate set, but the rendered row is:

```text
| 2 × 2 | 1 | none | not available | no eligible multi-state manifold | full diagonalization |
```

Its column is titled “Exact lowest-level multiplicity.” The introductory
qualification that it counts numerically equal eigenvalues does not identify
this row as an incomplete observation. The model also has no reportable
multi-state prefix because too few states were supplied; this is not an
exhaustive negative candidate search.
The geometry label is a rendering fixture, not a physical geometry claim
for this three-dimensional diagonal-matrix counterexample.

The control with all three eigenvalues and explicit coverage reports
multiplicity 2 and an eligible two-state candidate. Missing coverage, a false
global guard, or insufficient convergence prevents follow-up, as intended.

**Required boundary before use:** retain an observed equality count if useful,
but distinguish it from an established lowest-eigenspace multiplicity. Show
coverage and resolution beside the value, and keep incomplete candidate
searches distinguishable from completed searches with no passing candidates.
The equality/error policy must state its energy scale and solver assumptions.
This review does not select a replacement threshold or schema.

## N2: a passing S branch suppresses an unresolved sibling in the primary result

**Source:** [`project_s_for_size`](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_numerics/harness/src/reporting/NumericalSummary.jl#L549),
[`project_candidate_modular`](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_numerics/harness/src/reporting/NumericalSummary.jl#L1725),
and the [existing mixed-sibling expectations](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_numerics/harness/test/unit/numerical_summary.jl#L694).

Give one candidate ground space two S branches: A passes, while B's blind
alignment is unresolved. B alone projects as `UNRESOLVED`. Together they
project as `AVAILABLE`, quality `PASS`, with only A in `branch_ids` and
`matrix_refs`, and A's matrix as the representative. The same projection
reaches the new candidate-summary assembler.

The complete source registry and both `evaluation_refs` remain present.
This is loss of ambiguity in the primary result, not deletion of all
underlying evidence. The assembled summary also remains `PARTIAL`; the
probe does not show a global phase-identification claim.

Two passing branches correctly produce `AMBIGUOUS`. The missing case is a
passing branch alongside one that has not been decided. The existing unit
test deliberately expects both an invalid sibling and an unresolved sibling
to be hidden in the same way. This is a scientific policy problem encoded
in tests, not something that a green test run resolves.

Reporting that one validated S estimate exists can be correct. Presenting it
without the unresolved alternative is insufficient for a unique S
interpretation or downstream category comparison. T and fusion projections
already retain related uncertainty in several mixed-evidence cases.

**Required boundary before use:** preserve the unresolved sibling's identity
and state in the primary summary. A display representative may remain, with
its limited role explicit. Do not treat an unresolved alignment as a rejected
physical alternative, or infer uniqueness from the number of passing
branches. Exact representation and wording remain to be confirmed.

The reproduction uses constructed in-memory artifact/validation fixtures,
matching the assembler's caller-validated interface. It proves the projection
behavior and its use in candidate assembly. It does not exercise the complete
file/schema validation CLI or establish any physical S matrix.

## Execution and retention boundaries

The acceptance driver is a useful transaction mechanism. Inspection found
preflight closure before smoke/target launch, sealed initial and final plans,
smoke-to-target implementation/environment matching, output readback,
low-energy-spectrum method identity checks, and final rehashing. The separate
workspace owner supplies the lease. Scientific validators remain supplied
commands, so a completed transaction cannot replace Hamiltonian conformance,
spectral coverage, or target-correspondence evidence. The driver documentation
also requires every summary spectrum to be declared among required outputs;
the first concrete request needs that dependency review.

The new
[`with_fresh_workspace`](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_numerics/harness/src/runtime/WorkspaceLifecycle.jl#L204)
deletes all of `lattice_numerics/work/` once at each fresh top-level run,
before the acceptance child's preflight. Locking and path confinement
protect the deletion target but do not retain the previous run's evidence.

This behavior is intentional and covered by tests. It conflicts with our
[external-run and immutable-evidence requirements](../../AGENTS.md), and with
retaining rejected candidates, failures, and selection history across the
automated research loop. A prior export could protect a completed run, but
this entry point does not require such retention before cleanup.

**Integration requirement:** isolate disposable scratch from retained study
evidence. A new attempt must not erase another study or the history needed
to assess search bias. Whether to adapt a run-root interface or execute a
frozen worker inside a separately owned run directory remains open. This
review only ran workspace lifecycle tests in temporary fake repositories;
the wrapper was never launched against a development worktree.

The fork's Julia orchestration does not settle the integration language.
The root repository's Python control/evidence ownership remains in force.
Prefer a narrow consumed boundary; decide any exception from the actual
calibration, rather than importing or rewriting the whole harness.

## First increment to confirm

Keep the [earlier toric-code calibration proposal](lattice-contract-ed-review-2026-09-04.md)
as a candidate experiment, updated by this review:

1. Bind one actual immutable verified category and its required TQFT
   interpretation through a public reader. The concrete export and reader
   are still to be selected; no mutable theory worktree dependency is needed.
2. Review one tiny periodic Hamiltonian at a fixed parameter point. The
   existing 2-by-2 toric-code full-spectrum probe establishes feasibility,
   not a qualified target-to-model mapping or automated proposal.
3. Compare the complete spectrum, low-energy candidate inventory, and
   single-edge local-operator projections with independent Hamiltonian
   construction checks. Include the existing local-degeneracy control.
4. Include omitted-state, insufficient-convergence, and unresolved-branch
   controls. The report must preserve uncertainty and failures through the
   consumed path. Resolve F4 before treating its normalization as evidence.
5. Retain the numerical inputs, implementation identity, observations, and
   controls in a fresh external study root. Review one concrete request and
   result format before creating broader interfaces.

This provides the first honest numerical observation and assessment boundary.
It does not require S/T extraction, a general scheduler, new artifact families,
DMRG, or a finished category search. Stronger evidence for a particular TQFT,
perturbation stability, finite-size trends, and proposer feedback follow as
separate studies with their own declared claims.

## Validation and limits

All executed Julia checks used Julia 1.12.6, one Julia thread, and one BLAS
thread where applicable.

| Check | Result | What it establishes |
|---|---|---|
| Snapshot identity | 395 source blobs matched the pinned revision after testing | Reviewed bytes were not changed by probes |
| Fork knowledge-base validator | PASS: 365 indexed files, 21 workflow manifests, 59 JSON schemas | Structural consistency of the knowledge graph |
| Four existing focused unit files | PASS: 577 assertions in 23 test sets | Capability planning, method generation, workspace lifecycle, and runtime handling under their tested cases |
| New counterexamples and controls | PASS: 35 assertions in three test sets | N1/N2 reproduce, coverage guards work, and N2 is used by candidate assembly |
| Earlier evidence probes against the fork | PASS: F1–F4 and positive control reproduced; registry hashes and toric model references checked | Earlier local failures remain at this revision, with reachability qualified above |

The focused files were `capability_planning.jl`, `method_planning.jl`,
`workspace_lifecycle.jl`, and `runtime_environment.jl`, under
`lattice_numerics/harness/test/unit/`. Their runtime cases include a real
standard-library numerical subprocess and mocked package-manager cases.
No third-party package was installed.

JSON3 was unavailable in the review environment. The full harness suite,
artifact/schema CLI closure, acceptance subprocess regressions, and the
anonymous planned-execution integration were therefore not run. The
acceptance driver was reviewed statically, not certified by the 577 unit
assertions. Modular extraction, fusion reconstruction, large systems,
category correspondence, and DMRG have no qualification claim from this
review.

## Reproduction

Archive `lattice_contract/` and `lattice_numerics/` from the pinned fork
revision into `source/` beside the script below. Initialize an empty Git
repository in that archive if running the knowledge-base validator, which
uses repository discovery. Keep the archive and probes outside development
worktrees.

Run the script with:

```bash
julia --startup-file=no --threads=1 review_probes.jl
```

Run the existing focused tests from the archive with:

```bash
julia --startup-file=no --threads=1 -e '
using LinearAlgebra
BLAS.set_num_threads(1)
for file in ("capability_planning.jl", "method_planning.jl",
             "workspace_lifecycle.jl", "runtime_environment.jl")
    include(joinpath("lattice_numerics/harness/test/unit", file))
end'
julia --startup-file=no --threads=1 lattice_numerics/tools/validate_knowledge_base.jl
```

The earlier report's evidence-probe script accepts this archive as its source
argument. Its separate toric full-ED calibration was not rerun here because
the model and local-projection source are unchanged.

The following script deliberately asserts the observed defects. Passing it
reproduces this review; a corrected implementation should change the affected
expectations after scientific review. Fixture hashes bind constructed values,
not an independently validated artifact closure.


```julia
using Test, LinearAlgebra, SHA
BLAS.set_num_threads(1)

module Reviewed
const SOURCE = joinpath(@__DIR__, "source", "lattice_numerics", "harness", "src")
include(joinpath(SOURCE, "diagnostics", "Types.jl"))
include(joinpath(SOURCE, "diagnostics", "Renderer.jl"))
include(joinpath(SOURCE, "campaign", "SpectrumMetrics.jl"))
include(joinpath(SOURCE, "campaign", "LowEnergyManifoldCandidates.jl"))
include(joinpath(SOURCE, "reporting", "NumericalSummary.jl"))
include(joinpath(SOURCE, "reporting", "NumericalSummaryRenderer.jl"))
end

const C = Reviewed.LowEnergyManifoldCandidates
const S = Reviewed.NumericalSummary
const R = Reviewed.NumericalSummaryRenderer
const PREFIX = "lattice_numerics/work/review/ed/review-run/outputs"
const SNAPSHOT = repeat("a", 64)
const METHOD = Dict{String,Any}(
    "method_family_id"=>"full_diagonalization", "display_name"=>"full diagonalization",
    "representation"=>"common basis", "verified_symmetries_used"=>String[],
    "implementation_id"=>"review-worker", "environment_id"=>"review-runtime")

function artifact(type, id, data; parents=Any[])
    Dict{String,Any}("artifact_type"=>type, "schema_version"=>type, "artifact_id"=>id,
        "run_id"=>"review-run", "method"=>"ed", "status"=>"COMPLETED",
        "model_snapshot_sha256"=>SNAPSHOT, "parent_artifacts"=>parents,
        "implementation"=>Dict("implementation_id"=>"review-worker"),
        "environment"=>Dict("environment_id"=>"review-runtime"),
        "numerical_controls"=>Any[], "payloads"=>Any[], "limitations"=>String[], "data"=>data)
end
function binding(a; physical=false)
    b=Dict{String,Any}("artifact"=>a, "path"=>"$PREFIX/$(a["artifact_id"]).json",
        "sha256"=>bytes2hex(sha256(Reviewed.Renderer.canonical_json(a))))
    physical && merge!(b,Dict("size_id"=>"size-1", "L1"=>2, "L2"=>2, "N_sites"=>4,
        "size_metric_value"=>2.0, "shape_family_id"=>"square"))
    b
end
reference(a)=S.parent_reference(binding(a),"review")
function spectrum(energies; coverage=true, guard=true, converged=length(energies))
    a=artifact("low-energy-spectrum-v1","spectrum.review",Dict{String,Any}(
        "energies"=>Float64.(energies), "residuals"=>zeros(length(energies)),
        "coverage_status"=>"LOW_ENERGY_COVERED",
        "state_mappings"=>[Dict("sorted_index"=>i,"discovery_index"=>i) for i in 0:length(energies)-1]))
    a["numerical_controls"]=[
        Dict("name"=>"size_id","semantic_role"=>"physical_scope","value"=>"size-1"),
        Dict("name"=>"execution_method","semantic_role"=>"lossless_transform","value"=>METHOD)]
    coverage && push!(a["numerical_controls"],Dict("name"=>"low_energy_coverage",
        "semantic_role"=>"physical_scope","value"=>Dict{String,Any}(
            "enumerated_sectors"=>String[],"expected_sectors"=>String[],
            "global_guard_passed"=>guard,"requested_state_count"=>length(energies),
            "converged_state_count"=>converged)))
    a
end
function candidates(source)
    data=C.enumerate_low_energy_manifolds(source;size_id="size-1",
        maximum_dimension=4,execution_method=METHOD)
    candidate=C.candidate_set_envelope(data;metadata=artifact(
        "low-energy-manifold-candidates-v1","candidates.review",data),
        parent_artifacts=[reference(source)])
    @test C.validate_candidate_set(candidate,source)
    candidate
end

@testset "Coverage controls and displayed multiplicity" begin
    # Exact eigenpairs of diag(0,0,10), with one zero-energy state missing.
    H=Diagonal([0.0,0.0,10.0])
    V=Matrix{Float64}(I,3,3)[:,[1,3]]
    @test norm(H*V-V*Diagonal([0.0,10.0]))==0.0
    @test count(iszero,eigvals(H))==2
    partial=candidates(spectrum([0.0,10.0];coverage=false))
    @test !partial["data"]["enumeration_complete"]
    @test partial["data"]["outcome"]=="UNRESOLVED"
    @test isempty(partial["data"]["candidates"])
    ground=S.project_candidate_ground([binding(partial;physical=true)],Any[])
    row=only(ground["per_size"])
    @test row["status"]=="UNRESOLVED"
    @test row["exact_ground_eigenspace_multiplicity"]==1
    io=IOBuffer(); R.render_candidate_ground!(io,ground["per_size"],ground)
    markdown=String(take!(io))
    @test occursin("| 2 × 2 | 1 | none |",markdown)
    @test occursin("no eligible multi-state manifold",markdown)
    println("N1: true multiplicity=2; candidate outcome=UNRESOLVED; rendered count=1.")
    println(only(filter(line->startswith(line,"| 2 ×"),split(markdown,'\n'))))
    complete=candidates(spectrum([0.0,0.0,10.0]))
    @test complete["data"]["exact_ground_eigenspace"]["multiplicity"]==2
    @test only(complete["data"]["candidates"])["follow_up_status"]=="ELIGIBLE"
    for source in (spectrum([0.0,0.0,10.0];coverage=false),
                   spectrum([0.0,0.0,10.0];guard=false),
                   spectrum([0.0,0.0,10.0];converged=2))
        set=candidates(source)
        @test all(c->c["follow_up_status"]=="UNRESOLVED",set["data"]["candidates"])
    end
end

function s_binding(id; alignment="ALIGNED")
    matrix=Dict("real"=>[[1.0,1.0],[1.0,-1.0]]./sqrt(2.0),
        "imag"=>[[0.0,0.0],[0.0,0.0]])
    data=Dict{String,Any}(
        "branch_pair"=>Dict("branch_pair_id"=>id,"pairing_status"=>"BLIND_VALID",
            "conditioning"=>Dict("status"=>"ACCEPTABLE")),
        "matrix_records"=>Dict("blind_convention_aligned"=>Dict(
            "matrix"=>matrix,"transformation_replay_status"=>"PASS")),
        "blind_alignment_receipt"=>Dict("status"=>alignment,"alignment_replay_status"=>"PASS"),
        "quality_evaluations"=>[Dict("matrix_role"=>"blind_convention_aligned","status"=>"PASS")],
        "quality_status"=>"PASS")
    binding(artifact("modular-s-v2","modular.$id",data))
end
@testset "An unresolved S sibling disappears from the primary projection" begin
    passing=s_binding("branch-a")
    unresolved=s_binding("branch-b";alignment="UNRESOLVED")
    @test S.project_s_for_size([unresolved])["status"]=="UNRESOLVED"
    both=S.project_s_for_size([passing,unresolved])
    @test both["status"]=="AVAILABLE"
    @test both["quality_status"]=="PASS"
    @test both["branch_ids"]==["branch-a"]
    @test length(both["matrix_refs"])==1
    @test both["representative_matrix"]!==nothing
    S.evaluation_projection!(both,[passing,unresolved];observable="s")
    @test length(both["evaluation_refs"])==2
    @test both["result_state"]=="AVAILABLE"
    println("N2: PASS + UNRESOLVED -> AVAILABLE; primary branch_ids=",both["branch_ids"],
        "; evaluation_refs=",length(both["evaluation_refs"]))
    two_passing=S.project_s_for_size([passing,s_binding("branch-b")])
    @test two_passing["status"]=="AMBIGUOUS"
    @test length(two_passing["branch_ids"])==2
end

@testset "The candidate summary uses the same S projection" begin
    source=spectrum([0.0,0.0,10.0])
    set=candidates(source)
    ground=only(C.materialize_candidate_ground_spaces(set;metadata=set,
        parent_artifacts=[reference(set),reference(source)]))
    branches=[s_binding("branch-a"),s_binding("branch-b";alignment="UNRESOLVED")]
    for b in branches
        a=b["artifact"]
        a["parent_artifacts"]=[reference(ground)]
        a["data"]["branch_pair"]["common_ground_space"]=reference(ground)
        a["data"]["verlinde_branches"]=Any[]
        a["data"]["verlinde_enumeration_receipt"]=Dict("status"=>"COMPLETE","enumeration_complete"=>true)
        b["size_id"]="size-1"
        b["sha256"]=binding(a)["sha256"]
    end
    metadata=Dict("summary_id"=>"summary.review", "model_id"=>"review-model",
        "model_snapshot_sha256"=>SNAPSHOT,"run_or_campaign_ids"=>["review-run"],
        "system_sizes"=>["size-1"])
    @test_throws ErrorException S.assemble_numerical_validation_summary(metadata;
        candidate_manifold_sets=[binding(set;physical=true)],
        candidate_ground_spaces=[binding(ground)],modular_s=branches)
    # This is a constructed API fixture, not an executed scientific validation.
    parents=[reference(set),reference(ground),[S.parent_reference(b,"S branch") for b in branches]...]
    receipt=artifact("validation-report-v1","validation.review",Dict{String,Any}(
        "outcome"=>"PASS","checks"=>Any[],"cross_file_checks_passed"=>true);parents)
    summary=S.assemble_numerical_validation_summary(metadata;
        candidate_manifold_sets=[binding(set;physical=true)],
        candidate_ground_spaces=[binding(ground)],modular_s=branches,
        evidence_validation=binding(receipt))
    result=only(only(summary["modular_data"]["per_size"])["candidate_manifold_results"])["s"]
    @test result["status"]=="AVAILABLE"
    @test result["branch_ids"]==["branch-a"]
    @test length(result["evaluation_refs"])==2
    @test summary["generation_status"]=="PARTIAL"
    println("N2 reaches candidate-summary assembly; overall summary remains PARTIAL.")
end
```
