#!/usr/bin/env julia
# Additional matrix TQFT checks on a caller-bound complete positive parent.
# This driver neither repeats coherence nor certifies its own input provenance.
# The public interpretation owner supplies frozen parent and witness bytes.
include(joinpath(@__DIR__, "src", "Verify.jl"))
using .Verify, Nemo

function main()
    length(ARGS) == 2 || error("usage: unitary_modular_driver.jl SPEC WITNESS")
    progress(event) = (println(stderr, Verify.SpecIO.canonical_json(Dict(
        string(key)=>value for (key,value) in pairs(event)))); flush(stderr))
    result = try
        loaded = Verify._load_matrix_spec_envelope(ARGS[1]; progress=progress)
        labels, unit, N, F, R = loaded.data
        witness = Verify.SpecIO.load_spec_document(ARGS[2])
        Set(keys(witness)) == Set(["gram", "twists"]) || throw(
            Verify.SpecIO.SpecificationInputError("witness needs exactly gram and twists"))
        decoder = Verify.SpecIO._ExactSpecValueDecoder()
        decode(value) = Verify.SpecIO._decode_exact_spec_value!(decoder, value)
        G = Dict{NTuple{3,String},MatElem}()
        witness["gram"] isa AbstractDict && witness["twists"] isa AbstractDict || throw(
            Verify.SpecIO.SpecificationInputError("gram and twists must be objects"))
        for (key, rows) in witness["gram"]
            parts = split(key,"|")
            length(parts) == 3 || throw(Verify.SpecIO.SpecificationInputError("invalid Gram channel"))
            channel = NTuple{3,String}(parts)
            m = get(N,channel,0)
            rows isa AbstractVector && length(rows) == m && m > 0 &&
                all(row -> row isa AbstractVector && length(row) == m, rows) || throw(
                    Verify.SpecIO.SpecificationInputError("Gram shape differs from its complete fusion channel"))
            G[channel] = matrix(Verify.QQBAR, [decode(rows[i][j]) for i in 1:m, j in 1:m])
        end
        theta = Dict(a=>decode(v) for (a,v) in witness["twists"])
        verify_unitary_modular_witness_v2(labels,unit,N,F,R,G,theta; progress=progress)
    catch error
        if error isa Verify.SpecIO.SpecificationInputError || error isa Verify.Exact.ExactInputError
            (:INPUT_INVALID, sprint(showerror,error))
        elseif error isa Verify.SpecIO.VerifierCapabilityError
            (:UNSUPPORTED, sprint(showerror,error))
        else
            rethrow()
        end
    end
    cache = Dict{QQBarFieldElem,Any}()
    encode(value::QQBarFieldElem) = get!(cache,value) do
        Verify.Exact.serialize_qqbar(value)
    end
    encode(value::AbstractDict) = Dict(string(k)=>encode(v) for (k,v) in value)
    encode(value::AbstractVector) = [encode(v) for v in value]
    encode(value) = value
    output = Verify._observed_exact_operation(progress, "UNITARY_MODULAR_ENCODE") do
        Verify.SpecIO.canonical_json(Dict("outcome"=>string(result[1]),
            "reason"=>result[2], "data"=>length(result)>2 ? encode(result[3]) : nothing))
    end
    println(output)
end

main()
