"""Exact qualification for the multiplicity-free L0 partial-canonical rule.

The qualification compares the complete baseline and candidate trees for
categorical ranks two through seven, compares every accepted ring with the
committed released rank files, and exhausts every ternary partial state of the
rank-three non-unit cube.  It qualifies only the pruning rule.  It does not
activate an enumerator or grant exhaustion, release, writer, or product
authority.
"""
module L0PartialCanonicalPruningQualification

import SHA

using ..CanonicalIdentity: canonical_json, loads_exact_json
using ..Enumerate
using ..L0Exhaustion
using ..L0PartialCanonicalPruningCandidate

export build_qualification, validate_qualification, load_qualification,
       write_qualification, QUALIFICATION_SCHEMA

const QUALIFICATION_SCHEMA =
    "l0-partial-canonical-pruning-qualification@v1-candidate"
const QUALIFICATION_ID_PREFIX =
    "l0-partial-canonical-pruning-qualification-sha256-"
const QUALIFIED_RANKS = collect(2:7)
const FUSION_MULTIPLICITY_WINDOW_MAX = 1
const REPO = normpath(joinpath(@__DIR__, "..", "..", ".."))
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
        "prototype/jl/src/L0PartialCanonicalPruningQualification.jl",
        @__FILE__,
    ),
    (
        "prototype/jl/l0_partial_canonical_pruning_qualification.jl",
        normpath(joinpath(
            @__DIR__, "..",
            "l0_partial_canonical_pruning_qualification.jl")),
    ),
    (
        "prototype/schemas/l0_partial_canonical_pruning_qualification_v1_candidate.schema.json",
        normpath(joinpath(
            @__DIR__, "..", "..", "schemas",
            "l0_partial_canonical_pruning_qualification_v1_candidate.schema.json")),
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
const RELEASE_FILES = [
    (
        "rings/rings_rank$(rank).json",
        joinpath(REPO, "rings", "rings_rank$(rank).json"),
    )
    for rank in QUALIFIED_RANKS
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

struct QualificationIntegrityError <: Exception
    message::String
end
Base.showerror(io::IO, error::QualificationIntegrityError) =
    print(io, error.message)

reject(message) = throw(QualificationIntegrityError(message))

_sha256(bytes) = SHA.bytes2hex(SHA.sha256(bytes))
_canonical_bytes(document) = Vector{UInt8}(codeunits(canonical_json(document)))

function _binding(label, path)
    bytes = read(path)
    Dict{String,Any}(
        "path" => label,
        "byte_count" => length(bytes),
        "sha256" => _sha256(bytes),
    )
end

_source_bindings() = [_binding(label, path) for (label, path) in SOURCE_FILES]
_release_bindings() = [_binding(label, path) for (label, path) in RELEASE_FILES]

function _runtime_profile()
    executable = realpath(joinpath(Sys.BINDIR, Base.julia_exename()))
    Dict{String,Any}(
        "implementation" => "Julia",
        "version" => string(VERSION),
        "executable_sha256" => _sha256(read(executable)),
        "kernel" => string(Sys.KERNEL),
        "architecture" => string(Sys.ARCH),
        "word_size_bits" => Sys.WORD_SIZE,
        "julia_threads" => Threads.nthreads(),
        "project_identity" => "prototype/jl/Project.toml+Manifest.toml",
    )
end

function _emit(callback, event)
    callback === nothing && return
    try
        callback(event)
    catch error
        if error isa InterruptException || error isa OutOfMemoryError
            rethrow()
        end
    end
end

function _ring_leaves(rank, rings)
    leaves = Any[
        L0Exhaustion._ring_record(rank, Int.(dual), tensor, automorphisms)
        for (dual, tensor, automorphisms) in rings
    ]
    sort!(leaves; lt=L0Exhaustion._leaf_less)
    for leaf in leaves
        L0Exhaustion._decode_ring(leaf, rank, Int.(leaf["dual"]))
    end
    leaves
end

function _released_rank(rank)
    path = joinpath(REPO, "rings", "rings_rank$(rank).json")
    document = L0Exhaustion.load_canonical_document(path)
    document isa AbstractDict || reject("released rank file is not an object")
    Set(keys(document)) == Set([
        "schema", "rank", "fusion_multiplicity_window_max", "count",
        "replay", "release_binding", "checks",
    ]) || reject("released rank file has an unexpected shape")
    document["schema"] == "rings@v2" ||
        reject("released rank file has the wrong schema")
    document["rank"] == rank || reject("released rank file rank differs")
    document["fusion_multiplicity_window_max"] == 1 ||
        reject("released rank file leaves the qualified multiplicity window")
    document
end

function _rank3_partial_soundness()
    dual = [1, 2, 3]
    stabilizer = [collect(1:3), [1, 3, 2]]
    state = Enumerate.fresh_state(
        3, dual, Vector{Vector{NTuple{3,Int}}}(), stabilizer)
    plan = L0PartialCanonicalPruningCandidate._partial_canonical_plan(
        3, stabilizer)
    cells = collect(Iterators.product(2:3, 2:3, 2:3))[:]
    rejected_partial_states = 0
    checked_completions = 0
    for encoded in 0:(3^length(cells) - 1)
        remaining = encoded
        unknown = Int[]
        for (index, cell) in enumerate(cells)
            digit = remaining % 3
            remaining ÷= 3
            value = Int8(digit - 1)
            state.Nv[cell...] = value
            value == -1 && push!(unknown, index)
        end
        L0PartialCanonicalPruningCandidate.partial_canonical_ok(
            state, plan) && continue
        rejected_partial_states += 1
        for completion in 0:(2^length(unknown) - 1)
            for (bit, cell_index) in enumerate(unknown)
                state.Nv[cells[cell_index]...] =
                    Int8((completion >> (bit - 1)) & 1)
            end
            vector = Enumerate.cellvec(state)
            any(
                Enumerate.relabeled_vec(state, sigma) < vector
                for sigma in stabilizer) ||
                reject("partial canonical rejection has a canonical completion")
            checked_completions += 1
        end
        for cell_index in unknown
            state.Nv[cells[cell_index]...] = Int8(-1)
        end
    end
    Dict{String,Any}(
        "rank" => 3,
        "nonunit_cell_count" => length(cells),
        "ternary_partial_state_count" => 3^length(cells),
        "rejected_partial_state_count" => rejected_partial_states,
        "checked_completion_count" => checked_completions,
        "every_rejected_state_completion_is_lexicographically_noncanonical" => true,
        "unknown_earlier_coordinate_fails_open" => true,
    )
end

function _rank_differential(rank, callback)
    baseline_rings = Any[]
    candidate_rings = Any[]
    baseline_nodes = 0
    candidate_nodes = 0
    canonical_prunes = 0
    subtree_count = 0
    layouts = Enumerate.duality_layouts(rank)
    for (layout_ordinal, dual) in enumerate(layouts)
        partition = Enumerate.layout_partition(rank, dual)
        candidate_plan =
            L0PartialCanonicalPruningCandidate._partial_canonical_plan(
                rank, partition.stabilizer)
        for (subtree_ordinal, prefix) in enumerate(partition.prefixes)
            baseline = Enumerate._enumerate_subtree(
                rank, dual, partition.orbits, partition.stabilizer, prefix)
            candidate =
                L0PartialCanonicalPruningCandidate._enumerate_candidate_subtree(
                    rank, dual, partition.orbits, partition.stabilizer,
                    prefix, candidate_plan)
            append!(baseline_rings, baseline.rings)
            append!(candidate_rings, candidate.state.rings)
            baseline_nodes += baseline.nodes
            candidate_nodes += candidate.state.nodes
            canonical_prunes += candidate.canonical_prunes
            subtree_count += 1
            candidate.state.nodes <= baseline.nodes ||
                reject("candidate visits more nodes than baseline")
            candidate.state.accepts == baseline.accepts ||
                reject("candidate and baseline subtree accept counts differ")
            if ispow2(subtree_ordinal) ||
                    subtree_ordinal == length(partition.prefixes)
                _emit(callback, (
                    state="OBSERVED", rank=rank,
                    layout_ordinal=layout_ordinal,
                    layout_count=length(layouts), dual=Int.(dual),
                    subtree_ordinal=subtree_ordinal,
                    subtree_count=length(partition.prefixes),
                    baseline_nodes=baseline_nodes,
                    candidate_nodes=candidate_nodes,
                    canonical_prunes=canonical_prunes,
                ))
            end
        end
    end
    baseline_leaves = _ring_leaves(rank, baseline_rings)
    candidate_leaves = _ring_leaves(rank, candidate_rings)
    canonical_json(candidate_leaves) == canonical_json(baseline_leaves) ||
        reject("candidate and baseline accepted rings differ")
    released = _released_rank(rank)
    released_rings = released["replay"]["rings"]
    canonical_json(candidate_leaves) == canonical_json(released_rings) ||
        reject("candidate rings differ from the committed released rank file")
    digest = L0Exhaustion._leaf_digest(candidate_leaves)
    count = length(candidate_leaves)
    released["count"] == count || reject("released rank count differs")
    released["replay"]["accepted_ring_count"] == count ||
        reject("released replay count differs")
    released["replay"]["accepted_ring_list_sha256"] == digest ||
        reject("released replay digest differs")
    released["release_binding"]["accepted_ring_list_sha256"] == digest ||
        reject("released window binding digest differs")
    _emit(callback, (
        state="RETURNED", rank=rank,
        layout_ordinal=length(layouts), layout_count=length(layouts),
        dual=Int[], subtree_ordinal=subtree_count,
        subtree_count=subtree_count, baseline_nodes=baseline_nodes,
        candidate_nodes=candidate_nodes,
        canonical_prunes=canonical_prunes,
    ))
    Dict{String,Any}(
        "rank" => rank,
        "layout_count" => length(layouts),
        "subtree_count" => subtree_count,
        "accepted_ring_count" => count,
        "accepted_ring_list_sha256" => digest,
        "baseline_nodes" => baseline_nodes,
        "candidate_nodes" => candidate_nodes,
        "canonical_prunes" => canonical_prunes,
        "candidate_nodes_not_greater_than_baseline" => true,
        "candidate_baseline_ring_bytes_equal" => true,
        "candidate_released_ring_bytes_equal" => true,
        "all_accepted_rings_independently_rung0_proved" => true,
        "complete_tree_differential" => true,
    )
end

function _body(code_snapshot; progress_callback=nothing)
    members = Any[]
    for rank in QUALIFIED_RANKS
        _emit(progress_callback, (
            state="STARTED", rank=rank,
            layout_ordinal=0,
            layout_count=length(Enumerate.duality_layouts(rank)),
            dual=Int[], subtree_ordinal=0, subtree_count=0,
            baseline_nodes=0, candidate_nodes=0, canonical_prunes=0,
        ))
        push!(members, _rank_differential(rank, progress_callback))
    end
    Dict{String,Any}(
        "code_snapshot" => String(code_snapshot),
        "fusion_multiplicity_window_max" =>
            FUSION_MULTIPLICITY_WINDOW_MAX,
        "qualified_ranks" => copy(QUALIFIED_RANKS),
        "source_bindings" => _source_bindings(),
        "released_rank_bindings" => _release_bindings(),
        "runtime_profile" => _runtime_profile(),
        "rank3_partial_state_soundness" => _rank3_partial_soundness(),
        "members" => members,
        "aggregate" => Dict{String,Any}(
            "accepted_ring_count" => sum(
                member["accepted_ring_count"] for member in members),
            "baseline_nodes" => sum(
                member["baseline_nodes"] for member in members),
            "candidate_nodes" => sum(
                member["candidate_nodes"] for member in members),
            "canonical_prunes" => sum(
                member["canonical_prunes"] for member in members),
        ),
        "qualification" => Dict{String,Any}(
            "partial_canonical_rule_qualified" => true,
            "complete_baseline_candidate_differential" => true,
            "complete_released_ring_differential" => true,
            "rank3_all_partial_states_exhausted" => true,
            "sample_or_cap_used" => false,
            "timeout_used" => false,
            "candidate_activated" => false,
            "rank8_exhaustion_claimed" => false,
        ),
        "authorities" => deepcopy(FALSE_AUTHORITIES),
    )
end

function build_qualification(
        code_snapshot::AbstractString; progress_callback=nothing)
    snapshot = String(code_snapshot)
    occursin(r"\A(?:[0-9a-f]{40}|[0-9a-f]{64})\z", snapshot) ||
        reject("qualification requires a full code snapshot digest")
    body = _body(snapshot; progress_callback=progress_callback)
    digest = _sha256(_canonical_bytes(body))
    document = Dict{String,Any}(
        "schema" => QUALIFICATION_SCHEMA,
        "qualification_id" => QUALIFICATION_ID_PREFIX * digest,
        "body" => body,
    )
    validate_qualification(document)
end

function _validate_member(member, rank)
    member isa AbstractDict || reject("qualification member is not an object")
    Set(keys(member)) == Set([
        "rank", "layout_count", "subtree_count", "accepted_ring_count",
        "accepted_ring_list_sha256", "baseline_nodes", "candidate_nodes",
        "canonical_prunes", "candidate_nodes_not_greater_than_baseline",
        "candidate_baseline_ring_bytes_equal",
        "candidate_released_ring_bytes_equal",
        "all_accepted_rings_independently_rung0_proved",
        "complete_tree_differential",
    ]) || reject("qualification member has an unexpected shape")
    member["rank"] == rank || reject("qualification member rank differs")
    for field in (
            "layout_count", "subtree_count", "accepted_ring_count",
            "baseline_nodes", "candidate_nodes")
        value = member[field]
        value isa Integer && !(value isa Bool) && value > 0 ||
            reject("qualification member has an invalid " * field)
    end
    prunes = member["canonical_prunes"]
    prunes isa Integer && !(prunes isa Bool) && prunes >= 0 ||
        reject("qualification member has invalid canonical prunes")
    member["candidate_nodes"] <= member["baseline_nodes"] ||
        reject("qualification member node inequality differs")
    all(member[field] === true for field in (
        "candidate_nodes_not_greater_than_baseline",
        "candidate_baseline_ring_bytes_equal",
        "candidate_released_ring_bytes_equal",
        "all_accepted_rings_independently_rung0_proved",
        "complete_tree_differential",
    )) || reject("qualification member exact checks differ")
    digest = member["accepted_ring_list_sha256"]
    digest isa AbstractString && occursin(r"\A[0-9a-f]{64}\z", digest) ||
        reject("qualification member ring digest is invalid")
    released = _released_rank(rank)
    member["accepted_ring_count"] == released["count"] ||
        reject("qualification member count differs from released rank")
    digest == released["replay"]["accepted_ring_list_sha256"] ||
        reject("qualification member digest differs from released rank")
    member
end

function validate_qualification(document)
    document isa AbstractDict || reject("qualification is not an object")
    Set(keys(document)) == Set(["schema", "qualification_id", "body"]) ||
        reject("qualification has an unexpected top-level shape")
    document["schema"] == QUALIFICATION_SCHEMA ||
        reject("qualification has the wrong schema")
    body = document["body"]
    body isa AbstractDict || reject("qualification body is not an object")
    Set(keys(body)) == Set([
        "code_snapshot", "fusion_multiplicity_window_max",
        "qualified_ranks", "source_bindings", "released_rank_bindings",
        "runtime_profile", "rank3_partial_state_soundness", "members",
        "aggregate", "qualification", "authorities",
    ]) || reject("qualification body has an unexpected shape")
    body["qualified_ranks"] == QUALIFIED_RANKS ||
        reject("qualification rank window differs")
    body["fusion_multiplicity_window_max"] == 1 ||
        reject("qualification multiplicity window differs")
    body["authorities"] == FALSE_AUTHORITIES ||
        reject("qualification crossed an authority boundary")
    body["source_bindings"] == _source_bindings() ||
        reject("qualification source binding differs from current bytes")
    body["released_rank_bindings"] == _release_bindings() ||
        reject("qualification released-rank binding differs from current bytes")
    body["runtime_profile"] == _runtime_profile() ||
        reject("qualification runtime profile differs")
    members = body["members"]
    members isa AbstractVector &&
        [member["rank"] for member in members] == QUALIFIED_RANKS ||
        reject("qualification member ranks differ")
    for (member, rank) in zip(members, QUALIFIED_RANKS)
        _validate_member(member, rank)
    end
    soundness = body["rank3_partial_state_soundness"]
    soundness == Dict{String,Any}(
        "rank" => 3,
        "nonunit_cell_count" => 8,
        "ternary_partial_state_count" => 6561,
        "rejected_partial_state_count" => 935,
        "checked_completion_count" => 4680,
        "every_rejected_state_completion_is_lexicographically_noncanonical" => true,
        "unknown_earlier_coordinate_fails_open" => true,
    ) || reject("rank-three partial-state soundness evidence differs")
    aggregate = body["aggregate"]
    aggregate == Dict{String,Any}(
        "accepted_ring_count" => sum(
            member["accepted_ring_count"] for member in members),
        "baseline_nodes" => sum(
            member["baseline_nodes"] for member in members),
        "candidate_nodes" => sum(
            member["candidate_nodes"] for member in members),
        "canonical_prunes" => sum(
            member["canonical_prunes"] for member in members),
    ) || reject("qualification aggregate differs from its members")
    aggregate["accepted_ring_count"] == 114 ||
        reject("qualification accepted-ring denominator differs")
    qualification = body["qualification"]
    qualification == Dict{String,Any}(
        "partial_canonical_rule_qualified" => true,
        "complete_baseline_candidate_differential" => true,
        "complete_released_ring_differential" => true,
        "rank3_all_partial_states_exhausted" => true,
        "sample_or_cap_used" => false,
        "timeout_used" => false,
        "candidate_activated" => false,
        "rank8_exhaustion_claimed" => false,
    ) || reject("qualification semantic boundary differs")
    digest = _sha256(_canonical_bytes(body))
    document["qualification_id"] == QUALIFICATION_ID_PREFIX * digest ||
        reject("qualification identity differs from its body")
    document
end

function load_qualification(path::AbstractString)
    raw = read(String(path), String)
    document = try
        loads_exact_json(chomp(raw))
    catch error
        reject("qualification is not exact canonical JSON: " *
               sprint(showerror, error))
    end
    canonical_json(document) * "\n" == raw ||
        reject("qualification bytes are not canonical with one final newline")
    validate_qualification(document)
end

function write_qualification(path::AbstractString, document)
    validate_qualification(document)
    selected = abspath(String(path))
    io = try
        Base.Filesystem.open(
            selected,
            Base.JL_O_WRONLY | Base.JL_O_CREAT | Base.JL_O_EXCL |
                Base.JL_O_CLOEXEC | Base.JL_O_NOFOLLOW,
            0o600)
    catch error
        reject("qualification output could not be created exclusively: " *
               sprint(showerror, error))
    end
    completed = false
    try
        write(io, canonical_json(document), "\n")
        flush(io)
        ccall(:fsync, Cint, (Cint,), fd(io)) == 0 ||
            reject("qualification file fsync failed")
        completed = true
    finally
        close(io)
        if !completed
            try
                rm(selected)
            catch
            end
        end
    end
    document
end

end
