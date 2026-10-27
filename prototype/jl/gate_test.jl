#!/usr/bin/env julia
# Rung-0 intake-gate tests: verify_based_ring verdicts, solver fail-closed behaviour, and the
# PROVED-path regression (Ising still solves and certifies).  The gate is the layer-0 instance of
# propose/verify: every N entering the system -- search enumerator, external adapter, human -- is an
# untrusted proposal until the based-ring checker passes it.
#   Usage: julia --project=<env> gate_test.jl
include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "src", "GaugeClasses.jl"))
using .Solve
import .Solve: CoefficientFields
using .GaugeClasses
import JSON, Nemo
using Test

mkNd(ts) = Dict{Tuple{String,String,String},Int}((a, b, c) => 1 for (a, b, c) in ts)
mkNc(Nd) = (a, b, c) -> get(Nd, (a, b, c), 0) > 0

# Independent Calcium replay of the exact root-of-unity controls also consumed
# by the Python/SymPy substrate.  Each stack reconstructs its own exact value;
# the fixture contains only mathematical phase/order expectations.
root_controls = JSON.parsefile(joinpath(
    @__DIR__, "..", "fixtures",
    "root_of_unity_exact_controls.json"))
@assert root_controls["schema"] ==
    "root-of-unity-exact-controls@v1"
for case in root_controls["cases"]
    input_order = Int(case["input_order"])
    input_exponent = Int(case["input_exponent"])
    value = input_order == 1 ?
        Solve.QQBAR(1) :
        Nemo.root_of_unity(
            Solve.QQBAR, input_order)^input_exponent
    canonical_order, canonical_exponent =
        Nemo.root_of_unity_as_args(value)
    @assert canonical_order ==
        Int(case["canonical_order"])
    @assert canonical_exponent ==
        Int(case["canonical_exponent"])
end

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

# Machine-word wraparound must not turn a false associativity identity into a
# proof.  With M=typemax(Int), the tensor below obeys the unit, simple-dual,
# Frobenius, and dual anti-involution predicates, but exact associativity would
# require 1=M^2.  Native Int arithmetic instead has M^2 == 1 modulo the word
# size, which was once enough for this invalid tensor to reach :PROVED.
machine_max = typemax(Int)
overflow_assoc_bad = Dict{Tuple{String,String,String},Int}(
    ("1", "1", "1") => 1,
    ("1", "a", "a") => 1,
    ("1", "b", "b") => 1,
    ("a", "1", "a") => 1,
    ("b", "1", "b") => 1,
    ("a", "a", "1") => 1,
    ("b", "b", "1") => 1,
    ("a", "a", "b") => machine_max,
    ("a", "b", "a") => machine_max,
    ("b", "a", "a") => machine_max,
)
r = Solve.Verify.verify_based_ring(
    ["1", "a", "b"], "1", overflow_assoc_bad)
println("overflow gate   -> ", r)
@assert r[1] == :DISPROVED
@assert occursin("based_ring/associativity", r[2])
@assert BigInt(machine_max)^2 != 1

overflow_spec_path = joinpath(mktempdir(), "overflow_assoc_bad.json")
open(overflow_spec_path, "w") do stream
    JSON.print(stream, Dict{String,Any}(
        "schema" => "spec@v3",
        "indexing" => "multiplicity@v2",
        "ring" => "machine-wraparound-adversarial",
        "cat" => "not-a-category",
        "labels" => ["1", "a", "b"],
        "unit" => "1",
        "N" => Any[
            Any[key[1], key[2], key[3], value]
            for (key, value) in overflow_assoc_bad],
        "F" => Dict{String,Any}(),
        "R" => Dict{String,Any}(),
        "unrecognised" => String[],
        "multiplicity_free" => false,
    ))
end
@assert Solve.Verify.verify_fusion_category_v2(
    overflow_spec_path)[1] == :DISPROVED

# Exact based-ring validation itself has no machine-word cutoff.  The rank-two
# rule x^2 = 1 + M*x is associative for every nonnegative integer M, including
# a multiplicity that is not addressable as an Int by downstream matrix-space
# constructors.
arbitrary_multiplicity = BigInt(machine_max) + 1
large_rank_two = Dict{Tuple{String,String,String},BigInt}(
    ("1", "1", "1") => 1,
    ("1", "x", "x") => 1,
    ("x", "1", "x") => 1,
    ("x", "x", "1") => 1,
    ("x", "x", "x") => arbitrary_multiplicity,
)
@assert Solve.Verify.verify_based_ring(
    ["1", "x"], "1", large_rank_two)[1] == :PROVED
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
z3_closed = Solve.Verify.verify_closed_scalar_object(z3_path)
@assert z3_closed.scope == "single_exact_scalar_presentation"
@assert z3_closed.fusion ==
        Solve.Verify.verify_fusion_category(z3_path)
@assert z3_closed.braided ==
        Solve.Verify.verify_braided(z3_path)
@assert z3_closed.classification == z3_base
z3_braided_execution =
    Solve.Verify._prepare_scalar_braided_object(z3_path)
@assert z3_braided_execution.object !== nothing
@assert z3_braided_execution.fusion == z3_closed.fusion
@assert z3_braided_execution.braided == z3_closed.braided
@assert z3_braided_execution.verdict == z3_closed.braided
z3_loaded = z3_braided_execution.object.loaded
z3_ring_execution =
    Solve.Verify._certify_scalar_based_ring_loaded(z3_loaded)
@assert z3_ring_execution.object !== nothing
@assert Solve.Verify._verify_fusion_category_loaded(
            z3_loaded, z3_ring_execution.object) == z3_closed.fusion
z3_separate_parse = Solve.Verify._load_scalar_spec_envelope(z3_path)
@test_throws ErrorException Solve.Verify._verify_fusion_category_loaded(
    z3_separate_parse, z3_ring_execution.object)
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
semion_closed = Solve.Verify.verify_closed_scalar_object(semion_path)
@assert semion_closed.fusion ==
        Solve.Verify.verify_fusion_category(semion_path)
@assert semion_closed.braided === nothing
@assert semion_closed.classification ==
        Solve.Verify.verify_modular(semion_path)
semion_R_bad = Dict{NTuple{3,String},Nemo.QQBarFieldElem}(
    ("s","s","1") => Nemo.root_of_unity(Solve.QQBAR, 4),
    ("1","s","s") => Solve.QQBAR(2))
bad_unit_r_path = joinpath(mktempdir(), "bad_unit_r.json")
Solve.emit_spec(["1","s"], "1", semion_N, semion_F_ok, bad_unit_r_path;
                rtab = semion_R_bad)
@assert Solve.Verify.verify_braided(bad_unit_r_path)[1] == :INPUT_INVALID
bad_braided_execution =
    Solve.Verify._prepare_scalar_braided_object(bad_unit_r_path)
@assert bad_braided_execution.object === nothing
@assert bad_braided_execution.verdict[1] == :INPUT_INVALID

# The exact checker owns its input contract. It must not depend on the batch
# wrapper to prevent JSON coercions from changing the mathematical object.
function write_json_fixture(doc, name)
    path = joinpath(mktempdir(), name)
    open(path, "w") do fh
        JSON.print(fh, doc)
    end
    path
end

# A parent-bound modular batch must be scientifically identical to independent
# standalone verification.  Its only reuse is the exact N/F proof state: every
# child remains an independently parsed specification with an exact parent
# binding, full R validation, both hexagons, and modular classification.
z3_parent_path = joinpath(
    mktempdir(), "z3_fusion_parent.json")
Solve.emit_spec(
    z3_labels, "1", z3_N, z3_F,
    z3_parent_path)
z3_conj_path = joinpath(
    mktempdir(), "z3_conjugate_braiding.json")
Solve.emit_spec(
    z3_labels, "1", z3_N, z3_F,
    z3_conj_path; rtab = z3_R_conj)
z3_standalone = [
    Solve.Verify.verify_modular(z3_path),
    Solve.Verify.verify_modular(z3_conj_path)]
z3_batch = Solve.Verify.verify_modular_children(
    z3_parent_path, [z3_path, z3_conj_path])
@assert z3_batch.parent ==
        (:PROVED, "all pentagon equations hold")
@assert z3_batch.children == z3_standalone

z3_doc = JSON.parsefile(z3_path)
z3_dense_doc = deepcopy(z3_doc)
z3_dense_doc["N"] = [Any[a,b,c,get(z3_N,(a,b,c),0)]
    for a in z3_labels for b in z3_labels for c in z3_labels]
reverse!(z3_dense_doc["N"])
z3_dense_path = write_json_fixture(z3_dense_doc, "z3_child_dense_n.json")
@assert Solve.Verify.verify_modular_children(z3_parent_path, [z3_dense_path]).children == z3_standalone[1:1]
z3_dense_doc["R"] = Dict()
z3_dense_parent = write_json_fixture(z3_dense_doc, "z3_parent_dense_n.json")
@assert Solve.Verify.verify_modular_children(z3_dense_parent, [z3_path]).children == z3_standalone[1:1]
z3_bad_n_doc = deepcopy(z3_doc)
z3_bad_n_doc["N"][1][4] = 0
z3_bad_n_path = write_json_fixture(
    z3_bad_n_doc, "z3_child_bad_n.json")
z3_bad_f_doc = deepcopy(z3_doc)
first_z3_f_key = first(keys(z3_bad_f_doc["F"]))
z3_bad_f_doc["F"][first_z3_f_key] =
    Dict("rat" => Any[2, 1])
z3_bad_f_path = write_json_fixture(
    z3_bad_f_doc, "z3_child_bad_f.json")
z3_bad_binding = Solve.Verify.verify_modular_children(
    z3_parent_path, [z3_bad_n_path, z3_bad_f_path])
@assert all(
    verdict[1] == :INPUT_INVALID &&
    occursin("exactly match", verdict[2])
    for verdict in z3_bad_binding.children)
z3_unverified_parent = Solve.Verify.verify_modular_children(
    z3_bad_f_path, [z3_path])
@assert z3_unverified_parent.parent[1] != :PROVED
@assert isempty(z3_unverified_parent.children)

z3_zero_r_doc = deepcopy(z3_doc)
first_z3_r_key = first(keys(z3_zero_r_doc["R"]))
z3_zero_r_doc["R"][first_z3_r_key] =
    Dict("rat" => Any[0, 1])
z3_zero_r_path = write_json_fixture(
    z3_zero_r_doc, "z3_child_zero_r.json")
z3_zero_r_standalone =
    Solve.Verify.verify_modular(z3_zero_r_path)
z3_zero_r_batch = Solve.Verify.verify_modular_children(
    z3_parent_path, [z3_zero_r_path])
@assert only(z3_zero_r_batch.children) ==
        z3_zero_r_standalone
@assert z3_zero_r_standalone[1] != :PROVED

z3_malformed_child_path = joinpath(
    mktempdir(), "z3_malformed_child.json")
write(z3_malformed_child_path, "{")
z3_malformed_standalone =
    Solve.Verify.verify_modular(z3_malformed_child_path)
z3_malformed_batch = Solve.Verify.verify_modular_children(
    z3_parent_path, [z3_malformed_child_path])
@assert only(z3_malformed_batch.children) ==
        z3_malformed_standalone
@assert z3_malformed_standalone[1] == :INPUT_INVALID

# The actual file-stream classifier reuses only exact N/F proof state. Unlike
# the explicit-parent API, a different valid F starts a new proof rather than
# being rejected merely because it is not the preceding file's presentation.
z3_unrecognised_doc = deepcopy(z3_doc)
z3_unrecognised_doc["unrecognised"] = ["unrecognised source datum"]
z3_unrecognised_path = write_json_fixture(z3_unrecognised_doc, "z3_unrecognised.json")
stream_paths = [z3_path, z3_conj_path, z3_zero_r_path, z3_malformed_child_path,
                z3_bad_n_path, z3_bad_f_path, z3_unrecognised_path,
                z3_parent_path, z3_g_path, semion_path, renamed_vec_path, z3_path]
stream_oracle = [Solve.Verify.verify_modular(path) for path in stream_paths]
stream_results = Any[]
Solve.Verify.verify_modular_batch(stream_paths) do path, verdict, elapsed
    @assert path == stream_paths[length(stream_results) + 1]
    @assert isfinite(elapsed) && elapsed >= 0
    push!(stream_results, verdict)
end
@assert stream_results == stream_oracle

# Exactly one full pentagon run for the two same-F children, with two full
# hexagon runs. A fresh invocation proves its own parent; observation failure
# cannot change either mathematical result.
for broken_observer in (false, true, false)
    events, results = Any[], Any[]
    observe = (path, event) -> begin
        broken_observer && error("injected observation failure")
        push!(events, (path, event))
    end
    Solve.Verify.verify_modular_batch([z3_path, z3_conj_path]; progress = observe) do path, verdict, elapsed
        push!(results, verdict)
    end
    @assert results == z3_standalone
    if !broken_observer
        @assert count(row -> row[2].phase == "SCALAR_PENTAGON" && row[2].state == "STARTED", events) == 1
        @assert count(row -> row[2].phase == "SCALAR_HEXAGON" && row[2].state == "STARTED", events) == 2
    end
end

# No path cache: reparse the file even when its path is identical. Mutating F
# after the first published result must invalidate reuse and expose the defect.
changing_path = write_json_fixture(z3_doc, "changing-presentation.json")
changed_results = Any[]
Solve.Verify.verify_modular_batch([changing_path, changing_path, changing_path]) do path, verdict, elapsed
    push!(changed_results, verdict)
    open(path, "w") do out
        JSON.print(out, length(changed_results) == 1 ? z3_bad_f_doc : z3_doc)
    end
end
@assert changed_results == [z3_standalone[1], Solve.Verify.verify_modular(z3_bad_f_path), z3_standalone[1]]
published_count = Ref(0)
@test_throws ErrorException Solve.Verify.verify_modular_batch([z3_path, z3_conj_path]) do path, verdict, elapsed
    published_count[] += 1
    error("injected prefix publication failure")
end
@assert published_count[] == 1

base_doc = JSON.parsefile(semion_path)
@assert Solve.Verify.rebuild_algnum(
    first(values(base_doc["F"]))) ==
    Solve.Verify.rebuild_exact(first(values(base_doc["F"])))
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
    write_json_fixture(wrong_lane, "wrong_lane.json"))[1] == :INPUT_INVALID

bad_v2_index = deepcopy(base_doc)
bad_v2_index["indexing"] = "multiplicity@v2"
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
@assert CoefficientFields.cyclotomic_home(
    [zeta5]; max_conductor = 4) === nothing
home5 = CoefficientFields.cyclotomic_home(
    [zeta5]; max_conductor = 5)
@assert home5 !== nothing && home5[1] == 5

# Repeated matrix coordinates must not repeat `minpoly` work or flood the
# observer.  Exact QQBar de-duplication retains first-occurrence order, then
# reports only the genuinely distinct values that enter classification.
function coefficient_progress_recorder(events)
    (
        phase, unit_kind, unit_id, ordinal, count, state;
        message = nothing) -> push!(events, (
            phase = String(phase),
            unit_kind = String(unit_kind),
            unit_id = String(unit_id),
            ordinal = Int(ordinal),
            count = Int(count),
            state = String(state),
            message = message))
end

coefficient_progress = Any[]
repeated_zeta5_values = vcat(
    fill(zeta5, 2_000),
    fill(Solve.QQBAR(1), 500),
    fill(Solve.QQBAR(0), 500))
repeated_zeta5_home = CoefficientFields.coefficient_home(
    repeated_zeta5_values;
    cyclotomic_route_max_conductor = 5,
    progress = coefficient_progress_recorder(coefficient_progress))
single_zeta5_home = CoefficientFields.coefficient_home(
    [zeta5]; cyclotomic_route_max_conductor = 5)
@assert repeated_zeta5_home.route == "cyclotomic@v1"
@assert repeated_zeta5_home.descriptor == single_zeta5_home.descriptor
repeated_zeta5_replay = CoefficientFields.coefficient_home_from_descriptor(
    repeated_zeta5_values, repeated_zeta5_home.descriptor)
@assert CoefficientFields.embedded_value(
    repeated_zeta5_replay.field,
    repeated_zeta5_replay.embedding_root,
    repeated_zeta5_replay.val2field[zeta5]) == zeta5
@assert all(
    event -> 1 <= event.ordinal <= event.count,
    coefficient_progress)
unique_value_starts = filter(
    event ->
        event.phase == "COEFFICIENT_HOME_UNIQUE_VALUE_CLASSIFICATION" &&
        event.state == "STARTED",
    coefficient_progress)
@assert length(unique_value_starts) == 3
dedup_returned = only(filter(
    event ->
        event.phase == "COEFFICIENT_HOME_EXACT_DEDUPLICATION" &&
        event.state == "RETURNED",
    coefficient_progress))
@assert occursin("distinct_values=3", dedup_returned.message)
broken_progress_home = CoefficientFields.coefficient_home(
    repeated_zeta5_values;
    cyclotomic_route_max_conductor = 5,
    progress = (args...; kwargs...) -> error("observer failed"))
@assert broken_progress_home.descriptor == repeated_zeta5_home.descriptor
fallback5 = CoefficientFields.coefficient_home(
    [zeta5];
    cyclotomic_route_max_conductor = 4)
@assert fallback5.route == CoefficientFields.COEFFICIENT_HOME_RELATIVE_CANDIDATE_ROUTE
@assert CoefficientFields.embedded_value(
    fallback5.field, fallback5.embedding_root,
    fallback5.val2field[zeta5]) == zeta5

# A primitive element need not be an algebraic integer.  Nemo may retain its
# defining polynomial as a nonmonic rational scalar multiple (for
# 1/sqrt(2), 2*x^2 - 1).  The emitted field identity must nevertheless use
# the contract's canonical monic polynomial, and that exact descriptor must
# rebuild the same embedded input without making replay accept noncanonical
# nonmonic descriptors.
inverse_sqrt2 = inv(sqrt(Solve.QQBAR(2)))
nonintegral_home = CoefficientFields.coefficient_home(
    [inverse_sqrt2];
    cyclotomic_route_max_conductor = 2)
@assert nonintegral_home.route == CoefficientFields.COEFFICIENT_HOME_RELATIVE_CANDIDATE_ROUTE
@assert Nemo.leading_coefficient(
    Nemo.defining_polynomial(nonintegral_home.field)) == 1
nonintegral_primitive =
    nonintegral_home.descriptor["embedded_primitive"]
@assert nonintegral_primitive["minpoly"] ==
        ["-1/2", "0/1", "1/1"]
nonintegral_replay_home =
    CoefficientFields.coefficient_home_from_descriptor(
        [inverse_sqrt2], nonintegral_home.descriptor)
@assert CoefficientFields.embedded_value(
    nonintegral_replay_home.field,
    nonintegral_replay_home.embedding_root,
    nonintegral_replay_home.val2field[inverse_sqrt2]) ==
        inverse_sqrt2
nonmonic_descriptor = deepcopy(nonintegral_home.descriptor)
nonmonic_descriptor["embedded_primitive"]["minpoly"] =
    ["-1/1", "0/1", "2/1"]
nonmonic_rejected = try
    CoefficientFields.coefficient_home_from_descriptor(
        [inverse_sqrt2], nonmonic_descriptor)
    false
catch
    true
end
@assert nonmonic_rejected

# Tier 2 must construct the actual compositum, not merely one source field.
# sqrt(2) and cbrt(2) generate a degree-six field; every input and their sum
# is recovered through exact factorization plus the pinned QQBar embedding.
sqrt2 = sqrt(Solve.QQBAR(2))
cbrt2 = Nemo.root(Solve.QQBAR(2), 3)
classified_general = CoefficientFields._classify_coefficient_values(
    [sqrt2, cbrt2, sqrt2], nothing, "gate-general")
@assert classified_general.values == [sqrt2, cbrt2]
@assert classified_general.degrees == [2, 3]
@assert length(classified_general.minimal_polynomials) == 2
gate_Zx, _ = Nemo.polynomial_ring(Nemo.QQ, "gate_t")
for (value, cached_minimal_polynomial) in zip(
        classified_general.values,
        classified_general.minimal_polynomials)
    independently_computed = Nemo.minpoly(gate_Zx, value)
    @assert Nemo.degree(cached_minimal_polynomial) ==
        Nemo.degree(independently_computed)
    @assert [
        Nemo.coeff(cached_minimal_polynomial, i)
        for i in 0:Nemo.degree(cached_minimal_polynomial)] == [
        Nemo.coeff(independently_computed, i)
        for i in 0:Nemo.degree(independently_computed)]
end
relative_progress = Any[]
general_home = CoefficientFields.coefficient_home(
    [sqrt2, cbrt2, sqrt2];
    cyclotomic_route_max_conductor = 2,
    progress = coefficient_progress_recorder(relative_progress))
@assert general_home.route == CoefficientFields.COEFFICIENT_HOME_RELATIVE_CANDIDATE_ROUTE
@assert Nemo.degree(general_home.field) == 6
for (value, minimal_polynomial) in zip(
        classified_general.values,
        classified_general.minimal_polynomials)
    preimage = CoefficientFields._value_in_embedded_field(
        value, general_home.field,
        general_home.embedding_root;
        minimal_polynomial = minimal_polynomial)
    @assert preimage !== nothing
    @assert preimage == CoefficientFields._value_in_embedded_field(
        value, general_home.field,
        general_home.embedding_root)
    @assert CoefficientFields.embedded_value(
        general_home.field,
        general_home.embedding_root,
        preimage) == value
end
@assert CoefficientFields._value_in_embedded_field(
    sqrt2 + cbrt2, general_home.field,
    general_home.embedding_root) !== nothing

# The public fallback and explicit relative constructor share one algorithm.
# Rigorous Acb enclosures only select one member of complete
# finite exact factor/root sets; the returned coordinates remain exact number-
# field elements and replay through the unchanged descriptor consumer.
for value in (sqrt2, cbrt2)
    @assert CoefficientFields.embedded_value(
        general_home.field,
        general_home.embedding_root,
        general_home.val2field[value]) == value
end
relative_general_replay = CoefficientFields.coefficient_home_from_descriptor(
    [sqrt2, cbrt2], general_home.descriptor)
for value in (sqrt2, cbrt2)
    @assert CoefficientFields.embedded_value(
        relative_general_replay.field,
        relative_general_replay.embedding_root,
        relative_general_replay.val2field[value]) == value
end
relative_phases = Set(event.phase for event in relative_progress)
for phase in (
        "COEFFICIENT_HOME_GENERATOR_MINIMAL_POLYNOMIAL",
        "COEFFICIENT_HOME_NUMBER_FIELD_CONSTRUCTION",
        "COEFFICIENT_HOME_FIELD_FACTORIZATION",
        "COEFFICIENT_HOME_CERTIFIED_FACTOR_SELECTION",
        "COEFFICIENT_HOME_CERTIFIED_FACTOR_ROOT_ISOLATION",
        "COEFFICIENT_HOME_RELATIVE_EXTENSION",
        "COEFFICIENT_HOME_RELATIVE_ABSOLUTIZATION",
        "COEFFICIENT_HOME_ABSOLUTE_EMBEDDING_ENUMERATION",
        "COEFFICIENT_HOME_RELATIVE_EMBEDDING",
        "COEFFICIENT_HOME_RELATIVE_COORDINATE_TRANSPORT",
        "COEFFICIENT_HOME_EXACT_ROOT_ENUMERATION",
        "COEFFICIENT_HOME_CERTIFIED_ROOT_SELECTION",
        "COEFFICIENT_HOME_DESCRIPTOR")
    @assert phase in relative_phases
    starts = [
        (event.unit_id, event.ordinal, event.count)
        for event in relative_progress
        if event.phase == phase && event.state == "STARTED"]
    returns = [
        (event.unit_id, event.ordinal, event.count)
        for event in relative_progress
        if event.phase == phase && event.state == "RETURNED"]
    @assert !isempty(starts)
    @assert starts == returns
end

# Exercise a contained conjugate, selection of the other factor over the base
# field, and a genuinely complex embedded extension.  These are distinct from
# the coprime-degree compositum control above.
sqrt3 = sqrt(Solve.QQBAR(3))
branched_values = [sqrt2, -sqrt2, sqrt2 - sqrt3]
relative_branched_home = CoefficientFields.relative_coefficient_home(branched_values)
@assert Nemo.degree(relative_branched_home.field) == 4
for value in branched_values
    @assert CoefficientFields.embedded_value(
        relative_branched_home.field,
        relative_branched_home.embedding_root,
        relative_branched_home.val2field[value]) == value
end
imaginary_unit = sqrt(Solve.QQBAR(-1))
complex_values = [sqrt2, sqrt2 + imaginary_unit]
relative_complex_home = CoefficientFields.relative_coefficient_home(complex_values)
@assert Nemo.degree(relative_complex_home.field) == 4
for value in complex_values
    @assert CoefficientFields.embedded_value(
        relative_complex_home.field,
        relative_complex_home.embedding_root,
        relative_complex_home.val2field[value]) == value
end

# Observation remains fail-open and cannot perturb scientific bytes.
relative_broken_observer_home = CoefficientFields.coefficient_home(
    [sqrt2, cbrt2];
    cyclotomic_route_max_conductor = 2,
    progress = (args...; kwargs...) -> error("observer failed"))
@assert relative_broken_observer_home.descriptor ==
        general_home.descriptor

# Contained conjugates can be recognized exactly without any factorization.
# Keep this public-route optimization control separate from the cache fallback
# below: successful recognition must not erase that fallback's qualification.
@testset "exact recognition before and after a genuine extension" begin
    zeta = Nemo.root_of_unity(Solve.QQBAR, 7)
    ordered = [zeta, zeta^2, zeta^3, sqrt2, zeta^4, zeta^5, zeta^6]
    originals = deepcopy(ordered)
    events = Any[]
    home = CoefficientFields.relative_coefficient_home(ordered;
        progress=coefficient_progress_recorder(events))
    @test Nemo.degree(home.field) == 12
    @test ordered == originals
    @test count(event -> event.phase ==
        "COEFFICIENT_HOME_FIELD_FACTORIZATION" &&
        event.state == "RETURNED", events) == 1
    @test !any(event -> event.phase ==
        "COEFFICIENT_HOME_FIELD_FACTORIZATION_REUSE", events)
    @test count(event -> event.phase ==
        "COEFFICIENT_HOME_CERTIFIED_FACTOR_SELECTION" &&
        event.state == "RETURNED", events) == 1
    @test count(event -> event.phase == "COEFFICIENT_HOME_RELATIVE_MERGE" &&
        event.state == "RETURNED" &&
        occursin("coordinate_recognition=true", string(event.message)), events) == 5
    for value in ordered
        @test home.image_equals(home.val2field[value], value)
        @test !home.image_equals(home.val2field[value] + 1, value)
    end
    replay = CoefficientFields.coefficient_home_from_descriptor(ordered, home.descriptor)
    for value in ordered
        @test replay.image_equals(replay.val2field[value], value)
    end
    inert = CoefficientFields.relative_coefficient_home(ordered;
        progress=(args...; kwargs...) -> error("observer failed"))
    @test inert.descriptor == home.descriptor
end

@testset "recognition miss preserves factor reuse and extension invalidation" begin
    # Four conjugates of one quartic, with two on each side of an extension.
    # The large exact translation exceeds this small basis's recognition
    # precision. It changes neither the degree nor the existing exact fallback;
    # no fake recognizer, route switch or duplicate input forces this path.
    height = Solve.QQBAR(Nemo.ZZ(2)^2200)
    ordered = [sqrt2 + sqrt3, height + sqrt2 + sqrt3, height + sqrt2 - sqrt3,
        sqrt(Solve.QQBAR(5)), height - sqrt2 + sqrt3, height - sqrt2 - sqrt3]
    polynomial_ring, _ = Nemo.polynomial_ring(Nemo.QQ, "t")
    polynomials = [Nemo.minpoly(polynomial_ring, value) for value in ordered]
    originals = deepcopy(polynomials)
    @test length(unique(ordered)) == length(ordered)
    @test polynomials[2] == polynomials[3] == polynomials[5] == polynomials[6]
    events = Any[]
    home = CoefficientFields._relative_coefficient_home_ordered(ordered, polynomials;
        progress=coefficient_progress_recorder(events))
    @test Nemo.degree(home.field) == 8
    @test polynomials == originals
    @test [event.ordinal for event in events if event.phase ==
        "COEFFICIENT_HOME_FIELD_FACTORIZATION" && event.state == "RETURNED"] == [1, 3, 4]
    reused = [event for event in events if event.phase ==
        "COEFFICIENT_HOME_FIELD_FACTORIZATION_REUSE"]
    @test [event.ordinal for event in reused] == [2, 5]
    @test [event.message for event in reused] == [
        "field_degree=4 native_calls=0", "field_degree=8 native_calls=0"]
    @test [event.ordinal for event in events if event.phase ==
        "COEFFICIENT_HOME_CERTIFIED_FACTOR_SELECTION" &&
        event.state == "RETURNED"] == collect(1:5)
    @test count(event -> event.phase == "COEFFICIENT_HOME_RELATIVE_EXTENSION" &&
        event.state == "STARTED", events) == 1
    @test !any(event -> event.phase == "COEFFICIENT_HOME_RELATIVE_MERGE" &&
        occursin("coordinate_recognition=true", string(event.message)), events)
    for value in ordered
        @test home.image_equals(home.val2field[value], value)
        @test !home.image_equals(home.val2field[value] + 1, value)
    end
end

@testset "supplied polynomial and coordinate evidence remains untrusted" begin
    P, t = Nemo.polynomial_ring(Nemo.QQ, "t")
    K, a = Nemo.number_field(t^2 - 2, "a"; cached=false)
    R, x = Nemo.polynomial_ring(K, "x")
    polynomial = x^2 - 3
    coordinates = Dict(sqrt2 => R(a), sqrt3 => x, sqrt2 + sqrt3 => a + x)
    home = CoefficientFields.relative_coefficient_home(
        K, sqrt2, polynomial, sqrt3, coordinates)
    @test all(home.image_equals(home.val2field[v], v) for v in keys(coordinates))
    @test_throws ErrorException CoefficientFields.relative_coefficient_home(
        K, sqrt2, x^2 - 5, sqrt3, coordinates)
    @test_throws ErrorException CoefficientFields.relative_coefficient_home(
        K, sqrt2, polynomial, -sqrt3, coordinates)
    @test_throws ErrorException CoefficientFields.relative_coefficient_home(
        K, sqrt(Solve.QQBAR(5)), polynomial, sqrt3, coordinates)
    wrong = copy(coordinates)
    wrong[sqrt3] = x + 1
    @test_throws ErrorException CoefficientFields.relative_coefficient_home(
        K, sqrt2, polynomial, sqrt3, wrong)

    # Reject a factor set that cannot contain the requested value at the factor
    # selection owner, independently of whether discovery recognizes a value.
    embedding = (v, precision) -> Nemo.AcbField(precision; cached=false)(
        CoefficientFields.embedded_value(K, sqrt2, v))
    factors = CoefficientFields.observed_field_factorization(K, x^2 - 5)
    @test_throws ErrorException CoefficientFields.certified_embedded_factor(
        sqrt3, embedding, factors)
end

# Legacy specs remain fail-closed: their approximate selector must refuse two
# nearby roots rather than guess. New production specs identify the same
# mathematical root without approximation, by a canonical exact root index.
@assert Solve.Verify.Exact.qqbar_from([1, 0, 1], 0.0, 1.0) ==
        Nemo.root_of_unity(Solve.QQBAR, 4)
@test_throws Solve.Verify.Exact.ExactInputError Solve.Verify.Exact.qqbar_from(
    [0, -1, 10_000_000_000_000], 0.0, 0.0)
@test_throws Solve.Verify.Exact.ExactInputError Solve.Verify.Exact.qqbar_from(
    [1, 0, 1], 3.0, 0.0)
root_order = Solve.Verify.Exact.EXACT_ROOT_ORDER
@testset "standard positive cyclotomic embedding" begin
    Qb = Solve.QQBAR
    Zx, x = Nemo.polynomial_ring(Nemo.ZZ, "x")
    for n in [collect(3:32); 48; 60; 120; 144; 240; 256]
        z = Solve.Verify.Exact.standard_primitive_root(n)
        primitive = Nemo.roots(Qb, Nemo.cyclotomic(n, x))
        upper = filter(r -> Nemo.is_less_imag(Qb(0), r), primitive)
        # This replays the old mathematical selection without expensive
        # materialization of each algebraic real part.
        @test count(r -> Nemo.is_equal_real(r, z), upper) == 1
        @test all(r -> !Nemo.is_less_real(z, r), upper)
        @test Nemo.root_of_unity_as_args(z) == (n, 1)
        @test conj(z) == z^(n-1)
    end
    for n in (true, false, -1, 0, 1, 2, big(typemax(Int))+1)
        @test_throws Solve.Verify.Exact.ExactInputError Solve.Verify.Exact.standard_primitive_root(n)
    end
end
let q = Solve.QQBAR
    i = Nemo.root_of_unity(q, 4)
    tiny = q(1) / q(2)^160
    values = [q(0), q(1), q(-1), i, -i, q(1) + i, q(1) - i,
              sqrt(q(2)) + i, sqrt(q(2)) - i, i + tiny, i - tiny]
    for left in values, right in values
        materialized = real(left) == real(right) ?
            imag(left) < imag(right) : real(left) < real(right)
        @assert Solve.Verify.Exact._exact_root_lt(left, right) == materialized
    end
    @assert Solve.Verify.Exact._exact_root_lt(i - tiny, i)
    @assert Solve.Verify.Exact._exact_root_lt(i, i + tiny)
end
@assert Solve.Verify.Exact.qqbar_from_root_index(
    [1, 0, 1], root_order, 2) ==
    Nemo.root_of_unity(Solve.QQBAR, 4)
@assert Solve.Verify.Exact.qqbar_from_root_index(
    [1, 0, 1], root_order, 1) ==
    -Nemo.root_of_unity(Solve.QQBAR, 4)
close_coeffs = BigInt[-1, -1, big(10)^30]
close_left =
    Solve.Verify.Exact.qqbar_from_root_index(
        close_coeffs, root_order, 1)
close_right =
    Solve.Verify.Exact.qqbar_from_root_index(
        close_coeffs, root_order, 2)
@assert close_left != close_right
@assert Solve.Verify.Exact.exact_root_index(
    close_coeffs, close_left) == 1
@assert Solve.Verify.Exact.exact_root_index(
    close_coeffs, close_right) == 2
for value in (
        Solve.QQBAR(2) / Solve.QQBAR(3),
        Nemo.root_of_unity(Solve.QQBAR, 4),
        close_left,
        close_right)
    serialized =
        Solve.Verify.Exact.serialize_qqbar(value)
    @assert Solve.Verify.rebuild_exact(serialized) == value
    if haskey(serialized, "coeffs")
        @assert Set(keys(serialized)) ==
                Set([
                    "coeffs",
                    "root_order",
                    "root_index"])
    else
        @assert serialized == Dict("rat" => [2, 3])
    end
end
# The contract is over mathematical integers, not machine-sized coefficients.
# Exercise the actual canonical JSON parser path with a coefficient beyond
# Int64 before rebuilding the same exact root.
large_identity = Dict(
    "coeffs" => close_coeffs,
    "root_order" => root_order,
    "root_index" => 1)
parsed_large_identity =
    JSON.parse(Solve.canonical_json(large_identity))
@assert parsed_large_identity["coeffs"][3] isa BigInt
@assert Solve.Verify.rebuild_exact(
            parsed_large_identity) == close_left

# The v3 mathematical contract does not cap fusion multiplicities at native
# Int.  A valid based ring whose matrix blocks are too large for this process
# is a capability residual, never an invalid scientific input.
huge_multiplicity = BigInt(typemax(Int)) + 1
huge_multiplicity_spec = Dict{String,Any}(
    "schema" => "spec@v3",
    "indexing" => "multiplicity@v2",
    "ring" => "native-int-capability-control",
    "cat" => "unresolved",
    "labels" => ["1", "x"],
    "unit" => "1",
    "N" => Any[
        Any["1", "1", "1", 1],
        Any["1", "x", "x", 1],
        Any["x", "1", "x", 1],
        Any["x", "x", "1", 1],
        Any["x", "x", "x", huge_multiplicity],
    ],
    "F" => Dict{String,Any}(),
    "R" => Dict{String,Any}(),
    "unrecognised" => String[],
    "multiplicity_free" => false,
)
huge_multiplicity_path =
    joinpath(mktempdir(), "native_int_capability.json")
write(
    huge_multiplicity_path,
    Solve.canonical_json(huge_multiplicity_spec))
huge_multiplicity_verdict =
    Solve.Verify.verify_fusion_category_v2(
        huge_multiplicity_path)
@assert huge_multiplicity_verdict[1] == :UNRESOLVED
@assert occursin(
    "capability boundary",
    huge_multiplicity_verdict[2])

# Only typed, explicit contract violations become INPUT_INVALID. A malformed
# byte stream remains invalid, while a missing file or unexpected exact
# backend failure is conservatively nonterminal.
malformed_spec_path =
    joinpath(mktempdir(), "malformed_spec.json")
write(malformed_spec_path, "{")
@assert Solve.Verify.verify_fusion_category_v2(
            malformed_spec_path)[1] == :INPUT_INVALID
missing_spec_path =
    joinpath(mktempdir(), "missing_spec.json")
@assert Solve.Verify.verify_fusion_category_v2(
            missing_spec_path)[1] == :UNRESOLVED
_, unexpected_load_status = Solve.Verify._safe_load(
    _ -> error("synthetic exact-backend failure"),
    huge_multiplicity_path)
@assert unexpected_load_status[1] == :UNRESOLVED
@assert occursin(
    "implementation failure",
    unexpected_load_status[2])
@test_throws InterruptException Solve.Verify._safe_load(
    _ -> throw(InterruptException()),
    huge_multiplicity_path)

@test_throws Solve.Verify.Exact.ExactInputError Solve.Verify.Exact.qqbar_from_root_index(
    [-1, 0, 1], root_order, 1)
@test_throws Solve.Verify.Exact.ExactInputError Solve.Verify.Exact.qqbar_from_root_index(
    [1, 0, 1], root_order, 3)
@test_throws Solve.Verify.Exact.ExactInputError Solve.Verify.Exact.qqbar_from_root_index(
    [2, 0, 2], root_order, 1)
@test_throws Solve.Verify.Exact.ExactInputError Solve.Verify.Exact.qqbar_from_root_index(
    [-1, 0, -1], root_order, 1)
@test_throws Solve.Verify.Exact.ExactInputError Solve.Verify.Exact.qqbar_from_root_index(
    [1, 0, 1], "library_iteration_order", 1)
@test_throws Solve.Verify.Exact.ExactInputError Solve.Verify.Exact.qqbar_from_root_index(
    [1, 0, 1], root_order, true)
@test_throws Solve.Verify.SpecificationInputError Solve.Verify.rebuild_exact(
    Dict("rat" => Any[2, 4]))
@test_throws Solve.Verify.SpecificationInputError Solve.Verify.rebuild_exact(
    Dict("rat" => Any[-1, -2]))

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
saw_indexed_root = false
for (k, ft) in enumerate(sols)
    p = joinpath(tmp, "gate_ising_$k.json")
    Solve.emit_spec(["1","p","s"], "1", ising, ft, p)
    p_repeat = joinpath(tmp, "gate_ising_$(k)_repeat.json")
    Solve.emit_spec(["1","p","s"], "1", ising, ft, p_repeat)
    @assert read(p) == read(p_repeat)
    emitted = JSON.parsefile(p)
    @assert emitted["schema"] == "spec@v3"
    @assert emitted["indexing"] == "scalar@v1"
    for table in ("F", "R"), value in values(emitted[table])
        @assert !haskey(value, "re") && !haskey(value, "im")
        if haskey(value, "coeffs")
            global saw_indexed_root = true
            @assert Set(keys(value)) ==
                Set(["coeffs", "root_order", "root_index"])
            @assert value["root_order"] == root_order
        end
    end
    v = Solve.Verify.verify_fusion_category(p)
    global ncert += (v[1] == :PROVED ? 1 : 0)
end
println("ising regression: solved=", length(sols), " certified=", ncert)
@assert ncert == length(sols) && ncert > 0
@assert saw_indexed_root

# Exactness begins at the byte parser. JSON.jl's default last-member-wins
# behavior must never choose a scientific spec before the verifier sees it.
emitted_text = read(
    joinpath(tmp, "gate_ising_$(length(sols)).json"),
    String)
@assert startswith(emitted_text, "{")
duplicate_top_path = joinpath(tmp, "duplicate_top_level.json")
write(
    duplicate_top_path,
    "{\"schema\":\"spec@v3\"," * emitted_text[2:end])
duplicate_top =
    Solve.Verify.verify_fusion_category(duplicate_top_path)
@assert duplicate_top[1] == :INPUT_INVALID
@assert occursin("duplicate JSON key", duplicate_top[2])

rational_member =
    match(r"\"rat\":\[[^\]]+\]", emitted_text)
@assert rational_member !== nothing
duplicate_nested_path =
    joinpath(tmp, "duplicate_nested_value.json")
write(
    duplicate_nested_path,
    replace(
        emitted_text,
        rational_member.match =>
            rational_member.match * "," * rational_member.match;
        count = 1))
duplicate_nested =
    Solve.Verify.verify_fusion_category(duplicate_nested_path)
@assert duplicate_nested[1] == :INPUT_INVALID
@assert occursin("duplicate JSON key", duplicate_nested[2])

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
