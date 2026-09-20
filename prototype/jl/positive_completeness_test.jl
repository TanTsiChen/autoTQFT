#!/usr/bin/env julia
# Positive-F completeness regression:
#   R4 is local even when its engine count matches;
#   a replayed slice plus an exhaustive replayed pivot-zero cover is global;
#   a bounded-cover miss and a nonterminal point both remain local-only.
include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "src", "GaugeClasses.jl"))
using .Solve
import .Solve: CoefficientFields
using .Solve.SparsePolys
using .GaugeClasses
import JSON, Nemo, Singular

labels = ["1", "t"]
unit = "1"
Nd = Dict(
    ("1", "1", "1") => 1,
    ("1", "t", "t") => 1,
    ("t", "1", "t") => 1,
    ("t", "t", "1") => 1,
    ("t", "t", "t") => 1,
)
Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0

outcome = Solve.solve_pentagon(labels, unit, Nc)
@assert outcome isa Solve.PentagonSolved
sols = outcome.solutions
@assert length(sols) == 2

work = mktempdir()

function check_replay_progress(run, expected, required)
    events = String[]
    observed = run((event, details) -> push!(events, String(event)))
    @assert observed == expected
    @assert all(event in events for event in required)
    @assert run((_event, _details) -> error("failed observation")) == expected
end

# I=(x) has a zero. Laurent cofactors must not turn x^-1*x=1 into
# ordinary ideal membership, in either the dense or sparse verifier backend.
let W = Solve.Witness, T = Rational{BigInt}
    x = spvar(1, 1, one(T))
    one_x = spconst(1, one(T))
    for sparse in (false, true)
        gens = sparse ? [W._sp_to_lpoly(x)] : [x]
        encoding = sparse ? "sparse_stream@v1" : "dense_exponents@v1"
        doc = Dict{String,Any}(
            "schema" => "witness@v1", "nvars" => 1, "ordering" => "lex",
            "coeff_field" => "QQ", "n_gens" => 1,
            "gens_hash_encoding" => encoding,
            "gens_sha256" => W.gens_sha(gens; encoding = encoding),
            "claim" => Dict("kind" => "empty"), "s" => 0,
            "bub" => W.ser_poly(one_x),
            "cofactors" => [Dict("1" => W.ser_poly(one_x))])
        replay(d) = sparse ? W._replay_empty_laurent(d, gens; expected_bub = gens[1]) :
                            W._replay(d, gens, nothing; expected_bub = x)
        @assert !replay(doc)["replayed"]
        localized = deepcopy(doc)
        localized["bub"], localized["s"] = W.ser_poly(x), 1
        @assert replay(localized)["replayed"] # (x) really is empty on x != 0.
        for exponents in ([-1], [-1.0], [true], Int[], [0, 0])
            forged = deepcopy(doc)
            forged["cofactors"][1]["1"] = Any[Any["1/1", exponents]]
            @assert try replay(forged); false catch e; e isa ArgumentError end
            if !sparse
                forged["claim"] = Dict("kind" => "vdim", "vdim" => 0)
                forged["G"] = [W.ser_poly(one_x)]
                @assert try replay(forged); false catch e; e isa ArgumentError end
            end
        end
    end
    K, _ = Nemo.cyclotomic_field(5)
    for field in (nothing, K), exponents in ([-1], [0.0], [false], Int[], [0, 0])
        coefficient = field === nothing ? "1/1" : ["1/1"]
        @assert try
            W.parse_poly(Any[Any[coefficient, exponents]], 1, field); false
        catch e; e isa ArgumentError end
    end
    for coefficient in ("1/0", "1/1/1")
        @assert try W.parse_poly([[coefficient, [0]]], 1, nothing); false
                catch e; e isa ArgumentError end
    end
    # Dense historical and current sparse traces retain legitimate inverses.
    # The same expression is refused unless its denominator is a proved unit.
    xy = spvar(2, 1, one(T)) * spvar(2, 2, one(T)) - spconst(2, one(T))
    for (encoding, exponents) in (("dense_exponents@v1", [0, -1]),
                                  ("sparse_monomials@v1", [[2, -1]]))
        q = W._parse_ltrace_poly([["1/1", exponents]], 2, encoding)
        replay = W._replay_localized_trace([W._sp_to_lpoly(xy)], [(1, q)], [2], 2, Set([2]))
        @assert replay.generators !== nothing && isempty(replay.generators)
        @assert replay.checks["trace_exact"]
        refused = W._replay_localized_trace([W._sp_to_lpoly(xy)], [(1, q)], [2], 2, Set{Int}())
        @assert refused.generators === nothing && !refused.checks["binding_trace_denominators"]
    end
end
println("WITNESS_POLYNOMIAL_DOMAIN_PASS"); flush(stdout)

# Compare the interval count and the complete basis with an independent
# literal divisibility oracle on every subset of small monomial generators.
let T = Rational{BigInt}
    for (nv, bound) in ((2, 3), (3, 2))
        box = [collect(e) for e in Iterators.product(ntuple(_ -> 0:bound-1, nv)...)]
        powers = [spvar(nv, i, one(T))^bound for i in 1:nv]
        for mask in 0:(2^length(box)-1)
            extras = [e for (i, e) in enumerate(box) if !iszero(mask & (1 << (i-1)))]
            gs = vcat(powers, [SPoly{T}(nv, Dict(e => one(T))) for e in extras])
            expected = [e for e in box if !any(m -> all(e .>= m), extras)]
            for ord in (:lex, :degrevlex)
                @assert standard_monomial_count(gs, ord) == length(expected)
                @assert standard_monomials(gs, ord) ==
                    sort(expected; lt = (a, b) -> mono_lt(ord, a, b))
            end
        end
    end
    @assert standard_monomial_count([spvar(2, 1, one(T))], :lex) === nothing
    @assert standard_monomial_count([spconst(0, one(T))], :lex) == 0
    # This finite exact dimension does not fit Int and must not be enumerated.
    W = Solve.Witness
    gs = [spvar(70, i, one(T))^2 for i in 1:70]
    expected = big(2)^70
    doc = Dict("nvars" => 70, "ordering" => "lex", "n_gens" => 70,
        "gens_sha256" => W.gens_sha(gs), "claim" => Dict("kind" => "vdim", "vdim" => expected),
        "G" => W.ser_poly.(gs),
        "cofactors" => [Dict(string(i) => W.ser_poly(spconst(70, one(T)))) for i in 1:70])
    doc = JSON.parse(JSON.json(doc))
    result = W._replay(doc, gs, nothing)
    @assert result["replayed"] && result["checks"]["standard_monomials"] == expected
    check_replay_progress(p -> W._replay(doc, gs, nothing; progress = p), result,
                          ["standard_monomials_start", "standard_monomials_progress", "standard_monomials_returned"])
    doc["claim"]["vdim"] -= 1
    @assert !W._replay(doc, gs, nothing)["replayed"]
    events = Int[]
    many = [spvar(1, 1, one(T))^2048]
    basis = standard_monomials(many, :lex; progress = n -> push!(events, n))
    @assert length(basis) == 2048 && events == [1, 1024, 2048]
    @assert standard_monomials(many, :lex; progress = _ -> error("observer")) == basis
end
println("WITNESS_STANDARD_MONOMIAL_COUNT_PASS"); flush(stdout)

# A radical count must be independently replayable even when the quotient is
# nonreduced and not generated by one element.  For
# A = QQ[x,y]/(x^2,y^2), vdim(A)=4 but the exact trace pairing has rank one,
# hence Spec(A) has one geometric point.  The witness binds the full ideal/GB
# as usual and derives that distinct count without calling a radical engine.
Rnil, nilvars = Singular.polynomial_ring(
    Singular.QQ, ["x", "y"]; ordering = :degrevlex)
nilgens = [nilvars[1]^2, nilvars[2]^2]
nilbasis = Singular.std(Singular.Ideal(Rnil, nilgens))
@assert Int(Singular.vdim(nilbasis)) == 4
nilpoints = Solve.solutions_from_gb(nilbasis, 2)
nilpoints === nothing &&
    (nilpoints = Solve.solutions_via_triang(
        nilbasis, 2))
@assert nilpoints !== nothing
@assert length(Solve._dedup_assignments(
    nilpoints, 2)) == 1
@assert Solve.Witness.trace_form_rank_singular(
    nilbasis; ordering = :degrevlex) == 1
nilpath = joinpath(work, "trace_form_nonreduced.json")
Solve.Witness.emit_gb(
    nilpath, Rnil, nilgens,
    Dict{String,Any}(
        "vdim" => 4,
        "distinct_points" => 1,
        "point_count_method" => "trace_form_rank_char0");
    ordering = :degrevlex,
    system = "trace_form_nonreduced")
Tnil = Rational{BigInt}
nil_sparse_vars = [spvar(2, i, one(Tnil)) for i in 1:2]
nil_sparse_gens = [nil_sparse_vars[1]^2, nil_sparse_vars[2]^2]
nildoc = JSON.parsefile(nilpath)
nilreplay = Solve.Witness._replay(
    nildoc, nil_sparse_gens, nothing)
@assert nilreplay["replayed"] === true
@assert nilreplay["checks"]["standard_monomials"] == 4
@assert nilreplay["checks"]["trace_form_rank"] == 1
@assert nilreplay["checks"]["claim_distinct_points"] === true
check_replay_progress(
    progress -> Solve.Witness._replay(nildoc, nil_sparse_gens, nothing; progress = progress),
    nilreplay, ["cofactors_returned", "membership_returned", "trace_form_rank_returned"])
nil_atlas_count = Solve._replayed_child_leaf_count(
    Dict{String,Any}(
        "vdim" => 4,
        "distinct_points" => 1,
        "point_count_method" =>
            "trace_form_rank_char0",
        "extracted" => 1),
    nilreplay)
@assert nil_atlas_count == 1
@assert nil_atlas_count !=
        nilreplay["checks"]["standard_monomials"]

tampered_nildoc = deepcopy(nildoc)
tampered_nildoc["claim"]["distinct_points"] = 2
tampered_nilreplay = Solve.Witness._replay(
    tampered_nildoc, nil_sparse_gens, nothing)
@assert tampered_nilreplay["replayed"] === false
@assert tampered_nilreplay["checks"]["trace_form_rank"] == 1
@assert tampered_nilreplay["checks"]["claim_distinct_points"] === false
check_replay_progress(
    progress -> Solve.Witness._replay(tampered_nildoc, nil_sparse_gens, nothing; progress = progress),
    tampered_nilreplay, ["trace_form_rank_returned"])

# Every field named by ADR 0021's point-count contract is evidence, not
# commentary.  Mutating the scheme length, method binding, generator identity,
# or serialized reduced basis must independently break replay.
for (change!, check) in (
        (d -> d["claim"]["vdim"] = 3, "claim_vdim"),
        (d -> d["claim"]["vdim"] = 4.0, "claim_vdim"),
        (d -> d["claim"]["point_count_method"] = "scheme_length_equals_extracted@v1", "binding_point_count_method"),
        (d -> d["gens_sha256"] = repeat("0", 64), "binding_gens_sha256"),
        (d -> d["G"][1][1][1] = "2/1", "cofactor_identities"))
    tampered = deepcopy(nildoc)
    change!(tampered)
    replay = Solve.Witness._replay(tampered, nil_sparse_gens, nothing)
    @assert replay["replayed"] === false && replay["checks"][check] === false
end

# The rank is the geometric-point count, not merely the number of rational
# roots.  QQ[x]/(x^2+1) has two geometric points over QQbar, while
# QQ[x]/(x^2(x-1)) has vdim three but only two distinct geometric points.
Tq = Rational{BigInt}
xq = spvar(1, 1, one(Tq))
oneq = spconst(1, one(Tq))
@assert Solve.Witness._trace_form_rank(
    [xq^2 + oneq], :degrevlex) == 2
@assert Solve.Witness._trace_form_rank(
    [xq^2 * (xq - oneq)], :degrevlex) == 2
twoq = spconst(1, Tq(2))
@assert Solve.Witness._trace_form_rank(
    [(xq^2 - twoq)^2], :degrevlex) == 2
@assert Solve.Witness._trace_form_rank(
    [xq * (xq - oneq) * (xq + oneq)],
    :degrevlex) == 3
@assert Solve.Witness._trace_form_rank(
    [
        nil_sparse_vars[1]^2,
        nil_sparse_vars[2]^3 - nil_sparse_vars[2],
    ],
    :degrevlex) == 3

# Exercise the same exact arithmetic over a cyclotomic coefficient field,
# which is the production hexagon coefficient lane.
Knil, _ = Nemo.cyclotomic_field(5)
Tknil = typeof(zero(Knil))
xknil = spvar(1, 1, one(Knil))
@assert Solve.Witness._trace_form_rank(
    [xknil^2], :degrevlex) == 1

# The generic certificate arithmetic must not secretly remain cyclotomic-only.
# Work over Q(cuberoot(2)), emit a GB with a genuinely non-rational
# coefficient, reconstruct the declared embedding from its descriptor, and
# replay the trace-form point count in that independently rebuilt field.
cbrt2 = Nemo.root(Solve.QQBAR(2), 3)
general_trace_home = CoefficientFields.coefficient_home(
    [cbrt2];
    cyclotomic_route_max_conductor = 2)
@assert general_trace_home.route ==
        "embedded_primitive@v1"
Ktrace = general_trace_home.field
atrace = general_trace_home.val2field[cbrt2]
Strace = Singular.CoefficientRing(Ktrace)
Rtrace, tracevars = Singular.polynomial_ring(
    Strace, ["x"]; ordering = :degrevlex)
trace_gens = [
    tracevars[1]^2 - Rtrace(atrace)]
trace_path =
    joinpath(work, "trace_form_embedded_field.json")
Solve.Witness.emit_gb(
    trace_path, Rtrace, trace_gens,
    Dict{String,Any}(
        "vdim" => 2,
        "distinct_points" => 2,
        "point_count_method" =>
            "trace_form_rank_char0");
    ordering = :degrevlex,
    system = "trace_form_embedded_field",
    K = Ktrace,
    field_descriptor =
        general_trace_home.descriptor)
trace_doc = JSON.parsefile(trace_path)
trace_replay_home =
    CoefficientFields.coefficient_home_from_descriptor(
        [cbrt2], trace_doc["coeff_field"])
Ktrace_replay = trace_replay_home.field
xtrace_replay = spvar(
    1, 1, one(Ktrace_replay))
atrace_replay =
    trace_replay_home.val2field[cbrt2]
trace_sparse_gens = [
    xtrace_replay^2 -
    spconst(1, atrace_replay)]
trace_replay = Solve.Witness._replay(
    trace_doc, trace_sparse_gens,
    Ktrace_replay)
@assert trace_replay["replayed"] === true
@assert trace_replay["checks"][
    "trace_form_rank"] == 2

# Character normalization must retain torsion exponents and the complete
# integer relation lattice.  With r*s=1, r^2=2 and r^4=4 are consistent and
# have exactly two geometric points; replacing 4 by 5 gives an explicit
# relation contradiction.  Duplicate-character and unit-monomial
# contradictions exercise the two shorter exact proof forms.
Tchar = Rational{BigInt}
rchar = spvar(2, 1, one(Tchar))
schar = spvar(2, 2, one(Tchar))
ochar = spconst(2, one(Tchar))
char_inverse = rchar * schar - ochar
char_consistent = Solve.Witness._hexagon_toric_analysis(
    SPoly{Tchar}[
        char_inverse,
        rchar^2 - spconst(2, Tchar(2)),
        rchar^4 - spconst(2, Tchar(4))])
@assert char_consistent.applicable
@assert char_consistent.dimension == 0
@assert char_consistent.point_count == 2
@assert char_consistent.document["smith_invariants"] ==
        ["1", "2"]
char_inconsistent = Solve.Witness._hexagon_toric_analysis(
    SPoly{Tchar}[
        char_inverse,
        rchar^2 - spconst(2, Tchar(2)),
        rchar^4 - spconst(2, Tchar(5))])
@assert char_inconsistent.dimension == -1
@assert char_inconsistent.document["inconsistency_reason"] ==
        "character_relation"
char_duplicate = Solve.Witness._hexagon_toric_analysis(
    SPoly{Tchar}[
        char_inverse,
        rchar - ochar,
        rchar - spconst(2, Tchar(3, 2))])
@assert char_duplicate.dimension == -1
@assert char_duplicate.document["inconsistency_reason"] ==
        "duplicate_character_constants"
char_monomial = Solve.Witness._hexagon_toric_analysis(
    SPoly{Tchar}[char_inverse, rchar])
@assert char_monomial.dimension == -1
@assert char_monomial.document["inconsistency_reason"] ==
        "unit_monomial"
char_nonbinomial = Solve.Witness._hexagon_toric_analysis(
    SPoly{Tchar}[
        char_inverse,
        rchar^2 + rchar + ochar])
@assert !char_nonbinomial.applicable
@assert char_nonbinomial.document["reason"] ==
        "non_binomial_generator"

# Vec(S3) is a genuine fusion category with the trivial associator, while its
# noncommutative fusion ring forbids a braiding.  This is an exact empty-
# hexagon control.  Its complete all-unit system is Laurent binomial, so a
# directly replayed nontrivial integer character relation proves that no
# R-table exists; no equation is omitted and no Groebner result is trusted.
s3_permutations = [
    (1, 2, 3), (2, 1, 3), (1, 3, 2),
    (3, 2, 1), (2, 3, 1), (3, 1, 2)]
s3_labels = ["g$i" for i in 1:length(s3_permutations)]
s3_unit = "g1"
s3_index = Dict(
    permutation => i
    for (i, permutation) in enumerate(s3_permutations))
s3_multiply(p, q) = ntuple(i -> p[q[i]], 3)
s3_N = Dict{Tuple{String,String,String},Int}()
for (i, p) in enumerate(s3_permutations),
    (j, q) in enumerate(s3_permutations)
    s3_N[(
        s3_labels[i],
        s3_labels[j],
        s3_labels[s3_index[s3_multiply(p, q)]])] = 1
end
s3_Nc(a, b, c) = get(s3_N, (a, b, c), 0) > 0
s3_F = Dict(
    key => Solve.QQBAR(1)
    for key in Solve.pentagon_keys(
        s3_labels, s3_unit, s3_Nc))
s3_spec = joinpath(work, "vec_s3_nonbraided.json")
Solve.emit_spec(
    s3_labels, s3_unit, s3_N, s3_F, s3_spec;
    ring = "vec_s3_nonbraided", cat = "1")
@assert Solve.Verify.verify_fusion_category(s3_spec)[1] == :PROVED
s3_braidings = Solve.solve_hexagon(
    s3_labels, s3_unit, s3_N, s3_F)
@assert s3_braidings isa Vector
@assert isempty(s3_braidings)
s3_hex_witness = joinpath(work, "vec_s3_hex_empty.json")
s3_hex_certificate = Solve.hexagon_completeness(
    s3_labels, s3_unit, s3_N, s3_F, 0;
    witness = s3_hex_witness)
@assert s3_hex_certificate["certified"] === true
@assert s3_hex_certificate["trust"] == "witnessed"
@assert s3_hex_certificate["replay"]["replayed"] === true
check_replay_progress(
    progress -> Solve.Witness.replay_hexagon(s3_hex_witness, s3_labels, s3_unit, s3_N, s3_F; progress = progress),
    s3_hex_certificate["replay"], ["hexagon_system_returned", "hexagon_witness_returned"])
s3_hex_doc = JSON.parsefile(s3_hex_witness)
@assert s3_hex_doc["schema"] ==
        "hexagon-toric-witness@v1"
s3_hex_context = s3_hex_doc["context"]
@assert s3_hex_context["system"] == "hexagon"
@assert s3_hex_context["ambient"] ==
        "all_variables_units_via_paired_inverses"
s3_hex_checks = s3_hex_certificate["replay"]["checks"]
@assert s3_hex_checks["exact_laurent_character_claim"] === true
@assert s3_hex_checks["toric_point_count"] == 0
@assert s3_hex_checks["toric_route"] in (
    "unit_monomial_contradiction",
    "duplicate_character_contradiction",
    "character_relation_contradiction")
s3_tampered_doc = deepcopy(s3_hex_doc)
if s3_hex_checks["toric_route"] ==
        "character_relation_contradiction"
    exponent =
        parse(
            BigInt,
            s3_tampered_doc["analysis"][
                "contradiction_relation"][1][2])
    s3_tampered_doc["analysis"][
        "contradiction_relation"][1][2] =
        string(exponent + 1)
elseif s3_hex_checks["toric_route"] ==
       "duplicate_character_contradiction"
    s3_tampered_doc["analysis"][
        "contradiction_constants"][1] = "tampered"
else
    s3_tampered_doc["analysis"][
        "contradiction_generator"] =
        length(s3_N) + 10_000
end
s3_tampered_path =
    joinpath(work, "vec_s3_hex_empty_tampered.json")
open(s3_tampered_path, "w") do fh
    JSON.print(fh, s3_tampered_doc)
end
s3_tampered_replay = Solve.Witness.replay_hexagon(
    s3_tampered_path,
    s3_labels, s3_unit, s3_N, s3_F)
@assert s3_tampered_replay["replayed"] === false

# The consistent pointed control exercises the other half of the theorem:
# for Vec(Z2) with trivial associator, the full-rank character row lattice has
# Smith index two, giving exactly the two raw braidings R(s,s)=+/-1.
z2_labels = ["1", "s"]
z2_unit = "1"
z2_N = Dict(
    ("1", "1", "1") => 1,
    ("1", "s", "s") => 1,
    ("s", "1", "s") => 1,
    ("s", "s", "1") => 1)
z2_F = Dict{NTuple{6,String},Nemo.QQBarFieldElem}(
    ("s", "s", "s", "s", "1", "1") =>
        Solve.QQBAR(1))

# Vec(Z2) has a nonempty pentagon coordinate universe but a rank-zero gauge
# action, so its exact main slice fixes no coordinate.  The witness must bind
# that fact as `gauge_fixed=false`; claiming a gauge-fixed slice would make the
# independent sparse replayer reject otherwise correct completeness evidence.
z2_Nc(a, b, c) = get(z2_N, (a, b, c), 0) > 0
z2_pentagon = Solve.solve_pentagon(
    z2_labels, z2_unit, z2_Nc)
@assert z2_pentagon isa Solve.PentagonSolved
@assert length(z2_pentagon.solutions) == 2
z2_fusion_proved = 0
for (index, table) in enumerate(z2_pentagon.solutions)
    candidate_path = joinpath(
        work, "vec_z2_fusion_$(index).json")
    Solve.emit_spec(
        z2_labels, z2_unit, z2_N, table, candidate_path;
        ring = "vec_z2", cat = string(index))
    global z2_fusion_proved +=
        Solve.Verify.verify_fusion_category(candidate_path)[1] ==
            :PROVED
end
@assert z2_fusion_proved == length(z2_pentagon.solutions)
z2_fusion_proofdir = joinpath(work, "vec_z2_fusion_coverage")
mkpath(z2_fusion_proofdir)
z2_fusion_slice_path = joinpath(
    z2_fusion_proofdir, "slice_vdim.json")
z2_fusion_slice = Solve.pentagon_completeness(
    z2_labels, z2_unit, z2_Nc,
    length(z2_pentagon.solutions);
    witness = z2_fusion_slice_path,
    proof_context = z2_pentagon.proof_context)
@assert z2_fusion_slice["certified"] === true
@assert z2_fusion_slice["trust"] == "witnessed"
@assert z2_fusion_slice["replay"]["replayed"] === true
@assert JSON.parsefile(z2_fusion_slice_path)[
    "context"]["gauge_fixed"] === false
z2_fusion_coverage = Solve.certify_positive_coverage(
    z2_labels, z2_unit, z2_Nc, z2_fusion_slice,
    Dict{String,Any}(
        "total" => z2_fusion_proved,
        "proved" => z2_fusion_proved,
        "disproved" => 0,
        "unresolved" => 0),
    z2_fusion_proofdir;
    proof_context = z2_pentagon.proof_context)
@assert z2_fusion_coverage["certified"] === true
@assert z2_fusion_coverage["route"] ==
        "main_slice_plus_empty_pivot_strata"

z2_spec = joinpath(work, "vec_z2_trivial.json")
Solve.emit_spec(
    z2_labels, z2_unit, z2_N, z2_F, z2_spec;
    ring = "vec_z2_trivial", cat = "1")
@assert Solve.Verify.verify_fusion_category(z2_spec)[1] ==
        :PROVED
z2_braidings = Solve.solve_hexagon(
    z2_labels, z2_unit, z2_N, z2_F)
@assert z2_braidings isa Vector
@assert length(z2_braidings) == 2
let events = String[]
    observed = Solve.solve_hexagon(z2_labels, z2_unit, z2_N, z2_F;
        progress = (event, _args...; _details...) -> push!(events, event))
    @assert observed == z2_braidings
    @assert all(event in events for event in (
        "system_start", "system_returned", "character_smith_start",
        "character_smith_returned", "character_roots_progress",
        "character_points_progress", "character_verification_returned",
        "character_solve_returned"))
    @assert !("basis_start" in events)
    @assert Solve.solve_hexagon(z2_labels, z2_unit, z2_N, z2_F;
        progress = (_args...; _details...) -> error("failed observation")) == observed
end

# Exercise the inverse-eliminated character producer against full C4/C5 and
# independent reconstruction of the original doubled-variable hexagon ideal.
# These are fully checked finite presentations, not imported family claims.
for (factors, twist, gauge, expected, conductor) in (
        ([4], 2, false, 4, 60), ([2, 2], 0, false, 16, 60),
        ([3], 1, false, 0, 60), ([3], 0, true, 3, 2))
    elements = vec(collect(Iterators.product((0:n-1 for n in factors)...)))
    group_labels = ["g$i" for i in eachindex(elements)]
    group_index = Dict(element => i for (i, element) in enumerate(elements))
    coordinates = Dict(zip(group_labels, elements))
    add(a, b) = group_labels[group_index[Tuple(
        mod(a[i] + b[i], factors[i]) for i in eachindex(factors))]]
    group_N = Dict((group_labels[i], group_labels[j], add(a, b)) => 1
        for (i, a) in enumerate(elements), (j, b) in enumerate(elements))
    group_Nc(a, b, c) = get(group_N, (a, b, c), 0) > 0
    theta(a, b) = gauge ? sqrt(Solve.QQBAR(2))^(
        coordinates[a][1]^2 * coordinates[b][1]) : Solve.QQBAR(1)
    zeta = Nemo.root_of_unity(Solve.QQBAR, first(factors))
    group_F = Dict(key => begin
        a, b, c, d, e, f = key
        zeta^(twist * coordinates[a][1] * div(
            coordinates[b][1] + coordinates[c][1], first(factors))) *
            theta(a, b) * theta(e, c) / (theta(b, c) * theta(a, f))
    end for key in Solve.pentagon_keys(group_labels, "g1", group_Nc))
    name = "character_$(join(factors, '_'))_$(twist)_$(gauge)"
    parent = joinpath(work, name * ".json")
    Solve.emit_spec(group_labels, "g1", group_N, group_F, parent)
    @assert Solve.Verify.verify_fusion_category(parent)[1] == :PROVED
    events = String[]
    braid = Solve.solve_hexagon(group_labels, "g1", group_N, group_F;
        cyclotomic_route_max_conductor = conductor,
        progress = (event, _args...; _details...) -> push!(events, event))
    @assert braid isa Vector && length(braid) == expected
    @assert !("basis_start" in events)
    for (i, rtab) in enumerate(braid)
        child = joinpath(work, name * "_$(i).json")
        Solve.emit_spec(group_labels, "g1", group_N, group_F, child; rtab = rtab)
        @assert Solve.Verify.verify_braided(child)[1] == :PROVED
    end
    certificate = Solve.hexagon_completeness(
        group_labels, "g1", group_N, group_F, length(braid);
        cyclotomic_route_max_conductor = conductor,
        witness = joinpath(work, name * "_coverage.json"))
    @assert certificate["certified"] && certificate["trust"] == "witnessed"
    @assert certificate["replay"]["replayed"]
end
z2_hex_witness =
    joinpath(work, "vec_z2_hex_count.json")
z2_hex_certificate = Solve.hexagon_completeness(
    z2_labels, z2_unit, z2_N, z2_F,
    length(z2_braidings);
    witness = z2_hex_witness)
@assert z2_hex_certificate["certified"] === true
@assert z2_hex_certificate["trust"] == "witnessed"
@assert z2_hex_certificate["replay"]["replayed"] === true
z2_hex_checks = z2_hex_certificate["replay"]["checks"]
@assert z2_hex_checks["toric_route"] ==
        "smith_lattice_index"
@assert z2_hex_checks["toric_point_count"] == 2
@assert z2_hex_checks["complete_integer_relation_basis"] === true
@assert z2_hex_checks["all_character_relations_trivial"] === true
@assert z2_hex_checks[
    "duplicate_character_constants_consistent"] === true
@assert z2_hex_checks["lattice_point_count_exact"] === true

# The Laurent-character route is a theorem-specific exact specialization, not
# a replacement for the general exact ideal. Rebuild this same complete
# Vec(Z2) hexagon system and force the generic Groebner route: its exact
# quotient dimension must agree with both the extracted tables and the Smith
# lattice count.
z2_generic_system = Solve._hexagon_system(
    z2_labels, z2_unit, z2_N, z2_F;
    ordering = :degrevlex)
@assert z2_generic_system != (:trivial,)
z2_generic_ring, _, z2_generic_gens, _, _, _, _, _, _ =
    z2_generic_system
z2_generic_basis = Singular.std(
    Singular.Ideal(z2_generic_ring, z2_generic_gens))
@assert Singular.dimension(z2_generic_basis) == 0
@assert Int(Singular.vdim(z2_generic_basis)) ==
        length(z2_braidings) ==
        z2_hex_checks["toric_point_count"]

# A stored Smith index is only a proposal.  Changing it while leaving the
# complete generator binding untouched must fail exact replay.
z2_tampered_doc = JSON.parsefile(z2_hex_witness)
z2_tampered_doc["analysis"]["lattice_index"] = "3"
z2_tampered_path =
    joinpath(work, "vec_z2_hex_count_tampered.json")
open(z2_tampered_path, "w") do fh
    JSON.print(fh, z2_tampered_doc)
end
z2_tampered_replay = Solve.Witness.replay_hexagon(
    z2_tampered_path,
    z2_labels, z2_unit, z2_N, z2_F)
@assert z2_tampered_replay["replayed"] === false
@assert z2_tampered_replay["checks"][
    "lattice_point_count_exact"] === false
check_replay_progress(
    progress -> Solve.Witness.replay_hexagon(z2_hex_witness, z2_labels, z2_unit, z2_N, z2_F; progress = progress),
    z2_hex_certificate["replay"], ["integer_relations_returned", "smith_returned", "hexagon_witness_returned"])
check_replay_progress(
    progress -> Solve.Witness.replay_hexagon(z2_tampered_path, z2_labels, z2_unit, z2_N, z2_F; progress = progress),
    z2_tampered_replay, ["smith_returned", "hexagon_witness_returned"])

# Emission uses the existing five-coordinate callback; replay forwards its
# two-coordinate events through it, including exact finite-loop counts.
count_events = String[]
@assert Solve.hexagon_completeness(z2_labels, z2_unit, z2_N, z2_F, length(z2_braidings);
    witness = z2_hex_witness,
    progress = (event, _coordinates...; details...) -> push!(count_events, event)) == z2_hex_certificate
@assert all(event in count_events for event in (
    "completeness_system_returned", "completeness_character_analysis_returned", "replay_smith_returned"))
@assert Solve.hexagon_completeness(z2_labels, z2_unit, z2_N, z2_F, length(z2_braidings);
    witness = z2_hex_witness,
    progress = (_args...; _details...) -> error("failed observation")) == z2_hex_certificate

proved = 0
for (k, table) in enumerate(sols)
    path = joinpath(work, "fib_$k.json")
    Solve.emit_spec(labels, unit, Nd, table, path; ring = "fib", cat = string(k))
    verdict = Solve.Verify.verify_fusion_category(path)
    @assert verdict[1] in (:PROVED, :DISPROVED)
    global proved += verdict[1] == :PROVED
end

# Force the Fibonacci F-table past the finite cyclotomic routing window.  The
# complete hexagon solve and its engine-free witness replay must continue over
# the exact embedded primitive field; the conductor route ceiling changes only
# the selected representation, not the scientific domain.
fib_general_F = first(sols)
fib_hexagon_events = String[]
fib_general_braidings = Solve.solve_hexagon(
    labels, unit, Nd, fib_general_F;
    cyclotomic_route_max_conductor = 2,
    progress = (event, _args...; _details...) -> push!(fib_hexagon_events, event))
@assert fib_general_braidings isa Vector
@assert length(fib_general_braidings) == 2
@assert "basis_start" in fib_hexagon_events
@assert !("character_solve_start" in fib_hexagon_events)

# Fib x Fib exposes the R4_006 extraction gap: the full hexagon ideal is
# zero-dimensional but its lex basis need not be one regular chain. Exercise
# all four exact F-factor pairs, the complete R sets, ordinary category
# equations and independent point-count witnesses. No external F/R data or
# new constructor is used by this regression.
let product_labels = ["1", "2", "3", "4"]
    factors = Dict("1" => ("1", "1"), "2" => ("t", "1"),
                   "3" => ("1", "t"), "4" => ("t", "t"))
    product_N = Dict((a, b, c) => 1 for a in product_labels,
        b in product_labels, c in product_labels
        if all(Nc(factors[a][j], factors[b][j], factors[c][j]) for j in 1:2))
    product_Nc(a, b, c) = get(product_N, (a, b, c), 0) > 0
    @assert length(product_N) == 25
    for (ordinal, (left, right)) in enumerate(Iterators.product(sols, sols))
        left_F = first(Solve.Verify.fk_closure(labels, unit, Nc, left))
        right_F = first(Solve.Verify.fk_closure(labels, unit, Nc, right))
        product_F = Dict(key =>
            left_F((factors[a][1] for a in key)...) *
            right_F((factors[a][2] for a in key)...)
            for key in Solve.pentagon_keys(product_labels, unit, product_Nc))
        @assert length(product_F) == 161
        braidings = Solve.solve_hexagon(product_labels, unit, product_N, product_F)
        @assert braidings isa Vector && length(braidings) == 4
        for (index, rtab) in enumerate(braidings)
            @assert length(rtab) == 18
            path = joinpath(work, "fib_product_$(ordinal)_$(index).json")
            Solve.emit_spec(product_labels, unit, product_N, product_F, path; rtab=rtab)
            @assert Solve.Verify.verify_braided(path)[1] == :PROVED
        end
        certificate = Solve.hexagon_completeness(
            product_labels, unit, product_N, product_F, length(braidings);
            witness=joinpath(work, "fib_product_$(ordinal)_count.json"))
        @assert certificate["certified"] === true
        @assert certificate["trust"] == "witnessed"
        @assert certificate["replay"]["replayed"] === true
    end
end

fib_general_witness =
    joinpath(work, "fib_hex_embedded_field.json")
fib_general_certificate = Solve.hexagon_completeness(
    labels, unit, Nd, fib_general_F,
    length(fib_general_braidings);
    cyclotomic_route_max_conductor = 2,
    witness = fib_general_witness)
@assert fib_general_certificate["certified"] === true
@assert fib_general_certificate["trust"] == "witnessed"
@assert fib_general_certificate["replay"]["replayed"] === true
fib_general_doc = JSON.parsefile(
    fib_general_witness)
@assert haskey(
    fib_general_doc["coeff_field"],
    "embedded_primitive")
# Replay reconstructs the field representation declared by the witness.  Its
# validity must not depend on the local cyclotomic fast-route threshold used by
# either the emitter or the replayer.
fib_general_default_replay =
    Solve.Witness.replay_hexagon(
        fib_general_witness,
        labels, unit, Nd, fib_general_F)
@assert fib_general_default_replay[
    "replayed"] === true
@assert fib_general_default_replay[
    "checks"]["binding_coefficient_field"] === true

# The primitive polynomial alone does not license a different embedding.  For
# this Galois quadratic field, the input values belong to the image of either
# embedding, so field-membership alone still passes.  Their power-basis
# coordinates differ, however, and the independently rebuilt complete
# hexagon-generator hash must reject the changed embedding.
fib_general_tampered = deepcopy(fib_general_doc)
@assert Int(fib_general_tampered["coeff_field"][
    "embedded_primitive"]["degree"]) == 2
fib_general_root_index =
    Int(fib_general_tampered["coeff_field"][
        "embedded_primitive"]["root_index"])
fib_general_tampered["coeff_field"][
    "embedded_primitive"]["root_index"] =
        fib_general_root_index == 1 ? 2 : 1
fib_general_tampered_path =
    joinpath(work, "fib_hex_embedded_field_tampered.json")
open(fib_general_tampered_path, "w") do fh
    JSON.print(fh, fib_general_tampered)
end
fib_general_tampered_replay =
    Solve.Witness.replay_hexagon(
        fib_general_tampered_path,
        labels, unit, Nd, fib_general_F)
@assert fib_general_tampered_replay[
    "replayed"] === false
@assert fib_general_tampered_replay[
    "checks"]["binding_coefficient_field"] === true
@assert fib_general_tampered_replay[
    "checks"]["binding_gens_sha256"] === false

accounting = Dict{String,Any}(
    "total" => length(sols), "proved" => proved,
    "disproved" => length(sols) - proved, "unresolved" => 0)

# An engine count is useful slice evidence but cannot establish global gauge coverage.
engine_slice = Solve.pentagon_completeness(labels, unit, Nc, length(sols))
@assert engine_slice["certified"] === true
@assert engine_slice["scope"] == "main_gauge_slice"
@assert engine_slice["trust"] == "engine"
local_only = Solve.certify_positive_coverage(
    labels, unit, Nc, engine_slice, accounting, joinpath(work, "engine_only"))
@assert local_only["certified"] === false
@assert local_only["route"] == "main_slice_only"

# Emit and independently replay the main-slice vdim witness.
proofdir = joinpath(work, "global")
mkpath(proofdir)
slice_path = joinpath(proofdir, "slice_vdim.json")
witnessed_slice = Solve.pentagon_completeness(
    labels, unit, Nc, length(sols); witness = slice_path)
@assert witnessed_slice["trust"] == "witnessed"
@assert witnessed_slice["replay"]["checks"]["standard_monomials"] == length(sols)
check_replay_progress(
    progress -> Solve.Witness.replay_pentagon(slice_path, labels, unit, Nc; progress = progress),
    witnessed_slice["replay"], ["cofactors_returned", "membership_returned", "buchberger_returned"])

# An empty bounded ladder on the nonlocalized route proves nothing and must
# request a child chart. The default M1 route can now prove this same stratum
# empty by an exact localized identity without any bounded-basis trial.
missed = Solve.certify_positive_coverage(
    labels, unit, Nc, witnessed_slice, accounting, proofdir;
    knife_db = (), knife_only = true, strata_gauge = "none")
@assert missed["certified"] === false
@assert missed["route"] == "main_slice_only"
@assert occursin("child chart", missed["reason"])

# The normal bounded ladder closes Fibonacci's one non-M1 pivot-zero stratum.
coverage_cert = Solve.certify_positive_coverage(
    labels, unit, Nc, witnessed_slice, accounting, proofdir)
@assert coverage_cert["certified"] === true
@assert coverage_cert["route"] == "main_slice_plus_empty_pivot_strata"
@assert coverage_cert["slice"]["replay"]["replayed"] === true
strata = coverage_cert["strata"]
@assert strata["pivots"] == strata["m1_pivots"] + strata["strata_pivots"]
@assert strata["strata_pivots"] == 1
@assert all(row["replay"]["replayed"] === true for row in strata["strata"])

# A correct cofactor identity for a different saturation locus proves nothing
# about this category. Keep the historical forged-bubble refusal on a real
# Fibonacci pivot witness, not only on a synthetic polynomial system.
forged_bub = JSON.parsefile(joinpath(work, only(strata["strata"])["witness"]["file"]))
nv = Int(forged_bub["nvars"])
forged_bub["bub"] = [Any["1/1", [i == 1 ? 1 : 0 for i in 1:nv]]]
forged_bub_path = joinpath(work, "forged_bub.json")
open(io -> write(io, Solve.canonical_json(forged_bub)), forged_bub_path, "w")
forged_replay = Solve.Witness.replay_pentagon(forged_bub_path, labels, unit, Nc)
@assert forged_replay["replayed"] === false
@assert forged_replay["checks"]["binding_bub"] === false

# Preserve the retired fixture producer's nonabelian cyclotomic round trip:
# all Ising F solutions, its main slice and every residual pivot stratum,
# followed by the first F parent's complete R domain over Q(zeta_8).
let ilabels = ["1", "psi", "sigma"]
    iN = Dict(("1","1","1")=>1, ("1","psi","psi")=>1, ("1","sigma","sigma")=>1,
              ("psi","1","psi")=>1, ("psi","psi","1")=>1, ("psi","sigma","sigma")=>1,
              ("sigma","1","sigma")=>1, ("sigma","psi","sigma")=>1,
              ("sigma","sigma","1")=>1, ("sigma","sigma","psi")=>1)
    iNc(a, b, c) = get(iN, (a, b, c), 0) > 0
    iout = Solve.solve_pentagon(ilabels, "1", iNc)
    @assert iout isa Solve.PentagonSolved && length(iout.solutions) == 4
    idir = joinpath(work, "ising_roundtrip"); mkpath(idir)
    ipath = joinpath(idir, "slice.json")
    icert = Solve.pentagon_completeness(ilabels, "1", iNc, 4; witness=ipath)
    @assert icert["replay"]["replayed"] === true
    istrata = Solve.pentagon_strata_certificate(ilabels, "1", iNc; witness_dir=idir)
    @assert istrata["certified"] === true
    for row in istrata["strata"]
        @assert Solve.Witness.replay_pentagon(
            joinpath(idir, row["witness"]["file"]), ilabels, "1", iNc)["replayed"] === true
    end
    ih = Solve.solve_hexagon(ilabels, "1", iN, first(iout.solutions))
    @assert ih isa Vector && length(ih) == 4
    ihpath = joinpath(idir, "hexagon.json")
    ihcert = Solve.hexagon_completeness(ilabels, "1", iN, first(iout.solutions), 4; witness=ihpath)
    @assert ihcert["replay"]["replayed"] === true
    @assert JSON.parsefile(ihpath)["coeff_field"] == Dict("cyclotomic"=>8)
    tampered = JSON.parsefile(ipath)
    tampered["claim"]["vdim"] += 1
    bad = joinpath(idir, "tampered_claim.json")
    open(io -> write(io, Solve.canonical_json(tampered)), bad, "w")
    refused = Solve.Witness.replay_pentagon(bad, ilabels, "1", iNc)
    @assert refused["replayed"] === false && refused["checks"]["claim_vdim"] === false
end
fib_cyclotomic = Solve.hexagon_completeness(labels, unit, Nd, first(sols), 2;
    witness=joinpath(work, "fib_hex_cyclotomic.json"))
@assert fib_cyclotomic["replay"]["replayed"] === true
@assert JSON.parsefile(joinpath(work, "fib_hex_cyclotomic.json"))["coeff_field"] == Dict("cyclotomic"=>5)

# The complete full-ideal atlas is an independent route, not an inference from
# the empty-strata fast path.  It localizes every F-block determinant, replays
# every chart count, and proves the rank-deficient residual empty.
atlas_dir = joinpath(work, "full_ideal_atlas")
atlas_keys = Solve.pentagon_keys(labels, unit, Nc)
atlas_units = Solve.m1_unit_keys(atlas_keys)
atlas_complement = [
    i for i in Solve.gauge_fixed_keys(
        atlas_keys, labels, unit, Nc)
    if !(i in atlas_units)]
atlas = Solve.enumerate_full_ideal_child_atlas(
    labels, unit, Nc, atlas_dir;
    preferred_complement = atlas_complement)
@assert atlas isa Solve.FullIdealAtlasSolved
@assert length(atlas.solutions) == length(sols)
@assert length(atlas.origins) == length(atlas.solutions)
# Fibonacci's preferred atlas leaf contains both exact points.  This is the
# regression that requires producer wrappers to derive a separate occurrence
# identity instead of changing the mathematical atlas-origin semantics.
@assert length(unique(atlas.origins)) < length(atlas.origins)
@assert atlas.certificate["algebra_certified"] === true
@assert atlas.certificate["n_full_rank_charts"] == 2
@assert atlas.certificate["n_rank_deficient_residuals"] == 1
@assert atlas.certificate["replay"]["replayed"] === true
@assert all(
    row["replay"]["replayed"] === true
    for row in atlas.certificate["leaves"])
@assert all(
    row["point_count_method"] ==
        "scheme_length_equals_extracted@v1"
    for row in atlas.certificate["leaves"])
@assert only(
    row for row in atlas.certificate["leaves"]
    if row["leaf_id"] == "leaf-000002")["extracted"] == 0
atlas_r4 = Solve.full_ideal_atlas_preferred_r4(atlas)
atlas_preferred_leaf = only(
    row for row in atlas.certificate["leaves"]
    if row["leaf_id"] == "leaf-000001")
@assert atlas_r4["route"] ==
        Solve.FULL_IDEAL_ATLAS_R4_ROUTE
@assert atlas_r4["method"] ==
        Solve.FULL_IDEAL_ATLAS_R4_METHOD
@assert atlas_r4["atlas_leaf_id"] == "leaf-000001"
@assert atlas_r4["dim"] ==
        atlas_preferred_leaf["dimension"]
@assert atlas_r4["vdim"] ==
        atlas_preferred_leaf["vdim"]
@assert atlas_r4["extracted"] ==
        atlas_preferred_leaf["extracted"]
@assert atlas_r4["witness"] ==
        atlas_preferred_leaf["witness"]
@assert atlas_r4["replay"] ==
        atlas_preferred_leaf["replay"]
unreplayed_atlas_certificate = deepcopy(atlas.certificate)
unreplayed_atlas_certificate["replay"]["replayed"] = false
unreplayed_atlas = Solve.FullIdealAtlasSolved(
    atlas.solutions, atlas.origins, unreplayed_atlas_certificate)
unreplayed_r4_rejected = try
    Solve.full_ideal_atlas_preferred_r4(
        unreplayed_atlas)
    false
catch err
    err isa ErrorException
end
@assert unreplayed_r4_rejected === true

# The default child-chart route is an exact algorithm change, not a new
# scientific proposition.  Rebuild every Fibonacci chart and compare its
# stdfglm result against a direct lexicographic standard basis of the same
# complete generator ideal.  Ideal membership, dimension, scheme length, and
# every extracted exact point must agree.  The ordinary atlas replay above
# separately certifies the default route against the independently rebuilt
# full ideal.
atlas_tree = Solve._full_ideal_chart_tree(
    atlas_keys, labels, unit, Nc;
    preferred_complement = atlas_complement)
atlas_determinants = Solve._toric_associator_determinants(
    atlas_keys, labels, unit, Nc)
fglm_routes = Symbol[]
for leaf in atlas_tree.leaves
    system = Solve._full_ideal_chart_system(
        labels, unit, Nc, leaf;
        ordering = :lex,
        determinant_data = atlas_determinants)
    ideal = Singular.Ideal(system.ring, system.generators)
    routed = Solve._full_ideal_lex_groebner(ideal)
    direct = Solve._full_ideal_lex_groebner(
        ideal; method = :direct_lex)
    push!(fglm_routes, routed.route)
    @assert all(
        iszero(Singular.reduce(routed.basis[i], direct.basis))
        for i in 1:Singular.ngens(routed.basis))
    @assert all(
        iszero(Singular.reduce(direct.basis[i], routed.basis))
        for i in 1:Singular.ngens(direct.basis))
    routed_dimension = Int(Singular.dimension(routed.basis))
    direct_dimension = Int(Singular.dimension(direct.basis))
    @assert routed_dimension == direct_dimension
    if routed_dimension == 0
        @assert Int(Singular.vdim(routed.basis)) ==
                Int(Singular.vdim(direct.basis))
        routed_points = Solve.solutions_from_gb(
            routed.basis, system.total_nvars)
        routed_points === nothing &&
            (routed_points = Solve.solutions_via_triang(
                routed.basis, system.total_nvars))
        direct_points = Solve.solutions_from_gb(
            direct.basis, system.total_nvars)
        direct_points === nothing &&
            (direct_points = Solve.solutions_via_triang(
                direct.basis, system.total_nvars))
        @assert routed_points !== nothing
        @assert direct_points !== nothing
        routed_points = Solve._dedup_assignments(
            routed_points, system.total_nvars)
        direct_points = Solve._dedup_assignments(
            direct_points, system.total_nvars)
        @assert length(routed_points) == length(direct_points)
        @assert all(
            any(
                all(
                    get(routed_point, i, Solve.QQBAR(0)) ==
                    get(direct_point, i, Solve.QQBAR(0))
                    for i in 1:system.total_nvars)
                for direct_point in direct_points)
            for routed_point in routed_points)
    end
end
@assert :stdfglm in fglm_routes
invalid_method_system = Solve._full_ideal_chart_system(
    labels, unit, Nc, first(atlas_tree.leaves);
    ordering = :lex,
    determinant_data = atlas_determinants)
invalid_method_rejected = try
    Solve._full_ideal_lex_groebner(
        Singular.Ideal(
            invalid_method_system.ring,
            invalid_method_system.generators);
        method = :bounded_or_truncated)
    false
catch err
    err isa ErrorException
end
@assert invalid_method_rejected === true

# stdfglm is a zero-dimensional route.  A positive-dimensional complete
# ideal must fall through to direct lex and retain its true dimension rather
# than becoming empty, truncated, or operationally rejected.
positive_dim_ring, positive_dim_vars =
    Singular.polynomial_ring(
        Singular.QQ, ["x", "y"]; ordering = :lex)
positive_dim_result = Solve._full_ideal_lex_groebner(
    Singular.Ideal(positive_dim_ring, [positive_dim_vars[1]]))
@assert positive_dim_result.route == :direct_lex_fallback
@assert Int(Singular.dimension(positive_dim_result.basis)) == 1

atlas_quotient = GaugeClasses.classify_orbits(
    atlas.solutions,
    Solve.pentagon_keys(labels, unit, Nc),
    labels, unit, Nd)
@assert atlas_quotient["certified"] === true
@assert atlas_quotient["membership_replay"]["replayed"] === true
@assert length(atlas_quotient["membership_witnesses"]) ==
        length(atlas_quotient["classes"]) *
        length(atlas_quotient["automorphisms"])

# The tensor-unit category has no nontrivial F or R coordinates. Its one
# fusion parent and one braided parent must nevertheless form one exact orbit;
# an empty coordinate set is a complete mathematical object, not an invalid
# matrix slice.
rank_one_labels = ["1"]
rank_one_Nd = Dict(
    ("1", "1", "1") => 1)
rank_one_fkeys = NTuple{6,String}[]
rank_one_rkeys = NTuple{3,String}[]
rank_one_F =
    Dict{NTuple{6,String},typeof(Solve.QQBAR(1))}()
rank_one_R =
    Dict{NTuple{3,String},typeof(Solve.QQBAR(1))}()
rank_one_f_quotient =
    GaugeClasses.classify_orbits(
        [rank_one_F], rank_one_fkeys,
        rank_one_labels, "1", rank_one_Nd)
@assert rank_one_f_quotient["certified"] === true
@assert rank_one_f_quotient["classes"] == [[1]]
@assert rank_one_f_quotient["orbits"] == [[1]]
@assert rank_one_f_quotient[
            "membership_replay"]["replayed"] === true
rank_one_braided_quotient =
    GaugeClasses.classify_braided_orbits(
        [(rank_one_F, rank_one_R)],
        rank_one_fkeys, rank_one_rkeys,
        rank_one_labels, "1", rank_one_Nd)
@assert rank_one_braided_quotient["certified"] === true
@assert rank_one_braided_quotient["classes"] == [[1]]
@assert rank_one_braided_quotient["orbits"] == [[1]]
@assert rank_one_braided_quotient[
            "membership_replay"]["replayed"] === true

# Cover and localization metadata are theorem scope, not advisory labels.
tampered_atlas = deepcopy(atlas.certificate)
tampered_atlas["leaves"][2]["zero_indices"] = Int[]
tampered_atlas_replay =
    Solve.replay_full_ideal_child_atlas(
        tampered_atlas, labels, unit, Nc, atlas_dir)
@assert tampered_atlas_replay["replayed"] === false
@assert tampered_atlas_replay["checks"][
            "binding_leaf_metadata"] === false
tampered_point_count_model = deepcopy(atlas.certificate)
tampered_point_count_model["point_count_model"] =
    "scheme_length_is_point_count"
tampered_point_count_model_replay =
    Solve.replay_full_ideal_child_atlas(
        tampered_point_count_model,
        labels, unit, Nc, atlas_dir)
@assert tampered_point_count_model_replay["replayed"] === false
@assert tampered_point_count_model_replay["checks"][
            "binding_point_count_model"] === false
first_leaf_path = joinpath(
    atlas_dir,
    basename(String(
        atlas.certificate["leaves"][1]["witness"]["file"])))
@assert Solve.Witness.file_sha256(first_leaf_path) ==
        atlas.certificate["leaves"][1]["witness"]["sha256"]
tampered_leaf_reference = deepcopy(atlas.certificate)
tampered_leaf_reference["leaves"][1]["witness"]["sha256"] =
    repeat("0", 64)
tampered_leaf_reference_replay =
    Solve.replay_full_ideal_child_atlas(
        tampered_leaf_reference,
        labels, unit, Nc, atlas_dir)
@assert tampered_leaf_reference_replay["replayed"] === false

tampered_leaf_doc = JSON.parsefile(first_leaf_path)
tampered_leaf_doc["context"]["determinant_count"] =
    Int(tampered_leaf_doc["context"]["determinant_count"]) + 1
tampered_leaf_path =
    joinpath(atlas_dir, "tampered_leaf_vdim.json")
open(tampered_leaf_path, "w") do fh
    write(fh, Solve.canonical_json(tampered_leaf_doc))
end
tampered_leaf_replay = Solve.Witness.replay_pentagon(
    tampered_leaf_path, labels, unit, Nc)
@assert tampered_leaf_replay["replayed"] === false
@assert tampered_leaf_replay["checks"][
            "binding_determinants"] === false

# Hash equality and the reference's declared kind do not authorize an unknown
# claim kind inside the witness.  The mathematical replay must reject it even
# when the tampered bytes are rehashed exactly.
unknown_kind_doc = JSON.parsefile(first_leaf_path)
unknown_kind_doc["claim"]["kind"] = "future_or_tampered_claim"
unknown_kind_path =
    joinpath(atlas_dir, "unknown_kind_leaf_vdim.json")
open(unknown_kind_path, "w") do fh
    write(fh, Solve.canonical_json(unknown_kind_doc))
end
unknown_kind_atlas = deepcopy(atlas.certificate)
unknown_kind_atlas["leaves"][1]["witness"]["file"] =
    joinpath(basename(atlas_dir), basename(unknown_kind_path))
unknown_kind_atlas["leaves"][1]["witness"]["sha256"] =
    Solve.Witness.file_sha256(unknown_kind_path)
unknown_kind_replay = Solve.replay_full_ideal_child_atlas(
    unknown_kind_atlas, labels, unit, Nc, atlas_dir)
@assert unknown_kind_replay["replayed"] === false

# No current corpus object supplies a genuinely surviving lower chart, so use
# an exact constructed regression.  The rank-one torus has two coordinates
# with the same character, the full ideal is <x*y>, and x+y is localized:
#
#   x != 0 -> x=1, y=0       (preferred chart)
#   x  = 0, y != 0 -> y=1    (surviving child chart)
#   x  = y = 0               (empty residual because x+y != 0).
#
# All three leaf counts are emitted by Singular and independently replayed
# with SparsePolys.  The two surviving points have different gauge-invariant
# zero patterns, while the exact coordinate-swap automorphism exchanges them;
# this is the minimal cross-chart quotient regression.
toy_weights = Nemo.zero_matrix(Nemo.ZZ, 2, 1)
toy_weights[1, 1] = 1
toy_weights[2, 1] = 1
toy_tree = Solve._character_chart_tree(
    toy_weights, Int[], [1, 2])
@assert [leaf["kind"] for leaf in toy_tree.leaves] ==
        ["full_rank", "full_rank", "rank_deficient"]
@assert toy_tree.leaves[2]["zero_indices"] == [1]
@assert toy_tree.leaves[2]["fixed_indices"] == [2]
toy_counts = Int[]
toy_points = Vector{Vector{Nemo.QQBarFieldElem}}()
for leaf in toy_tree.leaves
    Rtoy, toy_vars = Singular.polynomial_ring(
        Singular.QQ, ["x", "y", "z"]; ordering = :lex)
    toy_gens = typeof(zero(Rtoy))[
        toy_vars[1] * toy_vars[2]]
    append!(
        toy_gens,
        [toy_vars[i] - one(Rtoy)
         for i in Int.(leaf["fixed_indices"])])
    append!(
        toy_gens,
        [toy_vars[i] for i in Int.(leaf["zero_indices"])])
    push!(
        toy_gens,
        toy_vars[3] * (toy_vars[1] + toy_vars[2]) -
            one(Rtoy))
    Gtoy = Singular.std(Singular.Ideal(Rtoy, toy_gens))
    dtoy = Int(Singular.dimension(Gtoy))
    @assert dtoy in (-1, 0)
    vtoy = dtoy == -1 ? 0 : Int(Singular.vdim(Gtoy))
    push!(toy_counts, vtoy)
    if dtoy == 0
        extracted = Solve.solutions_from_gb(Gtoy, 3)
        extracted === nothing &&
            (extracted = Solve.solutions_via_triang(Gtoy, 3))
        @assert extracted !== nothing
        @assert length(extracted) == vtoy
        append!(
            toy_points,
            [[get(point, 1, Solve.QQBAR(0)),
              get(point, 2, Solve.QQBAR(0))]
             for point in extracted])
    end
    toy_path = joinpath(
        work, "toy_$(leaf["leaf_id"]).json")
    Solve.Witness.emit_gb(
        toy_path, Rtoy, toy_gens,
        Dict{String,Any}("vdim" => vtoy);
        ordering = :lex,
        system = "toy_full_ideal_chart")
    Ttoy = Rational{BigInt}
    sparse_vars = [
        spvar(3, i, one(Ttoy)) for i in 1:3]
    sparse_gens = SPoly{Ttoy}[
        sparse_vars[1] * sparse_vars[2]]
    append!(
        sparse_gens,
        [sparse_vars[i] - spconst(3, one(Ttoy))
         for i in Int.(leaf["fixed_indices"])])
    append!(
        sparse_gens,
        [sparse_vars[i]
         for i in Int.(leaf["zero_indices"])])
    push!(
        sparse_gens,
        sparse_vars[3] *
            (sparse_vars[1] + sparse_vars[2]) -
        spconst(3, one(Ttoy)))
    toy_doc = JSON.parsefile(toy_path)
    toy_replay = Solve.Witness._replay(
        toy_doc, sparse_gens, nothing)
    @assert toy_replay["replayed"] === true
    @assert toy_replay["checks"]["standard_monomials"] ==
            vtoy
end
@assert toy_counts == [1, 1, 0]
@assert toy_points == [
    [Solve.QQBAR(1), Solve.QQBAR(0)],
    [Solve.QQBAR(0), Solve.QQBAR(1)]]
toy_cache = Dict{Any,Any}()
toy_signatures = [
    GaugeClasses._value_signature(
        point, toy_weights, toy_cache)
    for point in toy_points]
@assert toy_signatures[1] != toy_signatures[2]
@assert GaugeClasses._value_signature(
            reverse(toy_points[1]),
            toy_weights, toy_cache) ==
        toy_signatures[2]
toy_labels = ["1", "x", "y"]
toy_keys = NTuple{6,String}[
    ("x", "x", "x", "x", "x", "x"),
    ("y", "y", "y", "y", "y", "y")]
toy_tables = [
    Dict(
        toy_keys[1] => Solve.QQBAR(1),
        toy_keys[2] => Solve.QQBAR(0)),
    Dict(
        toy_keys[1] => Solve.QQBAR(0),
        toy_keys[2] => Solve.QQBAR(1))]
toy_quotient = GaugeClasses.classify_orbits(
    toy_tables, toy_keys, toy_labels, "1",
    Dict{Tuple{String,String,String},Int}())
# These two coordinates form a useful abstract torus-action control, but the
# empty tensor above is not a based ring and `toy_keys` are not a complete
# F-coordinate universe derived from N.  The scientific parent-quotient API
# must therefore refuse to certify it.  The generic exact-signature behavior
# is tested immediately above; real complete quotient/replay paths are tested
# by the atlas and rank-one controls.
@assert toy_quotient["certified"] === false
@assert occursin(
    "complete scalar coordinate universe",
    toy_quotient["reason"])

# The cost-aware C4 chart must preserve the positive branch too: select its
# complement from exact zero-stratum candidates, enumerate the same F-symbol
# points on that slice, replay the vdim witness, and close global coverage with
# the same complement and candidate handoff.
cost_env = ("AUTOTQFT_PENTAGON_PRESOLVE",
            "AUTOTQFT_C4_CERTIFICATE_FIRST",
            "AUTOTQFT_C4_GAUGE_BASIS",
            "AUTOTQFT_C4_GAUGE_COMPLEMENT")
saved_cost_env = Dict(k => get(ENV, k, nothing) for k in cost_env)
try
    ENV["AUTOTQFT_PENTAGON_PRESOLVE"] = "1"
    ENV["AUTOTQFT_C4_CERTIFICATE_FIRST"] = "1"
    ENV["AUTOTQFT_C4_GAUGE_BASIS"] = "cost_aware"
    delete!(ENV, "AUTOTQFT_C4_GAUGE_COMPLEMENT")
    cost_outcome = Solve.solve_pentagon(labels, unit, Nc)
    @assert cost_outcome isa Solve.PentagonSolved
    @assert length(cost_outcome.solutions) == length(sols)
    @assert cost_outcome.proof_context[:gauge_basis_source] == "cost_aware"
    cost_dir = joinpath(work, "cost_aware_global")
    mkpath(cost_dir)
    cost_slice = Solve.pentagon_completeness(
        labels, unit, Nc, length(cost_outcome.solutions);
        witness = joinpath(cost_dir, "slice_vdim.json"),
        proof_context = cost_outcome.proof_context)
    @assert cost_slice["trust"] == "witnessed"
    cost_proved = 0
    for (k, ft) in enumerate(cost_outcome.solutions)
        path = joinpath(cost_dir, "cost_solution_$k.json")
        Solve.emit_spec(labels, unit, Nd, ft, path; ring = "fib", cat = "cost_$k")
        verdict = Solve.Verify.verify_fusion_category(path)
        cost_proved += verdict[1] == :PROVED
    end
    cost_accounting = Dict{String,Any}(
        "total" => length(cost_outcome.solutions),
        "proved" => cost_proved,
        "disproved" => length(cost_outcome.solutions) - cost_proved,
        "unresolved" => 0)
    @assert cost_accounting["proved"] == cost_accounting["total"]
    cost_coverage = Solve.certify_positive_coverage(
        labels, unit, Nc, cost_slice, cost_accounting, cost_dir;
        proof_context = cost_outcome.proof_context)
    @assert cost_coverage["certified"] === true
    @assert cost_coverage["strata"]["gauge_complement_indices"] ==
            cost_outcome.proof_context[:gauge_complement]
    @assert all(row["replay"]["replayed"] === true
                for row in cost_coverage["strata"]["strata"])
finally
    for k in cost_env
        saved_cost_env[k] === nothing ?
            delete!(ENV, k) : (ENV[k] = saved_cost_env[k])
    end
end

# Nonterminal point accounting blocks the global quantifier even when all algebraic witnesses exist.
unresolved = Dict{String,Any}(
    "total" => length(sols), "proved" => proved - 1,
    "disproved" => length(sols) - proved, "unresolved" => 1)
blocked = Solve.certify_positive_coverage(
    labels, unit, Nc, witnessed_slice, unresolved, proofdir)
@assert blocked["certified"] === false
@assert occursin("terminal", blocked["reason"])

# Presolve-localized positive completeness: this rank-3 example has an intermediate elimination
# in which an M1 coordinate is represented by a non-monomial expression.  The final all-M1 open
# set must nevertheless be reconstructed from the trace, encoded by sparse Rabinowitsch factors,
# counted, and replayed without trusting Singular.
rank3_labels = ["1", "2", "3"]
rank3_N = Dict(
    ("1", "1", "1") => 1,
    ("1", "2", "2") => 1,
    ("1", "3", "3") => 1,
    ("2", "1", "2") => 1,
    ("2", "2", "1") => 1,
    ("2", "3", "3") => 1,
    ("3", "1", "3") => 1,
    ("3", "2", "3") => 1,
    ("3", "3", "1") => 1,
    ("3", "3", "2") => 1,
)
rank3_Nc(a, b, c) = get(rank3_N, (a, b, c), 0) > 0
presolve_env = ("AUTOTQFT_PENTAGON_PRESOLVE", "AUTOTQFT_PRESOLVE_BUDGET")
saved_env = Dict(k => get(ENV, k, nothing) for k in presolve_env)
try
    ENV["AUTOTQFT_PENTAGON_PRESOLVE"] = "1"
    ENV["AUTOTQFT_PRESOLVE_BUDGET"] = "Inf"
    localized_outcome = Solve.solve_pentagon(rank3_labels, "1", rank3_Nc)
    @assert localized_outcome isa Solve.PentagonSolved
    @assert localized_outcome.proof_context[:kind] == :localized_positive
    localized_path = joinpath(work, "localized_vdim.json")
    localized_cert = Solve.pentagon_completeness(
        rank3_labels, "1", rank3_Nc, length(localized_outcome.solutions);
        witness = localized_path,
        proof_context = localized_outcome.proof_context)
    @assert localized_cert["certified"] === true
    @assert localized_cert["trust"] == "witnessed"
    @assert localized_cert["localization"]["scope"] == "all_m1_1x1_nonzero"
    # The number of variables eliminated is an implementation outcome, not a
    # scientific invariant.  Require a genuine nonempty reduction and let the
    # independently replayed complete generator/localization binding below
    # certify whichever exact presolve trace the selected implementation made.
    reduced_nvars = localized_cert["localization"]["reduced_nvars"]
    @assert 0 < reduced_nvars < length(
        Solve.pentagon_keys(rank3_labels, "1", rank3_Nc))
    @assert localized_cert["localization"]["factor_count"] == 1
    @assert localized_cert["replay"]["checks"]["binding_localization_factors"] === true

    # The factor count is independently derived, not trusted metadata.
    tampered = JSON.parsefile(localized_path)
    tampered["context"]["localization_factor_count"] =
        Int(tampered["context"]["localization_factor_count"]) + 1
    tampered_path = joinpath(work, "localized_vdim_tampered.json")
    open(tampered_path, "w") do fh
        write(fh, Solve.canonical_json(tampered))
    end
    tampered_replay = Solve.Witness.replay_pentagon(
        tampered_path, rank3_labels, "1", rank3_Nc)
    @assert tampered_replay["replayed"] === false
    @assert tampered_replay["checks"]["binding_localization_factors"] === false
finally
    for k in presolve_env
        saved_env[k] === nothing ? delete!(ENV, k) : (ENV[k] = saved_env[k])
    end
end

println("POSITIVE COMPLETENESS TEST: ALL PASS")
