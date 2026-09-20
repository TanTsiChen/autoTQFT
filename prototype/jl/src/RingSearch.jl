"""Exact based-ring partition/subtree worker; Python owns campaigns and files.

All three existing enumeration algorithms remain unmodified. One process reuses
its prepared layout mathematics across the selected complete subtrees. The
line protocol is private transport, not a completeness certificate or resume
format. Every proposed leaf also passes the ordinary native based-ring check;
the Python consumer independently checks its full ring and canonical identity.
"""
module RingSearch

include(joinpath(@__DIR__, "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "Enumerate.jl"))
include(joinpath(@__DIR__, "Verify.jl"))
include(joinpath(@__DIR__, "L0PartialCanonicalPruningCandidate.jl"))
include(joinpath(@__DIR__, "L0IncrementalAssociativityCandidate.jl"))
using .CanonicalIdentity: canonical_json, loads_exact_json
import JSON, SHA

const PROFILES = ("REFERENCE_V1", "PARTIAL_CANONICAL_REFERENCE_V2",
                 "PARTIAL_CANONICAL_INCREMENTAL_ASSOCIATIVITY_V3")

function runtime()
    executable = realpath(joinpath(Sys.BINDIR, Base.julia_exename()))
    Dict("julia" => Dict("implementation" => "Julia", "version" => string(VERSION),
                         "executable_sha256" => bytes2hex(SHA.sha256(read(executable)))),
         "platform" => Dict("kernel" => string(Sys.KERNEL),
                            "architecture" => string(Sys.ARCH), "word_size_bits" => Sys.WORD_SIZE),
         "project_identity" => "prototype/jl/Project.toml+Manifest.toml",
         "json_package_version" => string(Base.pkgversion(JSON)),
         "julia_threads" => Threads.nthreads())
end

function candidate_runtime()
    realpath(Base.active_project()) == realpath(joinpath(@__DIR__, "..", "Project.toml")) ||
        error("L0 campaign is using the wrong Julia project")
    length(DEPOT_PATH) == 1 && !islink(only(DEPOT_PATH)) && isdir(only(DEPOT_PATH)) ||
        error("candidate L0 campaign requires one existing nonlinked depot")
    LOAD_PATH == ["@", "@stdlib"] || error("L0 campaign requires JULIA_LOAD_PATH=@:@stdlib")
    1 <= Threads.nthreads() <= 4 &&
        get(ENV, "JULIA_NUM_THREADS", "") == string(Threads.nthreads()) ||
        error("candidate L0 campaign requires one to four explicitly allocated threads")
    all(get(ENV, name, "1") == "1" for name in
        ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
         "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS")) ||
        error("candidate L0 campaign requires serial library threads")
    Base.JLOptions().startupfile == 2 && Base.JLOptions().historyfile == 0 ||
        error("L0 campaign requires startup/history disabled")
end

function partition(rank, depth, profile)
    profile in PROFILES || error("unsupported L0 execution profile")
    rank isa Int && rank > 0 && depth isa Int && depth >= 0 || error("invalid L0 coordinates")
    profile == first(PROFILES) || candidate_runtime()
    layouts, prepared = Any[], Any[]
    for dual in Enumerate.duality_layouts(rank)
        reference = Enumerate.layout_partition(rank, dual; prefix_depth=depth)
        layout = profile == last(PROFILES) ?
            L0IncrementalAssociativityCandidate.build_incremental_layout_plan(
                rank, dual; prefix_depth=depth) : nothing
        if layout !== nothing
            layout.prefixes == reference.prefixes &&
                length(layout.orbits) == length(reference.orbits) &&
                layout.stabilizer == reference.stabilizer ||
                error("incremental layout differs from the full reference partition")
        end
        push!(prepared, layout)
        push!(layouts, Dict("dual" => dual, "n_orbit_cells" => length(reference.orbits),
                           "stabilizer_order" => length(reference.stabilizer),
                           "effective_prefix_depth" => reference.prefix_depth,
                           "prefixes" => [Int.(prefix) for prefix in reference.prefixes]))
    end
    layouts, prepared
end

function leaf(rank, dual, tensor, automorphisms)
    strings = Dict((string(a), string(b), string(c)) => value for ((a,b,c),value) in tensor)
    Verify.verify_based_ring(string.(1:rank), "1", strings)[1] == :PROVED ||
        error("proposed L0 ring fails native based-ring verification")
    key = Enumerate.canonical_key(rank, dual, tensor)
    Dict("schema" => "l0-accepted-ring@v1", "rank" => rank, "dual" => copy(dual),
         "aut_order" => automorphisms, "pair_count" => key[1],
         "canonical_cellvec" => Int.(key[2]),
         "N" => [Any[string(a),string(b),string(c),v] for ((a,b,c),v) in sort!(collect(tensor); by=first)])
end

function subtree(rank, layout, prefix, profile, prepared, progress)
    dual, depth = Int.(layout["dual"]), layout["effective_prefix_depth"]
    observed = if profile == first(PROFILES)
        progress((phase="L0_REFERENCE_SUBTREE", state="STARTED", nodes=0,
                  associativity_prunes=0, canonical_prunes=0, leaves=0, accepts=0))
        result = Enumerate.enumerate_subtree(rank, dual, prefix; prefix_depth=depth)
        progress((phase="L0_REFERENCE_SUBTREE", state="RETURNED", nodes=result.nodes,
                  associativity_prunes=result.prunes, canonical_prunes=0,
                  leaves=result.leaves, accepts=result.accepts))
        result
    elseif profile == last(PROFILES)
        L0IncrementalAssociativityCandidate.enumerate_incremental_subtree(
            prepared, prefix; progress_callback=progress)
    else
        L0PartialCanonicalPruningCandidate.enumerate_candidate_subtree(
            rank, dual, prefix; prefix_depth=depth, progress_callback=progress)
    end
    state = profile == first(PROFILES) ? observed : observed.state
    leaves = [leaf(rank,d,n,a) for (d,n,a) in state.rings]
    sort!(leaves; by=x -> (x["pair_count"], x["canonical_cellvec"]))
    counters = Dict("nodes" => state.nodes, "leaves" => state.leaves,
                    "accepts" => state.accepts,
                    (profile == first(PROFILES) ? "prunes" : "associativity_prunes") => state.prunes)
    profile == first(PROFILES) || (counters["canonical_prunes"] = observed.canonical_prunes)
    profile == last(PROFILES) && (counters["incremental_associativity_equation_checks"] =
                                  observed.associativity_equation_checks)
    Dict("counters" => counters, "accepted_leaves" => leaves)
end

function progress_callback(row, context, ordinal, total)
    event -> begin
        document = Dict{String,Any}(
            "schema" => "scientific-operational-progress-event@v1-candidate",
            "lane" => "category_l0", "context" => "L0_PARTIAL_CANONICAL_" * context,
            "phase" => event.phase, "state" => event.state,
            "unit_kind" => "subtree", "unit_id" => row["subtree_id"],
            "unit_ordinal" => ordinal, "unit_count" => total,
            "message" => "layout=$(row["layout_index"]) subtree=$(row["subtree_index"]) " *
                "nodes=$(event.nodes) associativity_prunes=$(event.associativity_prunes) " *
                "canonical_prunes=$(event.canonical_prunes) leaves=$(event.leaves) accepts=$(event.accepts)",
            "scientific_authority" => false, "execution_authority" => false,
            "resume_authority" => false, "standalone_authority" => false)
        write(stderr, "AUTOTQFT_PROGRESS " * canonical_json(document) * "\n")
        flush(stderr)
    end
end

"""Serve partition and whole-subtree requests until the owning Python pipe closes."""
function serve()
    output_lock, progress_lock = ReentrantLock(), ReentrantLock()
    observer_active = Ref(true)
    emit(document) = lock(output_lock) do
        write(stdout, canonical_json(document), "\n"); flush(stdout)
    end
    layouts, prepared = Any[], Any[]
    rank, profile = 0, ""
    for line in eachline(stdin)
        request = loads_exact_json(line)
        if request["action"] == "partition"
            rank, profile = Int(request["rank"]), String(request["profile"])
            layouts, prepared = partition(rank, Int(request["depth"]), profile)
            emit(Dict("layouts" => layouts, "runtime" => runtime(), "depots" => DEPOT_PATH))
        elseif request["action"] == "subtrees"
            isempty(layouts) && error("L0 partition has not been prepared")
            rows = request["rows"]
            function run(index)
                row = rows[index]
                li, si = Int(row["layout_index"]), Int(row["subtree_index"])
                callback = progress_callback(row, String(request["context"]),
                                             Int(row["ordinal"]), Int(request["total"]))
                progress = event -> lock(progress_lock) do
                    observer_active[] || return nothing
                    try
                        callback(event)
                    catch error
                        error isa InterruptException || error isa OutOfMemoryError ? rethrow() :
                            (observer_active[] = false)
                    end
                end
                result = subtree(rank, layouts[li], Int.(layouts[li]["prefixes"][si]),
                                 profile, prepared[li], progress)
                emit(Dict("ordinal" => row["ordinal"], "result" => result))
            end
            if Threads.nthreads() == 1 || length(rows) <= 1 ||
                    (profile == first(PROFILES) && request["context"] == "REPLAY")
                foreach(run, eachindex(rows))
            else
                Threads.@threads :greedy for index in eachindex(rows)
                    run(index)
                end
            end
            emit(Dict("complete" => true))
        else
            error("unknown L0 kernel operation")
        end
    end
end

end
