# Reuse a retained arithmetic proposal under the original embedding.
# Used only after candidate generation; retained reference R is not search input.
# Paired old/new coefficients propose coordinates, not category validity;
# the existing exact owner checks the new embedding and every value's image.
using JSON, Nemo
source,old_root,original_path,candidates_path,output=ARGS
include(joinpath(source,"prototype/jl/src/Verify.jl"))
const CF=Verify.CoefficientFields
const Q=Verify.QQBAR
started=time_ns()
decoder=Verify.SpecIO.ExactValueDecoder()
decode(v)=Verify.SpecIO.decode_exact_value!(decoder,v;read_only=true)
old=JSON.parsefile(joinpath(old_root,"galois.unverified.json"))
original=JSON.parsefile(original_path)
embedding=JSON.parsefile(joinpath(old_root,"embedding.json"))
document=JSON.parsefile(joinpath(old_root,"coefficient-coordinates.json"))
old["N"]==original["N"] || error("paired presentations have different N")
mapping=Dict{typeof(Q(0)),typeof(Q(0))}()
function bind(a,b)
    haskey(mapping,a) && mapping[a]!=b && error("inconsistent paired coefficient")
    mapping[a]=b
end
for table in ("F","R")
    Set(keys(old[table]))==Set(keys(original[table])) || error("paired coordinates differ")
    for key in keys(old[table])
        a,b=decode(old[table][key]),decode(original[table][key])
        bind(a,b);bind(-a,-b)
        if table=="R"
            bind(2a,2b);bind(-2a,-2b)
        end
    end
end
bind(Q(0),Q(0));bind(Q(1),Q(1))
roots=vcat([embedding["base_source_embedding"]],embedding["source_radicals"])
length(roots)==length(document["fields"]) || error("field tower length differs")
for (field,root) in zip(document["fields"],roots)
    field["root"]=root
end
document["values"]=[Any[Verify.Exact.serialize_qqbar(mapping[decode(row[1])]),row[2]]
    for row in document["values"] if haskey(mapping,decode(row[1]))]
home=CF.coefficient_home_from_coordinates(document;decode_scalar=decode)
for (value,coordinate) in home.val2field
    home.image_equals(coordinate,value) || error("wrong transported coordinate")
end
# Galois transport does not in general commute with conjugation. Derive
# conjugate coordinates in the *new* embedding, checking each exact image.
function conjugate_coordinate(K,root,v)
    if root isa NamedTuple
        base=base_ring(parent(defining_polynomial(K)))
        sign=isreal(root.generator) ? 1 : -1
        conj(root.generator)==sign*root.generator || error("nonquadratic conjugation")
        return sum((K(conjugate_coordinate(base,root.base,coeff(v,j)))*
            (sign*gen(K))^j for j in 0:degree(K)-1);init=K(0))
    end
    conj(root)==inv(root) || error("base is not the selected cyclotomic field")
    evaluate(parent(defining_polynomial(K))(v),inv(gen(K)))
end
for (value,coordinate) in collect(home.val2field)
    conjugate=conjugate_coordinate(home.field,home.embedding_root,coordinate)
    home.image_equals(conjugate,conj(value)) || error("wrong conjugate coordinate")
    home.val2field[conj(value)]=conjugate
end
inputs=Set(decode(v) for v in values(original["F"]))
for R in JSON.parsefile(candidates_path)["candidates"], value in values(R)
    push!(inputs,decode(value))
end
union!(inputs,conj.(collect(inputs)))
all(v->degree(v)==1 || haskey(home.val2field,v),inputs) ||
    error("proposal does not cover every candidate coefficient and conjugate")
ispath(output) && error("refusing to replace an arithmetic proposal")
document=CF.coefficient_home_coordinates(home;encode_scalar=Verify.Exact.serialize_qqbar)
open(io->JSON.print(io,document),output,"w")
println(JSON.json(Dict("fields"=>length(document["fields"]),"values"=>length(home.val2field),
    "candidate_alphabet"=>length(inputs),"seconds"=>(time_ns()-started)/1e9,
    "complete_category_verified"=>false)))
