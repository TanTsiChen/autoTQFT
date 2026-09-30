#!/usr/bin/env julia
# C4 no-completion admission regression:
#   engine empty != theorem;
#   plain gauge-slice EMPTY + complete strata -> globally replayed NOCAT;
#   localized EMPTY additionally replays every presolve elimination and binds the reduced ideal;
#   a tampered trace is rejected.
include(joinpath(@__DIR__, "src", "Solve.jl"))
using .Solve
import JSON, SHA, Singular

# The four polynomial representations share byte framing, not equation
# construction. Check the complete stream against a literal independent
# oracle, including an empty polynomial, variable 11, nonintegral coefficients
# and a numerator larger than machine integers.
let W = Solve.Witness, Q = Rational{BigInt}
    R, variables = Singular.polynomial_ring(
        Singular.QQ, ["stream_$i" for i in 1:11]; ordering = :degrevlex)
    large = (big(2)^120 + 1) // big(11)
    p = -R(3//7) + R(large)*variables[2]^3 + R(5//2)*variables[1]^2*variables[11]
    native = [zero(R), p]
    conv, T = W._convT(nothing)
    dense = [W.sing2sp(g, 11, conv, T) for g in native]
    laurent = W._sp_to_lpoly.(dense)
    sparse = [g.terms for g in laurent]
    q = string(numerator(large), "/", denominator(large))
    stream = "autotqft-gens-sparse-stream@v1\nG2\nT0\nT3\n" *
        "C6:\"-3/7\"M0\nC$(length(q)+2):\"$q\"M1,2:3\n" *
        "C5:\"5/2\"M2,1:2,11:1\n"
    expected = SHA.bytes2hex(SHA.sha256(stream))
    @assert W.gens_sha(dense; encoding = "sparse_stream@v1") == expected
    @assert W.singular_gens_sha(native, conv) == expected
    @assert W.gens_sha(laurent) == expected
    @assert W._sparse_stream_generators_sha(sparse, identity) == expected
    @assert W.gens_sha(reverse(laurent)) != expected
    @assert W.gens_sha(laurent[2:2]) != expected # The zero generator is counted.
    changed = deepcopy(laurent)
    changed[2].terms[W.LMono([(2, 3)])] += one(Q)
    @assert W.gens_sha(changed) != expected
    empty_expected = SHA.bytes2hex(SHA.sha256("autotqft-gens-sparse-stream@v1\nG0\n"))
    @assert W.gens_sha(dense[1:0]; encoding = "sparse_stream@v1") == empty_expected
    @assert W.singular_gens_sha(native[1:0], conv) == empty_expected
    @assert W.gens_sha(laurent[1:0]) == empty_expected
    @assert W._sparse_stream_generators_sha(sparse[1:0], identity) == empty_expected
end
println("WITNESS_CANONICAL_STREAM_PASS"); flush(stdout)

# KB/spine payloads do not retain a surrounding spec envelope. Their reader
# must distinguish legacy selectors from the proposed exact-root value shape
# without sending the latter back through ComplexF64.
exact_root_payload = Dict(
    "coeffs" => [1, 0, 1],
    "root_order" => "real_imag_lex_exact@v1",
    "root_index" => 1)
@assert Solve.Verify.rebuild_algnum(exact_root_payload)^2 == -1

# Toric scalar-deduplication keys preserve the complete exact normalized term
# stream while keeping one runtime type even for very large determinants.
signature_poly = Solve.Presolve.sp_from_sparse_terms([
    ([1, 0], 2 // 3), ([0, 1], -4 // 5)])
signature_scaled = Solve.Presolve.sp_from_sparse_terms([
    ([1, 0], -14 // 3), ([0, 1], 28 // 5)])
signature_distinct = Solve.Presolve.sp_from_sparse_terms([
    ([1, 0], 2 // 3), ([0, 1], -4 // 7)])
signature = Solve._toric_generator_signature(signature_poly)
@assert signature isa String
@assert signature == Solve._toric_generator_signature(signature_scaled)
@assert signature != Solve._toric_generator_signature(signature_distinct)
@assert Solve._sparse_poly_signature(signature_poly) ==
        Solve._sparse_poly_signature(copy(signature_poly))
@assert Solve._sparse_poly_signature(signature_poly) !=
        Solve._sparse_poly_signature(signature_distinct)
@assert length(Solve._toric_compact_localized_generators(
    [signature_poly, signature_scaled, signature_distinct], Set{Int}())) == 2
signature_generators = [
    signature_poly, signature_scaled, signature_distinct]
materialized_toric_sha = SHA.bytes2hex(SHA.sha256(Solve.canonical_json([
    Solve.Witness._toric_sparse_poly_document(p)
    for p in signature_generators])))
@assert Solve.Witness._toric_sparse_generators_sha(
            signature_generators) ==
        materialized_toric_sha
dedup_system = Solve._c4_reduced_singular_system(
    [signature_poly, signature_scaled, signature_distinct],
    [1, 2], Set{Int}(); ordering = :degrevlex)
@assert length(dedup_system.generators) == 3
@assert length(dedup_system.solver_generators) == 2
@assert dedup_system.solver_indices == [1, 3]

# The all-M1 Rabinowitsch presentation may divide a generator only by common
# content supported on independently propagated units.  Scalar duplicates are
# then exact ideal duplicates.  Historical presentation bytes remain available
# through the explicit none@v1 mode.
unit_factored = Solve.Presolve.SP(
    Solve.Presolve.SM([(1, 1)]) => -one(Solve.Presolve.Q),
    Solve.Presolve.SM([(1, 1), (2, 1)]) => one(Solve.Presolve.Q))
unit_factored_scaled = Solve.Presolve.SP(
    copy(monomial) => 7 * coefficient
    for (monomial, coefficient) in unit_factored)
unit_independent = Solve.Presolve.SP(
    Solve.Presolve.SM() => -one(Solve.Presolve.Q),
    Solve.Presolve.SM([(2, 2)]) => one(Solve.Presolve.Q))
localized_historical = Solve._localized_presolve_system(
    [unit_factored, unit_factored_scaled, unit_independent],
    Any[], [1, 2], 2, Set([1]);
    generator_normalization = "none@v1")
localized_normalized = Solve._localized_presolve_system(
    [unit_factored, unit_factored_scaled, unit_independent],
    Any[], [1, 2], 2, Set([1]);
    generator_normalization =
        "m1_unit_content_scalar_dedup@v1")
@assert localized_historical.generator_normalization == "none@v1"
@assert localized_normalized.generator_normalization ==
        "m1_unit_content_scalar_dedup@v1"
@assert Solve._c4_basis_strategy(
    Solve.C4_LOCALIZED_M1_STRATEGY) == "std"
@assert Solve._c4_basis_strategy("std") == "std"
normalization_rejected = try
    Solve._localized_presolve_system(
        [unit_independent], Any[], [1, 2], 2, Set([1]);
        generator_normalization = "unknown@v1")
    false
catch
    true
end
@assert normalization_rejected
@assert length(localized_historical.gens) == 4
@assert length(localized_normalized.gens) == 3
localized_shape = Solve._c4_singular_presentation_shape(
    localized_normalized.gens)
@assert localized_shape == (
    generators = 3, variables = 3, terms = 6,
    min_terms = 2, max_terms = 2,
    max_monomial_degree = 2, total_monomial_degree = 5)
localized_shape_message = Solve._c4_exact_gb_progress_message(
    "presentation_ready", 0, 0, 0, localized_shape.generators;
    presentation_generator_count = localized_shape.generators,
    presentation_variable_count = localized_shape.variables,
    presentation_term_count = localized_shape.terms,
    presentation_min_terms = localized_shape.min_terms,
    presentation_max_terms = localized_shape.max_terms,
    presentation_max_monomial_degree =
        localized_shape.max_monomial_degree,
    presentation_total_monomial_degree =
        localized_shape.total_monomial_degree)
@assert occursin("presentation_generators=3", localized_shape_message)
@assert occursin("presentation_variables=3", localized_shape_message)
@assert occursin("presentation_terms=6", localized_shape_message)
@assert occursin("presentation_term_range=2-2", localized_shape_message)
@assert occursin("presentation_max_degree=2", localized_shape_message)
@assert occursin("presentation_total_degree=5", localized_shape_message)
historical_localized_context =
    Solve.Witness._localized_rabinowitsch_context(
        Any[], [1, 2], Set([1]);
        original_nvars = 2,
        gauge_fixed = false,
        reduced_nvars = 2,
        localization_factor_count = 0,
        anchor = false)
@assert !haskey(
    historical_localized_context, "generator_normalization")
@assert Singular.dimension(Singular.std(Singular.Ideal(
            localized_historical.ring,
            localized_historical.gens))) ==
        Singular.dimension(Singular.std(Singular.Ideal(
            localized_normalized.ring,
            localized_normalized.gens)))
independent_unit_factored =
    Solve.Witness._lterm(
        2, [(1, 1), (2, 1)], one(Rational{BigInt})) -
    Solve.Witness._lterm(
        2, [(1, 1)], one(Rational{BigInt}))
independent_unit_independent =
    Solve.Witness._lterm(
        2, [(2, 2)], one(Rational{BigInt})) -
    Solve.Witness._lconst(2, one(Rational{BigInt}))
@assert length(Solve.Witness._localized_compact_generators(
    [independent_unit_factored,
     Solve.Witness._lconst(2, Rational{BigInt}(7)) *
        independent_unit_factored,
     independent_unit_independent], Set([1]))) == 2

# Dividing a common unit monomial may change the sparse term order.  The
# independent replay signature therefore normalizes the scalar only after
# unit-content removal; opposite scalar representatives must still deduplicate.
ordering_probe =
    Solve.Witness._lterm(
        5, [(1, 1), (3, 1)], one(Rational{BigInt})) -
    Solve.Witness._lterm(
        5, [(3, 1), (4, 1), (5, 3)], one(Rational{BigInt}))
ordering_probe_negative = -ordering_probe
@assert length(Solve.Witness._localized_compact_generators(
    [ordering_probe, ordering_probe_negative], Set([3]))) == 1

# Full-ideal unit implications preserve schemes, not just zero sets.
# Producer sparse polynomials and the independent Laurent replay must infer
# the same units without sharing a normalization or closure implementation.
let
    P, W = Solve.Presolve, Solve.Witness
    large = P.SP(P.SM([(1,i)]) => P.Q(i+1) for i in 0:1023 if i > 0)
    large_replay = W._presolve_to_lpoly(large, 3)
    @assert W._localized_generator_signature(large_replay) isa String
    @assert W._localized_generator_signature(large_replay) ==
        W._localized_generator_signature(W._lconst(3, P.Q(-7)) * large_replay)
    ring, (x, y, z) = Singular.polynomial_ring(
        Singular.QQ, ["x", "y", "z"]; ordering=:degrevlex)
    sparse(p) = P.sp_from_sparse_terms(zip(
        Singular.exponent_vectors(p),
        (P.Q(Singular.QQ(c)) for c in Singular.coefficients(p))))
    cases = [
        ([x*y], Set{Int}()),
        ([x^2, y, z], Set{Int}()),
        ([x-y, y-z], Set{Int}()),
        ([x*y, y-1], Set([2])),
        ([x^2-1, x*y^2, z], Set([1])),
        ([x*y-1, x], Set([1,2])),
        ([2*x*y+3*z, z^2-5], Set([1,2,3])),
        ([x*y+x, y^2-1], Set([2])),
        ([x+y+1], Set{Int}()),
        ([x*y*z-1, 7*x*y^2*z^3*(x+y), -2*x^2*y*z*(x+y)], Set([1,2,3])),
    ]
    polynomial_cases = vcat(cases, [
        ([1-x-x^2*z^2], Set([1])),
        ([1-x-x^2*z^2, x-y^2], Set([1,2])),
        ([1-x-x^2*z^2, x*y^2, z], Set([1])),
        ([x*y+x*z+1, x*z^2], Set([1])),
        ([x^2*y+x*z+1], Set([1])),
        ([x+y+z], Set{Int}()),
        ([x*y+x*z+z], Set{Int}()),
        ([x+x^2*z^2], Set{Int}()),
    ])
    for (binomial_only, selected) in ((true, cases), (false, polynomial_cases)),
            (native, expected_units) in selected
        full = sparse.(native)
        original = deepcopy(full)
        units = Solve._localized_quotient_units(full; binomial_only=binomial_only)
        replay = [W._presolve_to_lpoly(p, 3) for p in full]
        @assert units == expected_units ==
            W._localized_quotient_units(replay; binomial_only=binomial_only)
        @assert Solve._localized_quotient_units(reverse(full);
            binomial_only=binomial_only) == units
        normalized = Solve._toric_compact_localized_generators(full, units)
        independent = W._localized_compact_generators(replay, expected_units)
        @assert normalized == W._lpoly_to_presolve.(independent)
        @assert full == original
        after = [Solve._singular_sparse_poly(ring, p, 3) for p in normalized]
        before_basis = Singular.std(Singular.Ideal(ring, native))
        after_basis = Singular.std(Singular.Ideal(ring, after))
        # Bidirectional membership, not only equality of dimensions or radicals.
        @assert all(iszero(Singular.reduce(p, before_basis)) for p in after)
        @assert all(iszero(Singular.reduce(p, after_basis)) for p in native)
        @assert Singular.vdim(before_basis) == Singular.vdim(after_basis)
    end
    # Nilpotent y survives division by the genuinely invertible x.
    @assert Singular.vdim(Singular.std(Singular.Ideal(
        ring, [x^2-1, x*y^2, z]))) == 4
    @assert Singular.vdim(Singular.std(Singular.Ideal(
        ring, [1-x-x^2*z^2, x*y^2, z]))) == 2
    # The longer relation must not silently widen the persisted binomial mode.
    @assert isempty(Solve._localized_quotient_units(sparse.([1-x-x^2*z^2])))
    # Without an inverse relation, x*y=0 retains its x=0 component.
    @assert length(Solve._toric_compact_localized_generators(
        sparse.([x*y]), Solve._localized_quotient_units(sparse.([x*y])))[1]) == 1
    malformed = P.SP(P.SM([(1,-1)]) => P.Q(1), P.SM() => P.Q(-1))
    for binomial_only in (true, false), thunk in (
        () -> Solve._localized_quotient_units([malformed]; binomial_only=binomial_only),
        () -> W._localized_quotient_units([W._presolve_to_lpoly(malformed, 3)];
            binomial_only=binomial_only))
        rejected = try; thunk(); false; catch; true; end
        @assert rejected
    end
    # Public presentation assembly retains the same inverse variables.
    transformed = Solve._localized_presolve_system(
        sparse.([x*y, y-1]), Any[], [1,2,3], 3, Set([2]);
        generator_normalization="binomial_unit_content_scalar_dedup@v1")
    historical = Solve._localized_presolve_system(
        sparse.([x*y, y-1]), Any[], [1,2,3], 3, Set([2]);
        generator_normalization="m1_unit_content_scalar_dedup@v1")
    @assert length(transformed.vars) == length(historical.vars)
    @assert transformed.factor_count == historical.factor_count
    polynomial = Solve._localized_presolve_system(
        sparse.([1-x-x^2*z^2, x*y^2, z]), Any[], [1,2,3], 3, Set{Int}();
        generator_normalization="polynomial_unit_content_scalar_dedup@v1")
    @assert length(polynomial.vars) == 3 && polynomial.factor_count == 0
    @assert polynomial.vars[2]^2 in polynomial.gens
end
println("C4_QUOTIENT_UNIT_CONTROLS_PASS"); flush(stdout)

# Reversible proposer compression starts from the FULL inverse-backed ideal.
# Independently replay every pivot and every generator, including nonreduced
# controls. A small quotient dimension is not a replacement for this replay.
let P = Solve.Presolve, W = Solve.Witness
    ring, (x, y, z) = Singular.polynomial_ring(
        Singular.QQ, ["x", "y", "z"]; ordering=:degrevlex)
    sparse(p) = P.sp_from_sparse_terms(zip(Singular.exponent_vectors(p),
        (P.Q(Singular.QQ(c)) for c in Singular.coefficients(p))))
    for native in ([x*y-1, y*z-1, z^2-z-1],
                   [x*y-1, x*z^2, y-1], [x^2, y-1, z],
                   [1-x-x^2*z^2, x*y^2, z], [x*y-1, x])
        full = sparse.(native)
        input = (ring=ring, vars=[x,y,z], gens=native)
        reduction = Solve._localized_reversible_presolve(input)
        @assert reduction !== nothing && sparse.(native) == full
        current = Union{Nothing,W.LPoly{P.Q}}[
            W._presolve_to_lpoly(p, 3) for p in full]
        units = W._localized_quotient_units(current; binomial_only=false)
        @assert units == reduction.units
        occurrence = [Set{Int}() for _ in 1:3]
        W._trace_replay_rebuild_occurrence!(occurrence, current)
        for (variable, expression) in reduction.trace
            q = W._sp_to_lpoly(expression)
            hit, _, valid = W._trace_replay_pivot!(
                current, occurrence, variable, q, units)
            @assert valid && hit !== nothing
            current[hit] = nothing
            for index in eachindex(current)
                current[index] === nothing && continue
                current[index] = W._lsubst(current[index], variable, q)
                @assert current[index] !== nothing
            end
            W._trace_replay_rebuild_occurrence!(occurrence, current)
        end
        replayed = [W._clear_laurent(p) for p in current
                    if p !== nothing && !iszero(p)]
        @assert W._lpoly_to_presolve.(replayed) == reduction.red
        before = Singular.std(Singular.Ideal(ring, native))
        after = Singular.std(Singular.Ideal(
            reduction.system.ring, reduction.system.gens))
        @assert Singular.dimension(before) == Singular.dimension(after)
        @assert Singular.vdim(before) == Singular.vdim(after)
        chain = Solve._localized_reversible_chain(input)
        rows = [Dict("kept_indices" => round.kept,
                     "trace" => [Dict("variable" => i,
                                      "expression" => W.ser_trace_poly(q))
                                 for (i,q) in round.trace]) for round in chain]
        original = W._presolve_to_lpoly.(full, 3)
        replay = W._replay_quotient_reductions(original, 3, rows)
        @assert replay.replayed
        final = last(chain).system
        @assert replay.nvars == length(final.vars)
        @assert W._lpoly_to_presolve.(replay.generators) == sparse.(final.gens)
        # Check the complete certificate, not just equal engine dimensions.
        # x^2 and x*z^2 controls retain their scheme multiplicities.
        path = tempname()
        W.emit_gb(path, final.ring, final.gens,
            Dict("vdim" => Singular.vdim(before));
            ordering=:degrevlex, system="quotient_control")
        doc = JSON.parsefile(path)
        @assert W._replay(doc, W._l_to_spoly.(replay.generators), nothing)["replayed"]
        if native == [x*y-1, y*z-1, z^2-z-1]
            omitted = W._replay_quotient_reductions(original[1:2], 3, rows)
            @assert !omitted.replayed || !W._replay(
                doc, W._l_to_spoly.(omitted.generators), nothing)["replayed"]
        elseif native == [x*y-1, x*z^2, y-1]
            @assert doc["claim"]["vdim"] == 2
            nonreduced = deepcopy(doc)
            nonreduced["claim"]["distinct_points"] = 1
            nonreduced["claim"]["point_count_method"] = "trace_form_rank_char0"
            @assert W._replay(nonreduced, W._l_to_spoly.(replay.generators), nothing)["replayed"]
            nonreduced["claim"]["distinct_points"] = 2
            @assert !W._replay(nonreduced, W._l_to_spoly.(replay.generators), nothing)["replayed"]
        end
        bad = deepcopy(doc)
        pop!(bad["cofactors"])
        @assert !W._replay(bad, W._l_to_spoly.(replay.generators), nothing)["replayed"]
        bad = deepcopy(doc)
        empty!(bad["cofactors"][1])
        @assert !W._replay(bad, W._l_to_spoly.(replay.generators), nothing)["replayed"]
        bad_rows = deepcopy(rows)
        row = first(first(bad_rows)["trace"])
        row["expression"] = W.ser_trace_poly(W._l_to_spoly(
            W._lvar(3, row["variable"], P.Q(1))))
        @assert !W._replay_quotient_reductions(original, 3, bad_rows).replayed
        observed = W._replay_quotient_reductions(original, 3, rows;
            progress=(_args...)->error("broken quotient observer"))
        @assert observed == replay
        quiet = Solve._localized_reversible_presolve(input;
            progress=(_args...; _details...)->error("broken progress sink"))
        @assert quiet.trace == reduction.trace && quiet.red == reduction.red
    end
    # A zero-coordinate component cannot be thrown away without an inverse
    # relation. In particular, neither x*y=0 nor x^2=0 implies x is a unit.
    @assert Solve._localized_reversible_presolve(
        (ring=ring, vars=[x,y,z], gens=[x*y, x*(z-1)])) === nothing
    unbacked = [Dict("kept_indices" => [2,3], "trace" => [Dict(
        "variable" => 1, "expression" => W.ser_trace_poly(
            W._l_to_spoly(W._lterm(3, [(2,-1)], P.Q(1)))))])]
    @assert !W._replay_quotient_reductions(
        W._presolve_to_lpoly.(sparse.([x-y,y^2,z]), 3), 3, unbacked).replayed
    # Cancelling u-v exposes w*t+1, which proves new units only AFTER the
    # first elimination. The next round must use its own complete inverse-
    # backed presentation, not seed the first round with those later units.
    staged_ring, (u,v,w,t) = Singular.polynomial_ring(
        Singular.QQ, ["u","v","w","t"]; ordering=:degrevlex)
    first_stage = Solve._localized_reversible_presolve(
        (ring=staged_ring, vars=[u,v,w,t], gens=[u-v,u*v-1,u-v+w*t+1]))
    @assert first_stage.units == Set([1,2])
    next_stage = Solve._localized_reversible_presolve(first_stage.system)
    @assert next_stage !== nothing
    @assert length(next_stage.kept) < length(first_stage.kept)
    @assert Singular.vdim(Singular.std(Singular.Ideal(
        staged_ring,[u-v,u*v-1,u-v+w*t+1,t-1]))) == 2
    monomial = P.SP(P.SM([(1,-2), (3,5)]) => P.Q(-2//3))
    for exponent in 0:12
        repeated = P.SP(P.SM() => P.Q(1))
        for _ in 1:exponent
            repeated = P._pmul(repeated, monomial)
        end
        @assert P._ppow(monomial, exponent) == repeated
    end
    @assert isempty(P._ppow(P.SP(), 4))
    @assert P._ppow(P.SP(P.SM([(1,2)])=>P.Q(1)), 100_000) ==
        P.SP(P.SM([(1,200_000)])=>P.Q(1))
end
println("C4_REVERSIBLE_QUOTIENT_CONTROLS_PASS"); flush(stdout)

# Candidate-core compaction is an untrusted cost optimization.  It may remove a generator only
# after a fresh exact membership hit on the smaller set; a miss remains a miss, and the result is
# deterministic.  Scientific admission is still exercised end-to-end below.
Rprobe, (xprobe, yprobe) = Singular.polynomial_ring(
    Singular.QQ, ["x", "y"]; ordering = :degrevlex)
probe_gens = [yprobe, xprobe + yprobe, xprobe, xprobe - 1]

# Every retained route computes the full ideal. Keep all original mathematical
# controls from the retired batch/coverage experiments, including duplicates,
# a late indispensable generator, and a constant after the former first batch.
positive_gens = [xprobe^2 - 1, yprobe - xprobe, 2 * (yprobe - xprobe)]
@assert Set(Solve.C4_EXACT_GB_STRATEGIES) == Set([
    "std", "slimgb", "localized_m1_std", "subset_unit_then_std_v1"])
for retired in ("incremental_std_v1", "localized_m1_incremental_std_v7",
                "incremental_coverage_std_v2", "incremental_term_coverage_std_v3",
                "incremental_batch8_std_v4", "incremental_batch8_mstd_v5",
                "incremental_batch4_mstd_v6")
    @assert try
        Solve._c4_exact_standard_basis(Rprobe, positive_gens, [1,2,3]; strategy=retired)
        false
    catch err
        err isa ErrorException && occursin("unsupported exact C4", sprint(showerror, err))
    end
end
Rcoverage, (c1, c2, c3) = Singular.polynomial_ring(
    Singular.QQ, ["c$i" for i in 1:3]; ordering = :degrevlex)
coverage_gens = [c1, c1^2, c1^3, c1^4, c2, c3]
for (ring, generators) in (
        (Rprobe, probe_gens), (Rprobe, positive_gens),
        (Rprobe, fill(xprobe, 17)), (Rprobe, fill(xprobe, 9)),
        (Rprobe, vcat(fill(xprobe^2 - 1, 8), [yprobe - xprobe])),
        (Rprobe, [xprobe^4, yprobe^4, xprobe^3 * yprobe^3, xprobe^2 * yprobe^2,
                  xprobe^3 * yprobe, xprobe * yprobe^3,
                  xprobe^2 * yprobe, xprobe * yprobe^2, xprobe * yprobe]),
        (Rcoverage, coverage_gens), (Rcoverage, vcat(coverage_gens, [one(Rcoverage)])),
        (Rcoverage, [c1, c1 - 1]), (Rprobe, typeof(xprobe)[]))
    reference = Singular.std(Singular.Ideal(
        ring, isempty(generators) ? [zero(ring)] : generators))
    for strategy in Solve.C4_EXACT_GB_STRATEGIES, gens in (generators, reverse(generators))
        events = Any[]
        result = Solve._c4_exact_standard_basis(
            ring, gens, collect(eachindex(gens)); strategy,
            progress = (event, iteration, selected, basis_size, remaining; details...) ->
                push!(events, (;event, selected, remaining, details=Dict(details))))
        @assert result.selected == length(gens)
        @assert result.core_indices === nothing
        @assert result.iterations == 1
        @assert [event.event for event in events] ==
                ["ideal_start", "ideal_returned", "basis_start", "basis_returned"]
        @assert all(event.selected == length(gens) && event.remaining == 0 for event in events)
        @assert all(iszero(Singular.reduce(g, result.basis)) for g in gens)
        @assert all(iszero(Singular.reduce(result.basis[i], reference))
                    for i in 1:Singular.ngens(result.basis))
        @assert all(iszero(Singular.reduce(reference[i], result.basis))
                    for i in 1:Singular.ngens(reference))
        @assert Singular.dimension(result.basis) == Singular.dimension(reference)
    end
end
structured_basis_stage = Solve._c4_exact_gb_progress_document(
    "basis_start", 1, 5504, 0, 0; basis_engine = "std")
@assert structured_basis_stage["schema"] == Solve.C4_EXACT_GB_PROGRESS_SCHEMA
@assert structured_basis_stage["selected"] == 5504
@assert structured_basis_stage["scientific_authority"] === false
basis_message = Solve._c4_exact_gb_progress_message(
    "basis_returned", 1, 5504, 10727, 0;
    basis_engine = "std", carrier_size = 10727, duration_nanoseconds = 45_500_000_000)
@assert occursin("basis_returned", basis_message)
@assert occursin("basis_engine=std", basis_message)
@assert occursin("carrier=10727", basis_message)
@assert occursin("t=45.5s", basis_message)

# The same exact ideal checks observed versus ordinary execution. Native protocol output
# is retained, but remains operational: even a callback that always fails
# cannot change the exact returned basis.
one_shot_progress = Any[]
protocol_path, protocol_handle = mktemp()
close(protocol_handle)
old_native_protocol_enabled = Solve.C4_NATIVE_PROTOCOL_ENABLED[]
plain_one_shot_started = time()
plain_one_shot = try
    Solve.C4_NATIVE_PROTOCOL_ENABLED[] = false
    Solve._c4_exact_standard_basis(
        Rprobe, positive_gens, collect(eachindex(positive_gens));
        strategy = "std",
        progress = (_args...; _details...) -> nothing)
finally
    Solve.C4_NATIVE_PROTOCOL_ENABLED[] = old_native_protocol_enabled
end
plain_one_shot_seconds = time() - plain_one_shot_started
observed_one_shot_started = time()
observed_one_shot = try
    Solve.C4_NATIVE_PROTOCOL_ENABLED[] = true
    open(protocol_path, "w") do handle
        redirect_stdout(handle) do
            Solve._c4_exact_standard_basis(
                Rprobe, positive_gens, collect(eachindex(positive_gens));
                strategy = "std",
                progress = (
                    event, iteration, selected, basis_size, remaining;
                    details...) -> push!(one_shot_progress, (
                        event = event,
                        iteration = iteration,
                        selected = selected,
                        basis_size = basis_size,
                        remaining = remaining,
                        details = Dict(details))))
        end
    end
finally
    Solve.C4_NATIVE_PROTOCOL_ENABLED[] = old_native_protocol_enabled
end
observed_one_shot_seconds = time() - observed_one_shot_started
protocol_raw = read(protocol_path, String)
rm(protocol_path)
@assert !isempty(protocol_raw)
@assert occursin("criterion", protocol_raw)
@assert [event.event for event in one_shot_progress] ==
        ["ideal_start", "ideal_returned", "basis_start", "basis_returned"]
@assert one_shot_progress[1].details[:input_count] ==
        length(positive_gens)
@assert one_shot_progress[2].details[:duration_nanoseconds] >= 0
@assert one_shot_progress[4].details[:duration_nanoseconds] >= 0
@assert all(iszero(Singular.reduce(
    plain_one_shot.basis[i], observed_one_shot.basis))
    for i in 1:Singular.ngens(plain_one_shot.basis))
@assert all(iszero(Singular.reduce(
    observed_one_shot.basis[i], plain_one_shot.basis))
    for i in 1:Singular.ngens(observed_one_shot.basis))
println(
    "C4 native protocol sample: disabled_seconds=",
    round(plain_one_shot_seconds; digits = 6),
    " enabled_seconds=", round(observed_one_shot_seconds; digits = 6),
    " protocol_bytes=", sizeof(protocol_raw),
    " exact_ideal_equal=true performance_authority=false")

# Witness-side bounded proposer bases use the same native protocol surface.
# Enabling observation changes neither the exact membership result nor the
# returned scientific object, and a broken higher-level observer is ignored.
plain_bounded_power = try
    Solve.C4_NATIVE_PROTOCOL_ENABLED[] = false
    Solve.Witness._bounded_membership_probe(
        Rprobe, probe_gens, one(Rprobe), 0, 2, "std")
finally
    Solve.C4_NATIVE_PROTOCOL_ENABLED[] = old_native_protocol_enabled
end
bounded_protocol_path, bounded_protocol_handle = mktemp()
close(bounded_protocol_handle)
observed_bounded_power = try
    Solve.C4_NATIVE_PROTOCOL_ENABLED[] = true
    open(bounded_protocol_path, "w") do handle
        redirect_stdout(handle) do
            Solve.Witness._bounded_membership_probe(
                Rprobe, probe_gens, one(Rprobe), 0, 2, "std";
                progress = (_args...) -> nothing)
        end
    end
finally
    Solve.C4_NATIVE_PROTOCOL_ENABLED[] = old_native_protocol_enabled
end
bounded_protocol_raw = read(bounded_protocol_path, String)
rm(bounded_protocol_path)
@assert plain_bounded_power == observed_bounded_power == 0
@assert !isempty(bounded_protocol_raw)
@assert occursin("criterion", bounded_protocol_raw)
plain_bounded_candidate = Solve.Witness.bounded_membership_candidate(
    Rprobe, positive_gens; bub = xprobe, smax = 2,
    degree_bounds = (2,))
broken_bounded_candidate = Solve.Witness.bounded_membership_candidate(
    Rprobe, positive_gens; bub = xprobe, smax = 2,
    degree_bounds = (2,),
    progress = (_args...) -> error("broken witness progress sink"))
@assert broken_bounded_candidate == plain_bounded_candidate

broken_progress_calls = Ref(0)
broken_observer = Solve._c4_exact_standard_basis(
    Rprobe, positive_gens, collect(eachindex(positive_gens));
    progress = (_args...; _details...) -> begin
        broken_progress_calls[] += 1
        error("focused broken operational progress sink")
    end)
@assert broken_progress_calls[] > 0
@assert Singular.dimension(broken_observer.basis) ==
        Singular.dimension(plain_one_shot.basis)
@assert broken_observer.core_indices === nothing
@assert all(iszero(Singular.reduce(g, broken_observer.basis))
            for g in positive_gens)
@assert all(iszero(Singular.reduce(g, observed_one_shot.basis))
            for g in positive_gens)

# The later localized branches use the same native-protocol wrappers.  Their
# exact basis and saturation results agree with ordinary Singular calls, while
# a broken observation sink remains irrelevant to the algebra.
saturation_input = Singular.Ideal(
    Rprobe, [xprobe * yprobe, xprobe^2])
saturation_denominator = Singular.Ideal(Rprobe, xprobe)
plain_saturation, plain_power = Singular.saturation(
    saturation_input, saturation_denominator)
observed_saturation, observed_power = Solve._c4_observed_saturation(
    saturation_input, saturation_denominator,
    (_args...; _details...) -> error("broken saturation observer"))
@assert observed_power == plain_power
plain_saturation_basis = Singular.std(plain_saturation)
observed_saturation_basis = Solve._c4_observed_std(
    observed_saturation,
    (_args...; _details...) -> error("broken std observer"))
@assert all(iszero(Singular.reduce(
    plain_saturation_basis[i], observed_saturation_basis))
    for i in 1:Singular.ngens(plain_saturation_basis))
@assert all(iszero(Singular.reduce(
    observed_saturation_basis[i], plain_saturation_basis))
    for i in 1:Singular.ngens(observed_saturation_basis))

radical_input = Singular.Ideal(Rprobe, [xprobe^2, yprobe^2])
plain_radical = Solve._c4_observed_radical(radical_input, nothing)
radical_protocol_path, radical_protocol_handle = mktemp()
close(radical_protocol_handle)
old_native_protocol_enabled = Solve.C4_NATIVE_PROTOCOL_ENABLED[]
observed_radical = try
    Solve.C4_NATIVE_PROTOCOL_ENABLED[] = true
    open(radical_protocol_path, "w") do handle
        redirect_stdout(handle) do
            Solve._c4_observed_radical(
                radical_input,
                (_args...; _details...) -> nothing)
        end
    end
finally
    Solve.C4_NATIVE_PROTOCOL_ENABLED[] = old_native_protocol_enabled
end
radical_protocol_raw = read(radical_protocol_path, String)
rm(radical_protocol_path)
plain_radical_basis = Singular.std(plain_radical)
observed_radical_basis = Singular.std(observed_radical)
@assert all(iszero(Singular.reduce(
    plain_radical_basis[i], observed_radical_basis))
    for i in 1:Singular.ngens(plain_radical_basis))
@assert all(iszero(Singular.reduce(
    observed_radical_basis[i], plain_radical_basis))
    for i in 1:Singular.ngens(observed_radical_basis))
@assert !isempty(radical_protocol_raw)

# Witness closure can spend substantial time in exact syzygy/lift calls after
# a basis has already returned.  The progress-enabled path must expose
# Singular's native protocol without changing the lifted rows, while the
# ordinary path retains its original silent call.
lift_input = Singular.Ideal(
    Rprobe, [xprobe + yprobe, xprobe * yprobe])
lift_basis = Singular.std(lift_input)
plain_lift_rows = Solve.Witness._lift_rows(lift_input, lift_basis)
lift_protocol_path, lift_protocol_handle = mktemp()
close(lift_protocol_handle)
old_native_protocol_enabled = Solve.C4_NATIVE_PROTOCOL_ENABLED[]
observed_lift_rows = try
    Solve.C4_NATIVE_PROTOCOL_ENABLED[] = true
    open(lift_protocol_path, "w") do handle
        redirect_stdout(handle) do
            Solve.Witness._lift_rows(
                lift_input, lift_basis;
                progress = (_args...; _details...) -> nothing)
        end
    end
finally
    Solve.C4_NATIVE_PROTOCOL_ENABLED[] = old_native_protocol_enabled
end
lift_protocol_raw = read(lift_protocol_path, String)
rm(lift_protocol_path)
@assert observed_lift_rows == plain_lift_rows
@assert !isempty(lift_protocol_raw)
@assert Solve.Witness._lift_rows(
    lift_input, lift_basis;
    progress = (_args...; _details...) ->
        error("broken witness-lift observer")) == plain_lift_rows

# A non-triangular zero-dimensional basis can fall through three triang.lib
# methods and then several exact components.  Keep that finite denominator
# visible and preserve the extracted exact roots under both observation and a
# broken sink.
Rtriang, triang_vars = Singular.polynomial_ring(
    Singular.QQ, ["tx", "ty"]; ordering = :lex)
tx, ty = triang_vars
triang_basis = Singular.std(
    Singular.Ideal(Rtriang, [tx^2 - 1, ty - tx]);
    complete_reduction = true)
plain_triang_solutions = Solve.solutions_via_triang(triang_basis, 2)
triang_events = String[]
triang_protocol_path, triang_protocol_handle = mktemp()
close(triang_protocol_handle)
old_native_protocol_enabled = Solve.C4_NATIVE_PROTOCOL_ENABLED[]
observed_triang_solutions = try
    Solve.C4_NATIVE_PROTOCOL_ENABLED[] = true
    open(triang_protocol_path, "w") do handle
        redirect_stdout(handle) do
            Solve.solutions_via_triang(
                triang_basis, 2;
                progress = (event, _args...; _details...) ->
                    push!(triang_events, String(event)))
        end
    end
finally
    Solve.C4_NATIVE_PROTOCOL_ENABLED[] = old_native_protocol_enabled
end
triang_protocol_raw = read(triang_protocol_path, String)
rm(triang_protocol_path)
@assert observed_triang_solutions == plain_triang_solutions
@assert length(plain_triang_solutions) == 2
@assert triang_events == [
    "triangular_reduced_basis_start",
    "triangular_reduced_basis_returned",
    "triangular_decomposition_start",
    "triangular_decomposition_returned",
    "triangular_component_start",
    "triangular_component_returned"]
@assert !isempty(triang_protocol_raw)
@assert Solve.solutions_via_triang(
    triang_basis, 2;
    progress = (_args...; _details...) ->
        error("broken triangular-decomposition observer")) ==
    plain_triang_solutions

# Zero disables proposer-only limits rather than disabling the complete route.
old_presolve_budget = get(ENV, "AUTOTQFT_PRESOLVE_BUDGET", nothing)
old_presolve_pops = get(ENV, "AUTOTQFT_TEST_PRESOLVE_POPS", nothing)
try
    ENV["AUTOTQFT_PRESOLVE_BUDGET"] = "0"
    ENV["AUTOTQFT_TEST_PRESOLVE_POPS"] = "0"
    limits = Solve._presolve_limits("AUTOTQFT_TEST_PRESOLVE_POPS")
    @assert isinf(limits.budget)
    @assert limits.max_pops == typemax(Int)
finally
    old_presolve_budget === nothing ?
        delete!(ENV, "AUTOTQFT_PRESOLVE_BUDGET") :
        (ENV["AUTOTQFT_PRESOLVE_BUDGET"] = old_presolve_budget)
    old_presolve_pops === nothing ?
        delete!(ENV, "AUTOTQFT_TEST_PRESOLVE_POPS") :
        (ENV["AUTOTQFT_TEST_PRESOLVE_POPS"] = old_presolve_pops)
end
many_gens = vcat(fill(xprobe, 64), [xprobe - 1])
no_probe = Solve._c4_exact_standard_basis(
    Rprobe, many_gens, collect(eachindex(many_gens));
    strategy = "subset_unit_then_std_v1",
    probe_budget_seconds = 0)
@assert Singular.dimension(no_probe.basis) == -1
@assert no_probe.selected == length(many_gens)

# The one isolated owner preserves exact, degree-bounded and unit-ideal modes.
# The unit ideal is the s=0 case; a miss is never a theorem. Keep both engines,
# rational transport, higher powers and the finite exponent denominator.
for engine in ("std", "slimgb"), db in (nothing, 4)
    for (gens, b, smax, expected) in (
            ([xprobe], xprobe, 2, 1),
            ([xprobe * yprobe], xprobe, 2, nothing),
            ([xprobe, xprobe - 1], one(Rprobe), 0, 0),
            ([xprobe * yprobe], one(Rprobe), 0, nothing),
            ([xprobe^3], xprobe, 2, nothing),
            ([xprobe^3], xprobe, 3, 3),
            ([(Singular.QQ(2) / Singular.QQ(3)) * xprobe], xprobe, 2, 1))
        @assert Solve.Witness.isolated_membership_probe(
            Rprobe, gens, b, smax, engine, 5; degree_bound = db) === expected
        @assert isempty(Solve.Witness._direct_child_states())
    end
end
@assert isempty(Solve.Witness._direct_child_states())
@assert Singular.reduce(
    xprobe, Singular.std(Singular.Ideal(Rprobe, [xprobe]))) == 0
Rindexed, indexed_vars = Singular.polynomial_ring(
    Singular.QQ, ["x(1)", "x(2)"]; ordering = :degrevlex)
@assert Solve.Witness.isolated_membership_probe(
    Rindexed, [indexed_vars[1]], indexed_vars[1], 2, "std", 5;
    degree_bound = 2) == 1

# Exercise a child that is killed while std is running, not merely a deadline
# rejected before launch.  The cyclic-8 full basis is intentionally used only
# as a bounded operational regression; no result from it is a theorem input.
Rtimeout, timeout_vars = Singular.polynomial_ring(
    Singular.QQ, ["c8_$i" for i in 1:8]; ordering = :degrevlex)
timeout_gens = typeof(timeout_vars[1])[]
for k in 1:7
    p = zero(Rtimeout)
    for i in 1:8
        term = one(Rtimeout)
        for j in 0:(k - 1)
            term *= timeout_vars[mod1(i + j, 8)]
        end
        p += term
    end
    push!(timeout_gens, p)
end
push!(timeout_gens, prod(timeout_vars) - 1)
for (db, budget_error) in ((0, Solve.Witness.BoundedProbeBudgetExceeded),
                           (nothing, Solve.Witness.ExactProbeBudgetExceeded))
    running_child_killed = false
    try
        Solve.Witness.isolated_membership_probe(
            Rtimeout, timeout_gens, one(Rtimeout), 0, "std", 1;
            degree_bound = db)
    catch err
        running_child_killed = err isa budget_error
    end
    @assert running_child_killed
    @assert isempty(Solve.Witness._direct_child_states())
end
@assert Singular.reduce(
    timeout_vars[1],
    Singular.std(Singular.Ideal(Rtimeout, [timeout_vars[1]]))) == 0

deadline_exhausted = false
try
    Solve.Witness._bounded_membership_probe_with_deadline(
        Rprobe, [xprobe], xprobe, 2, 2, "std", time() - 1)
catch err
    global deadline_exhausted =
        err isa Solve.Witness.BoundedProbeBudgetExceeded
end
@assert deadline_exhausted

raw_probe = Solve.Witness.bounded_membership_candidate(
    Rprobe, probe_gens; degree_bounds = (2,))
@assert Solve.Witness.bounded_membership_candidate(
    Rprobe, probe_gens; degree_bounds = (2,), direct_only = true) ===
        nothing
compact_probe = Solve.Witness.bounded_membership_candidate(
    Rprobe, probe_gens; degree_bounds = (2,), core_compaction = "ddmin",
    core_compaction_max_probes = 32)
repeat_probe = Solve.Witness.bounded_membership_candidate(
    Rprobe, probe_gens; degree_bounds = (2,), core_compaction = "ddmin",
    core_compaction_max_probes = 32)
@assert raw_probe !== nothing && raw_probe.selected == length(probe_gens)
@assert compact_probe !== nothing && compact_probe.selected == 2
@assert compact_probe.indices == [3, 4]
@assert repeat_probe.indices == compact_probe.indices
isolated_probe = Solve.Witness.bounded_membership_candidate(
    Rprobe, probe_gens; degree_bounds = (2,), stage_budget_seconds = 5)
@assert isolated_probe !== nothing
@assert isolated_probe.s == raw_probe.s
slimgb_probe = Solve.Witness.bounded_membership_candidate(
    Rprobe, probe_gens; degree_bounds = (2,), gb_engine = "slimgb")
@assert slimgb_probe !== nothing
slimgb_selected = probe_gens[slimgb_probe.indices]
slimgb_lift = Solve.Witness._bounded_exact_lift(
    Rprobe, slimgb_selected, one(Rprobe), 16,
    slimgb_probe.degBound, "slimgb"; required_power = slimgb_probe.s)
@assert sum(
    (slimgb_lift.row[i] * slimgb_selected[i]
     for i in eachindex(slimgb_selected)); init = zero(Rprobe)) ==
        one(Rprobe)
@assert Solve.Witness.bounded_membership_candidate(
    Rprobe, [xprobe * yprobe]; degree_bounds = (2,),
    core_compaction = "ddmin") === nothing
invalid_stage_budget = false
try
    Solve.Witness.bounded_membership_candidate(
        Rprobe, probe_gens; degree_bounds = (2,),
        stage_budget_seconds = -1)
catch
    global invalid_stage_budget = true
end
@assert invalid_stage_budget
window_probe = Solve.Witness.bounded_membership_candidate(
    Rprobe, [xprobe - 1, yprobe, xprobe]; degree_bounds = (2,),
    core_priority = [1], search_strategy = "term_count_windows",
    window_size = 1)
@assert window_probe !== nothing
@assert window_probe.indices == [1, 3]
priority_probe = Solve.Witness.bounded_membership_candidate(
    Rprobe, probe_gens; degree_bounds = (2,), core_priority = [3, 4],
    search_strategy = "priority_only")
@assert priority_probe !== nothing
@assert priority_probe.indices == [3, 4]

# The low-level no-copy sparse tracked-basis helper must reproduce every basis
# row exactly.  Moderate-width bounded extraction must carry that sparse
# provenance through the same basis computation and keep the durable witness
# bound to every original generator, including redundant associates and
# monomial multiples.
Rtarget, (xtarget, ytarget) = Singular.polynomial_ring(
    Singular.QQ, ["x", "y"]; ordering = :degrevlex)
target_gens = [
    xtarget + ytarget,
    2 * xtarget + 2 * ytarget,
    xtarget * (xtarget + ytarget),
    xtarget - ytarget]
target_basis, target_transform =
    Solve.ExactIdeals.lift_std_sparse(
        Singular.Ideal(Rtarget, target_gens))
@assert all(
    sum((
        Array(target_transform[j])[i] * target_gens[i]
        for i in eachindex(target_gens)); init = zero(Rtarget)) ==
        target_basis[j]
    for j in 1:Singular.ngens(target_basis))
target_path = tempname()
target_lift_progress = Any[]
Solve.Witness.emit_empty(
    target_path, Rtarget, target_gens;
    bub = xtarget, smax = 1, exact_core = [1, 2, 3, 4],
    exact_power = 1, degBound = 2,
    system = "target_specific_lift_regression",
    core_progress = (event, db, selected, power, seconds) ->
        push!(target_lift_progress, (
            event = event, db = db, selected = selected,
            power = power, seconds = seconds)))
target_doc = JSON.parsefile(target_path)
@assert [row.event for row in target_lift_progress] == [
    "tracked_basis_start", "tracked_basis_done",
    "tracked_target_lift_start", "tracked_target_lift_done"]
@assert all(row.db == 2 && row.selected == 4
            for row in target_lift_progress)
@assert all(row.seconds >= 0 for row in target_lift_progress)
@assert target_doc["context"]["generator_core"]["lift_strategy"] ==
        "tracked_sparse_bounded_basis"
@assert target_doc["context"]["generator_core"]["selected"] == 4
@assert target_doc["context"]["generator_core"]["total"] == 4
target_conv, target_type = Solve.Witness._convT(nothing)
target_sparse_gens = [
    Solve.Witness.sing2sp(g, 2, target_conv, target_type)
    for g in target_gens]
target_sparse_bub =
    Solve.Witness.sing2sp(xtarget, 2, target_conv, target_type)
target_replay = Solve.Witness._replay(
    target_doc, target_sparse_gens, nothing;
    expected_bub = target_sparse_bub)
@assert target_replay["replayed"] === true
broken_target_path = tempname()
Solve.Witness.emit_empty(
    broken_target_path, Rtarget, target_gens;
    bub = xtarget, smax = 1, exact_core = [1, 2, 3, 4],
    exact_power = 1, degBound = 2,
    system = "target_specific_lift_regression",
    core_progress = (_args...) -> error("broken cofactor progress sink"))
@assert read(broken_target_path) == read(target_path)

# The quotient-support fallback remains exact for presentations above the
# engineering routing threshold.  The threshold selects an algorithm only; it
# is not part of the claim and cannot admit a failed identity.
target_quotient_path = tempname()
target_quotient_progress = Any[]
Solve.Witness.emit_empty(
    target_quotient_path, Rtarget, target_gens;
    bub = xtarget, smax = 1, exact_core = [1, 2, 3, 4],
    exact_power = 1, degBound = 2,
    generator_core_threshold = 2,
    system = "quotient_support_lift_regression",
    core_progress = (event, db, selected, power, seconds) ->
        push!(target_quotient_progress, (
            event = event, db = db, selected = selected,
            power = power, seconds = seconds)))
target_quotient_doc = JSON.parsefile(target_quotient_path)
@assert [row.event for row in target_quotient_progress] == [
    "quotient_basis_start", "quotient_basis_done",
    "quotient_reduction_start", "quotient_reduction_done",
    "quotient_target_lift_start", "quotient_target_lift_done"]
@assert all(row.db == 2 && row.selected == 4
            for row in target_quotient_progress)
@assert all(row.seconds >= 0 for row in target_quotient_progress)
@assert target_quotient_doc["context"]["generator_core"]["lift_strategy"] ==
        "quotient_support_target_lift"
target_quotient_replay = Solve.Witness._replay(
    target_quotient_doc, target_sparse_gens, nothing;
    expected_bub = target_sparse_bub)
@assert target_quotient_replay["replayed"] === true

# A finite-field transformation may only propose support.  The admitted row is
# recomputed over QQ, expanded back to the complete 256-generator width, and
# replayed against that complete generator list.
modular_target_gens = copy(target_gens)
append!(
    modular_target_gens,
    [
        (k + 2) * (xtarget + ytarget) +
        (xtarget - ytarget) * ytarget^(1 + mod(k, 2))
        for k in 1:252
    ])
modular_target_path = tempname()
Solve.Witness.emit_empty(
    modular_target_path, Rtarget, modular_target_gens;
    bub = xtarget, smax = 1, exact_power = 1, degBound = 2,
    system = "modular_support_exact_recheck_regression")
modular_target_doc = JSON.parsefile(modular_target_path)
modular_core =
    modular_target_doc["context"]["generator_core"]
@assert modular_core["lift_strategy"] ==
        "modular_support_exact_tracked_sparse_bounded_basis"
@assert modular_core["support_proposer"] ==
        "finite_field_untrusted"
@assert modular_core["support_admission"] ==
        "fresh_exact_QQ_membership_and_full_width_identity"
@assert modular_core["modular_support_input"] == 256
@assert modular_core["modular_support_selected"] == 2
@assert modular_core["selected"] == 256
@assert modular_core["total"] == 256
modular_sparse_gens = [
    Solve.Witness.sing2sp(g, 2, target_conv, target_type)
    for g in modular_target_gens]
modular_target_replay = Solve.Witness._replay(
    modular_target_doc, modular_sparse_gens, nothing;
    expected_bub = target_sparse_bub)
@assert modular_target_replay["replayed"] === true

# An unbounded exact proposer core is recomputed only on that core, then its
# cofactors are mapped back to the complete generator list and replayed.
unbounded_core_path = tempname()
unbounded_core_progress = Any[]
Solve.Witness.emit_empty(
    unbounded_core_path, Rprobe, probe_gens;
    bub = one(Rprobe), exact_core = [3, 4], exact_power = 0,
    system = "unbounded_exact_core_regression",
    core_progress = (event, degree_bound, selected, power, seconds) ->
        push!(unbounded_core_progress, (; event, degree_bound, selected, power, seconds)))
unbounded_core_doc = JSON.parsefile(unbounded_core_path)
@assert unbounded_core_doc["context"]["generator_core"]["strategy"] ==
        "exact_candidate_core"
@assert unbounded_core_doc["context"]["generator_core"]["selected"] == 2
@assert unbounded_core_doc["context"]["generator_core"]["discovery_gb"] == "none"
@assert [row.event for row in unbounded_core_progress] ==
        ["witness_lift_start", "witness_lift_returned"]
@assert all(row.degree_bound === nothing && row.selected == 2 &&
            row.power == 0 && row.seconds >= 0 for row in unbounded_core_progress)
probe_conv, probe_type = Solve.Witness._convT(nothing)
probe_sparse_gens = [
    Solve.Witness.sing2sp(g, 2, probe_conv, probe_type)
    for g in probe_gens]
unbounded_core_replay = Solve.Witness._replay(
    unbounded_core_doc, probe_sparse_gens, nothing;
    expected_bub = Solve.Witness.sing2sp(
        one(Rprobe), 2, probe_conv, probe_type))
@assert unbounded_core_replay["replayed"] === true

# Unknown nontrivial powers still use exact discovery. A supplied false power
# never becomes a certificate; neither does an incomplete selected core.
mktempdir() do root
    generators = [xprobe + yprobe, xprobe - yprobe]
    sparse = [Solve.Witness.sing2sp(g, 2, probe_conv, probe_type) for g in generators]
    bubble = Solve.Witness.sing2sp(xprobe, 2, probe_conv, probe_type)
    for power in (nothing, 1, 2)
        file = joinpath(root, "power-$(power).json")
        Solve.Witness.emit_empty(file, Rprobe, generators;
            bub = xprobe, exact_power = power, system = "unbounded_power_control")
        doc = JSON.parsefile(file)
        @assert doc["context"]["generator_core"]["discovery_gb"] ==
                (power === nothing ? "std" : "none")
        @assert Solve.Witness._replay(doc, sparse, nothing; expected_bub = bubble)["replayed"]
        broken = joinpath(root, "broken-observer.json")
        Solve.Witness.emit_empty(broken, Rprobe, generators;
            bub = xprobe, exact_power = power, system = "unbounded_power_control",
            core_progress = (_args...) -> error("broken witness observer"))
        @assert read(file) == read(broken)
    end
    for (power, core) in ((0, nothing), (1, [1]))
        file = joinpath(root, "false-$(power).json")
        refused = false
        try
            Solve.Witness.emit_empty(file, Rprobe, generators;
                bub = xprobe, exact_power = power, exact_core = core,
                system = "unbounded_false_power_control")
        catch
            refused = true
        end
        @assert refused && !isfile(file)
    end
end

# Generator-wise monomial content supported on proven unit variables may be
# divided before a tracked lift, but the durable row must map back to the
# original generators.  A uniform power of the squarefree localization
# monomial makes that map polynomial and independently replayable.
Rcontent, (ucontent, vcontent, zcontent) = Singular.polynomial_ring(
    Singular.QQ, ["u", "v", "z"]; ordering = :degrevlex)
content_gens = [
    ucontent^2 * vcontent * (zcontent + 1),
    ucontent^3 * vcontent^5 * (zcontent + 2),
]
content_normalization =
    Solve.Witness._localized_unit_content_generators(
        Rcontent, content_gens, ucontent * vcontent)
@assert content_normalization.generators ==
        [zcontent + 1, zcontent + 2]
@assert content_normalization.localization_power == 5
@assert content_normalization.nontrivial == 2
content_path = tempname()
Solve.Witness.emit_empty(
    content_path, Rcontent, content_gens;
    bub = ucontent * vcontent, smax = 5,
    exact_core = [1, 2], exact_power = 5,
    localized_unit_content = true, degBound = 2,
    system = "localized_unit_content_regression")
content_doc = JSON.parsefile(content_path)
@assert content_doc["s"] == 5
@assert content_doc["context"]["generator_core"]["lift_strategy"] ==
        "localized_unit_content_tracked_sparse_bounded_basis"
content_conv, content_type = Solve.Witness._convT(nothing)
content_sparse_gens = [
    Solve.Witness.sing2sp(g, 3, content_conv, content_type)
    for g in content_gens]
content_sparse_bub = Solve.Witness.sing2sp(
    ucontent * vcontent, 3, content_conv, content_type)
content_replay = Solve.Witness._replay(
    content_doc, content_sparse_gens, nothing;
    expected_bub = content_sparse_bub)
@assert content_replay["replayed"] === true

# A 90%-full prefix can be strictly harder than the full ideal when the final
# relations supply decisive reductions.  The geometric proposer must promote
# that rung to the full allowed generator set.
near_full_gens = [
    isodd(i) ? xprobe : yprobe for i in 1:69]
push!(near_full_gens, one(Rprobe) - xprobe - yprobe)
near_full_attempts = Int[]
near_full_core = Solve.Witness._bounded_generator_core(
    Rprobe, near_full_gens, one(Rprobe), 0, 2;
    progress = (event, _, k, _, _) ->
        event == "attempt" && push!(near_full_attempts, k))
@assert near_full_attempts == [70]
@assert length(near_full_core.indices) == 70
@assert near_full_core.s == 0

# An exact full saturation returns the exponent at which the localization
# stabilizes.  That exponent is proof data, not a heuristic search cap: witness
# extraction must use it even when it exceeds the bounded proposer smax.
Rpower, (upower,) = Singular.polynomial_ring(
    Singular.QQ, ["u"]; ordering = :degrevlex)
power_gens = [upower^3]
power_sat, power_exponent = Singular.saturation(
    Singular.Ideal(Rpower, power_gens),
    Singular.Ideal(Rpower, upower))
@assert Singular.dimension(Singular.std(power_sat)) == -1
@assert Int(power_exponent) == 3
power_path = tempname()
Solve.Witness.emit_empty(
    power_path, Rpower, power_gens; bub = upower, smax = 1,
    exact_power = Int(power_exponent),
    system = "exact_saturation_power_regression")
power_doc = JSON.parsefile(power_path)
@assert power_doc["s"] == 3
power_conv, power_type = Solve.Witness._convT(nothing)
power_sparse_gens = [
    Solve.Witness.sing2sp(g, 1, power_conv, power_type)
    for g in power_gens]
power_sparse_bub =
    Solve.Witness.sing2sp(upower, 1, power_conv, power_type)
power_replay = Solve.Witness._replay(
    power_doc, power_sparse_gens, nothing;
    expected_bub = power_sparse_bub)
@assert power_replay["replayed"] === true

# Laurent-localized structural identities must be found before a Groebner
# search, but only when every claimed unit and linear pivot condition is exact.
Rlocal, (ulocal, vlocal, zlocal) = Singular.polynomial_ring(
    Singular.QQ, ["u", "v", "z"]; ordering = :degrevlex)

# A monomial c*u*x with u supported on independently known units gives the
# exact localized elimination x=0.  Powers of x and products of two nonunits
# remain untouched: treating either as x=0 would be only a radical/branch step.
Q = Rational{BigInt}
localized_zero = Solve.Presolve.sp_from_terms(
    4, [([2, 0, 1, 0], one(Q))])
zero_propagation = Solve.Presolve.sp_from_terms(
    4, [([0, 0, 1, 0], one(Q)), ([0, 0, 0, 1], one(Q))])
zero_red, zero_trace, zero_inconsistent, zero_finished =
    Solve.Presolve.presolve(
        [localized_zero, zero_propagation]; units = Set([1]))
@assert isempty(zero_red)
@assert first.(zero_trace) == [3, 4]
@assert all(iszero(expr) for (_, expr) in zero_trace)
@assert !zero_inconsistent && zero_finished

# A queue-pop budget produces a deterministic exact presolve prefix.  Wall
# time may still be used as an operational backstop, but production snapshots
# must pin work rather than host speed when partial state is intended.
budget_chain = [
    Solve.Presolve.sp_from_terms(
        3, [([1, 0, 0], one(Q)), ([0, 0, 0], -one(Q))]),
    Solve.Presolve.sp_from_terms(
        3, [([0, 1, 0], one(Q)), ([1, 0, 0], -one(Q))]),
    Solve.Presolve.sp_from_terms(
        3, [([0, 0, 1], one(Q)), ([0, 1, 0], -one(Q))]),
]
budget_prefix = Solve.Presolve.presolve(
    budget_chain; budget_s = Inf, max_pops = 1)
budget_repeat = Solve.Presolve.presolve(
    budget_chain; budget_s = Inf, max_pops = 1)
@assert !budget_prefix[4]
@assert first.(budget_prefix[2]) == [1]
@assert budget_repeat == budget_prefix
zero_budget = Solve.Presolve.presolve(
    budget_chain; budget_s = Inf, max_pops = 0)
@assert !zero_budget[4] && isempty(zero_budget[2])

# Unit-binomial substitutions can leave Laurent denominators in the internal
# reduced system.  Clearing those denominators may expose a new exact
# solitary-linear pivot.  The unbounded closure route must reach the fixed
# point of the published polynomial presentation, while a bounded route must
# retain its historical one-pass work ceiling.
laurent_after_substitution = Solve.Presolve.SP(
    Solve.Presolve.SM([(1, -1), (2, 1)]) => one(Q),
    Solve.Presolve.SM([(3, 1), (4, 1)]) => one(Q),
    Solve.Presolve.SM([(5, 1), (6, 1)]) => one(Q))
single_laurent_pass = Solve.Presolve.presolve_sparse(
    [laurent_after_substitution], 6; units = Set([1]))
@assert isempty(single_laurent_pass[2])
@assert length(single_laurent_pass[1]) == 1
@assert all(
    exponent >= 0
    for (monomial, _) in only(single_laurent_pass[1])
    for (_, exponent) in monomial)
fixed_laurent = Solve.Presolve.presolve_sparse_fixedpoint(
    [laurent_after_substitution], 6; units = Set([1]))
manual_laurent_second = Solve.Presolve.presolve_sparse(
    single_laurent_pass[1], 6; units = Set([1]))
@assert fixed_laurent[1:4] == (
    manual_laurent_second[1],
    vcat(single_laurent_pass[2], manual_laurent_second[2]),
    single_laurent_pass[3] || manual_laurent_second[3],
    single_laurent_pass[4] && manual_laurent_second[4])
@assert fixed_laurent[5] == 2
@assert isempty(fixed_laurent[1])
@assert first.(fixed_laurent[2]) == [2]
bounded_laurent = Solve.Presolve.presolve_sparse_fixedpoint(
    [laurent_after_substitution], 6;
    units = Set([1]), max_pops = 100)
@assert bounded_laurent[1:4] == single_laurent_pass
@assert bounded_laurent[5] == 1

powered_nonunit = Solve.Presolve.sp_from_terms(
    4, [([1, 0, 2, 0], one(Q))])
product_nonunits = Solve.Presolve.sp_from_terms(
    4, [([1, 0, 1, 1], one(Q))])
@assert isempty(Solve.Presolve.presolve(
    [powered_nonunit]; units = Set([1]))[2])
@assert isempty(Solve.Presolve.presolve(
    [product_nonunits]; units = Set([1]))[2])
@assert iszero(only(Solve.Witness._trace_candidates(
    Solve.Witness._sp_to_lpoly(localized_zero), 3, Set([1]))))
@assert isempty(Solve.Witness._trace_candidates(
    Solve.Witness._sp_to_lpoly(powered_nonunit), 3, Set([1])))
@assert isempty(Solve.Witness._trace_candidates(
    Solve.Witness._sp_to_lpoly(product_nonunits), 3, Set([1])))

localized_zero_laurent = Solve.Witness.LPoly{Q}(
    4, Dict{Solve.Witness.LMono,Q}(
        Solve.Witness.LMono([(1, 2), (3, 1)]) => one(Q)))
powered_nonunit_laurent = Solve.Witness.LPoly{Q}(
    4, Dict{Solve.Witness.LMono,Q}(
        Solve.Witness.LMono([(1, 1), (3, 2)]) => one(Q)))
@assert Solve.Witness._l_condition_signature(
            localized_zero_laurent) ==
        Solve.Witness._l_condition_signature(
            copy(localized_zero_laurent))
@assert Solve.Witness._l_condition_signature(
            localized_zero_laurent) !=
        Solve.Witness._l_condition_signature(
            powered_nonunit_laurent)
@assert iszero(only(Solve.Witness._trace_candidates(
    localized_zero_laurent, 3, Set([1]))))
@assert isempty(Solve.Witness._trace_candidates(
    powered_nonunit_laurent, 3, Set([1])))

# The exact toric checker retains finite torsion, rejects inconsistent
# character constants, and exhausts every zero/nonzero branch.  These are
# checker tests over hand-built sparse systems, independent of Singular.
spterm(nv, pairs, coefficient = one(Q)) =
    Solve.Presolve.SP(
        Solve.Presolve.SM(pairs) => coefficient)
function spsum(parts...)
    out = Solve.Presolve.SP()
    for part in parts, (monomial, coefficient) in part
        Solve.Presolve._padd!(out, monomial, coefficient)
    end
    out
end

# The pre-toric router recognizes exactly the same one- and two-generator
# patterns without first materializing the whole reduced system in Singular.
direct_support(red, units, bound) = Solve.Witness.direct_membership_support(
    Dict(i => collect(keys(p)) for (i, p) in enumerate(red)),
    Dict(v => 1 for v in units), bound)
direct_monomial_system = [
    spterm(3, [(1, 2), (2, 1)])]
@assert direct_support(direct_monomial_system, [1, 2], 2).s == 2
@assert direct_support(direct_monomial_system, [1, 2], 1) === nothing
direct_pair_system = [
    spterm(3, [(1, 1), (3, 1)]),
    spsum(
        spterm(3, [(2, 1)]),
        spterm(3, [(3, 1)])),
]

@assert direct_support(direct_pair_system, [1, 2], 1).s == 1
@assert direct_support(direct_pair_system, [1, 2], 0) === nothing
@assert direct_support([spterm(3, [(3, 1)])], [1, 2], 16) === nothing
@assert direct_support([spterm(3, [(1, -1)])], [1, 2], 16) === nothing

det_entries = Matrix{Solve.Presolve.SP}(undef, 2, 2)
det_entries[1, 1] = spterm(4, [(1, 1)])
det_entries[1, 2] = spterm(4, [(2, 1)])
det_entries[2, 1] = spterm(4, [(3, 1)])
det_entries[2, 2] = spterm(4, [(4, 1)])
det2 = Solve._toric_sparse_determinant(det_entries)
@assert det2 == spsum(
    spterm(4, [(1, 1), (4, 1)]),
    spterm(4, [(2, 1), (3, 1)], -one(Q)))

torsion_system = [
    spsum(spterm(2, [(1, 2)]), spterm(2, [], -Q(4))),
    spsum(spterm(2, [(1, 1), (2, 1)]), spterm(2, [], -Q(2))),
]
torsion_toric = Solve._toric_localized_sparse_system(
    torsion_system, 2, Set([1, 2]))
@assert torsion_toric.applicable && !torsion_toric.inconsistent
@assert torsion_toric.torsion_invariants == [2]
@assert torsion_toric.nvars == 1
@assert torsion_toric.units == Set([1])
torsion_basis_toric = Solve._toric_localized_sparse_system(
    torsion_system, 2, Set([1, 2]);
    full_snf_entry_limit = 1)
@assert torsion_basis_toric.applicable &&
        !torsion_basis_toric.inconsistent
@assert torsion_basis_toric.lattice_basis_fallback
@assert torsion_basis_toric.torsion_invariants == [2]
@assert torsion_basis_toric.nvars == 1
@assert torsion_basis_toric.units == Set([1])

inconsistent_characters = [
    spsum(spterm(1, [(1, 1)]), spterm(1, [], -one(Q))),
    spsum(spterm(1, [(1, 1)]), spterm(1, [], -Q(2))),
]
inconsistent_toric = Solve._toric_localized_sparse_system(
    inconsistent_characters, 1, Set([1]))
@assert inconsistent_toric.inconsistent
@assert inconsistent_toric.inconsistency_reason == "character_relation"
inconsistent_basis_toric = Solve._toric_localized_sparse_system(
    inconsistent_characters, 1, Set([1]);
    full_snf_entry_limit = 1)
@assert inconsistent_basis_toric.inconsistent
@assert inconsistent_basis_toric.inconsistency_reason ==
        "zero_presolve_constant"
@assert inconsistent_basis_toric.lattice_basis_fallback

branched_system = [
    spsum(spterm(2, [(1, 1)]), spterm(2, [], -one(Q))),
    spsum(spterm(2, [(2, 1)]), spterm(2, [], -one(Q))),
    spsum(spterm(2, [(2, 1)]), spterm(2, [], -Q(2))),
]
branched_toric = Solve._toric_localized_sparse_system(
    branched_system, 2, Set([1]))
branched = Solve._toric_branch_analysis(branched_toric)
@assert branched.certified
@assert branched.closed == 2 && branched.survivors == 0
@assert Set(row.method for row in branched.branches) ==
        Set(["unit_monomial", "character_relation"])

# Character arithmetic need not see every exact contradiction.  Here the
# y=0 branch closes by a unit monomial, while the y!=0 branch has the complete
# localized ideal <y+1, y^2+y+1> = <1>.  The hybrid route must preserve the
# exhaustive branch partition and close only that survivor with a replayed
# cofactor identity.
hybrid_generators = [
    spsum(
        spterm(2, [(1, 1), (2, 1)]),
        spterm(2, [(1, 1)])),
    spsum(
        spterm(2, [(2, 2)]),
        spterm(2, [(2, 1)]),
        spterm(2, [])),
]
hybrid_toric = (
    applicable = true,
    inconsistent = false,
    gens = hybrid_generators,
    nvars = 2,
    units = Set([1]))
hybrid_branches = Solve._toric_branch_analysis(hybrid_toric)
@assert !hybrid_branches.certified
@assert hybrid_branches.closed == 1
@assert hybrid_branches.survivors == 1
hybrid_analysis = (
    toric = hybrid_toric,
    branches = hybrid_branches)
hybrid_candidates =
    Solve.Witness.toric_branch_membership_candidates(
        hybrid_analysis; degree_bounds = (2,))
@assert hybrid_candidates.certified
@assert Set(keys(hybrid_candidates.hits)) == Set(["1"])
hybrid_documents =
    Solve.Witness._toric_branch_membership_documents(
        hybrid_analysis, hybrid_candidates)
hybrid_doc = Dict{String,Any}(
    "context" => Dict{String,Any}(
        "branch_closure_policy" =>
            "character_or_exact_localized_membership@v1"),
    "branch_membership_witnesses" => hybrid_documents)
hybrid_replay =
    Solve.Witness._replay_toric_branch_membership_cover(
        hybrid_doc, hybrid_analysis)
@assert hybrid_replay.replayed
@assert hybrid_replay.checks[
    "all_surviving_branches_membership_closed"]

tampered_hybrid = deepcopy(hybrid_doc)
tampered_hybrid["branch_membership_witnesses"][1][
    "witness"]["cofactors"][1] = Dict{String,Any}()
tampered_hybrid_replay =
    Solve.Witness._replay_toric_branch_membership_cover(
        tampered_hybrid, hybrid_analysis)
@assert !tampered_hybrid_replay.replayed
@assert !tampered_hybrid_replay.checks[
    "all_surviving_branches_membership_closed"]

# The same complete localized ideal can be closed without materializing its
# zero/nonzero branch partition.  Redundant generators force the finite-field
# support proposer to suggest a smaller core; that core has no proof status
# until the QQ bounded calculation succeeds again, and the durable identity is
# still emitted and replayed over QQ.
global_hybrid_generators = vcat(
    hybrid_generators,
    [
        spsum(
            spterm(2, [(1, 2), (2, 1)]),
            spterm(2, [(1, 2)])),
        spsum(
            spterm(2, [(1, 1), (2, 2)]),
            spterm(2, [(1, 1), (2, 1)]),
            spterm(2, [(1, 1)])),
        spsum(
            spterm(2, [(2, 3)]),
            spterm(2, [(2, 2)]),
            spterm(2, [(2, 1)])),
    ])
global_hybrid_toric = (
    applicable = true,
    inconsistent = false,
    gens = global_hybrid_generators,
    nvars = 2,
    units = Set([1]))
global_hybrid_analysis = (
    toric = global_hybrid_toric,
    branches = Solve._toric_branch_analysis(global_hybrid_toric))
global_hybrid_candidate =
    Solve.Witness.toric_global_membership_candidate(
        global_hybrid_analysis; degree_bounds = (2, 3),
        modular_support_prime =
            Solve.Witness.MODULAR_SUPPORT_PRIME,
        modular_support_min_generators = 3)
@assert global_hybrid_candidate.certified
@assert global_hybrid_candidate.hit.core_compaction ==
        "modular_support_exact_recheck"
@assert global_hybrid_candidate.hit.selected <
        global_hybrid_candidate.hit.total
global_hybrid_witness =
    Solve.Witness._toric_global_membership_document(
        global_hybrid_analysis, global_hybrid_candidate)
global_hybrid_doc = Dict{String,Any}(
    "context" => Dict{String,Any}(
        "branch_closure_policy" =>
            "global_exact_localized_membership@v1"),
    "toric_global_membership_witness" =>
        global_hybrid_witness)
global_hybrid_replay =
    Solve.Witness._replay_toric_global_membership(
        global_hybrid_doc, global_hybrid_analysis)
@assert global_hybrid_replay.replayed
@assert global_hybrid_replay.checks[
    "global_localized_ideal_closed"]
tampered_global_hybrid = deepcopy(global_hybrid_doc)
tampered_global_hybrid[
    "toric_global_membership_witness"]["cofactors"][1] =
        Dict{String,Any}()
tampered_global_replay =
    Solve.Witness._replay_toric_global_membership(
        tampered_global_hybrid, global_hybrid_analysis)
@assert !tampered_global_replay.replayed

# The finite branch-materialization control is not a mathematical cutoff.
# With two residual nonunits, cap=2 closes the four exact zero/nonzero
# branches directly, while cap=1 declines that exponential route.  The latter
# still closes by an exact identity in the complete transformed ideal.  The
# same identity route also remains available for 13 residual variables, one
# beyond the default branch limit of 12, and is independently
# replayed against every transformed generator.
branch_control_generators(nvars) = [
    spterm(nvars, [(1, 1)]),
    spsum(
        spterm(nvars, [(1, 1)]),
        spterm(nvars, [], -one(Q))),
]
branch_control_toric(nvars) = (
    applicable = true,
    inconsistent = false,
    gens = branch_control_generators(nvars),
    nvars = nvars,
    units = Set{Int}())

two_variable_toric = branch_control_toric(2)
two_variable_low_cap = Solve._toric_branch_analysis(
    two_variable_toric; max_branch_variables = 1)
two_variable_full_cap = Solve._toric_branch_analysis(
    two_variable_toric; max_branch_variables = 2)
@assert !two_variable_low_cap.certified
@assert isempty(two_variable_low_cap.branches)
@assert two_variable_full_cap.certified
@assert two_variable_full_cap.closed == 4
@assert Solve._toric_branch_analysis(
    two_variable_toric; max_branch_variables = 13) == two_variable_full_cap
@assert !Solve._toric_branch_analysis(
    two_variable_toric; max_branch_variables = 0).certified
low_cap_analysis = (
    toric = two_variable_toric,
    branches = two_variable_low_cap)
low_cap_global = Solve.Witness.toric_global_membership_candidate(
    low_cap_analysis; degree_bounds = (1, 2), smax = 1)
@assert low_cap_global.certified

above_cap_toric = branch_control_toric(13)
above_cap_branches = Solve._toric_branch_analysis(
    above_cap_toric;
    max_branch_variables = Solve.TORIC_MAX_BRANCH_VARIABLES)
@assert !above_cap_branches.certified
@assert length(above_cap_branches.branch_variables) == 13
@assert isempty(above_cap_branches.branches)
@assert above_cap_branches.survivors == big(2)^13
above_default_cover = Solve._toric_branch_analysis(
    above_cap_toric; max_branch_variables = 13)
@assert above_default_cover.certified
@assert above_default_cover.closed == length(above_default_cover.branches) == 2^13
@assert length(Set(row.mask for row in above_default_cover.branches)) == 2^13
above_cap_analysis = (
    toric = above_cap_toric,
    branches = above_cap_branches)
above_cap_branch_candidates =
    Solve.Witness.toric_branch_membership_candidates(
        above_cap_analysis; degree_bounds = (1, 2), smax = 1)
@assert !above_cap_branch_candidates.certified
@assert isempty(above_cap_branch_candidates.hits)
@assert above_cap_branch_candidates.reason ==
        "structural branch partition is not materialized"

# Machine-word overflow must never turn a non-materialized exponential cover
# into a vacuously certified empty partition.  R4_005 currently exposes 92
# residual nonunits, for which Int arithmetic previously made both 2^92 and
# 1<<92 equal zero on the supported 64-bit runtime.
overflow_cap_toric = branch_control_toric(92)
overflow_cap_branches = Solve._toric_branch_analysis(
    overflow_cap_toric;
    max_branch_variables = Solve.TORIC_MAX_BRANCH_VARIABLES)
@assert !overflow_cap_branches.certified
@assert overflow_cap_branches.survivors == big(2)^92
overflow_cap_candidates =
    Solve.Witness.toric_branch_membership_candidates((
        toric = overflow_cap_toric,
        branches = overflow_cap_branches))
@assert !overflow_cap_candidates.certified
@assert isempty(overflow_cap_candidates.hits)
@assert overflow_cap_candidates.reason ==
        "structural branch partition is not materialized"

above_cap_global = Solve.Witness.toric_global_membership_candidate(
    above_cap_analysis; degree_bounds = (1, 2), smax = 1)
@assert above_cap_global.certified
above_cap_doc = Dict{String,Any}(
    "context" => Dict{String,Any}(
        "branch_closure_policy" =>
            "global_exact_localized_membership@v1"),
    "toric_global_membership_witness" =>
        Solve.Witness._toric_global_membership_document(
            above_cap_analysis, above_cap_global))
above_cap_replay = Solve.Witness._replay_toric_global_membership(
    above_cap_doc, above_cap_analysis)
@assert above_cap_replay.replayed
@assert above_cap_replay.checks[
    "global_localized_ideal_closed"]

# Positive control: the Fibonacci pentagon system has an exact fusion-category
# realization, so the full-determinant toric checker must retain a branch.
fib_labels = ["1", "t"]
fib_unit = "1"
fib_N = Dict(
    ("1", "1", "1") => 1, ("1", "t", "t") => 1,
    ("t", "1", "t") => 1, ("t", "t", "1") => 1,
    ("t", "t", "t") => 1)
fib_Nc(a, b, c) = get(fib_N, (a, b, c), 0) > 0
fib_keys = Solve.pentagon_keys(fib_labels, fib_unit, fib_Nc)
fib_fixed = Solve.gauge_fixed_keys(
    fib_keys, fib_labels, fib_unit, fib_Nc)
_, _, _, fib_gens = Solve.pentagon_system(
    fib_labels, fib_unit, fib_Nc, fib_keys, fib_fixed)
fib_sparse = [
    Solve.Presolve.sp_from_sparse_terms(
        zip(
            Singular.exponent_vectors(generator),
            (Rational{BigInt}(Singular.QQ(coefficient))
             for coefficient in Singular.coefficients(generator))))
    for generator in fib_gens]
fib_units = Solve.m1_unit_keys(fib_keys)
fib_red, fib_trace, fib_inconsistent, _ =
    Solve.Presolve.presolve_sparse(
        fib_sparse, length(fib_keys);
        units = fib_units, budget_s = Inf,
        localized_monomial_zeros = false)
@assert !fib_inconsistent
fib_kept = sort!(collect(
    setdiff(Set(eachindex(fib_keys)), Set(first.(fib_trace)))))
fib_toric = Solve._toric_full_determinant_analysis(
    fib_red, fib_trace, fib_kept, length(fib_keys), fib_units,
    fib_keys, fib_labels, fib_unit, fib_Nc)
@assert !fib_toric.certified
@assert fib_toric.branches.survivors > 0

# A rank-zero M1 gauge basis is still a globally covering partial gauge.
# Fibonacci's required non-M1 zero chart must replay without inventing a
# fixed coordinate; flipping its metadata cannot retain the proof.
@assert isempty(Solve.m1_gauge_fixed_keys(fib_keys, fib_labels, fib_unit, fib_Nc))
mktempdir() do directory
    strata = Solve.pentagon_strata_certificate(
        fib_labels, fib_unit, fib_Nc; witness_dir = directory,
        strata_cover = "per_pivot", knife_only = true)
    @assert strata["certified"] && strata["m1_pivots"] == 0
    @assert strata["strata_pivots"] == 1
    path = joinpath(directory, only(strata["strata"])["witness"]["file"])
    document = JSON.parsefile(path)
    @assert document["context"]["gauge_fixed"] === false
    @assert document["context"]["gauge_mode"] == "m1_basis"
    @assert document["context"]["localization_model"] == "rabinowitsch_factors@v1"
    @assert Solve.Witness.replay_pentagon(path, fib_labels, fib_unit, fib_Nc)["replayed"]
    document["context"]["gauge_fixed"] = true
    rejected = try
        !Solve.Witness._replay_localized_pentagon(
            document, fib_labels, fib_unit, fib_Nc)["replayed"]
    catch error
        error isa ErrorException && occursin("gauge metadata", error.msg)
    end
    @assert rejected
end

# Statistics-only gauge diagnostics must never enter the optional bounded
# Groebner fallback.  Fibonacci closes from direct exact identities alone, so
# disabling that fallback preserves the complete exact complement.
fib_direct_gauge = Solve.c4_cost_aware_gauge_complement(
    fib_labels, fib_unit, fib_Nc;
    degree_bounds = (1, 2), smax = 1, bounded_fallback = false)
@assert fib_direct_gauge[:complete]
@assert fib_direct_gauge[:direct_candidate_hits] > 0
@assert fib_direct_gauge[:bounded_candidates_attempted] == 0
@assert Solve.c4_gauge_basis(
    fib_keys, fib_labels, fib_unit, fib_Nc,
    fib_direct_gauge[:complement]) == fib_fixed

# A bounded chart-selector miss is not a missing mathematical chart.  The
# completion boundary must substitute the deterministic exact full-rank
# complement and retain an empty hint set.
fib_default_fixed = Solve.gauge_fixed_keys(
    fib_keys, fib_labels, fib_unit, fib_Nc)
fake_incomplete_selection = Dict{Symbol,Any}(
    :complete => false,
    :complement => Int[],
    :hints => Dict{Int,Dict{Symbol,Any}}(),
    :candidate_rows => 1,
    :candidate_hits => 0,
    :direct_candidate_hits => 0,
    :bounded_candidates_attempted => 1,
    :full_rank => 1,
    :m1_rank => 0)
fallback_chart = Solve._c4_exact_chart_from_selection(
    fib_keys, fib_labels, fib_unit, fib_Nc, fib_default_fixed,
    fib_units, fake_incomplete_selection)
expected_fallback_complement = sort!([
    i for i in fib_default_fixed if !(i in fib_units)])
@assert fallback_chart.selection[:source] ==
        "cost_aware_fallback_default"
@assert fallback_chart.selection[:complement] ==
        expected_fallback_complement
@assert isempty(fallback_chart.selection[:hints])
@assert fallback_chart.fixed == Solve.c4_gauge_basis(
    fib_keys, fib_labels, fib_unit, fib_Nc,
    expected_fallback_complement)

# A completed standard basis can still spend a long time reducing successive
# localization powers.  The bounded production path must expose the exact
# 0..smax ladder, and observer failure must not change the first zero
# remainder.
membership_progress = Any[]
observed_membership_power = Solve.Witness._bounded_membership_probe(
    Rlocal, [ulocal^2], ulocal, 3, 2, "std";
    progress = (event, db, selected, power, seconds) ->
        push!(membership_progress,
              (event, db, selected, power, seconds)))
@assert observed_membership_power == 2
@assert first.(membership_progress) == [
    "attempt_membership_power[1/4,s=0]",
    "done_membership_power[1/4,s=0,hit=false]",
    "attempt_membership_power[2/4,s=1]",
    "done_membership_power[2/4,s=1,hit=false]",
    "attempt_membership_power[3/4,s=2]",
    "done_membership_power[3/4,s=2,hit=true]"]
@assert getindex.(membership_progress, 2) == fill(2, 6)
@assert getindex.(membership_progress, 3) == fill(1, 6)
@assert Solve.Witness._bounded_membership_probe(
    Rlocal, [ulocal^2], ulocal, 3, 2, "std") ==
    observed_membership_power
@assert Solve.Witness._bounded_membership_probe(
    Rlocal, [ulocal^2], ulocal, 3, 2, "std";
    progress = (_args...) ->
        error("broken membership progress sink")) ==
    observed_membership_power

# Native Singular reduction protocol must remain visible inside each ladder
# step; otherwise a single difficult normal-form computation could still be an
# hours-long black box between the structured start/return events.
membership_basis = Singular.std(Singular.Ideal(Rlocal, ulocal^2))
membership_protocol_path, membership_protocol_handle = mktemp()
close(membership_protocol_handle)
old_native_protocol_enabled = Solve.C4_NATIVE_PROTOCOL_ENABLED[]
native_membership_power = try
    Solve.C4_NATIVE_PROTOCOL_ENABLED[] = true
    open(membership_protocol_path, "w") do handle
        redirect_stdout(handle) do
            Solve.Witness._membership_power(
                Rlocal, ulocal, membership_basis, 3;
                progress = (_args...) -> nothing,
                degBound = 2,
                selected = 1)
        end
    end
finally
    Solve.C4_NATIVE_PROTOCOL_ENABLED[] = old_native_protocol_enabled
end
membership_protocol_raw = read(membership_protocol_path, String)
rm(membership_protocol_path)
@assert native_membership_power == observed_membership_power
@assert !isempty(membership_protocol_raw)

monomial_probe = Solve.Witness.bounded_membership_candidate(
    Rlocal, [ulocal^2 * vlocal^3, zlocal + 1];
    bub = ulocal * vlocal, smax = 8, degree_bounds = (2,))
@assert monomial_probe !== nothing
@assert monomial_probe.method == "direct_monomial"
@assert monomial_probe.s == 3
@assert monomial_probe.indices == [1]

pair_gens = [vlocal^2 + zlocal * (ulocal + vlocal * zlocal),
             ulocal * zlocal]
pair_probe = Solve.Witness.bounded_membership_candidate(
    Rlocal, pair_gens; bub = ulocal * vlocal, smax = 8,
    degree_bounds = (2,))
@assert pair_probe !== nothing
@assert pair_probe.method == "direct_localized_pair"
@assert pair_probe.s == 2
@assert pair_probe.indices == [1, 2]
@assert Solve.Witness._direct_membership(
    Rlocal, [pair_gens[1], ulocal * zlocal^2],
    ulocal * vlocal, 8) === nothing
@assert Solve.Witness.bounded_membership_candidate(
    Rlocal, pair_gens; bub = ulocal * vlocal, smax = 8,
    degree_bounds = (2,), core_priority = [1],
    search_strategy = "priority_only") === nothing

# Check the closed exponent inequalities against exact polynomial division,
# including nonsquarefree bubbles and a prescribed power above the minimum.
for beta in 1:3, tau in 0:3, gamma in 0:3
    b = -2 * ulocal^beta * vlocal
    t = 3 * vlocal^tau
    f = t + zlocal * (ulocal + vlocal*zlocal)
    g = -5 * ulocal^gamma * zlocal
    minimum_s = first(s for s in 0:8 if begin
        divides_t, A = Singular.divides(b^s, t)
        divides_t && first(Singular.divides(A * (f - t), g))
    end)
    for bound in unique([max(0, minimum_s - 1), minimum_s, minimum_s + 1])
        direct = Solve.Witness._direct_membership(Rlocal, [f, g], b, bound)
        @assert (direct === nothing) == (bound < minimum_s)
        if direct !== nothing
            @assert direct.s == minimum_s
            @assert sum(c * [f, g][i] for (i, c) in direct.cofactors) == b^minimum_s
            forced = Solve.Witness._direct_membership(
                Rlocal, [f, g], b, bound; required_power = bound)
            @assert forced.s == bound
            @assert sum(c * [f, g][i] for (i, c) in forced.cofactors) == b^bound
        end
    end
end

# The support selector has no coefficient-field authority. Exact nonrational
# coefficients still have to divide, serialize and replay in the declared field.
mktempdir() do staging
    Kdirect, zeta = Solve.Nemo.cyclotomic_field(5)
    Sdirect = Singular.CoefficientRing(Kdirect)
    Rd, (ud, vd, xd) = Singular.polynomial_ring(Sdirect, ["u", "v", "x"])
    gens = [Sdirect(zeta)*vd^2 + xd*(ud+vd*xd), Sdirect(zeta^2)*ud*xd]
    bubble = ud*vd
    file = joinpath(staging, "direct.json")
    Solve.Witness.emit_empty(file, Rd, gens; bub = bubble, smax = 3,
        system = "direct_field_control", K = Kdirect, conductor = 5)
    doc = JSON.parsefile(file)
    conv, T = Solve.Witness._convT(Kdirect)
    sparse = [Solve.Witness.sing2sp(g, 3, conv, T) for g in gens]
    bub = Solve.Witness.sing2sp(bubble, 3, conv, T)
    @assert doc["s"] == 2
    @assert Solve.Witness._replay(doc, sparse, Kdirect; expected_bub = bub)["replayed"]
    doc["cofactors"][1]["1"] = []
    @assert !Solve.Witness._replay(doc, sparse, Kdirect; expected_bub = bub)["replayed"]
end

pair_path = tempname()
Solve.Witness.emit_empty(
    pair_path, Rlocal, pair_gens; bub = ulocal * vlocal, smax = 8,
    system = "localized_pair_regression", degBound = 2,
    exact_core = pair_probe.indices, exact_power = pair_probe.s)
pair_doc = JSON.parsefile(pair_path)
@assert pair_doc["s"] == 2
@assert Set(keys(pair_doc["cofactors"][1])) == Set(["1", "2"])
@assert pair_doc["context"]["generator_core"]["strategy"] ==
        "direct_localized_pair_identity"

entry = JSON.parsefile(joinpath(@__DIR__, "..", "..", "kb", "objects", "NOCAT__R4_010.json"))
obj = entry["payload"]["object"]
labels = String.(obj["labels"])
unit = String(obj["unit"])
Nd = Dict{Tuple{String,String,String},Int}()
for t in obj["N"]
    Nd[(String(t[1]), String(t[2]), String(t[3]))] = Int(t[4])
end
Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0

envkeys = ["AUTOTQFT_PENTAGON_ENGINE", "AUTOTQFT_PENTAGON_PRESOLVE",
           "AUTOTQFT_PRESOLVE_UNITS", "AUTOTQFT_C4_CERTIFICATE_FIRST",
           "AUTOTQFT_C4_GAUGE_BASIS",
           "AUTOTQFT_C4_GAUGE_COMPLEMENT",
           "AUTOTQFT_C4_EXACT_GB",
           "AUTOTQFT_C4_EXACT_PROBE_BUDGET",
           "AUTOTQFT_C4_STRATA_COVER",
           "AUTOTQFT_C4_TORIC_FULL_DETERMINANT",
           "AUTOTQFT_C4_TORIC_EXACT_PROBE_BUDGET",
           "AUTOTQFT_C4_TORIC_MAX_BRANCH_VARIABLES"]
saved = Dict(k => get(ENV, k, nothing) for k in envkeys)
function restore_env()
    for (k, v) in saved
        v === nothing ? delete!(ENV, k) : (ENV[k] = v)
    end
end

try
    # A retired or unknown engine cannot silently select a different solver.
    # Reject it before constructing a gauge slice or entering exact algebra.
    for engine in ("msolve", "unknown-engine")
        ENV["AUTOTQFT_PENTAGON_ENGINE"] = engine
        unavailable = Solve.solve_pentagon(labels, unit, Nc)
        @assert unavailable isa Solve.PentagonUnresolved
        @assert unavailable.evidence == Dict(
            "stage" => "pentagon.config", "engine" => engine)
    end
    ENV["AUTOTQFT_PENTAGON_ENGINE"] = "singular"
    delete!(ENV, "AUTOTQFT_PENTAGON_PRESOLVE")
    delete!(ENV, "AUTOTQFT_PRESOLVE_UNITS")
    delete!(ENV, "AUTOTQFT_C4_GAUGE_BASIS")
    delete!(ENV, "AUTOTQFT_C4_GAUGE_COMPLEMENT")
    delete!(ENV, "AUTOTQFT_C4_EXACT_GB")
    delete!(ENV, "AUTOTQFT_C4_EXACT_PROBE_BUDGET")
    delete!(ENV, "AUTOTQFT_C4_STRATA_COVER")
    ENV["AUTOTQFT_C4_TORIC_FULL_DETERMINANT"] = "0"
    delete!(ENV, "AUTOTQFT_C4_TORIC_EXACT_PROBE_BUDGET")
    ENV["AUTOTQFT_C4_TORIC_MAX_BRANCH_VARIABLES"] = "12"

    # The localized-first strategy changes only the exact
    # presentation sent to the untrusted engine.  On a positive control it
    # must return the same F tables as the historical affine-first route, and
    # the independent completeness witness must reconstruct the declared
    # unit-content normalization from N plus the trace.
    ENV["AUTOTQFT_PENTAGON_PRESOLVE"] = "1"
    ENV["AUTOTQFT_PRESOLVE_UNITS"] = "1"
    ENV["AUTOTQFT_C4_CERTIFICATE_FIRST"] = "0"
    ENV["AUTOTQFT_C4_EXACT_GB"] = "std"
    fib_affine_first = Solve.solve_pentagon(
        fib_labels, fib_unit, fib_Nc)
    @assert fib_affine_first isa Solve.PentagonSolved
    ENV["AUTOTQFT_C4_EXACT_GB"] =
        Solve.C4_LOCALIZED_M1_STRATEGY
    localized_progress_io = IOBuffer()
    prior_progress_io = Solve.C4_EXACT_GB_PROGRESS_IO[]
    fib_localized_first = nothing
    try
        Solve.C4_EXACT_GB_PROGRESS_IO[] = localized_progress_io
        fib_localized_first = Solve.solve_pentagon(
            fib_labels, fib_unit, fib_Nc)
    finally
        Solve.C4_EXACT_GB_PROGRESS_IO[] = prior_progress_io
    end
    @assert fib_localized_first isa Solve.PentagonSolved
    localized_progress_raw = String(take!(localized_progress_io))
    @assert occursin("\"stage\":\"presentation_ready\"",
                     localized_progress_raw)
    @assert occursin("presentation_generators=2",
                     localized_progress_raw)
    @assert occursin("quotient_unit_inference_start", localized_progress_raw)
    @assert occursin("quotient_sparse_presolve_returned", localized_progress_raw)
    @assert fib_localized_first.evidence["quotient_presolve_eliminations"] > 0
    @assert fib_localized_first.solutions ==
            fib_affine_first.solutions
    @assert fib_localized_first.evidence[
        "generator_normalization"] ==
        "m1_unit_content_scalar_dedup@v1"
    fib_completeness_path = tempname()
    fib_witness_progress_events = Any[]
    fib_completeness = Solve.pentagon_completeness(
        fib_labels, fib_unit, fib_Nc,
        length(fib_localized_first.solutions);
        witness = fib_completeness_path,
        proof_context = fib_localized_first.proof_context,
        progress =
            (event, iteration, selected, basis_size, remaining;
             details...) -> push!(
                fib_witness_progress_events,
                (event, iteration, selected, basis_size, remaining,
                 Dict(details))))
    @assert fib_completeness["certified"] === true
    @assert fib_completeness["trust"] == "witnessed"
    @assert fib_completeness["localization"][
        "generator_normalization"] ==
        "m1_unit_content_scalar_dedup@v1"
    fib_completeness_doc = JSON.parsefile(fib_completeness_path)
    @assert fib_completeness_doc["context"][
        "generator_normalization"] ==
        "m1_unit_content_scalar_dedup@v1"
    @assert fib_completeness["replay"]["checks"][
        "binding_generator_normalization"] === true
    @assert fib_completeness["quotient_reduction_rounds"] > 0
    @assert !isempty(fib_completeness_doc["context"]["quotient_reductions"])
    @assert all(round["trace_exact"] for round in
        fib_completeness["replay"]["checks"]["quotient_reductions"])
    for change! in (
            doc -> delete!(doc["context"], "quotient_reductions"),
            doc -> pop!(doc["cofactors"]),
            doc -> (doc["claim"]["vdim"] += 1),
            doc -> (doc["claim"]["kind"] = "unsupported"),
            doc -> push!(doc["context"]["quotient_reductions"][1]["kept_indices"], 9999))
        altered = deepcopy(fib_completeness_doc)
        change!(altered)
        @assert !Solve.Witness._replay_localized_pentagon(
            altered, fib_labels, fib_unit, fib_Nc)["replayed"]
    end
    # Opt-in inference is independently reconstructed from N and the full
    # presolve trace by the existing positive completeness witness boundary.
    for mode in ("binomial_unit_content_scalar_dedup@v1",
                 "polynomial_unit_content_scalar_dedup@v1")
        quotient_context = deepcopy(fib_localized_first.proof_context)
        quotient_context[:generator_normalization] = mode
        quotient_witness_path = tempname()
        quotient_completeness = Solve.pentagon_completeness(
            fib_labels, fib_unit, fib_Nc,
            length(fib_localized_first.solutions);
            witness=quotient_witness_path, proof_context=quotient_context)
        @assert quotient_completeness["certified"] === true
        @assert quotient_completeness["replay"]["checks"]["binding_gens_sha256"] === true
        @assert Solve.Witness.replay_pentagon(
            quotient_witness_path, fib_labels, fib_unit, fib_Nc)["replayed"] === true
    end
    @assert filter(event -> startswith(event, "completeness_") ||
        (startswith(event, "witness_") && !startswith(event, "witness_replay_")),
        first.(fib_witness_progress_events)) == [
        "completeness_ideal_start",
        "completeness_ideal_returned",
        "completeness_basis_start",
        "completeness_basis_returned",
        "witness_reduced_basis_start",
        "witness_reduced_basis_returned",
        "witness_lift_start",
        "witness_lift_returned",
        "witness_serialization_start",
        "witness_serialization_returned"]
    @assert all(event in first.(fib_witness_progress_events) for event in (
        "quotient_sparse_presolve_returned", "witness_replay_original_generators_returned",
        "witness_replay_trace_returned", "witness_replay_quotient_returned",
        "witness_replay_cofactors_returned", "witness_replay_membership_returned",
        "witness_replay_buchberger_returned", "witness_replay_standard_monomials_returned",
        "witness_replay_groebner_returned"))
    @assert all(event[5] == 0 for event in fib_witness_progress_events
        if startswith(event[1], "witness_replay_") && endswith(event[1], "_returned"))
    fib_plain_witness_path = tempname()
    fib_plain_witness = Solve.pentagon_completeness(
        fib_labels, fib_unit, fib_Nc,
        length(fib_localized_first.solutions);
        witness = fib_plain_witness_path,
        proof_context = fib_localized_first.proof_context)
    @assert fib_plain_witness["certified"] === true
    @assert read(fib_plain_witness_path) == read(fib_completeness_path)

    completeness_events = Any[]
    fib_observed_completeness = Solve.pentagon_completeness(
        fib_labels, fib_unit, fib_Nc,
        length(fib_localized_first.solutions);
        proof_context = fib_localized_first.proof_context,
        progress =
            (event, iteration, selected, basis_size, remaining;
             details...) -> push!(
                completeness_events,
                (event, iteration, selected, basis_size, remaining,
                 Dict(details))))
    @assert fib_observed_completeness["certified"] === true
    completeness_stages = filter(event -> startswith(event, "completeness_"),
        first.(completeness_events))
    @assert completeness_stages == [
        "completeness_ideal_start",
        "completeness_ideal_returned",
        "completeness_basis_start",
        "completeness_basis_returned"]
    @assert all(event[3] == fib_completeness_doc["n_gens"] for event in
        completeness_events if startswith(event[1], "completeness_"))
    @assert completeness_events[end][4] > 0
    fib_broken_progress_completeness = Solve.pentagon_completeness(
        fib_labels, fib_unit, fib_Nc,
        length(fib_localized_first.solutions);
        proof_context = fib_localized_first.proof_context,
        progress = (args...; kwargs...) -> error("broken progress sink"))
    @assert fib_broken_progress_completeness ==
            fib_observed_completeness

    # The complete fallback atlas has a natural leaf denominator, but its
    # expensive work lives inside each leaf.  Exercise the production atlas
    # path and require system, exact-GB, extraction, witness, and replay
    # boundaries without letting a broken observer alter its result.
    fib_atlas_progress = Any[]
    fib_atlas = Solve.enumerate_full_ideal_child_atlas(
        fib_labels, fib_unit, fib_Nc, mktempdir();
        preferred_complement = expected_fallback_complement,
        progress = (event, details) ->
            push!(fib_atlas_progress, (event, details)))
    @assert fib_atlas isa Solve.FullIdealAtlasSolved
    fib_atlas_events = first.(fib_atlas_progress)
    @assert fib_atlas_events[1:4] == [
        "tree_start", "tree_returned",
        "determinants_start", "determinants_returned"]
    fib_atlas_leaf_count =
        Int(fib_atlas.certificate["n_leaves"])
    fib_atlas_zero_dimensional = count(
        row -> Int(row["dimension"]) == 0,
        fib_atlas.certificate["leaves"])
    for event in (
            "leaf_start",
            "leaf_system_start", "leaf_system_returned",
            "leaf_dimension_start", "leaf_dimension_returned",
            "leaf_witness_reduced_basis_start",
            "leaf_witness_reduced_basis_returned",
            "leaf_witness_lift_start",
            "leaf_witness_lift_returned",
            "leaf_witness_serialization_start",
            "leaf_witness_serialization_returned",
            "leaf_done",
            "atlas_replay_leaf_start",
            "atlas_replay_leaf_returned")
        @assert count(==(event), fib_atlas_events) ==
                fib_atlas_leaf_count
    end
    @assert count(
        event -> event in (
            "leaf_groebner_stdfglm_returned",
            "leaf_groebner_direct_lex_fallback_returned"),
        fib_atlas_events) == fib_atlas_leaf_count
    @assert count(==("leaf_root_extraction_start"),
                  fib_atlas_events) ==
            fib_atlas_zero_dimensional
    @assert count(==("leaf_root_extraction_returned"),
                  fib_atlas_events) ==
            fib_atlas_zero_dimensional
    @assert fib_atlas_events[end - 1:end] == [
        "atlas_replay_leaf_returned",
        "atlas_replay_returned"]
    for (event, details) in fib_atlas_progress
        startswith(event, "leaf_") ||
            startswith(event, "atlas_replay_leaf_") ||
            continue
        @assert 1 <= details.position <= fib_atlas_leaf_count
        @assert details.total == fib_atlas_leaf_count
    end

    fib_broken_atlas = Solve.enumerate_full_ideal_child_atlas(
        fib_labels, fib_unit, fib_Nc, mktempdir();
        preferred_complement = expected_fallback_complement,
        progress = (_args...) -> error("broken atlas progress sink"))
    @assert fib_broken_atlas isa Solve.FullIdealAtlasSolved
    @assert fib_broken_atlas.solutions == fib_atlas.solutions
    @assert fib_broken_atlas.origins == fib_atlas.origins
    @assert [
        (row["leaf_id"], row["kind"], row["dimension"],
         row["vdim"], row["distinct_points"], row["extracted"],
         row["witness"]["sha256"], row["replay"]["checks"])
        for row in fib_broken_atlas.certificate["leaves"]] == [
        (row["leaf_id"], row["kind"], row["dimension"],
         row["vdim"], row["distinct_points"], row["extracted"],
         row["witness"]["sha256"], row["replay"]["checks"])
        for row in fib_atlas.certificate["leaves"]]

    # A nonreduced quotient exercises the trace-form inner denominators.  The
    # observer sees exact product/trace/Gram/rank phases, while a broken sink
    # leaves the exact rank unchanged.
    trace_ring, trace_vars = Singular.polynomial_ring(
        Singular.QQ, ["trace_x", "trace_y"];
        ordering = :degrevlex)
    trace_basis = Singular.std(Singular.Ideal(
        trace_ring, [trace_vars[1]^2, trace_vars[2]^2]))
    trace_progress = Any[]
    observed_trace_rank = Solve.Witness.trace_form_rank_singular(
        trace_basis; ordering = :degrevlex,
        progress =
            (event, iteration, selected, basis_size, remaining;
             details...) -> push!(
                trace_progress,
                (event, iteration, selected, basis_size, remaining,
                 Dict(details))))
    @assert observed_trace_rank == 1
    trace_events = first.(trace_progress)
    for event in (
            "trace_form_reduced_basis_start",
            "trace_form_reduced_basis_returned",
            "trace_form_standard_monomials_start",
            "trace_form_standard_monomials_returned",
            "trace_form_products_start",
            "trace_form_products_returned",
            "trace_form_basis_traces_start",
            "trace_form_basis_traces_returned",
            "trace_form_gram_start",
            "trace_form_gram_returned",
            "trace_form_rank_start",
            "trace_form_rank_returned")
        @assert event in trace_events
    end
    @assert Solve.Witness.trace_form_rank_singular(
        trace_basis; ordering = :degrevlex,
        progress = (_args...; _details...) ->
            error("broken trace-form progress sink")) ==
        observed_trace_rank

    # Empty candidates from the same strategy remain non-authoritative until
    # the normalized all-M1 Rabinowitsch witness is independently rebuilt and
    # replayed.  This closes the negative route as well as the positive-count
    # route above.
    localized_empty = Solve.solve_pentagon(labels, unit, Nc)
    @assert localized_empty isa Solve.PentagonEmptyCandidate
    @assert localized_empty.evidence["method"] ==
        "all_m1_normalized_rabinowitsch_reduced_ideal_dim"
    @assert localized_empty.evidence["generator_normalization"] ==
        "m1_unit_content_scalar_dedup@v1"
    # Certification consumes its operational handoff; retain a separate
    # shallow context for this second presentation before that release.
    quotient_empty = Solve.PentagonEmptyCandidate(
        copy(localized_empty.evidence), copy(localized_empty.proof_context))
    broken_observer_empty = Solve.PentagonEmptyCandidate(
        copy(localized_empty.evidence), copy(localized_empty.proof_context))
    localized_empty_dir = mktempdir()
    localized_empty_admitted = Solve.certify_no_categorification(
        labels, unit, Nc, localized_empty, localized_empty_dir)
    @assert localized_empty_admitted isa Solve.PentagonProvedEmpty
    broken_observer_dir = mktempdir()
    broken_observer_calls = Ref(0)
    broken_observer_admitted = Solve.certify_no_categorification(
        labels, unit, Nc, broken_observer_empty, broken_observer_dir;
        progress = (_args...; _details...) -> begin
            broken_observer_calls[] += 1
            error("broken empty-certificate observation sink")
        end)
    @assert broken_observer_calls[] > 0
    @assert broken_observer_admitted isa Solve.PentagonProvedEmpty
    @assert broken_observer_admitted.proof["scope"] == "all_categorifications"
    @assert readdir(broken_observer_dir) == readdir(localized_empty_dir)
    for filename in readdir(localized_empty_dir)
        @assert read(joinpath(broken_observer_dir, filename)) ==
            read(joinpath(localized_empty_dir, filename))
    end
    localized_empty_checks =
        localized_empty_admitted.proof["slice"]["replay"]["checks"]
    @assert localized_empty_checks[
        "binding_generator_normalization"] === true
    @assert localized_empty_checks["binding_gens_sha256"] === true
    @assert localized_empty_checks["binding_n_gens"] === true
    localized_empty_doc = JSON.parsefile(
        joinpath(localized_empty_dir, "slice_empty.json"))
    @assert localized_empty_doc["context"][
        "generator_normalization"] ==
        "m1_unit_content_scalar_dedup@v1"
    # Qualify the opt-in negative witness from the same complete ideal.
    for mode in ("binomial_unit_content_scalar_dedup@v1",
                 "polynomial_unit_content_scalar_dedup@v1")
        negative_candidate = Solve.PentagonEmptyCandidate(
            copy(quotient_empty.evidence), copy(quotient_empty.proof_context))
        negative_context = negative_candidate.proof_context
        negative_full = [Solve.Presolve.sp_from_sparse_terms(zip(
            Singular.exponent_vectors(p),
            (Solve.Presolve.Q(Singular.QQ(c)) for c in Singular.coefficients(p))))
            for p in negative_context[:gens]]
        negative_normalized = Solve._toric_compact_localized_generators(
            negative_full, Solve._localized_quotient_units(negative_full;
                binomial_only=mode == "binomial_unit_content_scalar_dedup@v1"))
        negative_ring = negative_context[:ring]
        negative_context[:gens] = [Solve._singular_sparse_poly(
            negative_ring, p, length(Singular.gens(negative_ring))) for p in negative_normalized]
        negative_context[:generator_normalization] =
            negative_candidate.evidence["generator_normalization"] = mode
        pop!(negative_context, :core_indices, nothing)
        pop!(negative_context, :core_power, nothing)
        quotient_empty_admitted = Solve.certify_no_categorification(
            labels, unit, Nc, negative_candidate, mktempdir())
        @assert quotient_empty_admitted isa Solve.PentagonProvedEmpty
        @assert quotient_empty_admitted.proof["slice"]["replay"]["checks"][
            "binding_gens_sha256"] === true
    end
    normalization_omitted = deepcopy(localized_empty_doc)
    delete!(
        normalization_omitted["context"],
        "generator_normalization")
    normalization_omitted_path = tempname()
    open(normalization_omitted_path, "w") do io
        write(io, Solve.canonical_json(normalization_omitted))
    end
    normalization_omitted_replay = Solve.Witness.replay_pentagon(
        normalization_omitted_path, labels, unit, Nc)
    @assert normalization_omitted_replay["replayed"] === false
    @assert normalization_omitted_replay["checks"][
        "binding_gens_sha256"] === false

    delete!(ENV, "AUTOTQFT_PENTAGON_PRESOLVE")
    delete!(ENV, "AUTOTQFT_PRESOLVE_UNITS")
    delete!(ENV, "AUTOTQFT_C4_CERTIFICATE_FIRST")
    delete!(ENV, "AUTOTQFT_C4_EXACT_GB")

    # Bare Singular dim=-1 is a candidate, never a theorem.
    plain = Solve.solve_pentagon(labels, unit, Nc)
    @assert plain isa Solve.PentagonEmptyCandidate
    @assert !(plain isa Solve.PentagonProvedEmpty)
    plain_dir = mktempdir()
    admitted = Solve.certify_no_categorification(
        labels, unit, Nc, plain, plain_dir)
    @assert admitted isa Solve.PentagonProvedEmpty
    @assert admitted.proof["scope"] == "all_categorifications"
    @assert admitted.proof["route"] == "gauge_slice_plus_strata"
    @assert admitted.proof["replayed"] === true
    @assert admitted.proof["strata"]["pivots"] ==
            admitted.proof["strata"]["m1_pivots"] +
            admitted.proof["strata"]["strata_pivots"]
    @assert admitted.proof["strata"]["strata_pivots"] ==
            length(admitted.proof["strata"]["strata"])
    @assert admitted.proof["strata"]["m1_pivots"] ==
            length(admitted.proof["strata"]["m1"])
    # This ring's maximal M1-independent gauge subset has codimension one.  The priority
    # basis therefore leaves exactly one explicit lower-stratum proof obligation.
    @assert admitted.proof["strata"]["strata_pivots"] == 1
    @assert admitted.proof["strata"]["strata_gauge"] == "m1_basis"
    @assert admitted.proof["strata"]["strata_cover"] == "product"
    @assert isempty(intersect(Set(admitted.proof["strata"]["m1"]),
                              Set(r["pivot"] for r in admitted.proof["strata"]["strata"])))

    # The localized route must independently replay the trace and reconstructed reduced ideal.
    ENV["AUTOTQFT_PENTAGON_PRESOLVE"] = "1"
    ENV["AUTOTQFT_C4_CERTIFICATE_FIRST"] = "1"
    local_candidate = Solve.solve_pentagon(labels, unit, Nc)
    @assert local_candidate isa Solve.PentagonEmptyCandidate
    @assert local_candidate.evidence["method"] == "certificate_first"
    local_dir = mktempdir()
    # A valid witness from a different chart is not resumable in this chart.
    # Seed both expected paths with old-chart bytes; certification must reject
    # their scope and overwrite them with the current complement's witnesses.
    cost_complement = local_candidate.proof_context[:gauge_complement]
    keys = Solve.pentagon_keys(labels, unit, Nc)
    units = Solve.m1_unit_keys(keys)
    duplicate_rejected = try
        Solve.c4_gauge_basis(
            keys, labels, unit, Nc,
            vcat(cost_complement, [first(cost_complement)]))
        false
    catch
        true
    end
    @assert duplicate_rejected
    alternate = nothing
    for i in eachindex(keys)
        (i in units || i in cost_complement) && continue
        candidate_complement = [i]
        try
            Solve.c4_gauge_basis(
                keys, labels, unit, Nc, candidate_complement)
            alternate = candidate_complement
            break
        catch
        end
    end
    @assert alternate !== nothing
    old_explicit = get(ENV, "AUTOTQFT_C4_GAUGE_COMPLEMENT", nothing)
    alternate_dir = mktempdir()
    alternate_admitted = try
        ENV["AUTOTQFT_C4_GAUGE_COMPLEMENT"] = join(alternate, ",")
        alternate_candidate = Solve.solve_pentagon(labels, unit, Nc)
        @assert alternate_candidate isa Solve.PentagonEmptyCandidate
        Solve.certify_no_categorification(
            labels, unit, Nc, alternate_candidate, alternate_dir)
    finally
        old_explicit === nothing ?
            delete!(ENV, "AUTOTQFT_C4_GAUGE_COMPLEMENT") :
            (ENV["AUTOTQFT_C4_GAUGE_COMPLEMENT"] = old_explicit)
    end
    @assert alternate_admitted isa Solve.PentagonProvedEmpty
    cp(joinpath(alternate_dir, "slice_empty.json"),
       joinpath(local_dir, "slice_empty.json"))
    old_stratum_ref =
        alternate_admitted.proof["strata"]["strata"][1]["witness"]["file"]
    cp(joinpath(alternate_dir, basename(old_stratum_ref)),
       joinpath(local_dir, "strata_pivot$(only(cost_complement)).json"))
    local_admitted = Solve.certify_no_categorification(
        labels, unit, Nc, local_candidate, local_dir)
    @assert local_admitted isa Solve.PentagonProvedEmpty
    checks = local_admitted.proof["slice"]["replay"]["checks"]
    for check in ("binding_trace_sha256", "binding_trace_encoding", "binding_m1_units",
                  "binding_trace_denominators", "trace_exact",
                  "binding_gens_hash_encoding", "binding_gens_sha256",
                  "cofactor_identity_bub_s")
        @assert checks[check] === true
    end
    @assert checks["trace_denominator_clear_boundaries"] >= 1
    localized_doc = JSON.parsefile(joinpath(local_dir, "slice_empty.json"))
    @assert localized_doc["context"]["gauge_complement_indices"] ==
            cost_complement
    @assert localized_doc["context"]["trace_encoding"] == "sparse_monomials@v1"
    @assert localized_doc["gens_hash_encoding"] == "sparse_stream@v1"
    @assert localized_doc["context"]["generator_core"]["selected"] <=
            localized_doc["context"]["generator_core"]["total"]
    stratum_ref = local_admitted.proof["strata"]["strata"][1]["witness"]["file"]
    stratum_doc = JSON.parsefile(joinpath(local_dir, basename(stratum_ref)))
    @assert stratum_doc["context"]["gauge_mode"] == "m1_basis"
    @assert stratum_doc["context"]["system"] == "strata"
    @assert stratum_doc["context"]["gauge_complement_indices"] ==
            local_admitted.proof["strata"]["gauge_complement_indices"]
    @assert local_admitted.proof["strata"]["strata_cover"] == "per_pivot"

    # Reversible stratum proofs rebuild the partial gauge and zero equation;
    # they cannot be reinterpreted as emptiness of the main slice.
    reversible_strata_dir = mktempdir()
    reversible_strata = Solve.pentagon_strata_certificate(
        labels, unit, Nc; witness_dir = reversible_strata_dir,
        strata_cover = "per_pivot", gauge_complement = cost_complement,
        knife_only = true)
    @assert reversible_strata["certified"]
    reversible_path = joinpath(reversible_strata_dir,
        reversible_strata["strata"][1]["witness"]["file"])
    reversible_doc = JSON.parsefile(reversible_path)
    @assert reversible_doc["context"]["localization_model"] == "rabinowitsch_factors@v1"
    @assert Solve.Witness.replay_pentagon_strata(
        [reversible_path], labels, unit, Nc)[1]["replayed"]
    silent_strata_dir = mktempdir()
    silent_strata = Solve.pentagon_strata_certificate(
        labels, unit, Nc; witness_dir = silent_strata_dir,
        strata_cover = "auto", gauge_complement = cost_complement,
        knife_only = true, progress = (args...; details...) -> error("display only"))
    @assert silent_strata["certified"]
    @assert silent_strata["strata_cover"] == "per_pivot"
    @assert read(joinpath(silent_strata_dir, basename(reversible_path))) ==
            read(reversible_path)
    for change! in (
        doc -> (doc["context"]["gauge_fixed"] = !doc["context"]["gauge_fixed"]),
        doc -> (doc["context"]["gauge_mode"] = "full_basis"),
        doc -> (doc["context"]["pivot_index"] = 0),
        doc -> (doc["context"]["system"] = "pentagon_localized_rabinowitsch"),
        doc -> (doc["context"]["trace_sha256"] = repeat("0",64)),
        doc -> (doc["claim"]["kind"] = "vdim"),
        doc -> (doc["n_gens"] += 1))
        altered = deepcopy(reversible_doc)
        change!(altered)
        rejected = try
            !Solve.Witness._replay_localized_pentagon(altered,labels,unit,Nc)["replayed"]
        catch
            true
        end
        @assert rejected
    end

    # An interrupted outer campaign may have completed proof files without a terminal
    # ring_result.  Resume must replay and reuse those bytes instead of recomputing exact algebra.
    resumed = Solve.certify_no_categorification(
        labels, unit, Nc, local_candidate, local_dir)
    @assert resumed isa Solve.PentagonProvedEmpty
    @assert resumed.proof["slice"]["witness"]["sha256"] ==
            local_admitted.proof["slice"]["witness"]["sha256"]
    @assert all(get(r, "resumed_witness", false) for r in resumed.proof["strata"]["strata"])

    # Negative control: trace mutation cannot retain the theorem.
    witness = joinpath(local_dir, "slice_empty.json")
    tampered = JSON.parsefile(witness)
    tampered["context"]["trace_sha256"] = repeat("0", 64)
    bad = joinpath(local_dir, "tampered_trace.json")
    open(bad, "w") do fh
        write(fh, Solve.canonical_json(tampered))
    end
    replay = Solve.Witness.replay_pentagon(bad, labels, unit, Nc)
    @assert replay["replayed"] === false
    @assert replay["checks"]["binding_trace_sha256"] === false

    # Production toric route: the proposer may cache its exact analysis, but
    # admission independently reconstructs the pentagons, trace, all F-block
    # determinants, Smith reduction, and exhaustive branch partition.
    ENV["AUTOTQFT_C4_TORIC_FULL_DETERMINANT"] = "1"
    toric_candidate = Solve.solve_pentagon(labels, unit, Nc)
    @assert toric_candidate isa Solve.PentagonEmptyCandidate
    @assert toric_candidate.evidence["method"] ==
            "full_associator_determinant_branch_cover"
    @assert toric_candidate.proof_context[:kind] ==
            :toric_branch_slice
    toric_dir = mktempdir()
    toric_admitted = Solve.certify_no_categorification(
        labels, unit, Nc, toric_candidate, toric_dir)
    @assert toric_admitted isa Solve.PentagonProvedEmpty
    toric_path = joinpath(toric_dir, "slice_empty.json")
    toric_doc = JSON.parsefile(toric_path)
    @assert toric_doc["schema"] == "toric-branch-witness@v1"
    @assert toric_doc["context"]["system"] ==
            "pentagon_toric_full_determinant"
    toric_checks = toric_admitted.proof["slice"]["replay"]["checks"]
    for check in (
            "binding_analysis", "binding_determinant_scope",
            "determinant_trace_exact", "branch_partition_exhaustive",
            "binding_branch_closure_policy",
            "binding_branch_membership_partition",
            "all_surviving_branches_membership_closed",
            "all_branches_closed")
        @assert toric_checks[check] === true
    end
    @assert toric_checks["trace_denominator_clear_boundaries"] >= 1

    # Algorithm choices are recorded inputs to exact reconstruction, not a
    # release lock. These changes leave this complete proof's analysis intact.
    for (field, value) in (("smith_transform_limit", 8192),
                           ("smith_full_entry_limit", 3_000_001),
                           ("max_branch_variables", 13))
        changed = deepcopy(toric_doc)
        changed["context"][field] = value
        @assert Solve.Witness._replay_toric_branch_pentagon(
            changed, labels, unit, Nc)["replayed"]
    end
    omitted_limit = deepcopy(toric_doc)
    delete!(omitted_limit["context"], "smith_full_entry_limit")
    @assert Solve.Witness._replay_toric_branch_pentagon(
        omitted_limit, labels, unit, Nc)["replayed"]
    for field in ("smith_transform_limit", "smith_full_entry_limit", "max_branch_variables")
        invalid_values = field == "max_branch_variables" ?
            (nothing, true, "12", 12.0, -1) : (nothing, true, "12", 12.0, -1, 0)
        for value in invalid_values
            malformed = deepcopy(toric_doc)
            malformed["context"][field] = value
            result = Solve.Witness._replay_toric_branch_pentagon(
                malformed, labels, unit, Nc)
            @assert !result["replayed"] && !result["checks"]["binding_toric_policy"]
        end
    end
    # A different exact Smith presentation must be emitted and replayed, not
    # accepted by merely relaxing the metadata checks on a cached analysis.
    mktempdir() do directory
        ENV["AUTOTQFT_C4_TORIC_MAX_BRANCH_VARIABLES"] = "13"
        configured = Solve.solve_pentagon(labels, unit, Nc)
        @assert configured isa Solve.PentagonEmptyCandidate
        ctx = configured.proof_context
        changed_path = joinpath(directory, "slice_empty.json")
        Solve.Witness.emit_toric_branch_empty(changed_path;
            red = ctx[:red], trace = ctx[:trace], kept = ctx[:kept],
            units = ctx[:units], keys = keys, labels = labels, unit = unit, Nc = Nc,
            gauge_complement = ctx[:gauge_complement],
            full_snf_entry_limit = 1, max_branch_variables = 13)
        @assert Solve.Witness.replay_pentagon(changed_path, labels, unit, Nc)["replayed"]
        changed_doc = JSON.parsefile(changed_path)
        @assert changed_doc["analysis"] != toric_doc["analysis"]
        changed_doc["analysis"] = toric_doc["analysis"]
        mismatched = Solve.Witness._replay_toric_branch_pentagon(changed_doc, labels, unit, Nc)
        @assert !mismatched["replayed"] && !mismatched["checks"]["binding_analysis"]
        resume_events = Any[]
        @assert Solve.certify_no_categorification(
            labels, unit, Nc, configured, directory;
            progress = (event, detail) -> push!(resume_events, (event, detail))) isa Solve.PentagonProvedEmpty
        @assert !( ("slice", "reused") in resume_events)
        @assert JSON.parsefile(changed_path)["context"]["smith_full_entry_limit"] ==
            Solve.TORIC_SNF_FULL_ENTRY_LIMIT
        ENV["AUTOTQFT_C4_TORIC_MAX_BRANCH_VARIABLES"] = "12"
    end

    # Both complete witness routes share sparse trace replay, not the
    # presolver. Progress is observable and has no effect on the proof.
    toric_progress = Any[]
    observed_toric = Solve.Witness.replay_pentagon(
        toric_path, labels, unit, Nc;
        progress = (event, details) -> push!(toric_progress, (event, details)))
    @assert observed_toric["checks"] == toric_checks
    @assert Solve.Witness.replay_pentagon(
        toric_path, labels, unit, Nc;
        progress = (_args...) -> error("broken toric replay observer")) == observed_toric
    for event in ("trace_replay_start", "trace_replay_progress", "trace_replay_done")
        @assert event in first.(toric_progress)
    end
    completed_trace = last(filter(row -> first(row) == "trace_replay_progress", toric_progress))[2]
    @assert completed_trace.completed == completed_trace.total == length(toric_doc["context"]["trace"])

    # The cached proposer document is not trusted: changing even one analysis
    # field is rejected by the independent reconstruction.
    toric_doc["analysis"]["branch_cover"]["closed"] =
        Int(toric_doc["analysis"]["branch_cover"]["closed"]) + 1
    bad_toric = joinpath(toric_dir, "tampered_toric_analysis.json")
    open(bad_toric, "w") do fh
        write(fh, Solve.canonical_json(toric_doc))
    end
    toric_replay =
        Solve.Witness.replay_pentagon(bad_toric, labels, unit, Nc)
    @assert toric_replay["replayed"] === false
    @assert toric_replay["checks"]["binding_analysis"] === false
finally
    restore_env()
end

# A concrete exact fusion category over the historical R6_013 tensor is the
# regression that prevents the invalidated NOCAT assertion from returning.
# The verifier checks the based ring, every associator determinant and every
# pentagon equation directly; the toric proposer is not consulted here.
r6013_counterexample = joinpath(
    @__DIR__, "..", "fixtures", "fusion_category",
    "r6_013_toric_counterexample.json")
@assert Solve.Verify.verify_fusion_category(r6013_counterexample)[1] == :PROVED

# R7_038 is likewise an exact positive counterexample, discovered while
# transitioning the former rank-7 timeout to the complete all-M1 localized
# solve.  Keep it in C4's regression surface so a future negative route cannot
# silently re-admit the historical NOCAT assertion.
r7038_counterexample = joinpath(
    @__DIR__, "..", "fixtures", "fusion_category",
    "r7_038_solver_counterexample.json")
@assert Solve.Verify.verify_fusion_category(r7038_counterexample)[1] == :PROVED

println("C4 TEST: ALL PASS")
