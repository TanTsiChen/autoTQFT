#!/usr/bin/env julia
include(joinpath(@__DIR__, "src", "Spine.jl"))
using .Spine
import JSON

repo = normpath(joinpath(@__DIR__, "..", ".."))
parent = JSON.parsefile(joinpath(
    repo, "kb", "objects", "SOLVED__R3_003__1.json"))
child = JSON.parsefile(joinpath(
    repo, "kb", "objects", "SOLVED__R3_003__1__R1.json"))

@assert Spine._spine_record_routing(:parent, parent)[1]

current_child = deepcopy(child)
current_child["classification"] = Dict{String,Any}(
    "type" => "nondegenerate_braided_nonunitary",
    "profile" => "braided@v1")
@assert Spine._spine_record_routing(:child, current_child)[1]

forged_negative = deepcopy(child)
forged_negative["classification"] = Dict{String,Any}(
    "type" => "no_categorification",
    "profile" => "braided@v1")
@assert !Spine._spine_record_routing(:child, forged_negative)[1]

future_unknown = deepcopy(child)
future_unknown["classification"] = Dict{String,Any}(
    "type" => "future_category_like_tag",
    "profile" => "braided@v1")
@assert !Spine._spine_record_routing(:child, future_unknown)[1]

# The routing vocabulary is a fixed language boundary, not caller-mutable
# process state.  A caller must not be able to add a future/negative tag and
# thereby turn compatibility routing into admission.
mutation_error = try
    push!(
        Spine.CURRENT_BRAIDED_TERMINAL_VERDICTS,
        "future_category_like_tag")
    nothing
catch error
    error
end
@assert mutation_error isa MethodError
@assert !Spine._spine_record_routing(:child, future_unknown)[1]

legacy = deepcopy(parent)
legacy["schema"] = "kb-entry@v1"
@assert !Spine._spine_record_routing(:parent, legacy)[1]

# A rejected child cannot poison the independently routed F parent, and it
# cannot enter an R orbit merely because the caller labels it ``:child``.
output = tempname()
old_output = get(ENV, "RESULTS_JSONL", nothing)
try
    ENV["RESULTS_JSONL"] = output
    @assert Spine.mint_ring(
        "R3_003",
        [(:parent, 1, parent), (:child, (1, 1), forged_negative)]) == 1
finally
    old_output === nothing ?
        delete!(ENV, "RESULTS_JSONL") :
        (ENV["RESULTS_JSONL"] = old_output)
end
rows = [JSON.parse(line) for line in eachline(output) if !isempty(line)]
@assert any(
    get(row, "kind", "") == "spine_member_rejected" &&
    get(row, "entry_id", "") == forged_negative["id"]
    for row in rows)
@assert count(
    get(row, "kind", "") == "spine" &&
    get(row, "level", "") == "F"
    for row in rows) == 1
@assert !any(
    get(row, "kind", "") == "spine" &&
    get(row, "level", "") == "R"
    for row in rows)

# A routed child with no routed F parent is an integrity error.  In
# particular, the empty-parent fast path must not turn it into a zero-spine
# terminal success.
orphan_error = try
    Spine.mint_ring("R3_003", [(:child, (1, 1), current_child)])
    nothing
catch error
    error
end
@assert orphan_error !== nothing
@assert occursin(
    "routed braided child lacks its exact routed F parent",
    sprint(showerror, orphan_error))

# Exercise the CLI-facing current-scope accounting: a rejected legacy member
# may coexist with a valid F-only result, but the ring is nonterminal and must
# never emit the resume-authorizing spine_ring_done marker.
mktempdir() do kb
    objects = joinpath(kb, "objects")
    mkpath(objects)
    open(joinpath(objects, "SOLVED__R3_003__1.json"), "w") do io
        JSON.print(io, parent)
    end
    open(joinpath(objects, "SOLVED__R3_003__1__R1.json"), "w") do io
        JSON.print(io, forged_negative)
    end
    main_output = joinpath(kb, "main-results.jsonl")
    main_stdout_path = joinpath(kb, "main-stdout.txt")
    old_kb = get(ENV, "KB_DIR", nothing)
    old_output = get(ENV, "RESULTS_JSONL", nothing)
    try
        ENV["KB_DIR"] = kb
        ENV["RESULTS_JSONL"] = main_output
        open(main_stdout_path, "w") do stdout_stream
            redirect_stdout(stdout_stream) do
                Spine.main(["R3_003"])
            end
        end
    finally
        old_kb === nothing ? delete!(ENV, "KB_DIR") :
            (ENV["KB_DIR"] = old_kb)
        old_output === nothing ? delete!(ENV, "RESULTS_JSONL") :
            (ENV["RESULTS_JSONL"] = old_output)
    end
    main_rows = [
        JSON.parse(line) for line in eachline(main_output)
        if !isempty(line)
    ]
    @assert any(
        get(row, "kind", "") == "spine_ring_incomplete" &&
        get(row, "ring", "") == "R3_003" &&
        get(row, "authority", "") ==
            "nonterminal_no_completion_authority" &&
        get(row, "rejected_entry_ids", String[]) ==
            [forged_negative["id"]]
        for row in main_rows)
    @assert !any(
        get(row, "kind", "") == "spine_ring_done"
        for row in main_rows)
    main_stdout = read(main_stdout_path, String)
    @assert occursin("SPINE MINT FINISHED:", main_stdout)
    @assert occursin("terminal=0 incomplete=1 errors=0", main_stdout)
    @assert !occursin("SPINE MINT DONE", main_stdout)
end

println("spine member routing: negative/nonterminal/unknown fail-closed PASS")
