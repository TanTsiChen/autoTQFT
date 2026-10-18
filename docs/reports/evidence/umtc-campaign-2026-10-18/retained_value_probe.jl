# Cost and exact binding of eight selected original Q(zeta35) values.
# This is neither a complete-category verification nor a mathematical reduction.
using Nemo, JSON
include(joinpath(ARGS[1],"prototype/jl/src/SpecIO.jl"))
include(joinpath(ARGS[1],"prototype/jl/src/CoefficientFields.jl"))
const CF=CoefficientFields
const EX=SpecIO.Exact

function timed(action,name)
    println(stderr,"START ",name); flush(stderr)
    result=@timed action()
    println(stderr,"RETURN ",name," seconds=",result.time," allocated_bytes=",result.bytes); flush(stderr)
    result
end

function main()
    data=SpecIO.load_spec_document(ARGS[2])
    data["field"]["conductor"]==35 || error("wrong source field")
    data["field"]["embedding"]=="z=exp(2*pi*i/35)" || error("wrong source embedding")
    K,z=cyclotomic_field(35;cached=false)
    root=EX.standard_primitive_root(35)
    CF.is_faithful_embedding(K,root) || error("unfaithful embedding")
    P=parent(defining_polynomial(K))
    decode(raw)=K(P([QQ(q...) for q in raw]))
    values=[decode(row[2]) for row in data["values"]]
    results=Any[]
    for (index,value) in enumerate(values)
        canonical=timed("canonical_"*string(index)) do
            exact=CF.embedded_value(K,root,value)
            literal=EX.serialize_qqbar(exact)
            rebuilt=SpecIO.rebuild_exact(literal)
            CF.embedded_value_equals(K,root,value,rebuilt) || error("canonical image differs")
            literal
        end
        push!(results,Dict("index"=>index,"seconds"=>canonical.time,
            "allocated_bytes"=>canonical.bytes,"canonical_bytes"=>sizeof(JSON.json(canonical.value)),
            "native_bytes"=>sizeof(JSON.json(data["values"][index][2]))))
    end
    # Warm exact coordinate reading/reduction: no unmeasured category claim.
    coordinate=timed("coordinate_read_repeat") do
        for (i,row) in enumerate(data["values"])
            decoded=decode(row[2]); decoded==values[i] || error("coordinate changed")
        end
    end
    public_read = if length(ARGS)==3 && ARGS[3]=="common-field"
        generator=EX.serialize_qqbar(root)
        function selected_read()
            decoder=SpecIO.ExactValueDecoder(generator;native_field=true)
            out=[SpecIO.decode_exact_value!(decoder,Dict("coordinates"=>row[2]))
                 for row in data["values"]]
            (decoder,out)
        end
        prepared=timed(selected_read,"maintained_selected_field_read")
        repeated=timed(selected_read,"maintained_selected_field_fresh_repeat")
        decoder,out=prepared.value
        decoder.root==root || error("selected embedding changed")
        for (actual,expected) in zip(out,values)
            all(coeff(actual,i)==coeff(expected,i) for i in 0:degree(K)-1) ||
                error("selected rational power coordinates changed")
        end
        # The ordinary exact reader of those same selected values also agrees;
        # it neither loads the remaining chart nor infers a category verdict.
        embedded=timed("maintained_selected_embedded_read") do
            ordinary=SpecIO.ExactValueDecoder(generator)
            for (i,row) in enumerate(data["values"])
                actual=SpecIO.decode_exact_value!(ordinary,Dict("coordinates"=>row[2]))
                CF.embedded_value_equals(K,root,values[i],actual) || error("selected exact value changed")
            end
        end
        Dict("selected_values"=>length(out),"seconds"=>prepared.time,
             "allocated_bytes"=>prepared.bytes,"same_exact_values"=>true,
             "fresh_repeat_seconds"=>repeated.time,"fresh_repeat_allocated_bytes"=>repeated.bytes,
             "embedded_seconds"=>embedded.time,"embedded_allocated_bytes"=>embedded.bytes)
    else
        nothing
    end
    println(JSON.json(Dict("scope"=>"eight selected original coefficients, no category verification",
        "field_degree"=>degree(K),"values"=>results,
        "coordinate_repeat_seconds"=>coordinate.time,
        "coordinate_repeat_allocated_bytes"=>coordinate.bytes,
        "maintained_selected_read"=>public_read,
        "original_archive_member_bytes"=>data["source_bytes"])))
end
main()
