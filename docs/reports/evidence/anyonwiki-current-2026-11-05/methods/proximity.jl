# Certified componentwise proximity to finite printed decimals, not exact source identity.
using JSON,Nemo
include(joinpath(ENV["AUTOTQFT_SOURCE_ROOT"],"prototype/jl/src/Exact.jl"))
using .Exact

function decimal(s)
    pieces=split(lowercase(s),'e'); exponent=length(pieces)==2 ? parse(Int,pieces[2]) : 0
    pieces=split(pieces[1],'.'); places=length(pieces)==2 ? length(pieces[2]) : 0
    numerator=parse(BigInt,join(pieces)); power=exponent-places
    power>=0 ? QQ(numerator*BigInt(10)^power) : QQ(numerator,BigInt(10)^(-power))
end

values=JSON.parsefile(ARGS[1])["values"];pairs=JSON.parsefile(ARGS[2]);R=ArbField(256)
tolerance=R(QQ(1,BigInt(10)^50));cache=Dict{String,Any}();bad=[];checked=0
for (i,value) in enumerate(values)
    value===nothing && continue
    key=JSON.json(value)
    z=get!(cache,key) do
        haskey(value,"rat") ? QQb(QQ(BigInt(value["rat"][1]),BigInt(value["rat"][2]))) :
        Exact.qqbar_from_root_index(BigInt.(value["coeffs"]),value["root_order"],value["root_index"])
    end
    row=pairs[i]
    ok=abs(R(real(z))-R(decimal(row["re"])))<tolerance &&
       abs(R(imag(z))-R(decimal(row["im"])))<tolerance
    if !ok push!(bad,i-1) end
    global checked+=1
    if i%500==0 println(JSON.json(Dict("checked"=>checked,"failed"=>length(bad))));flush(stdout) end
end
ispath(ARGS[3]) && error("output already exists")
open(ARGS[3],"w") do io
    JSON.print(io,Dict("checked"=>checked,"failed_indices"=>bad,"component_bound"=>"1e-50","ball_precision_bits"=>256,
                      "claim"=>"Each exact candidate lies within the stated component bound of its printed decimal. No uniqueness or exact source identity is asserted."))
end
