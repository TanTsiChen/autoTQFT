#!/usr/bin/env julia
# Batch verifier: load the ladder once, verify every exported spec in a directory, write verdicts.
# Usage: julia --project=jl jl/verify_batch.jl <batch_dir> <out.json>
#   multiplicity_free=false  -> UNSUPPORTED (matrix-valued R)
#   unrecognised non-empty   -> INPUT_INCOMPLETE
#   else                     -> verify_modular (pentagon -> hexagon -> modular), errors -> ERROR
include(joinpath(@__DIR__, "src", "Verify.jl"))
using .Verify
import JSON

dir, out = ARGS[1], ARGS[2]
results = Dict{String,Any}()
# exclude any stray output file (a prior verdicts*.json in the batch dir is NOT a spec)
files = sort([f for f in readdir(dir) if endswith(f, ".json") && !startswith(f, "verdicts")])
println("verifying ", length(files), " specs from ", dir)
for f in files
    path = joinpath(dir, f)
    spec = JSON.parsefile(path)
    haskey(spec, "labels") || continue                       # belt-and-suspenders: skip non-spec json
    verdict, detail, t = "", "", 0.0
    if !get(spec, "multiplicity_free", true)
        verdict, detail = "UNSUPPORTED", "matrix-valued R (multiplicity>1)"
    elseif !isempty(get(spec, "unrecognised", String[]))
        verdict, detail = "INPUT_INCOMPLETE", "unrecognised symbols: $(length(spec["unrecognised"]))"
    else
        try
            t = @elapsed r = verify_modular(path)
            verdict, detail = String(r[1]), r[2]
        catch e
            verdict, detail = "ERROR", sprint(showerror, e)[1:min(end, 150)]
        end
    end
    results[f] = Dict("verdict" => verdict, "detail" => detail, "time" => round(t, digits=2))
    println("  ", rpad(f, 26), " -> ", rpad(verdict, 17), "  $(round(t, digits=1))s")
    flush(stdout)
    open(out, "w") do fh; JSON.print(fh, results); end       # write incrementally (resumable view)
end
println("DONE ", length(files), " specs -> ", out)
