"""Torus spin sectors of a selected, separately qualified unitary modular extension.

This is a derived-data operation, not category verification or extension search.
The unpunctured torus supplies every even-parity block. Fixed vortices also
give odd RR states: their S action is punctured data and remains uncomputed.
"""
module SpinTorus
using ..Verify, Nemo
const Q = Verify.QQBAR

# scientific-ref: Bulmash_Barkeshli_spin_torus@arxiv_2109_10922v3

"Project an exact operator between sparse orthonormal bases and check closure."
function project(operator, source, target, n; tracker=nothing, coordinate=nothing)
    length(source) == length(target) || error("spin-sector dimensions disagree")
    # Basis supports are disjoint. This checks orthonormality without another
    # cubic Gram calculation; every operator image is checked, not sampled.
    for basis in (source,target)
        support = Int[]
        for column in basis
            sum((conj(x)*x for x in values(column));init=Q(0)) == 1 || error("spin basis is not normalized")
            append!(support,keys(column))
        end
        length(unique(support)) == length(support) || error("spin basis overlaps")
    end
    result = [[Q(0) for _ in source] for _ in target]
    for (j,column) in enumerate(source)
        image = [sum((operator(i,k)*x for (k,x) in column);init=Q(0)) for i in 1:n]
        residual = copy(image)
        for (i,row) in enumerate(target)
            value = sum((conj(x)*image[k] for (k,x) in row);init=Q(0))
            result[i][j] = value
            for (k,x) in row
                residual[k] -= x*value
            end
        end
        all(iszero,residual) || error("mapping-class image leaves the declared spin sector")
        Verify.advance_progress!(tracker,(coordinate,j))
    end
    result
end

function derive(labels,unit,N,fermion,parent_labels,modular;progress=nothing)
    n = length(labels)
    index = Dict(a=>i for (i,a) in enumerate(labels))
    fermion in labels && fermion != unit || error("selected object is not a nontrivial fermion")
    theta,d = modular["twists"],modular["quantum_dimensions"]
    S = modular["normalized_S"]
    f = index[fermion]
    theta[f] == -1 && d[f] == 1 || error("selected object does not have fermionic twist and dimension")
    outputs_by_label = Dict(a=>Tuple{String,Int}[] for a in labels)
    for ((x,b,c),m) in N
        x == fermion && m > 0 && push!(outputs_by_label[b],(c,m))
    end
    action = Int[]
    for a in labels
        outputs = outputs_by_label[a]
        length(outputs) == 1 && only(outputs)[2] == 1 || error("fermion does not act invertibly")
        push!(action,index[only(outputs)[1]])
    end
    action[f] == index[unit] && all(action[action[i]] == i for i in 1:n) || error("fermion action is not an involution")
    grading = [theta[action[i]]/(theta[f]*theta[i]) for i in 1:n]
    all(x==1 || x == -1 for x in grading) || error("fermion monodromy is not a sign")
    centralizer = findall(isone,grading)
    Set(labels[centralizer]) == Set(parent_labels) || error("supplied parent is not the full fermion centralizer")
    all(action[i] != i for i in centralizer) || error("parent fermion action is not free")
    sum(d[i]^2 for i in 1:n) == 2*sum(d[i]^2 for i in centralizer) || error("extension is not minimal")
    pairs0 = [(i,action[i]) for i in centralizer if i < action[i]]
    pairs1 = [(i,action[i]) for i in 1:n if grading[i] == -1 && i < action[i]]
    fixed = [i for i in 1:n if grading[i] == -1 && action[i] == i]
    length(pairs0) == length(pairs1)+length(fixed) || error("torus spin dimensions disagree")
    h = inv(sqrt(Q(2)))
    paired(pairs,sign) = [Dict(i=>h,j=>sign*h) for (i,j) in pairs]
    bases = Dict("00"=>paired(pairs0,1), "01"=>paired(pairs0,-1),
        "10"=>vcat(paired(pairs1,1),[Dict(i=>Q(1)) for i in fixed]),
        "11"=>paired(pairs1,-1))
    names = Dict("00"=>(0,0), "01"=>(0,1), "10"=>(1,0), "11"=>(1,1))
    sectors = Dict{String,Any}()
    maps = Dict("S"=>Dict{String,Any}(), "T"=>Dict{String,Any}())
    phase = Verify.start_progress(progress,"SPIN_TORUS_MAPS",()->2*sum(length,values(bases)))
    for key in ("00","01","10","11")
        mu,nu = names[key]
        odd = key == "11" ? fixed : Int[]
        sectors[key] = Dict("spin_structure"=>[mu,nu],
            "dimensions"=>Dict("even"=>length(bases[key]),"odd"=>length(odd),
                               "total"=>length(bases[key])+length(odd)),
            "even_basis"=>[[Dict("label"=>labels[i],"coefficient"=>column[i]) for i in sort!(collect(keys(column)))]
                for column in bases[key]],
            "odd_basis"=>[Dict("label"=>labels[i],"puncture"=>fermion) for i in odd])
        for operation in ("S","T")
            target = operation == "S" ? string(nu,mu) : string(mu,mod(nu+mu+1,2))
            operator = operation == "S" ? ((i,j)->S[i][j]) : ((i,j)->i == j ? theta[i] : Q(0))
            even = project(operator,bases[key],bases[target],n;tracker=phase,coordinate=(operation,key,target))
            odd_available = isempty(odd) || operation == "T"
            odd_matrix = odd_available ? [[i == j ? theta[i] : Q(0) for j in odd] for i in odd] : nothing
            maps[operation][key] = Dict("source_sector"=>key,"target_sector"=>target,
                "rows"=>"target basis", "columns"=>"source basis", "parity_preserved"=>true,
                "even"=>Dict("status"=>"PROVED","matrix"=>even),
                "odd"=>Dict("status"=>odd_available ? "PROVED" : "UNRESOLVED","matrix"=>odd_matrix,
                    "reason"=>odd_available ? "empty sector or exact diagonal twist on the fermion-punctured basis" :
                        "The fermion-punctured S action is not computed by the ordinary modular S matrix."))
        end
    end
    Verify.finish_progress!(phase)
    Dict("genus"=>1, "spin_convention"=>"0=NS (antiperiodic), 1=R (periodic); entries ordered by alpha,beta cycles",
        "sector_basis_convention"=>"ordinary torus simple-charge basis with normalized +/- fermion pairs; odd RR uses a fermion puncture",
        "surface_assumptions"=>"closed connected spatial torus without physical quasiparticle insertions; even and odd fermion parity reported separately; not finite-lattice degeneracy",
        "fermion"=>fermion,"centralizer_labels"=>labels[centralizer],
        "vortex_pairs"=>[[labels[i],labels[j]] for (i,j) in pairs1],
        "fixed_vortices"=>labels[fixed],"sectors"=>sectors,"maps"=>maps,
        "mapping_class_actions_complete"=>isempty(fixed),
        "T_convention"=>modular["T_convention"],
        "multiplicative_central_charge"=>modular["multiplicative_central_charge"],
        "chiral_central_charge_mod_8"=>modular["chiral_central_charge_mod_8"],
        "absolute_chiral_central_charge"=>nothing,
        "topological_entanglement_entropy"=>Verify.vacuum_disk_tee(modular["total_quantum_dimension"]/2;
            sectors="parent anyons modulo the local fermion; excludes extension vortices"),
        "checks"=>Dict("fermion_involution"=>true,"parent_is_full_centralizer"=>true,
            "minimal_extension_dimension"=>true,"even_basis_orthonormality"=>true,"even_map_closure"=>true),
        "limitations"=>["Selected extension only; no search or uniqueness claim.",
            "Only genus one. Absolute central charge and microscopic realization require independent input.",
            "Odd RR S is uncomputed when fixed vortices exist; those states are not dropped."])
end

end
