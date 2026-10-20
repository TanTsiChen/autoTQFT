# Exact elementary subgroup conjugacy cover of GL(5,2) and S9.
# The root/commutant lifts and their anomalies are NOT classified by this file.

ElementaryCover := function(G, tag)
    local classes, level, next, E, C, cs, cl, x, H, inv, recH, old,
          nodes, candidates, found, r, result, gens, i, j, v, row;
    classes := [rec(group := TrivialSubgroup(G), rank := 0,
                    invariant := [Size(G), [1]], parent := 0)];
    level := [1];
    candidates := 0;
    r := 0;
    while Length(level) > 0 do
        next := [];
        for i in level do
            E := classes[i].group;
            C := Centralizer(G, E);
            cs := ConjugacyClasses(C);
            for cl in cs do
                x := Representative(cl);
                if Order(x) <> 2 or x in E then
                    continue;
                fi;
                H := ClosureGroup(E, x);
                if not IsElementaryAbelian(H) or Size(H) <> 2*Size(E) then
                    Error("non-elementary extension");
                fi;
                candidates := candidates + 1;
                inv := [Size(Centralizer(G, H)),
                        SortedList(List(Orbits(H, MovedPoints(G)), Length))];
                found := false;
                for j in next do
                    old := classes[j];
                    if inv = old.invariant and IsConjugate(G, H, old.group) then
                        found := true;
                        break;
                    fi;
                od;
                if not found then
                    Add(classes, rec(group := H, rank := r+1,
                                     invariant := inv, parent := i));
                    Add(next, Length(classes));
                fi;
            od;
        od;
        Print(tag, " rank ", r+1, ": ", Length(next),
              " classes; ", candidates, " cumulative extensions\n");
        level := next;
        r := r+1;
    od;
    result := [];
    for i in [1..Length(classes)] do
        recH := classes[i];
        E := recH.group;
        gens := List(GeneratorsOfGroup(E), x -> List([1..LargestMovedPoint(G)], j -> j^x));
        Add(result, [recH.rank, Size(Centralizer(G, E)), Size(Normalizer(G, E)),
                     SortedList(List(Orbits(E, [1..LargestMovedPoint(G)]), Length)), gens]);
    od;
    PrintTo(Concatenation("results/round8_", tag, "_elementary.gapdata"), result, "\n");
    Print(tag, " DONE total=", Length(classes), " candidates=", candidates, "\n");
end;

gens5 := [];
for source in [0..4] do
    for target in [0..4] do
        if source = target then continue; fi;
        perm := [];
        for x in [1..31] do
            y := x;
            if QuoInt(x, 2^source) mod 2 = 1 then
                if QuoInt(x, 2^target) mod 2 = 1 then
                    y := x - 2^target;
                else
                    y := x + 2^target;
                fi;
            fi;
            Add(perm, y);
        od;
        Add(gens5, PermList(perm));
    od;
od;
G5 := Group(gens5);
if Size(G5) <> 9999360 then Error("GL5 order"); fi;
ElementaryCover(G5, "d9_gl5");
ElementaryCover(SymmetricGroup(9), "d9_s9");
QUIT_GAP(0);
