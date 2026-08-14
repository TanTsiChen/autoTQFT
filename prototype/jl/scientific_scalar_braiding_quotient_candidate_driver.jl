#!/usr/bin/env julia

"""Propose the joint scalar F/R quotient of one frozen covered family.

This proposal process computes an exact candidate partition but grants no
equivalence authority.  The independent joint-quotient executor reconstructs
the complete scalar coordinate universe and replays every Aut(N)-then-Gauge
membership edge in a fresh process.
"""

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "GaugeClasses.jl"))
using .Verify, .GaugeClasses
import JSON

# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1

const OUTPUT_SCHEMA =
    "scientific-scalar-braiding-quotient-proposal-output@v1-candidate"
const OUTPUT_AUTHORITY =
    "untrusted_exact_joint_partition_proposal_no_verdict_no_identity_no_writer"
const RULESET =
    "equivalence@v1:Aut(N)_semidirect_Gauge_on_F_and_R"

function _load_pairs(root, count)
    count > 0 || throw(Verify.SpecificationInputError(
        "joint quotient requires a nonempty frozen family"))
    expected = ["pair-" * lpad(string(i), 6, '0') * ".json"
                for i in 1:count]
    sort!(readdir(root)) == expected ||
        throw(Verify.SpecificationInputError(
            "joint quotient pair directory differs from its exact count"))
    pairs = Any[]
    labels = nothing
    unit = nothing
    Nd = nothing
    for name in expected
        path = joinpath(root, name)
        document = Verify.load_spec_document(path)
        loaded = Verify._load_spec_v3_scalar_envelope(path; document = document)
        labels2, unit2, Nd2, Ftab, Rtab = loaded.data
        isempty(loaded.unrecognised) ||
            throw(Verify.SpecificationInputError(
                "joint quotient pair contains unrecognised coordinates"))
        if labels === nothing
            labels, unit, Nd = labels2, unit2, Nd2
        elseif labels2 != labels || unit2 != unit || Nd2 != Nd
            throw(Verify.SpecificationInputError(
                "joint quotient pair belongs to another based ring"))
        end
        push!(pairs, (Ftab, Rtab))
    end
    for i in eachindex(pairs), j in 1:(i - 1)
        pairs[i] == pairs[j] &&
            throw(Verify.SpecificationInputError(
                "joint quotient family repeats one exact F/R pair"))
    end
    pairs, labels, unit, Nd
end

function propose(pair_root, count)
    pairs, labels, unit, Nd = _load_pairs(pair_root, count)
    fkeys, rkeys = GaugeClasses._scalar_parent_key_universe(
        labels, unit, Nd)
    result = GaugeClasses.classify_braided_orbits(
        pairs, fkeys, rkeys, labels, unit, Nd)
    certified = get(result, "certified", false) === true
    claim = certified ? Dict{String,Any}(
        "certified" => true,
        "equivalence" => RULESET,
        "gauge_action_ruleset" => GaugeClasses.JOINT_GAUGE_RULESET,
        "route" => isempty(fkeys) && isempty(rkeys) && count == 1 ?
            "trivial" : "exact_joint_aut_gauge_orbits",
        "gauge_classes" => result["classes"],
        "orbits" => result["orbits"],
        "automorphisms" => result["automorphisms"],
        "membership_witnesses" => result["membership_witnesses"]) : nothing
    Dict{String,Any}(
        "schema" => OUTPUT_SCHEMA,
        "authority" => OUTPUT_AUTHORITY,
        "execution_outcome" => certified ? "COMPLETED" : "UNRESOLVED",
        "quotient_claim" => claim,
        "scientific_verdict" => "NONE",
        "exact_equivalence_authority" => false,
        "global_quotient_authority" => false,
        "category_identity_authority" => false,
        "writer_authority" => false,
        "product_authority" => false)
end

function main()
    length(ARGS) == 3 || error(
        "usage: scientific_scalar_braiding_quotient_candidate_driver.jl " *
        "PAIR_DIRECTORY EXACT_PAIR_COUNT OUTPUT")
    pair_root, count_text, output_path = ARGS
    count = parse(Int, count_text)
    result = try
        propose(pair_root, count)
    catch error
        if error isa InterruptException || error isa OutOfMemoryError
            rethrow()
        end
        Dict{String,Any}(
            "schema" => OUTPUT_SCHEMA,
            "authority" => OUTPUT_AUTHORITY,
            "execution_outcome" => "IMPLEMENTATION_FAILURE",
            "quotient_claim" => nothing,
            "scientific_verdict" => "NONE",
            "exact_equivalence_authority" => false,
            "global_quotient_authority" => false,
            "category_identity_authority" => false,
            "writer_authority" => false,
            "product_authority" => false)
    end
    open(output_path, "w") do handle
        JSON.print(handle, result)
    end
end

main()
