# Exhaustive elementary-subgroup orbit bounds in Sylow 2-subgroups.
Read("results/ternary_groups.g");
SizeScreen([100000,100000]);
resumeIndex := fail;
if IsBound(GAPInfo.SystemEnvironment.K14_RESUME_INDEX) then
    resumeIndex := GAPInfo.SystemEnvironment.K14_RESUME_INDEX;
fi;
if resumeIndex=fail then
    PrintTo("results/ternary_rank_bounds.txt", "# n,index,monomial_order,permutation_order,diagonal_kernel,sylow_order,elementary_classes,max_rank,max_orbit_bound\n");
    PrintTo("results/ternary_orbit_profiles.tsv", "n\tindex\trank\tprofile\tbound\tgenerators\n");
fi;
for rec0 in codeGroups do
    if resumeIndex<>fail and (rec0.n<>24 or rec0.index<Int(resumeIndex)) then continue; fi;
    n := rec0.n;
    G := Group(List(rec0.gens, PermList));
    if Size(G) <> rec0.order then Error("nauty/GAP order disagreement"); fi;
    blocks := List([1..n], i -> [2*i-1,2*i]);
    hom := ActionHomomorphism(G, blocks, OnSets);
    P := Image(hom);
    kernelSize := Size(Kernel(hom));
    S := SylowSubgroup(P,2);
    if n=24 and kernelSize=4 then
        # Unique decomposable minimum-six case: two ternary Golay codes.
        # The report proves the bound from the 12-coordinate bound and
        # the block-interchanging case. Avoid enumerating an 8192-group.
        AppendTo("results/ternary_rank_bounds.txt",n,",",rec0.index,",",Size(G),",",Size(P),",",kernelSize,",",Size(S),",-1,-1,30\n");
        Print("completed n=24 code=",rec0.index," bound=30 (Golay-square proof)\n");
        continue;
    fi;
    if kernelSize<>2 then Error("unexpected diagonal kernel"); fi;
    if Size(S)>4096 then
        # The uniform ternary eigenspace proof covers this indecomposable
        # case. Do not build its large subgroup lattice within the RAM cap.
        if n<>24 or kernelSize<>2 then Error("unexpected analytic case"); fi;
        AppendTo("results/ternary_rank_bounds.txt",n,",",rec0.index,",",Size(G),",",Size(P),",",kernelSize,",",Size(S),",-2,-1,30\n");
        Print("completed n=24 code=",rec0.index," bound=30 (uniform eigenspace proof)\n");
        continue;
    fi;
    classes := ConjugacyClassesSubgroups(S);
    ee := Filtered(List(classes,Representative), H -> IsElementaryAbelian(H) or Size(H)=1);
    maxRank := 0;
    maxBound := 0;
    for H in ee do
        d := LogInt(Size(H),2);
        profile := SortedList(List(Orbits(H,[1..n]),Length));
        f := Number(profile,x -> x=1);
        t := Length(profile)-f;
        # The diagonal sign kernel modulo global -1 can add at most this rank.
        # For n=16,20 it is zero; decomposable n=24 codes need it retained.
        bound := 1+f+2*t+d+LogInt(kernelSize,2)-1;
        maxRank := Maximum(maxRank,d);
        maxBound := Maximum(maxBound,bound);
        AppendTo("results/ternary_orbit_profiles.tsv",n,"\t",rec0.index,"\t",d,"\t",profile,"\t",bound,"\t",List(GeneratorsOfGroup(H),p -> ListPerm(p,n)),"\n");
    od;
    AppendTo("results/ternary_rank_bounds.txt",n,",",rec0.index,",",Size(G),",",Size(P),",",kernelSize,",",Size(S),",",Length(ee),",",maxRank,",",maxBound,"\n");
    Print("completed n=",n," code=",rec0.index," bound=",maxBound," classes=",Length(ee),"\n");
od;
QUIT;
