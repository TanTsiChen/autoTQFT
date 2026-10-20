# Only finite AGL(4,2), whose Sylow group has order 1024.
SizeScreen([100000,100000]);
# Points x=0,...,15 are their binary coordinates, avoiding package-specific
# AGL constructors. Translation, coordinate rotation and a transvection
# generate the affine general linear group.
XorBit := function(x,b) local v; v:=2^b;
    if QuoInt(x,v) mod 2=0 then return x+v; else return x-v; fi;
end;
translation := PermList(List([0..15],x->XorBit(x,0)+1));
rotation := PermList(List([0..15],x->2*(x mod 8)+QuoInt(x,8)+1));
transvection := PermList(List([0..15],function(x)
    if QuoInt(x,2) mod 2=1 then return XorBit(x,0)+1; else return x+1; fi;
end));
G := Group(translation,rotation,transvection);
if Size(G)<>322560 or NrMovedPoints(G)<>16 then Error("AGL model"); fi;
S := SylowSubgroup(G,2);
classes := ConjugacyClassesSubgroups(S);
ee := Filtered(List(classes,Representative),H->Size(H)=1 or IsElementaryAbelian(H));
PrintTo("results/round2_affine_outer.tsv","index\trank\tprofile\tgenerators\n");
for index in [1..Length(ee)] do
    H := ee[index];
    AppendTo("results/round2_affine_outer.tsv",index,"\t",LogInt(Size(H),2),"\t",
        SortedList(List(Orbits(H,[1..16]),Length)),"\t",
        List(GeneratorsOfGroup(H),p->ListPerm(p,16)),"\n");
od;
Print("PASS AGL(4,2): ",Length(ee)," elementary classes in Sylow order ",Size(S),"\n");
QUIT;
