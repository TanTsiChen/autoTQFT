#!/usr/bin/env julia
# Batch verifier: load the ladder once, verify every exported spec in a directory, write verdicts.
# Usage: julia --project=jl jl/verify_batch.jl <batch_dir> <out.json> [--write-once]
# Every input file receives a verdict. The exact checker itself owns the full
# scalar spec@v1 or spec@v3 contract and distinguishes INPUT_INVALID, INPUT_INCOMPLETE,
# UNSUPPORTED, mathematical DISPROVED, and successful profile classifications.
include(joinpath(@__DIR__, "src", "Verify.jl"))
using .Verify
import JSON

length(ARGS) in (2, 3) || error(
    "usage: verify_batch.jl <batch_dir> <out.json> [--write-once]")
write_once = length(ARGS) == 3
write_once && ARGS[3] != "--write-once" && error(
    "the only supported third argument is --write-once")
dir, out = ARGS[1], ARGS[2]
results = Dict{String,Any}()
files = sort([f for f in readdir(dir)
              if endswith(f, ".json") && abspath(joinpath(dir, f)) != abspath(out)])
println("verifying ", length(files), " specs from ", dir)
write_snapshot() = open(out, "w") do fh
    JSON.print(fh, Dict("schema" => "verdicts@v1", "results" => results))
end
function observe(path, event)
    println("  ", basename(path), " | ", event.phase, " ", event.state,
            " ", event.completed, "/", event.total)
    flush(stdout)
end
verify_modular_batch(joinpath.(dir, files); progress = observe) do path, r, elapsed
    f = basename(path)
    verdict, detail, t = "", "", 0.0
    data = Dict{String,Any}()                                # structured payload (ADR 0012 boundary)
    if !(r isa Exception)
        t = elapsed
        verdict, detail = String(r[1]), r[2]
        data = length(r) >= 3 ? r[3] : Dict{String,Any}()   # twist_h/rank/gauss/... when braided+
    else
        raw = sprint(showerror, r)
        safe = replace(raw, path => basename(path),
                       abspath(dir) => basename(abspath(dir)),
                       pwd() => basename(pwd()))
        verdict, detail = "ERROR", first(safe, min(length(safe), 150))
    end
    results[f] = merge(Dict{String,Any}("verdict" => verdict, "detail" => detail,
                                        "time" => round(t, digits=2)), data)
    println("  ", rpad(f, 26), " -> ", rpad(verdict, 17), "  $(round(t, digits=1))s")
    flush(stdout)
    # The historical default persists every prefix for resumable campaigns.
    # Content-closed native ingest uses --write-once: it still verifies every
    # item, but avoids O(n^2) JSON serialization and local-file traffic.
    write_once || write_snapshot()
end
if write_once || isempty(files)
    write_snapshot()
end
println("DONE ", length(files), " specs -> ", out)
