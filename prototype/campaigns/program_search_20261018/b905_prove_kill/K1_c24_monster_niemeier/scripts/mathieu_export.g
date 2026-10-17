# Reuse the already constructed Sylow subgroup; do not enumerate all subgroups.
Read("results/mathieu_input.g");;
Read("results/mathieu_sylow_generators.g");;
S := Group(sylowgens);;
Assert(0, Size(S)=1024);;
Assert(0, ForAll(GeneratorsOfGroup(S),g->g in M));;
els := Elements(S);;
Assert(0, els[1]=());;
out := OutputTextFile("results/mathieu_sylow.json",false);;
SetPrintFormattingStatus(out,false);;
PrintTo(out,"{\"gap_version\":\"",GAPInfo.Version,"\",\"M24_order\":",Size(M),
 " ,\"sylow_order\":",Size(S),",\"permutations\":[");;
for i in [1..Length(els)] do
 if i>1 then PrintTo(out,","); fi;
 PrintTo(out,List([1..24],j->j^els[i]-1));
od;
PrintTo(out,"],\"orders\":",List(els,Order),",\"multiplication\":[");;
for i in [1..Length(els)] do
 if i>1 then PrintTo(out,","); fi;
 PrintTo(out,List(els,x->PositionSorted(els,els[i]*x)-1));
od;
PrintTo(out,"]}\n");;
CloseStream(out);;
Print("Exported GAP-verified M24 Sylow of order ",Size(S),".\n");
QUIT;
