#!/usr/bin/env julia

"""One-request exact-profile scalar-F worker for fixed solver differentials.

The existing proposal implementation remains the sole solver.  This successor
only validates an explicitly versioned source-blind profile family, attests the
pinned runtime before READY, and accepts exactly one fusion request.  It grants
no verdict, equivalence, identity, coverage, or lifecycle authority.
"""

include(joinpath(
    @__DIR__, "scientific_scalar_category_profiled_proposal_campaign_driver.jl"))

const PROFILED_V2_DRIVER_SCHEMA =
    "scientific-scalar-category-profiled-proposal-driver-profile@v2-candidate"
const PROFILED_V2_STARTUP_SCHEMA =
    "scientific-scalar-category-profiled-proposal-startup-attestation@v2-candidate"
const PROFILED_V2_READY = "AUTOTQFT_PROFILED_PROPOSAL_CAMPAIGN_V2_READY"
const PROFILE_V3_SCHEMA = "causal-proposal-solver-profile@v3-candidate"
const PROFILE_V3_TAG = "autotqft-causal-proposal-solver-profile@v3"
const PROFILE_V4_SCHEMA = "causal-proposal-exact-gb-profile@v4-candidate"
const PROFILE_V4_TAG = "autotqft-causal-proposal-exact-gb-profile@v4"
const PROFILE_V5_SCHEMA =
    "causal-proposal-toric-full-determinant-profile@v5-candidate"
const PROFILE_V5_TAG =
    "autotqft-causal-proposal-toric-full-determinant-profile@v5"
const PRESOLVE_CONTROL = "AUTOTQFT_PENTAGON_PRESOLVE"
const EXACT_GB_CONTROL = "AUTOTQFT_C4_EXACT_GB"
const TORIC_FULL_CONTROL = "AUTOTQFT_C4_TORIC_FULL_DETERMINANT"
const TORIC_BRANCH_CONTROL = "AUTOTQFT_C4_TORIC_MAX_BRANCH_VARIABLES"
const TORIC_EXACT_PROBE_CONTROL = "AUTOTQFT_C4_TORIC_EXACT_PROBE_BUDGET"
const BOUNDED_STAGE_CONTROL = "AUTOTQFT_C4_BOUNDED_STAGE_BUDGET"
const BOUNDED_STAGE_VALUE = "900"
const PROFILE_NAMES = Dict(
    "presolve_off" => "reviewed-exact-scalar-fr-presolve-off@v3-candidate",
    "presolve_on" => "reviewed-exact-scalar-fr-presolve-on@v3-candidate",
    "exact_gb_std" => "fixed-experimental-exact-scalar-fr-gb-std@v4-candidate",
    "exact_gb_incremental_std_v1" =>
        "fixed-experimental-exact-scalar-fr-gb-incremental-std-v1@v4-candidate",
    "exact_gb_incremental_coverage_std_v2" =>
        "fixed-experimental-exact-scalar-fr-gb-incremental-coverage-std-v2@v4-candidate",
    "exact_gb_incremental_term_coverage_std_v3" =>
        "fixed-experimental-exact-scalar-fr-gb-incremental-term-coverage-std-v3@v4-candidate",
    "exact_gb_incremental_batch8_std_v4" =>
        "fixed-experimental-exact-scalar-fr-gb-incremental-batch8-std-v4@v4-candidate",
    "exact_gb_incremental_batch8_mstd_v5" =>
        "fixed-experimental-exact-scalar-fr-gb-incremental-batch8-mstd-v5@v4-candidate",
    "exact_gb_incremental_batch4_mstd_v6" =>
        "fixed-experimental-exact-scalar-fr-gb-incremental-batch4-mstd-v6@v4-candidate",
    "exact_gb_localized_m1_incremental_std_v7" =>
        "fixed-experimental-exact-scalar-fr-gb-localized-m1-incremental-std-v7@v4-candidate",
    "exact_gb_toric_full_determinant_v8" =>
        "fixed-experimental-exact-scalar-fr-toric-full-determinant-v8@v5-candidate",
    "exact_gb_toric_full_determinant_bounded_v9" =>
        "fixed-experimental-exact-scalar-fr-toric-full-determinant-bounded-v9@v5-candidate")

function _profile_contract(arm)
    if arm == "presolve_off" || arm == "presolve_on"
        return (
            schema = PROFILE_V3_SCHEMA,
            tag = PROFILE_V3_TAG,
            control = PRESOLVE_CONTROL,
            value = arm == "presolve_off" ? "0" : "1",
            environment_count = 14,
            fixed_presolve = false,
            toric_profile = false,
            bounded_stage_budget = nothing)
    elseif arm in (
            "exact_gb_std", "exact_gb_incremental_std_v1",
            "exact_gb_incremental_coverage_std_v2",
            "exact_gb_incremental_term_coverage_std_v3",
            "exact_gb_incremental_batch8_std_v4",
            "exact_gb_incremental_batch8_mstd_v5",
            "exact_gb_incremental_batch4_mstd_v6",
            "exact_gb_localized_m1_incremental_std_v7")
        return (
            schema = PROFILE_V4_SCHEMA,
            tag = PROFILE_V4_TAG,
            control = EXACT_GB_CONTROL,
            value = Dict(
                "exact_gb_std" => "std",
                "exact_gb_incremental_std_v1" => "incremental_std_v1",
                "exact_gb_incremental_coverage_std_v2" =>
                    "incremental_coverage_std_v2",
                "exact_gb_incremental_term_coverage_std_v3" =>
                    "incremental_term_coverage_std_v3",
                "exact_gb_incremental_batch8_std_v4" =>
                    "incremental_batch8_std_v4",
                "exact_gb_incremental_batch8_mstd_v5" =>
                    "incremental_batch8_mstd_v5",
                "exact_gb_incremental_batch4_mstd_v6" =>
                    "incremental_batch4_mstd_v6",
                "exact_gb_localized_m1_incremental_std_v7" =>
                    "localized_m1_incremental_std_v7")[arm],
            environment_count = 15,
            fixed_presolve = true,
            toric_profile = false,
            bounded_stage_budget = nothing)
    elseif arm in (
            "exact_gb_toric_full_determinant_v8",
            "exact_gb_toric_full_determinant_bounded_v9")
        bounded = arm == "exact_gb_toric_full_determinant_bounded_v9"
        return (
            schema = PROFILE_V5_SCHEMA,
            tag = PROFILE_V5_TAG,
            control = TORIC_FULL_CONTROL,
            value = "1",
            environment_count = bounded ? 19 : 18,
            fixed_presolve = true,
            toric_profile = true,
            bounded_stage_budget = bounded ? BOUNDED_STAGE_VALUE : nothing)
    end
    error("profiled v2 proposal driver arm changed")
end

function _authority_false(document, fields, label)
    all(field -> get(document, field, nothing) === false, fields) ||
        error("$label crossed an authority boundary")
end

function _profile_reference(document)
    raw = Vector{UInt8}(codeunits(Solve._cjson(document)))
    digest = _sha256hex(raw)
    Dict{String,Any}(
        "schema" => "scientific-artifact-reference@v1",
        "artifact_id" =>
            (document["schema"] == PROFILE_V4_SCHEMA ?
                "causal-proposal-exact-gb-profile-sha256-" :
             document["schema"] == PROFILE_V5_SCHEMA ?
                "causal-proposal-toric-full-determinant-profile-sha256-" :
                "causal-proposal-solver-profile-sha256-") * digest,
        "artifact_schema" => document["schema"],
        "media_type" => "application/json",
        "byte_count" => length(raw),
        "sha256" => digest)
end

function _validate_profile(root)
    profile_path = _campaign_path(
        root, joinpath(root, "child-profile.json"); must_exist = true)
    profile = _read_exact_json(profile_path)
    required = Set([
        "schema", "profile", "arm", "experimental_control",
        "profile_environment", "profile_sha256", "profile_document",
        "profile_reference", "registry_sha256", "scrub_keys",
        "thread_environment", "source_blind", "diagnostic_only",
        "solver_executed", "verifier_executed", "scientific_authority",
        "execution_authority", "coverage_authority", "identity_authority",
        "admission_authority", "release_authority", "writer_authority",
        "product_authority", "standalone_authority"])
    profile isa AbstractDict && Set(keys(profile)) == required ||
        error("profiled v2 proposal driver fields changed")
    profile["schema"] == PROFILED_V2_DRIVER_SCHEMA ||
        error("profiled v2 proposal driver schema changed")
    arm = profile["arm"]
    arm isa String && haskey(PROFILE_NAMES, arm) ||
        error("profiled v2 proposal driver arm changed")
    contract = _profile_contract(arm)
    profile["profile"] == PROFILE_NAMES[arm] ||
        error("profiled v2 proposal driver name changed")
    profile["experimental_control"] == contract.control ||
        error("profiled v2 experimental control changed")
    profile["source_blind"] === true &&
        profile["diagnostic_only"] === false &&
        profile["solver_executed"] === false &&
        profile["verifier_executed"] === false ||
        error("profiled v2 proposal lifecycle flags changed")
    false_fields = (
        "scientific_authority", "execution_authority", "coverage_authority",
        "identity_authority", "admission_authority", "release_authority",
        "writer_authority", "product_authority", "standalone_authority")
    _authority_false(profile, false_fields, "profiled v2 child profile")

    installed = _string_dict(
        profile["profile_environment"], "profiled v2 environment")
    length(installed) == contract.environment_count ||
        error("profiled v2 environment has the wrong exact denominator")
    get(installed, contract.control, nothing) == contract.value ||
        error("profiled v2 arm selected the wrong experimental value")
    (!contract.fixed_presolve ||
        get(installed, PRESOLVE_CONTROL, nothing) == "1") ||
        error("profiled v2 exact-GB arm changed the presolve-on baseline")
    (!contract.toric_profile ||
        (get(installed, EXACT_GB_CONTROL, nothing) ==
             "localized_m1_incremental_std_v7" &&
         get(installed, TORIC_BRANCH_CONTROL, nothing) == "12" &&
         get(installed, TORIC_EXACT_PROBE_CONTROL, nothing) == "0" &&
         (contract.bounded_stage_budget === nothing ?
          !haskey(installed, BOUNDED_STAGE_CONTROL) :
          get(installed, BOUNDED_STAGE_CONTROL, nothing) ==
              contract.bounded_stage_budget))) ||
        error("profiled v2 toric arm changed its exact fallback")
    scrub_keys = _string_vector(profile["scrub_keys"], "profiled v2 scrub keys")
    threads = _string_dict(
        profile["thread_environment"], "profiled v2 thread environment")
    for (key, value) in installed
        get(ENV, key, nothing) == value ||
            error("profiled v2 environment differs in child")
    end
    forbidden = setdiff(Set(scrub_keys), Set(keys(installed)))
    any(key -> haskey(ENV, key), forbidden) &&
        error("profiled v2 child retained a scrubbed source control")
    for (key, value) in threads
        get(ENV, key, nothing) == value ||
            error("profiled v2 child thread environment changed")
    end
    rows = Any[[key, installed[key]] for key in sort(collect(keys(installed)))]
    profile_digest = _sha256hex(Vector{UInt8}(codeunits(Solve._cjson(Any[
        contract.tag, arm, rows]))))
    profile_digest == profile["profile_sha256"] ||
        error("profiled v2 environment digest changed")

    registry_path = _campaign_path(
        root, joinpath(root, "theory-boundary-registry.json");
        must_exist = true)
    registry_raw = read(registry_path)
    registry_digest = _sha256hex(registry_raw)
    registry_digest == profile["registry_sha256"] ||
        error("profiled v2 registry digest changed")
    # The committed theory-boundary registry is an exact raw source file, not
    # a canonical artifact envelope: its reviewed bytes are pretty-printed
    # JSON.  The raw SHA check above closes that source binding before parse.
    # Keep canonical-byte enforcement for the child profile, commands,
    # attestation, and scientific result transports.
    registry = JSON.parse(String(copy(registry_raw)))
    controls = Set{String}()
    for entry in registry["entries"], control in entry["controls"]
        control isa String || error("profiled v2 registry control changed type")
        push!(controls, control)
    end

    document = profile["profile_document"]
    document isa AbstractDict || error("profiled v2 document is not an object")
    document_false = String[
        "scientific_authority", "execution_authority",
        "categorifiability_authority", "category_validity_authority",
        "candidate_search_completeness_authority",
        "category_equivalence_authority", "admission_authority",
        "release_authority", "writer_authority", "product_authority",
        "standalone_authority"]
    contract.fixed_presolve &&
        push!(document_false, "exact_backend_equivalence_authority")
    contract.toric_profile &&
        push!(document_false, "toric_certificate_qualification_authority")
    expected_document = Dict{String,Any}(
        "schema" => contract.schema,
        "profile" => PROFILE_NAMES[arm],
        "arm" => arm,
        "experimental_control" => contract.control,
        "experimental_value" => installed[contract.control],
        "solver_environment" => installed,
        "solver_environment_sha256" => profile_digest,
        "theory_boundary_registry_sha256" => registry_digest,
        "theory_boundary_control_count" => length(controls),
        "ambient_scrub_precedes_exact_profile_install" => true,
        "source_blind" => true,
        "solver_executed" => false,
        "verifier_executed" => false)
    if contract.fixed_presolve
        expected_document["fixed_presolve_control"] = PRESOLVE_CONTROL
        expected_document["fixed_presolve_value"] = "1"
    end
    if contract.toric_profile
        expected_document["fixed_exact_gb_control"] = EXACT_GB_CONTROL
        expected_document["fixed_exact_gb_value"] =
            "localized_m1_incremental_std_v7"
        expected_document["fixed_toric_branch_control"] = TORIC_BRANCH_CONTROL
        expected_document["fixed_toric_branch_value"] = "12"
        expected_document["fixed_toric_exact_probe_control"] =
            TORIC_EXACT_PROBE_CONTROL
        expected_document["fixed_toric_exact_probe_value"] = "0"
        expected_document["fallback_profile_arm"] =
            "exact_gb_localized_m1_incremental_std_v7"
        if contract.bounded_stage_budget !== nothing
            expected_document["fixed_bounded_stage_control"] =
                BOUNDED_STAGE_CONTROL
            expected_document["fixed_bounded_stage_value"] =
                contract.bounded_stage_budget
        end
    end
    for field in document_false
        expected_document[field] = false
    end
    document == expected_document ||
        error("profiled v2 profile document changed exact content")
    profile["profile_reference"] == _profile_reference(document) ||
        error("profiled v2 profile reference changed")
    profile, profile_digest, registry_digest
end

function main_profiled_campaign_v2()
    length(ARGS) == 1 || error(
        "usage: scientific_scalar_category_profiled_proposal_campaign_driver_v2_candidate.jl SESSION_ROOT")
    session_root = realpath(ARGS[1])
    isdir(session_root) || error("profiled v2 proposal session root is absent")
    _configure_persistent_solver_progress()
    profile, profile_digest, registry_digest =
        _validate_profile(session_root)

    runtime = ExactRuntimeProbe.observe_julia_runtime()
    attestation = Dict{String,Any}(
        "schema" => PROFILED_V2_STARTUP_SCHEMA,
        "profile" => profile["profile"],
        "arm" => profile["arm"],
        "profile_sha256" => profile_digest,
        "registry_sha256" => registry_digest,
        "profile_environment" => profile["profile_environment"],
        "thread_environment" => profile["thread_environment"],
        "runtime" => runtime,
        "source_blind" => true,
        "diagnostic_only" => false,
        "scientific_authority" => false,
        "execution_authority" => false,
        "coverage_authority" => false,
        "identity_authority" => false,
        "admission_authority" => false,
        "release_authority" => false,
        "writer_authority" => false,
        "product_authority" => false,
        "standalone_authority" => false)
    _write_new_canonical(
        joinpath(session_root, "startup-attestation.json"), attestation)
    println(PROFILED_V2_READY * " " * profile_digest * " " * registry_digest)
    flush(stdout)

    proposed = false
    for line in eachline(stdin)
        command = _campaign_command(line, session_root)
        request_id = command["request_id"]
        if command["command"] == "close"
            proposed || error("profiled v2 child closed before its sole request")
            println("AUTOTQFT_PROPOSAL_CAMPAIGN_CLOSED " * request_id)
            flush(stdout)
            return
        end
        !proposed || error("profiled v2 child received more than one request")
        command["mode"] == "fusion" ||
            error("profiled v2 differential accepts scalar F only")
        request_id == "request-000001" ||
            error("profiled v2 request identity changed")
        proposed = true
        result = proposal_request(command["mode"], command["input_path"])
        ispath(command["output_path"]) &&
            error("profiled v2 output appeared before write")
        _write_new_canonical(command["output_path"], result)
        println("AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT " * request_id)
        flush(stdout)
    end
    error("profiled v2 command stream ended without explicit close")
end

abspath(PROGRAM_FILE) == abspath(@__FILE__) && main_profiled_campaign_v2()
