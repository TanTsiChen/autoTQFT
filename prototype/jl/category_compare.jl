# Conditional exact matrix comparison and serialized mathematical replay.
# Positive category evidence is joined by the product consumer, not this kernel.
include(joinpath(@__DIR__, "src", "MatrixEquivalencePersistedReplay.jl"))
using .MatrixEquivalencePersistedReplay
const Pair = MatrixEquivalencePersistedReplay.MatrixEquivalence
import JSON, Nemo, Hecke, Singular

function main(args)
    length(args) == 5 || error("usage: category_compare.jl LEFT RIGHT NF|NFR WITNESS OUTPUT")
    left, right, scope, witness_path, output = args
    scope in ("NF", "NFR") || error("comparison scope must be NF or NFR")
    profile = scope == "NF" ? "fusion_category" : "braided_fusion_category"
    witness = isempty(witness_path) ? nothing : Pair.Verify.SpecIO.parse_exact_json(
        read(witness_path, String); description="supplied gauge witness")
    Pair.ExactIdeals.NATIVE_PROTOCOL_ENABLED[] = true
    progress = Pair.stderr_progress_callback("CATEGORY_COMPARISON")
    result = Pair.compare_inputs(left, right, profile; progress=progress, supplied_witness=witness)
    # Replay serialized mathematical evidence, never producer in-memory state.
    result_path = joinpath(output, "result.json")
    open(result_path, "w") do handle
        JSON.print(handle, result)
    end
    replay = result["outcome"] in ("EQUIVALENT", "DISTINCT") ?
        replay_serialized_pair(left, right, profile, result_path; progress=progress) : nothing
    runtime = Dict("backend"=>"julia", "julia"=>string(VERSION),
        "Nemo"=>string(pkgversion(Nemo)), "Hecke"=>string(pkgversion(Hecke)),
        "Singular"=>string(pkgversion(Singular)))
    open(joinpath(output, "check.json"), "w") do handle
        JSON.print(handle, Dict("result"=>result, "replay"=>replay, "runtime"=>runtime))
    end
end

main(ARGS)
