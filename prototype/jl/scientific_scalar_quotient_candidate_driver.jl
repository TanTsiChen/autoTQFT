#!/usr/bin/env julia

"""Untrusted scalar F or joint F/R family-partition proposer.

Both profiles keep their complete family, exact Aut(N)-then-Gauge action and
membership edges. The separate quotient executors still reconstruct and
check them after the Python boundary consumes positive C8 coverage. This
driver does not issue a verdict, category identity or family-coverage claim.
"""

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "GaugeClasses.jl"))
using .Verify, .GaugeClasses
import JSON

# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1

function _result(kind, outcome, claim=nothing)
    joint = kind == "braiding"
    Dict{String,Any}(
        "schema" => "scientific-scalar-$kind-quotient-proposal-output@v1-candidate",
        "authority" => joint ?
            "untrusted_exact_joint_partition_proposal_no_verdict_no_identity_no_writer" :
            "untrusted_exact_partition_proposal_no_verdict_no_identity_no_writer",
        "execution_outcome" => outcome, "quotient_claim" => claim,
        "scientific_verdict" => "NONE",
        "exact_equivalence_authority" => false, "global_quotient_authority" => false,
        "category_identity_authority" => false, "writer_authority" => false,
        "product_authority" => false)
end

function _load(path)
    loaded = Verify._load_spec_v3_scalar_envelope(path)
    isempty(loaded.unrecognised) || throw(Verify.SpecificationInputError(
        "quotient input contains unrecognised coordinates"))
    loaded.data
end

function propose(kind, domain_path, root, count)
    kind in ("fusion", "braiding") || error("unknown scalar quotient profile")
    count > 0 || throw(Verify.SpecificationInputError(
        "quotient requires a nonempty frozen family"))
    joint = kind == "braiding"
    domain = if joint
        nothing
    else
        labels, unit, Nd, F, R = _load(domain_path)
        isempty(F) && isempty(R) || throw(Verify.SpecificationInputError(
            "fusion quotient domain must be a closed scalar N-only presentation"))
        (labels, unit, Nd)
    end
    prefix = joint ? "pair-" : "proposal-"
    names = [prefix * lpad(string(i), 6, '0') * ".json" for i in 1:count]
    sort!(readdir(root)) == names || throw(Verify.SpecificationInputError(
        "quotient directory differs from its exact count"))
    members = Any[]
    for name in names
        labels, unit, Nd, F, R = _load(joinpath(root, name))
        domain === nothing && (domain = (labels, unit, Nd))
        (labels, unit, Nd) == domain && (joint || isempty(R)) ||
            throw(Verify.SpecificationInputError(
                "quotient member belongs to another closed domain"))
        push!(members, joint ? (F,R) : F)
    end
    for i in eachindex(members), j in 1:i-1
        members[i] == members[j] && throw(Verify.SpecificationInputError(
            "quotient family repeats one exact presentation"))
    end
    labels, unit, Nd = domain
    fkeys, rkeys = GaugeClasses._scalar_parent_key_universe(labels, unit, Nd)
    partition = joint ?
        GaugeClasses.classify_braided_orbits(members,fkeys,rkeys,labels,unit,Nd) :
        GaugeClasses.classify_orbits(members,fkeys,labels,unit,Nd)
    get(partition,"certified",false) === true || return _result(kind,"UNRESOLVED")
    claim = Dict{String,Any}(
        "certified" => true,
        "equivalence" => joint ? "equivalence@v1:Aut(N)_semidirect_Gauge_on_F_and_R" :
            "equivalence@v1:Aut(N)_semidirect_Gauge",
        "route" => isempty(fkeys) && (!joint || isempty(rkeys)) && count == 1 ?
            "trivial" : (joint ? "exact_joint_aut_gauge_orbits" : "exact_aut_gauge_orbits"),
        "gauge_classes" => partition["classes"], "orbits" => partition["orbits"],
        "automorphisms" => partition["automorphisms"],
        "membership_witnesses" => partition["membership_witnesses"])
    joint && (claim["gauge_action_ruleset"] = GaugeClasses.JOINT_GAUGE_RULESET)
    _result(kind,"COMPLETED",claim)
end

function main()
    length(ARGS) in (4,5) || error(
        "usage: scalar quotient proposer fusion N_DOMAIN DIRECTORY COUNT OUTPUT | braiding DIRECTORY COUNT OUTPUT")
    kind = first(ARGS)
    ((kind == "fusion" && length(ARGS) == 5) ||
     (kind == "braiding" && length(ARGS) == 4)) || error("invalid scalar quotient arguments")
    root, count_text, output_path = ARGS[end-2:end]
    count = parse(Int,count_text)
    result = try
        propose(kind,kind == "fusion" ? ARGS[2] : nothing,root,count)
    catch error
        (error isa InterruptException || error isa OutOfMemoryError) && rethrow()
        _result(kind,"IMPLEMENTATION_FAILURE")
    end
    open(output_path,"w") do handle
        JSON.print(handle,result)
    end
end

if abspath(PROGRAM_FILE) == @__FILE__
    main()
end
