# GAP exact corpus. Invoke under the instrMCPdev shell; GAP itself is native.
# SmallGroups 1--100; extra families are generated explicitly below.
SetInfoLevel(InfoWarning,0);;
LoadPackage("smallgrp");;
SizeScreen([1000000,1000000]);;
out := "results/groups.jsonl";;
if not IsBound(B10Done) then B10Done:=[]; fi;
JSONB10 := function(x)
 local names;
 if x=fail then return "null"; fi;
 if IsString(x) then return Concatenation("\"",x,"\""); fi;
 if IsInt(x) then return String(x); fi;
 if x=true then return "true"; fi;
 if x=false then return "false"; fi;
 if IsList(x) then return Concatenation("[",JoinStringsWithSeparator(List(x,JSONB10),","),"]"); fi;
 if IsRecord(x) then
  names:=SortedList(RecNames(x));
  return Concatenation("{",JoinStringsWithSeparator(List(names,n->Concatenation(JSONB10(n),":",JSONB10(x.(n)))),","),"}");
 fi;
 return JSONB10(String(x));
end;;
HistB10 := xs -> Collected(SortedList(xs));;

GaloisOrbitB10 := function(irr,N)
 local parent,root,a,row,j,k;
 parent:=[1..Length(irr)];
 root:=function(i) while parent[i]<>i do i:=parent[i]; od; return i; end;
 for a in [1..N] do
  if Gcd(a,N)=1 then
   for j in [1..Length(irr)] do
    row:=List(irr[j],x->GaloisCyc(x,a)); k:=Position(irr,row);
    if k=fail then Error("Galois character missing"); fi;
    parent[root(j)]:=root(k);
   od;
  fi;
 od;
 return Length(Set(List([1..Length(irr)],root)));
end;;

GroupB10 := function(G,id,full)
 local order,ct,irr,degs,z,ab,N,rep,dd,cl,c,x,H,ci,ds,chi,d,th,m,a,pos,tw,alltw,allDeg,
      norm,cm,maxm,i,j,decomp,pc,rt,genus,e,sub,normal,cc,wall,wd,orb,stab;
 if id in B10Done then return; fi;
 order:=Size(G); ct:=CharacterTable(G); irr:=Irr(ct); degs:=List(irr,c->c[1]);
 if Sum(degs,d->d^2)<>order then Error("degree sum"); fi;
 cl:=ConjugacyClasses(G); N:=Lcm(List(cl,c->Order(Representative(c))));
 z:=Size(Center(G)); ab:=Size(G/DerivedSubgroup(G));
 rep:=rec(id:=Concatenation("Rep_",id),group_id:=id,group_order:=order,family:="Rep",
    rank:=Length(irr),global_dimension:=order,dimension_histogram:=HistB10(degs),dmax:=Maximum(degs),
    invertibles:=ab,invertible_exponent:=Exponent(G/DerivedSubgroup(G)),fs_exponent:=N,twist_order:=fail,linear_T_conductor:=fail,
    adjoint_dimension:=order/z,universal_grading_order:=z,
    galois_orbits:=GaloisOrbitB10(irr,N),galois_convention:="ordinary character field action",
    boundary_count:=fail,max_fusion_multiplicity:=fail,fusion_subcategory_count:=fail,
    realization:="finite group representations; exact GAP character table");
 if order<=100 then
  normal:=NormalSubgroups(G); rep.fusion_subcategory_count:=Length(normal);
 fi;
 if Length(irr)<=25 then
  maxm:=1;
  for i in [1..Length(irr)] do
   for j in [i..Length(irr)] do
    decomp:=List(irr,chi->ScalarProduct(ct,irr[i]*irr[j],chi));
    maxm:=Maximum(maxm,Maximum(decomp));
   od;
  od;
  rep.max_fusion_multiplicity:=maxm;
 fi;
 AppendTo(out,JSONB10(rep),"\n");
 allDeg:=[]; alltw:=[];
 for c in cl do
  x:=Representative(c); H:=Centralizer(G,x); ci:=Irr(H); m:=Order(x);
  for chi in ci do
   d:=Size(c)*chi[1]; Add(allDeg,d);
   th:=x^chi/chi[1];
   a:=Position(List([0..m-1],a->E(m)^a),th);
   if a=fail then Error("twist not root"); fi;
   a:=a-1;
   Add(alltw,[d,String(a/m)]);
  od;
 od;
 if Sum(allDeg,d->d^2)<>order^2 then Error("double degree sum"); fi;
 if Number(allDeg,d->d=1)<>z*ab then Error("invertible count"); fi;
 rt:=List([1..12],p->Sum(Filtered(cl,c->p mod Order(Representative(c))=0),Size));
 dd:=rec(id:=Concatenation("Double_",id),group_id:=id,group_order:=order,family:="Double",
    rank:=Length(allDeg),global_dimension:=order^2,dimension_histogram:=HistB10(allDeg),dmax:=Maximum(allDeg),
    invertibles:=z*ab,invertible_exponent:=Lcm(Exponent(Center(G)),Exponent(G/DerivedSubgroup(G))),fs_exponent:=N,twist_order:=N,linear_T_conductor:=N,
    adjoint_dimension:=order^2/(z*ab),universal_grading_order:=z*ab,central_charge_mod8:="0",
    galois_orbits:=fail,boundary_count:=fail,max_fusion_multiplicity:=fail,fusion_subcategory_count:=fail,
    dimension_twist_histogram:=Collected(SortedList(alltw)),
    z_genus:=List([1..3],g->Sum(allDeg,d->(order^2/d^2)^(g-1))),
    lens_p_1:=List(rt,x->String(x/order)),
    higher_central_charges_coprime:="all 1; Gauss sum is positive for coprime powers",
    realization:="untwisted Drinfeld center Z(Vec_G); centralizer character degrees and twists");
 if IsAbelian(G) then
  dd.galois_orbits:=Sum(Filtered([1..N],a->Gcd(a,N)=1),a->Product(AbelianInvariants(G),n->Gcd(a-1,n)^2))/Phi(N);
 fi;
 AppendTo(out,JSONB10(dd),"\n");
 # Explicit subgroup / quotient condensations, including full electric walls.
 if full and order<=60 then
  sub:=ConjugacyClassesSubgroups(G);
  for cc in sub do
   H:=Representative(cc); wd:=[];
   for orb in OrbitsDomain(H,Elements(G),OnPoints) do
    x:=Representative(orb); stab:=Centralizer(H,x);
    Append(wd,List(Irr(stab),chi->Length(orb)*chi[1]));
   od;
   if Sum(wd,d->d^2)<>order*Size(H) then Error("wall sum"); fi;
   wall:=rec(parent:=id,subgroup_order:=Size(H),subgroup_id:=IdGroup(H),cost:=order/Size(H),
     rank:=Length(wd),dimension_histogram:=HistB10(wd),global_dimension:=order*Size(H),
     family:="electric_wall",realization:="(Vec_G)^H under conjugation; local child Z(Vec_H)");
   AppendTo("results/walls.jsonl",JSONB10(wall),"\n");
  od;
  for H in NormalSubgroups(G) do
   AppendTo("results/condensations.jsonl",JSONB10(rec(parent:=id,normal_order:=Size(H),
    cost:=Size(H),quotient_id:=IdGroup(G/H),family:="magnetic",realization:="C[N] in Z(Vec_G); local child Z(Vec_(G/N))")),"\n");
  od;
 fi;
 AppendTo("results/groups_completed.ids",id,"\n");
 Print(id," ",order," ",Length(irr)," ",Length(allDeg),"\n");
end;;

for n in [1..100] do
 for i in [1..NumberSmallGroups(n)] do
  GroupB10(SmallGroup(n,i),Concatenation("Small_",String(n),"_",String(i)),true);
 od;
od;
for n in [5..8] do
 GroupB10(SymmetricGroup(n),Concatenation("S",String(n)),false);
 GroupB10(AlternatingGroup(n),Concatenation("A",String(n)),false);
od;
if not IsExistingFile("results/c15_wall.json") then
 G:=SymmetricGroup(6);; H:=SymmetricGroup(5);; wd:=[];;
 for orb in OrbitsDomain(H,Elements(G),OnPoints) do
  x:=Representative(orb);; stab:=Centralizer(H,x);;
  Append(wd,List(Irr(stab),chi->Length(orb)*chi[1]));
 od;
 if Sum(wd,d->d^2)<>86400 then Error("C15 wall dimension"); fi;
 PrintTo("results/c15_wall.json",JSONB10(rec(parent:="S6",subgroup_order:=120,
  subgroup_record:="Double_S5",cost:=6,rank:=Length(wd),dimension_histogram:=HistB10(wd),
  global_dimension:=86400,family:="electric_wall",realization:="(Vec_S6)^S5; Fun(S6/S5); local child D(S5)")),"\n");
fi;
for q in [7,8,9,11,13,16,17,19] do
 GroupB10(PSL(2,q),Concatenation("PSL2_",String(q)),false);
od;
fieldElementsB10:=[];;
for q in [11,13,16,17,19,23,25,27] do
 # Explicit affine permutations avoid a dependency on a non-core AGL alias.
 fieldElementsB10:=Elements(GF(q));;
 affineGeneratorsB10:=List(fieldElementsB10,a->PermList(List(fieldElementsB10,x->Position(fieldElementsB10,x+a))));;
 Add(affineGeneratorsB10,PermList(List(fieldElementsB10,x->Position(fieldElementsB10,Z(q)*x))));;
 GroupB10(Group(affineGeneratorsB10),Concatenation("AGL1_",String(q)),false);
od;
for p in [2,3,5] do
 for m in [1,2] do
  GroupB10(ExtraspecialGroup(p^(2*m+1),"+"),Concatenation("Extra_",String(p),"_",String(m),"_plus"),false);
 od;
od;
rotationB10:=PermList(Concatenation([2..20],[1]));;
reflectionB10:=PermList(List([0..19],x->((-x) mod 20)+1));;
dihedralB10:=Group(rotationB10,reflectionB10);;
directB10:=DirectProduct(dihedralB10,dihedralB10);;
r1B10:=Image(Embedding(directB10,1),rotationB10);;
r2B10:=Image(Embedding(directB10,2),rotationB10);;
s1B10:=Image(Embedding(directB10,1),reflectionB10);;
s2B10:=Image(Embedding(directB10,2),reflectionB10);;
fiberB10:=Group(r1B10^2,r2B10^2,s1B10,s2B10,r1B10*r2B10);;
if Size(fiberB10)<>800 then Error("fiber order"); fi;
GroupB10(fiberB10,"FiberA13_m2",false);
GroupB10(Group((1,2,3,4,5,6,7,8,9,10,11),(3,7,11,8)(4,10,5,6)),"M11",false);
GroupB10(Group((1,13)(2,8)(3,16)(4,12)(6,22)(7,17)(9,10)(11,14),
 (1,22,3,21)(2,18,4,13)(5,12)(6,11,7,15)(8,14,20,10)(17,19)),"M22",false);
QUIT;
