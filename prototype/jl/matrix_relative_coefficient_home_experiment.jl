#!/usr/bin/env julia

"""Read-only experiment for the non-default relative coefficient-home route.

The two inputs are parsed as exact matrix presentations and contribute values
in the same order as the matrix-equivalence pair engine.  This driver does not
reverify either endpoint's categorical profile, decide the pair, write a
database, or expose a resume surface.  Its only result is an operational
summary of exact coefficient-field construction followed by reconstruction
from the emitted descriptor and exact replay of every non-rational value.
"""

include(joinpath(@__DIR__, "src", "MatrixEquivalence.jl"))
using .MatrixEquivalence
import Nemo, SHA

const EXPERIMENT_SCHEMA =
    "matrix-relative-coefficient-home-experiment@v1-candidate"
const EXPERIMENT_SCOPE =
    "coefficient_home_construction_and_exact_replay_only_" *
    "no_category_verdict_no_pair_verdict_no_db_write_no_resume"

function _load_pair_side(path, role, ordinal, progress)
    started = time_ns()
    MatrixEquivalence._emit_progress(
        progress, "RELATIVE_COEFFICIENT_HOME_EXPERIMENT_INPUT_LOAD",
        "PAIR_SIDE", role, ordinal, 2, "STARTED")
    loaded = MatrixEquivalence.Verify._load_matrix_spec_envelope(path)
    side = MatrixEquivalence._pair_side(path, loaded)
    MatrixEquivalence._emit_progress(
        progress, "RELATIVE_COEFFICIENT_HOME_EXPERIMENT_INPUT_LOAD",
        "PAIR_SIDE", role, ordinal, 2, "RETURNED";
        message = "elapsed_ns=$(time_ns() - started)")
    side
end

function _assert_exact_coordinates(home, label)
    for (value, coordinate) in home.val2field
        MatrixEquivalence.CoefficientFields.embedded_value(
            home.field, home.embedding_root, coordinate) == value ||
            error("$label coefficient coordinate failed exact QQBar replay")
    end
    true
end

function relative_coefficient_home_experiment(
        candidate_path, reference_path, profile; progress = nothing)
    profile in ("fusion_category", "braided_fusion_category") ||
        error(
            "relative coefficient-home experiment accepts " *
            "fusion_category or braided_fusion_category")
    braided = profile == "braided_fusion_category"
    subjects = MatrixEquivalence._subject_pair(
        candidate_path, reference_path)
    total_started = time_ns()

    load_started = time_ns()
    candidate = _load_pair_side(
        candidate_path, "candidate", 1, progress)
    reference = _load_pair_side(
        reference_path, "reference", 2, progress)
    values = MatrixEquivalence._pair_values(
        candidate, reference, braided)
    load_elapsed = time_ns() - load_started

    construction_started = time_ns()
    MatrixEquivalence._emit_progress(
        progress, "RELATIVE_COEFFICIENT_HOME_EXPERIMENT_CONSTRUCTION",
        "PAIR_VALUE_SET", "relative-candidate", 1, 1, "STARTED";
        message = "input_values=$(length(values))")
    home = MatrixEquivalence.CoefficientFields.relative_coefficient_home(
        values; progress = progress)
    expected_construction_route = home.field === nothing ?
        "QQ" : MatrixEquivalence.CoefficientFields.COEFFICIENT_HOME_RELATIVE_CANDIDATE_ROUTE
    home.route == expected_construction_route ||
        error("relative coefficient-home experiment used an unexpected route")
    construction_elapsed = time_ns() - construction_started
    MatrixEquivalence._emit_progress(
        progress, "RELATIVE_COEFFICIENT_HOME_EXPERIMENT_CONSTRUCTION",
        "PAIR_VALUE_SET", "relative-candidate", 1, 1, "RETURNED";
        message =
            "route=$(home.route) " *
            "elapsed_ns=$construction_elapsed")

    replay_started = time_ns()
    MatrixEquivalence._emit_progress(
        progress, "RELATIVE_COEFFICIENT_HOME_EXPERIMENT_DESCRIPTOR_REPLAY",
        "PAIR_VALUE_SET", "descriptor-replay", 1, 1, "STARTED")
    replay = MatrixEquivalence.CoefficientFields.coefficient_home_from_descriptor(
        values, home.descriptor; progress = progress)
    replay_elapsed = time_ns() - replay_started
    MatrixEquivalence._emit_progress(
        progress, "RELATIVE_COEFFICIENT_HOME_EXPERIMENT_DESCRIPTOR_REPLAY",
        "PAIR_VALUE_SET", "descriptor-replay", 1, 1, "RETURNED";
        message =
            "route=$(replay.route) elapsed_ns=$replay_elapsed")

    coordinate_started = time_ns()
    MatrixEquivalence._emit_progress(
        progress, "RELATIVE_COEFFICIENT_HOME_EXPERIMENT_EXACT_REPLAY",
        "COEFFICIENT_HOME", "constructed", 1, 2, "STARTED")
    constructed_exact = _assert_exact_coordinates(home, "constructed")
    MatrixEquivalence._emit_progress(
        progress, "RELATIVE_COEFFICIENT_HOME_EXPERIMENT_EXACT_REPLAY",
        "COEFFICIENT_HOME", "constructed", 1, 2, "RETURNED")
    MatrixEquivalence._emit_progress(
        progress, "RELATIVE_COEFFICIENT_HOME_EXPERIMENT_EXACT_REPLAY",
        "COEFFICIENT_HOME", "descriptor-reconstructed", 2, 2, "STARTED")
    reconstructed_exact = _assert_exact_coordinates(
        replay, "descriptor-reconstructed")
    MatrixEquivalence._emit_progress(
        progress, "RELATIVE_COEFFICIENT_HOME_EXPERIMENT_EXACT_REPLAY",
        "COEFFICIENT_HOME", "descriptor-reconstructed", 2, 2, "RETURNED")
    Set(keys(home.val2field)) == Set(keys(replay.val2field)) ||
        error("descriptor replay changed the non-rational input alphabet")
    home.descriptor == replay.descriptor ||
        error("descriptor replay did not reconstruct the canonical descriptor")
    coordinate_elapsed = time_ns() - coordinate_started

    MatrixEquivalence._subject_pair_unchanged(
        candidate_path, reference_path, subjects) ||
        error("an exact experiment input changed during execution")
    descriptor_json = MatrixEquivalence.Solve.canonical_json(home.descriptor)
    field_degree = home.field === nothing ? 1 : Int(Nemo.degree(home.field))
    Dict{String,Any}(
        "schema" => EXPERIMENT_SCHEMA,
        "operational_outcome" => "COMPLETED",
        "claim_scope" => EXPERIMENT_SCOPE,
        "categorical_profile" => profile,
        "profile_role" =>
            "select_F_only_or_F_plus_R_values_without_endpoint_verdict",
        "subjects" => subjects,
        "exact_input_parser_run" => true,
        "endpoint_profile_reverified" => false,
        "construction_route" => home.route,
        "descriptor_reconstruction_route" => replay.route,
        "field_degree" => field_degree,
        "input_value_count" => length(values),
        "distinct_input_value_count" => length(Set(values)),
        "nonrational_distinct_value_count" => length(home.val2field),
        "descriptor_sha256" =>
            SHA.bytes2hex(SHA.sha256(codeunits(descriptor_json))),
        "constructed_coordinates_exact" => constructed_exact,
        "descriptor_reconstructed_coordinates_exact" => reconstructed_exact,
        "canonical_descriptor_reconstructed" => true,
        "descriptor_replay_implementation_independent" => false,
        "timing_nanoseconds" => Dict{String,Any}(
            "input_load" => load_elapsed,
            "construction" => construction_elapsed,
            "descriptor_reconstruction" => replay_elapsed,
            "exact_coordinate_replay" => coordinate_elapsed,
            "total" => time_ns() - total_started),
        "scientific_authority" => false,
        "execution_authority" => false,
        "resume_authority" => false,
        "pair_verdict_authority" => false,
        "category_verdict_authority" => false,
        "database_write_authority" => false)
end

function main()
    length(ARGS) == 3 || error(
        "usage: matrix_relative_coefficient_home_experiment.jl " *
        "CANDIDATE REFERENCE PROFILE")
    progress = MatrixEquivalence.stderr_progress_callback(
        "RELATIVE_COEFFICIENT_HOME_EXPERIMENT")
    result = relative_coefficient_home_experiment(
        ARGS[1], ARGS[2], ARGS[3]; progress = progress)
    println(MatrixEquivalence.Solve.canonical_json(result))
end

abspath(PROGRAM_FILE) == abspath(@__FILE__) && main()
