using JSON,Nemo
include(joinpath(ENV["AUTOTQFT_SOURCE_ROOT"],"prototype/jl/src/Exact.jl"))
include(joinpath(ENV["AUTOTQFT_SOURCE_ROOT"],"prototype/jl/src/CoefficientFields.jl"))
using .Exact,.CoefficientFields

input=JSON.parsefile(ARGS[1]);out=ARGS[2];results=[]
const RATIONAL_POLY=first(polynomial_ring(QQ,"q";cached=false))
function observe(phase,kind,unit,ordinal,count,state;message=nothing)
    println(JSON.json(Dict("phase"=>phase,"unit_kind"=>kind,"unit"=>unit,"ordinal"=>ordinal,"count"=>count,"state"=>state,"message"=>message)));flush(stdout)
end
function decode(value)
    haskey(value,"rat") ? QQb(QQ(BigInt(value["rat"][1]),BigInt(value["rat"][2]))) :
    Exact.qqbar_from_root_index(BigInt.(value["coeffs"]),value["root_order"],value["root_index"])
end
for group in input["groups"]
    started=time_ns();ident=group["nf_id"]
    println(JSON.json(Dict("group"=>ident,"state"=>"STARTED","members"=>length(group["members"]))));flush(stdout)
    try
        paths=unique(vcat([group["nf_input"]],[m["nfr_input"] for m in group["members"] if haskey(m,"nfr_input")]))
        specs=Dict(p=>JSON.parsefile(p) for p in paths);values=Dict{String,Any}()
        for spec in Base.values(specs),name in ("F","R"),raw in Base.values(spec[name])
            key=JSON.json(raw)
            get!(()->decode(raw),values,key)
        end
        home=CoefficientFields.relative_coefficient_home(collect(Base.values(values));reduced=true,descriptor=false,progress=observe)
        encoded=Dict{String,Any}()
        for (key,z) in values
            coordinate=if haskey(home.val2field,z)
                home.val2field[z]
            else
                polynomial=Nemo.minpoly(RATIONAL_POLY,z)
                degree(polynomial)==1 || error("coefficient home omitted a non-rational value")
                rational=-coeff(polynomial,0)/coeff(polynomial,1)
                home.field===nothing ? rational : home.field(rational)
            end
            home.image_equals(coordinate,z) || error("coordinate rewrite does not equal the original algebraic value")
            encoded[key]=if home.field===nothing
                Exact.serialize_qqbar(z)
            else
                coefficients=[coeff(coordinate,j) for j in 0:degree(home.field)-1]
                while length(coefficients)>1 && iszero(last(coefficients)) pop!(coefficients) end
                Dict("coordinates"=>[[BigInt(numerator(c)),BigInt(denominator(c))] for c in coefficients])
            end
        end
        field_document=home.field===nothing ? nothing : Exact.serialize_qqbar(home.embedding_root)
        directory=joinpath(out,"field-inputs",ident);mkpath(directory);mapping=Dict()
        for (ordinal,path) in enumerate(paths)
            spec=specs[path]
            if field_document!==nothing spec["coefficient_field"]=field_document end
            for name in ("F","R"),key in keys(spec[name]) spec[name][key]=encoded[JSON.json(spec[name][key])] end
            destination=joinpath(directory,string(ordinal)*".json")
            open(destination,"w") do io JSON.print(io,spec) end
            mapping[path]=destination
        end
        result=Dict("nf_id"=>ident,"outcome"=>"EXACT_REWRITE","files"=>mapping,
                    "unique_values"=>length(values),"field_degree"=>(home.field===nothing ? 1 : degree(home.field)),
                    "seconds"=>(time_ns()-started)/1e9)
        push!(results,result);println(JSON.json(result));flush(stdout)
    catch error
        result=Dict("nf_id"=>ident,"outcome"=>"UNRESOLVED","detail"=>sprint(showerror,error))
        push!(results,result);println(JSON.json(result));flush(stdout)
    end
end
open(ARGS[3],"w") do io JSON.print(io,results) end
