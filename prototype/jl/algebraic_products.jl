#!/usr/bin/env julia
# Multiply supplied exact coefficient pairs; this is not a category verifier.
include(joinpath(@__DIR__, "src", "SpecIO.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))
using .SpecIO

function main()
    length(ARGS) == 2 || error("usage: algebraic_products.jl INPUT OUTPUT")
    document = SpecIO.load_spec_document(ARGS[1])
    fields = document isa AbstractDict ? document["coefficient_fields"] : [nothing,nothing]
    length(fields)==2 || error("coefficient products require two field contexts")
    summed = document isa AbstractDict && haskey(document,"sums")
    pairs = summed ? document["sums"] : document isa AbstractDict ? document["pairs"] : document
    pairs isa AbstractVector || error("coefficient pairs must be a list")
    decoders = SpecIO.ExactValueDecoder.(fields)
    encoded = Dict{Any,Any}()
    products = Any[]
    started = time_ns()
    observe = ScientificExactVerifierProgress.verifier_progress_callback(
        "scalar_stacking", "EXACT_COEFFICIENT_PRODUCTS", "coefficient-pairs")
    function progress(completed, state)
        observe((phase="EXACT_COEFFICIENT_PRODUCTS", state=state,
                 completed=completed, total=length(pairs),
                 elapsed_nanoseconds=Int(time_ns() - started)))
    end
    for (i, pair) in enumerate(pairs)
        progress(i - 1, "STARTED")
        try
            terms = summed ? pair : [pair]
            terms isa AbstractVector || error("invalid sum of coefficient products")
            value = SpecIO.Exact.QQb(0)
            for term in terms
                term isa AbstractVector && length(term)==2 || error("invalid coefficient pair")
                values = [SpecIO.decode_exact_value!(decoders[i],term[i];read_only=true) for i in 1:2]
                value += values[1]*values[2]
            end
            push!(products, get!(encoded, value) do
                SpecIO.Exact.serialize_qqbar(value)
            end)
        catch
            progress(i - 1, "FAILED")
            rethrow()
        end
        progress(i, "RETURNED")
    end
    open(ARGS[2], "w") do io
        write(io, SpecIO.canonical_json(products))
    end
end

main()
