#!/usr/bin/env julia

"""C7 replay of a covered scalar F family or covered joint F/R family.

The Python consumers establish complete object and appropriate family-coverage
premises. This kernel reconstructs every coordinate and Aut(N)-then-Gauge
membership. F and joint F/R retain different quantifiers and result contracts;
neither route solves, repeats object/coverage proofs or mints identities.
"""

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "GaugeClasses.jl"))
include(joinpath(@__DIR__, "exact_runtime_probe.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))
using .Verify, .GaugeClasses, .ExactRuntimeProbe
using .ScientificExactVerifierProgress
import JSON


# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
# Citations do not establish the complete character lattice or Aut(N) replay.
const FUSION = (
    schema="scientific-scalar-fusion-global-quotient-kernel@v1-candidate",
    scope="covered_scalar_fusion_family_global_presentation_quotient_only_no_identity_no_writer",
    candidate_schema="scientific-scalar-fusion-quotient-candidate@v1-candidate",
    authority="untrusted_scalar_fusion_global_quotient_candidate_no_verdict_no_identity_no_writer",
    ruleset="equivalence@v1:Aut(N)_semidirect_Gauge",
    lane="scalar_fusion_quotient", context="GLOBAL_FUSION_QUOTIENT",
    unit_id="global-fusion-quotient",
    runtime_context="scalar_fusion_global_quotient_replay_process",
    error_label="global-quotient",
    unrecomputed=("object_validity_recomputed", "solution_family_coverage_recomputed"),
    input_failure="a parent-proved scalar quotient input failed exact reconstruction",
    process_failure="the exact scalar global-quotient replay process did not close",
)
const BRAIDING = (
    schema="scientific-scalar-braiding-global-quotient-kernel@v1-candidate",
    scope="covered_scalar_fr_family_global_joint_presentation_quotient_no_identity_no_writer",
    candidate_schema="scientific-scalar-braiding-quotient-candidate@v1-candidate",
    authority="untrusted_scalar_braiding_global_joint_quotient_candidate_no_verdict_no_identity_no_writer",
    ruleset="equivalence@v1:Aut(N)_semidirect_Gauge_on_F_and_R",
    lane="scalar_braiding_quotient", context="GLOBAL_JOINT_FR_QUOTIENT",
    unit_id="global-joint-fr-quotient",
    runtime_context="scalar_braiding_global_joint_quotient_replay_process",
    error_label="joint-quotient",
    unrecomputed=("fusion_validity_recomputed", "braided_child_validity_recomputed",
                  "per_parent_coverage_recomputed"),
    input_failure="a parent-proved joint-quotient input failed exact reconstruction",
    process_failure="the exact scalar joint-quotient process did not close",
)

function _progress_callback(profile)
    common = ScientificExactVerifierProgress.verifier_progress_callback(
        profile.lane, profile.context,
        profile.unit_id; unit_kind="QUOTIENT_WORK_ITEM")
    started_ns = time_ns()
    event -> common((
        phase=event.phase,
        state=event.state,
        completed=event.completed,
        total=event.total,
        coordinate=event.coordinate,
        orientation=event.orientation,
        elapsed_nanoseconds=Int(time_ns() - started_ns),
    ))
end

function _result(profile, outcome, detail, checks; quotient = nothing)
    Dict{String,Any}(
        "schema" => profile.schema,
        "scope" => profile.scope,
        "outcome" => outcome,
        "detail" => detail,
        "checks" => checks,
        "quotient" => quotient,
        "unknown_coordinates_selected" => false,
        "solver_invoked" => false,
        "heuristic_pruning_used" => false,
        (field => false for field in profile.unrecomputed)...,
        "pairwise_object_verification_invoked" => false,
        "exact_equivalence_relation_replayed" => outcome == "PROVED",
        "global_quotient_replayed" => outcome == "PROVED",
        "category_identity_computed" => false,
        "writer_invoked" => false)
end

function _validate_runtime_request(profile, path)
    runtime = JSON.parsefile(path)
    Set(keys(runtime)) == Set([
        "schema", "attestation_id", "observation_context", "body"]) ||
        error("$(profile.error_label) runtime request fields changed")
    runtime["schema"] == "exact-runtime-attestation@v1" ||
        error("unsupported $(profile.error_label) runtime request")
    runtime["observation_context"] ==
        profile.runtime_context ||
        error("$(profile.error_label) runtime context changed")
    body = runtime["body"]
    body isa AbstractDict || error("$(profile.error_label) runtime body is absent")
    observed = ExactRuntimeProbe.observe_julia_runtime()
    for key in (
            "julia_runtime", "oscar_environment", "singular_runtime",
            "platform", "thread_environment")
        get(body, key, nothing) == observed[key] ||
            error("$(profile.error_label) scientific runtime changed at $key")
    end
    runtime
end

function _strict_candidate(profile, path)
    candidate = JSON.parsefile(path)
    Set(keys(candidate)) == Set([
        "schema", "canonicalizer", "digest_algorithm", "candidate_id",
        "body"]) || error("$(profile.error_label) candidate fields changed")
    candidate["schema"] == profile.candidate_schema ||
        error("$(profile.error_label) candidate schema changed")
    body = candidate["body"]
    get(body, "authority", "") == profile.authority ||
        error("$(profile.error_label) candidate authority changed")
    get(body, "quotient_ruleset", "") == profile.ruleset ||
        error("$(profile.error_label) ruleset changed")
    get(body, "scientific_verdict", nothing) == "NONE" ||
        error("untrusted $(profile.error_label) candidate carries a verdict")
    for field in (
            "solution_family_exhaustion_authority",
            "exact_equivalence_authority", "global_quotient_authority",
            "category_identity_authority", "admission_authority",
            "writer_authority", "product_authority")
        get(body, field, nothing) === false ||
            error("$(profile.error_label) candidate crossed authority at $field")
    end
    candidate
end

function _load_domain(path; progress=nothing)
    GaugeClasses._notify_progress(
        progress, "COORDINATE_DOMAIN_RECONSTRUCTION", "STARTED",
        0, 1, nothing)
    document = Verify.load_spec_document(path)
    get(document, "schema", nothing) == "spec@v3" ||
        throw(Verify.SpecificationInputError(
            "global quotient coordinate domain requires spec@v3"))
    loaded = Verify._load_spec_v3_scalar_envelope(path; document = document)
    labels, unit, Nd, Ftab, Rtab = loaded.data
    isempty(Ftab) && isempty(Rtab) ||
        throw(Verify.SpecificationInputError(
            "global quotient coordinate domain must be N-only"))
    isempty(loaded.unrecognised) ||
        throw(Verify.SpecificationInputError(
            "global quotient coordinate domain has unrecognised tokens"))
    GaugeClasses._notify_progress(
        progress, "COORDINATE_DOMAIN_RECONSTRUCTION", "RETURNED",
        1, 1, (length(labels), length(Nd)))
    labels, unit, Nd
end

function _load_proposals(
        candidate, root, labels, unit, Nd; progress=nothing)
    rows = candidate["body"]["proposal_bindings"]
    indices = Int[row["solver_index"] for row in rows]
    indices == collect(1:length(rows)) ||
        throw(Verify.SpecificationInputError(
            "global-quotient proposal indices are not consecutive"))
    tables = Any[]
    proposal_total = length(indices)
    proposal_cadence = max(1, cld(max(proposal_total, 1), 100))
    GaugeClasses._notify_progress(
        progress, "PROPOSAL_RECONSTRUCTION", "STARTED",
        0, proposal_total, nothing)
    for index in indices
        path = joinpath(
            root, "proposal-" * lpad(string(index), 6, '0') * ".json")
        document = Verify.load_spec_document(path)
        get(document, "schema", nothing) == "spec@v3" ||
            throw(Verify.SpecificationInputError(
                "global-quotient proposal requires spec@v3"))
        loaded = Verify._load_spec_v3_scalar_envelope(path; document = document)
        labels2, unit2, Nd2, Ftab, Rtab = loaded.data
        labels2 == labels && unit2 == unit && Nd2 == Nd ||
            throw(Verify.SpecificationInputError(
                "global-quotient proposal belongs to another based ring"))
        isempty(Rtab) ||
            throw(Verify.SpecificationInputError(
                "scalar fusion quotient proposal contains R data"))
        isempty(loaded.unrecognised) ||
            throw(Verify.SpecificationInputError(
                "global-quotient proposal has unrecognised tokens"))
        push!(tables, Ftab)
        if index == proposal_total || index % proposal_cadence == 0
            GaugeClasses._notify_progress(
                progress, "PROPOSAL_RECONSTRUCTION", "OBSERVED",
                index, proposal_total, index)
        end
    end
    GaugeClasses._notify_progress(
        progress, "PROPOSAL_RECONSTRUCTION", "RETURNED",
        proposal_total, proposal_total, proposal_total)
    for i in eachindex(tables), j in 1:(i - 1)
        tables[i] == tables[j] &&
            throw(Verify.SpecificationInputError(
                "global-quotient family repeats one exact F point"))
    end
    tables
end

function _partition_retains_every_member(rows, count)
    values = try
        sort!(reduce(vcat, [Int.(row) for row in rows]; init = Int[]))
    catch
        return false
    end
    values == collect(1:count)
end

function _load_pairs(candidate, root; progress=nothing)
    rows = candidate["body"]["pair_bindings"]
    indices = Int[row["pair_index"] for row in rows]
    indices == collect(1:length(rows)) ||
        throw(Verify.SpecificationInputError(
            "joint-quotient pair indices are not consecutive"))
    pairs = Any[]
    labels = nothing
    unit = nothing
    Nd = nothing
    pair_total = length(indices)
    pair_cadence = max(1, cld(max(pair_total, 1), 100))
    GaugeClasses._notify_progress(
        progress, "PAIR_RECONSTRUCTION", "STARTED",
        0, pair_total, nothing)
    for index in indices
        path = joinpath(
            root, "pair-" * lpad(string(index), 6, '0') * ".json")
        document = Verify.load_spec_document(path)
        get(document, "schema", nothing) == "spec@v3" ||
            throw(Verify.SpecificationInputError(
                "joint-quotient pair requires spec@v3"))
        get(document, "indexing", nothing) == "scalar@v1" ||
            throw(Verify.SpecificationInputError(
                "joint-quotient pair requires scalar@v1 indexing"))
        loaded = Verify._load_spec_v3_scalar_envelope(
            path; document = document)
        labels2, unit2, Nd2, Ftab, Rtab = loaded.data
        isempty(loaded.unrecognised) ||
            throw(Verify.SpecificationInputError(
                "joint-quotient pair has unrecognised tokens"))
        if labels === nothing
            labels, unit, Nd = labels2, unit2, Nd2
        elseif labels2 != labels || unit2 != unit || Nd2 != Nd
            throw(Verify.SpecificationInputError(
                "joint-quotient pair belongs to another based ring"))
        end
        push!(pairs, (Ftab, Rtab))
        if index == pair_total || index % pair_cadence == 0
            GaugeClasses._notify_progress(
                progress, "PAIR_RECONSTRUCTION", "OBSERVED",
                index, pair_total, index)
        end
    end
    GaugeClasses._notify_progress(
        progress, "PAIR_RECONSTRUCTION", "RETURNED",
        pair_total, pair_total, pair_total)
    for i in eachindex(pairs), j in 1:(i - 1)
        pairs[i] == pairs[j] &&
            throw(Verify.SpecificationInputError(
                "joint-quotient family repeats one exact F/R point"))
    end
    pairs, labels, unit, Nd
end

function replay_quotient(
        domain_path, candidate_path, proposal_root; progress=nothing)
    profile = FUSION
    candidate = _strict_candidate(profile, candidate_path)
    body = candidate["body"]
    claim = body["quotient_claim"]
    labels, unit, Nd = _load_domain(domain_path; progress=progress)
    tables = _load_proposals(
        candidate, proposal_root, labels, unit, Nd; progress=progress)
    checks = Dict{String,Any}()
    checks["proposal_count_bound"] =
        length(tables) == length(body["proposal_bindings"])
    checks["proposal_count_bound"] ||
        return _result(profile,
            "UNRESOLVED",
            "the frozen proposal count differs from the quotient candidate",
            checks)

    claimed_classes = [Int.(row) for row in claim["gauge_classes"]]
    claimed_orbits = [Int.(row) for row in claim["orbits"]]
    checks["gauge_partition_retains_every_presentation"] =
        _partition_retains_every_member(claimed_classes, length(tables))
    checks["orbit_partition_retains_every_presentation"] =
        _partition_retains_every_member(claimed_orbits, length(tables))
    (checks["gauge_partition_retains_every_presentation"] &&
     checks["orbit_partition_retains_every_presentation"]) ||
        return _result(profile,
            "UNRESOLVED",
            "the claimed quotient does not partition every presentation",
            checks)

    expected_automorphisms = [
        [sigma[label] for label in labels]
        for sigma in GaugeClasses.ring_automorphisms(
            labels, unit, Nd; progress=progress)]
    checks["complete_automorphism_list_reconstructed"] =
        claim["automorphisms"] == expected_automorphisms
    checks["complete_automorphism_list_reconstructed"] ||
        return _result(profile,
            "UNRESOLVED",
            "the quotient candidate changed the exhaustive Aut(N) list",
            checks)

    fkeys, _ = GaugeClasses._scalar_parent_key_universe(labels, unit, Nd)
    trivial = isempty(fkeys) && length(tables) == 1
    checks["route_matches_exact_coordinate_universe"] =
        claim["route"] ==
            (trivial ? "trivial" : "exact_aut_gauge_orbits")
    checks["route_matches_exact_coordinate_universe"] ||
        return _result(profile,
            "UNRESOLVED",
            "the quotient route differs from the reconstructed coordinate universe",
            checks)

    replay = GaugeClasses.replay_orbit_memberships(
        tables, fkeys, labels, unit, Nd,
        claimed_classes, claimed_orbits, claim["membership_witnesses"];
        progress=progress)
    replay_checks = get(replay, "checks", Dict{String,Any}())
    replay_boolean = all(
        key isa AbstractString && value isa Bool
        for (key, value) in replay_checks)
    checks["membership_replay_returned_exact_boolean_checks"] = replay_boolean
    if replay_boolean
        for (key, value) in replay_checks
            checks["membership_replay_" * String(key)] = value
        end
    end
    checks["complete_membership_relation_replayed"] =
        get(replay, "replayed", false) === true
    proved = all(values(checks))
    _result(profile,
        proved ? "PROVED" : "UNRESOLVED",
        proved ?
            "the exact Aut(N)-by-Gauge relation partitions the covered scalar-F family" :
            "the supplied global quotient did not replay exactly",
        checks;
        quotient = claim)
end

function replay_quotient(candidate_path, pair_root; progress=nothing)
    profile = BRAIDING
    candidate = _strict_candidate(profile, candidate_path)
    body = candidate["body"]
    claim = body["quotient_claim"]
    pairs, labels, unit, Nd = _load_pairs(
        candidate, pair_root; progress=progress)
    checks = Dict{String,Any}()
    checks["pair_count_bound"] =
        length(pairs) == length(body["pair_bindings"])
    checks["pair_count_bound"] ||
        return _result(profile,
            "UNRESOLVED",
            "the frozen F/R pair count differs from the quotient candidate",
            checks)

    claimed_classes = [Int.(row) for row in claim["gauge_classes"]]
    claimed_orbits = [Int.(row) for row in claim["orbits"]]
    checks["gauge_partition_retains_every_pair"] =
        _partition_retains_every_member(claimed_classes, length(pairs))
    checks["orbit_partition_retains_every_pair"] =
        _partition_retains_every_member(claimed_orbits, length(pairs))
    (checks["gauge_partition_retains_every_pair"] &&
     checks["orbit_partition_retains_every_pair"]) ||
        return _result(profile,
            "UNRESOLVED",
            "the claimed quotient does not partition every raw F/R pair",
            checks)

    expected_automorphisms = [
        [sigma[label] for label in labels]
        for sigma in GaugeClasses.ring_automorphisms(
            labels, unit, Nd; progress=progress)]
    checks["complete_automorphism_list_reconstructed"] =
        claim["automorphisms"] == expected_automorphisms
    checks["complete_automorphism_list_reconstructed"] ||
        return _result(profile,
            "UNRESOLVED",
            "the joint quotient changed the exhaustive Aut(N) list",
            checks)

    fkeys, rkeys = GaugeClasses._scalar_parent_key_universe(
        labels, unit, Nd)
    trivial = isempty(fkeys) && isempty(rkeys) && length(pairs) == 1
    checks["route_matches_exact_joint_coordinate_universe"] =
        claim["route"] ==
            (trivial ? "trivial" : "exact_joint_aut_gauge_orbits")
    checks["route_matches_exact_joint_coordinate_universe"] ||
        return _result(profile,
            "UNRESOLVED",
            "the joint quotient route differs from the complete coordinate universe",
            checks)

    replay = GaugeClasses.replay_braided_orbit_memberships(
        pairs, fkeys, rkeys, labels, unit, Nd,
        claimed_classes, claimed_orbits, claim["membership_witnesses"];
        progress=progress)
    replay_checks = get(replay, "checks", Dict{String,Any}())
    replay_boolean = all(
        key isa AbstractString && value isa Bool
        for (key, value) in replay_checks)
    checks["membership_replay_returned_exact_boolean_checks"] = replay_boolean
    if replay_boolean
        for (key, value) in replay_checks
            checks["membership_replay_" * String(key)] = value
        end
    end
    checks["complete_joint_membership_relation_replayed"] =
        get(replay, "replayed", false) === true
    proved = all(values(checks))
    _result(profile,
        proved ? "PROVED" : "UNRESOLVED",
        proved ?
            "the exact Aut(N)-by-joint-Gauge relation partitions every covered F/R pair" :
            "the supplied global joint quotient did not replay exactly",
        checks;
        quotient = claim)
end

function main(args=ARGS)
    # Select a fixed mathematical profile before opening inputs or output.
    if length(args) == 6 && args[1] == "fusion"
        profile = FUSION
    elseif length(args) == 5 && args[1] == "braiding"
        profile = BRAIDING
    else
        error("usage: scientific_scalar_quotient_driver.jl " *
              "fusion DOMAIN CANDIDATE PROPOSALS RUNTIME OUTPUT | " *
              "braiding CANDIDATE PAIRS RUNTIME OUTPUT")
    end
    runtime_path, output_path = args[end-1:end]
    result = try
        _validate_runtime_request(profile, runtime_path)
        replay_quotient(args[2:end-2]...; progress=_progress_callback(profile))
    catch error
        if error isa InterruptException || error isa OutOfMemoryError
            rethrow()
        elseif error isa Verify.SpecificationInputError ||
               error isa Verify.Exact.ExactInputError
            _result(profile, "IMPLEMENTATION_FAILURE", profile.input_failure,
                    Dict{String,Any}("parent_input_reconstructed" => false))
        else
            if get(ENV, "AUTOTQFT_REPLAY_DEBUG", "0") == "1"
                showerror(stderr, error, catch_backtrace())
                println(stderr)
            end
            _result(profile, "IMPLEMENTATION_FAILURE", profile.process_failure,
                    Dict{String,Any}("exception_free" => false))
        end
    end
    open(output_path, "w") do handle
        JSON.print(handle, result)
    end
end

if abspath(PROGRAM_FILE) == abspath(@__FILE__)
    main()
end
