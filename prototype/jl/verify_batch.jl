#!/usr/bin/env julia
# Batch verifier: load the ladder once, verify every exported spec in a directory, write verdicts.
# Usage: julia --project=jl jl/verify_batch.jl <batch_dir> <out.json>
#   multiplicity_free=false  -> UNSUPPORTED (matrix-valued R)
#   unrecognised non-empty   -> INPUT_INCOMPLETE
#   else                     -> verify_modular (pentagon -> hexagon -> modular), errors -> ERROR
include(joinpath(@__DIR__, "src", "Verify.jl"))
using .Verify
import JSON

# Defensive consumer check of the spec@v1 contract (ADR 0012 D3). The PRODUCER (export_spec.py) is
# authoritative -- it jsonschema-validates against schemas/spec.schema.json before writing -- so this
# guards only corruption / hand-edited / version-mismatched files: it returns the structural violations
# (a malformed spec -> INPUT_INVALID, a clean verdict, never a silent skip or a crash mid-verify).
function spec_errors(spec)
    errs = String[]
    for k in ("ring", "cat", "labels", "unit", "N", "F", "R", "unrecognised", "multiplicity_free")
        haskey(spec, k) || push!(errs, "missing '$k'")
    end
    isempty(errs) || return errs
    (spec["labels"] isa AbstractVector && !isempty(spec["labels"])) || push!(errs, "labels must be a non-empty array")
    (spec["N"] isa AbstractVector) || push!(errs, "N must be an array")
    spec["N"] isa AbstractVector && !all(r isa AbstractVector && length(r) == 4 for r in spec["N"]) &&
        push!(errs, "each N row must be a 4-tuple [a,b,c,mult]")
    (spec["F"] isa AbstractDict) || push!(errs, "F must be an object")
    (spec["R"] isa AbstractDict) || push!(errs, "R must be an object")
    (spec["multiplicity_free"] isa Bool) || push!(errs, "multiplicity_free must be a bool")
    return errs
end

dir, out = ARGS[1], ARGS[2]
results = Dict{String,Any}()
files = sort([f for f in readdir(dir) if endswith(f, ".json")])
println("verifying ", length(files), " specs from ", dir)
for f in files
    path = joinpath(dir, f)
    spec = JSON.parsefile(path)
    get(spec, "schema", "") == "spec@v1" || continue         # not our contract (e.g. a stray verdicts@v1 file)
    verdict, detail, t = "", "", 0.0
    data = Dict{String,Any}()                                # structured payload (ADR 0012 boundary)
    errs = spec_errors(spec)
    if !isempty(errs)
        verdict, detail = "INPUT_INVALID", "spec@v1 violation: " * first(join(errs, "; "), 140)
    elseif !get(spec, "multiplicity_free", true)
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
