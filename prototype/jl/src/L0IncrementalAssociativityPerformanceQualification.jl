"""Current-byte performance qualification for incremental L0 associativity.

The qualification consumes one fixed, already completed rank-eight subtree
from the durable partial-canonical campaign.  It reopens the exact historical
plan, index, replay, and subtree bytes without reminting that historical plan
from current source, then evaluates the selected subtree once with the
qualified partial-canonical baseline and once with the incremental candidate.
Complete search state, persisted counters, and retained rings must agree
before a timing observation can be serialized.

Timing is operational evidence.  The document does not activate the
candidate and grants no scientific, exhaustion, release, resume, or writer
authority.
"""
module L0IncrementalAssociativityPerformanceQualification

import SHA

using ..CanonicalIdentity: canonical_bytes, canonical_json
using ..L0PartialCanonicalPruningCandidate
using ..L0IncrementalAssociativityCandidate
using ..L0IncrementalAssociativityQualification
using ..L0PartialCanonicalExhaustionCandidate

export build_performance_qualification,
       validate_performance_qualification,
       load_performance_qualification,
       compare_subtree,
       PERFORMANCE_SCHEMA,
       FALSE_AUTHORITIES

const PERFORMANCE_SCHEMA =
    "l0-incremental-associativity-performance-qualification@v1-candidate"
const PERFORMANCE_ID_PREFIX =
    "l0-incremental-associativity-performance-qualification-sha256-"
const REPO = normpath(joinpath(@__DIR__, "..", "..", ".."))
const QUALIFICATION_PATH = joinpath(
    REPO, "prototype",
    "l0_incremental_associativity_qualification_v1_candidate.json")
const QUALIFICATION_ID =
    "l0-incremental-associativity-qualification-sha256-" *
    "cfc91051f7f6b9d131a0012ddc625daa7de751398bb0642143f6a4011b17f447"
const QUALIFICATION_SHA256 =
    "6b331ac5ac63c25a589eabfbe11b0db8b05fbf2bd3a80b5cd9836a1daf85ff71"
const INPUT_REPLAY_SHA256 =
    "f176610847b2ac11161a3d1a2f187df701a5e56b8e02ed981b8938d207a06bdd"
const INPUT_PLAN_FILE_SHA256 =
    "655670295d783083b95b70ec23116b6ea84e8e8fabbf0444bdf73c5ea85ee942"
const INPUT_INDEX_FILE_SHA256 =
    "016231a99f3c1aeff89ef38a38dec2ed696d5e6effb4ff5d43659e74220f71f8"
const INPUT_REPLAY_RING_DIGEST =
    "88042ffe6031030870f45864dd360022b17c4719f24f188f66ce64e496b6352f"
const INPUT_PLAN_ID =
    "L0PC2P-sha256-ba8f647112654155f4f0c3c516a636d571e38f674801327017275aaedfb659ab"
const INPUT_PLAN_SHA256 =
    "ba8f647112654155f4f0c3c516a636d571e38f674801327017275aaedfb659ab"
const INPUT_CODE_SNAPSHOT = "15dc01f0616836c31e78e9cbafe4f4ad9e9f368c"
const TARGET_ARTIFACT = "subtrees/layout-0001/subtree-00000007.json"
const TARGET_SUBTREE_ID =
    "L0PC2S-sha256-5c9ac339a2325913e956a59efc2afef68ecb23ab73a9b83cbef6b51e2bf27e65"
const TARGET_ARTIFACT_SHA256 =
    "ac81c221138b0fa22a5f79e75a89f66c10fc83f3b549f6400a2da4c23a1ab784"

const FALSE_AUTHORITIES = Dict{String,Any}(
    "scientific_authority" => false,
    "exhaustion_authority" => false,
    "release_authority" => false,
    "activation_authority" => false,
    "performance_activation_authority" => false,
    "writer_authority" => false,
    "product_authority" => false,
    "resume_authority" => false,
    "standalone_authority" => false,
)

const SOURCE_FILES = [
    (
        "prototype/jl/src/CanonicalIdentity.jl",
        joinpath(@__DIR__, "CanonicalIdentity.jl"),
    ),
    (
        "prototype/jl/src/Enumerate.jl",
        joinpath(@__DIR__, "Enumerate.jl"),
    ),
    (
        "prototype/jl/src/Verify.jl",
        joinpath(@__DIR__, "Verify.jl"),
    ),
    (
        "prototype/jl/src/L0Exhaustion.jl",
        joinpath(@__DIR__, "L0Exhaustion.jl"),
    ),
    (
        "prototype/jl/src/L0PartialCanonicalPruningCandidate.jl",
        joinpath(@__DIR__, "L0PartialCanonicalPruningCandidate.jl"),
    ),
    (
        "prototype/jl/src/L0PartialCanonicalExhaustionCandidate.jl",
        joinpath(@__DIR__, "L0PartialCanonicalExhaustionCandidate.jl"),
    ),
    (
        "prototype/jl/src/L0IncrementalAssociativityCandidate.jl",
        joinpath(@__DIR__, "L0IncrementalAssociativityCandidate.jl"),
    ),
    (
        "prototype/jl/src/L0PartialCanonicalPruningQualification.jl",
        joinpath(@__DIR__, "L0PartialCanonicalPruningQualification.jl"),
    ),
    (
        "prototype/jl/src/L0IncrementalAssociativityQualification.jl",
        joinpath(@__DIR__, "L0IncrementalAssociativityQualification.jl"),
    ),
    (
        "prototype/jl/src/L0IncrementalAssociativityPerformanceQualification.jl",
        @__FILE__,
    ),
    (
        "prototype/jl/l0_incremental_associativity_performance_qualification.jl",
        normpath(joinpath(
            @__DIR__, "..",
            "l0_incremental_associativity_performance_qualification.jl")),
    ),
    (
        "prototype/schemas/l0_incremental_associativity_performance_qualification_v1_candidate.schema.json",
        normpath(joinpath(
            @__DIR__, "..", "..", "schemas",
            "l0_incremental_associativity_performance_qualification_v1_candidate.schema.json")),
    ),
    (
        "prototype/jl/Project.toml",
        normpath(joinpath(@__DIR__, "..", "Project.toml")),
    ),
    (
        "prototype/jl/Manifest.toml",
        normpath(joinpath(@__DIR__, "..", "Manifest.toml")),
    ),
]

struct PerformanceQualificationError <: Exception
    message::String
end
Base.showerror(io::IO, error::PerformanceQualificationError) =
    print(io, error.message)

reject(message) = throw(PerformanceQualificationError(message))
_sha256(bytes) = SHA.bytes2hex(SHA.sha256(bytes))

function _strict_keys(value, expected, label)
    value isa AbstractDict && Set(keys(value)) == Set(expected) ||
        reject(label * " has an invalid field set")
    value
end

function _binding(label, path)
    raw = try
        read(path)
    catch error
        reject("performance source is unavailable: " * sprint(showerror, error))
    end
    Dict{String,Any}(
        "path" => label,
        "byte_count" => length(raw),
        "sha256" => _sha256(raw),
    )
end

_source_bindings() = [_binding(label, path) for (label, path) in SOURCE_FILES]

function _runtime_profile()
    executable = realpath(joinpath(Sys.BINDIR, Base.julia_exename()))
    Dict{String,Any}(
        "julia" => Dict{String,Any}(
            "implementation" => "Julia",
            "version" => string(VERSION),
            "executable_sha256" => _sha256(read(executable)),
        ),
        "platform" => Dict{String,Any}(
            "kernel" => string(Sys.KERNEL),
            "architecture" => string(Sys.ARCH),
            "word_size_bits" => Sys.WORD_SIZE,
        ),
        "project_identity" => "prototype/jl/Project.toml+Manifest.toml",
        "julia_threads" => Threads.nthreads(),
    )
end

function _qualification_reference()
    raw = read(QUALIFICATION_PATH)
    _sha256(raw) == QUALIFICATION_SHA256 ||
        reject("incremental correctness qualification bytes changed")
    qualification = load_qualification(QUALIFICATION_PATH)
    qualification["qualification_id"] == QUALIFICATION_ID ||
        reject("incremental correctness qualification identity changed")
    state = qualification["body"]["qualification"]
    state["incremental_associativity_qualified"] === true &&
        state["candidate_activated"] === false &&
        state["performance_threshold_used"] === false ||
        reject("incremental correctness qualification state changed")
    Dict{String,Any}(
        "schema" => qualification["schema"],
        "qualification_id" => qualification["qualification_id"],
        "byte_count" => length(raw),
        "sha256" => _sha256(raw),
        "qualified_ranks" => qualification["body"]["qualified_ranks"],
        "subtree_count" => qualification["body"]["aggregate"]["subtree_count"],
        "accepted_ring_count" =>
            qualification["body"]["aggregate"]["accepted_ring_count"],
        "candidate_activated" => false,
    )
end

function _validate_replay(replay, raw)
    _sha256(raw) == INPUT_REPLAY_SHA256 ||
        reject("rank-eight replay bytes changed")
    replay["schema"] ==
        L0PartialCanonicalExhaustionCandidate.REPLAY_SCHEMA ||
        reject("rank-eight replay schema changed")
    replay["plan_id"] == INPUT_PLAN_ID &&
        replay["plan_sha256"] == INPUT_PLAN_SHA256 &&
        replay["code_snapshot"] == INPUT_CODE_SNAPSHOT ||
        reject("rank-eight replay plan binding changed")
    replay["rank"] == 8 && replay["replayed_subtrees"] == 1024 &&
        replay["accepted_ring_count"] == 96 &&
        replay["accepted_ring_list_sha256"] == INPUT_REPLAY_RING_DIGEST &&
        replay["candidate_replay_complete"] === true ||
        reject("rank-eight replay completion state changed")
    all(value === true for value in values(replay["checks"])) ||
        reject("rank-eight replay contains a failed check")
    all(value === false for value in values(replay["authorities"])) ||
        reject("rank-eight replay crossed an authority boundary")
    replay
end

function _input(root::AbstractString)
    campaign_root = abspath(String(root))
    plan_path = joinpath(campaign_root, "plan.json")
    index_path = joinpath(campaign_root, "index.json")
    replay_path = joinpath(campaign_root, "replay.json")
    plan_raw = read(plan_path)
    _sha256(plan_raw) == INPUT_PLAN_FILE_SHA256 ||
        reject("rank-eight input plan bytes changed")
    plan = L0PartialCanonicalExhaustionCandidate.load_canonical_document(plan_path)
    index_raw = read(index_path)
    _sha256(index_raw) == INPUT_INDEX_FILE_SHA256 ||
        reject("rank-eight input index bytes changed")
    index = L0PartialCanonicalExhaustionCandidate.load_canonical_document(
        index_path)
    index["campaign_state"] == "COMPLETE_UNREPLAYED" &&
        index["completed_subtrees"] == 1024 &&
        index["total_subtrees"] == 1024 &&
        length(index["items"]) == 1024 && index["pending_subtrees"] == 0 ||
        reject("rank-eight input campaign is incomplete")
    plan["plan_id"] == INPUT_PLAN_ID &&
        plan["plan_sha256"] == INPUT_PLAN_SHA256 &&
        plan["code_snapshot"] == INPUT_CODE_SNAPSHOT ||
        reject("rank-eight input plan differs")
    index["plan_id"] == INPUT_PLAN_ID &&
        index["plan_sha256"] == INPUT_PLAN_SHA256 ||
        reject("rank-eight input index plan binding differs")
    length(Set(item["artifact"] for item in index["items"])) == 1024 &&
        length(Set(item["subtree_id"] for item in index["items"])) == 1024 &&
        all(item["state"] == "COMPLETED_UNREPLAYED"
            for item in index["items"]) ||
        reject("rank-eight input index accounting differs")

    replay_raw = read(replay_path)
    replay = L0PartialCanonicalExhaustionCandidate.load_canonical_document(
        replay_path)
    _validate_replay(replay, replay_raw)

    matches = [
        item for item in index["items"]
        if item["artifact"] == TARGET_ARTIFACT
    ]
    length(matches) == 1 || reject("fixed stress subtree is absent or duplicated")
    item = only(matches)
    item["subtree_id"] == TARGET_SUBTREE_ID &&
        item["artifact_sha256"] == TARGET_ARTIFACT_SHA256 &&
        item["state"] == "COMPLETED_UNREPLAYED" ||
        reject("fixed stress subtree index binding changed")
    artifact_path = joinpath(campaign_root, split(TARGET_ARTIFACT, '/')...)
    artifact_raw = read(artifact_path)
    _sha256(artifact_raw) == TARGET_ARTIFACT_SHA256 ||
        reject("fixed stress subtree bytes changed")
    artifact = L0PartialCanonicalExhaustionCandidate.load_canonical_document(
        artifact_path)
    artifact["subtree_id"] == TARGET_SUBTREE_ID &&
        artifact["completed"] === true ||
        reject("fixed stress subtree completion changed")
    reference = Dict{String,Any}(
        "campaign" => Dict{String,Any}(
            "plan_id" => INPUT_PLAN_ID,
            "plan_sha256" => INPUT_PLAN_SHA256,
            "plan_file_byte_count" => length(plan_raw),
            "plan_file_sha256" => INPUT_PLAN_FILE_SHA256,
            "index_file_byte_count" => length(index_raw),
            "index_file_sha256" => INPUT_INDEX_FILE_SHA256,
            "code_snapshot" => INPUT_CODE_SNAPSHOT,
            "replay_schema" => replay["schema"],
            "replay_byte_count" => length(replay_raw),
            "replay_sha256" => INPUT_REPLAY_SHA256,
            "replayed_subtrees" => 1024,
            "accepted_ring_count" => 96,
            "accepted_ring_list_sha256" => INPUT_REPLAY_RING_DIGEST,
        ),
        "subtree" => Dict{String,Any}(
            "artifact" => TARGET_ARTIFACT,
            "subtree_id" => TARGET_SUBTREE_ID,
            "artifact_byte_count" => length(artifact_raw),
            "artifact_sha256" => TARGET_ARTIFACT_SHA256,
            "rank" => artifact["rank"],
            "layout_index" => artifact["layout_index"],
            "subtree_index" => artifact["subtree_index"],
            "effective_prefix_depth" => artifact["effective_prefix_depth"],
            "persisted_nodes" => artifact["counters"]["nodes"],
            "persisted_associativity_prunes" =>
                artifact["counters"]["associativity_prunes"],
            "persisted_canonical_prunes" =>
                artifact["counters"]["canonical_prunes"],
            "persisted_accepts" => artifact["counters"]["accepts"],
        ),
    )
    artifact, reference
end

"""Compare the two exact searches over one already validated subtree."""
function compare_subtree(artifact; progress_callback=nothing)
    n = Int(artifact["rank"])
    dual = Int.(artifact["dual"])
    prefix = Int.(artifact["prefix"])
    depth = Int(artifact["effective_prefix_depth"])
    baseline_callback = progress_callback === nothing ? nothing :
        event -> progress_callback("BASELINE", 1, event)
    incremental_callback = progress_callback === nothing ? nothing :
        event -> progress_callback("INCREMENTAL", 2, event)

    baseline_started = time_ns()
    baseline = enumerate_candidate_subtree(
        n, dual, prefix;
        prefix_depth=depth,
        progress_callback=baseline_callback)
    baseline_returned = time_ns()
    plan_started = time_ns()
    layout = build_incremental_layout_plan(
        n, dual; prefix_depth=depth)
    plan_returned = time_ns()
    incremental = enumerate_incremental_subtree(
        layout, prefix; progress_callback=incremental_callback)
    incremental_returned = time_ns()

    baseline.state.rings == incremental.state.rings || reject("retained rings differ")
    baseline.state.nodes == incremental.state.nodes || reject("node counts differ")
    baseline.state.prunes == incremental.state.prunes ||
        reject("associativity prune counts differ")
    baseline.state.leaves == incremental.state.leaves || reject("leaf counts differ")
    baseline.state.accepts == incremental.state.accepts ||
        reject("accepted-ring counts differ")
    baseline.canonical_prunes == incremental.canonical_prunes ||
        reject("canonical prune counts differ")

    baseline_ns = Int(baseline_returned - baseline_started)
    plan_ns = Int(plan_returned - plan_started)
    incremental_ns = Int(incremental_returned - plan_returned)
    incremental_total_ns = Base.Checked.checked_add(plan_ns, incremental_ns)
    Dict{String,Any}(
        "baseline_wall_nanoseconds" => baseline_ns,
        "incremental_plan_wall_nanoseconds" => plan_ns,
        "incremental_search_wall_nanoseconds" => incremental_ns,
        "incremental_total_wall_nanoseconds" => incremental_total_ns,
        "wall_nanoseconds_saved" => baseline_ns - incremental_total_ns,
        "candidate_faster_observed" => baseline_ns > incremental_total_ns,
        "nodes" => incremental.state.nodes,
        "associativity_prunes" => incremental.state.prunes,
        "canonical_prunes" => incremental.canonical_prunes,
        "leaves" => incremental.state.leaves,
        "accepted_rings" => incremental.state.accepts,
        "incremental_associativity_equation_checks" =>
            incremental.associativity_equation_checks,
        "nodes_exact_equal" => true,
        "prunes_exact_equal" => true,
        "leaves_exact_equal" => true,
        "accepted_rings_exact_equal" => true,
        "retained_ring_bytes_exact_equal" => true,
    )
end

function _body(root, snapshot; progress_callback=nothing)
    artifact, input = _input(root)
    comparison = compare_subtree(
        artifact; progress_callback=progress_callback)
    persisted = input["subtree"]
    comparison["nodes"] == persisted["persisted_nodes"] &&
        comparison["associativity_prunes"] ==
            persisted["persisted_associativity_prunes"] &&
        comparison["canonical_prunes"] ==
            persisted["persisted_canonical_prunes"] &&
        comparison["accepted_rings"] == persisted["persisted_accepts"] ||
        reject("current baseline differs from persisted stress subtree")
    comparison["persisted_subtree_exact_equal"] = true
    _qualification_body(input, comparison, snapshot)
end

function _qualification_body(input, comparison, snapshot)
    Dict{String,Any}(
        "code_snapshot" => String(snapshot),
        "correctness_qualification" => _qualification_reference(),
        "input" => input,
        "source_bindings" => _source_bindings(),
        "runtime_profile" => _runtime_profile(),
        "comparison" => comparison,
        "qualification" => Dict{String,Any}(
            "current_candidate_bytes_measured" => true,
            "fixed_rank_eight_stress_subtree" => true,
            "whole_rank_performance_claimed" => false,
            "performance_threshold_used" => false,
            "candidate_activated" => false,
        ),
        "authorities" => deepcopy(FALSE_AUTHORITIES),
    )
end

function _preflight_validation_contract(root, snapshot)
    artifact, input = _input(root)
    counters = artifact["counters"]
    comparison = Dict{String,Any}(
        "baseline_wall_nanoseconds" => 1,
        "incremental_plan_wall_nanoseconds" => 0,
        "incremental_search_wall_nanoseconds" => 1,
        "incremental_total_wall_nanoseconds" => 1,
        "wall_nanoseconds_saved" => 0,
        "candidate_faster_observed" => false,
        "nodes" => counters["nodes"],
        "associativity_prunes" => counters["associativity_prunes"],
        "canonical_prunes" => counters["canonical_prunes"],
        "leaves" => counters["leaves"],
        "accepted_rings" => counters["accepts"],
        "incremental_associativity_equation_checks" => 0,
        "nodes_exact_equal" => true,
        "prunes_exact_equal" => true,
        "leaves_exact_equal" => true,
        "accepted_rings_exact_equal" => true,
        "retained_ring_bytes_exact_equal" => true,
        "persisted_subtree_exact_equal" => true,
    )
    body = _qualification_body(input, comparison, snapshot)
    document = Dict{String,Any}(
        "schema" => PERFORMANCE_SCHEMA,
        "qualification_id" =>
            PERFORMANCE_ID_PREFIX * _sha256(canonical_bytes(body)),
        "body" => body,
    )
    validate_performance_qualification(document, root, snapshot)
    nothing
end

function build_performance_qualification(
        root::AbstractString,
        code_snapshot::AbstractString;
        progress_callback=nothing)
    snapshot = String(code_snapshot)
    occursin(r"\A(?:[0-9a-f]{40}|[0-9a-f]{64})\z", snapshot) ||
        reject("performance qualification requires a full code snapshot")
    # Exercise the full validator and every exact current binding before the
    # two expensive searches begin.  This is an in-memory contract probe, not
    # a timing observation or reusable scientific artifact.
    _preflight_validation_contract(root, snapshot)
    body = _body(root, snapshot; progress_callback=progress_callback)
    document = Dict{String,Any}(
        "schema" => PERFORMANCE_SCHEMA,
        "qualification_id" =>
            PERFORMANCE_ID_PREFIX * _sha256(canonical_bytes(body)),
        "body" => body,
    )
    validate_performance_qualification(document, root, snapshot)
end

function validate_performance_qualification(
        document,
        root::AbstractString,
        code_snapshot::AbstractString)
    _strict_keys(
        document, ["schema", "qualification_id", "body"],
        "performance qualification")
    document["schema"] == PERFORMANCE_SCHEMA ||
        reject("performance qualification schema differs")
    body = _strict_keys(document["body"], [
        "code_snapshot", "correctness_qualification", "input",
        "source_bindings", "runtime_profile", "comparison",
        "qualification", "authorities",
    ], "performance qualification body")
    body["code_snapshot"] == String(code_snapshot) &&
        occursin(r"\A(?:[0-9a-f]{40}|[0-9a-f]{64})\z",
                 body["code_snapshot"]) ||
        reject("performance qualification code snapshot differs")
    body["correctness_qualification"] == _qualification_reference() ||
        reject("correctness qualification reference differs")
    _artifact, expected_input = _input(root)
    body["input"] == expected_input || reject("performance input differs")
    body["source_bindings"] == _source_bindings() ||
        reject("performance source bindings differ")
    body["runtime_profile"] == _runtime_profile() ||
        reject("performance runtime profile differs")
    body["authorities"] == FALSE_AUTHORITIES ||
        reject("performance qualification crossed an authority boundary")
    body["qualification"] == Dict{String,Any}(
        "current_candidate_bytes_measured" => true,
        "fixed_rank_eight_stress_subtree" => true,
        "whole_rank_performance_claimed" => false,
        "performance_threshold_used" => false,
        "candidate_activated" => false,
    ) || reject("performance qualification state differs")
    comparison = _strict_keys(body["comparison"], [
        "baseline_wall_nanoseconds", "incremental_plan_wall_nanoseconds",
        "incremental_search_wall_nanoseconds",
        "incremental_total_wall_nanoseconds", "wall_nanoseconds_saved",
        "candidate_faster_observed", "nodes", "associativity_prunes",
        "canonical_prunes", "leaves", "accepted_rings",
        "incremental_associativity_equation_checks", "nodes_exact_equal",
        "prunes_exact_equal", "leaves_exact_equal",
        "accepted_rings_exact_equal", "retained_ring_bytes_exact_equal",
        "persisted_subtree_exact_equal",
    ], "performance comparison")
    for name in [
            "baseline_wall_nanoseconds", "incremental_plan_wall_nanoseconds",
            "incremental_search_wall_nanoseconds",
            "incremental_total_wall_nanoseconds", "nodes",
            "associativity_prunes", "canonical_prunes", "leaves",
            "accepted_rings", "incremental_associativity_equation_checks"]
        value = comparison[name]
        value isa Integer && !(value isa Bool) && value >= 0 ||
            reject("performance comparison integer differs")
    end
    comparison["wall_nanoseconds_saved"] isa Integer &&
        !(comparison["wall_nanoseconds_saved"] isa Bool) ||
        reject("performance saved-time field differs")
    comparison["incremental_total_wall_nanoseconds"] ==
        comparison["incremental_plan_wall_nanoseconds"] +
        comparison["incremental_search_wall_nanoseconds"] ||
        reject("incremental total timing differs")
    comparison["wall_nanoseconds_saved"] ==
        comparison["baseline_wall_nanoseconds"] -
        comparison["incremental_total_wall_nanoseconds"] ||
        reject("saved timing differs")
    comparison["candidate_faster_observed"] ===
        (comparison["baseline_wall_nanoseconds"] >
         comparison["incremental_total_wall_nanoseconds"]) ||
        reject("performance comparison ordering differs")
    all(comparison[name] === true for name in [
        "nodes_exact_equal", "prunes_exact_equal", "leaves_exact_equal",
        "accepted_rings_exact_equal", "retained_ring_bytes_exact_equal",
        "persisted_subtree_exact_equal",
    ]) || reject("performance scientific equality differs")
    document["qualification_id"] ==
        PERFORMANCE_ID_PREFIX * _sha256(canonical_bytes(body)) ||
        reject("performance qualification identity differs")
    document
end

function load_performance_qualification(
        path,
        root::AbstractString,
        code_snapshot::AbstractString)
    document = L0PartialCanonicalExhaustionCandidate.load_canonical_document(path)
    validate_performance_qualification(document, root, code_snapshot)
end

end
