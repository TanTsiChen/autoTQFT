# Independent stabilizers on the entire discriminant group, not merely
# the previously found glue action. All writes stay under K7/results.
Read("results/gap_input.g");;
LoadPackage("smallgrp");;
out := OutputTextFile("results/gap_verification.json",false);;
SetPrintFormattingStatus(out,false);;
PrintTo(out,"[");;
first := true;;
for item in cases do
 A := Group(item.ambient_generators);
 H := Stabilizer(A,Set(item.glue_indices),OnSets);
 Assert(0,Size(H)=item.order);
 Assert(0,IdGroup(H)=item.id);
 inv := Filtered(Elements(H),g->Order(g)=2);
 layer := [[()]];
 counts := [];
 while Length(layer)>0 do
  Add(counts,Length(layer));
  next := [];
  for el in layer do
   for g in inv do
    if not g in el and ForAll(el,h->g*h=h*g) then
     Add(next,Union(el,List(el,h->h*g)));
    fi;
   od;
  od;
  layer := Set(next);
 od;
 Assert(0,counts=item.counts);
 if not first then PrintTo(out,","); fi;
 first := false;
 PrintTo(out,"{\"lattice\":\"",item.name,"\",\"ambient_order\":",Size(A),
         ",\"component_order\":",Size(H),",\"small_group_id\":",IdGroup(H),
         ",\"elementary_subgroups_by_rank\":",counts,"}");
 Print(item.name,": ",IdGroup(H),"; elementary counts ",counts,"\n");
od;
PrintTo(out,"]\n");;
CloseStream(out);;
QUIT;
