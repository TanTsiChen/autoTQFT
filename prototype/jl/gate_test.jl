#!/usr/bin/env julia
# Rung-0 intake-gate tests: verify_based_ring verdicts, solver fail-closed behaviour, and the
# PROVED-path regression (Ising still solves and certifies).  The gate is the layer-0 instance of
# propose/verify: every N entering the system -- search enumerator, external adapter, human -- is an
# untrusted proposal until the based-ring checker passes it.
#   Usage: julia --project=<env> gate_test.jl
include(joinpath(@__DIR__, "src", "Solve.jl"))
using .Solve
import Nemo

mkNd(ts) = Dict{Tuple{String,String,String},Int}((a, b, c) => 1 for (a, b, c) in ts)
mkNc(Nd) = (a, b, c) -> get(Nd, (a, b, c), 0) > 0

# Ising: p^2=1, ps=sp=s, s^2=1+p  (valid)
ising = mkNd([("1","1","1"),("1","p","p"),("1","s","s"),("p","1","p"),("s","1","s"),
              ("p","p","1"),("p","s","s"),("s","p","s"),("s","s","1"),("s","s","p")])
# Z3 minus (b,b,a): associativity broken
z3bad = mkNd([("1","1","1"),("1","a","a"),("1","b","b"),("a","1","a"),("b","1","b"),
              ("a","b","1"),("b","a","1"),("a","a","b")])
# Z2 minus (x,x,1): x has no dual -> pairing broken
z2bad = mkNd([("1","1","1"),("1","x","x"),("x","1","x")])

r = Solve.Verify.verify_based_ring(["1","p","s"], "1", ising)
println("ising gate      -> ", r); @assert r[1] == :PROVED
r = Solve.Verify.verify_based_ring(["1","a","b"], "1", z3bad)
println("z3-broken gate  -> ", r); @assert r[1] == :DISPROVED
r = Solve.Verify.verify_based_ring(["1","x"], "1", z2bad)
println("z2-broken gate  -> ", r); @assert r[1] == :DISPROVED

s = Solve.solve_pentagon(["1","a","b"], "1", mkNc(z3bad))
println("solve_pentagon(z3-broken) -> ", s); @assert s isa Tuple && s[1] === :INVALID_RING
s = Solve.solve_pentagon(["1","x"], "1", mkNc(z2bad))
println("solve_pentagon(z2-broken) -> ", s); @assert s isa Tuple && s[1] === :INVALID_RING
h = Solve.solve_hexagon(["1","a","b"], "1", z3bad, Dict{NTuple{6,String},Nemo.QQBarFieldElem}())
println("solve_hexagon(z3-broken)  -> ", h); @assert h isa Tuple && h[1] === :INVALID_RING

# PROVED-path regression: Ising still solves from N alone and every candidate still certifies
si = Solve.solve_pentagon(["1","p","s"], "1", mkNc(ising))
@assert si isa Vector
tmp = mktempdir()
ncert = 0
for (k, ft) in enumerate(si)
    p = joinpath(tmp, "gate_ising_$k.json")
    Solve.emit_spec(["1","p","s"], "1", ising, ft, p)
    v = Solve.Verify.verify_fusion_category(p)
    global ncert += (v[1] == :PROVED ? 1 : 0)
end
println("ising regression: solved=", length(si), " certified=", ncert)
@assert ncert == length(si) && ncert > 0
println("GATE TEST: ALL PASS")
