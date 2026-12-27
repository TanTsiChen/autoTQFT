#!/usr/bin/env julia
# Qualification only: the public reader owns the complete category proof.
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "TQFTQualification.jl"))
include(joinpath(@__DIR__, "src", "SpinTorus.jl"))
using .Verify, Nemo

function main()
    length(ARGS) in (2,3) && ARGS[2] in ("NF", "NFR") || error("usage: tqft_qualification.jl SPEC NF|NFR [OPTIONS]")
    progress(event) = (println(stderr, Verify.SpecIO.canonical_json(Dict(
        string(k)=>v for (k,v) in pairs(event)))); flush(stderr))
    document = Verify.SpecIO.load_spec_document(ARGS[1])
    scalar = document["indexing"] == "scalar@v1"
    loaded = scalar ? Verify.SpecIO._load_spec_v3_scalar_envelope(
        ARGS[1]; document=document, progress=progress, native_field=false) :
        Verify._load_matrix_spec_envelope(ARGS[1]; document=document, progress=progress,
            native_field=false, read_only=true)
    labels, unit, N, F, R = loaded.data
    if scalar
        F = Dict(k=>Dict((1,1,1,1)=>v) for (k,v) in F)
        R = Dict(k=>Dict((1,1)=>v) for (k,v) in R)
    end
    options = length(ARGS) == 3 ? Verify.SpecIO.load_spec_document(ARGS[3]) : Dict()
    metric_check = get(options,"metric_check",nothing)
    gram = !haskey(options,"gram") ? nothing : Verify.SpecIO.decode_gram!(
        Verify.SpecIO.ExactValueDecoder(get(document,"coefficient_field",nothing)), N, options["gram"])
    result = TQFTQualification.qualify(labels,unit,N,F,ARGS[2] == "NFR" ? R : nothing;
        metric_check=metric_check,gram=gram,progress=progress)
    result["status"] = "evaluated"
    if haskey(options,"spin_selection")
        selection = options["spin_selection"]
        modular = result["interpretations"]["bosonic_modular"]
        checks = result["checks"]
        spin = Dict{String,Any}("scope"=>"selected_spin_torus",
            "extension_unitarizable"=>result["unitarizable"], "extension_modular_status"=>modular["status"],
            "extension_checks"=>Dict(k=>checks[k] for k in ("pseudo_unitary","metric","metric_reused",
                "identity_metric","diagonal_metric","full_metric","pointed_unitarity") if haskey(checks,k)))
        haskey(checks,"supplied_metric") && (spin["extension_metric"] = checks["supplied_metric"])
        if modular["status"] != "PROVED" || get(modular,"unitary",nothing) !== true
            spin["status"] = "unresolved"
            spin["reason"] = "The supplied extension was not qualified as unitary modular."
            spin["data"] = nothing
        else
            spin["status"] = "evaluated"
            spin["data"] = SpinTorus.derive(labels,unit,N,F,selection["fermion"],selection["parent_labels"],modular["data"];progress=progress)
        end
        result = spin
    end
    cache = Dict{QQBarFieldElem,Any}()
    encode(value::QQBarFieldElem) = get!(cache,value) do
        Verify.Exact.serialize_qqbar(value)
    end
    encode(value::AbstractDict) = Dict(string(k)=>encode(v) for (k,v) in value)
    encode(value::AbstractVector) = [encode(v) for v in value]
    encode(value) = value
    println(Verify.SpecIO.canonical_json(encode(result)))
end

main()
