using JSON,Nemo
include(joinpath(ENV["AUTOTQFT_SOURCE_ROOT"],"prototype/jl/src/Exact.jl"))
include(joinpath(ENV["AUTOTQFT_SOURCE_ROOT"],"prototype/jl/src/CoefficientFields.jl"))
using .Exact,.CoefficientFields
const P=first(polynomial_ring(QQ,"t";cached=false))
decode(v)=haskey(v,"rat") ? QQb(QQ(BigInt(v["rat"][1]),BigInt(v["rat"][2]))) : Exact.qqbar_from_root_index(BigInt.(v["coeffs"]),v["root_order"],v["root_index"])
rows=JSON.parsefile(ARGS[1]);output=[];fields=Dict();cache=Dict()
for row in rows
 a=JSON.parsefile(row["original"]);b=JSON.parsefile(row["rewritten"])
 all(a[k]==b[k] for k in ("labels","unit","indexing","N")) || error("changed fusion input")
 field=get(b,"coefficient_field",nothing);fieldkey=JSON.json(field)
 K,root=if field===nothing
  nothing,nothing
 else
  get!(fields,fieldkey) do
   root=decode(field);K,_=number_field(P(BigInt.(field["coeffs"])),"a";cached=false)
   CoefficientFields.is_faithful_embedding(K,root) || error("unfaithful field")
   K,root
  end
 end
 checked=0
 for name in ("F","R")
  Set(keys(a[name]))==Set(keys(b[name])) || error("changed coordinate domain")
  for key in keys(a[name])
   old=a[name][key];fresh=b[name][key];token=JSON.json([old,fresh,field])
   get!(cache,token) do
    value=decode(old)
    if haskey(fresh,"coordinates")
     K===nothing && error("coordinate without field")
     coordinate=K(P([QQ(BigInt(q[1]),BigInt(q[2])) for q in fresh["coordinates"]]))
     CoefficientFields.embedded_value_equals(K,root,coordinate,value) || error("changed algebraic value")
    else
     decode(fresh)==value || error("changed scalar")
    end
    true
   end
   checked+=1
  end
 end
 push!(output,Dict("original_sha256"=>row["original_sha256"],"rewritten_sha256"=>row["rewritten_sha256"],"coordinates_checked"=>checked,"exact_equal"=>true))
 println(JSON.json(Dict("completed_inputs"=>length(output),"total_inputs"=>length(rows),"unique_comparisons"=>length(cache))));flush(stdout)
end
open(ARGS[2],"w") do io JSON.print(io,Dict("inputs"=>output,"unique_comparisons"=>length(cache),"all_equal"=>true)) end
