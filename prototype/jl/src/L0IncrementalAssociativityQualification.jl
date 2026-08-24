"""Exact qualification for incremental partial associativity checks.

The qualification compares every subtree in ranks two through seven with the
already-qualified partial-canonical implementation, independently reconstructs
the complete orbit/equation support relation, and typechecks the
rank-independent Lean dependency theorem.  It qualifies only this exact
incremental implementation.  It does not activate a campaign or grant an
exhaustion, release, product, or writer authority.
"""
module L0IncrementalAssociativityQualification

import SHA

using ..CanonicalIdentity: canonical_json, loads_exact_json
using ..Enumerate
using ..L0Exhaustion
using ..L0PartialCanonicalPruningCandidate
using ..L0PartialCanonicalPruningQualification
using ..L0IncrementalAssociativityCandidate

export build_qualification, load_qualification, validate_qualification,
       write_qualification, rank_differential, QUALIFICATION_SCHEMA

const QUALIFICATION_SCHEMA =
    "l0-incremental-associativity-qualification@v1-candidate"
const QUALIFICATION_ID_PREFIX =
    "l0-incremental-associativity-qualification-sha256-"
const QUALIFIED_RANKS = collect(2:7)
const LEAN_VERSION = "4.32.0"
const REPO = normpath(joinpath(@__DIR__, "..", "..", ".."))
const PRIOR_QUALIFICATION_PATH = joinpath(
    REPO, "prototype",
    "l0_partial_canonical_pruning_qualification_v1_candidate.json")
const PRIOR_QUALIFICATION_ID =
    "l0-partial-canonical-pruning-qualification-sha256-" *
    "a374343f9907304f1ad40710042fc8a65ec32ab2dd6d5bfd51106375cbbd5558"

const SOURCE_FILES = [
    ("prototype/jl/src/CanonicalIdentity.jl",
     joinpath(@__DIR__, "CanonicalIdentity.jl")),
    ("prototype/jl/src/Enumerate.jl",
     joinpath(@__DIR__, "Enumerate.jl")),
    ("prototype/jl/src/Verify.jl",
     joinpath(@__DIR__, "Verify.jl")),
    ("prototype/jl/src/L0Exhaustion.jl",
     joinpath(@__DIR__, "L0Exhaustion.jl")),
    ("prototype/jl/src/L0PartialCanonicalPruningCandidate.jl",
     joinpath(@__DIR__, "L0PartialCanonicalPruningCandidate.jl")),
    ("prototype/jl/src/L0PartialCanonicalPruningQualification.jl",
     joinpath(@__DIR__, "L0PartialCanonicalPruningQualification.jl")),
    ("prototype/jl/src/L0IncrementalAssociativityCandidate.jl",
     joinpath(@__DIR__, "L0IncrementalAssociativityCandidate.jl")),
    ("prototype/jl/src/L0IncrementalAssociativityQualification.jl", @__FILE__),
    ("prototype/jl/l0_incremental_associativity_qualification.jl",
     normpath(joinpath(
         @__DIR__, "..", "l0_incremental_associativity_qualification.jl"))),
    ("prototype/schemas/l0_incremental_associativity_qualification_v1_candidate.schema.json",
     normpath(joinpath(
         @__DIR__, "..", "..", "schemas",
         "l0_incremental_associativity_qualification_v1_candidate.schema.json"))),
    ("prototype/lean/IncrementalAssociativity.lean",
     joinpath(REPO, "prototype", "lean", "IncrementalAssociativity.lean")),
    ("prototype/lean/lean-toolchain",
     joinpath(REPO, "prototype", "lean", "lean-toolchain")),
    ("prototype/lean/lakefile.toml",
     joinpath(REPO, "prototype", "lean", "lakefile.toml")),
    ("prototype/jl/Project.toml",
     normpath(joinpath(@__DIR__, "..", "Project.toml"))),
    ("prototype/jl/Manifest.toml",
     normpath(joinpath(@__DIR__, "..", "Manifest.toml"))),
]

const FALSE_AUTHORITIES = Dict{String,Any}(
    "scientific_authority" => false,
    "exhaustion_authority" => false,
    "activation_authority" => false,
    "release_authority" => false,
    "writer_authority" => false,
    "product_authority" => false,
    "resume_authority" => false,
    "standalone_authority" => false,
)

struct QualificationError <: Exception
    message::String
end
Base.showerror(io::IO, error::QualificationError) = print(io, error.message)
reject(message) = throw(QualificationError(message))

_sha256(bytes) = SHA.bytes2hex(SHA.sha256(bytes))
_canonical_bytes(document) = Vector{UInt8}(codeunits(canonical_json(document)))

function _binding(label, path)
    bytes = try
        read(path)
    catch error
        reject("incremental qualification source is unavailable: " *
               sprint(showerror, error))
    end
    Dict{String,Any}(
        "path" => label,
        "byte_count" => length(bytes),
        "sha256" => _sha256(bytes),
    )
end

_source_bindings() = [_binding(label, path) for (label, path) in SOURCE_FILES]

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

function _prior_qualification_reference()
    raw = read(PRIOR_QUALIFICATION_PATH)
    document = L0PartialCanonicalPruningQualification.load_qualification(
        PRIOR_QUALIFICATION_PATH)
    document["qualification_id"] == PRIOR_QUALIFICATION_ID ||
        reject("incremental qualification predecessor identity differs")
    document["body"]["qualification"][
        "partial_canonical_rule_qualified"] === true ||
        reject("partial-canonical predecessor is not qualified")
    document["body"]["qualification"]["candidate_activated"] === false ||
        reject("partial-canonical predecessor activation boundary differs")
    Dict{String,Any}(
        "schema" => document["schema"],
        "qualification_id" => document["qualification_id"],
        "byte_count" => length(raw),
        "sha256" => _sha256(raw),
        "qualified_ranks" => document["body"]["qualified_ranks"],
        "accepted_ring_count" =>
            document["body"]["aggregate"]["accepted_ring_count"],
    )
end

function _exact_lean(path::AbstractString)
    selected = abspath(String(path))
    isfile(selected) && !islink(selected) && realpath(selected) == selected ||
        reject("incremental qualification requires an exact Lean executable")
    selected
end

function _run_lean(path::AbstractString)
    lean = _exact_lean(path)
    environment = Dict{String,String}(
        "PATH" => "/usr/bin:/bin", "LANG" => "C", "LC_ALL" => "C")
    version_out = IOBuffer()
    version_err = IOBuffer()
    try
        run(pipeline(
            setenv(Cmd([lean, "--version"]), environment),
            stdout=version_out, stderr=version_err))
    catch error
        reject("incremental qualification Lean version failed: " *
               sprint(showerror, error))
    end
    version = strip(String(take!(version_out)))
    isempty(take!(version_err)) ||
        reject("incremental qualification Lean version wrote stderr")
    occursin("Lean (version " * LEAN_VERSION * ",", version) ||
        reject("incremental qualification Lean version differs")

    proof_out = IOBuffer()
    proof_err = IOBuffer()
    try
        run(pipeline(
            setenv(Cmd([lean, SOURCE_FILES[11][2]]), environment),
            stdout=proof_out, stderr=proof_err))
    catch error
        reject("incremental associativity theorem did not typecheck: " *
               sprint(showerror, error))
    end
    isempty(take!(proof_out)) && isempty(take!(proof_err)) ||
        reject("incremental associativity theorem wrote unexpected output")
    Dict{String,Any}(
        "implementation" => "Lean",
        "version" => LEAN_VERSION,
        "version_observation" => version,
        "executable_sha256" => _sha256(read(lean)),
        "theorem_names" => Any[
            "AutoTQFT.changedOnlyWithin_agreesOnDisjointSupport",
            "AutoTQFT.computationOutsideChangedOrbitIsPreserved",
            "AutoTQFT.skippedEquationRemainsTrue",
        ],
        "typecheck_exit_zero" => true,
        "typecheck_stdout_empty" => true,
        "typecheck_stderr_empty" => true,
    )
end

function _emit(callback, event)
    callback === nothing && return nothing
    try
        callback(event)
    catch error
        if error isa InterruptException || error isa OutOfMemoryError
            rethrow()
        end
    end
    nothing
end

function _ring_leaves(rank, rings)
    leaves = Any[
        L0Exhaustion._ring_record(rank, Int.(dual), tensor, automorphisms)
        for (dual, tensor, automorphisms) in rings
    ]
    sort!(leaves; lt=L0Exhaustion._leaf_less)
    leaves
end

function _support_edge_count(rank, layout)
    orbit_of = Dict{NTuple{3,Int},Int}()
    for (orbit_index, orbit) in enumerate(layout.orbits), coordinate in orbit
        haskey(orbit_of, coordinate) &&
            reject("incremental watch support has duplicate orbit coordinates")
        orbit_of[coordinate] = orbit_index
    end
    expected_by_orbit = [Int[] for _ in eachindex(layout.orbits)]
    for (equation_index, equation) in enumerate(layout.associativity.equations)
        a, b, c, d = equation
        touched = Set{Int}()
        for e in 1:rank
            for coordinate in (
                    (a, b, e), (e, c, d),
                    (b, c, e), (a, e, d))
                orbit_index = get(orbit_of, coordinate, 0)
                orbit_index == 0 || push!(touched, orbit_index)
            end
        end
        for orbit_index in sort!(collect(touched))
            push!(expected_by_orbit[orbit_index], equation_index)
        end
    end
    expected_by_orbit == layout.associativity.watched_by_orbit ||
        reject("incremental watch support differs from independent reconstruction")
    sum(length, expected_by_orbit)
end

"""Run one complete-rank differential against the qualified predecessor."""
function rank_differential(rank::Int; progress_callback=nothing)
    rank in QUALIFIED_RANKS ||
        reject("incremental rank differential is outside the qualified window")
    layouts = Enumerate.duality_layouts(rank)
    subtree_count = 0
    node_count = 0
    associativity_prunes = 0
    canonical_prunes = 0
    leaf_count = 0
    accept_count = 0
    prefix_equation_checks = 0
    equation_checks = 0
    equation_count = 0
    support_edge_count = 0
    baseline_rings = Any[]
    incremental_rings = Any[]

    for (layout_ordinal, dual) in enumerate(layouts)
        partition = Enumerate.layout_partition(rank, dual)
        layout = L0IncrementalAssociativityCandidate.build_incremental_layout_plan(
            rank, dual; prefix_depth=partition.prefix_depth)
        layout.prefixes == partition.prefixes ||
            reject("incremental layout prefixes differ")
        layout.orbits == partition.orbits ||
            reject("incremental layout orbits differ")
        layout.stabilizer == partition.stabilizer ||
            reject("incremental layout stabilizer differs")
        root = Enumerate.fresh_state(
            rank, dual, layout.orbits, layout.stabilizer)
        Enumerate.assoc_ok_partial(root) ||
            reject("incremental layout fixed-unit root differs")
        equation_count += length(layout.associativity.equations)
        support_edge_count += _support_edge_count(rank, layout)
        prefix_equation_checks += layout.prefix_equation_checks
        equation_checks += layout.prefix_equation_checks

        for (subtree_ordinal, prefix) in enumerate(partition.prefixes)
            baseline =
                L0PartialCanonicalPruningCandidate.enumerate_candidate_subtree(
                    rank, dual, prefix;
                    prefix_depth=partition.prefix_depth)
            incremental =
                L0IncrementalAssociativityCandidate.enumerate_incremental_subtree(
                    layout, prefix)
            baseline.state.nodes == incremental.state.nodes ||
                reject("incremental subtree node count differs")
            baseline.state.prunes == incremental.state.prunes ||
                reject("incremental subtree associativity prune count differs")
            baseline.state.leaves == incremental.state.leaves ||
                reject("incremental subtree leaf count differs")
            baseline.state.accepts == incremental.state.accepts ||
                reject("incremental subtree accepted count differs")
            baseline.canonical_prunes == incremental.canonical_prunes ||
                reject("incremental subtree canonical prune count differs")
            canonical_json(_ring_leaves(rank, baseline.state.rings)) ==
                canonical_json(_ring_leaves(rank, incremental.state.rings)) ||
                reject("incremental subtree accepted rings differ")
            append!(baseline_rings, baseline.state.rings)
            append!(incremental_rings, incremental.state.rings)
            subtree_count += 1
            node_count += incremental.state.nodes
            associativity_prunes += incremental.state.prunes
            canonical_prunes += incremental.canonical_prunes
            leaf_count += incremental.state.leaves
            accept_count += incremental.state.accepts
            equation_checks += incremental.associativity_equation_checks
            if ispow2(subtree_ordinal) ||
                    subtree_ordinal == length(partition.prefixes)
                _emit(progress_callback, (
                    state="OBSERVED", rank=rank,
                    layout_ordinal=layout_ordinal,
                    layout_count=length(layouts),
                    subtree_ordinal=subtree_ordinal,
                    subtree_count=length(partition.prefixes),
                    nodes=node_count,
                    associativity_prunes=associativity_prunes,
                    canonical_prunes=canonical_prunes,
                    associativity_equation_checks=equation_checks,
                ))
            end
        end
    end
    baseline_leaves = _ring_leaves(rank, baseline_rings)
    incremental_leaves = _ring_leaves(rank, incremental_rings)
    canonical_json(baseline_leaves) == canonical_json(incremental_leaves) ||
        reject("incremental complete-rank accepted rings differ")
    digest = L0Exhaustion._leaf_digest(incremental_leaves)
    _emit(progress_callback, (
        state="RETURNED", rank=rank,
        layout_ordinal=length(layouts), layout_count=length(layouts),
        subtree_ordinal=subtree_count, subtree_count=subtree_count,
        nodes=node_count, associativity_prunes=associativity_prunes,
        canonical_prunes=canonical_prunes,
        associativity_equation_checks=equation_checks,
    ))
    Dict{String,Any}(
        "rank" => rank,
        "layout_count" => length(layouts),
        "subtree_count" => subtree_count,
        "node_count" => node_count,
        "associativity_prune_count" => associativity_prunes,
        "canonical_prune_count" => canonical_prunes,
        "leaf_count" => leaf_count,
        "accepted_ring_count" => accept_count,
        "accepted_ring_list_sha256" => digest,
        "incremental_prefix_associativity_equation_checks" =>
            prefix_equation_checks,
        "incremental_associativity_equation_checks" => equation_checks,
        "associativity_equations_per_layout" => (rank - 1)^3 * rank,
        "associativity_equation_count_across_layouts" => equation_count,
        "watch_support_edge_count" => support_edge_count,
        "fixed_unit_root_reference_check" => true,
        "watch_support_independently_reconstructed" => true,
        "complete_subtree_counter_differential" => true,
        "complete_subtree_ring_differential" => true,
        "full_leaf_associativity_check_retained" => true,
    )
end

function _body(code_snapshot, lean_path; progress_callback=nothing)
    members = Any[]
    for rank in QUALIFIED_RANKS
        _emit(progress_callback, (
            state="STARTED", rank=rank,
            layout_ordinal=0,
            layout_count=length(Enumerate.duality_layouts(rank)),
            subtree_ordinal=0, subtree_count=0, nodes=0,
            associativity_prunes=0, canonical_prunes=0,
            associativity_equation_checks=0,
        ))
        push!(members, rank_differential(
            rank; progress_callback=progress_callback))
    end
    Dict{String,Any}(
        "code_snapshot" => String(code_snapshot),
        "qualified_ranks" => copy(QUALIFIED_RANKS),
        "predecessor_qualification" => _prior_qualification_reference(),
        "source_bindings" => _source_bindings(),
        "julia_runtime_profile" => _runtime_profile(),
        "formal_execution" => _run_lean(lean_path),
        "members" => members,
        "aggregate" => Dict{String,Any}(
            "subtree_count" => sum(member["subtree_count"] for member in members),
            "node_count" => sum(member["node_count"] for member in members),
            "accepted_ring_count" =>
                sum(member["accepted_ring_count"] for member in members),
            "incremental_associativity_equation_checks" => sum(
                member["incremental_associativity_equation_checks"]
                for member in members),
            "watch_support_edge_count" =>
                sum(member["watch_support_edge_count"] for member in members),
        ),
        "qualification" => Dict{String,Any}(
            "incremental_associativity_qualified" => true,
            "complete_predecessor_differential" => true,
            "all_watch_supports_independently_reconstructed" => true,
            "rank_independent_formal_theorem_typechecked" => true,
            "candidate_activated" => false,
            "rank8_exhaustion_claimed" => false,
            "performance_threshold_used" => false,
            "sample_or_cap_used" => false,
            "timeout_used" => false,
        ),
        "authorities" => deepcopy(FALSE_AUTHORITIES),
    )
end

function build_qualification(
        code_snapshot::AbstractString, lean_path::AbstractString;
        progress_callback=nothing)
    snapshot = String(code_snapshot)
    occursin(r"\A(?:[0-9a-f]{40}|[0-9a-f]{64})\z", snapshot) ||
        reject("incremental qualification requires a full code snapshot")
    body = _body(snapshot, lean_path; progress_callback=progress_callback)
    document = Dict{String,Any}(
        "schema" => QUALIFICATION_SCHEMA,
        "qualification_id" =>
            QUALIFICATION_ID_PREFIX * _sha256(_canonical_bytes(body)),
        "body" => body,
    )
    validate_qualification(document)
end

function _positive_integer(value, label)
    value isa Integer && !(value isa Bool) && value > 0 ||
        reject("incremental qualification has invalid " * label)
    value
end

function validate_qualification(document)
    document isa AbstractDict || reject("incremental qualification is not an object")
    Set(keys(document)) == Set(["schema", "qualification_id", "body"]) ||
        reject("incremental qualification top-level shape differs")
    document["schema"] == QUALIFICATION_SCHEMA ||
        reject("incremental qualification schema differs")
    body = document["body"]
    body isa AbstractDict || reject("incremental qualification body is not an object")
    Set(keys(body)) == Set([
        "code_snapshot", "qualified_ranks", "predecessor_qualification",
        "source_bindings", "julia_runtime_profile", "formal_execution",
        "members", "aggregate", "qualification", "authorities",
    ]) || reject("incremental qualification body shape differs")
    snapshot = body["code_snapshot"]
    snapshot isa AbstractString &&
        occursin(r"\A(?:[0-9a-f]{40}|[0-9a-f]{64})\z", snapshot) ||
        reject("incremental qualification code snapshot is invalid")
    body["qualified_ranks"] == QUALIFIED_RANKS ||
        reject("incremental qualification rank window differs")
    body["predecessor_qualification"] == _prior_qualification_reference() ||
        reject("incremental qualification predecessor differs")
    body["source_bindings"] == _source_bindings() ||
        reject("incremental qualification source binding differs")
    body["julia_runtime_profile"] == _runtime_profile() ||
        reject("incremental qualification Julia runtime differs")
    body["authorities"] == FALSE_AUTHORITIES ||
        reject("incremental qualification crossed an authority boundary")
    members = body["members"]
    members isa AbstractVector &&
        length(members) == length(QUALIFIED_RANKS) &&
        all(
            member isa AbstractDict &&
            haskey(member, "rank") &&
            member["rank"] isa Integer &&
            !(member["rank"] isa Bool) &&
            member["rank"] == rank
            for (member, rank) in zip(members, QUALIFIED_RANKS)) ||
        reject("incremental qualification member ranks differ")
    required_member_keys = Set([
        "rank", "layout_count", "subtree_count", "node_count",
        "associativity_prune_count", "canonical_prune_count", "leaf_count",
        "accepted_ring_count", "accepted_ring_list_sha256",
        "incremental_prefix_associativity_equation_checks",
        "incremental_associativity_equation_checks",
        "associativity_equations_per_layout",
        "associativity_equation_count_across_layouts",
        "watch_support_edge_count", "fixed_unit_root_reference_check",
        "watch_support_independently_reconstructed",
        "complete_subtree_counter_differential",
        "complete_subtree_ring_differential",
        "full_leaf_associativity_check_retained",
    ])
    predecessor = L0PartialCanonicalPruningQualification.load_qualification(
        PRIOR_QUALIFICATION_PATH)
    predecessor_members = predecessor["body"]["members"]
    for (member, predecessor_member) in zip(members, predecessor_members)
        member isa AbstractDict && Set(keys(member)) == required_member_keys ||
            reject("incremental qualification member shape differs")
        for field in (
                "layout_count", "subtree_count", "node_count",
                "accepted_ring_count", "incremental_associativity_equation_checks",
                "incremental_prefix_associativity_equation_checks",
                "associativity_equations_per_layout",
                "associativity_equation_count_across_layouts",
                "watch_support_edge_count")
            _positive_integer(member[field], field)
        end
        for field in (
                "associativity_prune_count", "canonical_prune_count", "leaf_count")
            value = member[field]
            value isa Integer && !(value isa Bool) && value >= 0 ||
                reject("incremental qualification has invalid " * field)
        end
        all(member[field] === true for field in (
            "fixed_unit_root_reference_check",
            "watch_support_independently_reconstructed",
            "complete_subtree_counter_differential",
            "complete_subtree_ring_differential",
            "full_leaf_associativity_check_retained",
        )) || reject("incremental qualification member checks differ")
        digest = member["accepted_ring_list_sha256"]
        digest isa AbstractString && occursin(r"\A[0-9a-f]{64}\z", digest) ||
            reject("incremental qualification ring digest is invalid")
        member["accepted_ring_count"] ==
            predecessor_member["accepted_ring_count"] ||
            reject("incremental qualification accepted count differs from predecessor")
        digest == predecessor_member["accepted_ring_list_sha256"] ||
            reject("incremental qualification ring digest differs from predecessor")
    end
    body["aggregate"] == Dict{String,Any}(
        "subtree_count" => sum(member["subtree_count"] for member in members),
        "node_count" => sum(member["node_count"] for member in members),
        "accepted_ring_count" =>
            sum(member["accepted_ring_count"] for member in members),
        "incremental_associativity_equation_checks" => sum(
            member["incremental_associativity_equation_checks"]
            for member in members),
        "watch_support_edge_count" =>
            sum(member["watch_support_edge_count"] for member in members),
    ) || reject("incremental qualification aggregate differs")
    body["aggregate"]["accepted_ring_count"] == 114 ||
        reject("incremental qualification accepted-ring denominator differs")
    body["qualification"] == Dict{String,Any}(
        "incremental_associativity_qualified" => true,
        "complete_predecessor_differential" => true,
        "all_watch_supports_independently_reconstructed" => true,
        "rank_independent_formal_theorem_typechecked" => true,
        "candidate_activated" => false,
        "rank8_exhaustion_claimed" => false,
        "performance_threshold_used" => false,
        "sample_or_cap_used" => false,
        "timeout_used" => false,
    ) || reject("incremental qualification boundary differs")
    formal = body["formal_execution"]
    formal isa AbstractDict && Set(keys(formal)) == Set([
        "implementation", "version", "version_observation",
        "executable_sha256", "theorem_names", "typecheck_exit_zero",
        "typecheck_stdout_empty", "typecheck_stderr_empty",
    ]) || reject("incremental qualification formal execution shape differs")
    formal["implementation"] == "Lean" && formal["version"] == LEAN_VERSION ||
        reject("incremental qualification formal runtime differs")
    formal["version_observation"] isa AbstractString &&
        occursin("Lean (version " * LEAN_VERSION * ",",
                 formal["version_observation"]) ||
        reject("incremental qualification Lean observation differs")
    formal["executable_sha256"] isa AbstractString &&
        occursin(r"\A[0-9a-f]{64}\z", formal["executable_sha256"]) ||
        reject("incremental qualification Lean executable digest is invalid")
    formal["theorem_names"] == Any[
        "AutoTQFT.changedOnlyWithin_agreesOnDisjointSupport",
        "AutoTQFT.computationOutsideChangedOrbitIsPreserved",
        "AutoTQFT.skippedEquationRemainsTrue",
    ] || reject("incremental qualification theorem set differs")
    all(formal[field] === true for field in (
        "typecheck_exit_zero", "typecheck_stdout_empty",
        "typecheck_stderr_empty")) ||
        reject("incremental qualification formal execution did not pass")
    digest = _sha256(_canonical_bytes(body))
    document["qualification_id"] == QUALIFICATION_ID_PREFIX * digest ||
        reject("incremental qualification identity differs")
    document
end

function load_qualification(path::AbstractString)
    raw = read(String(path), String)
    document = try
        loads_exact_json(chomp(raw))
    catch error
        reject("incremental qualification is not exact JSON: " *
               sprint(showerror, error))
    end
    canonical_json(document) * "\n" == raw ||
        reject("incremental qualification bytes are not canonical")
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
        reject("incremental qualification output could not be created: " *
               sprint(showerror, error))
    end
    completed = false
    try
        write(io, canonical_json(document), "\n")
        flush(io)
        ccall(:fsync, Cint, (Cint,), fd(io)) == 0 ||
            reject("incremental qualification fsync failed")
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
    selected
end

end
