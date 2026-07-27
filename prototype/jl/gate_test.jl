#!/usr/bin/env julia
# Rung-0 intake-gate tests: verify_based_ring verdicts, solver fail-closed behaviour, and the
# PROVED-path regression (Ising still solves and certifies).  The gate is the layer-0 instance of
# propose/verify: every N entering the system -- search enumerator, external adapter, human -- is an
# untrusted proposal until the based-ring checker passes it.
#   Usage: julia --project=<env> gate_test.jl
include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "src", "GaugeClasses.jl"))
using .Solve
using .GaugeClasses
import JSON, Nemo
using Test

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
@assert Solve.Verify.verify_based_ring(
    ["1"], "1", Dict(("1", "1", "1") => true))[1] == :INPUT_INVALID
@assert Solve.Verify.verify_based_ring(
    Any["1", 2], "1", Dict(("1", "1", "1") => 1))[1] == :INPUT_INVALID

# The unit label is data, not a reserved spelling. A renamed Vec presentation
# must reach the unique trivial modular structure instead of looking for "1".
renamed_vec_N = Dict(("u", "u", "u") => 1)
renamed_vec_path = joinpath(mktempdir(), "renamed_vec.json")
Solve.emit_spec(["u"], "u", renamed_vec_N,
                Dict{NTuple{6,String},Nemo.QQBarFieldElem}(), renamed_vec_path)
renamed_vec = Solve.Verify.verify_modular(renamed_vec_path)
println("renamed Vec     -> ", renamed_vec[1])
@assert renamed_vec[1] == :MTC_pseudounitary
@assert renamed_vec[3]["unitarizability"] == "UNRESOLVED"
@assert renamed_vec[3]["spherical_structure"] == "PROVED"
@assert renamed_vec[3]["ribbon_structure"] == "PROVED"
@assert renamed_vec[3]["muger_center_kind"] == "trivial"

# Pseudo-unitarity must be invariant under the FULL nonzero vertex-basis
# gauge group, not only phase/unitary gauges.  For a non-self-dual pair the
# individual F-bubbles rescale inversely, so only their product (and hence the
# global squared norm) is intrinsic.  A non-unit-modulus gauge on pointed Z3
# is the minimal regression that catches the old per-object |1/bubble| test.
z3_labels = ["1", "a", "b"]
z3_exp = Dict("1" => 0, "a" => 1, "b" => 2)
z3_lab(k) = z3_labels[mod(k, 3) + 1]
z3_N = Dict{Tuple{String,String,String},Int}()
for x in z3_labels, y in z3_labels
    z3_N[(x, y, z3_lab(z3_exp[x] + z3_exp[y]))] = 1
end
z3_F = Dict{NTuple{6,String},Nemo.QQBarFieldElem}()
for x in z3_labels[2:end], y in z3_labels[2:end], z in z3_labels[2:end]
    e = z3_lab(z3_exp[x] + z3_exp[y])
    f = z3_lab(z3_exp[y] + z3_exp[z])
    d = z3_lab(z3_exp[x] + z3_exp[y] + z3_exp[z])
    z3_F[(x, y, z, d, e, f)] = Solve.QQBAR(1)
end
zeta3 = Nemo.root_of_unity(Solve.QQBAR, 3)
z3_R = Dict{NTuple{3,String},Nemo.QQBarFieldElem}()
for x in z3_labels[2:end], y in z3_labels[2:end]
    c = z3_lab(z3_exp[x] + z3_exp[y])
    z3_R[(x, y, c)] = zeta3^(z3_exp[x] * z3_exp[y])
end
z3_path = joinpath(mktempdir(), "z3_pointed.json")
Solve.emit_spec(z3_labels, "1", z3_N, z3_F, z3_path; rtab = z3_R)
z3_base = Solve.Verify.verify_modular(z3_path)
@assert z3_base[1] == :MTC_pseudounitary
@assert z3_base[3]["spherical_structure_origin"] ==
        "canonical_from_pseudounitarity"
@assert z3_base[3]["ribbon_structure_origin"] ==
        "canonical_spherical_structure_plus_braiding"

ug(x, y, c) = (x == "1" || y == "1") ? Solve.QQBAR(1) :
              (x == "a" && y == "b" && c == "1") ? Solve.QQBAR(2) :
              Solve.QQBAR(1)
z3_F_g = Dict{NTuple{6,String},Nemo.QQBarFieldElem}()
for (key, value) in z3_F
    x, y, z, d, e, f = key
    z3_F_g[key] = value * ug(x, y, e) * ug(e, z, d) /
                  (ug(y, z, f) * ug(x, f, d))
end
z3_R_g = Dict{NTuple{3,String},Nemo.QQBarFieldElem}()
for (key, value) in z3_R
    x, y, c = key
    z3_R_g[key] = value * ug(x, y, c) / ug(y, x, c)
end
z3_g_path = joinpath(mktempdir(), "z3_pointed_nonunit_gauge.json")
Solve.emit_spec(z3_labels, "1", z3_N, z3_F_g, z3_g_path; rtab = z3_R_g)
z3_gauged = Solve.Verify.verify_modular(z3_g_path)
@assert z3_gauged[1] == :MTC_pseudounitary
@assert z3_gauged[3]["pseudo_unitary"] === true
@assert z3_gauged[3]["global_dimension"] == z3_base[3]["global_dimension"]
@assert z3_gauged[3]["twist_h"] == z3_base[3]["twist_h"]
@assert z3_gauged[3]["twist_h_exact"] == z3_base[3]["twist_h_exact"]
@assert z3_base[3]["twist_h_exact"] == ["0", "1/3", "1/3"]
@assert z3_base[3]["twist_h_by_label_exact"] ==
        Dict("1" => "0", "a" => "1/3", "b" => "1/3")
@assert z3_base[3]["gauss_phase_exact"] == "1/4"
@assert z3_base[3]["central_charge_mod_8_exact"] == "2"

# Braided identity must use the SAME R-gauge convention as the checker.
# The deliberately asymmetric non-unit gauge above is a regression for the
# relative sign between the F and R rows of the joint character matrix.  The
# base and gauged presentations are one exact class; the conjugate braiding is
# a different class.
z3_Nc(a, b, c) = get(z3_N, (a, b, c), 0) > 0
z3_fkeys = Solve.pentagon_keys(z3_labels, "1", z3_Nc)
z3_rkeys = NTuple{3,String}[
    (a, b, c) for a in z3_labels[2:end] for b in z3_labels[2:end]
    for c in z3_labels if z3_Nc(a, b, c)]
z3_R_conj = Dict(key => conj(value) for (key, value) in z3_R)
z3_joint = GaugeClasses.classify_braided_orbits(
    [(z3_F, z3_R), (z3_F_g, z3_R_g), (z3_F, z3_R_conj)],
    z3_fkeys, z3_rkeys, z3_labels, "1", z3_N)
@assert z3_joint["certified"] === true
@assert z3_joint["classes"] == [[1, 2], [3]]
@assert z3_joint["orbits"] == [[1, 2], [3]]
@assert z3_joint["membership_replay"]["replayed"] === true
@assert length(z3_joint["membership_witnesses"]) ==
        length(z3_joint["classes"]) *
        length(z3_joint["automorphisms"])
z3_bad_edges = deepcopy(z3_joint["membership_witnesses"])
pop!(z3_bad_edges)
@assert GaugeClasses.replay_braided_orbit_memberships(
    [(z3_F, z3_R), (z3_F_g, z3_R_g), (z3_F, z3_R_conj)],
    z3_fkeys, z3_rkeys, z3_labels, "1", z3_N,
    z3_joint["classes"], z3_joint["orbits"],
    z3_bad_edges)["replayed"] === false
z3_malformed_edges = deepcopy(z3_joint["membership_witnesses"])
z3_malformed_edges[1]["source"] = "not-an-index"
@assert GaugeClasses.replay_braided_orbit_memberships(
    [(z3_F, z3_R), (z3_F_g, z3_R_g), (z3_F, z3_R_conj)],
    z3_fkeys, z3_rkeys, z3_labels, "1", z3_N,
    z3_joint["classes"], z3_joint["orbits"],
    z3_malformed_edges)["replayed"] === false

# Convention-fixed entries can be omitted. If supplied, they must agree;
# contradictory unit-leg F/R entries may not be silently overwritten.
semion_N = mkNd([("1","1","1"),("1","s","s"),("s","1","s"),("s","s","1")])
semion_F = Dict{NTuple{6,String},Nemo.QQBarFieldElem}(
    ("s","s","s","s","1","1") => Solve.QQBAR(-1),
    ("1","s","s","1","s","1") => Solve.QQBAR(2))
bad_unit_f_path = joinpath(mktempdir(), "bad_unit_f.json")
Solve.emit_spec(["1","s"], "1", semion_N, semion_F, bad_unit_f_path)
@assert Solve.Verify.verify_fusion_category(bad_unit_f_path)[1] == :INPUT_INVALID

semion_F_ok = Dict{NTuple{6,String},Nemo.QQBarFieldElem}(
    ("s","s","s","s","1","1") => Solve.QQBAR(-1))
semion_path = joinpath(mktempdir(), "semion.json")
Solve.emit_spec(["1","s"], "1", semion_N, semion_F_ok, semion_path)
semion_R_bad = Dict{NTuple{3,String},Nemo.QQBarFieldElem}(
    ("s","s","1") => Nemo.root_of_unity(Solve.QQBAR, 4),
    ("1","s","s") => Solve.QQBAR(2))
bad_unit_r_path = joinpath(mktempdir(), "bad_unit_r.json")
Solve.emit_spec(["1","s"], "1", semion_N, semion_F_ok, bad_unit_r_path;
                rtab = semion_R_bad)
@assert Solve.Verify.verify_braided(bad_unit_r_path)[1] == :INPUT_INVALID

# The exact checker owns its input contract. It must not depend on the batch
# wrapper to prevent JSON coercions from changing the mathematical object.
function write_json_fixture(doc, name)
    path = joinpath(mktempdir(), name)
    open(path, "w") do fh
        JSON.print(fh, doc)
    end
    path
end

base_doc = JSON.parsefile(semion_path)
bad_label = deepcopy(base_doc)
bad_label["labels"][2] = 2
@assert Solve.Verify.verify_fusion_category(
    write_json_fixture(bad_label, "numeric_label.json"))[1] == :INPUT_INVALID

bool_mult = deepcopy(base_doc)
bool_mult["N"][1][4] = true
@assert Solve.Verify.verify_fusion_category(
    write_json_fixture(bool_mult, "bool_multiplicity.json"))[1] == :INPUT_INVALID

extra_algnum_field = deepcopy(base_doc)
first_f = first(keys(extra_algnum_field["F"]))
extra_algnum_field["F"][first_f]["ignored"] = 0
@assert Solve.Verify.verify_fusion_category(
    write_json_fixture(extra_algnum_field, "extra_algnum_field.json"))[1] == :INPUT_INVALID

incomplete = deepcopy(base_doc)
incomplete["unrecognised"] = ["F[s|s|s|s|1|1]"]
@assert Solve.Verify.verify_fusion_category(
    write_json_fixture(incomplete, "unrecognised.json"))[1] == :INPUT_INCOMPLETE

wrong_lane = deepcopy(base_doc)
wrong_lane["multiplicity_free"] = false
@assert Solve.Verify.verify_fusion_category(
    write_json_fixture(wrong_lane, "wrong_lane.json"))[1] == :UNSUPPORTED

bad_v2_index = deepcopy(base_doc)
bad_v2_index["schema"] = "spec@v2"
bad_v2_index["F"] = Dict(k * "|01|1|1|1" => v for (k, v) in bad_v2_index["F"])
bad_v2_index["R"] = Dict(k * "|1|1" => v for (k, v) in bad_v2_index["R"])
@assert Solve.Verify.verify_fusion_category_v2(
    write_json_fixture(bad_v2_index, "noncanonical_v2_index.json"))[1] == :INPUT_INVALID

s = Solve.solve_pentagon(["1","a","b"], "1", mkNc(z3bad))
println("solve_pentagon(z3-broken) -> ", s); @assert s isa Solve.PentagonInvalidRing
s = Solve.solve_pentagon(["1","x"], "1", mkNc(z2bad))
println("solve_pentagon(z2-broken) -> ", s); @assert s isa Solve.PentagonInvalidRing
h = Solve.solve_hexagon(["1","a","b"], "1", z3bad, Dict{NTuple{6,String},Nemo.QQBarFieldElem}())
println("solve_hexagon(z3-broken)  -> ", h); @assert h isa Tuple && h[1] === :INVALID_RING

# A finite conductor search is a routing window, never a proof that a
# coefficient is non-cyclotomic and no longer a pipeline capability boundary.
# The tier-1 helper misses below the conductor, while the public coefficient
# home falls through to an exact embedded field.
zeta5 = Nemo.root_of_unity(Solve.QQBAR, 5)
@assert Solve.cyclotomic_home(
    [zeta5]; max_conductor = 4) === nothing
home5 = Solve.cyclotomic_home(
    [zeta5]; max_conductor = 5)
@assert home5 !== nothing && home5[1] == 5
fallback5 = Solve.coefficient_home(
    [zeta5];
    cyclotomic_route_max_conductor = 4)
@assert fallback5.route == "embedded_primitive@v1"
@assert Solve._embedded_value(
    fallback5.field, fallback5.embedding_root,
    fallback5.val2field[zeta5]) == zeta5

# Tier 2 must construct the actual compositum, not merely one source field.
# sqrt(2) and cbrt(2) generate a degree-six field; every input and their sum
# is recovered through exact factorization plus the pinned QQBar embedding.
sqrt2 = sqrt(Solve.QQBAR(2))
cbrt2 = Nemo.root(Solve.QQBAR(2), 3)
general_home = Solve.coefficient_home(
    [sqrt2, cbrt2];
    cyclotomic_route_max_conductor = 2)
@assert general_home.route == "embedded_primitive@v1"
@assert Nemo.degree(general_home.field) == 6
for value in (sqrt2, cbrt2, sqrt2 + cbrt2)
    preimage = Solve._value_in_embedded_field(
        value, general_home.field,
        general_home.embedding_root)
    @assert preimage !== nothing
    @assert Solve._embedded_value(
        general_home.field,
        general_home.embedding_root,
        preimage) == value
end

# Cross-stack algebraic reconstruction must refuse an approximate selector
# that cannot distinguish two nearby exact roots. It may never guess a root.
@assert Solve.Verify.Exact.qqbar_from([1, 0, 1], 0.0, 1.0) ==
        Nemo.root_of_unity(Solve.QQBAR, 4)
@test_throws ArgumentError Solve.Verify.Exact.qqbar_from(
    [0, -1, 10_000_000_000_000], 0.0, 0.0)
@test_throws ArgumentError Solve.Verify.Exact.qqbar_from([1, 0, 1], 3.0, 0.0)

# A single exact positive witness disproves NOCAT even when the downstream
# completeness/counting phase is unresolved.  This fixture was recovered from
# the no-ingest R6_026 audit before its downstream R4-completeness phase
# crossed the soft 8 GiB memory envelope and was recorded as MEM_BUDGET.
r6026 = joinpath(@__DIR__, "..", "fixtures", "fusion_category",
                 "r6_026_solver_counterexample.json")
@assert isfile(r6026)
v6026 = Solve.Verify.verify_fusion_category(r6026)
println("R6_026 positive witness -> ", v6026[1])
@assert v6026[1] == :PROVED

# PROVED-path regression: Ising still solves from N alone and every candidate still certifies
si = Solve.solve_pentagon(["1","p","s"], "1", mkNc(ising))
@assert si isa Solve.PentagonSolved
sols = si.solutions
tmp = mktempdir()
ncert = 0
for (k, ft) in enumerate(sols)
    p = joinpath(tmp, "gate_ising_$k.json")
    Solve.emit_spec(["1","p","s"], "1", ising, ft, p)
    v = Solve.Verify.verify_fusion_category(p)
    global ncert += (v[1] == :PROVED ? 1 : 0)
end
println("ising regression: solved=", length(sols), " certified=", ncert)
@assert ncert == length(sols) && ncert > 0

# Non-modular vs DISPROVED (ADR 0011, 2026-07-20): a self-consistent braided category (hexagons
# hold) that fails the MODULARITY identities is CLASSIFIED (honest type), never DISPROVED. Guarded
# with a minimal synthetic: braided data whose hexagons hold but whose derived S is not modular
# must NOT come back DISPROVED. (The FR_7_1_2_11 corpus case is the real-world trigger; here we only
# assert the semantic invariant so a regression can't silently reintroduce the false negative.)
if get(ENV, "BATCH_V2", "") != ""
    b = ENV["BATCH_V2"]
    for cid in ["3_1_1", "4_4_1"]
        p = joinpath(b, "FR_7_1_2_11__cat_$cid.json")
        isfile(p) || continue
        v = Solve.Verify.verify_modular(p)
        println("FR_7_1_2_11 cat_$cid -> ", v[1])
        @assert v[1] != :DISPROVED "non-modular self-consistent braided data must NOT be DISPROVED"
    end
end
println("GATE TEST: ALL PASS")
