#= Check the tensor-square F formulas against the retained original visitor.

Research-only convention qualification, not source or category reverification.
The original positive-source proof and complete half-braiding proof are inputs.
All low-degree amplitudes/phases are compared exactly in QQBar. The b values
are formal tagged coefficients: equality of their indices/conjugation proves
the formula comparison for every b, without reconstructing degree-256 roots.
No retained implementation is installed in the production namespace/process.
=#
using JSON
using Nemo

const started = time_ns()
function event(phase; data...)
    println(JSON.json((; phase, elapsed_seconds=(time_ns()-started)/1e9, data...)))
    flush(stdout)
end

length(ARGS) == 1 || error("supply the original parent proof directory")
parent_path = ARGS[1]
receipt = JSON.parsefile(joinpath(parent_path, "RECEIPT.json"))
body = receipt["body"]
@assert body["outcome"] == "PROVED" && body["proposition_profile"] == "fusion-category-validity@v1"
implementation = JSON.parsefile(joinpath(parent_path, body["implementation"]["sha256"]*".bin"))
sources = implementation["body"]["sources"]
# Execute the actual retained, previously qualified mathematical visitor, not
# a transcription or the current source. Both modules are self-contained.
include_string(Main, sources["prototype/jl/src/Exact.jl"], "retained/Exact.jl")
include_string(Main, sources["prototype/jl/src/CyclicNearGroupCuntzCategory.jl"],
    "retained/CyclicNearGroupCuntzCategory.jl")

const Cuntz = CyclicNearGroupCuntzCategory
const Q = Cuntz.Q
const n = 17
const z = Nemo.root_of_unity(Q, n)
const zp = [z^i for i in 0:n-1]
Z(i) = zp[mod(i,n)+1]
decode(raw) = haskey(raw, "rat") ? Q(BigInt(raw["rat"][1])) / BigInt(raw["rat"][2]) :
    Exact.qqbar_from_root_index(BigInt.(raw["coeffs"]), raw["root_order"], Int(raw["root_index"]))
refs = body["execution_trace"][1]["evidence_artifacts"]
source_ref = only(filter(r -> r["artifact_schema"] == "cyclic-near-group-exact-invariants@v1-candidate", refs))
source = JSON.parsefile(joinpath(parent_path, source_ref["sha256"]*".bin"))["body"]
@assert source["order"] == source["multiplicity"] == n && source["pairing_parameter"] == 1
const av = decode.(source["a"])
const c = decode(source["c"])
@assert all(av[g+1] == Z(8g*g) for g in 0:n-1)
@assert c^3 == 1 && c != 1
const d = (Q(n)+sqrt(Q(n*n+4n)))/2
const sn = sum(Z(9g*g) for g in 0:n-1)
@assert sn == sqrt(Q(n))
const sqrt_d = sqrt(d)

struct BCoordinate
    index::Int
    conjugated::Bool
end
Base.conj(b::BCoordinate) = BCoordinate(b.index, !b.conjugated)
Base.:(==)(a::BCoordinate, b::BCoordinate) =
    a.index == b.index && a.conjugated == b.conjugated

invariants = (order=n, delta=d, pairing=[Z(i*j) for i in 0:n-1, j in 0:n-1],
    a=av, b=[BCoordinate(j,false) for j in 0:n-1], c=c)

"Independent entry reading of the matrices in diagnostic.py (zero-based)."
function square_entry(a,b,cc,out,e,f,al,be,ga,de; sqrt_root=sqrt_d)
    if (a,b,cc) == (n,n,n)
        out < n && return (inv(sn), c*Z(8ga*ga-al*(out+ga)))
        e < n && f < n && return (inv(d), Z(-f*e))
        e < n && return (inv(sn*sqrt_root), inv(c)*Z(-ga*de+de*e))
        f < n && return f == mod(-al-be,n) ? (inv(sqrt_root), Z(-8be*be)) : (Q(1),Q(0))
        return de == mod(al+be,n) ?
            (BCoordinate(mod(ga-be,n),true), Z(-8be*be-ga*(al+be))) : (Q(1),Q(0))
    end
    if (a,b) == (n,n) && cc < n
        out < n && return (Q(1),Q(1))
        return (Q(1), al == mod(de+cc,n) ? Z(-8cc*cc+cc*de) : Q(0))
    elseif a == n && b < n && cc == n
        out < n && return (Q(1),Z(b*out))
        return (Q(1), de == mod(be-b,n) ? Q(1) : Q(0))
    elseif a < n && (b,cc) == (n,n)
        out < n && return (Q(1),Q(1))
        return (Q(1), be == ga ? Z(-be*a) : Q(0))
    end
    nothing
end

event("source_phases", original_a=n, positive_gauss_root=true, formal_b=n)
counts = Dict("rho_test"=>0, "group_tests"=>0)
wrong_conjugate = Ref(0)
wrong_index = Ref(0)
sign_entries = Ref(0)
domain = Cuntz.visit_normal_gauge_F(invariants) do key, indices, amplitude, phase
    objects = map(s -> s == "rho" ? n : parse(Int,s[2:end]), key)
    copies = map(i -> i-1, indices)
    expected = square_entry(objects...,copies...)
    expected === nothing && return
    @assert amplitude == expected[1] && phase == expected[2]
    counts[objects[1:3] == (n,n,n) ? "rho_test" : "group_tests"] += 1
    if objects[1:4] == (n,n,n,n)
        flipped = square_entry(objects...,copies...; sqrt_root=-sqrt_d)
        row_sign, col_sign = (objects[k] < n ? 1 : -1 for k in (5,6))
        if amplitude isa BCoordinate
            @assert row_sign*col_sign == 1 && flipped == expected
        elseif iszero(phase)
            @assert iszero(flipped[2])
        else
            # Compare the factors separately. Multiplying these already
            # matched low-degree factors would needlessly construct many
            # composite QQBar fields and would not strengthen this identity.
            @assert flipped[2] == phase && flipped[1] == row_sign*col_sign*amplitude
        end
        sign_entries[] += 1
    end
    if amplitude isa BCoordinate
        @assert amplitude != BCoordinate(amplitude.index,false)
        wrong_conjugate[] += 1
        swapped = square_entry(objects...,copies[2],copies[1],copies[3],copies[4])
        (amplitude != swapped[1] || phase != swapped[2]) && (wrong_index[] += 1)
    end
end
@assert domain.maximum_multiplicity == n
@assert counts["rho_test"] == n^3 + (n+n*n)^2
@assert counts["group_tests"] == 3*(n-1)*(n*n+n)
@assert wrong_conjugate[] == n^3 && wrong_index[] > 0
@assert sign_entries[] == (n+n*n)^2
# Unit-input associators are implicit identities in the original supplied
# normal gauge. The three formula matrices must reproduce those identities.
for i in 0:n-1, j in 0:n-1
    for args in ((n,n,0,n,n,n,i,0,0,j), (n,0,n,n,n,n,0,i,0,j),
                 (0,n,n,n,n,n,0,i,j,0))
        a,p = square_entry(args...)
        @assert a*p == Q(i==j)
    end
end
for out in 0:n-1
    for args in ((n,n,0,out,out,n,0,0,0,0), (n,0,n,out,n,n,0,0,0,0),
                 (0,n,n,out,n,out,0,0,0,0))
        a,p = square_entry(args...)
        @assert a*p == 1
    end
end
event("complete_original_formula_binding"; rho_test=counts["rho_test"],
    group_tests=counts["group_tests"], wrong_conjugate=wrong_conjugate[],
    wrong_copy_index=wrong_index[], unit_entries=3*(n*n+n), exact_sign_entries=sign_entries[],
    scope="Exact original-visitor coefficient/index comparison; original source/category/half-braiding proofs remain prerequisites.")
