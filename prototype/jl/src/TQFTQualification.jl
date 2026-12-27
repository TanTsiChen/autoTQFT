"""Topological qualification of a separately verified fixed NF/NFR.

No pentagon/hexagon replay, search for another braiding, or lattice realization.
Existing pivotal operators reduce spherical existence to exact linear algebra
over F2, not enumeration of 2^rank sign assignments. Positive unitarizability
uses a verified exact metric or the pointed-category theorem. A failed metric
trial leaves other metrics open.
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

function metric_block_keys(labels, unit, N, F)
    # Prefer small inverses. The verifier separately replays all blocks.
    keys4 = unique(k[1:4] for k in keys(F) if !(unit in k[1:3]))
    function order(key)
        a,b,c,d = key
        size = sum(get(N,(a,b,e),0)*get(N,(e,c,d),0) for e in labels)
        (size,key)
    end
    # Compute the fusion dimension once per block. The key itself breaks
    # ties so the order is independent of dictionary iteration.
    last.(sort!(order.(keys4)))
end

function association_block(labels, N, F, key)
    a,b,c,d = key
    n(x,y,z) = get(N,(x,y,z),0)
    left = [(e,i,j) for e in labels for i in 1:n(a,b,e) for j in 1:n(e,c,d)]
    right = [(f,k,l) for f in labels for k in 1:n(b,c,f) for l in 1:n(a,f,d)]
    M = matrix(Q, [F[(a,b,c,d,e,f)][(i,j,k,l)] for (e,i,j) in left, (f,k,l) in right])
    M, left, right
end

"""Intersect a linear space of vectorized metrics with G X = Y† G."""
function restrict_metrics(forms, X, Y=X)
    n = nrows(X)
    C = zero_matrix(Q,n^2,ncols(forms))
    for p in 1:ncols(forms), i in 1:n, j in 1:n
        C[(i-1)*n+j,p] = sum(forms[(i-1)*n+k,p]*X[k,j] -
            conj(Y[k,i])*forms[(k-1)*n+j,p] for k in 1:n)
    end
    iszero(C) ? forms : forms * Nemo.kernel(C;side=:right)
end

"""Recover the Gram matrix on each multiplicity space up to positive scale.

For an F subblock A=F[e,f] and B=F⁻¹[f,e], the metric equations give
H_e A=B† H_f. Thus AB is self-adjoint for H_e=G₁⊗G₂. Tracing out either
vertex gives an operator self-adjoint for the other Gram matrix. These
are linear constraints in the original bases, with no supplied gauge.
"""
function metric_shapes(labels,unit,N,F,R;progress=nothing,keys4=metric_block_keys(labels,unit,N,F))
    shapes = Dict(k=>identity_matrix(Q,n) for (k,n) in N if n > 0)
    # R_ab† G_ab R_ab = G_ba. Solve both input orders together using
    # the lexicographically first order as the common basis.
    swap(k) = (k[2],k[1],k[3])
    representative(k) = min(k,swap(k))
    spaces = Dict(k=>identity_matrix(Q,n^2) for (k,n) in N if n > 1 && k == representative(k))
    exchanges = Dict(k=>matrix(Q,[R[k][(i,j)] for i in 1:N[k], j in 1:N[k]]) for k in keys(spaces))
    pending(k) = haskey(spaces,representative(k))
    function constrain(k, X, Y=X)
        pending(k) || return true
        if k != representative(k)
            k = swap(k)
            T = exchanges[k]
            inverse = inv(T)
            X, Y = T*X*inverse, T*Y*inverse
        end
        V = restrict_metrics(spaces[k],X,Y)
        ncols(V) == 0 && return false
        if ncols(V) == 1
            iszero(V[1,1]) && return false
            m = N[k]
            G = matrix(Q,m,m,[V[i,1]/V[1,1] for i in 1:m^2])
            Verify._metric_positive_definite(G) || return false
            shapes[k] = G
            if k != swap(k)
                T = exchanges[k]
                other = Verify._metric_dagger(T)*G*T
                shapes[swap(k)] = inv(other[1,1])*other
            end
            delete!(spaces,k)
        else
            spaces[k] = V
        end
        true
    end
    function trace_constraints(pair, P)
        x,y = pair
        m,n = N[x],N[y]
        if pending(x)
            A = matrix(Q,[sum(P[(i-1)*n+k,(j-1)*n+k] for k in 1:n) for i in 1:m,j in 1:m])
            constrain(x,A) || return false
        end
        if pending(y)
            B = matrix(Q,[sum(P[(k-1)*n+i,(k-1)*n+j] for k in 1:m) for i in 1:n,j in 1:n])
            constrain(y,B) || return false
        end
        true
    end
    for k in sort!(collect(keys(spaces)))
        k[1] == k[2] || continue
        M = exchanges[k]
        constrain(k,M,inv(M)) || return nothing
    end
    tracker = Verify.start_progress(progress,"MULTIPLICITY_METRIC_SHAPES",()->length(keys4))
    function process(key)
        a,b,c,d = key
        L(e) = ((a,b,e),(e,c,d))
        D(f) = ((b,c,f),(a,f,d))
        needed(pair) = any(pending,pair) && all(k->get(N,k,0)>0,pair)
        any(e->needed(L(e)) || needed(D(e)),labels) || return true
        M, left, right = association_block(labels,N,F,key)
        B = inv(M)
        for e in unique(first.(left)), f in unique(first.(right))
            x,y = L(e),D(f)
            needed(x) || needed(y) || continue
            I = findall(v->first(v)==e,left)
            J = findall(v->first(v)==f,right)
            A, C = M[I,J], B[J,I]
            iszero(A) && continue
            needed(x) && !trace_constraints(x,A*C) && return false
            needed(y) && !trace_constraints(y,C*A) && return false
            # A single path on each side may carry the same multiplicity
            # space with scalar spectators. The determinant removes their
            # unknown ratio from A† G A = r G.
            if length(I) == length(J) == nrows(M)
                for k in x
                    pending(k) && k in y && N[k] == length(I) || continue
                    z = det(A)
                    r = (z*conj(z))^(1//N[k])
                    constrain(k,A,r*C) || return false
                end
            end
        end
        true
    end
    for key in keys4
        isempty(spaces) && break
        consistent = process(key)
        Verify.advance_progress!(tracker,key)
        consistent || break
    end
    Verify.finish_progress!(tracker)
    isempty(spaces) ? shapes : nothing
end

"""Propose a diagonal metric, or solve for the scales of known Gram shapes.

For a square F or R block M, M† L M = D is equivalent to
L M = (M⁻¹)† D. For diagonal metrics each nonzero entry fixes one ratio
L[i]/D[j]. Tree norms multiply the norms of their two trivalent vertices.
Eliminate the integer exponents, using positive algebraic roots throughout.
The independent full metric check decides whether the proposal can be used.
"""
function metric_candidate(labels, unit, N, F, R; shapes=nothing, progress=nothing,
                          keys4=metric_block_keys(labels,unit,N,F))
    channels = sort!([k for (k,m) in N if m > 0])
    scales(k) = shapes === nothing ? N[k] : 1
    vertices = [(a,b,c,i) for (a,b,c) in channels if unit != a && unit != b for i in 1:scales((a,b,c))]
    index = Dict(v=>i for (i,v) in enumerate(vertices))
    # Unit vertices have fixed norm one. All other variables are squared norms.
    vertex(a,b,c,i) = get(index, (a,b,c,shapes === nothing ? i : 1), 0)
    rows = Dict{Int,Tuple{Dict{Int,Rational{BigInt}},QQBarFieldElem}}()
    function add!(row, k, value)
        k == 0 && return
        row[k] = get(row,k,0) + value
        iszero(row[k]) && delete!(row,k)
    end
    function relation(left, right, ratio)
        isreal(ratio) && ratio > 0 || return false
        row = Dict{Int,Rational{BigInt}}()
        for k in left
            add!(row,k,1)
        end
        for k in right
            add!(row,k,-1)
        end
        while !isempty(row)
            pivot = minimum(keys(row))
            exponent = pop!(row,pivot)
            if !haskey(rows,pivot)
                rows[pivot] = (Dict(k=>v/exponent for (k,v) in row), ratio^inv(exponent))
                return true
            end
            previous, value = rows[pivot]
            for (k,v) in previous
                add!(row,k,-exponent*v)
            end
            ratio /= value^exponent
        end
        isone(ratio)
    end
    function block(M, left, right, L=nothing, D=nothing)
        dual = Verify._metric_dagger(inv(M))
        if L !== nothing
            M, dual = L*M, dual*D
        end
        for i in eachindex(left), j in eachindex(right)
            iszero(M[i,j]) == iszero(dual[i,j]) || return false
            iszero(M[i,j]) && continue
            relation(left[i],right[j],dual[i,j]/M[i,j]) || return false
        end
        true
    end
    for (a,b,c) in channels
        (a == unit || b == unit) && continue
        m = N[(a,b,c)]
        r = R[(a,b,c)]
        block(matrix(Q,[r[(i,j)] for i in 1:m,j in 1:m]),
              [(vertex(a,b,c,i),) for i in 1:m], [(vertex(b,a,c,j),) for j in 1:m],
              shapes === nothing ? nothing : shapes[(a,b,c)],
              shapes === nothing ? nothing : shapes[(b,a,c)]) || return nothing
    end
    function tree(path, keys_for)
        shapes === nothing && return nothing
        H = zero_matrix(Q,length(path),length(path))
        for (p,(e,i,j)) in enumerate(path), (q,(f,k,l)) in enumerate(path)
            e == f || continue
            x,y = keys_for(e)
            H[p,q] = shapes[x][i,k]*shapes[y][j,l]
        end
        H
    end
    # Rescaling G_ab^c by s_a s_b / s_c with s_unit = 1 preserves every
    # equation. These directions are independent. An additive assignment
    # t_c = t_a + t_b on fusion outcomes would take values n*t_a on a^n,
    # impossible for finitely many simple labels unless every t_a vanishes.
    max_rank = length(vertices) - (length(labels)-1)
    tracker = Verify.start_progress(progress,"METRIC_SCALE_EQUATIONS",()->length(keys4))
    for key in keys4
        length(rows) == max_rank && break
        a,b,c,d = key
        M, left, right = association_block(labels,N,F,key)
        consistent = block(M, [(vertex(a,b,e,i), vertex(e,c,d,j)) for (e,i,j) in left],
                 [(vertex(b,c,f,k), vertex(a,f,d,l)) for (f,k,l) in right],
                 tree(left,e->((a,b,e),(e,c,d))),tree(right,f->((b,c,f),(a,f,d))))
        Verify.advance_progress!(tracker,key)
        if !consistent
            Verify.finish_progress!(tracker)
            return nothing
        end
    end
    Verify.finish_progress!(tracker)
    # Fix free squared norms to one and solve for the pivots in reverse order.
    weights = [Q(1) for _ in vertices]
    for k in sort!(collect(keys(rows));rev=true)
        row, value = rows[k]
        weights[k] = value / prod((weights[j]^p for (j,p) in row); init=Q(1))
    end
    weight(a,b,c,i) = unit in (a,b) ? Q(1) : weights[vertex(a,b,c,i)]
    shapes === nothing || return Dict(k=>weight(k...,1)*shapes[k] for k in channels)
    Dict((a,b,c)=>diagonal_matrix([weight(a,b,c,i) for i in 1:N[(a,b,c)]]) for (a,b,c) in channels)
end

"""Check one proposed Gram form and independently settle existence when possible."""
function qualify_metric!(result,labels,unit,N,F,R,gram;progress=nothing)
    checks = result["checks"]
    function check_form(key,form; retain=false)
        outcome,reason = Verify.verify_compatible_unitary_witness_v2(
            labels,unit,N,F,form; RM=R,progress=progress)
        row = Dict{String,Any}("outcome"=>string(outcome),"reason"=>reason)
        if retain
            row["gram"] = Dict(join(k,"|")=>[[G[i,j] for j in 1:ncols(G)] for i in 1:nrows(G)]
                               for (k,G) in form)
        end
        checks[key] = row
        if outcome == :PROVED
            result["unitarizable"]["value"] === false &&
                error("positive metric contradicts the unitarity obstruction")
            if result["unitarizable"]["value"] === nothing
                result["unitarizable"] = decision(true,"complete positive metric and F/R isometries ($key)")
            end
        end
        outcome
    end
    gram === nothing || check_form("supplied_metric",gram)
    # The supplied form always gets its own verdict. Search only while
    # existence remains open, including after a rejected supplied form.
    result["unitarizable"]["value"] === nothing || return
    identity = Dict(k=>identity_matrix(Q,m) for (k,m) in N if m > 0)
    if gram == identity
        checks["identity_metric"] = checks["supplied_metric"]
        failed = checks["identity_metric"]["outcome"] == "DISPROVED"
    else
        failed = check_form("identity_metric",identity) == :DISPROVED
    end
    if failed && R !== nothing
        keys4 = metric_block_keys(labels,unit,N,F)
        for mode in ("diagonal","full")
            mode == "full" && !any(>(1),values(N)) && break
            proposal = Verify._observed_exact_operation(progress,uppercase(mode)*"_METRIC_PROPOSAL") do
                shapes = mode == "full" ? metric_shapes(labels,unit,N,F,R;progress=progress,keys4=keys4) : nothing
                mode == "full" && shapes === nothing && return nothing
                metric_candidate(labels,unit,N,F,R;shapes=shapes,progress=progress,keys4=keys4)
            end
            if proposal === nothing
                checks[mode*"_metric"] = Dict("outcome"=>"UNRESOLVED",
                    "reason"=>"No compatible $mode witness found in the supplied fusion bases.")
                continue
            end
            check_form(mode*"_metric",proposal;retain=true) == :PROVED && return
        end
    end
    if result["unitarizable"]["value"] === nothing
        result["unitarizable"] = decision(nothing,
            "No tested metric established unitarity. Other positive metrics remain undecided.")
    end
end

"""Intrinsic predictions on a closed, unpunctured torus in a spin realization."""
function fermionic_observables!(data; progress=nothing)
    # scientific-ref: Delmastro_Gaiotto_Gomis_spin_count@arxiv_2101_02218v3
    # Each orbit gives one NS-NS basis state. The other even spin structures
    # are related by modular transformations. In RR the total is unchanged,
    # but the split between even and odd fermion parity needs extra data.
    reduced = data["reduced"]
    r = length(reduced["representatives"])
    data["torus_ground_space"] = Dict(
        "genus"=>1, "spin_convention"=>"0=NS (antiperiodic), 1=R (periodic), ordered by the two cycles",
        "surface_assumptions"=>"Closed spatial torus with no quasiparticles in the topological limit. Parity refers to the spin TQFT.",
        "sectors"=>Dict(s=>Dict("dimensions"=>(s == "11" ?
            Dict("total"=>r) : Dict("even"=>r, "odd"=>0, "total"=>r))) for s in ("00","01","10","11")))
    # scientific-ref: Bonderson_Knapp_Patel_fermionic_tee@arxiv_1706_09420v2
    data["topological_entanglement_entropy"] = Verify.vacuum_disk_tee(
        reduced["total_quantum_dimension"]; sectors="one representative per local-fermion orbit")
    pop!(data,"chiral_central_charge_mod_half",nothing)
    charge = try
        Verify._observed_exact_operation(progress,"FERMION_CENTRAL_CHARGE") do
            S = matrix(Q,[reduced["normalized_S"][i][j] for i in 1:r,j in 1:r])
            Verify.fermionic_charge_mod_half(S,reduced["twist_squares"];progress=progress)
        end
    catch error
        # A failed optional algebraic observable does not undo the proved
        # orbit theory. Interrupts, process deadlines and unexpected errors
        # propagate to the caller; no unsuccessful charge is published.
        error isa Union{DomainError,DivideError,OverflowError} || rethrow()
        nothing
    end
    if charge === nothing
        reduced["checks"]["central_charge"] = Dict("outcome"=>"UNRESOLVED",
            "reason"=>"Exact congruence relations did not establish a central-charge residue.")
    else
        data["chiral_central_charge_mod_half"], reduced["checks"]["central_charge"] = charge
    end
    data
end

function qualify(labels, unit, N, F, R; metric_check=nothing, gram=nothing, progress=nothing)
    # A checked mathematical premise, not an editable property summary. The
    # public evidence reader owns its association with this exact NF/NFR.
    if metric_check !== nothing
        gram === nothing || error("choose one metric source")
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
    elseif gram !== nothing
        result["checks"]["supplied_metric"] = Dict("outcome"=>"UNRESOLVED",
            "reason"=>"Metric check not reached before the spherical and FP dimension checks stopped.")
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
        result["checks"]["pointed_unitarity"] = Dict("outcome"=>"PROVED",
            "fp_dimensions"=>[fp[a] for a in labels])
    end
    if metric_check === nothing
        qualify_metric!(result,labels,unit,N,F,R,gram;progress=progress)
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
                fermionic_observables!(data;progress=progress)
            end
        end
    end
    result
end
end
