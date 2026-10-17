Read("results/mathieu_input.g");;
Reset(GlobalMersenneTwister,905);;
S := SylowSubgroup(M,2);;
Assert(0,Size(S)=1024);;
Print("M24 order ",Size(M),"; Sylow order ",Size(S),"\n");
PrintTo("results/mathieu_sylow_generators.g", "sylowgens := ", GeneratorsOfGroup(S), ";;\n");
# Work in a group of order 1024, not in the Monster or its full 2-Sylow.
iso := IsomorphismPcGroup(S);;
P := Image(iso);;
cl := ConjugacyClassesSubgroups(P);;
ea := Filtered(cl,c->IsElementaryAbelian(Representative(c)));;
Print("Sylow conjugacy classes of all subgroups: ",Length(cl),"\n");
Print("Sylow conjugacy classes of elementary subgroups: ",Length(ea),"\n");
PrintTo("results/mathieu_elementary.g", "elementary_generators := [\n");
for i in [1..Length(ea)] do
    e := PreImage(iso,Representative(ea[i]));
    AppendTo("results/mathieu_elementary.g",GeneratorsOfGroup(e));
    if i<Length(ea) then AppendTo("results/mathieu_elementary.g",",\n"); fi;
od;
AppendTo("results/mathieu_elementary.g", "];\n");
Print("Elementary class counts by rank: ",Collected(List(ea,c->LogInt(Size(Representative(c)),2))),"\n");
# An involution fixing nine independent cocodes cannot occur: check every
# involution in this Sylow using the faithful cocode permutation action.
C := Group(cocodegens);;
hom := GroupHomomorphismByImages(M,C,mgens,cocodegens);;
Assert(0,Size(Kernel(hom))=1);;
counts := Collected(List(Filtered(Elements(S),x->Order(x)=2),x->Number([1..4096],i->i^Image(hom,x)=i)));;
Print("Involution fixed-cocode cardinalities: ",counts,"\n");
PrintTo("results/mathieu_counts.g", "elementary_class_counts := ",Collected(List(ea,c->LogInt(Size(Representative(c)),2))),";\nfixed_cocode_counts := ",counts,";\n");
QUIT;
