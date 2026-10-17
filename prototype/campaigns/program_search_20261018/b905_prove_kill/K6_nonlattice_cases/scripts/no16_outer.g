SizeScreen([1000000,1000000]);
Read("results/no16_outer_input.g");;
P:=SylowSubgroup(K6No16Outer,2);; iso:=IsomorphismPcGroup(P);;
classes:=Filtered(SubgroupsSolvableGroup(Image(iso)),IsElementaryAbelian);;
Print("[\n");;
for i in [1..Length(classes)] do
  B:=PreImage(iso,classes[i]);;
  oa:=Orbits(B,[1..8]);;
  # Forget diagram signs to obtain the four A3 factor orbits.
  aorb:=Set(List(oa,o->Set(List(o,x->(x-1) mod 4+1))));;
  borb:=Orbits(B,[9..12]);;
  d:=LogInt(Size(B),2);;
  k:=Length(borb);;
  if ForAny(borb,o->Length(o) mod 2=1) then k:=k-1; fi;
  if i>1 then Print(",\n"); fi;
  Print("{\"outer_rank\":",d,",\"A3_orbits\":",aorb,
        ",\"A1_orbits\":",borb,",\"fixed_anomaly_free_center_rank\":",k,
        ",\"generators\":",List(GeneratorsOfGroup(B),g->List([1..12],x->x^g)),"}");
od;
Print("\n]\n");;
QUIT;
