# Independent breadth-first enumeration, using actual GAP permutations.
Read("results/mathieu_input.g");;
Read("results/mathieu_sylow_generators.g");;
S := Group(sylowgens);;
Assert(0,Size(S)=1024 and ForAll(GeneratorsOfGroup(S),g->g in M));;
inv := Filtered(Elements(S),g->Order(g)=2);;
layer := [[()]];; counts := [];; rank := 0;;
while Length(layer)>0 do
 Add(counts,Length(layer));
 Print("Rank ",rank,": ",Length(layer)," subgroups\n");
 next := [];
 for el in layer do
  for g in inv do
   if not g in el and ForAll(el,h->g*h=h*g) then
    Add(next,Union(el,List(el,h->h*g)));
   fi;
  od;
 od;
 layer := Set(next);
 rank := rank+1;
od;
Assert(0,counts=[1,191,2091,3643,1449,130,2]);;
PrintTo("results/mathieu_verified_counts.json",counts,"\n");;
Print("Independent GAP enumeration agrees.\n");
QUIT;
