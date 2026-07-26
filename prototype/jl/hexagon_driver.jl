#!/usr/bin/env julia
# Hexagon driver: for each F-table spec file, solve BOTH hexagon equations (Solve.solve_hexagon,
# cyclotomic tier), certify every braiding through the exact modular CLASSIFIER, and report the
# classification + the derived twist fingerprint. An external adapter may compare that T
# fingerprint with admitted candidates from decimal `twistfactors` rows, but that comparison is
# not an S-matrix check, an object-identity proof, or a categorical-equivalence proof.
# Usage: OUTDIR=<dir> julia --project=<env> hexagon_driver.jl <F-spec.json> [...]
include(joinpath(@__DIR__, "src", "Solve.jl"))
using .Solve
import JSON

# native machine output (the no-LLM-in-the-data-path rule: logs are for humans, JSONL is the data)
function _emit(row)
    out = get(ENV, "RESULTS_JSONL", "")
    isempty(out) && return
    open(out, "a") do fh
        JSON.print(fh, row); write(fh, "\n")
    end
end

function main()
    outdir = get(ENV, "OUTDIR", ".")
    for path in ARGS
        name = replace(basename(path), ".json" => "")
        labels, unit, Nd, Ftab, _ = Solve.Verify.load_spec(path)
        t = @elapsed sols = Solve.solve_hexagon(labels, unit, Nd, Ftab)
        if sols isa Tuple && sols[1] === :INVALID_RING     # rung-0 gate fired: N is not a based ring
            println(rpad(name, 30), " INPUT_INVALID (", sols[2], ")")
            _emit(Dict("input" => name, "status" => "INPUT_INVALID", "why" => sols[2], "seconds" => round(t, digits = 2)))
            flush(stdout); continue
        elseif sols === :field_unresolved
            detail = "cyclotomic home not found within the released conductor search; " *
                     "higher conductor or Hecke tier-2 required"
            println(rpad(name, 30), " UNRESOLVED_FIELD (", detail, ")")
            _emit(Dict("input" => name, "status" => "UNRESOLVED_FIELD",
                       "detail" => detail, "seconds" => round(t, digits = 2)))
            flush(stdout); continue
        elseif sols === nothing
            println(rpad(name, 30), " UNRESOLVED (hexagon ideal not 0-dim / not triangular)  $(round(t, digits=1))s")
            _emit(Dict("input" => name, "status" => "UNRESOLVED", "seconds" => round(t, digits = 2)))
            flush(stdout); continue
        end
        println(rpad(name, 30), " braidings=", length(sols), "  $(round(t, digits=1))s")
        rrows = Vector{Dict{String,Any}}()
        for (k, rtab) in enumerate(sols)
            p = joinpath(outdir, "$(name)_R$k.json")
            Solve.emit_spec(labels, unit, Nd, Ftab, p; rtab = rtab, ring = name, cat = "R$k")
            v = Solve.Verify.verify_modular(p)
            data = length(v) >= 3 ? v[3] : Dict{String,Any}()
            tw = get(data, "twist_h_exact", get(data, "twist_h", nothing))
            println("    R$k -> ", v[1],
                    tw === nothing ? "  (" * String(v[2])[1:min(end, 60)] * ")" :
                                     "  twist_h=" * string(tw))
            row = merge(
                Dict{String,Any}(
                    "k" => k, "verdict" => String(v[1]), "detail" => v[2]),
                data)
            push!(rrows, row)
            flush(stdout)
        end
        _emit(Dict("input" => name, "braidings" => length(sols), "seconds" => round(t, digits = 2),
                   "results" => rrows))
    end
end
main()
