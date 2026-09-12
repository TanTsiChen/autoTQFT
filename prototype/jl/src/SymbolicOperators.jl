module SymbolicOperators

using Nemo
using ..SymbolicScalars
import ..SymbolicScalars: polynomial
include("SymbolicPaulis.jl")

export Algebra, expression, render, evaluate, matrix_expression

mutable struct Algebra
    domain::Domain
    spaces::Dict
    sites::Vector
    definitions::Dict
    identity::Tuple
    bases::Dict
    products::Dict
    locals::Dict
    unknown_name::Union{Nothing,String}
    unknown_value
end

zero_op(a) = Dict{Tuple,elem_type(a.domain.fractions)}()
function identity_matrix(d,n)
    result = fill(zero(d.fractions),n,n)
    for j in 1:n
        result[j,j] = one(d.fractions)
    end
    return result
end
dagger(d,m) = permutedims(map(x->conjugate(d,x),m))
trace_matrix(m) = sum(m[j,j] for j in axes(m,1))
function matrix_expression(d,rows)
    rows isa AbstractVector && !isempty(rows) && all(r->r isa AbstractVector,rows) ||
        throw(ArgumentError("A finite matrix supplies nonempty rows."))
    width = length(first(rows))
    width > 0 && all(r->length(r)==width, rows) || throw(ArgumentError("Ragged matrix."))
    return [scalar(d,rows[i][j]) for i in eachindex(rows), j in 1:width]
end

function Algebra(problem,d::Domain)
    Set(keys(problem)) <= Set(["spaces","sites","operators","relations","unknown"]) ||
        throw(ArgumentError("Unknown finite-operator problem field."))
    spaces = Dict()
    for (name,space) in problem["spaces"]
        Set(keys(space)) <= Set(["operators","parity"]) || throw(ArgumentError("Unknown local-space field."))
        contains_symbol(space["operators"]) && throw(ArgumentError("Local matrices cannot depend on study parameters."))
        matrices = Dict(key=>matrix_expression(d,rows) for (key,rows) in space["operators"])
        isempty(matrices) && throw(ArgumentError("Local space needs named matrices."))
        n = size(first(values(matrices)),1)
        1 <= n <= 8 || throw(Nonresult("unsupported","Local dimension is outside the qualified 1..8 domain."))
        all(m->size(m)==(n,n) && all(x->constant(d,x),m), values(matrices)) ||
            throw(ArgumentError("Local matrices are fixed exact square matrices."))
        parity = get(space,"parity",fill(1,n))
        length(parity)==n && all(p->p isa Integer && !(p isa Bool) && p in (-1,1),parity) ||
            throw(ArgumentError("Parity gives one +/-1 per ordered basis state."))
        P = fill(zero(d.fractions),n,n)
        for j in 1:n
            P[j,j] = d.fractions(parity[j])
        end
        spaces[name] = (n,matrices,P)
    end
    labels = problem["sites"]
    labels isa AbstractVector && !isempty(labels) && all(s->haskey(spaces,s),labels) ||
        throw(ArgumentError("Ordered sites must refer to declared finite spaces."))
    return Algebra(d,spaces,[spaces[s] for s in labels],get(problem,"operators",Dict()),
                   Tuple(fill(0,length(labels))),Dict(),Dict(),Dict(),nothing,nothing)
end

function local_basis(a,n)
    get!(a.bases,n) do
        d,F = a.domain,a.domain.fractions
        values = [identity_matrix(d,n)]
        for j in 1:n, k in j+1:n
            symmetric,antisymmetric = fill(zero(F),n,n),fill(zero(F),n,n)
            symmetric[j,k] = symmetric[k,j] = one(F)
            antisymmetric[j,k],antisymmetric[k,j] = -F(d.zeta^2),F(d.zeta^2)
            push!(values,symmetric,antisymmetric)
        end
        for k in 1:n-1
            m = fill(zero(F),n,n)
            for j in 1:k
                m[j,j] = one(F)
            end
            m[k+1,k+1] = -F(k)
            push!(values,m)
        end
        values
    end
end
function decompose(a,m)
    result = Dict{Int,elem_type(a.domain.fractions)}()
    for (j,b) in enumerate(local_basis(a,size(m,1)))
        c = trace_matrix(b*m)/trace_matrix(b*b)
        iszero(c) || (result[j-1]=c)
    end
    return result
end
function clean!(a,out)
    filter!(p->!iszero(last(p)),out)
    a.domain.counts["peak_canonical_terms"]=max(get(a.domain.counts,"peak_canonical_terms",0),length(out))
    length(out) <= a.domain.limits["terms"] || throw(Nonresult("resource_limit","Canonical term budget exhausted."))
    for value in values(out)
        measure!(a.domain,value)
    end
    return out
end
function add(a,operators)
    out = zero_op(a)
    for terms in operators, (word,value) in terms
        out[word] = get(out,word,zero(a.domain.fractions))+value
    end
    return clean!(a,out)
end
scale(a,c,terms) = clean!(a,Dict{Tuple,elem_type(a.domain.fractions)}(word=>c*v for (word,v) in terms))
function multiply(a,left,right)
    out = zero_op(a)
    for (w,x) in left, (v,y) in right
        choices = [get!(a.products,(a.sites[j][1],w[j],v[j])) do
            basis = local_basis(a,a.sites[j][1])
            collect(decompose(a,basis[w[j]+1]*basis[v[j]+1]))
        end for j in eachindex(a.sites)]
        charge!(a.domain,"products",prod(length,choices))
        for members in Iterators.product(choices...)
            word = Tuple(first(p) for p in members)
            value = x*y*prod(last(p) for p in members)
            out[word] = get(out,word,zero(a.domain.fractions))+value
        end
        clean!(a,out)
    end
    return out
end
function embed(a,factor,name)
    factor isa Integer && !(factor isa Bool) && 0 <= factor < length(a.sites) ||
        throw(ArgumentError("Invalid zero-based factor index."))
    get!(a.locals,(factor,name)) do
        n,matrices,P = a.sites[factor+1]
        haskey(matrices,name) || throw(ArgumentError("Unknown local operator."))
        m = matrices[name]
        components = ((m+P*m*P) ./ Ref(a.domain.fractions(2)),(m-P*m*P) ./ Ref(a.domain.fractions(2)))
        result = zero_op(a)
        for (kind,component) in enumerate(components)
            terms = Dict(a.identity=>one(a.domain.fractions))
            for j in 0:factor
                j != factor && kind == 1 && continue
                block = j == factor ? component : a.sites[j+1][3]
                lifted = zero_op(a)
                for (k,c) in decompose(a,block)
                    word = collect(a.identity); word[j+1] = k
                    lifted[Tuple(word)] = c
                end
                terms = multiply(a,terms,lifted)
            end
            result = add(a,(result,terms))
        end
        result
    end
end

function expression(a,node,stack=String[])
    if node isa Integer && !(node isa Bool) && node in (0,1)
        return node == 0 ? zero_op(a) : Dict(a.identity=>one(a.domain.fractions))
    elseif node isa String
        node == a.unknown_name && return a.unknown_value
        haskey(a.definitions,node) && !(node in stack) || throw(ArgumentError("Unknown or cyclic operator reference."))
        return expression(a,a.definitions[node],vcat(stack,[node]))
    end
    node isa AbstractDict && length(node)==1 || throw(ArgumentError("An operator needs one structured operation."))
    op,value = only(node)
    if op == "local"
        value isa AbstractVector && length(value)==2 || throw(ArgumentError("local uses [factor,name]."))
        return embed(a,value...)
    elseif op == "adjoint"
        return Dict(word=>conjugate(a.domain,c) for (word,c) in expression(a,value,stack))
    elseif op == "scale"
        value isa AbstractVector && length(value)==2 || throw(ArgumentError("scale uses [scalar,operator]."))
        return scale(a,scalar(a.domain,value[1]),expression(a,value[2],stack))
    elseif op in ("sum","product","commutator","anticommutator")
        value isa AbstractVector || throw(ArgumentError("Operator operands must be a list."))
        if op == "sum"
            return add(a,(expression(a,x,stack) for x in value))
        elseif op == "product"
            out = expression(a,1)
            for x in value
                out = multiply(a,out,expression(a,x,stack))
            end
            return out
        end
        length(value)==2 || throw(ArgumentError("A bracket needs two operands."))
        left,right = [expression(a,x,stack) for x in value]
        return add(a,(multiply(a,left,right),scale(a,op=="commutator" ? -1 : 1,multiply(a,right,left))))
    end
    throw(Nonresult("unsupported","Unsupported finite-operator operation: $op"))
end

function residuals(a,relations)
    relations isa AbstractVector && !isempty(relations) || throw(ArgumentError("Supply nonempty relations."))
    out = []
    for relation in relations
        Set(keys(relation)) == Set(["left","right"]) || throw(ArgumentError("Relations have left and right expressions."))
        push!(out,add(a,(expression(a,relation["left"]),scale(a,-1,expression(a,relation["right"])))))
    end
    return out
end
render(a,terms) = [Dict("basis_ids"=>collect(word),"coefficient"=>describe(a.domain,value))
                   for (word,value) in sort!(collect(terms);by=first)]
matrix_wire(d,m) = [[encode(d,m[i,j]) for j in axes(m,2)] for i in axes(m,1)]
function metadata(a)
    d = a.domain
    return Dict("site_dimensions"=>[s[1] for s in a.sites],
                "local_basis_matrices"=>Dict(string(n)=>[matrix_wire(d,b) for b in local_basis(a,n)]
                                             for n in sort!(unique([s[1] for s in a.sites]))),
                "scope"=>"complete supplied finite tensor representation and declared relations",
                "quantifier"=>"identity throughout the stated parameter domain",
                "nonclaims"=>["integrability","all-operator completeness","thermodynamic phase"])
end

function echelon(d,rows,ncolumns)
    m = [i<=length(rows) ? rows[i][j] : zero(d.fractions) for i in 1:length(rows), j in 1:ncolumns]
    pivots = Int[]
    k = 1
    observe(d.observer,"linear_elimination_start"; rows=size(m,1),columns=ncolumns)
    for j in 1:ncolumns
        k>size(m,1) && break
        chosen = findfirst(i->!iszero(m[i,j]),k:size(m,1))
        chosen === nothing && continue
        row = k+chosen-1
        m[k,:],m[row,:] = copy(m[row,:]),copy(m[k,:])
        pivot = restrict!(d,m[k,j])
        m[k,:] = m[k,:] ./ Ref(pivot)
        for i in axes(m,1)
            i==k && continue
            iszero(m[i,j]) || (m[i,:] = m[i,:]-Ref(m[i,j]).*m[k,:])
        end
        push!(pivots,j); k+=1
        for value in m
            measure!(d,value)
        end
        observe(d.observer,"linear_pivot"; completed=length(pivots),total=ncolumns)
    end
    observe(d.observer,"linear_elimination_return"; rank=length(pivots),rows=size(m,1),columns=ncolumns)
    return m,pivots
end

function solve(a,problem)
    d = a.domain
    u = problem["unknown"]
    Set(keys(u)) == Set(["name","basis","coefficient_domain"]) || throw(ArgumentError("Unknown needs name, basis and coefficient_domain."))
    u["name"] isa String && !haskey(a.definitions,u["name"]) || throw(ArgumentError("Unknown name must be distinct."))
    u["coefficient_domain"] in ("real","complex") || throw(ArgumentError("Unknown domain is real or complex."))
    basis = [expression(a,b) for b in u["basis"]]
    isempty(basis) && throw(ArgumentError("Supply a nonempty finite span."))
    directions = u["coefficient_domain"] == "real" ? basis : vcat(basis,[scale(a,d.fractions(d.zeta^2),b) for b in basis])
    indices = findall(n->startswith(n,"@q"),d.names)
    variables = d.variables[indices]
    a.unknown_name = u["name"]
    a.unknown_value = add(a,(scale(a,c,b) for (c,b) in zip(variables,directions)))
    constraints = residuals(a,problem["relations"])
    initial_conditions = copy(d.restrictions)
    n = length(variables)
    values = copy(d.variables); values[indices] .= zero(d.fractions)
    evaluate_at(x,v) = polynomial(d,numerator(x),v)/polynomial(d,denominator(x),v)
    rows = []
    for terms in constraints, (_,raw) in sort!(collect(terms);by=first), x in (realpart(d,raw),imagpart(d,raw))
        any(j->degree(denominator(x),j)>0,indices) && throw(Nonresult("unsupported","Unknown-dependent divisions are not affine constraints."))
        base = evaluate_at(x,values)
        row = []
        for j in indices
            point = copy(values); point[j] = one(d.fractions)
            push!(row,evaluate_at(x,point)-base)
        end
        x == base+sum(c*v for (c,v) in zip(row,variables);init=zero(d.fractions)) ||
            throw(Nonresult("unsupported","Nonlinear unknowns are outside the finite-span solver."))
        push!(rows,vcat(row,[-base]))
    end
    charge!(d,"rows",length(rows))
    m,pivots = echelon(d,rows,n+1)
    out = Dict{String,Any}("coefficient_count"=>length(basis),"real_coordinate_count"=>n,
                          "unknown_coefficient_domain"=>u["coefficient_domain"],"solution_parameter_field"=>"real")
    if n+1 in pivots
        return merge(out,Dict("status"=>"no_solution_in_declared_span")),initial_conditions
    end
    particular = fill(zero(d.fractions),n)
    for (i,j) in enumerate(pivots)
        particular[j] = m[i,n+1]
    end
    free = setdiff(1:n,pivots)
    kernel = []
    for j in free
        v = fill(zero(d.fractions),n); v[j] = one(d.fractions)
        for (i,k) in enumerate(pivots)
            v[k] = -m[i,j]
        end
        push!(kernel,v)
    end
    as_operator(v) = add(a,(scale(a,c,b) for (c,b) in zip(v,directions)))
    origin,ops = as_operator(particular),[as_operator(v) for v in kernel]
    words = sort!(unique([w for op in ops for w in keys(op)]))
    physical_rows = [[part(d,get(op,w,zero(d.fractions))) for op in ops]
                     for w in words for part in (realpart,imagpart)]
    _,independent = echelon(d,physical_rows,length(kernel))
    for op in vcat([origin],[add(a,(origin,op)) for op in ops])
        a.unknown_value = op
        all(isempty,residuals(a,problem["relations"])) || error("Solution replay against original constraints failed.")
    end
    coefficients(v) = u["coefficient_domain"]=="real" ? v :
        [v[j]+d.fractions(d.zeta^2)*v[j+length(basis)] for j in eachindex(basis)]
    merge!(out,Dict("status"=>"solution_space","coefficient_nullity"=>length(kernel),
                   "operator_freedom_dimension"=>length(independent),"complete_in_declared_span"=>true,
                   "particular_coefficients"=>[encode(d,x) for x in coefficients(particular)],
                   "particular_operator"=>render(a,origin),
                   "coefficient_directions"=>[[encode(d,x) for x in coefficients(v)] for v in kernel],
                   "operator_directions"=>[render(a,ops[j]) for j in independent],
                   "replayed_coefficient_directions"=>length(kernel)))
    return out,initial_conditions
end

function single(problem,spec,operation; limits=Dict(),observer=nothing,counts=Dict{String,Int}())
    unknowns = operation=="solve" ? length(problem["unknown"]["basis"])*(problem["unknown"]["coefficient_domain"]=="complex" ? 2 : 1) : 0
    d = Domain(spec; unknowns,limits,observer,counts)
    a = Algebra(problem,d)
    if operation=="check"
        haskey(problem,"unknown") && throw(ArgumentError("A check has no unknown operator."))
        rr = residuals(a,problem["relations"])
        out = Dict("status"=>all(isempty,rr) ? "relations_hold" : "not_an_identity",
                   "relations"=>[Dict("holds"=>isempty(r),"residual"=>render(a,r),
                                      "vanishes_when"=>[encode(d,c) for (_,c) in sort!(collect(r);by=first)]) for r in rr])
        initial = copy(d.restrictions)
    elseif operation=="solve"
        out,initial = solve(a,problem)
    else
        throw(Nonresult("unsupported","Unknown finite algebra operation."))
    end
    merge!(out,metadata(a),Dict("nonzero_conditions"=>[encode(d,x) for x in d.restrictions],
                               "input_nonzero_conditions"=>[encode(d,x) for x in initial],
                               "budgets"=>d.limits,"counts"=>copy(d.counts)))
    return out,d
end

function exceptional_points(d,name)
    index = findfirst(==(name),d.names)
    R,t = polynomial_ring(QQ,"t")
    points,unresolved = [],[]
    for restriction in d.restrictions
        p = numerator(restriction)
        q = zero(R)
        supported = true
        for (c,powers) in zip(coefficients(p),exponent_vectors(p))
            if !is_rational(c) || any(j->j!=index && powers[j]!=0,eachindex(powers))
                supported=false; break
            end
            q += QQ(c)*t^powers[index]
        end
        if !supported
            push!(unresolved,encode(d,restriction)); continue
        end
        observe(d.observer,"branch_factor_start"; degree=degree(q))
        for (f,_) in factor(q)
            if degree(f)==1
                point = -coeff(f,0)/coeff(f,1)
                point in points || push!(points,point)
            else
                push!(unresolved,encode(d,restriction))
            end
        end
        observe(d.observer,"branch_factor_return"; points=length(points))
    end
    return sort!(points),unresolved
end

function transformation(raw,d)
    Set(keys(raw)) == Set(["kind","source_hamiltonian","target_hamiltonian","map"]) ||
        throw(ArgumentError("Transformation supplies kind, source/target Hamiltonians and a map."))
    raw["kind"] in ("unitary","isometry") ||
        throw(Nonresult("unsupported","Only explicit finite unitary and isometric transformations are checked."))
    H,V,T = [matrix_expression(d,raw[k]) for k in ("source_hamiltonian","map","target_hamiltonian")]
    n,m = size(V)
    size(H)==(n,n) && size(T)==(m,m) || throw(ArgumentError("Transformation basis dimensions disagree."))
    charge!(d,"rows",n*m+n*n+m*m)
    charge!(d,"products",n*m*n+m*n*m+n*m*m)
    results=Dict{String,Any}()
    function checked(name,residual)
        results[name]=Dict("holds"=>all(iszero,residual),"residual"=>matrix_wire(d,residual))
    end
    checked("isometry",dagger(d,V)*V-identity_matrix(d,m))
    checked("compression",dagger(d,V)*H*V-T)
    checked("invariance",H*V-V*T)
    if raw["kind"]=="unitary"
        n==m || throw(ArgumentError("A unitary map requires equal finite dimensions."))
        checked("coisometry",V*dagger(d,V)-identity_matrix(d,n))
    end
    results["status"]="transformation_checked"
    results["nonzero_conditions"]=[encode(d,x) for x in d.restrictions]
    results["source_dimension"],results["target_dimension"]=n,m
    results["nonclaims"]=["completeness of a proper subspace spectrum","infinite-dimensional equivalence"]
    results["counts"]=copy(d.counts)
    return results
end

function full_matrix(a,node)
    d=a.domain
    dimension=prod(s[1] for s in a.sites)
    charge!(d,"rows",dimension^2)
    out=fill(zero(d.fractions),dimension,dimension)
    for (word,c) in expression(a,node)
        factors=[local_basis(a,a.sites[j][1])[word[j]+1] for j in eachindex(word)]
        out += Ref(c).*reduce(kron,factors)
    end
    return out
end

function evaluate(request; observer=nothing)
    started = time_ns()
    observe(observer,"algebra_start"; operation=get(request,"operation",nothing))
    d = nothing
    counts=Dict{String,Int}()
    try
        Set(keys(request)) <= Set(["operation","domain","problem","budgets","branches","transformation"]) || throw(ArgumentError("Unknown request field."))
        spec = request["domain"]
        limits,operation = get(request,"budgets",Dict()),request["operation"]
        if operation=="stabilizers"
            d=Domain(spec;limits,observer,counts)
            a=Algebra(request["problem"],d)
            all(site->site[1]==2,a.sites) || throw(Nonresult("unsupported","Stabilizer analysis requires a complete finite qubit product space."))
            out=SymbolicPaulis.analyze(d,expression(a,"H"),length(a.sites))
            out["domain"]=spec
            out["nonzero_conditions"]=[encode(d,x) for x in d.restrictions]
            out["counts"]=copy(d.counts)
            observe(observer,"algebra_return";status=out["status"],elapsed_seconds=(time_ns()-started)/1e9,counts=d.counts)
            return out
        end
        if operation=="transform"
            d=Domain(spec;limits,observer,counts)
            out=transformation(request["transformation"],d)
            if haskey(request,"problem")
                a=Algebra(request["problem"],d)
                source=matrix_expression(d,request["transformation"]["source_hamiltonian"])
                actual=full_matrix(a,"H")
                size(actual)==size(source) || throw(ArgumentError("Transformation source has the wrong physical dimension."))
                residual=actual-source
                out["source_correspondence"]=Dict("holds"=>all(iszero,residual),"residual"=>matrix_wire(d,residual))
            end
            out["domain"]=spec
            out["nonzero_conditions"]=[encode(d,x) for x in d.restrictions]
            out["counts"]=copy(d.counts)
            observe(observer,"algebra_return";status=out["status"],elapsed_seconds=(time_ns()-started)/1e9,counts=d.counts)
            return out
        end
        problem=request["problem"]
        out,d = single(problem,spec,operation; limits,observer,counts)
        mode = get(request,"branches","generic")
        mode in ("generic","univariate") || throw(ArgumentError("branches is generic or univariate."))
        if mode=="univariate"
            operation=="solve" || throw(ArgumentError("Automatic branches apply to finite-span solving."))
            names = [name for (name,kind) in d.parameters if !haskey(get(spec,"specialization",Dict()),name)]
            length(names)==1 && d.parameters[only(names)]=="real" ||
                throw(Nonresult("unsupported","Automatic branch investigation needs one unresolved real parameter."))
            name = only(names)
            points,remainder = exceptional_points(d,name)
            length(points)+1 <= d.limits["branches"] || throw(Nonresult("resource_limit","Complete branch budget exhausted."))
            branches,excluded = Any[],Any[]
            for point in points
                specialized = deepcopy(spec)
                specialized["specialization"] = merge(get(spec,"specialization",Dict()),Dict(name=>SymbolicScalars.rational_ast(point)))
                try
                    branch,_ = single(problem,specialized,operation;limits,observer,counts)
                    push!(branches,Dict("specialization"=>specialized["specialization"],"result"=>branch))
                catch e
                    if e isa ArgumentError && (occursin("denominator",e.msg) || occursin("nonzero condition",e.msg))
                        push!(excluded,Dict(name=>SymbolicScalars.rational_ast(point)))
                    else
                        rethrow()
                    end
                end
            end
            out = Dict("status"=>"parameter_branches","generic"=>out,"branches"=>branches,
                       "excluded_input_points"=>excluded,"unresolved_exceptional_loci"=>remainder,
                       "coverage"=>isempty(remainder) ? "complete_in_input_domain" : "unresolved")
        else
            out["coverage"] = isempty(d.restrictions) ? "complete_in_input_domain" : "under_reported_nonzero_conditions"
        end
        out["domain"] = spec
        out["counts"] = copy(counts)
        observe(observer,"algebra_return"; status=out["status"],elapsed_seconds=(time_ns()-started)/1e9,counts=d.counts)
        return out
    catch e
        e isa Nonresult || rethrow()
        observe(observer,"algebra_failure"; status=e.status,reason=e.reason,elapsed_seconds=(time_ns()-started)/1e9)
        return Dict("status"=>e.status,"reason"=>e.reason,"coverage"=>"not_established",
                    "counts"=>copy(counts))
    end
end

end
