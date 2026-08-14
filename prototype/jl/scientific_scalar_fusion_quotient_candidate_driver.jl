#!/usr/bin/env julia

"""Propose the exact scalar-F presentation quotient of one frozen family.

The input presentations have already been checked individually and covered by
an independent C8 receipt.  This process only runs the exact
``Aut(N) semidirect Gauge`` classifier to propose a partition.  Its output is
untrusted: the separate quotient executor reconstructs the action and replays
every membership edge before issuing any C7/C8 verdict.
"""

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "GaugeClasses.jl"))
using .Verify, .GaugeClasses
import JSON

# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1

const OUTPUT_SCHEMA =
    "scientific-scalar-fusion-quotient-proposal-output@v1-candidate"
const OUTPUT_AUTHORITY =
    "untrusted_exact_partition_proposal_no_verdict_no_identity_no_writer"
const RULESET = "equivalence@v1:Aut(N)_semidirect_Gauge"

function _load_domain(path)
    document = Verify.load_spec_document(path)
    get(document, "schema", nothing) == "spec@v3" ||
        throw(Verify.SpecificationInputError(
            "fusion quotient domain requires spec@v3"))
    loaded = Verify._load_spec_v3_scalar_envelope(path; document = document)
    labels, unit, Nd, Ftab, Rtab = loaded.data
    isempty(Ftab) && isempty(Rtab) && isempty(loaded.unrecognised) ||
        throw(Verify.SpecificationInputError(
            "fusion quotient domain must be a closed scalar N-only presentation"))
    labels, unit, Nd
end

function _load_tables(root, count, labels, unit, Nd)
    expected = ["proposal-" * lpad(string(i), 6, '0') * ".json"
                for i in 1:count]
    sort!(readdir(root)) == expected ||
        throw(Verify.SpecificationInputError(
            "fusion quotient proposal directory differs from its exact count"))
    tables = Any[]
    for name in expected
        path = joinpath(root, name)
        document = Verify.load_spec_document(path)
        loaded = Verify._load_spec_v3_scalar_envelope(path; document = document)
        labels2, unit2, Nd2, Ftab, Rtab = loaded.data
        labels2 == labels && unit2 == unit && Nd2 == Nd &&
            isempty(Rtab) && isempty(loaded.unrecognised) ||
            throw(Verify.SpecificationInputError(
                "fusion quotient proposal belongs to another closed domain"))
        push!(tables, Ftab)
    end
    for i in eachindex(tables), j in 1:(i - 1)
        tables[i] == tables[j] &&
            throw(Verify.SpecificationInputError(
                "fusion quotient family repeats one exact F table"))
    end
    tables
end

function propose(domain_path, proposal_root, count)
    count > 0 || throw(Verify.SpecificationInputError(
        "fusion quotient requires a nonempty frozen family"))
    labels, unit, Nd = _load_domain(domain_path)
    tables = _load_tables(proposal_root, count, labels, unit, Nd)
    fkeys, _ = GaugeClasses._scalar_parent_key_universe(labels, unit, Nd)
    result = GaugeClasses.classify_orbits(
        tables, fkeys, labels, unit, Nd)
    certified = get(result, "certified", false) === true
    claim = certified ? Dict{String,Any}(
        "certified" => true,
        "equivalence" => RULESET,
        "route" => isempty(fkeys) && count == 1 ?
            "trivial" : "exact_aut_gauge_orbits",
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
    length(ARGS) == 4 || error(
        "usage: scientific_scalar_fusion_quotient_candidate_driver.jl " *
        "N_DOMAIN PROPOSAL_DIRECTORY EXACT_PROPOSAL_COUNT OUTPUT")
    domain_path, proposal_root, count_text, output_path = ARGS
    count = parse(Int, count_text)
    result = try
        propose(domain_path, proposal_root, count)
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
