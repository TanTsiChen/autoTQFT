#!/usr/bin/env julia

# Exact, release-neutral replay for one member of the A1 levels 5--13 A0.
#
# The adapter consumes one raw/canonical primary presentation and one explicit
# level coordinate.  It does not construct a released family/member identity,
# construction-replay identity, or admission grade.  The included independent
# replay owns the q-integer/q-6j/R reconstruction and general Verify engine.
# scientific-ref:Bonderson_SU2k_q6j_FR@caltech_thesis_2007

using JSON

include(joinpath(@__DIR__, "symmetry_a1_s1_replay.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))
using .ScientificExactVerifierProgress

const FAMILY_LEVELS = Set(5:13)
const EXPECTED_N_COUNTS = Dict(
    5 => 56, 6 => 84, 7 => 120, 8 => 165, 9 => 220,
    10 => 286, 11 => 364, 12 => 455, 13 => 560)
const EXPECTED_F_COUNTS = Dict(
    5 => 633, 6 => 1448, 7 => 2975, 8 => 5636, 9 => 10017,
    10 => 16906, 11 => 27335, 12 => 42626, 13 => 64441)
const EXPECTED_R_COUNTS = Dict(
    5 => 45, 6 => 71, 7 => 105, 8 => 148, 9 => 201,
    10 => 265, 11 => 341, 12 => 430, 13 => 533)

function _family_member_replay(primary, requested_level)
    level = _integer(requested_level, "requested family level")
    _require(level in FAMILY_LEVELS, "level is outside the frozen A1 family A0")
    expected_n = EXPECTED_N_COUNTS[level]
    expected_f = EXPECTED_F_COUNTS[level]
    expected_r = EXPECTED_R_COUNTS[level]
    _require(
        primary isa Dict &&
        Set(keys(primary)) == Set([
            "schema", "level", "standard_zeta", "qfactorial_index_max",
            "spec", "coverage", "producer_checks",
        ]) &&
        primary["schema"] == "symmetry-a1-s1-primary-output@v1" &&
        _integer(primary["level"], "primary level") == level &&
        _integer(primary["qfactorial_index_max"], "q-factorial maximum") ==
            2 * level + 1,
        "raw A1 family primary envelope changed")

    expected = _expected_values(level)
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
        spec["ring"] == "A1-level-$(level)-fusion-ring" &&
        spec["cat"] == "A1-level-$(level)-positive-q6j-gauge" &&
        spec["labels"] == [string(label) for label in 0:level] &&
        spec["unit"] == "0" &&
        spec["unrecognised"] == Any[] &&
        spec["multiplicity_free"] === true,
        "raw A1 family primary spec envelope changed")

    modular_class = _write_spec(spec) do path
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
            labels == [string(label) for label in 0:level] && unit == "0",
            "loaded A1 family basis changed")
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
            length(fusion_actual) == expected_n &&
            length(f_actual) == expected_f &&
            length(r_actual) == expected_r,
            "A1 family exact key denominator changed")

        for ((a, b, c), r_ab) in r_actual
            r_ba = get(r_actual, (b, a, c), nothing)
            _require(r_ba !== nothing, "opposite A1 braiding channel is absent")
            theta_a = expected.zeta^(2 * a * (a + 2))
            theta_b = expected.zeta^(2 * b * (b + 2))
            theta_c = expected.zeta^(2 * c * (c + 2))
            _require(
                r_ab * r_ba == theta_c / (theta_a * theta_b),
                "A1 family monodromy differs from the declared twist")
        end
        for a in 0:level
            dimension_a = expected.qinteger(a + 1)
            canonical_twist = sum(
                expected.qinteger(c + 1) *
                    (a == 0 ? QQBAR(1) : r_actual[(a, a, c)])
                for c in _fusion_outputs(level, a, a);
                init = QQBAR(0)) / dimension_a
            _require(
                canonical_twist == expected.zeta^(2 * a * (a + 2)),
                "canonical A1 family twist reconstructed from R changed")
        end

        # Exactly one general invocation owns the full pentagon and both full
        # hexagons for this member.  There is no sampled/specialized route.
        closed = Verify.verify_closed_scalar_object(
            path;
            progress = verifier_progress_callback(
                "symmetry_a1_exact_verifier", "LEVELS_5_13_REPLAY",
                "level-$(level)-closed-scalar"))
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
            "fusion_nonzero_row_count" => expected_n,
            "required_all_nonunit_F_key_count" => expected_f,
            "emitted_all_nonunit_F_key_count" => expected_f,
            "required_all_nonunit_R_key_count" => expected_r,
            "emitted_all_nonunit_R_key_count" => expected_r,
        ),
        "raw primary coverage differs from the complete member denominator")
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
        "schema" => "symmetry-a1-levels-5-13-member-independent-replay@v1",
        "level" => level,
        "categorical_rank" => level + 1,
        "fusion_nonzero_row_count" => expected_n,
        "all_nonunit_F_key_count" => expected_f,
        "all_nonunit_R_key_count" => expected_r,
        "primary_full_table_compared" => true,
        "independent_formula_reconstruction_passed" => true,
        "general_closed_object_verifier_invocation_count" => 1,
        "pentagon_passed" => true,
        "both_hexagons_passed" => true,
        "modular_class" => modular_class,
        "release_identity_consumed" => false,
        "family_member_identity_constructed" => false,
        "serialized_result_scientific_authority" => false,
        "serialized_result_release_authority" => false,
        "serialized_result_product_authority" => false,
    )
end

function family_member_main(arguments)
    length(arguments) == 2 || throw(ArgumentError(
        "usage: symmetry_a1_levels_5_13_family_replay.jl LEVEL PRIMARY.json"))
    level = tryparse(Int, arguments[1])
    level === nothing && throw(ArgumentError("A1 level must be a base-ten integer"))
    primary = JSON.parsefile(arguments[2]; dicttype = Dict{String,Any})
    JSON.print(stdout, _family_member_replay(primary, level))
    println()
end

if abspath(PROGRAM_FILE) == @__FILE__
    family_member_main(ARGS)
end
