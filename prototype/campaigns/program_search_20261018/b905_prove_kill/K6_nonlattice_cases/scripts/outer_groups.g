# Enumerate every elementary abelian subgroup class in each Sylow 2-subgroup.
# The installation is read-only. All output goes to this workspace.
SizeScreen([1000000,1000000]);
Emit := function(name,G,degree)
  local P,iso,C,EA,A,d,orbs,profile,counts,r,centralRanks,rm1,diffs,g,v,orbitSets;
  P:=SylowSubgroup(G,2);
  iso:=IsomorphismPcGroup(P);
  C:=SubgroupsSolvableGroup(Image(iso));
  EA:=Filtered(C,IsElementaryAbelian);
  counts:=Collected(List(EA,A->LogInt(Size(A),2)));
  Print("{\"name\":\"",name,"\",\"order\":",Size(G),
        ",\"sylow_order\":",Size(P),",\"classes\":",Length(EA),
        ",\"ranks\":",counts,",\"profiles\":[");
  centralRanks:=[]; orbitSets:=[];
  for r in [1..Length(EA)] do
    A:=PreImage(iso,EA[r]); d:=LogInt(Size(A),2);
    orbs:=Orbits(A,[1..degree]); profile:=SortedList(List(orbs,Length));
    Add(orbitSets,List(orbs,o->SortedList(o)));
    if r>1 then Print(","); fi;
    Print("[",d,",",profile,"]");
    if name="AGL4(2)" then
      rm1:=[List([1..16],x->One(GF(2)))];
      Append(rm1,List([0..3],j->List([0..15],x->(QuoInt(x,2^j) mod 2)*One(GF(2)))));
      diffs:=[];
      for g in GeneratorsOfGroup(A) do
        for v in rm1 do Add(diffs,v+Permuted(v,g)); od;
      od;
      if Length(diffs)=0 then Add(centralRanks,5);
      else Add(centralRanks,5-RankMat(diffs)); fi;
    fi;
  od;
  Print("],\"central_fixed_ranks\":",centralRanks,
        ",\"orbit_sets\":",orbitSets,"}\n");
end;
Emit("M12",MathieuGroup(12),12);
# Construct the affine action on bit vectors, avoiding library-number guesses.
bits:=List([0..15],x->List([0..3],j->QuoInt(x,2^j) mod 2));
K6Encode:=v->1+Sum([1..4],j->v[j]*2^(j-1));
trans:=PermList(List(bits,v->K6Encode([(v[1]+1) mod 2,v[2],v[3],v[4]])));
shear:=PermList(List(bits,v->K6Encode([(v[1]+v[2]) mod 2,v[2],v[3],v[4]])));
cycle:=PermList(List(bits,v->K6Encode([v[4],v[1],v[2],v[3]])));
affine:=Group(trans,shear,cycle);
if Size(affine)<>322560 then Error("Wrong affine group"); fi;
Emit("AGL4(2)",affine,16);
# W(D4) = even sign changes semidirect S4, on the eight signed coordinates.
p:=(1,2)(5,6); q:=(1,2,3,4)(5,6,7,8); s:=(1,5)(2,6);
Emit("W(D4)",Group(p,q,s),8);
Emit("S4",SymmetricGroup(4),4);
QUIT;
