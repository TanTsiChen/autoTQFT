module SymbolicQuadratics

using Nemo
using ..SymbolicScalars

export complete_spectrum, real_algebraic, exact_field_value

function observed(f,d,phase;inputs...)
    started=time_ns()
    observe(d.observer,phase*"_start";inputs...)
    try
        result,outputs=f()
        observe(d.observer,phase*"_return";elapsed_seconds=(time_ns()-started)/1e9,outputs...)
        return result
    catch e
        observe(d.observer,phase*"_failure";elapsed_seconds=(time_ns()-started)/1e9,
            status=e isa Nonresult ? e.status : "implementation_failure")
        rethrow()
    end
end

function exact_field_value(d,x)
    constant(d,x) || throw(Nonresult("unresolved","The exact quadratic spectrum requires a constant parameter specialization."))
    return iszero(x) ? zero(d.field) : first(coefficients(numerator(x)))/first(coefficients(denominator(x)))
end

function algebraic_value(d,Q,c)
    z=(Q(1)+sqrt(Q(-1)))/sqrt(Q(2))
    return sum(Q(coeff(c,j))*z^j for j in 0:3)
end

function real_algebraic(x)
    is_real(x) || throw(ArgumentError("Expected an exact real algebraic number."))
    is_rational(x) && return SymbolicScalars.rational_ast(QQFieldElem(x))
    R,_=polynomial_ring(ZZ,"x")
    p=minpoly(R,x)
    candidates=sort!([r for r in roots(parent(x),p) if is_real(r)];lt=(a,b)->a<b)
    index=findfirst(==(x),candidates)
    index===nothing && error("Algebraic root failed its minimal polynomial selection.")
    return Dict("real_algebraic"=>Dict("polynomial"=>[string(coeff(p,j)) for j in 0:degree(p)],"root_index"=>index-1))
end

function pfaffian(d,m)
    a=copy(m)
    value=one(base_ring(a))
    n=div(nrows(a),2)
    for k in 1:2:2*n
        found=findfirst(j->!iszero(a[k,j]),k+1:2*n)
        found===nothing && return zero(value)
        j=k+found
        if j!=k+1
            swap_rows!(a,j,k+1)
            swap_cols!(a,j,k+1)
            value=-value
        end
        pivot=a[k,k+1]
        value*=pivot
        for i in k+2:2*n,j in i+1:2*n
            charge!(d,"products")
            a[i,j]-=(a[k,i]*a[k+1,j]-a[k,j]*a[k+1,i])/pivot
            a[j,i]=-a[i,j]
        end
        observe(d.observer,"quadratic_pfaffian";completed=div(k+1,2),total=n)
    end
    return value
end

"""All roots in the selected embedding, with exact multiplicity accounting.

Rational characteristic coefficients use the direct QQBar root operation.
Otherwise a four-dimensional regular representation computes the field norm
polynomial. Its extra conjugate roots are filtered against the ORIGINAL
polynomial at the declared zeta8 embedding; exact division counts multiplicity.
"""
function embedded_roots(d,polynomial)
    Q=QQBarField()
    R,x=polynomial_ring(QQ,"x")
    degree_input=degree(polynomial)
    if all(is_rational,coefficients(polynomial))
        norm_polynomial=R([QQ(coeff(polynomial,j)) for j in 0:degree_input])
    else
        regular=zero_matrix(R,4,4)
        for k in 0:degree_input,j in 0:3
            c=coeff(polynomial,k)*d.zeta^j
            for i in 0:3
                charge!(d,"products")
                regular[i+1,j+1]+=coeff(c,i)*x^k
            end
        end
        norm_polynomial=observed(d,"quadratic_norm";degree=degree_input,field_degree=4) do
            value=det(regular)
            value,(degree=degree(value),terms=length(value))
        end
    end
    candidates=observed(d,"quadratic_roots";degree=degree(norm_polynomial),terms=length(norm_polynomial)) do
        value=unique(roots(Q,norm_polynomial))
        value,(candidate_roots=length(value),)
    end
    S,y=polynomial_ring(Q,"y")
    original=S([algebraic_value(d,Q,coeff(polynomial,j)) for j in 0:degree_input])
    remaining=original
    selected=QQBarFieldElem[]
    for candidate in candidates
        while degree(remaining)>0 && iszero(evaluate(remaining,candidate))
            charge!(d,"products")
            remaining=divexact(remaining,y-candidate)
            push!(selected,candidate)
        end
    end
    degree(remaining)==0 && length(selected)==degree_input || error("Incomplete embedded characteristic-root accounting.")
    return selected
end

function complete_spectrum(d,rows,shift,parity)
    n=div(size(rows,1),2)
    size(rows)==(2*n,2*n) && n>0 || throw(ArgumentError("A quadratic form has an even positive dimension."))
    parity in (-1,1) || throw(ArgumentError("Select one fermion parity."))
    all(iszero,rows+permutedims(rows)) && all(x->iszero(imagpart(d,x)),rows) ||
        throw(ArgumentError("Quadratic coefficients must be real and antisymmetric."))
    m=matrix(d.field,map(x->exact_field_value(d,x),rows))
    offset=exact_field_value(d,shift)
    iszero(imagpart(d,shift)) || throw(ArgumentError("Quadratic shift must be real."))
    Q=QQBarField()
    total=big(1)<<(n-1)
    if total>d.limits["characters"]-get(d.counts,"characters",0)
        return Dict("status"=>"resource_limit","total_states"=>string(total),"completed_states"=>0,
                    "reason"=>"Complete parity-sector enumeration exceeds the character budget.")
    end
    R,_=polynomial_ring(d.field,"e")
    p=observed(d,"quadratic_characteristic";rows=2*n,columns=2*n) do
        value=charpoly(R,d.zeta^2*m)
        value,(degree=degree(value),terms=length(value))
    end
    roots=embedded_roots(d,p)
    all(is_real,roots) || error("A Hermitian single-particle matrix has a nonreal exact root.")
    zeros=count(iszero,roots)
    iseven(zeros) || error("An even skew matrix has odd nullity.")
    energies=sort!([x for x in roots if x>0];lt=(a,b)->a<b)
    negative=[-x for x in roots if x<0]
    sort!(negative;lt=(a,b)->a<b)==energies || error("Single-particle roots lost signed pairing.")
    append!(energies,fill(Q(0),div(zeros,2)))
    length(energies)==n || error("Quadratic mode count differs from the finite Clifford dimension.")
    pf=observed(d,"quadratic_pfaffian";rows=2*n,columns=2*n) do
        value=pfaffian(d,m)
        value,(field_coordinates=4,)
    end
    vacuum=if zeros>0
        iszero(pf) || error("A zero mode has a nonzero Pfaffian.")
        1
    else
        a=algebraic_value(d,Q,pf)
        iszero(a) && error("A nonsingular skew matrix has zero Pfaffian.")
        a>0 ? 1 : -1
    end
    histogram=Dict{QQBarFieldElem,BigInt}()
    ground_offset=algebraic_value(d,Q,offset)-sum(energies)/2
    for mask in 0:Int(total)-1
        occupied=Int[(mask>>(j-1))&1 for j in 1:n-1]
        push!(occupied,vacuum*(isodd(sum(occupied)) ? -1 : 1)==parity ? 0 : 1)
        energy=ground_offset+sum(energies[j]*occupied[j] for j in 1:n)
        histogram[energy]=get(histogram,energy,big(0))+1
        charge!(d,"characters")
        if (mask+1)%256==0 || mask+1==total
            observe(d.observer,"quadratic_fock_states";completed=mask+1,total=Int(total),parity)
        end
    end
    levels=sort!(collect(keys(histogram));lt=(a,b)->a<b)
    function wire(x)
        observed(d,"quadratic_algebraic_output";degree=degree(x)) do
            value=real_algebraic(x)
            d.counts["peak_algebraic_degree"]=max(get(d.counts,"peak_algebraic_degree",0),degree(x))
            value,(degree=degree(x),encoded_characters=length(string(value)))
        end
    end
    return Dict("status"=>"complete_quadratic_sector_spectrum","parity"=>parity,
        "total_states"=>string(total),"completed_states"=>Int(total),
        "single_particle_energies"=>[wire(x) for x in energies],
        "zero_modes"=>div(zeros,2),"vacuum_parity"=>vacuum,
        "vacuum_parity_argument"=>zeros>0 ? "zero-mode orientation chosen even; its occupation reverses parity at unchanged energy" :
            "sign of Pfaffian in the checked ordered Majorana convention",
        "spectrum"=>[Dict("energy"=>wire(e),"multiplicity"=>string(histogram[e])) for e in levels],
        "ground_energy"=>wire(first(levels)),"ground_multiplicity"=>string(histogram[first(levels)]),
        "gap"=>length(levels)==1 ? Dict("status"=>"no_excited_level") :
            Dict("status"=>"positive","energy"=>wire(levels[2]-levels[1])))
end

end
