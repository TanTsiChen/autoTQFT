#!/usr/bin/env julia
# R4 completeness certification driver: for each ring, certify that the solver's extracted solution
# count equals the gauge-fixed pentagon ideal's distinct-solution count (Solve.pentagon_completeness,
# in-process Singular vdim / vdim-of-radical).  Usage:
#   COUNTS=<counts.json> julia --project=<env> r4_certify.jl <ringN-spec.json> [...]
# where counts.json maps ring id -> extracted count (from the committed validation baselines), and
# each spec is any spec@v1 file carrying the ring's labels/unit/N.
include(joinpath(@__DIR__, "src", "Solve.jl"))
using .Solve
import JSON

function _emit(row)
    out = get(ENV, "RESULTS_JSONL", "")
    isempty(out) && return
    open(out, "a") do fh
        JSON.print(fh, row); write(fh, "\n")
    end
end

function main()
    Solve.C4_NATIVE_PROTOCOL_ENABLED[] = true
    counts = JSON.parsefile(ENV["COUNTS"])
    for path in ARGS
        spec = Solve.Verify.load_spec_document(path)
        ring = get(spec, "ring", replace(basename(path), ".json" => ""))
        haskey(counts, ring) || (println(rpad(ring, 14), " SKIP (no extracted count)"); continue)
        labels = String.(spec["labels"]); unit = String(spec["unit"])
        Nd = Dict{Tuple{String,String,String},Int}()
        for t in spec["N"]; Nd[(String(t[1]), String(t[2]), String(t[3]))] = Int(t[4]); end
        Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
        t = @elapsed r = Solve.pentagon_completeness(
            labels, unit, Nc, Int(counts[ring]);
            progress = Solve._c4_exact_gb_progress_sink("pentagon"))
        println(rpad(ring, 14), " certified=", r["certified"],
                " extracted=", r["extracted"], " vdim=", get(r, "vdim", "-"),
                haskey(r, "vdim_radical") ? " vdim_radical=" * string(r["vdim_radical"]) : "",
                "  [", r["method"], "]  $(round(t, digits=1))s")
        row = Dict{String,Any}(r); row["ring"] = ring; row["seconds"] = round(t, digits = 2)
        _emit(row)
        flush(stdout)
    end
    println("R4 CERTIFY DONE")
end
main()
