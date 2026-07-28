"""Durable, replayable exhaustion evidence for multiplicity-free L0 search.

One completed subtree produces one immutable file.  No algebraic inner-loop
checkpoint is written.  An operational stop leaves explicit pending subtrees
and has no scientific terminal force.  A release-facing exhaustion statement
exists only after a fresh replay reconstructs the deterministic prefix cover,
reruns every subtree, rechecks every accepted ring, and reproduces every
counter and accepted-leaf digest.
"""
module L0Exhaustion

import JSON
import SHA

using ..CanonicalIdentity: canonical_json, loads_exact_json
using ..Enumerate
using ..Verify

export build_plan, validate_plan, run_campaign, replay_exhaustion,
       load_canonical_document, write_replay,
       PLAN_SCHEMA, SUBTREE_SCHEMA, INDEX_SCHEMA, REPLAY_SCHEMA

const PLAN_SCHEMA = "l0-exhaustion-plan@v1"
const SUBTREE_SCHEMA = "l0-subtree-exhaustion@v1"
const INDEX_SCHEMA = "l0-exhaustion-index@v1"
const REPLAY_SCHEMA = "l0-exhaustion-replay@v1"
const RING_SCHEMA = "l0-accepted-ring@v1"
const ENUMERATOR_RULESET =
    "enum-multfree@v1-duality-frobenius-associativity-stabilizer"
const SEARCH_PROFILE = "multiplicity-free-based-rings@v1"
const LEAF_ENCODING = "canonical-exact-json-lines@v1"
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
        "prototype/jl/src/Verify.jl",
        joinpath(@__DIR__, "Verify.jl"),
    ),
    (
        "prototype/jl/src/L0Exhaustion.jl",
        joinpath(@__DIR__, "L0Exhaustion.jl"),
    ),
    (
        "prototype/jl/l0_exhaustion_campaign.jl",
        normpath(joinpath(@__DIR__, "..", "l0_exhaustion_campaign.jl")),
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

struct ExhaustionIntegrityError <: Exception
    message::String
end
Base.showerror(io::IO, error::ExhaustionIntegrityError) =
    print(io, error.message)

require(condition, message) =
    condition || throw(ExhaustionIntegrityError(message))

_canonical_bytes(document) =
    Vector{UInt8}(codeunits(canonical_json(document)))

_sha256_bytes(bytes) =
    SHA.bytes2hex(SHA.sha256(bytes))

_sha256_document(document) =
    _sha256_bytes(_canonical_bytes(document))

function _implementation_sources()
    [
        Dict{String,Any}(
            "path" => label,
            "sha256" => _sha256_bytes(read(path)),
        )
        for (label, path) in IMPLEMENTATION_FILES
    ]
end

function _strict_shape(document, required, label)
    document isa AbstractDict ||
        throw(ExhaustionIntegrityError("$label must be an object"))
    Set(String.(keys(document))) == Set(required) ||
        throw(ExhaustionIntegrityError("$label has an invalid field set"))
end

function _integer_vector(values, label)
    values isa AbstractVector ||
        throw(ExhaustionIntegrityError("$label must be an array"))
    result = Int[]
    for value in values
        value isa Integer && !(value isa Bool) &&
            typemin(Int) <= value <= typemax(Int) ||
            throw(ExhaustionIntegrityError(
                "$label contains a non-addressable integer"))
        push!(result, Int(value))
    end
    result
end

function _subtree_id(rank, dual, prefix)
    digest = _sha256_document(Any[
        "autotqft-l0-subtree@v1",
        ENUMERATOR_RULESET,
        rank,
        dual,
        prefix,
    ])
    "L0S-sha256-" * digest
end

function _subtree_path(layout_index, subtree_index)
    joinpath(
        "subtrees",
        "layout-" * lpad(string(layout_index), 4, '0'),
        "subtree-" * lpad(string(subtree_index), 8, '0') * ".json")
end

"""Build the complete deterministic subtree plan for one finite rank window."""
function build_plan(
        rank::Int;
        prefix_depth::Int = Enumerate.PREFIX_DEPTH,
        code_snapshot::AbstractString)
    rank >= 1 || error("categorical rank must be positive")
    prefix_depth >= 0 || error("prefix depth must be nonnegative")
    snapshot = String(code_snapshot)
    occursin(SNAPSHOT, snapshot) ||
        error("code snapshot must be a full Git or content digest")
    layouts = Any[]
    for (layout_index, dual) in
            enumerate(Enumerate.duality_layouts(rank))
        partition = Enumerate.layout_partition(
            rank, dual; prefix_depth = prefix_depth)
        subtrees = Any[]
        for (subtree_index, prefix) in
                enumerate(partition.prefixes)
            prefix_values = Int.(prefix)
            push!(subtrees, Dict{String,Any}(
                "subtree_index" => subtree_index,
                "subtree_id" =>
                    _subtree_id(rank, dual, prefix_values),
                "prefix" => prefix_values,
                "artifact" =>
                    _subtree_path(layout_index, subtree_index),
            ))
        end
        push!(layouts, Dict{String,Any}(
            "layout_index" => layout_index,
            "dual" => copy(dual),
            "n_orbit_cells" => length(partition.orbits),
            "stabilizer_order" => length(partition.stabilizer),
            "effective_prefix_depth" => partition.prefix_depth,
            "prefix_set_sha256" =>
                _sha256_document([
                    Int.(prefix)
                    for prefix in partition.prefixes
                ]),
            "subtree_count" => length(subtrees),
            "subtrees" => subtrees,
        ))
    end
    body = Dict{String,Any}(
        "schema" => PLAN_SCHEMA,
        "rank" => rank,
        "fusion_multiplicity_window_max" => 1,
        "search_profile" => SEARCH_PROFILE,
        "enumerator_ruleset" => ENUMERATOR_RULESET,
        "code_snapshot" => snapshot,
        "implementation_sources" => _implementation_sources(),
        "requested_prefix_depth" => prefix_depth,
        "layouts" => layouts,
    )
    digest = _sha256_document(body)
    body["plan_sha256"] = digest
    body["plan_id"] = "L0P-sha256-" * digest
    body
end

function validate_plan(plan)
    _strict_shape(
        plan,
        [
            "schema", "rank", "fusion_multiplicity_window_max",
            "search_profile", "enumerator_ruleset", "code_snapshot",
            "implementation_sources", "requested_prefix_depth",
            "layouts", "plan_sha256", "plan_id",
        ],
        "L0 exhaustion plan")
    plan["schema"] == PLAN_SCHEMA ||
        throw(ExhaustionIntegrityError("unsupported L0 plan schema"))
    rank = plan["rank"]
    depth = plan["requested_prefix_depth"]
    rank isa Integer && 1 <= rank <= typemax(Int) ||
        throw(ExhaustionIntegrityError("invalid L0 plan rank"))
    depth isa Integer && 0 <= depth <= typemax(Int) ||
        throw(ExhaustionIntegrityError("invalid L0 plan prefix depth"))
    rebuilt = build_plan(
        Int(rank);
        prefix_depth = Int(depth),
        code_snapshot = String(plan["code_snapshot"]))
    canonical_json(rebuilt) == canonical_json(plan) ||
        throw(ExhaustionIntegrityError(
            "L0 plan does not match the deterministic current partition"))
    plan
end

function _expected_subtrees(plan)
    rows = Any[]
    for layout in plan["layouts"]
        for subtree in layout["subtrees"]
            push!(rows, (layout = layout, subtree = subtree))
        end
    end
    rows
end

function _leaf_less(left, right)
    lp = Int(left["pair_count"])
    rp = Int(right["pair_count"])
    lp != rp && return lp < rp
    Int.(left["canonical_cellvec"]) <
        Int.(right["canonical_cellvec"])
end

function _ring_record(rank, dual, Nd, aut_order)
    key = Enumerate.canonical_key(rank, dual, Nd)
    entries = sort!(collect(Nd); by = first)
    Dict{String,Any}(
        "schema" => RING_SCHEMA,
        "rank" => rank,
        "dual" => copy(dual),
        "aut_order" => aut_order,
        "pair_count" => key[1],
        "canonical_cellvec" => Int.(key[2]),
        "N" => [
            Any[string(a), string(b), string(c), value]
            for ((a, b, c), value) in entries
        ],
    )
end

function _decode_ring(record, expected_rank, expected_dual)
    _strict_shape(
        record,
        [
            "schema", "rank", "dual", "aut_order", "pair_count",
            "canonical_cellvec", "N",
        ],
        "accepted L0 ring")
    record["schema"] == RING_SCHEMA ||
        throw(ExhaustionIntegrityError("unsupported accepted-ring schema"))
    record["rank"] == expected_rank ||
        throw(ExhaustionIntegrityError("accepted ring rank mismatch"))
    Int.(record["dual"]) == Int.(expected_dual) ||
        throw(ExhaustionIntegrityError("accepted ring duality mismatch"))
    Nd = Dict{NTuple{3,Int},Int}()
    for row in record["N"]
        row isa AbstractVector && length(row) == 4 ||
            throw(ExhaustionIntegrityError(
                "accepted ring has malformed fusion row"))
        a = tryparse(Int, String(row[1]))
        b = tryparse(Int, String(row[2]))
        c = tryparse(Int, String(row[3]))
        value = row[4]
        a !== nothing && b !== nothing && c !== nothing &&
            value == 1 ||
            throw(ExhaustionIntegrityError(
                "accepted ring has an invalid fusion coefficient"))
        1 <= a <= expected_rank &&
            1 <= b <= expected_rank &&
            1 <= c <= expected_rank ||
            throw(ExhaustionIntegrityError(
                "accepted ring fusion index is out of range"))
        key = (a, b, c)
        haskey(Nd, key) &&
            throw(ExhaustionIntegrityError(
                "accepted ring repeats a fusion coefficient"))
        Nd[key] = 1
    end
    key = Enumerate.canonical_key(
        expected_rank, Int.(expected_dual), Nd)
    record["pair_count"] == key[1] &&
        Int.(record["canonical_cellvec"]) == Int.(key[2]) ||
        throw(ExhaustionIntegrityError(
            "accepted ring canonical key is inconsistent"))

    labels = string.(1:expected_rank)
    Nstrings = Dict{Tuple{String,String,String},Int}(
        (string(a), string(b), string(c)) => value
        for ((a, b, c), value) in Nd)
    verdict = Verify.verify_based_ring(labels, "1", Nstrings)
    verdict[1] == :PROVED ||
        throw(ExhaustionIntegrityError(
            "accepted L0 ring fails independent rung-0 verification"))

    partition = Enumerate.layout_partition(
        expected_rank, Int.(expected_dual);
        prefix_depth = 0)
    cellvec = Int8[
        get(Nd, (a, b, c), 0)
        for a in 2:expected_rank
        for b in 2:expected_rank
        for c in 2:expected_rank
    ]
    aut_order = 0
    for permutation in partition.stabilizer
        inverse = zeros(Int, expected_rank)
        for a in 1:expected_rank
            inverse[permutation[a]] = a
        end
        relabeled = Int8[
            get(
                Nd,
                (inverse[a], inverse[b], inverse[c]),
                0)
            for a in 2:expected_rank
            for b in 2:expected_rank
            for c in 2:expected_rank
        ]
        relabeled == cellvec && (aut_order += 1)
    end
    record["aut_order"] == aut_order ||
        throw(ExhaustionIntegrityError(
            "accepted ring automorphism order is inconsistent"))
    Nd
end

function _leaf_digest(leaves)
    bytes = Vector{UInt8}(
        codeunits(join(
            (canonical_json(leaf) for leaf in leaves),
            "\n")))
    _sha256_bytes(bytes)
end

function _build_subtree_artifact(plan, layout, subtree)
    rank = Int(plan["rank"])
    dual = Int.(layout["dual"])
    # JSON decoders type an empty array as `Vector{Any}`.  Construct the
    # integer vector explicitly so rank one and a requested prefix depth of
    # zero replay from persisted bytes, not only from an in-memory plan.
    prefix = _integer_vector(subtree["prefix"], "L0 subtree prefix")
    state = Enumerate.enumerate_subtree(
        rank,
        dual,
        prefix;
        prefix_depth = Int(layout["effective_prefix_depth"]))
    leaves = [
        _ring_record(rank, ring_dual, Nd, aut_order)
        for (ring_dual, Nd, aut_order) in state.rings
    ]
    sort!(leaves; lt = _leaf_less)
    for leaf in leaves
        _decode_ring(leaf, rank, dual)
    end
    Dict{String,Any}(
        "schema" => SUBTREE_SCHEMA,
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
        "effective_prefix_depth" =>
            layout["effective_prefix_depth"],
        "completed" => true,
        "counters" => Dict(
            "nodes" => state.nodes,
            "prunes" => state.prunes,
            "leaves" => state.leaves,
            "accepts" => state.accepts,
        ),
        "rung0_rejects" => 0,
        "accepted_leaf_encoding" => LEAF_ENCODING,
        "accepted_leaf_count" => length(leaves),
        "accepted_leaf_sha256" => _leaf_digest(leaves),
        "accepted_leaves" => leaves,
    )
end

function _validate_subtree_artifact(plan, layout, subtree, artifact)
    _strict_shape(
        artifact,
        [
            "schema", "plan_id", "plan_sha256", "code_snapshot",
            "enumerator_ruleset", "rank",
            "fusion_multiplicity_window_max", "layout_index", "dual",
            "subtree_index", "subtree_id", "prefix",
            "n_orbit_cells", "effective_prefix_depth", "completed",
            "counters", "rung0_rejects", "accepted_leaf_encoding",
            "accepted_leaf_count", "accepted_leaf_sha256",
            "accepted_leaves",
        ],
        "L0 subtree artifact")
    artifact["schema"] == SUBTREE_SCHEMA &&
        artifact["plan_id"] == plan["plan_id"] &&
        artifact["plan_sha256"] == plan["plan_sha256"] &&
        artifact["code_snapshot"] == plan["code_snapshot"] &&
        artifact["enumerator_ruleset"] ==
            plan["enumerator_ruleset"] &&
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
        artifact["accepted_leaf_encoding"] == LEAF_ENCODING ||
        throw(ExhaustionIntegrityError(
            "L0 subtree artifact binding is inconsistent"))
    _strict_shape(
        artifact["counters"],
        ["nodes", "prunes", "leaves", "accepts"],
        "L0 subtree counters")
    counters = artifact["counters"]
    all(
        value -> value isa Integer && value >= 0,
        values(counters)) ||
        throw(ExhaustionIntegrityError(
            "L0 subtree counter is invalid"))
    leaves = artifact["accepted_leaves"]
    leaves isa AbstractVector ||
        throw(ExhaustionIntegrityError(
            "accepted L0 leaves must be an array"))
    artifact["accepted_leaf_count"] == length(leaves) &&
        counters["accepts"] == length(leaves) &&
        counters["leaves"] >= counters["accepts"] ||
        throw(ExhaustionIntegrityError(
            "accepted L0 leaf count is inconsistent"))
    issorted(leaves; lt = _leaf_less) ||
        throw(ExhaustionIntegrityError(
            "accepted L0 leaves are not canonically ordered"))
    artifact["accepted_leaf_sha256"] == _leaf_digest(leaves) ||
        throw(ExhaustionIntegrityError(
            "accepted L0 leaf digest mismatch"))
    seen = Set{String}()
    for leaf in leaves
        _decode_ring(
            leaf,
            Int(plan["rank"]),
            Int.(layout["dual"]))
        key = string(
            leaf["pair_count"],
            ":",
            join(Int.(leaf["canonical_cellvec"]), ","))
        key in seen &&
            throw(ExhaustionIntegrityError(
                "accepted L0 leaf is duplicated"))
        push!(seen, key)
    end
    artifact
end

function load_canonical_document(path::AbstractString)
    raw = read(path)
    text = try
        String(copy(raw))
    catch error
        throw(ExhaustionIntegrityError(
            "L0 artifact is not valid UTF-8: " *
            sprint(showerror, error)))
    end
    document = try
        loads_exact_json(text)
    catch error
        throw(ExhaustionIntegrityError(
            "L0 artifact is not strict exact JSON: " *
            sprint(showerror, error)))
    end
    raw == _canonical_bytes(document) ||
        throw(ExhaustionIntegrityError(
            "L0 artifact bytes are not canonical exact JSON"))
    document
end

function _write_new_canonical(path, document)
    bytes = _canonical_bytes(document)
    mkpath(dirname(path))
    if isfile(path)
        read(path) == bytes ||
            throw(ExhaustionIntegrityError(
                "immutable L0 artifact already exists with different bytes"))
        return false
    end
    temporary, io = mktemp(dirname(path))
    try
        write(io, bytes)
        flush(io)
        close(io)
        try
            mv(temporary, path; force = false)
        catch error
            if isfile(path) && read(path) == bytes
                rm(temporary; force = true)
                return false
            end
            rethrow(error)
        end
    catch
        isopen(io) && close(io)
        isfile(temporary) && rm(temporary; force = true)
        rethrow()
    end
    true
end

function _replace_canonical(path, document)
    bytes = _canonical_bytes(document)
    mkpath(dirname(path))
    temporary, io = mktemp(dirname(path))
    try
        write(io, bytes)
        flush(io)
        close(io)
        mv(temporary, path; force = true)
    catch
        isopen(io) && close(io)
        isfile(temporary) && rm(temporary; force = true)
        rethrow()
    end
    nothing
end

function _actual_subtree_files(root)
    subtree_root = joinpath(root, "subtrees")
    isdir(subtree_root) || return String[]
    paths = String[]
    for (directory, _, files) in walkdir(subtree_root)
        for file in files
            endswith(file, ".json") || continue
            push!(
                paths,
                replace(
                    relpath(joinpath(directory, file), root),
                    '\\' => '/'))
        end
    end
    sort!(paths)
end

function _campaign_index(plan, root)
    items = Any[]
    completed = 0
    for row in _expected_subtrees(plan)
        relative = String(row.subtree["artifact"])
        path = joinpath(root, split(relative, '/')...)
        if isfile(path)
            artifact = load_canonical_document(path)
            _validate_subtree_artifact(
                plan, row.layout, row.subtree, artifact)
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
        "schema" => INDEX_SCHEMA,
        "plan_id" => plan["plan_id"],
        "plan_sha256" => plan["plan_sha256"],
        "rank" => plan["rank"],
        "fusion_multiplicity_window_max" => 1,
        "completed_subtrees" => completed,
        "pending_subtrees" => total - completed,
        "total_subtrees" => total,
        "campaign_state" =>
            completed == total ?
                "COMPLETE_UNREPLAYED" :
                "PARTIAL_NONTERMINAL",
        "scientific_exhaustion_claim" => false,
        "items" => items,
    )
end

function _validate_existing_index(plan, root)
    path = joinpath(root, "index.json")
    isfile(path) || return nothing
    index = load_canonical_document(path)
    _strict_shape(
        index,
        [
            "schema", "plan_id", "plan_sha256", "rank",
            "fusion_multiplicity_window_max", "completed_subtrees",
            "pending_subtrees", "total_subtrees", "campaign_state",
            "scientific_exhaustion_claim", "items",
        ],
        "L0 exhaustion index")
    index["schema"] == INDEX_SCHEMA &&
        index["plan_id"] == plan["plan_id"] &&
        index["plan_sha256"] == plan["plan_sha256"] &&
        index["rank"] == plan["rank"] &&
        index["fusion_multiplicity_window_max"] == 1 &&
        index["scientific_exhaustion_claim"] === false ||
        throw(ExhaustionIntegrityError(
            "persisted L0 index binding is inconsistent"))
    expected = _expected_subtrees(plan)
    items = index["items"]
    items isa AbstractVector &&
        length(items) == length(expected) ||
        throw(ExhaustionIntegrityError(
            "persisted L0 index item set is incomplete"))
    completed = 0
    for (item, row) in zip(items, expected)
        _strict_shape(
            item,
            [
                "subtree_id", "artifact", "state",
                "artifact_sha256",
            ],
            "L0 exhaustion index item")
        item["subtree_id"] == row.subtree["subtree_id"] &&
            item["artifact"] == row.subtree["artifact"] ||
            throw(ExhaustionIntegrityError(
                "persisted L0 index item binding is inconsistent"))
        artifact_path = joinpath(
            root,
            split(String(item["artifact"]), '/')...)
        if item["state"] == "COMPLETED_UNREPLAYED"
            item["artifact_sha256"] isa AbstractString &&
                isfile(artifact_path) &&
                _sha256_bytes(read(artifact_path)) ==
                    item["artifact_sha256"] ||
                throw(ExhaustionIntegrityError(
                    "completed L0 subtree changed after indexing"))
            completed += 1
        elseif item["state"] == "PENDING"
            item["artifact_sha256"] === nothing ||
                throw(ExhaustionIntegrityError(
                    "pending L0 subtree has an artifact digest"))
            # An artifact may exist here after a crash between its immutable
            # publication and the derived-index replacement.  The ordinary
            # artifact validator below recovers it without recomputation.
        else
            throw(ExhaustionIntegrityError(
                "persisted L0 index has an invalid item state"))
        end
    end
    total = length(expected)
    pending = total - completed
    index["completed_subtrees"] == completed &&
        index["pending_subtrees"] == pending &&
        index["total_subtrees"] == total &&
        index["campaign_state"] ==
            (pending == 0 ?
                "COMPLETE_UNREPLAYED" :
                "PARTIAL_NONTERMINAL") ||
        throw(ExhaustionIntegrityError(
            "persisted L0 index counters are inconsistent"))
    index
end

"""Run missing subtrees, writing exactly once after each subtree completes.

``operational_max_new_subtrees=0`` disables the operational stop.  A positive
value deliberately leaves every unselected subtree as ``PENDING`` and cannot
produce a scientific exhaustion claim.
"""
function run_campaign(
        plan,
        root::AbstractString;
        operational_max_new_subtrees::Int = 0)
    validate_plan(plan)
    operational_max_new_subtrees >= 0 ||
        error("operational subtree stop must be nonnegative")
    root_path = String(root)
    plan_path = joinpath(root_path, "plan.json")
    _write_new_canonical(plan_path, plan)
    _validate_existing_index(plan, root_path)

    expected = _expected_subtrees(plan)
    expected_paths = Set(
        String(row.subtree["artifact"]) for row in expected)
    actual_paths = Set(_actual_subtree_files(root_path))
    isempty(setdiff(actual_paths, expected_paths)) ||
        throw(ExhaustionIntegrityError(
            "unexpected subtree artifact is present"))

    missing = Any[]
    for row in expected
        path = joinpath(
            root_path,
            split(String(row.subtree["artifact"]), '/')...)
        if isfile(path)
            artifact = load_canonical_document(path)
            _validate_subtree_artifact(
                plan, row.layout, row.subtree, artifact)
        else
            push!(missing, row)
        end
    end
    selected =
        operational_max_new_subtrees == 0 ?
            missing :
            missing[
                1:min(
                    operational_max_new_subtrees,
                    length(missing))]
    Threads.@threads for index in eachindex(selected)
        row = selected[index]
        artifact = _build_subtree_artifact(
            plan, row.layout, row.subtree)
        path = joinpath(
            root_path,
            split(String(row.subtree["artifact"]), '/')...)
        _write_new_canonical(path, artifact)
    end
    index = _campaign_index(plan, root_path)
    _replace_canonical(joinpath(root_path, "index.json"), index)
    index
end

"""Freshly replay every subtree and return the release-grade ring union."""
function replay_exhaustion(plan, root::AbstractString)
    validate_plan(plan)
    root_path = String(root)
    persisted_plan = load_canonical_document(
        joinpath(root_path, "plan.json"))
    canonical_json(persisted_plan) == canonical_json(plan) ||
        throw(ExhaustionIntegrityError(
            "persisted L0 plan differs from the replay request"))
    expected = _expected_subtrees(plan)
    expected_paths = Set(
        String(row.subtree["artifact"]) for row in expected)
    actual_paths = Set(_actual_subtree_files(root_path))
    actual_paths == expected_paths ||
        throw(ExhaustionIntegrityError(
            "L0 subtree cover is incomplete or contains extras"))

    all_leaves = Any[]
    for row in expected
        path = joinpath(
            root_path,
            split(String(row.subtree["artifact"]), '/')...)
        artifact = load_canonical_document(path)
        _validate_subtree_artifact(
            plan, row.layout, row.subtree, artifact)
        replayed = _build_subtree_artifact(
            plan, row.layout, row.subtree)
        canonical_json(replayed) == canonical_json(artifact) ||
            throw(ExhaustionIntegrityError(
                "fresh L0 subtree replay differs from persisted evidence"))
        append!(all_leaves, artifact["accepted_leaves"])
    end
    sort!(all_leaves; lt = _leaf_less)
    identities = [
        string(
            leaf["pair_count"],
            ":",
            join(Int.(leaf["canonical_cellvec"]), ","))
        for leaf in all_leaves
    ]
    length(Set(identities)) == length(identities) ||
        throw(ExhaustionIntegrityError(
            "accepted L0 ring appears in multiple subtrees"))
    result = Dict{String,Any}(
        "schema" => REPLAY_SCHEMA,
        "plan_id" => plan["plan_id"],
        "plan_sha256" => plan["plan_sha256"],
        "code_snapshot" => plan["code_snapshot"],
        "enumerator_ruleset" => plan["enumerator_ruleset"],
        "rank" => plan["rank"],
        "fusion_multiplicity_window_max" => 1,
        "replayed_subtrees" => length(expected),
        "accepted_ring_count" => length(all_leaves),
        "accepted_ring_encoding" => LEAF_ENCODING,
        "accepted_ring_list_sha256" =>
            _leaf_digest(all_leaves),
        "checks" => Dict(
            "deterministic_plan_rebuilt" => true,
            "prefix_cover_exact" => true,
            "all_subtrees_completed" => true,
            "all_subtrees_freshly_replayed" => true,
            "all_counters_reproduced" => true,
            "all_accepted_leaf_digests_reproduced" => true,
            "all_accepted_rings_rung0_proved" => true,
            "accepted_ring_union_disjoint" => true,
        ),
        "scientific_exhaustion_claim" => true,
        "claim_grade" => "REPLAYED_EXHAUSTION",
        "rings" => all_leaves,
    )
    result
end

function write_replay(path::AbstractString, result)
    result isa AbstractDict &&
        get(result, "schema", nothing) == REPLAY_SCHEMA &&
        get(result, "scientific_exhaustion_claim", false) === true ||
        throw(ExhaustionIntegrityError(
            "refusing to write a nonterminal L0 replay result"))
    _write_new_canonical(String(path), result)
end

end
