"""Exact based-ring partition/subtree worker; Python owns campaigns and files.

One qualified incremental kernel produces every complete subtree. One process
reuses its prepared layout mathematics across selected complete subtrees. The
line protocol is private transport, not a completeness certificate or resume
format. The Python consumer independently checks every full proposed ring and
canonical identity before persistence; a kernel return has no release authority.
"""
module RingSearch

include(joinpath(@__DIR__, "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "PrunedRingSearch.jl"))
using .CanonicalIdentity: canonical_json, loads_exact_json
import JSON, SHA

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

function partition(rank, depth)
    rank isa Int && rank > 0 && depth isa Int && depth >= 0 || error("invalid L0 coordinates")
    realpath(Base.active_project()) == realpath(joinpath(@__DIR__, "..", "Project.toml")) ||
        error("L0 campaign is using the wrong Julia project")
    layouts, prepared = Any[], Any[]
    for dual in PrunedRingSearch.duality_layouts(rank)
        layout = PrunedRingSearch.prepare_layout(rank, dual; prefix_depth=depth)
        push!(prepared, layout)
        push!(layouts, Dict("dual" => dual, "n_orbit_cells" => length(layout.orbits),
                           "stabilizer_order" => length(layout.stabilizer),
                           "effective_prefix_depth" => layout.prefix_depth,
                           "prefixes" => [Int.(prefix) for prefix in layout.prefixes]))
    end
    layouts, prepared
end

function leaf(rank, dual, tensor, automorphisms)
    # The kernel checks the whole stabilizer at every accepted leaf. Python
    # independently reconstructs this key from the complete emitted N table.
    Dict("schema" => "l0-accepted-ring@v1", "rank" => rank, "dual" => copy(dual),
         "aut_order" => automorphisms, "pair_count" => count(a -> dual[a] > a, 2:rank),
         "canonical_cellvec" => [get(tensor, (a,b,c), 0) for a in 2:rank for b in 2:rank for c in 2:rank],
         "N" => [Any[string(a),string(b),string(c),v] for ((a,b,c),v) in sort!(collect(tensor); by=first)])
end

function subtree(rank, prefix, prepared, progress)
    state = PrunedRingSearch.enumerate_subtree(prepared, prefix;
        progress_callback=progress).state
    leaves = [leaf(rank,d,n,a) for (d,n,a) in state.rings]
    sort!(leaves; by=x -> (x["pair_count"], x["canonical_cellvec"]))
    counters = Dict("nodes" => state.nodes, "leaves" => state.leaves,
                    "accepts" => state.accepts,
                    "prunes" => state.prunes)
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
    rank = 0
    for line in eachline(stdin)
        request = loads_exact_json(line)
        if request["action"] == "partition"
            rank = Int(request["rank"])
            layouts, prepared = partition(rank, Int(request["depth"]))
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
                result = subtree(rank, Int.(layouts[li]["prefixes"][si]), prepared[li], progress)
                emit(Dict("ordinal" => row["ordinal"], "result" => result))
            end
            if Threads.nthreads() == 1 || length(rows) <= 1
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
