"""Torus spin sectors of a selected, separately qualified unitary modular extension.

This is a derived-data operation, not category verification or extension search.
The unpunctured torus supplies every even-parity block. Fixed vortices give
odd RR states; their S action uses the associator on the fermion-punctured torus.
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

"""S on the fermion-punctured torus in the supplied Hom(b, f ⊗ b) splitting bases.

Closing the x leg of F^(f,b,x)_a traces over every b ⊗ x → a channel.
The positive Kirby loop K = sum_x d_x theta_x W_x / D is T S T,
so S = T^-1 K T^-1. This uses F, not an ordinary-S submatrix.
"""
function punctured_s(labels,unit,N,F,fermion,fixed,modular;progress=nothing)
    # scientific-ref: Delmastro_Gaiotto_Gomis_punctured_torus@arxiv_2101_02218v2
    # scientific-ref: Babakhani_Bonderson_boundary_MCG@arxiv_2210_14943v2
    positions = Dict(labels[i]=>j for (j,i) in enumerate(fixed))
    index = Dict(a=>i for (i,a) in enumerate(labels))
    theta,d = modular["twists"],modular["quantum_dimensions"]
    D = modular["total_quantum_dimension"]
    channels = [(b,x,a,m) for ((b,x,a),m) in N
        if m > 0 && haskey(positions,a) && haskey(positions,b)]
    phase = Verify.start_progress(progress,"SPIN_PUNCTURED_MAPS",()->length(channels))
    S = zero_matrix(Q,length(fixed),length(fixed))
    for (b,x,a,m) in channels
        # Normalized unit associators are implicit. All other entries come
        # from the complete verified F, including every multiplicity index.
        loop = x == unit ? Q(m) : sum((F[(fermion,b,x,a,b,a)][(1,mu,mu,1)]
            for mu in 1:m);init=Q(0))
        i,j,k = index[a],index[b],index[x]
        S[positions[a],positions[b]] += d[k]*theta[k]*loop/(D*theta[i]*theta[j])
        Verify.advance_progress!(phase,(b,x,a))
    end
    T = diagonal_matrix([theta[i] for i in fixed])
    # No Euclidean-unitarity assumption on the raw trivalent bases: a
    # nonorthonormal gauge conjugates S. These relations are gauge invariant.
    checks = Dict("puncture_rotation"=>S^4 == -one(S),
        "projective_modular_relation"=>(S*T)^3 == modular["multiplicative_central_charge"]*S^2)
    Verify.finish_progress!(phase)
    all(values(checks)) || return Dict("status"=>"UNRESOLVED","matrix"=>nothing,
        "reason"=>"The punctured-map consistency replay failed; no odd S is certified.","checks"=>checks)
    Dict("status"=>"PROVED","matrix"=>[[S[i,j] for j in 1:ncols(S)] for i in 1:nrows(S)],
        "reason"=>"complete associator-channel trace and positive Kirby loop on the fermion-punctured torus",
        "checks"=>checks)
end

function derive(labels,unit,N,F,fermion,parent_labels,modular;progress=nothing)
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
    odd_S = isempty(fixed) ? Dict("status"=>"PROVED","matrix"=>[],"reason"=>"empty odd sector") :
        punctured_s(labels,unit,N,F,fermion,fixed,modular;progress=progress)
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
            "odd_basis"=>[Dict("label"=>labels[i],"puncture"=>fermion,
                "fusion_channel"=>[fermion,labels[i],labels[i]],"multiplicity_index"=>1) for i in odd])
        for operation in ("S","T")
            target = operation == "S" ? string(nu,mu) : string(mu,mod(nu+mu+1,2))
            operator = operation == "S" ? ((i,j)->S[i][j]) : ((i,j)->i == j ? theta[i] : Q(0))
            even = project(operator,bases[key],bases[target],n;tracker=phase,coordinate=(operation,key,target))
            odd_result = operation == "S" && !isempty(odd) ? odd_S :
                Dict("status"=>"PROVED","matrix"=>[[i == j ? theta[i] : Q(0) for j in odd] for i in odd],
                    "reason"=>"empty sector or exact diagonal twist on the fermion-punctured basis")
            maps[operation][key] = Dict("source_sector"=>key,"target_sector"=>target,
                "rows"=>"target basis", "columns"=>"source basis", "parity_preserved"=>true,
                "even"=>Dict("status"=>"PROVED","matrix"=>even),
                "odd"=>odd_result)
        end
    end
    Verify.finish_progress!(phase)
    Dict("genus"=>1, "spin_convention"=>"0=NS (antiperiodic), 1=R (periodic); entries ordered by alpha,beta cycles",
        "sector_basis_convention"=>"ordinary torus simple-charge basis with normalized +/- fermion pairs; odd RR uses the supplied Hom(b,f tensor b) splitting coordinates, not assumed orthonormal",
        "surface_assumptions"=>"closed connected spatial torus without physical quasiparticle insertions; even and odd fermion parity reported separately; not finite-lattice degeneracy",
        "fermion"=>fermion,"centralizer_labels"=>labels[centralizer],
        "vortex_pairs"=>[[labels[i],labels[j]] for (i,j) in pairs1],
        "fixed_vortices"=>labels[fixed],"sectors"=>sectors,"maps"=>maps,
        "mapping_class_actions_complete"=>odd_S["status"] == "PROVED",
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
            "Punctured-map coordinates depend on the supplied fusion bases; a failed replay remains unresolved without dropping states."])
end

end
