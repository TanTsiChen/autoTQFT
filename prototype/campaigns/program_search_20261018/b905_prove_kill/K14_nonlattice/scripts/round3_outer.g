# Conservative outer envelope O(D4) x S4. No lifting assertion is made.
SizeScreen([100000,100000]);
Read("results/round3_module_outer.g");
if Size(G)<>4608 then Error("Outer envelope order"); fi;
S := SylowSubgroup(G,2);
ee := Filtered(List(ConjugacyClassesSubgroups(S),Representative),
    H->Size(H)=1 or IsElementaryAbelian(H));
PrintTo("results/round3_outer.tsv","index\trank\tprofile\tgenerators\n");
for index in [1..Length(ee)] do
    H := ee[index];
    AppendTo("results/round3_outer.tsv",index,"\t",LogInt(Size(H),2),"\t",
        SortedList(List(Orbits(H,[25..28]),Length)),"\t",
        List(GeneratorsOfGroup(H),p->ListPerm(p,28)),"\n");
od;
Print("PASS outer envelope: ",Length(ee)," elementary classes in Sylow order ",Size(S),"\n");
QUIT;
