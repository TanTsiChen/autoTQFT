#!/usr/bin/env julia
# Solver validation vs the known corpus: solve the pentagon from N ALONE for every ring in a rank
# range, certify every candidate with the exact checker, and compare the count against the corpus's
# F-class count (distinct first cat-index per ring).  "Prove the known before the frontier."
#
# Usage: julia --project=<env> solver_validate.jl <lo-hi>
#   env: BATCH   = directory of spec@v1 files (ring__cat_*.json; only labels/unit/N are read)
#        SCRATCH = directory for emitted candidate specs
# A ring whose gauge-fixed pentagon ideal is not 0-dim / not triangular reports UNRESOLVED (honest).
# Overcounts vs corpus (e.g. 2x) = residual discrete gauge in the slice, NOT extra classes.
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

function main(lo, hi)
    dir = ENV["BATCH"]
    files = sort(filter(f -> endswith(f, ".json") && occursin("__cat", f), readdir(dir)))
    rings = Dict{String,Vector{String}}()
    for f in files
        push!(get!(rings, split(f, "__")[1], String[]), f)
    end
    only = filter(!isempty, split(get(ENV, "RINGS", ""), ","))   # optional per-ring filter (budgeted drivers)
    for ring in sort(collect(keys(rings)))
        rk = parse(Int, split(ring, "_")[2])
        lo <= rk <= hi || continue
        (isempty(only) || ring in only) || continue
        fs = rings[ring]
        firsts = Set{String}()
        for f in fs
            push!(firsts, split(split(f, "__cat_")[2], "_")[1])
        end
        spec = Solve.Verify.load_spec_document(
            joinpath(dir, fs[1]))
        labels = String.(spec["labels"]); unit = String(spec["unit"])
        Nd = Dict{Tuple{String,String,String},Int}()
        for t in spec["N"]; Nd[(String(t[1]), String(t[2]), String(t[3]))] = Int(t[4]); end
        if any(v > 1 for v in values(Nd))
            println(rpad(ring, 14), " UNSUPPORTED (multiplicity N>1; v1 solver is multiplicity-free)")
            _emit(Dict("ring" => ring, "outcome" => "UNSUPPORTED"))
            flush(stdout); continue
        end
        Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
        t = @elapsed outcome = Solve.solve_pentagon(labels, unit, Nc)
        if outcome isa Solve.PentagonInvalidRing           # rung-0 gate fired: N is not a based ring
            println(rpad(ring, 14), " INPUT_INVALID (", outcome.detail, ")")
            _emit(Dict("ring" => ring, "outcome" => "INPUT_INVALID", "why" => outcome.detail))
            flush(stdout); continue
        end
        if !(outcome isa Solve.PentagonSolved)
            why = outcome isa Solve.PentagonUnresolved ? outcome.reason :
                  outcome isa Solve.PentagonEmptyCandidate ? "empty candidate requires C4 certification" :
                  "unexpected pentagon outcome"
            println(rpad(ring, 14), " UNRESOLVED (", why, ")  $(round(t, digits=1))s")
            _emit(Dict("ring" => ring, "outcome" => "UNRESOLVED", "why" => why,
                       "seconds" => round(t, digits = 2)))
            flush(stdout); continue
        end
        sols = outcome.solutions
        ncert = 0
        for (k, ft) in enumerate(sols)
            p = joinpath(ENV["SCRATCH"], "sv_$(ring)_$k.json")
            Solve.emit_spec(labels, unit, Nd, ft, p)
            r = Solve.Verify.verify_fusion_category(p)
            ncert += (r[1] == :PROVED ? 1 : 0)
        end
        println(rpad(ring, 14), " solved=", length(sols), " certified=", ncert,
                " corpus_F_classes=", length(firsts), "  $(round(t, digits=1))s")
        _emit(Dict("ring" => ring, "outcome" => "SOLVED", "solved" => length(sols),
                   "certified" => ncert, "corpus_F_classes" => length(firsts),
                   "seconds" => round(t, digits = 2)))
        flush(stdout)
    end
    println("VALIDATION DONE")
end

lo, hi = parse.(Int, split(get(ARGS, 1, "1-3"), "-"))
main(lo, hi)
