# Independent breadth-first enumeration with GAP's permutation arithmetic.
Read("results/glue_verify_input.g");;
out := OutputTextFile("results/glue_gap_verified.json",false);;
SetPrintFormattingStatus(out,false);;
PrintTo(out,"[");;
first := true;;
for item in cases do
 G := Group(item.generators);
 Assert(0, Size(G)=item.order);
 inv := Filtered(Elements(G),g->Order(g)=2);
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
 PrintTo(out,"{\"lattice\":\"",item.name,"\",\"order\":",Size(G),",\"counts\":",counts,"}");
 Print(item.name,": ",counts,"\n");
od;
PrintTo(out,"]\n");;
CloseStream(out);;
QUIT;
