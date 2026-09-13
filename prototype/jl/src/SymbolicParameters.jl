module SymbolicParameters

using Nemo

export parameterize, feasible

"""Rational affine equations use [constant, variable coefficients...]."""
function parameterize(rows, n; charge=()->nothing)
    m = [QQ(rows[i][j]) for i in eachindex(rows), j in 1:n+1]
    pivots = Int[]
    k = 1
    for j in 2:n+1
        k > size(m,1) && break
        found = findfirst(i->!iszero(m[i,j]), k:size(m,1))
        found === nothing && continue
        row = k+found-1
        m[k,:],m[row,:] = copy(m[row,:]),copy(m[k,:])
        m[k,:] ./= m[k,j]
        for i in axes(m,1)
            i == k && continue
            charge()
            iszero(m[i,j]) || (m[i,:] -= m[i,j]*m[k,:])
        end
        push!(pivots,j-1)
        k += 1
    end
    any(i->all(iszero,m[i,2:end]) && !iszero(m[i,1]),axes(m,1)) && return nothing
    substitutions = [QQFieldElem[QQ(j==i+1 ? 1 : 0) for j in 1:n+1] for i in 1:n]
    for (row,pivot) in enumerate(pivots)
        substitutions[pivot] = -m[row,:]
        substitutions[pivot][pivot+1] = 0
    end
    return substitutions
end

function normalize_constraints(constraints)
    unique = Dict{Tuple,Bool}()
    for (row,strict) in constraints
        first = findfirst(!iszero,row)
        if first === nothing
            strict && return nothing
            continue
        end
        normalized = row ./ abs(row[first])
        if all(iszero,normalized[2:end])
            normalized[1] < 0 && return nothing
            continue
        end
        key = Tuple(normalized)
        unique[key] = get(unique,key,false) || strict
    end
    return [(collect(row),strict) for (row,strict) in sort!(collect(unique);by=Base.first)]
end

"""Exact Fourier--Motzkin feasibility, with a rational witness on return.

Rows represent nonnegative affine forms; strict rows must be positive.
Eliminating a variable retains every lower/upper pair. Reconstruction chooses
a point in the actual open/closed interval, including unbounded intervals.
"""
function feasible(constraints, n; charge=()->nothing, observe=(args...)->nothing)
    current = normalize_constraints(constraints)
    current === nothing && return nothing
    history = []
    for variable in n:-1:1
        push!(history,current)
        positive = [(r,s) for (r,s) in current if r[end]>0]
        negative = [(r,s) for (r,s) in current if r[end]<0]
        next = [(r[1:end-1],s) for (r,s) in current if iszero(r[end])]
        for (p,ps) in positive, (q,qs) in negative
            charge()
            push!(next,(p[1:end-1]/p[end]-q[1:end-1]/q[end],ps || qs))
        end
        current = normalize_constraints(next)
        observe(n-variable+1,n,current === nothing ? 0 : length(current))
        current === nothing && return nothing
    end
    point = QQFieldElem[]
    for rows in reverse(history)
        lower,upper = QQFieldElem[],QQFieldElem[]
        for (row,_) in rows
            iszero(row[end]) && continue
            rest = row[1]+sum(row[j+1]*point[j] for j in eachindex(point);init=QQ(0))
            push!(row[end]>0 ? lower : upper,-rest/row[end])
        end
        value = isempty(lower) ? (isempty(upper) ? QQ(0) : minimum(upper)-1) :
                isempty(upper) ? maximum(lower)+1 : (maximum(lower)+minimum(upper))/2
        push!(point,value)
    end
    for (row,strict) in constraints
        value = row[1]+sum(row[j+1]*point[j] for j in eachindex(point);init=QQ(0))
        (strict ? value>0 : value>=0) || error("Affine feasibility witness failed original constraints.")
    end
    return point
end

end
