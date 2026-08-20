#!/usr/bin/env julia

include(joinpath(
    @__DIR__, "scalar_a1_fresh_current_milestone_independent_replay.jl"))
using .ScalarA1FreshCurrentMilestoneIndependentReplay

const M = ScalarA1FreshCurrentMilestoneIndependentReplay
const REPO = normpath(joinpath(@__DIR__, "..", ".."))
const CATEGORY = joinpath(
    REPO, "symmetry", "a1_s1_category_crosspath_level_1_release_v1",
    "evidence", "category", "R2_001")
const A1 = joinpath(
    REPO, "symmetry", "a1_s1_levels_1_4_release_v1", "members",
    "level-0001", "construction_replay_identity.json")

@assert M._index_record_filename(
    "checkpoint",
    M.CHECKPOINT_PREFIX * repeat("a", 64), "checkpoint vector") ==
    "6e0fa0ddada43e7721dd64500fc5ee823b5122c1f02344dcfe4105756fe09208.json"
@assert M._index_record_filename(
    "milestone-package",
    M.PACKAGE_PREFIX * repeat("b", 64), "package vector") ==
    "9eb64367e9ea38f5285ac42d215b7351825197b2640fd925c1e7750a93acab80.json"

function load_exact(path)
    M.IR.parse_exact_json_bytes(read(path))
end

function fixture()
    names = (
        "solved_R2_001_1_R1.json",
        "solved_R2_001_1_R2.json",
        "solved_R2_001_2_R1.json",
        "solved_R2_001_2_R2.json",
    )
    ids = ["scalar-$index" for index in eachindex(names)]
    documents = Dict{String,Any}(
        id => load_exact(joinpath(CATEGORY, name))
        for (id, name) in zip(ids, names))
    a1 = load_exact(A1)
    documents["a1"] = a1["payload"]["candidate"]["spec"]
    documents, ids
end

function rejects(operation, label)
    try
        operation()
    catch error
        error isa M.FreshCurrentReplayRejected || rethrow()
        return
    end
    error(label * " was accepted")
end

mktempdir(prefix="autotqft-fresh-receipt-output-test-") do directory
    output = joinpath(directory, "receipt.json")
    raw = Vector{UInt8}(codeunits("{\"exact\":true}"))
    @assert M._write_receipt_exclusive(output, raw) == abspath(output)
    @assert read(output) == raw
    rejects(
        () -> M._write_receipt_exclusive(
            output, Vector{UInt8}(codeunits("{}"))),
        "existing replay receipt overwrite")
    @assert read(output) == raw
end

documents, ids = fixture()
campaign = (documents=documents,)
@assert M._returned_rank2_equivalence_partition(campaign, ids, "a1") ==
    "scalar-4"
mktempdir(prefix="autotqft-fresh-rank2-replay-test-") do directory
    for artifact_id in vcat(ids, ["a1"])
        transported = M._matrix_transport(documents[artifact_id])
        path = joinpath(directory, artifact_id * ".json")
        open(path, "w") do io
            M.IR.write_canonical_json(io, transported)
        end
        result = M.AR.verify(path)
        result[1] == :PROVED || error(
            "independent F/R replay failed for $artifact_id: " *
            String(result[2]))
    end
end

collapsed = deepcopy(documents)
collapsed["scalar-4"] = deepcopy(collapsed["scalar-3"])
rejects(
    () -> M._returned_rank2_equivalence_partition(
        (documents=collapsed,), ids, "a1"),
    "collapsed four-class returned batch")

changed_ring = deepcopy(documents)
pop!(changed_ring["scalar-1"]["N"])
rejects(
    () -> M._returned_rank2_equivalence_partition(
        (documents=changed_ring,), ids, "a1"),
    "incomplete pointed rank-two fusion tensor")

another_a1 = deepcopy(documents)
another_a1["a1"]["F"][only(keys(another_a1["a1"]["F"]))] =
    deepcopy(only(values(another_a1["scalar-1"]["F"])))
another_a1["a1"]["R"][only(keys(another_a1["a1"]["R"]))] =
    deepcopy(only(values(another_a1["scalar-1"]["R"])))
@assert M._returned_rank2_equivalence_partition(
    (documents=another_a1,), ids, "a1") == "scalar-1"

println(
    "scalar_a1_fresh_current_milestone_independent_replay_test: " *
    "complete pointed-rank-two N-derived coordinate universe, zero F/R " *
    "gauge-character action, identity-only based-ring automorphism, exact " *
    "two-F/four-FR partition, independent pentagon/hexagon replay, label-" *
    "independent unique A1 intersection, and collapse/incomplete-ring " *
    "and exclusive receipt-publication controls passed")
