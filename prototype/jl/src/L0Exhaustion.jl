"""One complete-subtree owner for the three multiplicity-free ring searches.

The reference, partial-canonical and incremental-associativity algorithms keep
their own rules, counters and existing evidence schemas. Only complete,
validated subtrees can be reused under the same attempt contract. Fresh replay
reruns every subtree; it does not constitute an independent second algorithm.
The candidate profiles do not inherit the reference profile's release claim.
Historical campaigns are read/replayed with their bound producing source.
"""
module L0Exhaustion

import JSON
import SHA
using ..CanonicalIdentity: canonical_json, loads_exact_json
using ..Enumerate
using ..Verify

export build_plan, validate_plan, campaign_status, run_campaign, replay_exhaustion,
       load_canonical_document, write_replay,
       PLAN_SCHEMA, SUBTREE_SCHEMA, INDEX_SCHEMA, REPLAY_SCHEMA,
       REFERENCE_EXECUTION_PROFILE, PARTIAL_EXECUTION_PROFILE,
       INCREMENTAL_EXECUTION_PROFILE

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

const REFERENCE_EXECUTION_PROFILE = "REFERENCE_V1"
const PARTIAL_EXECUTION_PROFILE = "PARTIAL_CANONICAL_REFERENCE_V2"
const INCREMENTAL_EXECUTION_PROFILE =
    "PARTIAL_CANONICAL_INCREMENTAL_ASSOCIATIVITY_V3"
const PARTIAL_PLAN_SCHEMA = "l0-partial-canonical-exhaustion-plan@v2-candidate"
const PARTIAL_SUBTREE_SCHEMA = "l0-partial-canonical-subtree@v2-candidate"
const PARTIAL_INDEX_SCHEMA = "l0-partial-canonical-index@v2-candidate"
const PARTIAL_REPLAY_SCHEMA = "l0-partial-canonical-replay@v2-candidate"
const PARTIAL_ENUMERATOR_RULESET =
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
const PARTIAL_IMPLEMENTATION_FILES = [
    IMPLEMENTATION_FILES...,
    ("prototype/jl/src/L0PartialCanonicalPruningCandidate.jl",
     joinpath(@__DIR__, "L0PartialCanonicalPruningCandidate.jl")),
    ("prototype/jl/src/L0IncrementalAssociativityCandidate.jl",
     joinpath(@__DIR__, "L0IncrementalAssociativityCandidate.jl")),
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
    PARTIAL_IMPLEMENTATION_FILES...,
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

struct ExhaustionIntegrityError <: Exception
    message::String
end
Base.showerror(io::IO, error::ExhaustionIntegrityError) =
    print(io, error.message)

reject(message) = throw(ExhaustionIntegrityError(message))
_canonical_bytes(document) = Vector{UInt8}(codeunits(canonical_json(document)))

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

function _subtree_path(layout_index, subtree_index)
    joinpath(
        "subtrees",
        "layout-" * lpad(string(layout_index), 4, '0'),
        "subtree-" * lpad(string(subtree_index), 8, '0') * ".json")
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
    record["rank"] isa Integer && !(record["rank"] isa Bool) &&
        record["rank"] == expected_rank ||
        throw(ExhaustionIntegrityError("accepted ring rank mismatch"))
    _integer_vector(record["dual"], "accepted ring duality") == Int.(expected_dual) ||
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
            value isa Integer && !(value isa Bool) && value == 1 ||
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
    record["pair_count"] isa Integer && !(record["pair_count"] isa Bool) &&
        record["pair_count"] == key[1] &&
        _integer_vector(record["canonical_cellvec"], "accepted ring cells") == Int.(key[2]) ||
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
    record["aut_order"] isa Integer && !(record["aut_order"] isa Bool) &&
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



function _incremental_candidate()
    parent = parentmodule(@__MODULE__)
    isdefined(parent, :L0IncrementalAssociativityCandidate) ||
        reject("incremental incremental implementation is not loaded")
    getfield(parent, :L0IncrementalAssociativityCandidate)
end

function _sha256_bytes(bytes)
    SHA.bytes2hex(SHA.sha256(bytes))
end

function _sha256_document(document)
    _sha256_bytes(_canonical_bytes(document))
end

function _profile(execution_profile)
    execution_profile isa AbstractString || reject("L0 execution profile is not a string")
    execution_profile == REFERENCE_EXECUTION_PROFILE && return (
        plan_schema=PLAN_SCHEMA, subtree_schema=SUBTREE_SCHEMA,
        index_schema=INDEX_SCHEMA, replay_schema=REPLAY_SCHEMA,
        enumerator_ruleset=ENUMERATOR_RULESET,
        implementation_files=IMPLEMENTATION_FILES,
        partial=false, incremental=false,
    )
    execution_profile == PARTIAL_EXECUTION_PROFILE && return (
        plan_schema=PARTIAL_PLAN_SCHEMA, subtree_schema=PARTIAL_SUBTREE_SCHEMA,
        index_schema=PARTIAL_INDEX_SCHEMA, replay_schema=PARTIAL_REPLAY_SCHEMA,
        enumerator_ruleset=PARTIAL_ENUMERATOR_RULESET,
        implementation_files=PARTIAL_IMPLEMENTATION_FILES,
        partial=true, incremental=false,
    )
    execution_profile == INCREMENTAL_EXECUTION_PROFILE && return (
        plan_schema=INCREMENTAL_PLAN_SCHEMA, subtree_schema=INCREMENTAL_SUBTREE_SCHEMA,
        index_schema=INCREMENTAL_INDEX_SCHEMA, replay_schema=INCREMENTAL_REPLAY_SCHEMA,
        enumerator_ruleset=INCREMENTAL_ENUMERATOR_RULESET,
        implementation_files=INCREMENTAL_IMPLEMENTATION_FILES,
        partial=true, incremental=true,
    )
    reject("unsupported L0 execution profile")
end

function _plan_profile(plan)
    plan isa AbstractDict || reject("L0 plan is not an object")
    profile = get(plan, "execution_profile",
        get(plan, "schema", nothing) == PLAN_SCHEMA ?
            REFERENCE_EXECUTION_PROFILE : PARTIAL_EXECUTION_PROFILE)
    selected = _profile(profile)
    get(plan, "schema", nothing) == selected.plan_schema &&
        get(plan, "enumerator_ruleset", nothing) ==
            selected.enumerator_ruleset ||
        reject("L0 execution profile and schema differ")
    selected
end

function _implementation_sources(execution_profile=REFERENCE_EXECUTION_PROFILE)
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
    raw == vcat(_canonical_bytes(document), UInt8('\n')) ||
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
        "json_package_version" => string(Base.pkgversion(JSON)),
        "julia_threads" => Threads.nthreads(),
    )
end

function _subtree_id(rank, dual, prefix, enumerator_ruleset=ENUMERATOR_RULESET)
    if enumerator_ruleset == ENUMERATOR_RULESET
        return "L0S-sha256-" * _sha256_document(Any[
            "autotqft-l0-subtree@v1", ENUMERATOR_RULESET, rank, dual, prefix])
    end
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
        execution_profile::AbstractString = REFERENCE_EXECUTION_PROFILE)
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
                "artifact" => _subtree_path(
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
        "requested_prefix_depth" => prefix_depth,
        "layouts" => layouts,
    )
    if profile.partial
        body["runtime_profile"] = _runtime_profile()
        body["authorities"] = deepcopy(_FALSE_AUTHORITIES)
    end
    if profile.incremental
        body["execution_profile"] = INCREMENTAL_EXECUTION_PROFILE
        body["incremental_associativity_activated"] = true
        body["activation_evidence"] = _activation_reference()
    end
    digest = _sha256_document(body)
    body["plan_sha256"] = digest
    body["plan_id"] =
        (profile.incremental ? "L0PC3P-sha256-" :
         profile.partial ? "L0PC2P-sha256-" : "L0P-sha256-") * digest
    body
end

function validate_plan(plan)
    profile = _plan_profile(plan)
    expected_fields = [
        "schema", "rank", "fusion_multiplicity_window_max",
        "search_profile", "enumerator_ruleset", "code_snapshot",
        "implementation_sources", "requested_prefix_depth",
        "layouts", "plan_sha256", "plan_id",
    ]
    profile.partial && append!(expected_fields, ["runtime_profile", "authorities"])
    if profile.incremental
        append!(expected_fields, [
            "execution_profile", "incremental_associativity_activated",
            "activation_evidence",
        ])
    end
    _strict_shape(
        plan,
        expected_fields,
        "L0 partial-canonical plan")
    plan["schema"] == profile.plan_schema ||
        reject("unsupported L0 plan schema")
    rank = plan["rank"]
    depth = plan["requested_prefix_depth"]
    rank isa Integer && !(rank isa Bool) && rank >= 1 ||
        reject("invalid L0 plan rank")
    depth isa Integer && !(depth isa Bool) && depth >= 0 ||
        reject("invalid L0 plan prefix depth")
    (!profile.partial || plan["authorities"] == _FALSE_AUTHORITIES) ||
        reject("L0 plan crossed its authority boundary")
    if profile.incremental
        plan["execution_profile"] == INCREMENTAL_EXECUTION_PROFILE &&
            plan["incremental_associativity_activated"] === true &&
            plan["activation_evidence"] == _activation_reference() ||
            reject("incremental activation evidence differs")
    end
    rebuilt = build_plan(
        Int(rank);
        prefix_depth = Int(depth),
        code_snapshot = String(plan["code_snapshot"]),
        execution_profile = profile.incremental ?
            INCREMENTAL_EXECUTION_PROFILE :
            profile.partial ? PARTIAL_EXECUTION_PROFILE : REFERENCE_EXECUTION_PROFILE)
    canonical_json(rebuilt) == canonical_json(plan) ||
        reject("L0 plan differs from the deterministic current partition")
    plan
end

function _incremental_layout_plans(plan)
    profile = _plan_profile(plan)
    profile.incremental || return Dict{Int,Any}()
    result = Dict{Int,Any}()
    for layout in plan["layouts"]
        layout_index = Int(layout["layout_index"])
        haskey(result, layout_index) &&
            reject("incremental layout index is duplicated")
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
            reject("incremental incremental layout plan differs from persisted cover")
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
        _integer_vector(
            subtree["prefix"], "L0 subtree prefix")
    catch error
        reject(sprint(showerror, error))
    end
    observed = if !profile.partial
        execution_plan === nothing || reject("reference subtree received an incremental plan")
        Enumerate.enumerate_subtree(rank, dual, prefix;
            prefix_depth=Int(layout["effective_prefix_depth"]))
    elseif profile.incremental
        incremental = _incremental_candidate()
        execution_plan isa incremental.IncrementalLayoutPlan ||
            reject("incremental subtree lacks its prepared incremental layout plan")
        execution_plan.n == rank && execution_plan.dual == dual ||
            reject("incremental subtree incremental layout binding differs")
        incremental.enumerate_incremental_subtree(
            execution_plan,
            prefix;
            progress_callback=progress_callback)
    else
        execution_plan === nothing ||
            reject("L0 subtree received an incremental layout plan")
        partial = getfield(parentmodule(@__MODULE__), :L0PartialCanonicalPruningCandidate)
        partial.enumerate_candidate_subtree(
            rank,
            dual,
            prefix;
            prefix_depth=Int(layout["effective_prefix_depth"]),
            progress_callback=progress_callback)
    end
    state = profile.partial ? observed.state : observed
    leaves = [
        _ring_record(rank, ring_dual, tensor, automorphisms)
        for (ring_dual, tensor, automorphisms) in state.rings
    ]
    sort!(leaves; lt = _leaf_less)
    for leaf in leaves
        _decode_ring(leaf, rank, dual)
    end
    counters = Dict{String,Any}(
        "nodes" => state.nodes,
        (profile.partial ? "associativity_prunes" : "prunes") => state.prunes,
        "leaves" => state.leaves,
        "accepts" => state.accepts,
    )
    profile.partial && (counters["canonical_prunes"] = observed.canonical_prunes)
    if profile.incremental
        counters["incremental_associativity_equation_checks"] =
            observed.associativity_equation_checks
    end
    artifact = Dict{String,Any}(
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
        "accepted_leaf_encoding" => LEAF_ENCODING,
        "accepted_leaf_count" => length(leaves),
        "accepted_leaf_sha256" => _leaf_digest(leaves),
        "accepted_leaves" => leaves,
    )
    profile.partial && (artifact["authorities"] = deepcopy(_FALSE_AUTHORITIES))
    artifact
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

function _parallel_each!(action, items; parallel=true)
    if !parallel || Threads.nthreads() == 1 || length(items) <= 1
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
            (profile.partial ? ["authorities"] : String[])...,
        ],
        "L0 partial-canonical subtree artifact")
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
            LEAF_ENCODING &&
        (!profile.partial || artifact["authorities"] == _FALSE_AUTHORITIES) ||
        reject("L0 subtree artifact binding is inconsistent")
    counters = artifact["counters"]
    counter_fields = profile.partial ?
        ["nodes", "associativity_prunes", "canonical_prunes", "leaves", "accepts"] :
        ["nodes", "prunes", "leaves", "accepts"]
    profile.incremental &&
        push!(counter_fields, "incremental_associativity_equation_checks")
    _strict_shape(
        counters,
        counter_fields,
        "L0 partial-canonical subtree counters")
    all(
        value -> value isa Integer && !(value isa Bool) && value >= 0,
        values(counters)) || reject("L0 subtree counter is invalid")
    leaves = artifact["accepted_leaves"]
    leaves isa AbstractVector || reject("L0 accepted leaves are not an array")
    artifact["accepted_leaf_count"] == length(leaves) &&
        counters["accepts"] == length(leaves) &&
        counters["leaves"] >= counters["accepts"] ||
        reject("L0 accepted leaf count is inconsistent")
    issorted(leaves; lt = _leaf_less) ||
        reject("L0 accepted leaves are not canonically ordered")
    artifact["accepted_leaf_sha256"] ==
        _leaf_digest(leaves) ||
        reject("L0 accepted leaf digest mismatch")
    seen = Set{String}()
    for leaf in leaves
        _decode_ring(
            leaf, Int(plan["rank"]), Int.(layout["dual"]))
        key = string(
            leaf["pair_count"], ":",
            join(Int.(leaf["canonical_cellvec"]), ","))
        key in seen && reject("L0 accepted leaf is duplicated")
        push!(seen, key)
    end
    artifact
end

_path_exists(path) = ispath(path) || islink(path)

function _require_existing_directory_chain(path)
    selected = abspath(String(path))
    islink(selected) && reject("L0 output path has a symbolic-link component")
    isdir(selected) || reject("L0 output directory is missing")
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
    selected = _require_regular_file(path, "L0 canonical artifact")
    raw = read(selected)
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

function _fsync(io, label)
    result = ccall(:fsync, Cint, (Cint,), fd(io))
    result == 0 || reject(label * " fsync failed")
    nothing
end

function _fsync_directory(path)
    islink(path) && reject("L0 output directory is a symbolic link")
    isdir(path) || reject("L0 output directory is missing")
    io = try
        Base.Filesystem.open(
            path,
            Base.JL_O_RDONLY | Base.JL_O_CLOEXEC | Base.JL_O_NOFOLLOW)
    catch error
        reject("L0 output directory could not be opened without links: " *
               sprint(showerror, error))
    end
    try
        _fsync(io, "L0 output directory")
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
    parent_input == selected && reject("L0 output directory has no existing root")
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
    bytes = _canonical_bytes(document)
    if _path_exists(output)
        _require_regular_file(output, "immutable L0 artifact")
        read(output) == bytes ||
            reject("immutable L0 artifact already exists with different bytes")
        return false
    end
    temporary, io = mktemp(directory; cleanup=false)
    linked = false
    try
        write(io, bytes)
        flush(io)
        _fsync(io, "L0 artifact file")
        close(io)
        _path_exists(output) &&
            reject("L0 artifact appeared before publication")
        Base.Filesystem.hardlink(temporary, output)
        linked = true
        rm(temporary)
        _fsync_directory(directory)
        _require_regular_file(output, "published L0 artifact")
        read(output) == bytes || reject("published L0 artifact bytes changed")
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
                _require_regular_file(output, "concurrent L0 artifact")
                if read(output) == bytes
                    _fsync_directory(directory)
                    return false
                end
            catch
            end
        end
        reject("L0 artifact publication failed: " * sprint(showerror, error))
    end
end

function _replace_canonical(path, document)
    selected = abspath(String(path))
    directory = _ensure_directory(dirname(selected))
    output = joinpath(directory, basename(selected))
    if _path_exists(output)
        _require_regular_file(output, "replaceable L0 artifact")
    end
    bytes = _canonical_bytes(document)
    temporary, io = mktemp(directory; cleanup=false)
    try
        write(io, bytes)
        flush(io)
        _fsync(io, "L0 derived index file")
        close(io)
        mv(temporary, output; force=true)
        _fsync_directory(directory)
        _require_regular_file(output, "published L0 derived index")
        read(output) == bytes ||
            reject("published L0 derived index bytes changed")
    catch error
        isopen(io) && try
            close(io)
        catch
        end
        _path_exists(temporary) && try
            rm(temporary; force=true)
        catch
        end
        reject("L0 derived index publication failed: " *
               sprint(showerror, error))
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
    profile = _plan_profile(plan)
    items = Any[]
    completed = 0
    for row in _expected_subtrees(plan)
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
    index = Dict{String,Any}(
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
        "items" => items,
    )
    if profile.partial
        index["candidate_replay_complete"] = false
        index["authorities"] = deepcopy(_FALSE_AUTHORITIES)
    else
        index["scientific_exhaustion_claim"] = false
    end
    index
end

function _validate_existing_index(plan, root)
    profile = _plan_profile(plan)
    path = joinpath(root, "index.json")
    _path_exists(path) || return nothing
    index = load_canonical_document(path)
    _strict_shape(
        index,
        [
            "schema", "plan_id", "plan_sha256", "rank",
            "fusion_multiplicity_window_max", "completed_subtrees",
            "pending_subtrees", "total_subtrees", "campaign_state",
            "items",
            (profile.partial ? ["candidate_replay_complete", "authorities"] :
             ["scientific_exhaustion_claim"])...,
        ],
        "persisted L0 index")
    index["schema"] == profile.index_schema &&
        index["plan_id"] == plan["plan_id"] &&
        index["plan_sha256"] == plan["plan_sha256"] &&
        index["rank"] == plan["rank"] &&
        index["fusion_multiplicity_window_max"] == 1 &&
        (profile.partial ?
            index["candidate_replay_complete"] === false &&
                index["authorities"] == _FALSE_AUTHORITIES :
            index["scientific_exhaustion_claim"] === false) ||
        reject("persisted L0 index binding is inconsistent")
    expected = _expected_subtrees(plan)
    items = index["items"]
    items isa AbstractVector && length(items) == length(expected) ||
        reject("persisted L0 index item set is incomplete")
    completed = 0
    for (item, row) in zip(items, expected)
        try
            _strict_shape(
                item,
                ["subtree_id", "artifact", "state", "artifact_sha256"],
                "persisted L0 index item")
        catch error
            reject(sprint(showerror, error))
        end
        item["subtree_id"] == row.subtree["subtree_id"] &&
            item["artifact"] == row.subtree["artifact"] ||
            reject("persisted L0 index item binding is inconsistent")
        artifact_path = joinpath(
            root, split(String(item["artifact"]), '/')...)
        if item["state"] == "COMPLETED_UNREPLAYED"
            item["artifact_sha256"] isa AbstractString ||
                reject("completed L0 subtree has no artifact digest")
            _require_regular_file(artifact_path, "completed L0 subtree")
            _sha256_bytes(read(artifact_path)) == item["artifact_sha256"] ||
                reject("completed L0 subtree changed after indexing")
            completed += 1
        elseif item["state"] == "PENDING"
            item["artifact_sha256"] === nothing ||
                reject("pending L0 subtree has an artifact digest")
            # The complete immutable artifact may already exist after a crash
            # between its publication and replacement of this derived index.
            # run_campaign deep-validates it before deriving the next index.
        else
            reject("persisted L0 index has an invalid item state")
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
        reject("persisted L0 index counters are not integers")
    index["completed_subtrees"] == completed &&
        index["pending_subtrees"] == pending &&
        index["total_subtrees"] == total &&
        index["campaign_state"] ==
            (pending == 0 ? "COMPLETE_UNREPLAYED" : "PARTIAL_NONTERMINAL") ||
        reject("persisted L0 index counters are inconsistent")
    index
end

"""Deep-validate the current immutable subtree inventory without computing."""
function campaign_status(plan, root::AbstractString)
    validate_plan(plan)
    root_path = _require_existing_directory_chain(String(root))
    persisted_plan = load_canonical_document(joinpath(root_path, "plan.json"))
    canonical_json(persisted_plan) == canonical_json(plan) ||
        reject("persisted L0 plan differs from the current exact contract")
    _validate_existing_index(plan, root_path)
    expected = _expected_subtrees(plan)
    expected_paths = Set(String(row.subtree["artifact"]) for row in expected)
    actual_paths = Set(_actual_subtree_files(root_path))
    isempty(setdiff(actual_paths, expected_paths)) ||
        reject("unexpected L0 subtree artifact is present")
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
    expected = _expected_subtrees(plan)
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

function replay_exhaustion(plan, root::AbstractString; progress_callback=nothing)
    validate_plan(plan)
    root_path = String(root)
    persisted_plan = load_canonical_document(joinpath(root_path, "plan.json"))
    canonical_json(persisted_plan) == canonical_json(plan) ||
        reject("persisted L0 plan differs from replay request")
    expected = _expected_subtrees(plan)
    expected_paths = Set(String(row.subtree["artifact"]) for row in expected)
    actual_paths = Set(_actual_subtree_files(root_path))
    actual_paths == expected_paths ||
        reject("L0 subtree cover is incomplete or contains extras")
    persisted = Vector{Any}(undef, length(expected))
    serialized_progress = _serialized_progress(progress_callback)
    execution_plans = _incremental_layout_plans(plan)
    # The reference replay has always been serial, including its typed
    # integrity failures. Candidate replay retains its qualified threading.
    _parallel_each!(expected; parallel=_plan_profile(plan).partial) do ordinal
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
            reject("fresh L0 subtree replay differs from persisted evidence")
        persisted[ordinal] = artifact
    end
    leaves = Any[]
    for artifact in persisted
        append!(leaves, artifact["accepted_leaves"])
    end
    sort!(leaves; lt = _leaf_less)
    identities = [
        string(
            leaf["pair_count"], ":",
            join(Int.(leaf["canonical_cellvec"]), ","))
        for leaf in leaves
    ]
    length(Set(identities)) == length(identities) ||
        reject("L0 accepted ring appears in multiple subtrees")
    checks = Dict{String,Any}(
        "deterministic_plan_rebuilt" => true,
        "prefix_cover_exact" => true,
        "all_subtrees_completed" => true,
        "all_subtrees_freshly_replayed" => true,
        "all_counters_reproduced" => true,
        "all_accepted_leaf_digests_reproduced" => true,
        "all_accepted_rings_rung0_proved" => true,
        "accepted_ring_union_disjoint" => true,
    )
    profile = _plan_profile(plan)
    profile.partial && (checks["partial_canonical_rule_replayed"] = true)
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
        "accepted_ring_encoding" => LEAF_ENCODING,
        "accepted_ring_list_sha256" => _leaf_digest(leaves),
        "checks" => checks,
        "rings" => leaves,
    )
    if profile.partial
        result["candidate_replay_complete"] = true
        result["claim_grade"] = "NONAUTHORITATIVE_CANDIDATE_REPLAY"
        result["authorities"] = deepcopy(_FALSE_AUTHORITIES)
    else
        result["scientific_exhaustion_claim"] = true
        result["claim_grade"] = "REPLAYED_EXHAUSTION"
    end
    if profile.incremental
        result["execution_profile"] = INCREMENTAL_EXECUTION_PROFILE
        result["incremental_associativity_activated"] = true
        result["activation_evidence"] = plan["activation_evidence"]
    end
    result
end

function write_replay(path::AbstractString, result)
    result isa AbstractDict || reject("L0 replay is not an object")
    schema = get(result, "schema", nothing)
    if schema == REPLAY_SCHEMA
        get(result, "scientific_exhaustion_claim", false) === true ||
            reject("refusing to write a nonterminal reference replay")
    elseif schema in (PARTIAL_REPLAY_SCHEMA, INCREMENTAL_REPLAY_SCHEMA)
        get(result, "candidate_replay_complete", false) === true &&
            get(result, "authorities", nothing) == _FALSE_AUTHORITIES ||
            reject("refusing to write an invalid candidate replay")
        if schema == INCREMENTAL_REPLAY_SCHEMA
            get(result, "execution_profile", nothing) == INCREMENTAL_EXECUTION_PROFILE &&
                get(result, "incremental_associativity_activated", false) === true &&
                get(result, "activation_evidence", nothing) == _activation_reference() &&
                get(result["checks"], "incremental_associativity_profile_replayed", false) === true &&
                get(result["checks"], "full_associativity_rechecked_at_every_leaf", false) === true ||
                reject("refusing to write an invalid incremental replay")
        else
            !haskey(result, "execution_profile") &&
                !haskey(result, "incremental_associativity_activated") &&
                !haskey(result, "activation_evidence") ||
                reject("partial replay contains incremental activation fields")
        end
    else
        reject("unsupported L0 replay schema")
    end
    _write_new_canonical(String(path), result)
end

end
