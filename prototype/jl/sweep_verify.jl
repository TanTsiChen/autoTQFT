#!/usr/bin/env julia
# sweep_verify: judge every convention-sweep variant spec with the exact fusion-category
# checker; verdicts.jsonl rows {file, verdict, detail}.  Untrusted plumbing feeds the trusted
# checker -- the sweep grade derives ONLY from checker verdicts.
# Usage: julia --project=<env> sweep_verify.jl <sweep_dir>
include(joinpath(@__DIR__, "src", "Solve.jl"))
using .Solve
import JSON
dir = ARGS[1]
man = JSON.parsefile(joinpath(dir, "sweep_manifest.json"))
open(joinpath(dir, "verdicts.jsonl"), "w") do out
    for m in man["variants"]
        p = joinpath(dir, m["file"])
        v = try
            Solve.Verify.verify_fusion_category(p)
        catch err
            (:ERROR, sprint(showerror, err)[1:min(end, 200)])
        end
        JSON.print(out, Dict("file" => m["file"], "verdict" => String(v[1]), "detail" => v[2]))
        write(out, "\n")
        println(rpad(m["file"], 44), " ", v[1])
        flush(stdout); flush(out)
    end
end
println("SWEEP VERIFY DONE")
