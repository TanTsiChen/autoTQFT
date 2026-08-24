#!/usr/bin/env julia

# Exact, release-neutral replay for the A1 level-14 performance point.
#
# This adapter deliberately accepts the raw primary materializer output.  It
# does not fabricate a released family manifest, family member, construction
# replay identity, or admission grade.  The included replay implementation
# owns the independently reconstructed q-integer/q-6j/R formula and the
# general Verify engine; this adapter binds those primitives to the A0
# level-14 denominator without changing the frozen replay file.
# scientific-ref:Bonderson_SU2k_q6j_FR@caltech_thesis_2007

using JSON

include(joinpath(@__DIR__, "symmetry_a1_s1_replay.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))
using .ScientificExactVerifierProgress

const PERFORMANCE_LEVEL = 14
const EXPECTED_N_COUNT = 680
const EXPECTED_F_COUNT = 94836
const EXPECTED_R_COUNT = 651

function _performance_replay(primary)
    _require(
        primary isa Dict &&
        Set(keys(primary)) == Set([
            "schema", "level", "standard_zeta", "qfactorial_index_max",
            "spec", "coverage", "producer_checks",
        ]) &&
        primary["schema"] == "symmetry-a1-s1-primary-output@v1" &&
        _integer(primary["level"], "primary level") == PERFORMANCE_LEVEL &&
        _integer(primary["qfactorial_index_max"], "q-factorial maximum") == 29,
        "raw A1 level-14 primary envelope changed")

    expected = _expected_values(PERFORMANCE_LEVEL)
    _require(
        Verify.rebuild_algnum(primary["standard_zeta"]) == expected.zeta,
        "raw primary standard root differs from the independent formula")

    spec = primary["spec"]
    _require(
        spec isa Dict &&
        Set(keys(spec)) == Set([
            "schema", "indexing", "ring", "cat", "labels", "unit",
            "N", "F", "R", "unrecognised", "multiplicity_free",
        ]) &&
        spec["schema"] == "spec@v3" &&
        spec["indexing"] == "scalar@v1" &&
        spec["ring"] == "A1-level-14-fusion-ring" &&
        spec["cat"] == "A1-level-14-positive-q6j-gauge" &&
        spec["labels"] == [string(label) for label in 0:PERFORMANCE_LEVEL] &&
        spec["unit"] == "0" &&
        spec["unrecognised"] == Any[] &&
        spec["multiplicity_free"] === true,
        "raw A1 level-14 primary spec envelope changed")

    result = _write_spec(spec) do path
        labels, unit, fusion_raw, f_raw, r_raw = Verify.load_spec(path)
        fusion_actual = Dict{NTuple{3,Int},Int}(
            Tuple(parse(Int, label) for label in key) => value
            for (key, value) in fusion_raw)
        f_actual = Dict{NTuple{6,Int},QQBarFieldElem}(
            Tuple(parse(Int, label) for label in key) => value
            for (key, value) in f_raw)
        r_actual = Dict{NTuple{3,Int},QQBarFieldElem}(
            Tuple(parse(Int, label) for label in key) => value
            for (key, value) in r_raw)
        _require(
            labels == [string(label) for label in 0:PERFORMANCE_LEVEL] &&
            unit == "0",
            "loaded A1 level-14 basis changed")
        _require(
            fusion_actual == expected.fusion,
            "complete primary N table differs from the independent rule")
        _require(
            f_actual == expected.f_values,
            "complete primary F table differs from the independent q-6j formula")
        _require(
            r_actual == expected.r_values,
            "complete primary R table differs from the independent ribbon formula")
        _require(
            length(fusion_actual) == EXPECTED_N_COUNT &&
            length(f_actual) == EXPECTED_F_COUNT &&
            length(r_actual) == EXPECTED_R_COUNT,
            "A1 level-14 exact key denominator changed")

        for ((a, b, c), r_ab) in r_actual
            r_ba = get(r_actual, (b, a, c), nothing)
            _require(r_ba !== nothing, "opposite A1 braiding channel is absent")
            theta_a = expected.zeta^(2 * a * (a + 2))
            theta_b = expected.zeta^(2 * b * (b + 2))
            theta_c = expected.zeta^(2 * c * (c + 2))
            _require(
                r_ab * r_ba == theta_c / (theta_a * theta_b),
                "A1 level-14 monodromy differs from the declared twist")
        end
        for a in 0:PERFORMANCE_LEVEL
            dimension_a = expected.qinteger(a + 1)
            canonical_twist = sum(
                expected.qinteger(c + 1) *
                    (a == 0 ? QQBAR(1) : r_actual[(a, a, c)])
                for c in _fusion_outputs(PERFORMANCE_LEVEL, a, a);
                init = QQBAR(0)) / dimension_a
            _require(
                canonical_twist == expected.zeta^(2 * a * (a + 2)),
                "canonical A1 level-14 twist reconstructed from R changed")
        end

        # One general closed-object invocation owns the complete pentagon and
        # both-hexagon checks.  No sampled or specialized equation route is
        # available in this adapter.
        closed = Verify.verify_closed_scalar_object(
            path;
            progress = verifier_progress_callback(
                "symmetry_a1_exact_verifier", "LEVEL_14_REPLAY",
                "level-14-closed-scalar"))
        _require(
            closed.fusion[1] == :PROVED,
            "general verifier did not prove the complete pentagon")
        _require(
            closed.braided !== nothing && closed.braided[1] == :PROVED,
            "general verifier did not prove both complete hexagons")
        _require(
            closed.classification !== nothing &&
            closed.classification[1] == :MTC_pseudounitary,
            "general verifier did not recover the A1 modular class")
        String(closed.classification[1])
    end

    _require(
        primary["coverage"] == Dict{String,Any}(
            "fusion_nonzero_row_count" => EXPECTED_N_COUNT,
            "required_all_nonunit_F_key_count" => EXPECTED_F_COUNT,
            "emitted_all_nonunit_F_key_count" => EXPECTED_F_COUNT,
            "required_all_nonunit_R_key_count" => EXPECTED_R_COUNT,
            "emitted_all_nonunit_R_key_count" => EXPECTED_R_COUNT,
        ),
        "raw primary coverage is not the complete level-14 denominator")
    _require(
        primary["producer_checks"] == Dict{String,Any}(
            "exact_level_fusion_rule" => true,
            "complete_allowed_nonunit_F_key_universe" => true,
            "complete_allowed_nonunit_R_key_universe" => true,
            "positive_qfactorials_fix_square_root_gauge" => true,
            "pentagon_or_hexagon_authority_claimed" => false,
        ),
        "raw primary producer boundary changed")

    Dict{String,Any}(
        "schema" =>
            "symmetry-a1-level14-performance-independent-replay@v1",
        "level" => PERFORMANCE_LEVEL,
        "categorical_rank" => PERFORMANCE_LEVEL + 1,
        "fusion_nonzero_row_count" => EXPECTED_N_COUNT,
        "all_nonunit_F_key_count" => EXPECTED_F_COUNT,
        "all_nonunit_R_key_count" => EXPECTED_R_COUNT,
        "primary_full_table_compared" => true,
        "independent_formula_reconstruction_passed" => true,
        "general_closed_object_verifier_invocation_count" => 1,
        "pentagon_passed" => true,
        "both_hexagons_passed" => true,
        "modular_class" => result,
        "release_identity_consumed" => false,
        "serialized_result_scientific_authority" => false,
        "serialized_result_release_authority" => false,
        "serialized_result_product_authority" => false,
    )
end

function performance_main(arguments)
    length(arguments) == 1 || throw(ArgumentError(
        "usage: symmetry_a1_level14_performance_replay.jl PRIMARY.json"))
    primary = JSON.parsefile(arguments[1]; dicttype = Dict{String,Any})
    JSON.print(stdout, _performance_replay(primary))
    println()
end

if abspath(PROGRAM_FILE) == @__FILE__
    performance_main(ARGS)
end
