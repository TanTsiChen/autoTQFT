# Independent use of GAP's built-in Mathieu group and subgroup algorithm.
SetInfoLevel(InfoWarning,0);
m := MathieuGroup(24);;
s := SylowSubgroup(m,2);;
els := Elements(s);;
t := First(els,g -> Order(g)=2 and NrMovedPoints(g)=16);;
octad := Filtered([1..24],i -> i^t=i);;
octads := Orbit(m,octad,OnSets);;
Assert(0,Length(octads)=759);
pc := IsomorphismPcGroup(s);;
# Exhaust all subgroup classes of the small (order 1024) Mathieu Sylow,
# then filter explicitly. This avoids assumptions about intermediate factors.
eas := SubgroupsSolvableGroup(Image(pc));;
eas := Filtered(eas,IsElementaryAbelian);;
eas := List(eas,b -> PreImage(pc,b));;
SortBy(eas,b -> [Size(b),List(Elements(b),g -> Position(els,g))]);;
f := OutputTextFile("results/mathieu.json",false);;
SetPrintFormattingStatus(f,false);
PrintTo(f,"{\"gap_version\":\"",GAPInfo.Version,"\",\"order\":",Size(m),
  ",\"sylow_order\":",Size(s),",\"m_generators\":",
  List(GeneratorsOfGroup(m),g -> List([1..24],i -> i^g-1)),
  ",\"s_generators\":",List(GeneratorsOfGroup(s),g -> Position(els,g)-1),
  ",\"permutations\":",List(els,g -> List([1..24],i -> i^g-1)),
  ",\"octads\":",List(octads,o -> Sum(o,i -> 2^(i-1))),
  ",\"elementary_classes\":[");
for j in [1..Length(eas)] do
  b:=eas[j];;
  if j>1 then PrintTo(f,",");fi;
  PrintTo(f,"{\"order\":",Size(b),",\"generators\":",
    List(MinimalGeneratingSet(b),g -> Position(els,g)-1),
    ",\"elements\":",List(Elements(b),g -> Position(els,g)-1),
    ",\"class_size\":",Index(s,Normalizer(s,b)),"}");
od;
PrintTo(f,"]}\n");CloseStream(f);
Print("GAP elementary Sylow conjugacy classes: ",Length(eas),"\n");
Print("Weighted rank histogram: ",Collected(Concatenation(List(eas,
 b -> List([1..Index(s,Normalizer(s,b))],i -> LogInt(Size(b),2))))),"\n");
QUIT;
