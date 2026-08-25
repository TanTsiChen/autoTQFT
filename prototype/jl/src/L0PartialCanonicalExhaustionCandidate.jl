"""Durable per-subtree campaigns for partial-canonical L0 search.

This is a versioned successor experiment.  It leaves the released ``enum@v1``
plan, implementation bytes, artifacts, readers, and finite-window claim
untouched.  Each v2 subtree is recomputed from its fixed prefix, written only
after completion, and reusable only under an exact plan/source binding.
Incomplete subtrees restart from their prefix.  The v2 profile retains the
qualified reference search.  The separately versioned v3 profile uses the
reviewed incremental-associativity implementation while preserving the same
subtree cover, leaf encoding, full leaf checks, and authority boundaries.
A fresh replay always reruns every subtree and compares exact artifacts.
"""
module L0PartialCanonicalExhaustionCandidate

import SHA

using ..CanonicalIdentity: canonical_json, loads_exact_json
using ..Enumerate
using ..L0Exhaustion
using ..L0PartialCanonicalPruningCandidate

export build_plan, validate_plan, campaign_status, run_campaign, replay_candidate,
       load_canonical_document, write_replay, build_incremental_plan,
       PLAN_SCHEMA, SUBTREE_SCHEMA, INDEX_SCHEMA, REPLAY_SCHEMA,
       INCREMENTAL_PLAN_SCHEMA, INCREMENTAL_SUBTREE_SCHEMA,
       INCREMENTAL_INDEX_SCHEMA, INCREMENTAL_REPLAY_SCHEMA

const PLAN_SCHEMA = "l0-partial-canonical-exhaustion-plan@v2-candidate"
const SUBTREE_SCHEMA = "l0-partial-canonical-subtree@v2-candidate"
const INDEX_SCHEMA = "l0-partial-canonical-index@v2-candidate"
const REPLAY_SCHEMA = "l0-partial-canonical-replay@v2-candidate"
const ENUMERATOR_RULESET =
    "enum-multfree@v2-candidate-partial-canonical-lex-pruning"
const INCREMENTAL_PLAN_SCHEMA =
    "l0-partial-canonical-exhaustion-plan@v3-incremental-associativity"
const INCREMENTAL_SUBTREE_SCHEMA =
    "l0-partial-canonical-subtree@v3-incremental-associativity"
const INCREMENTAL_INDEX_SCHEMA =
    "l0-partial-canonical-index@v3-incremental-associativity"
const INCREMENTAL_REPLAY_SCHEMA =
    "l0-partial-canonical-replay@v3-incremental-associativity"
const INCREMENTAL_ENUMERATOR_RULESET =
    "enum-multfree@v3-partial-canonical-incremental-associativity"
const BASELINE_EXECUTION_PROFILE = "PARTIAL_CANONICAL_REFERENCE_V2"
const INCREMENTAL_EXECUTION_PROFILE =
    "PARTIAL_CANONICAL_INCREMENTAL_ASSOCIATIVITY_V3"
const SEARCH_PROFILE = "multiplicity-free-based-rings@v1"
const SNAPSHOT = r"\A(?:[0-9a-f]{40}|[0-9a-f]{64})\z"
const IMPLEMENTATION_FILES = [
    (
        "prototype/jl/src/CanonicalIdentity.jl",
        joinpath(@__DIR__, "CanonicalIdentity.jl"),
    ),
    (
        "prototype/jl/src/Enumerate.jl",
        joinpath(@__DIR__, "Enumerate.jl"),
    ),
    (
        "prototype/jl/src/L0PartialCanonicalPruningCandidate.jl",
        joinpath(@__DIR__, "L0PartialCanonicalPruningCandidate.jl"),
    ),
    (
        "prototype/jl/src/L0IncrementalAssociativityCandidate.jl",
        joinpath(@__DIR__, "L0IncrementalAssociativityCandidate.jl"),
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
        "prototype/jl/src/L0PartialCanonicalExhaustionCandidate.jl",
        @__FILE__,
    ),
    (
        "prototype/jl/l0_partial_canonical_exhaustion_candidate_campaign.jl",
        normpath(joinpath(
            @__DIR__, "..",
            "l0_partial_canonical_exhaustion_candidate_campaign.jl")),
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

const REPO = normpath(joinpath(@__DIR__, "..", "..", ".."))
const ACTIVATION_REVIEW_PATH = joinpath(
    REPO, "prototype",
    "l0_incremental_associativity_activation_review_v1_candidate.json")
const ACTIVATION_REVIEW_ID =
    "l0-incremental-associativity-activation-review-sha256-" *
    "120bb898dbece99a7eabb5b6d9ca3e9a9b504dd332425136c65411f783940360"
const ACTIVATION_REVIEW_SHA256 =
    "e2d921fb623b654a60757409299798580aa70af9fe320124b2fe9b8d0d38909b"
const CORRECTNESS_QUALIFICATION_ID =
    "l0-incremental-associativity-qualification-sha256-" *
    "cfc91051f7f6b9d131a0012ddc625daa7de751398bb0642143f6a4011b17f447"
const PERFORMANCE_QUALIFICATION_ID =
    "l0-incremental-associativity-performance-qualification-sha256-" *
    "aeae8e85e0377712458c60f8a994b4857c8c207bde3a78fd94c28d88b5d01843"
const INCREMENTAL_IMPLEMENTATION_FILES = [
    IMPLEMENTATION_FILES...,
    (
        "prototype/l0_incremental_associativity_activation_review_v1_candidate.json",
        ACTIVATION_REVIEW_PATH,
    ),
]

const _FALSE_AUTHORITIES = Dict{String,Any}(
    "scientific_authority" => false,
    "exhaustion_authority" => false,
    "release_authority" => false,
    "writer_authority" => false,
    "product_authority" => false,
    "resume_authority" => false,
    "standalone_authority" => false,
)

struct CandidateExhaustionIntegrityError <: Exception
    message::String
end
Base.showerror(io::IO, error::CandidateExhaustionIntegrityError) =
    print(io, error.message)

reject(message) = throw(CandidateExhaustionIntegrityError(message))

function _incremental_candidate()
    parent = parentmodule(@__MODULE__)
    isdefined(parent, :L0IncrementalAssociativityCandidate) ||
        reject("v3 incremental implementation is not loaded")
    getfield(parent, :L0IncrementalAssociativityCandidate)
end

function _sha256_bytes(bytes)
    SHA.bytes2hex(SHA.sha256(bytes))
end

function _sha256_document(document)
    _sha256_bytes(L0Exhaustion._canonical_bytes(document))
end

function _profile(execution_profile)
    execution_profile isa AbstractString ||
        reject("L0 execution profile is not a string")
    profile = String(execution_profile)
    profile == BASELINE_EXECUTION_PROFILE && return (
        plan_schema = PLAN_SCHEMA,
        subtree_schema = SUBTREE_SCHEMA,
        index_schema = INDEX_SCHEMA,
        replay_schema = REPLAY_SCHEMA,
        enumerator_ruleset = ENUMERATOR_RULESET,
        implementation_files = IMPLEMENTATION_FILES,
        incremental = false,
    )
    profile == INCREMENTAL_EXECUTION_PROFILE && return (
        plan_schema = INCREMENTAL_PLAN_SCHEMA,
        subtree_schema = INCREMENTAL_SUBTREE_SCHEMA,
        index_schema = INCREMENTAL_INDEX_SCHEMA,
        replay_schema = INCREMENTAL_REPLAY_SCHEMA,
        enumerator_ruleset = INCREMENTAL_ENUMERATOR_RULESET,
        implementation_files = INCREMENTAL_IMPLEMENTATION_FILES,
        incremental = true,
    )
    reject("unsupported L0 execution profile")
end

function _plan_profile(plan)
    plan isa AbstractDict || reject("L0 plan is not an object")
    profile = get(plan, "execution_profile", BASELINE_EXECUTION_PROFILE)
    selected = _profile(profile)
    get(plan, "schema", nothing) == selected.plan_schema &&
        get(plan, "enumerator_ruleset", nothing) ==
            selected.enumerator_ruleset ||
        reject("L0 execution profile and schema differ")
    selected
end

function _implementation_sources(execution_profile=BASELINE_EXECUTION_PROFILE)
    selected = _profile(execution_profile)
    [
        Dict{String,Any}(
            "path" => label,
            "sha256" => _sha256_bytes(read(path)),
        )
        for (label, path) in selected.implementation_files
    ]
end

function _activation_reference()
    raw = read(ACTIVATION_REVIEW_PATH)
    _sha256_bytes(raw) == ACTIVATION_REVIEW_SHA256 ||
        reject("incremental activation review bytes changed")
    document = try
        loads_exact_json(String(copy(raw)))
    catch error
        reject("incremental activation review is not exact JSON: " *
               sprint(showerror, error))
    end
    raw == vcat(L0Exhaustion._canonical_bytes(document), UInt8('\n')) ||
        reject("incremental activation review bytes are not canonical")
    document isa AbstractDict && Set(keys(document)) ==
        Set(["schema", "review_id", "body"]) ||
        reject("incremental activation review shape differs")
    document["schema"] ==
        "l0-incremental-associativity-activation-review@v1-candidate" &&
        document["review_id"] == ACTIVATION_REVIEW_ID ||
        reject("incremental activation review identity differs")
    body = document["body"]
    body["decision"] == "REVIEW_FOR_SEPARATE_ACTIVATION" &&
        body["review_state"]["ready_for_human_review"] === true &&
        body["review_state"]["candidate_activated"] === false &&
        body["performance_qualification"]["candidate_faster_observed"] === true &&
        body["performance_qualification"]["scientific_projection_exact_equal"] === true &&
        body["performance_qualification"]["correctness_qualification_id"] ==
            CORRECTNESS_QUALIFICATION_ID &&
        body["performance_qualification"]["qualification_id"] ==
            PERFORMANCE_QUALIFICATION_ID &&
        all(value === false for value in values(body["authorities"])) ||
        reject("incremental activation review boundary differs")
    Dict{String,Any}(
        "schema" => document["schema"],
        "review_id" => document["review_id"],
        "byte_count" => length(raw),
        "sha256" => ACTIVATION_REVIEW_SHA256,
        "correctness_qualification_id" => CORRECTNESS_QUALIFICATION_ID,
        "performance_qualification_id" => PERFORMANCE_QUALIFICATION_ID,
        "rank_eight_scientific_projection_exact_equal" => true,
        "candidate_faster_observed" => true,
        "separate_versioned_activation_change_implemented" => true,
    )
end

function _runtime_profile()
    executable = realpath(joinpath(Sys.BINDIR, Base.julia_exename()))
    Dict{String,Any}(
        "julia" => Dict{String,Any}(
            "implementation" => "Julia",
            "version" => string(VERSION),
            "executable_sha256" => _sha256_bytes(read(executable)),
        ),
        "platform" => Dict{String,Any}(
            "kernel" => string(Sys.KERNEL),
            "architecture" => string(Sys.ARCH),
            "word_size_bits" => Sys.WORD_SIZE,
        ),
        "project_identity" => "prototype/jl/Project.toml+Manifest.toml",
        "json_package_version" => string(Base.pkgversion(L0Exhaustion.JSON)),
        "julia_threads" => Threads.nthreads(),
    )
end

function _subtree_id(rank, dual, prefix, enumerator_ruleset=ENUMERATOR_RULESET)
    incremental = String(enumerator_ruleset) == INCREMENTAL_ENUMERATOR_RULESET
    digest = _sha256_document(Any[
        incremental ?
            "autotqft-l0-partial-canonical-subtree@v3-incremental-associativity" :
            "autotqft-l0-partial-canonical-subtree@v2-candidate",
        String(enumerator_ruleset),
        rank,
        dual,
        prefix,
    ])
    (incremental ? "L0PC3S-sha256-" : "L0PC2S-sha256-") * digest
end

function build_plan(
        rank::Int;
        prefix_depth::Int = Enumerate.PREFIX_DEPTH,
        code_snapshot::AbstractString,
        execution_profile::AbstractString = BASELINE_EXECUTION_PROFILE)
    rank >= 1 || error("categorical rank must be positive")
    prefix_depth >= 0 || error("prefix depth must be nonnegative")
    snapshot = String(code_snapshot)
    occursin(SNAPSHOT, snapshot) ||
        error("code snapshot must be a full Git or content digest")
    profile = _profile(execution_profile)
    layouts = Any[]
    for (layout_index, dual) in enumerate(Enumerate.duality_layouts(rank))
        partition = Enumerate.layout_partition(
            rank, dual; prefix_depth = prefix_depth)
        subtrees = Any[]
        for (subtree_index, prefix) in enumerate(partition.prefixes)
            prefix_values = Int.(prefix)
            push!(subtrees, Dict{String,Any}(
                "subtree_index" => subtree_index,
                "subtree_id" =>
                    _subtree_id(
                        rank, dual, prefix_values,
                        profile.enumerator_ruleset),
                "prefix" => prefix_values,
                "artifact" => L0Exhaustion._subtree_path(
                    layout_index, subtree_index),
            ))
        end
        push!(layouts, Dict{String,Any}(
            "layout_index" => layout_index,
            "dual" => copy(dual),
            "n_orbit_cells" => length(partition.orbits),
            "stabilizer_order" => length(partition.stabilizer),
            "effective_prefix_depth" => partition.prefix_depth,
            "prefix_set_sha256" => _sha256_document([
                Int.(prefix) for prefix in partition.prefixes]),
            "subtree_count" => length(subtrees),
            "subtrees" => subtrees,
        ))
    end
    body = Dict{String,Any}(
        "schema" => profile.plan_schema,
        "rank" => rank,
        "fusion_multiplicity_window_max" => 1,
        "search_profile" => SEARCH_PROFILE,
        "enumerator_ruleset" => profile.enumerator_ruleset,
        "code_snapshot" => snapshot,
        "implementation_sources" =>
            _implementation_sources(execution_profile),
        "runtime_profile" => _runtime_profile(),
        "requested_prefix_depth" => prefix_depth,
        "layouts" => layouts,
        "authorities" => deepcopy(_FALSE_AUTHORITIES),
    )
    if profile.incremental
        body["execution_profile"] = INCREMENTAL_EXECUTION_PROFILE
        body["incremental_associativity_activated"] = true
        body["activation_evidence"] = _activation_reference()
    end
    digest = _sha256_document(body)
    body["plan_sha256"] = digest
    body["plan_id"] =
        (profile.incremental ? "L0PC3P-sha256-" : "L0PC2P-sha256-") * digest
    body
end

"""Build the reviewed version-three incremental execution plan."""
function build_incremental_plan(
        rank::Int;
        prefix_depth::Int = Enumerate.PREFIX_DEPTH,
        code_snapshot::AbstractString)
    build_plan(
        rank;
        prefix_depth=prefix_depth,
        code_snapshot=code_snapshot,
        execution_profile=INCREMENTAL_EXECUTION_PROFILE)
end

function validate_plan(plan)
    profile = _plan_profile(plan)
    expected_fields = [
        "schema", "rank", "fusion_multiplicity_window_max",
        "search_profile", "enumerator_ruleset", "code_snapshot",
        "implementation_sources", "runtime_profile",
        "requested_prefix_depth",
        "layouts", "authorities", "plan_sha256", "plan_id",
    ]
    if profile.incremental
        append!(expected_fields, [
            "execution_profile", "incremental_associativity_activated",
            "activation_evidence",
        ])
    end
    try
        L0Exhaustion._strict_shape(
            plan,
            expected_fields,
            "L0 partial-canonical plan")
    catch error
        reject(sprint(showerror, error))
    end
    plan["schema"] == profile.plan_schema ||
        reject("unsupported L0 plan schema")
    rank = plan["rank"]
    depth = plan["requested_prefix_depth"]
    rank isa Integer && !(rank isa Bool) && rank >= 1 ||
        reject("invalid v2 plan rank")
    depth isa Integer && !(depth isa Bool) && depth >= 0 ||
        reject("invalid v2 plan prefix depth")
    plan["authorities"] == _FALSE_AUTHORITIES ||
        reject("v2 plan crossed its authority boundary")
    if profile.incremental
        plan["execution_profile"] == INCREMENTAL_EXECUTION_PROFILE &&
            plan["incremental_associativity_activated"] === true &&
            plan["activation_evidence"] == _activation_reference() ||
            reject("v3 activation evidence differs")
    end
    rebuilt = build_plan(
        Int(rank);
        prefix_depth = Int(depth),
        code_snapshot = String(plan["code_snapshot"]),
        execution_profile = profile.incremental ?
            INCREMENTAL_EXECUTION_PROFILE : BASELINE_EXECUTION_PROFILE)
    canonical_json(rebuilt) == canonical_json(plan) ||
        reject("v2 plan differs from the deterministic current partition")
    plan
end

function _incremental_layout_plans(plan)
    profile = _plan_profile(plan)
    profile.incremental || return Dict{Int,Any}()
    result = Dict{Int,Any}()
    for layout in plan["layouts"]
        layout_index = Int(layout["layout_index"])
        haskey(result, layout_index) &&
            reject("v3 layout index is duplicated")
        incremental = _incremental_candidate()
        execution_plan =
            incremental.build_incremental_layout_plan(
                Int(plan["rank"]),
                Int.(layout["dual"]);
                prefix_depth=Int(layout["effective_prefix_depth"]))
        expected_prefixes = [
            Int.(subtree["prefix"]) for subtree in layout["subtrees"]]
        observed_prefixes = [Int.(prefix) for prefix in execution_plan.prefixes]
        observed_prefixes == expected_prefixes &&
            length(execution_plan.orbits) == layout["n_orbit_cells"] &&
            length(execution_plan.stabilizer) == layout["stabilizer_order"] ||
            reject("v3 incremental layout plan differs from persisted cover")
        result[layout_index] = execution_plan
    end
    result
end

function _build_subtree_artifact(
        plan, layout, subtree;
        progress_callback=nothing,
        execution_plan=nothing)
    rank = Int(plan["rank"])
    dual = Int.(layout["dual"])
    profile = _plan_profile(plan)
    prefix = try
        L0Exhaustion._integer_vector(
            subtree["prefix"], "v2 subtree prefix")
    catch error
        reject(sprint(showerror, error))
    end
    state = if profile.incremental
        incremental = _incremental_candidate()
        execution_plan isa incremental.IncrementalLayoutPlan ||
            reject("v3 subtree lacks its prepared incremental layout plan")
        execution_plan.n == rank && execution_plan.dual == dual ||
            reject("v3 subtree incremental layout binding differs")
        incremental.enumerate_incremental_subtree(
            execution_plan,
            prefix;
            progress_callback=progress_callback)
    else
        execution_plan === nothing ||
            reject("v2 subtree received an incremental layout plan")
        L0PartialCanonicalPruningCandidate.enumerate_candidate_subtree(
            rank,
            dual,
            prefix;
            prefix_depth=Int(layout["effective_prefix_depth"]),
            progress_callback=progress_callback)
    end
    leaves = [
        L0Exhaustion._ring_record(rank, ring_dual, tensor, automorphisms)
        for (ring_dual, tensor, automorphisms) in state.state.rings
    ]
    sort!(leaves; lt = L0Exhaustion._leaf_less)
    for leaf in leaves
        L0Exhaustion._decode_ring(leaf, rank, dual)
    end
    counters = Dict{String,Any}(
        "nodes" => state.state.nodes,
        "associativity_prunes" => state.state.prunes,
        "canonical_prunes" => state.canonical_prunes,
        "leaves" => state.state.leaves,
        "accepts" => state.state.accepts,
    )
    if profile.incremental
        counters["incremental_associativity_equation_checks"] =
            state.associativity_equation_checks
    end
    Dict{String,Any}(
        "schema" => profile.subtree_schema,
        "plan_id" => plan["plan_id"],
        "plan_sha256" => plan["plan_sha256"],
        "code_snapshot" => plan["code_snapshot"],
        "enumerator_ruleset" => plan["enumerator_ruleset"],
        "rank" => rank,
        "fusion_multiplicity_window_max" => 1,
        "layout_index" => layout["layout_index"],
        "dual" => dual,
        "subtree_index" => subtree["subtree_index"],
        "subtree_id" => subtree["subtree_id"],
        "prefix" => prefix,
        "n_orbit_cells" => layout["n_orbit_cells"],
        "effective_prefix_depth" => layout["effective_prefix_depth"],
        "completed" => true,
        "counters" => counters,
        "rung0_rejects" => 0,
        "accepted_leaf_encoding" => L0Exhaustion.LEAF_ENCODING,
        "accepted_leaf_count" => length(leaves),
        "accepted_leaf_sha256" => L0Exhaustion._leaf_digest(leaves),
        "accepted_leaves" => leaves,
        "authorities" => deepcopy(_FALSE_AUTHORITIES),
    )
end

function _contextual_progress(
        callback,
        context::String,
        ordinal::Int,
        total::Int,
        row)
    callback === nothing && return nothing
    event -> callback((
        event...,
        context = context,
        unit_kind = "subtree",
        unit_id = String(row.subtree["subtree_id"]),
        unit_ordinal = ordinal,
        unit_count = total,
        layout_index = Int(row.layout["layout_index"]),
        subtree_index = Int(row.subtree["subtree_index"]),
    ))
end

function _serialized_progress(callback)
    callback === nothing && return nothing
    callback_lock = ReentrantLock()
    active = Ref(true)
    event -> lock(callback_lock) do
        active[] || return nothing
        try
            callback(event)
        catch error
            if error isa InterruptException || error isa OutOfMemoryError
                rethrow()
            end
            active[] = false
        end
        nothing
    end
end

function _parallel_each!(action, items)
    if Threads.nthreads() == 1 || length(items) <= 1
        for index in eachindex(items)
            action(index)
        end
    else
        # Subtree costs are highly skewed.  Greedy scheduling lets an idle
        # worker claim the next ordinal instead of being stranded after its
        # static half of the plan finishes.  Callers retain deterministic
        # result slots and immutable per-subtree artifact paths, so completion
        # order remains operational only.
        Threads.@threads :greedy for index in eachindex(items)
            action(index)
        end
    end
    nothing
end

function _validate_subtree_artifact(plan, layout, subtree, artifact)
    profile = _plan_profile(plan)
    try
        L0Exhaustion._strict_shape(
            artifact,
            [
                "schema", "plan_id", "plan_sha256", "code_snapshot",
                "enumerator_ruleset", "rank",
                "fusion_multiplicity_window_max", "layout_index", "dual",
                "subtree_index", "subtree_id", "prefix",
                "n_orbit_cells", "effective_prefix_depth", "completed",
                "counters", "rung0_rejects", "accepted_leaf_encoding",
                "accepted_leaf_count", "accepted_leaf_sha256",
                "accepted_leaves", "authorities",
            ],
            "L0 partial-canonical subtree artifact")
    catch error
        reject(sprint(showerror, error))
    end
    artifact["schema"] == profile.subtree_schema &&
        artifact["plan_id"] == plan["plan_id"] &&
        artifact["plan_sha256"] == plan["plan_sha256"] &&
        artifact["code_snapshot"] == plan["code_snapshot"] &&
        artifact["enumerator_ruleset"] == plan["enumerator_ruleset"] &&
        artifact["rank"] == plan["rank"] &&
        artifact["fusion_multiplicity_window_max"] == 1 &&
        artifact["layout_index"] == layout["layout_index"] &&
        Int.(artifact["dual"]) == Int.(layout["dual"]) &&
        artifact["subtree_index"] == subtree["subtree_index"] &&
        artifact["subtree_id"] == subtree["subtree_id"] &&
        Int.(artifact["prefix"]) == Int.(subtree["prefix"]) &&
        artifact["n_orbit_cells"] == layout["n_orbit_cells"] &&
        artifact["effective_prefix_depth"] ==
            layout["effective_prefix_depth"] &&
        artifact["completed"] === true &&
        artifact["rung0_rejects"] == 0 &&
        artifact["accepted_leaf_encoding"] ==
            L0Exhaustion.LEAF_ENCODING &&
        artifact["authorities"] == _FALSE_AUTHORITIES ||
        reject("v2 subtree artifact binding is inconsistent")
    counters = artifact["counters"]
    counter_fields = [
        "nodes", "associativity_prunes", "canonical_prunes",
        "leaves", "accepts",
    ]
    profile.incremental &&
        push!(counter_fields, "incremental_associativity_equation_checks")
    try
        L0Exhaustion._strict_shape(
            counters,
            counter_fields,
            "L0 partial-canonical subtree counters")
    catch error
        reject(sprint(showerror, error))
    end
    all(
        value -> value isa Integer && !(value isa Bool) && value >= 0,
        values(counters)) || reject("v2 subtree counter is invalid")
    leaves = artifact["accepted_leaves"]
    leaves isa AbstractVector || reject("v2 accepted leaves are not an array")
    artifact["accepted_leaf_count"] == length(leaves) &&
        counters["accepts"] == length(leaves) &&
        counters["leaves"] >= counters["accepts"] ||
        reject("v2 accepted leaf count is inconsistent")
    issorted(leaves; lt = L0Exhaustion._leaf_less) ||
        reject("v2 accepted leaves are not canonically ordered")
    artifact["accepted_leaf_sha256"] ==
        L0Exhaustion._leaf_digest(leaves) ||
        reject("v2 accepted leaf digest mismatch")
    seen = Set{String}()
    for leaf in leaves
        L0Exhaustion._decode_ring(
            leaf, Int(plan["rank"]), Int.(layout["dual"]))
        key = string(
            leaf["pair_count"], ":",
            join(Int.(leaf["canonical_cellvec"]), ","))
        key in seen && reject("v2 accepted leaf is duplicated")
        push!(seen, key)
    end
    artifact
end

_path_exists(path) = ispath(path) || islink(path)

function _require_existing_directory_chain(path)
    selected = abspath(String(path))
    islink(selected) && reject("v2 output path has a symbolic-link component")
    isdir(selected) || reject("v2 output directory is missing")
    realpath(selected)
end

function _require_regular_file(path, label)
    selected = abspath(String(path))
    directory = _require_existing_directory_chain(dirname(selected))
    resolved = joinpath(directory, basename(selected))
    islink(resolved) && reject(label * " is a symbolic link")
    isfile(resolved) || reject(label * " is not a regular file")
    info = lstat(resolved)
    info.nlink == 1 || reject(label * " has multiple hard links")
    resolved
end

function load_canonical_document(path::AbstractString)
    selected = _require_regular_file(path, "v2 canonical artifact")
    try
        L0Exhaustion.load_canonical_document(selected)
    catch error
        reject(sprint(showerror, error))
    end
end

function _fsync(io, label)
    result = ccall(:fsync, Cint, (Cint,), fd(io))
    result == 0 || reject(label * " fsync failed")
    nothing
end

function _fsync_directory(path)
    islink(path) && reject("v2 output directory is a symbolic link")
    isdir(path) || reject("v2 output directory is missing")
    io = try
        Base.Filesystem.open(
            path,
            Base.JL_O_RDONLY | Base.JL_O_CLOEXEC | Base.JL_O_NOFOLLOW)
    catch error
        reject("v2 output directory could not be opened without links: " *
               sprint(showerror, error))
    end
    try
        _fsync(io, "v2 output directory")
    finally
        close(io)
    end
    nothing
end

function _ensure_directory(path)
    selected = abspath(String(path))
    if _path_exists(selected)
        return _require_existing_directory_chain(selected)
    end
    parent_input = dirname(selected)
    parent_input == selected && reject("v2 output directory has no existing root")
    parent = _ensure_directory(parent_input)
    output = joinpath(parent, basename(selected))
    _path_exists(output) && return _require_existing_directory_chain(output)
    mkdir(output)
    _fsync_directory(parent)
    output
end

function _write_new_canonical(path, document)
    selected = abspath(String(path))
    directory = _ensure_directory(dirname(selected))
    output = joinpath(directory, basename(selected))
    bytes = L0Exhaustion._canonical_bytes(document)
    if _path_exists(output)
        _require_regular_file(output, "immutable v2 artifact")
        read(output) == bytes ||
            reject("immutable v2 artifact already exists with different bytes")
        return false
    end
    temporary, io = mktemp(directory; cleanup=false)
    linked = false
    try
        write(io, bytes)
        flush(io)
        _fsync(io, "v2 artifact file")
        close(io)
        _path_exists(output) &&
            reject("v2 artifact appeared before publication")
        Base.Filesystem.hardlink(temporary, output)
        linked = true
        rm(temporary)
        _fsync_directory(directory)
        _require_regular_file(output, "published v2 artifact")
        read(output) == bytes || reject("published v2 artifact bytes changed")
        return true
    catch error
        isopen(io) && try
            close(io)
        catch
        end
        if _path_exists(temporary)
            try
                rm(temporary; force=true)
            catch
            end
        end
        if !linked && _path_exists(output)
            try
                _require_regular_file(output, "concurrent v2 artifact")
                if read(output) == bytes
                    _fsync_directory(directory)
                    return false
                end
            catch
            end
        end
        reject("v2 artifact publication failed: " * sprint(showerror, error))
    end
end

function _replace_canonical(path, document)
    selected = abspath(String(path))
    directory = _ensure_directory(dirname(selected))
    output = joinpath(directory, basename(selected))
    if _path_exists(output)
        _require_regular_file(output, "replaceable v2 artifact")
    end
    bytes = L0Exhaustion._canonical_bytes(document)
    temporary, io = mktemp(directory; cleanup=false)
    try
        write(io, bytes)
        flush(io)
        _fsync(io, "v2 derived index file")
        close(io)
        mv(temporary, output; force=true)
        _fsync_directory(directory)
        _require_regular_file(output, "published v2 derived index")
        read(output) == bytes ||
            reject("published v2 derived index bytes changed")
    catch error
        isopen(io) && try
            close(io)
        catch
        end
        _path_exists(temporary) && try
            rm(temporary; force=true)
        catch
        end
        reject("v2 derived index publication failed: " *
               sprint(showerror, error))
    end
    nothing
end

function _campaign_index(plan, root)
    profile = _plan_profile(plan)
    items = Any[]
    completed = 0
    for row in L0Exhaustion._expected_subtrees(plan)
        relative = String(row.subtree["artifact"])
        path = joinpath(root, split(relative, '/')...)
        if isfile(path)
            artifact = load_canonical_document(path)
            _validate_subtree_artifact(plan, row.layout, row.subtree, artifact)
            state = "COMPLETED_UNREPLAYED"
            digest = _sha256_bytes(read(path))
            completed += 1
        else
            state = "PENDING"
            digest = nothing
        end
        push!(items, Dict{String,Any}(
            "subtree_id" => row.subtree["subtree_id"],
            "artifact" => relative,
            "state" => state,
            "artifact_sha256" => digest,
        ))
    end
    total = length(items)
    Dict{String,Any}(
        "schema" => profile.index_schema,
        "plan_id" => plan["plan_id"],
        "plan_sha256" => plan["plan_sha256"],
        "rank" => plan["rank"],
        "fusion_multiplicity_window_max" => 1,
        "completed_subtrees" => completed,
        "pending_subtrees" => total - completed,
        "total_subtrees" => total,
        "campaign_state" =>
            completed == total ? "COMPLETE_UNREPLAYED" : "PARTIAL_NONTERMINAL",
        "candidate_replay_complete" => false,
        "authorities" => deepcopy(_FALSE_AUTHORITIES),
        "items" => items,
    )
end

function _validate_existing_index(plan, root)
    profile = _plan_profile(plan)
    path = joinpath(root, "index.json")
    _path_exists(path) || return nothing
    index = load_canonical_document(path)
    try
        L0Exhaustion._strict_shape(
            index,
            [
                "schema", "plan_id", "plan_sha256", "rank",
                "fusion_multiplicity_window_max", "completed_subtrees",
                "pending_subtrees", "total_subtrees", "campaign_state",
                "candidate_replay_complete", "authorities", "items",
            ],
            "persisted v2 index")
    catch error
        reject(sprint(showerror, error))
    end
    index["schema"] == profile.index_schema &&
        index["plan_id"] == plan["plan_id"] &&
        index["plan_sha256"] == plan["plan_sha256"] &&
        index["rank"] == plan["rank"] &&
        index["fusion_multiplicity_window_max"] == 1 &&
        index["candidate_replay_complete"] === false &&
        index["authorities"] == _FALSE_AUTHORITIES ||
        reject("persisted v2 index binding is inconsistent")
    expected = L0Exhaustion._expected_subtrees(plan)
    items = index["items"]
    items isa AbstractVector && length(items) == length(expected) ||
        reject("persisted v2 index item set is incomplete")
    completed = 0
    for (item, row) in zip(items, expected)
        try
            L0Exhaustion._strict_shape(
                item,
                ["subtree_id", "artifact", "state", "artifact_sha256"],
                "persisted v2 index item")
        catch error
            reject(sprint(showerror, error))
        end
        item["subtree_id"] == row.subtree["subtree_id"] &&
            item["artifact"] == row.subtree["artifact"] ||
            reject("persisted v2 index item binding is inconsistent")
        artifact_path = joinpath(
            root, split(String(item["artifact"]), '/')...)
        if item["state"] == "COMPLETED_UNREPLAYED"
            item["artifact_sha256"] isa AbstractString ||
                reject("completed v2 subtree has no artifact digest")
            _require_regular_file(artifact_path, "completed v2 subtree")
            _sha256_bytes(read(artifact_path)) == item["artifact_sha256"] ||
                reject("completed v2 subtree changed after indexing")
            completed += 1
        elseif item["state"] == "PENDING"
            item["artifact_sha256"] === nothing ||
                reject("pending v2 subtree has an artifact digest")
            # The complete immutable artifact may already exist after a crash
            # between its publication and replacement of this derived index.
            # run_campaign deep-validates it before deriving the next index.
        else
            reject("persisted v2 index has an invalid item state")
        end
    end
    total = length(expected)
    pending = total - completed
    counts = (
        index["completed_subtrees"],
        index["pending_subtrees"],
        index["total_subtrees"],
    )
    all(value -> value isa Integer && !(value isa Bool), counts) ||
        reject("persisted v2 index counters are not integers")
    index["completed_subtrees"] == completed &&
        index["pending_subtrees"] == pending &&
        index["total_subtrees"] == total &&
        index["campaign_state"] ==
            (pending == 0 ? "COMPLETE_UNREPLAYED" : "PARTIAL_NONTERMINAL") ||
        reject("persisted v2 index counters are inconsistent")
    index
end

"""Deep-validate the current immutable subtree inventory without computing."""
function campaign_status(plan, root::AbstractString)
    validate_plan(plan)
    root_path = _require_existing_directory_chain(String(root))
    persisted_plan = load_canonical_document(joinpath(root_path, "plan.json"))
    canonical_json(persisted_plan) == canonical_json(plan) ||
        reject("persisted v2 plan differs from the current exact contract")
    _validate_existing_index(plan, root_path)
    expected = L0Exhaustion._expected_subtrees(plan)
    expected_paths = Set(String(row.subtree["artifact"]) for row in expected)
    actual_paths = Set(L0Exhaustion._actual_subtree_files(root_path))
    isempty(setdiff(actual_paths, expected_paths)) ||
        reject("unexpected v2 subtree artifact is present")
    _campaign_index(plan, root_path)
end

function run_campaign(
        plan,
        root::AbstractString;
        operational_max_new_subtrees::Int = 0,
        progress_callback = nothing)
    validate_plan(plan)
    operational_max_new_subtrees >= 0 ||
        error("operational subtree stop must be nonnegative")
    root_path = _ensure_directory(String(root))
    _write_new_canonical(joinpath(root_path, "plan.json"), plan)
    current = campaign_status(plan, root_path)
    expected = L0Exhaustion._expected_subtrees(plan)
    missing = Any[]
    for (ordinal, (row, item)) in enumerate(zip(expected, current["items"]))
        if item["state"] == "PENDING"
            push!(missing, (ordinal = ordinal, row = row))
        end
    end
    selected = operational_max_new_subtrees == 0 ? missing :
        missing[1:min(operational_max_new_subtrees, length(missing))]
    # Create the fixed directory topology before worker threads begin.  Every
    # worker owns one immutable subtree path; the derived index is rebuilt only
    # after all selected workers have joined.
    for selected_row in selected
        row = selected_row.row
        path = joinpath(
            root_path, split(String(row.subtree["artifact"]), '/')...)
        _ensure_directory(dirname(path))
    end
    serialized_progress = _serialized_progress(progress_callback)
    execution_plans = isempty(selected) ? Dict{Int,Any}() :
        _incremental_layout_plans(plan)
    _parallel_each!(selected) do selected_index
        selected_row = selected[selected_index]
        row = selected_row.row
        artifact = _build_subtree_artifact(
            plan, row.layout, row.subtree;
            progress_callback = _contextual_progress(
                serialized_progress,
                "RUN",
                selected_row.ordinal,
                length(expected),
                row),
            execution_plan = get(
                execution_plans, Int(row.layout["layout_index"]), nothing))
        path = joinpath(
            root_path, split(String(row.subtree["artifact"]), '/')...)
        _write_new_canonical(path, artifact)
    end
    index = _campaign_index(plan, root_path)
    _replace_canonical(joinpath(root_path, "index.json"), index)
    index
end

function replay_candidate(plan, root::AbstractString; progress_callback=nothing)
    validate_plan(plan)
    root_path = String(root)
    persisted_plan = load_canonical_document(joinpath(root_path, "plan.json"))
    canonical_json(persisted_plan) == canonical_json(plan) ||
        reject("persisted v2 plan differs from replay request")
    expected = L0Exhaustion._expected_subtrees(plan)
    expected_paths = Set(String(row.subtree["artifact"]) for row in expected)
    actual_paths = Set(L0Exhaustion._actual_subtree_files(root_path))
    actual_paths == expected_paths ||
        reject("v2 subtree cover is incomplete or contains extras")
    persisted = Vector{Any}(undef, length(expected))
    serialized_progress = _serialized_progress(progress_callback)
    execution_plans = _incremental_layout_plans(plan)
    _parallel_each!(expected) do ordinal
        row = expected[ordinal]
        path = joinpath(
            root_path, split(String(row.subtree["artifact"]), '/')...)
        artifact = load_canonical_document(path)
        _validate_subtree_artifact(plan, row.layout, row.subtree, artifact)
        replayed = _build_subtree_artifact(
            plan, row.layout, row.subtree;
            progress_callback = _contextual_progress(
                serialized_progress,
                "REPLAY",
                ordinal,
                length(expected),
                row),
            execution_plan = get(
                execution_plans, Int(row.layout["layout_index"]), nothing))
        canonical_json(replayed) == canonical_json(artifact) ||
            reject("fresh v2 subtree replay differs from persisted evidence")
        persisted[ordinal] = artifact
    end
    leaves = Any[]
    for artifact in persisted
        append!(leaves, artifact["accepted_leaves"])
    end
    sort!(leaves; lt = L0Exhaustion._leaf_less)
    identities = [
        string(
            leaf["pair_count"], ":",
            join(Int.(leaf["canonical_cellvec"]), ","))
        for leaf in leaves
    ]
    length(Set(identities)) == length(identities) ||
        reject("v2 accepted ring appears in multiple subtrees")
    checks = Dict{String,Any}(
        "deterministic_plan_rebuilt" => true,
        "prefix_cover_exact" => true,
        "all_subtrees_completed" => true,
        "all_subtrees_freshly_replayed" => true,
        "all_counters_reproduced" => true,
        "all_accepted_leaf_digests_reproduced" => true,
        "all_accepted_rings_rung0_proved" => true,
        "accepted_ring_union_disjoint" => true,
        "partial_canonical_rule_replayed" => true,
    )
    profile = _plan_profile(plan)
    if profile.incremental
        checks["incremental_associativity_profile_replayed"] = true
        checks["full_associativity_rechecked_at_every_leaf"] = true
        checks["activation_evidence_reopened"] = true
    end
    result = Dict{String,Any}(
        "schema" => _plan_profile(plan).replay_schema,
        "plan_id" => plan["plan_id"],
        "plan_sha256" => plan["plan_sha256"],
        "code_snapshot" => plan["code_snapshot"],
        "enumerator_ruleset" => plan["enumerator_ruleset"],
        "rank" => plan["rank"],
        "fusion_multiplicity_window_max" => 1,
        "replayed_subtrees" => length(expected),
        "accepted_ring_count" => length(leaves),
        "accepted_ring_encoding" => L0Exhaustion.LEAF_ENCODING,
        "accepted_ring_list_sha256" => L0Exhaustion._leaf_digest(leaves),
        "checks" => checks,
        "candidate_replay_complete" => true,
        "claim_grade" => "NONAUTHORITATIVE_CANDIDATE_REPLAY",
        "authorities" => deepcopy(_FALSE_AUTHORITIES),
        "rings" => leaves,
    )
    if profile.incremental
        result["execution_profile"] = INCREMENTAL_EXECUTION_PROFILE
        result["incremental_associativity_activated"] = true
        result["activation_evidence"] = plan["activation_evidence"]
    end
    result
end

function write_replay(path::AbstractString, result)
    result isa AbstractDict &&
        get(result, "schema", nothing) in
            (REPLAY_SCHEMA, INCREMENTAL_REPLAY_SCHEMA) &&
        get(result, "candidate_replay_complete", false) === true &&
        get(result, "authorities", nothing) == _FALSE_AUTHORITIES ||
        reject("refusing to write an invalid v2 candidate replay")
    if result["schema"] == INCREMENTAL_REPLAY_SCHEMA
        get(result, "execution_profile", nothing) ==
            INCREMENTAL_EXECUTION_PROFILE &&
            get(result, "incremental_associativity_activated", false) === true &&
            get(result, "activation_evidence", nothing) ==
                _activation_reference() &&
            get(result["checks"],
                "incremental_associativity_profile_replayed", false) === true &&
            get(result["checks"],
                "full_associativity_rechecked_at_every_leaf", false) === true ||
            reject("refusing to write an invalid v3 incremental replay")
    else
        !haskey(result, "execution_profile") &&
            !haskey(result, "incremental_associativity_activated") &&
            !haskey(result, "activation_evidence") ||
            reject("v2 replay contains v3 activation fields")
    end
    _write_new_canonical(String(path), result)
end

end
