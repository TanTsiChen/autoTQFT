module SymbolicPaulis

using Nemo
using ..SymbolicScalars
import ..SymbolicScalars: polynomial
include("PauliAlgebra.jl")
using .PauliAlgebra

export analyze, projected_paths

function masks(word)
    x,z=big(0),big(0)
    for (j,p) in enumerate(word)
        p in (1,2) && (x |= big(1)<<(j-1))
        p in (2,3) && (z |= big(1)<<(j-1))
    end
    return x,z
end
mask_wire(pair)=Dict("x"=>string(pair[1]),"z"=>string(pair[2]))

"""Complete ordered virtual paths for P V (R V)^(order-1) P.

P is a supplied joint Pauli character; H0 is scalar on it. R denotes the
formal reduced resolvent Q/(E0-H0). Only visited nonzero denominators are
established here. Global isolation, convergence and a full effective-
Hamiltonian expansion are separate propositions.
"""
function projected_paths(d,reference,perturbation,constraints,n,order)
    order isa Integer && !(order isa Bool) && order>0 || throw(ArgumentError("Path order must be a positive integer."))
    order<=d.limits["exponent"] || throw(Nonresult("resource_limit","Path order exceeds the declared exponent budget."))
    basis=CommutingBasis(n); signs=Int[]
    charge_product()=charge!(d,"products")
    character(mask)=prod((signs[j] for j in eachindex(signs) if isodd(mask>>(j-1)));init=1)
    for (terms,eigenvalue) in constraints
        length(terms)==1 || throw(ArgumentError("Each constraint is a single signed Hermitian Pauli word."))
        word,coefficient=only(terms)
        coefficient in (-one(d.fractions),one(d.fractions)) ||
            throw(ArgumentError("A constraint's Pauli coefficient must be +1 or -1."))
        eigenvalue isa Integer && !(eigenvalue isa Bool) && eigenvalue in (-1,1) ||
            throw(ArgumentError("Constraint eigenvalues must be +1 or -1."))
        desired=eigenvalue*(coefficient==one(d.fractions) ? 1 : -1)
        row=adjoin!(basis,masks(word);on_product=charge_product)
        if row.dependent
            row.sign*character(row.combination)==desired ||
                throw(ArgumentError("The supplied constraints have an empty joint eigenspace."))
        else
            push!(signs,desired)
        end
    end
    for terms in (reference,perturbation), weight in values(terms)
        iszero(imagpart(d,weight)) || throw(Nonresult("not_hermitian","Reference and perturbation must be Hermitian on the declared algebraic domain."))
    end
    rows=Any[]; E0=zero(d.fractions)
    for (word,weight) in sort!(collect(reference);by=first)
        key=masks(word)
        all(g->commutes(key,g),basis.generators) ||
            throw(Nonresult("unsupported","The reference is not in the supplied commuting Pauli algebra."))
        row=quotient(basis,key;on_product=charge_product)
        row.remainder==(big(0),big(0)) ||
            throw(Nonresult("unsupported","The reference is not scalar on the supplied joint eigenspace."))
        energy=weight*row.sign*character(row.combination)
        push!(rows,(row.combination,energy)); E0+=energy
    end
    fields=[(masks(word),weight) for (word,weight) in sort!(collect(perturbation);by=first)]
    flips=[sum((commutes(word,g) ? big(0) : big(1)<<(j-1) for (j,g) in enumerate(basis.generators));init=big(0)) for (word,_) in fields]
    denominators=Dict{BigInt,elem_type(d.fractions)}()
    out=Dict{Tuple{BigInt,BigInt},elem_type(d.fractions)}()
    M=length(fields); total=big(M)^order; accounted=big(0); accepted=big(0); visited=big(0)
    pruned=fill(big(0),order); terminal=big(0)
    observe(d.observer,"projected_paths";completed=string(accounted),total=string(total),order)
    function visit(depth,word,syndrome,coefficient)
        for (j,(field,weight)) in enumerate(fields)
            charge_product(); visited+=1
            next_word,phase=product(field,word)
            next_syndrome=xor(syndrome,flips[j])
            value=coefficient*weight*d.fractions(d.zeta^(2*phase))
            if depth==order
                terminal+=1; accounted+=1
                if iszero(next_syndrome)
                    accepted+=1
                    row=quotient(basis,next_word;on_product=charge_product)
                    value*=row.sign*character(row.combination)
                    out[row.remainder]=measure!(d,get(out,row.remainder,zero(d.fractions))+value)
                    length(out)<=d.limits["terms"] || throw(Nonresult("resource_limit","Projected operator term budget exhausted."))
                end
            elseif iszero(next_syndrome)
                pruned[depth]+=1; accounted+=big(M)^(order-depth)
            else
                denominator=get!(denominators,next_syndrome) do
                    gap=sum((2*energy for (mask,energy) in rows if isodd(count_ones(mask&next_syndrome)));init=zero(d.fractions))
                    iszero(gap) && throw(Nonresult("unresolved","A visited intermediate character is resonant with the selected reference energy."))
                    measure!(d,restrict!(d,gap))
                end
                visit(depth+1,next_word,next_syndrome,measure!(d,value/denominator))
            end
            if visited%256==0
                observe(d.observer,"projected_paths";completed=string(accounted),total=string(total),visited_prefixes=string(visited))
            end
        end
    end
    visit(1,(big(0),big(0)),big(0),one(d.fractions))
    accounted==total || error("Ordered path accounting is incomplete.")
    filter!(p->!iszero(last(p)),out)
    observe(d.observer,"projected_paths";completed=string(accounted),total=string(total),visited_prefixes=string(visited))
    return Dict("status"=>"projected_paths_complete","order"=>order,"qubits"=>n,
        "projector_rank"=>string(big(1)<<(n-length(basis.generators))),
        "generators"=>[Dict("pauli"=>mask_wire(g),"eigenvalue"=>s) for (g,s) in zip(basis.generators,signs)],
        "reference_energy"=>encode(d,E0),
        "operator"=>[Dict("pauli"=>mask_wire(word),"coefficient"=>encode(d,value)) for (word,value) in sort!(collect(out);by=first)],
        "visited_denominators"=>[Dict("syndrome"=>string(s),"energy_difference"=>encode(d,v)) for (s,v) in sort!(collect(denominators);by=first)],
        "accounting"=>Dict("total_ordered_paths"=>string(total),"accounted_ordered_paths"=>string(accounted),
            "terminal_paths"=>string(terminal),"accepted_paths"=>string(accepted),"pruned_return_prefixes"=>string.(pruned),"visited_prefixes"=>string(visited)),
        "convention"=>"Formal ordered path sum; equals P V (R V)^(order-1) P if R=Q/(E0-H0) exists, Q=I-P; paths act from right to left; output means P times the displayed Pauli sum times P",
        "basis_convention"=>"P(x,z)=i^popcount(x&z) X^x Z^z; bit j is factor j, factor zero is the first tensor factor",
        "coverage"=>"complete_ordered_paths_under_reported_nonzero_conditions",
        "global_resolvent_domain"=>"not_established",
        "nonclaims"=>["reference ground-state selection or spectral isolation","full effective-Hamiltonian expansion including folded terms","convergence or remainder bound","thermodynamic phase","category realization"])
end

function rational_constant(d,x)
    constant(d,x) || return nothing
    a=iszero(x) ? zero(d.field) : first(coefficients(numerator(x)))
    b=first(coefficients(denominator(x)))
    return is_rational(a/b) ? QQ(a/b) : nothing
end

"""Exact ordering for constants or a completely factorized affine spectrum.

For an affine Cartesian spectrum, the joint multiplicity distribution must
equal the product of its marginals. Checking every tuple proves the required
factorization; no Hamiltonian name or geometrical identification is used.
"""
function minimize(d,histogram,dimension)
    unresolved=Dict("status"=>"unresolved","reason"=>"Exact ordering is qualified for rational constants or a factorized affine spectrum over real parameters.")
    energies=collect(keys(histogram))
    numbers=[rational_constant(d,e) for e in energies]
    if all(x->x!==nothing,numbers)
        order=sortperm(numbers)
        first_energy=energies[first(order)]
        gap=length(order)==1 ? Dict("status"=>"no_excited_level") :
            Dict("status"=>"positive","minimum_of"=>[encode(d,energies[order[2]]-first_energy)])
        return Dict("status"=>"complete","ground_energy"=>encode(d,first_energy),
                    "ground_multiplicity"=>string(histogram[first_energy]),"gap"=>gap)
    end
    # Extract affine slopes and the common energy shift, without a string parser.
    rows=Vector{Any}()
    for energy in energies
        is_constant(denominator(energy)) || return unresolved
        slopes=fill(QQ(0),length(d.variables)); offset=QQ(0)
        den=first(coefficients(denominator(energy)))
        for (c,powers) in zip(coefficients(numerator(energy)),exponent_vectors(numerator(energy)))
            is_rational(c/den) || return unresolved
            value=QQ(c/den)
            if sum(powers)==0
                offset+=value
            elseif sum(powers)==1
                j=findfirst(==(1),powers)
                get(d.parameters,d.names[j],nothing)=="real" || return unresolved
                slopes[j]+=value
            else
                return unresolved
            end
        end
        push!(rows,(slopes,offset))
    end
    offset=last(first(rows))
    all(row->last(row)==offset,rows) || return unresolved
    active=[j for j in eachindex(d.variables) if any(row->!iszero(row[1][j]),rows)]
    isempty(active) && return unresolved
    marginals=[Dict{QQFieldElem,BigInt}() for _ in active]
    joint=Dict{Tuple,BigInt}()
    for (energy,row) in zip(energies,rows)
        key=Tuple(row[1][j] for j in active)
        joint[key]=histogram[energy]
        for (k,slope) in enumerate(key)
            marginals[k][slope]=get(marginals[k],slope,big(0))+histogram[energy]
        end
    end
    total=prod(big(length(m)) for m in marginals)
    total==length(joint) || return unresolved
    for (completed,key) in enumerate(Iterators.product((collect(keys(m)) for m in marginals)...))
        get(joint,Tuple(key),big(0))*dimension^(length(active)-1)==
            prod(marginals[k][slope] for (k,slope) in enumerate(key)) || return unresolved
        completed==total && observe(d.observer,"spectrum_factorization";completed,total=Int(total))
    end
    branch_count=big(3)^length(active)
    if branch_count>d.limits["branches"]
        return Dict("status"=>"resource_limit","reason"=>"Complete sign-branch minimization exceeds the declared branch budget.",
                    "required_branches"=>string(branch_count),"completed_branches"=>0)
    end
    branches=Any[]
    for signs in Iterators.product(((-1,0,1) for _ in active)...)
        ground=d.fractions(offset); weight=big(1); gaps=Any[]; conditions=Any[]
        for (k,(j,sign)) in enumerate(zip(active,signs))
            levels=sort!(collect(keys(marginals[k])))
            push!(conditions,Dict("parameter"=>d.names[j],"sign"=>sign))
            if sign==0
                weight*=dimension
            else
                sign<0 && reverse!(levels)
                ground+=d.variables[j]*d.fractions(first(levels))
                weight*=marginals[k][first(levels)]
                length(levels)>1 && push!(gaps,encode(d,d.variables[j]*d.fractions(levels[2]-levels[1])))
            end
        end
        denominator=dimension^(length(active)-1)
        iszero(rem(weight,denominator)) || error("Nonintegral ground-space dimension.")
        charge!(d,"branches")
        push!(branches,Dict("conditions"=>conditions,"ground_energy"=>encode(d,ground),
                            "ground_multiplicity"=>string(div(weight,denominator)),
                            "gap"=>isempty(gaps) ? Dict("status"=>"no_excited_level") : Dict("status"=>"positive","minimum_of"=>gaps)))
    end
    return Dict("status"=>"complete","method"=>"complete_affine_cartesian_multiplicities",
                "coverage"=>"all_sign_choices_intersected_with_input_domain","branches"=>branches,
                "common_shift"=>encode(d,d.fractions(offset)),
                "factorization_denominator"=>string(dimension^(length(active)-1)),
                "marginals"=>[Dict("parameter"=>d.names[j],"levels"=>[
                    Dict("slope"=>SymbolicScalars.rational_ast(slope),"multiplicity"=>string(marginals[k][slope]))
                    for slope in sort!(collect(keys(marginals[k])))]) for (k,j) in enumerate(active)])
end

function ordered_partitions(visit,labels)
    groups = Vector{Int}[]
    function insert(index)
        index>length(labels) && return visit(groups)
        label=labels[index]
        for group in groups
            push!(group,label)
            insert(index+1)
            pop!(group)
        end
        for position in 1:length(groups)+1
            insert!(groups,position,[label])
            insert(index+1)
            deleteat!(groups,position)
        end
    end
    insert(1)
end

function minimize_affine(d,histogram,dimension)
    energies=sort!(collect(keys(histogram));by=x->describe(d,x)["formula"])
    branches=Any[]
    considered=0
    infeasible=0
    result=Dict{String,Any}("status"=>"complete","method"=>"complete_affine_energy_orderings",
        "coverage"=>"complete_in_input_domain","branches"=>branches,"dimension"=>string(dimension))
    try
        # Check the domain before enumeration; unsupported forms do not become
        # absent ordering cells, and the previously established spectrum stays.
        foreach(x->affine_row(d,x),vcat(energies,d.restrictions))
        ordering_counts=BigInt[1]
        for n in 1:length(energies)
            total=big(0)
            for k in 1:n
                charge!(d,"products")
                total+=binomial(big(n),k)*ordering_counts[n-k+1]
            end
            push!(ordering_counts,total)
        end
        result["total_orderings"]=string(last(ordering_counts))
        last(ordering_counts)<=d.limits["branches"]-get(d.counts,"branches",0) ||
            throw(Nonresult("resource_limit","Complete affine ordering enumeration exceeds the declared branch budget."))
        ordered_partitions(collect(eachindex(energies))) do groups
            charge!(d,"branches")
            considered+=1
            equalities=[energies[j]-energies[first(group)] for group in groups for j in group[2:end]]
            positive=[energies[first(groups[j+1])]-energies[first(groups[j])] for j in 1:length(groups)-1]
            point=affine_witness(d,equalities,positive)
            if point===nothing
                infeasible+=1
            else
                values=map(d.fractions,point)
                at(x)=polynomial(d,numerator(x),values)/polynomial(d,denominator(x),values)
                witness=Dict(name=>encode(d,at(specialize(d,x))) for (name,x) in d.symbols)
                levels=[Dict("energy"=>encode(d,energies[first(group)]),
                    "coincident_energies"=>[encode(d,energies[j]) for j in group],
                    "multiplicity"=>string(sum(histogram[energies[j]] for j in group))) for group in groups]
                push!(branches,Dict("equal_conditions"=>[encode(d,x) for x in equalities],
                    "positive_conditions"=>[encode(d,x) for x in positive],
                    "nonzero_conditions"=>[encode(d,x) for x in d.restrictions],
                    "witness"=>witness,"levels"=>levels,
                    "ground_energy"=>first(levels)["energy"],"ground_multiplicity"=>first(levels)["multiplicity"],
                    "gap"=>isempty(positive) ? Dict("status"=>"no_excited_level") :
                        Dict("status"=>"positive","minimum_of"=>[encode(d,first(positive))])))
            end
            observe(d.observer,"affine_orderings";completed=considered,total=last(ordering_counts),feasible=length(branches),infeasible)
        end
    catch e
        e isa Nonresult || rethrow()
        result["status"]=e.status
        result["coverage"]="unresolved"
        result["reason"]=e.reason
    end
    result["considered_orderings"]=considered
    result["infeasible_orderings"]=infeasible
    result["complete_ordering_denominator"]=result["status"]=="complete" ? considered : nothing
    return result
end

function analyze(d,terms,n;ordering="cartesian")
    ordering in ("cartesian","affine") || throw(ArgumentError("ordering is cartesian or affine."))
    words=sort!(collect(keys(terms)))
    paulis=masks.(words)
    weights=[terms[word] for word in words]
    for weight in weights
        iszero(imagpart(d,weight)) || return Dict("status"=>"not_hermitian",
            "reason"=>"Hermiticity is not an identity on the supplied parameter domain.")
    end
    noncommuting=Any[]
    for i in eachindex(paulis), j in i+1:length(paulis)
        charge!(d,"products")
        if !commutes(paulis[i],paulis[j])
            push!(noncommuting,Dict("terms"=>[i-1,j-1],"coefficient_product"=>encode(d,weights[i]*weights[j])))
        end
    end
    if !isempty(noncommuting)
        return Dict("status"=>"noncommuting_terms","pairs"=>noncommuting,
                    "reason"=>"The nonzero canonical terms are not a commuting family; coefficient specializations may restore applicability.")
    end
    basis=CommutingBasis(n); generator_terms=Int[]
    representations=Any[]; dependencies=Any[]
    for (index,key) in enumerate(paulis)
        character=adjoin!(basis,key;on_product=()->charge!(d,"products"))
        character.dependent || push!(generator_terms,index-1)
        row=Dict("term"=>index-1,"generator_mask"=>string(character.combination),"sign"=>character.sign)
        push!(representations,row)
        character.dependent && push!(dependencies,row)
    end
    generators=basis.generators
    rank=length(generators)
    rank<=n || error("Commuting generator rank exceeds the qubit count.")
    total=big(1)<<rank; multiplicity=big(1)<<(n-rank); dimension=big(1)<<n
    result=Dict{String,Any}("qubits"=>n,"dimension"=>string(dimension),"rank"=>rank,
        "generators"=>[Dict("term"=>term,"pauli"=>mask_wire(key)) for (term,key) in zip(generator_terms,generators)],
        "terms"=>[Dict("word"=>collect(word),"pauli"=>mask_wire(key),"coefficient"=>encode(d,weight)) for (word,key,weight) in zip(words,paulis,weights)],
        "term_representations"=>representations,"dependency_basis"=>dependencies,
        "dependency_dimension"=>length(paulis)-rank,"total_characters"=>string(total),"completed_characters"=>0,
        "character_multiplicity"=>string(multiplicity),"characters"=>Any[],"spectrum"=>Any[],
        "basis_convention"=>"word 0=I,1=X,2=Y,3=Z; mask bit j denotes factor j; factor zero is the first tensor factor",
        "dependency_scope"=>"All signed term relations are generated by the displayed dependency basis over GF(2).",
        "multiplicity_argument"=>"Independent commuting Hermitian Pauli projectors have trace 2^(n-rank); every nonidentity Pauli has trace zero.")
    if total>d.limits["characters"]
        result["status"]="resource_limit"
        result["reason"]="Complete character enumeration exceeds the declared character budget."
        return result
    end
    d.counts["total_characters"]=Int(total)
    histogram=Dict{elem_type(d.fractions),BigInt}()
    for sector in 0:Int(total)-1
        energy=zero(d.fractions); eigenvalues=Int[]
        for (weight,row) in zip(weights,representations)
            eigenvalue=row["sign"]*(isodd(count_ones(parse(BigInt,row["generator_mask"])&sector)) ? -1 : 1)
            push!(eigenvalues,eigenvalue)
            energy+=weight*eigenvalue
            charge!(d,"products")
        end
        measure!(d,energy)
        charge!(d,"characters")
        push!(result["characters"],Dict("mask"=>string(sector),"term_eigenvalues"=>eigenvalues,"energy"=>encode(d,energy),"multiplicity"=>string(multiplicity)))
        histogram[energy]=get(histogram,energy,big(0))+multiplicity
        result["completed_characters"]=sector+1
        if (sector+1)%256==0 || sector+1==total
            observe(d.observer,"stabilizer_characters";completed=sector+1,total=Int(total))
        end
    end
    sum(values(histogram))==dimension || error("Pauli characters lost physical states.")
    result["spectrum"]=[Dict("energy"=>encode(d,energy),"formula"=>describe(d,energy)["formula"],"multiplicity"=>string(histogram[energy]))
                        for energy in sort!(collect(Base.keys(histogram));by=x->describe(d,x)["formula"])]
    result["status"]="complete_stabilizer_spectrum"
    result["minimization"]=ordering=="affine" ? minimize_affine(d,histogram,dimension) : minimize(d,histogram,dimension)
    result["nonclaims"]=["arbitrary lattice size","thermodynamic phase","global integrability","category realization"]
    return result
end

end
