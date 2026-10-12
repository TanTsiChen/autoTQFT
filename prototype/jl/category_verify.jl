# Thin process boundary for complete exact category checks, not a campaign.
include(joinpath(@__DIR__, "src", "Verify.jl"))
using .Verify
import JSON, Nemo, Hecke

# Load only selected mathematics, including when a reused process first needs it.
function load_near_group()
    isdefined(@__MODULE__, :NearGroupSource) && return
    @eval begin
    using .Verify: SpecIO, CoefficientFields
    include(joinpath(@__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
    include(joinpath(@__DIR__, "src", "NearGroupSource.jl"))
    end
end

function check(args; based_ring_cache=nothing)
    length(args) == 5 || error("usage: category_verify.jl NF|NFR|R input.json splitting-path coordinates-path near-group-path")
    args[1] in ("NF", "NFR", "R") || error("scope must be NF, NFR or conditional R")
    isempty(args[5]) || load_near_group()
    # Kernel progress is already throttled by SpecIO and includes true internal
    # phase counts. Keep it operational and separate from the exact verdict.
    progress = event -> begin
        println(stderr, JSON.json(Dict(string(k) => v for (k, v) in pairs(event))))
        flush(stderr)
    end
    result = Base.invokelatest(Verify.verify_category, args[2]; braided=args[1] != "NF",
        dependent=args[1] == "R", progress=progress,
        splitting_path=isempty(args[3]) ? nothing : args[3],
        coefficient_path=isempty(args[4]) ? nothing : args[4],
        near_group_source=isempty(args[5]) ? nothing : (NearGroupSource, args[5]),
        based_ring_cache=based_ring_cache)
    stage(value) = value === nothing ? nothing : Dict("outcome" => string(first(value)), "detail" => last(value))
    Dict("fusion" => stage(result.fusion), "braiding" => stage(result.braiding),
        "runtime" => Dict("backend" => "julia", "julia" => string(VERSION),
            "equation_thread_capacity" => Threads.nthreads(:default),
            "Nemo" => string(pkgversion(Nemo)), "Hecke" => string(pkgversion(Hecke)),
            "JSON" => string(pkgversion(JSON))))
end

if ARGS == ["worker"]
    cache = Dict{Any,Any}()
    for line in eachline(stdin)
        request = JSON.parse(line)
        request["reset"] && empty!(cache)
        result = Dict{String,Any}(check(request["args"]; based_ring_cache=cache))
        result["request_id"] = request["request_id"]
        println(JSON.json(result))
        flush(stdout)
    end
else
    println(JSON.json(check(ARGS)))
end
