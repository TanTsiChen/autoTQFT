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
    data = Dict{String,Any}()                                # structured payload (ADR 0012 boundary)
    if !get(spec, "multiplicity_free", true)
        verdict, detail = "UNSUPPORTED", "matrix-valued R (multiplicity>1)"
    elseif !isempty(get(spec, "unrecognised", String[]))
        verdict, detail = "INPUT_INCOMPLETE", "unrecognised symbols: $(length(spec["unrecognised"]))"
    else
        try
            t = @elapsed r = verify_modular(path)
            verdict, detail = String(r[1]), r[2]
            data = length(r) >= 3 ? r[3] : Dict{String,Any}()   # twist_h/rank/gauss/... when braided+
        catch e
            verdict, detail = "ERROR", sprint(showerror, e)[1:min(end, 150)]
        end
    end
    results[f] = merge(Dict{String,Any}("verdict" => verdict, "detail" => detail,
                                        "time" => round(t, digits=2)), data)
    println("  ", rpad(f, 26), " -> ", rpad(verdict, 17), "  $(round(t, digits=1))s")
    flush(stdout)
    # verdicts@v1: a versioned envelope, structured fields per record (never re-parsed from `detail`)
    open(out, "w") do fh; JSON.print(fh, Dict("schema" => "verdicts@v1", "results" => results)); end
end
println("DONE ", length(files), " specs -> ", out)
