#!/usr/bin/env julia
# Optional exact property checks; the caller owns the complete NF/NFR proof.
include(joinpath(@__DIR__, "src", "Verify.jl"))
using .Verify, Nemo

function main()
    length(ARGS) == 3 || error("usage: category_properties.jl SPEC WITNESSES NF|NFR")
    ARGS[3] in ("NF", "NFR") || error("expected NF or NFR scope")
    progress(event) = (println(stderr, Verify.SpecIO.canonical_json(Dict(
        string(k)=>v for (k,v) in pairs(event)))); flush(stderr))
    document = Verify.SpecIO.load_spec_document(ARGS[1])
    scalar = document["indexing"] == "scalar@v1"
    decoder = Verify.SpecIO.ExactValueDecoder(get(document, "coefficient_field", nothing))
    loaded = scalar ? Verify.SpecIO._load_spec_v3_scalar_envelope(
        ARGS[1]; document=document, progress=progress, native_field=false) :
        Verify._load_matrix_spec_envelope(ARGS[1]; document=document, progress=progress,
            decoder=decoder, native_field=false, read_only=true)
    document = nothing
    labels, unit, N, F, R = loaded.data
    if scalar
        F = Dict(k=>Dict((1,1,1,1)=>v) for (k,v) in F)
        R = Dict(k=>Dict((1,1)=>v) for (k,v) in R)
    end
    witness = Verify.SpecIO.load_spec_document(ARGS[2])
    Set(keys(witness)) <= Set(["gram", "twists"]) || error("unexpected property witness")
    decode(value) = Verify.SpecIO.decode_exact_value!(decoder, value)
    errors = Dict{String,Any}()
    function parsed(name, operation)
        try
            operation()
        catch error
            error isa InterruptException && rethrow()
            outcome = error isa Verify.SpecIO.SpecificationInputError || error isa Verify.Exact.ExactInputError ?
                :INPUT_INVALID : error isa Verify.SpecIO.VerifierCapabilityError ? :UNSUPPORTED : :UNRESOLVED
            errors[name] = (outcome, sprint(showerror, error))
            nothing
        end
    end
    gram = !haskey(witness, "gram") ? nothing : parsed("metric", () -> begin
        witness["gram"] isa AbstractDict || throw(Verify.SpecIO.SpecificationInputError("Gram data must be an object"))
        G = Dict{NTuple{3,String},MatElem}()
        for (key, rows) in witness["gram"]
            parts = split(key,"|")
            length(parts) == 3 || throw(Verify.SpecIO.SpecificationInputError("invalid Gram channel"))
            channel = NTuple{3,String}(parts)
            m = get(N, channel, 0)
            rows isa AbstractVector && length(rows) == m && m > 0 &&
                all(row -> row isa AbstractVector && length(row) == m, rows) ||
                throw(Verify.SpecIO.SpecificationInputError("Gram shape differs from its fusion channel"))
            G[channel] = matrix(Verify.QQBAR, [decode(rows[i][j]) for i in 1:m, j in 1:m])
        end
        G
    end)
    twists = !haskey(witness, "twists") ? nothing : parsed("ribbon", () -> begin
        witness["twists"] isa AbstractDict || throw(Verify.SpecIO.SpecificationInputError("twists must be an object"))
        Dict(a=>decode(v) for (a,v) in witness["twists"])
    end)
    results = verify_category_structures_v2(labels, unit, N, F,
        ARGS[3] == "NFR" ? R : nothing; gram=gram, twists=twists, progress=progress)
    merge!(results, errors)
    cache = Dict{QQBarFieldElem,Any}()
    encode(value::QQBarFieldElem) = get!(cache,value) do
        Verify.Exact.serialize_qqbar(value)
    end
    encode(value::AbstractDict) = Dict(string(k)=>encode(v) for (k,v) in value)
    encode(value::AbstractVector) = [encode(v) for v in value]
    encode(value) = value
    output = Dict(name=>Dict("outcome"=>string(result[1]), "reason"=>result[2],
        "data"=>length(result)>2 ? encode(result[3]) : nothing) for (name,result) in results)
    println(Verify.SpecIO.canonical_json(output))
end

main()
