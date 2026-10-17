Read("results/mathieu_input.g");;
Read("results/mathieu_sylow_generators.g");;
Read("results/mathieu_fusion_input.g");;
S:=Group(sylowgens);;els:=Elements(S);;
Assert(0,Size(S)=1024 and ForAll(GeneratorsOfGroup(S),g->g in M));;
reps:=[];;invariants:=[];;groups:=[];;fusion:=[];;
for row in fusion_input do
 if Length(row[3])=0 then B:=TrivialSubgroup(M);
 else B:=Group(List(row[3],i->els[i]));fi;
 found:=false;
 for j in [1..Length(reps)] do
  if invariants[j]=row[2] and IsConjugate(M,groups[j],B) then
   Add(fusion[j],row[1]);found:=true;break;
  fi;
 od;
 if not found then
  Add(reps,row[1]);Add(invariants,row[2]);Add(groups,B);Add(fusion,[row[1]]);
  Print("M24 class ",Length(reps),": ",row[2]," representative ",row[1],"\n");
 fi;
od;
out:=OutputTextFile("results/mathieu_fusion.json",false);;
SetPrintFormattingStatus(out,false);;
PrintTo(out,"{\"representative_indices\":",reps,",\"fusion\":",fusion,"}\n");;
CloseStream(out);;
Print("Fused ",Length(fusion_input)," S-classes to ",Length(reps)," M24 classes.\n");
QUIT;
