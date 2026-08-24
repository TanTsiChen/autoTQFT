"""Authority-free activation review for partial-canonical L0 pruning.

This module joins the frozen complete ranks-two-through-seven differential,
the rank-independent Lean theorem, and the exact Julia candidate source.  It
executes the pinned Lean kernel before emitting a review document.  The
document is ready for human review but cannot activate the candidate or grant
scientific, exhaustion, release, writer, or product authority.
"""
module L0PartialCanonicalPruningActivationReview

import SHA

using ..CanonicalIdentity: canonical_json, canonical_bytes
using ..L0PartialCanonicalPruningQualification

export build_review, validate_review, REVIEW_SCHEMA

const REVIEW_SCHEMA =
    "l0-partial-canonical-pruning-activation-review@v1-candidate"
const REVIEW_ID_PREFIX =
    "l0-partial-canonical-pruning-activation-review-sha256-"
const REPO = normpath(joinpath(@__DIR__, "..", "..", ".."))
const QUALIFICATION_PATH = joinpath(
    REPO, "prototype",
    "l0_partial_canonical_pruning_qualification_v1_candidate.json")
const QUALIFICATION_ID =
    "l0-partial-canonical-pruning-qualification-sha256-" *
    "a374343f9907304f1ad40710042fc8a65ec32ab2dd6d5bfd51106375cbbd5558"
const QUALIFICATION_SHA256 =
    "d0008b80376b458c40a5f72cebc99a93d3b1d6ac0b6415fc099652fabbe0d5cf"
const LEAN_VERSION = "4.32.0"
const FORMAL_FILES = [
    (
        "prototype/lean/PartialCanonical.lean",
        joinpath(REPO, "prototype", "lean", "PartialCanonical.lean"),
    ),
    (
        "prototype/lean/lean-toolchain",
        joinpath(REPO, "prototype", "lean", "lean-toolchain"),
    ),
    (
        "prototype/lean/lakefile.toml",
        joinpath(REPO, "prototype", "lean", "lakefile.toml"),
    ),
]
const IMPLEMENTATION_FILES = [
    (
        "prototype/jl/src/L0PartialCanonicalPruningCandidate.jl",
        joinpath(@__DIR__, "L0PartialCanonicalPruningCandidate.jl"),
    ),
    (
        "prototype/jl/src/L0PartialCanonicalPruningQualification.jl",
        joinpath(@__DIR__, "L0PartialCanonicalPruningQualification.jl"),
    ),
    (
        "prototype/jl/src/L0PartialCanonicalPruningActivationReview.jl",
        @__FILE__,
    ),
    (
        "prototype/jl/l0_partial_canonical_pruning_activation_review.jl",
        normpath(joinpath(
            @__DIR__, "..",
            "l0_partial_canonical_pruning_activation_review.jl")),
    ),
    (
        "prototype/schemas/l0_partial_canonical_pruning_activation_review_v1_candidate.schema.json",
        normpath(joinpath(
            @__DIR__, "..", "..", "schemas",
            "l0_partial_canonical_pruning_activation_review_v1_candidate.schema.json")),
    ),
]
const FALSE_AUTHORITIES = Dict{String,Any}(
    "scientific_authority" => false,
    "exhaustion_authority" => false,
    "release_authority" => false,
    "activation_authority" => false,
    "writer_authority" => false,
    "product_authority" => false,
    "resume_authority" => false,
    "standalone_authority" => false,
)
const IMPLEMENTATION_MAPPING = Dict{String,Any}(
    "unknown_value" => -1,
    "zero_value" => 0,
    "one_value" => 1,
    "unknown_earlier_coordinate_action" => "FAIL_OPEN_KEEP",
    "current_less_than_relabel_action" => "KEEP",
    "current_greater_than_relabel_action" => "PRUNE",
    "lexical_source" => "plan.lexical_indices",
    "relabelled_source" => "plan.relabelled_indices",
    "formal_theorem_rank_independent" => true,
)
const REVIEW_STATE = Dict{String,Any}(
    "complete_finite_differential_reopened" => true,
    "rank_independent_formal_kernel_typechecked" => true,
    "implementation_mapping_declared" => true,
    "human_scientific_review_recorded" => false,
    "ready_for_human_review" => true,
    "candidate_activated" => false,
)

struct ActivationReviewError <: Exception
    message::String
end
Base.showerror(io::IO, error::ActivationReviewError) = print(io, error.message)

reject(message) = throw(ActivationReviewError(message))
_sha256(bytes) = SHA.bytes2hex(SHA.sha256(bytes))

function _binding(label, path)
    bytes = try
        read(path)
    catch error
        reject("activation-review source is unavailable: " * sprint(showerror, error))
    end
    Dict{String,Any}(
        "path" => label,
        "byte_count" => length(bytes),
        "sha256" => _sha256(bytes),
    )
end

_formal_bindings() = [_binding(label, path) for (label, path) in FORMAL_FILES]
_implementation_bindings() = [
    _binding(label, path) for (label, path) in IMPLEMENTATION_FILES]

function _exact_lean(path::AbstractString)
    selected = abspath(String(path))
    ispath(selected) && isfile(selected) && !islink(selected) ||
        reject("activation review requires one exact regular Lean executable")
    realpath(selected) == selected ||
        reject("activation review Lean executable contains a symbolic link")
    selected
end

function _run_lean(lean_path)
    lean = _exact_lean(lean_path)
    environment = Dict{String,String}(
        "PATH" => "/usr/bin:/bin",
        "LANG" => "C",
        "LC_ALL" => "C",
    )
    version_stdout = IOBuffer()
    version_stderr = IOBuffer()
    try
        run(pipeline(
            setenv(Cmd([lean, "--version"]), environment),
            stdout=version_stdout, stderr=version_stderr))
    catch error
        reject("pinned Lean version observation failed: " * sprint(showerror, error))
    end
    version = strip(String(take!(version_stdout)))
    isempty(take!(version_stderr)) ||
        reject("pinned Lean version wrote unexpected stderr")
    occursin("Lean (version " * LEAN_VERSION * ",", version) ||
        reject("activation review is using the wrong Lean version")

    proof_stdout = IOBuffer()
    proof_stderr = IOBuffer()
    try
        run(pipeline(
            setenv(Cmd([lean, FORMAL_FILES[1][2]]), environment),
            stdout=proof_stdout, stderr=proof_stderr))
    catch error
        reject("partial-canonical formal kernel did not typecheck: " *
               sprint(showerror, error))
    end
    isempty(take!(proof_stdout)) && isempty(take!(proof_stderr)) ||
        reject("partial-canonical formal kernel produced unexpected output")
    Dict{String,Any}(
        "implementation" => "Lean",
        "version" => LEAN_VERSION,
        "version_observation" => version,
        "executable_sha256" => _sha256(read(lean)),
        "theorem_names" => Any[
            "AutoTQFT.firstGreaterAt_excludes_every_completion",
            "AutoTQFT.firstGreaterAt_not_canonical",
        ],
        "typecheck_exit_zero" => true,
        "typecheck_stdout_empty" => true,
        "typecheck_stderr_empty" => true,
    )
end

function _qualification_reference()
    raw = read(QUALIFICATION_PATH)
    _sha256(raw) == QUALIFICATION_SHA256 ||
        reject("frozen partial-canonical qualification bytes changed")
    qualification = load_qualification(QUALIFICATION_PATH)
    qualification["qualification_id"] == QUALIFICATION_ID ||
        reject("frozen partial-canonical qualification identity changed")
    qualification["body"]["qualification"][
        "partial_canonical_rule_qualified"] === true ||
        reject("frozen partial-canonical qualification is not positive")
    qualification["body"]["qualification"]["candidate_activated"] === false ||
        reject("frozen qualification unexpectedly activates the candidate")
    Dict{String,Any}(
        "schema" => qualification["schema"],
        "qualification_id" => qualification["qualification_id"],
        "byte_count" => length(raw),
        "sha256" => _sha256(raw),
        "qualified_ranks" => qualification["body"]["qualified_ranks"],
        "accepted_ring_count" => qualification["body"]["aggregate"][
            "accepted_ring_count"],
        "baseline_nodes" => qualification["body"]["aggregate"][
            "baseline_nodes"],
        "candidate_nodes" => qualification["body"]["aggregate"][
            "candidate_nodes"],
        "canonical_prunes" => qualification["body"]["aggregate"][
            "canonical_prunes"],
    )
end

function _body(code_snapshot, lean_path)
    Dict{String,Any}(
        "code_snapshot" => String(code_snapshot),
        "qualification" => _qualification_reference(),
        "formal_source_bindings" => _formal_bindings(),
        "implementation_source_bindings" => _implementation_bindings(),
        "formal_execution" => _run_lean(lean_path),
        "implementation_mapping" => deepcopy(IMPLEMENTATION_MAPPING),
        "review_state" => deepcopy(REVIEW_STATE),
        "authorities" => deepcopy(FALSE_AUTHORITIES),
    )
end

function build_review(
        code_snapshot::AbstractString, lean_path::AbstractString)
    snapshot = String(code_snapshot)
    occursin(r"\A(?:[0-9a-f]{40}|[0-9a-f]{64})\z", snapshot) ||
        reject("activation review requires a full code snapshot digest")
    body = _body(snapshot, lean_path)
    document = Dict{String,Any}(
        "schema" => REVIEW_SCHEMA,
        "review_id" => REVIEW_ID_PREFIX * _sha256(canonical_bytes(body)),
        "body" => body,
    )
    validate_review(document)
end

function validate_review(document)
    document isa AbstractDict &&
        Set(keys(document)) == Set(["schema", "review_id", "body"]) ||
        reject("activation review has an invalid top-level shape")
    document["schema"] == REVIEW_SCHEMA ||
        reject("activation review schema differs")
    body = document["body"]
    body isa AbstractDict && Set(keys(body)) == Set([
        "code_snapshot", "qualification", "formal_source_bindings",
        "implementation_source_bindings", "formal_execution",
        "implementation_mapping", "review_state", "authorities",
    ]) || reject("activation review body shape differs")
    body["qualification"] == _qualification_reference() ||
        reject("activation review qualification differs")
    body["formal_source_bindings"] == _formal_bindings() ||
        reject("activation review formal sources differ")
    body["implementation_source_bindings"] == _implementation_bindings() ||
        reject("activation review implementation sources differ")
    body["authorities"] == FALSE_AUTHORITIES ||
        reject("activation review crossed an authority boundary")
    body["implementation_mapping"] == IMPLEMENTATION_MAPPING ||
        reject("activation review implementation mapping differs")
    body["review_state"] == REVIEW_STATE ||
        reject("activation review state differs")
    execution = body["formal_execution"]
    execution isa AbstractDict && Set(keys(execution)) == Set([
        "implementation", "version", "version_observation",
        "executable_sha256", "theorem_names", "typecheck_exit_zero",
        "typecheck_stdout_empty", "typecheck_stderr_empty",
    ]) && execution["implementation"] == "Lean" &&
        execution["version"] == LEAN_VERSION &&
        execution["version_observation"] isa AbstractString &&
        occursin("Lean (version " * LEAN_VERSION * ",",
                 execution["version_observation"]) &&
        execution["executable_sha256"] isa AbstractString &&
        occursin(r"\A[0-9a-f]{64}\z", execution["executable_sha256"]) &&
        execution["theorem_names"] == Any[
            "AutoTQFT.firstGreaterAt_excludes_every_completion",
            "AutoTQFT.firstGreaterAt_not_canonical",
        ] && execution["typecheck_exit_zero"] === true &&
        execution["typecheck_stdout_empty"] === true &&
        execution["typecheck_stderr_empty"] === true ||
        reject("activation review formal execution differs")
    document["review_id"] ==
        REVIEW_ID_PREFIX * _sha256(canonical_bytes(body)) ||
        reject("activation review identity differs")
    document
end

end
