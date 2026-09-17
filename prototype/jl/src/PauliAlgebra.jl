module PauliAlgebra

export product, commutes, CommutingBasis, adjoin!, quotient

"""Canonical Hermitian P(x,z)=i^(popcount(x&z)) X^x Z^z."""
function product(a,b)
    x,z=xor(a[1],b[1]),xor(a[2],b[2])
    phase=mod(count_ones(a[1]&a[2])+count_ones(b[1]&b[2])+
              2*count_ones(a[2]&b[1])-count_ones(x&z),4)
    return (x,z),phase
end
commutes(a,b)=iseven(count_ones(a[1]&b[2])+count_ones(a[2]&b[1]))

struct CommutingBasis
    qubits::Int
    generators::Vector{Tuple{BigInt,BigInt}}
    pivots::Dict{Int,Tuple{BigInt,BigInt}}
end
function CommutingBasis(n::Int)
    n>=0 || throw(ArgumentError("The qubit count must be nonnegative."))
    CommutingBasis(n,Tuple{BigInt,BigInt}[],Dict{Int,Tuple{BigInt,BigInt}}())
end

"""Adjoin one commuting Hermitian Pauli and reconstruct its signed character."""
function adjoin!(basis::CommutingBasis,key; on_product=()->nothing)
    all(v->v isa Integer && 0<=v<(big(1)<<basis.qubits),key) && length(key)==2 ||
        throw(ArgumentError("Pauli masks must fit the declared qubits."))
    all(g->commutes(key,g),basis.generators) ||
        throw(ArgumentError("A commuting basis cannot accept an anticommuting term."))
    vector,combination=key[1]|(key[2]<<basis.qubits),big(0)
    for pivot in sort!(collect(keys(basis.pivots));rev=true)
        if isodd(vector>>pivot)
            reduced,witness=basis.pivots[pivot]
            vector=xor(vector,reduced); combination=xor(combination,witness)
        end
    end
    dependent=iszero(vector)
    if !dependent
        new=big(1)<<length(basis.generators)
        basis.pivots[ndigits(vector;base=2)-1]=(vector,xor(combination,new))
        push!(basis.generators,key)
        combination=new
    end
    reconstructed,phase=(big(0),big(0)),0
    for (j,generator) in enumerate(basis.generators)
        isodd(combination>>(j-1)) || continue
        reconstructed,extra=product(reconstructed,generator)
        phase=mod(phase+extra,4)
        on_product()
    end
    reconstructed==key && phase in (0,2) || error("Pauli reconstruction failed.")
    return (;combination,sign=phase==0 ? 1 : -1,dependent)
end

"""Reduce a centralizing Hermitian word modulo the signed commuting generators.

Return P(key) = sign * P(remainder) * product(selected generators). The
remainder is a canonical Pauli representative, not a chosen logical basis.
"""
function quotient(basis::CommutingBasis,key; on_product=()->nothing)
    length(key)==2 && all(v->v isa Integer && 0<=v<(big(1)<<basis.qubits),key) ||
        throw(ArgumentError("Pauli masks must fit the declared qubits."))
    all(g->commutes(key,g),basis.generators) ||
        throw(ArgumentError("A projected word must centralize the constraints."))
    vector,combination=key[1]|(key[2]<<basis.qubits),big(0)
    for pivot in sort!(collect(keys(basis.pivots));rev=true)
        if isodd(vector>>pivot)
            row,witness=basis.pivots[pivot]
            vector=xor(vector,row); combination=xor(combination,witness)
        end
    end
    mask=(big(1)<<basis.qubits)-1
    remainder=(vector&mask,vector>>basis.qubits)
    reconstructed,phase=(big(0),big(0)),0
    for (j,generator) in enumerate(basis.generators)
        isodd(combination>>(j-1)) || continue
        reconstructed,extra=product(reconstructed,generator)
        phase=mod(phase+extra,4)
        on_product()
    end
    reconstructed,extra=product(remainder,reconstructed)
    phase=mod(phase+extra,4)
    on_product()
    reconstructed==key && phase in (0,2) || error("Projected Pauli reconstruction failed.")
    return (;remainder,combination,sign=phase==0 ? 1 : -1)
end

end
