# Actual conjugacy in S6 x C2, not just conjugacy in its Sylow group.
SizeScreen([100000,100000]);
G := Group((1,2,3,4,5,6),(1,2),(7,8));
if Size(G)<>1440 then Error("wrong outer order"); fi;
P := SylowSubgroup(G,2);
ee := Filtered(List(ConjugacyClassesSubgroups(P),Representative),
    H->Size(H)=1 or IsElementaryAbelian(H));
reps := [];
for H in ee do
    if not ForAny(reps,K->Size(H)=Size(K) and IsConjugate(G,H,K)) then
        Add(reps,H);
    fi;
od;
PrintTo("results/round6_outer_gap.tsv","index\trank\tclass_size\tgenerators\n");
for i in [1..Length(reps)] do
    H := reps[i];
    AppendTo("results/round6_outer_gap.tsv",i,"\t",LogInt(Size(H),2),"\t",
        Index(G,Normalizer(G,H)),"\t",
        List(GeneratorsOfGroup(H),g->ListPerm(g,8)),"\n");
od;
Print("PASS S6 x C2: ",Length(ee)," Sylow classes fuse to ",Length(reps),
      " full-group classes; Sylow order ",Size(P),"\n");
QUIT;
