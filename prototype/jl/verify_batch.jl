#!/usr/bin/env julia
# Batch verifier: load the ladder once, verify every exported spec in a directory, write verdicts.
# Usage: julia --project=jl jl/verify_batch.jl <batch_dir> <out.json>
# Every input file receives a verdict. The exact checker itself owns the full
# scalar spec@v1 or spec@v3 contract and distinguishes INPUT_INVALID, INPUT_INCOMPLETE,
# UNSUPPORTED, mathematical DISPROVED, and successful profile classifications.
include(joinpath(@__DIR__, "src", "Verify.jl"))
using .Verify
import JSON

dir, out = ARGS[1], ARGS[2]
results = Dict{String,Any}()
files = sort([f for f in readdir(dir)
              if endswith(f, ".json") && abspath(joinpath(dir, f)) != abspath(out)])
println("verifying ", length(files), " specs from ", dir)
for f in files
    path = joinpath(dir, f)
    verdict, detail, t = "", "", 0.0
    data = Dict{String,Any}()                                # structured payload (ADR 0012 boundary)
    try
        t = @elapsed r = verify_modular(path)
        verdict, detail = String(r[1]), r[2]
        data = length(r) >= 3 ? r[3] : Dict{String,Any}()   # twist_h/rank/gauss/... when braided+
    catch e
        raw = sprint(showerror, e)
        safe = replace(raw, path => basename(path),
                       abspath(dir) => basename(abspath(dir)),
                       pwd() => basename(pwd()))
        verdict, detail = "ERROR", first(safe, min(length(safe), 150))
    end
    results[f] = merge(Dict{String,Any}("verdict" => verdict, "detail" => detail,
                                        "time" => round(t, digits=2)), data)
    println("  ", rpad(f, 26), " -> ", rpad(verdict, 17), "  $(round(t, digits=1))s")
    flush(stdout)
    # verdicts@v1: a versioned envelope, structured fields per record (never re-parsed from `detail`)
    open(out, "w") do fh; JSON.print(fh, Dict("schema" => "verdicts@v1", "results" => results)); end
end
println("DONE ", length(files), " specs -> ", out)
