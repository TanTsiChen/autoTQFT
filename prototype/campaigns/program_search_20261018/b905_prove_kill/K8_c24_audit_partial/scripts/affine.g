# Independently generated affine Sylow: translations and upper transvections.
gens := [];;
for i in [0..3] do
  Add(gens,PermList(List([0..15],x-> 1+x+2^i*(1-2*(QuoInt(x,2^i) mod 2)))));
od;
for i in [0..2] do for j in [i+1..3] do
  Add(gens,PermList(List([0..15],x-> 1+x+2^i*(1-2*(QuoInt(x,2^i) mod 2))*(QuoInt(x,2^j) mod 2))));
od; od;
S := Group(gens);;
cc := ConjugacyClassesSubgroups(S);;
es := Filtered(List(cc,Representative),H->IsElementaryAbelian(H) and (Size(H)=1 or PrimeDivisors(Size(H))=[2]));;
PrintTo("results/affine_native.json","{\"order\":",Size(S),",\"classes\":",List(es,H->List(GeneratorsOfGroup(H),p->List([1..16],i->i^p-1))),"}\n");
QUIT;
