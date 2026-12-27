"""Topological qualification of a separately verified fixed NF/NFR.

No pentagon/hexagon replay, search for another braiding, or lattice realization.
Existing pivotal operators reduce spherical existence to exact linear algebra
over F2, not enumeration of 2^rank sign assignments. Positive unitarizability
uses an exact metric or the pointed-category theorem; non-pseudounitarity is
a necessary-condition obstruction. Other metric existence remains unresolved.
"""
module TQFTQualification
using ..Verify, Nemo

const Q = Verify.QQBAR
decision(value, reason) = Dict{String,Any}("value"=>value, "reason"=>reason)

"""All order-two fermions in this unitary modular theory and the simple labels
with trivial monodromy. The ambient theory remains bosonic. Restricting its
coordinates and verifying a new parent is a separate operation."""
function fermion_centralizers(labels, unit, N, R, modular)
    # scientific-ref: Bruillard_et_al_super_modular@arxiv_1603_09294v3
    d, theta, S = modular["quantum_dimensions"], modular["twists"], modular["normalized_S"]
    vacuum = findfirst(==(unit), labels)
    choices = Dict{String,Any}[]
    for (i,f) in enumerate(labels)
        f != unit && d[i] == 1 && theta[i] == -1 && get(N,(f,f,unit),0) == 1 || continue
        R[(f,f,unit)][(1,1)] == -1 || continue
        # An invertible f has one fusion channel with each simple a.
        # Its monodromy is trivial exactly when S[f,a] equals S[unit,a].
        selected = [a for (j,a) in enumerate(labels) if S[i][j] == S[vacuum][j]]
        push!(choices, Dict("fermion"=>f, "simple_labels"=>selected))
    end
    choices
end

function spherical_structure(labels, unit, N, F; progress=nothing)
    system = Verify.pivotal_character_system_v2(labels, unit, N, F; progress=progress)
    system[1] == :PROVED || return system
    equations = system[3]["equations"]
    constants = [row.constant for row in equations]
    # scientific-ref: Bartlett_pivotal_indicator_and_operator_formula@arxiv_1502_02882v2
    # In the checked positive paired-dimension convention spherical pivotal
    # coordinates are exactly signs. Every Laurent row therefore becomes one
    # F2 equation; an inconsistent row/rank is an exhaustive obstruction.
    all(c == 1 || c == -1 for c in constants) || return (
        :DISPROVED, "a pivotal character row admits no sign assignment")
    gamma = Dict(a=>Q(1) for a in labels)
    if !all(isone, constants)
        K = GF(2)
        B = matrix(K,length(equations),length(labels),
            [K(get(row.row,a,0)) for row in equations for a in labels])
        b = matrix(K,length(constants),1,[K(c == -1) for c in constants])
        possible,x = can_solve_with_solution(B,b;side=:right)
        if !possible
            rank(hcat(B,b)) > rank(B) || return (:UNRESOLVED, "spherical obstruction failed exact rank replay")
            return (:DISPROVED, "complete spherical sign equations are inconsistent")
        end
        B*x == b || return (:UNRESOLVED, "spherical sign solution failed exact replay")
        gamma = Dict(a=>Q(iszero(x[i,1]) ? 1 : -1) for (i,a) in enumerate(labels))
    end
    # All-plus is the preferred witness when possible; do not construct a
    # dense matrix or compute the dimension of an unrequested solution space.
    all(prod((gamma[a]^e for (a,e) in row.row); init=Q(1)) == row.constant for row in equations) ||
        return (:UNRESOLVED, "spherical coordinates failed the original Laurent equations")
    d = Dict(a=>gamma[a]*system[3]["fusion_dimensions"][a] for a in labels)
    (:PROVED, "complete spherical existence decision by pivotal operators and exact F2 equations",
        Dict("quantum_dimensions"=>d, "pivotal_coordinates"=>gamma,
             "sign_variables"=>length(labels), "sign_equations"=>length(equations)))
end

function qualify(labels, unit, N, F, R; metric_check=nothing, progress=nothing)
    # A checked mathematical premise, not an editable property summary. The
    # public evidence reader owns its association with this exact NF/NFR.
    if metric_check !== nothing
        get(metric_check,"outcome",nothing) == "PROVED" &&
            get(get(metric_check,"data",Dict()),"compatible_unitarity",false) === true ||
            error("reuse requires a proved compatible-metric predicate")
    end
    spherical = spherical_structure(labels,unit,N,F; progress=progress)
    metric_check !== nothing && spherical[1] == :DISPROVED &&
        error("spherical obstruction contradicts the checked positive metric")
    result = Dict{String,Any}(
        "scope"=>R === nothing ? "fixed_NF" : "fixed_NF_and_given_braiding",
        "unitarizable"=>metric_check === nothing ? decision(nothing,"not_decided") :
            decision(true,"reused complete positive-metric predicate on the fixed presentation"),
        "spherical"=>decision(spherical[1] == :PROVED ? true : spherical[1] == :DISPROVED ? false : nothing, spherical[2]),
        "interpretations"=>Dict{String,Any}(),
        "checks"=>Dict{String,Any}("coherence_reverified"=>false),
        "limitations"=>[
            "A decision about the given braiding is not a decision about all braidings on its NF.",
            "State-sum bulk labels belong to the Drinfeld center, not to the input category.",
            "Non-unitary mathematical TQFT is not a Hermitian lattice-realization claim.",
            "No selected spin extension, absolute central charge, microscopic model or phase realization is certified."])
    branches = result["interpretations"]
    # scientific-ref: TV_center_TQFT@arxiv_1006_3501v5
    branches["state_sum"] = Dict{String,Any}("status"=>spherical[1] in (:PROVED,:DISPROVED) ? string(spherical[1]) : "UNRESOLVED",
        "subject"=>"Drinfeld_center_of_input", "reason"=>spherical[2], "data"=>nothing)
    for key in ("bosonic_modular", "fermionic_anyon")
        branches[key] = Dict{String,Any}("status"=>"UNRESOLVED", "subject"=>"given_braiding", "reason"=>R === nothing ?
            "No braiding-existence decision was made on this NF." : "Ribbon qualification has not completed.", "data"=>nothing)
    end
    if metric_check !== nothing
        result["checks"]["metric"] = metric_check
        result["checks"]["metric_reused"] = true
    end
    spherical[1] == :PROVED || return result
    d = spherical[3]["quantum_dimensions"]
    fp = Verify.perron_dims(labels, unit, N; progress=progress)
    fp === nothing && return result
    global_dimension = sum(d[a]^2 for a in labels)
    pseudo = global_dimension == sum(fp[a]^2 for a in labels)
    result["checks"]["spherical"] = spherical[3]
    result["checks"]["pseudo_unitary"] = pseudo
    if metric_check !== nothing
        pseudo || error("non-pseudounitarity contradicts the checked positive metric")
    elseif !pseudo
        # scientific-ref: ENO_pseudo_unitary_canonical_pivotal@arxiv_math_0203060v11
        result["unitarizable"] = decision(false,"categorical global dimension differs from FP dimension")
    elseif all(fp[a] == 1 for a in labels)
        # scientific-ref: GHR_pointed_unitarizability@arxiv_1105_5048v1
        # A pointed complex fusion category is Vec_G^omega. Finite-group
        # C*-valued cohomology admits U(1) representatives; this is intrinsic,
        # not an identity-metric test in a possibly nonorthonormal gauge.
        result["unitarizable"] = decision(true,"pointed complex fusion category admits a unitary structure")
    else
        gram = Dict(k=>identity_matrix(Q,m) for (k,m) in N if m > 0)
        metric = Verify.verify_compatible_unitary_witness_v2(labels,unit,N,F,gram; RM=R,progress=progress)
        result["checks"]["identity_metric"] = Dict("outcome"=>string(metric[1]),"reason"=>metric[2])
        result["unitarizable"] = decision(metric[1] == :PROVED ? true : nothing,
            metric[1] == :PROVED ? "complete positive metric and F/R isometries" : "identity metric did not decide existence of another positive metric")
    end
    branches["state_sum"]["data"] = Dict(
        "input_labels"=>labels, "input_quantum_dimensions"=>[d[a] for a in labels],
        "input_global_dimension"=>global_dimension,
        "bulk_total_quantum_dimension"=>global_dimension,
        "bulk_S_T"=>nothing)
    branches["state_sum"]["unitary"] = result["unitarizable"]["value"]
    if result["unitarizable"]["value"] === true
        branches["state_sum"]["data"]["topological_entanglement_entropy"] =
            Verify.vacuum_disk_tee(global_dimension;
                sectors="simple objects of the Drinfeld center, not the input fusion category")
    end
    R === nothing && return result
    # The spherical trace of self-braiding gives a candidate twist. Existing
    # full balancing/Drinfeld predicates independently validate its meaning.
    theta = Dict(a=>sum((d[c]*sum((a == unit ? Q(1) : R[(a,a,c)][(i,i)] for i in 1:m);init=Q(0))
        for ((x,y,c),m) in N if x == a && y == a && m > 0);init=Q(0))/d[a] for a in labels)
    ribbon = Verify.verify_balanced_pivotal_lineage_v2(labels,unit,N,F,R,theta;progress=progress)
    if ribbon[1] != :PROVED || ribbon[3]["ribbon"] !== true || ribbon[3]["induced_pivotal_quantum_dimensions"] != d
        for key in ("bosonic_modular", "fermionic_anyon")
            branches[key]["reason"] = "Derived ribbon coordinates did not complete exact lineage replay; no nonexistence conclusion."
        end
        return result
    end
    center = [a for a in labels if all(theta[c] == theta[a]*theta[b] for ((x,b,c),m) in N if x == a && m > 0)]
    result["checks"]["transparent_simple_objects"] = center
    result["checks"]["ribbon"] = Dict("outcome"=>"PROVED", "twists"=>theta)
    if center == [unit]
        child = Dict("quantum_dimensions"=>d)
        modular = Verify.derive_modular_data_v2(labels,unit,N,theta,child;transparent=center,progress=progress,
            require_unitary=result["unitarizable"]["value"] === true)
        if modular[1] == :PROVED && result["unitarizable"]["value"] === true
            modular[3]["fermion_centralizers"] = fermion_centralizers(labels,unit,N,R,modular[3])
        end
        branches["bosonic_modular"] = Dict("status"=>string(modular[1]), "subject"=>"given_braiding",
            "reason"=>modular[2], "unitary"=>result["unitarizable"]["value"], "data"=>length(modular)>2 ? modular[3] : nothing)
    else
        branches["bosonic_modular"]["status"] = "DISPROVED"
        branches["bosonic_modular"]["reason"] = "The given braiding has nontrivial transparent objects."
    end
    fermion = nothing
    # scientific-ref: Bruillard_et_al_super_modular@arxiv_1603_09294v3
    svec = false
    if length(center) == 2 && unit in center
        f = only([a for a in center if a != unit])
        svec = get(N,(f,f,unit),0) == 1 && sum(m for ((a,b,c),m) in N if a == f && b == f) == 1 &&
                R[(f,f,unit)][(1,1)] == -1
        if svec && theta[f] == -1 && d[f] == 1
            fermion = f
        end
    end
    # A negative on the selected ribbon structure is not a negative on all
    # spherical structures. Only a center other than sVec is an obstruction
    # independent of that choice; do not silently exhaust the alternatives.
    branches["fermionic_anyon"] = Dict("status"=>fermion !== nothing ? "PROVED" : svec ? "UNRESOLVED" : "DISPROVED",
        "subject"=>"given_braiding", "unitary"=>result["unitarizable"]["value"],
        "reason"=>fermion !== nothing ? "Exact ribbon theory with center sVec and local fermion." : svec ?
            "The selected ribbon structure is not fermion-compatible; other spherical structures were not excluded." :
            "The given braiding does not have center sVec.",
        "data"=>fermion === nothing ? nothing : Dict("labels"=>labels, "local_fermion"=>fermion,
            "quantum_dimensions"=>[d[a] for a in labels], "twists"=>[theta[a] for a in labels],
            "transparent_simple_objects"=>center, "spin_TQFT"=>"not_selected"))
    if fermion !== nothing
        total,S = Verify.ribbon_S_matrix(labels,unit,N,theta,d)
        data = branches["fermionic_anyon"]["data"]
        merge!(data,Dict(
            "unit"=>unit, "total_quantum_dimension"=>total,
            "normalized_premodular_S"=>[[S[i,j] for j in eachindex(labels)] for i in eachindex(labels)],
            "fermion_action"=>[only([c for c in labels if get(N,(fermion,a,c),0) == 1]) for a in labels]))
        orbits = Verify.derive_fermion_orbit_data_v2(labels,unit,N,theta,d,fermion,total,S;
            require_unitary=result["unitarizable"]["value"] === true,progress=progress)
        result["checks"]["fermion_orbits"] = Dict("outcome"=>string(orbits[1]),"reason"=>orbits[2])
        if orbits[1] == :PROVED
            merge!(data,orbits[3])
            if result["unitarizable"]["value"] === true
                # scientific-ref: Bruillard_et_al_super_modular@arxiv_1603_09294v3
                # scientific-ref: Kitaev_Preskill_vacuum_disk_entropy@arxiv_hep_th_0510092v2
                # Physical anyon sectors identify the local fermion. Thus the
                # vacuum-disk dimension is D_parent/sqrt(2), not D_parent.
                # This does not select a spin extension or a parity projection.
                data["topological_entanglement_entropy"] = Verify.vacuum_disk_tee(
                    data["reduced"]["total_quantum_dimension"];
                    sectors="local fermion identified with the vacuum; one representative per free fermion orbit")
            end
        end
    end
    result
end
end
