# W(D6) as signed permutations on {+1,...,+6,-1,...,-6}.
# This is the complementary support's component representation; it
# is not a splitting assertion for the VOA automorphism group.
SizeScreen([100000,100000]);
G := Group((1,2,3,4,5,6)(7,8,9,10,11,12),(1,2)(7,8),(1,7)(2,8));
if Size(G)<>23040 then Error("wrong complementary component order"); fi;
P := SylowSubgroup(G,2);
ee := Filtered(List(ConjugacyClassesSubgroups(P),Representative),
    H->Size(H)=1 or IsElementaryAbelian(H));
Print("Sylow enumeration: ",Length(ee)," elementary classes\n");
reps := [];
for H in ee do
    if not ForAny(reps,K->Size(H)=Size(K) and IsConjugate(G,H,K)) then
        Add(reps,H);
    fi;
od;
PrintTo("results/round6_complement_outer_gap.tsv","index\trank\tclass_size\tgenerators\n");
for i in [1..Length(reps)] do
    H := reps[i];
    AppendTo("results/round6_complement_outer_gap.tsv",i,"\t",LogInt(Size(H),2),"\t",
        Index(G,Normalizer(G,H)),"\t",
        List(GeneratorsOfGroup(H),g->ListPerm(g,12)),"\n");
od;
Print("PASS W(D6): ",Length(reps)," full-group elementary classes; Sylow order ",Size(P),"\n");
QUIT;
