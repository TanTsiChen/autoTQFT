#!/usr/bin/env julia

"""Fresh global joint F/R quotient replay over covered scalar pairs.

The Python boundary has consumed every positive braided-child receipt and all
positive per-F R-family coverage receipts.  This process reconstructs the
complete scalar F/R coordinate universe and replays every Aut(N)-then-joint-
Gauge membership edge.  It does not recheck objects or per-parent coverage,
and it does not mint category identities or product rows.
"""

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "GaugeClasses.jl"))
include(joinpath(@__DIR__, "exact_runtime_probe.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))
using .Verify, .GaugeClasses, .ExactRuntimeProbe
using .ScientificExactVerifierProgress
import JSON

const SCHEMA =
    "scientific-scalar-braiding-global-quotient-kernel@v1-candidate"
const SCOPE =
    "covered_scalar_fr_family_global_joint_presentation_quotient_no_identity_no_writer"
const CANDIDATE_SCHEMA =
    "scientific-scalar-braiding-quotient-candidate@v1-candidate"
const CANDIDATE_AUTHORITY =
    "untrusted_scalar_braiding_global_joint_quotient_candidate_no_verdict_no_identity_no_writer"
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
# The implementation still reconstructs the complete simultaneous F/R
# character lattice and exhausts Aut(N); citations are not verdict authority.
const RULESET =
    "equivalence@v1:Aut(N)_semidirect_Gauge_on_F_and_R"

function _progress_callback()
    common = ScientificExactVerifierProgress.verifier_progress_callback(
        "scalar_braiding_quotient", "GLOBAL_JOINT_FR_QUOTIENT",
        "global-joint-fr-quotient"; unit_kind="QUOTIENT_WORK_ITEM")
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

function _result(outcome, detail, checks; quotient = nothing)
    Dict{String,Any}(
        "schema" => SCHEMA,
        "scope" => SCOPE,
        "outcome" => outcome,
        "detail" => detail,
        "checks" => checks,
        "quotient" => quotient,
        "unknown_coordinates_selected" => false,
        "solver_invoked" => false,
        "heuristic_pruning_used" => false,
        "fusion_validity_recomputed" => false,
        "braided_child_validity_recomputed" => false,
        "per_parent_coverage_recomputed" => false,
        "pairwise_object_verification_invoked" => false,
        "exact_equivalence_relation_replayed" => outcome == "PROVED",
        "global_quotient_replayed" => outcome == "PROVED",
        "category_identity_computed" => false,
        "writer_invoked" => false)
end

function _validate_runtime_request(path)
    runtime = JSON.parsefile(path)
    Set(keys(runtime)) == Set([
        "schema", "attestation_id", "observation_context", "body"]) ||
        error("joint-quotient runtime request fields changed")
    runtime["schema"] == "exact-runtime-attestation@v1" ||
        error("unsupported joint-quotient runtime request")
    runtime["observation_context"] ==
        "scalar_braiding_global_joint_quotient_replay_process" ||
        error("joint-quotient runtime context changed")
    body = runtime["body"]
    body isa AbstractDict ||
        error("joint-quotient runtime body is absent")
    observed = ExactRuntimeProbe.observe_julia_runtime()
    for key in (
            "julia_runtime", "oscar_environment", "singular_runtime",
            "platform", "thread_environment")
        get(body, key, nothing) == observed[key] ||
            error("joint-quotient scientific runtime changed at $key")
    end
    runtime
end

function _strict_candidate(path)
    candidate = JSON.parsefile(path)
    Set(keys(candidate)) == Set([
        "schema", "canonicalizer", "digest_algorithm", "candidate_id",
        "body"]) || error("joint-quotient candidate fields changed")
    candidate["schema"] == CANDIDATE_SCHEMA ||
        error("joint-quotient candidate schema changed")
    body = candidate["body"]
    get(body, "authority", "") == CANDIDATE_AUTHORITY ||
        error("joint-quotient candidate authority changed")
    get(body, "quotient_ruleset", "") == RULESET ||
        error("joint-quotient ruleset changed")
    get(body, "scientific_verdict", nothing) == "NONE" ||
        error("untrusted joint-quotient candidate carries a verdict")
    for field in (
            "solution_family_exhaustion_authority",
            "exact_equivalence_authority", "global_quotient_authority",
            "category_identity_authority", "admission_authority",
            "writer_authority", "product_authority")
        get(body, field, nothing) === false ||
            error("joint-quotient candidate crossed authority at $field")
    end
    candidate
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

function _partition_retains_every_member(rows, count)
    values = try
        sort!(reduce(vcat, [Int.(row) for row in rows]; init = Int[]))
    catch
        return false
    end
    values == collect(1:count)
end

function replay_quotient(candidate_path, pair_root; progress=nothing)
    candidate = _strict_candidate(candidate_path)
    body = candidate["body"]
    claim = body["quotient_claim"]
    pairs, labels, unit, Nd = _load_pairs(
        candidate, pair_root; progress=progress)
    checks = Dict{String,Any}()
    checks["pair_count_bound"] =
        length(pairs) == length(body["pair_bindings"])
    checks["pair_count_bound"] ||
        return _result(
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
        return _result(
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
        return _result(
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
        return _result(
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
    _result(
        proved ? "PROVED" : "UNRESOLVED",
        proved ?
            "the exact Aut(N)-by-joint-Gauge relation partitions every covered F/R pair" :
            "the supplied global joint quotient did not replay exactly",
        checks;
        quotient = claim)
end

function main()
    length(ARGS) == 4 || error(
        "usage: scientific_scalar_braiding_quotient_driver.jl " *
        "CANDIDATE PAIRS RUNTIME OUTPUT")
    candidate_path, pair_root, runtime_path, output_path = ARGS
    result = try
        _validate_runtime_request(runtime_path)
        replay_quotient(
            candidate_path, pair_root; progress=_progress_callback())
    catch error
        if error isa InterruptException || error isa OutOfMemoryError
            rethrow()
        elseif error isa Verify.SpecificationInputError ||
               error isa Verify.Exact.ExactInputError
            _result(
                "IMPLEMENTATION_FAILURE",
                "a parent-proved joint-quotient input failed exact reconstruction",
                Dict{String,Any}("parent_input_reconstructed" => false))
        else
            if get(ENV, "AUTOTQFT_REPLAY_DEBUG", "0") == "1"
                showerror(stderr, error, catch_backtrace())
                println(stderr)
            end
            _result(
                "IMPLEMENTATION_FAILURE",
                "the exact scalar joint-quotient process did not close",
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
