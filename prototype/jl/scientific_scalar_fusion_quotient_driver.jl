#!/usr/bin/env julia

"""Fresh C7 replay of one covered scalar-F global presentation quotient.

The Python boundary has already consumed positive object receipts and a
positive C8 family-coverage receipt. This process reconstructs the complete
scalar coordinate universe and replays every Aut(N)-then-Gauge membership
edge. It neither resolves unknown coordinates nor repeats object or coverage
proofs, and it does not mint category identities or product rows.
"""

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "GaugeClasses.jl"))
include(joinpath(@__DIR__, "exact_runtime_probe.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))
using .Verify, .GaugeClasses, .ExactRuntimeProbe
using .ScientificExactVerifierProgress
import JSON

const SCHEMA =
    "scientific-scalar-fusion-global-quotient-kernel@v1-candidate"
const SCOPE =
    "covered_scalar_fusion_family_global_presentation_quotient_only_no_identity_no_writer"
const CANDIDATE_SCHEMA =
    "scientific-scalar-fusion-quotient-candidate@v1-candidate"
const CANDIDATE_AUTHORITY =
    "untrusted_scalar_fusion_global_quotient_candidate_no_verdict_no_identity_no_writer"
# The multiplicity-free scalar gauge action and geometric quotient are bound
# to the inspected sources catalogued in docs/SCIENTIFIC_REFERENCES.md. The
# repository still reconstructs the complete character lattice and exhausts
# Aut(N) mechanically; neither citation supplies this execution verdict.
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
const RULESET = "equivalence@v1:Aut(N)_semidirect_Gauge"

function _progress_callback()
    common = ScientificExactVerifierProgress.verifier_progress_callback(
        "scalar_fusion_quotient", "GLOBAL_FUSION_QUOTIENT",
        "global-fusion-quotient"; unit_kind="QUOTIENT_WORK_ITEM")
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
        "object_validity_recomputed" => false,
        "solution_family_coverage_recomputed" => false,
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
        error("global-quotient runtime request fields changed")
    runtime["schema"] == "exact-runtime-attestation@v1" ||
        error("unsupported global-quotient runtime request")
    runtime["observation_context"] ==
        "scalar_fusion_global_quotient_replay_process" ||
        error("global-quotient runtime context changed")
    body = runtime["body"]
    body isa AbstractDict || error("global-quotient runtime body is absent")
    observed = ExactRuntimeProbe.observe_julia_runtime()
    for key in (
            "julia_runtime", "oscar_environment", "singular_runtime",
            "platform", "thread_environment")
        get(body, key, nothing) == observed[key] ||
            error("global-quotient scientific runtime changed at $key")
    end
    runtime
end

function _strict_candidate(path)
    candidate = JSON.parsefile(path)
    Set(keys(candidate)) == Set([
        "schema", "canonicalizer", "digest_algorithm", "candidate_id",
        "body"]) || error("global-quotient candidate fields changed")
    candidate["schema"] == CANDIDATE_SCHEMA ||
        error("global-quotient candidate schema changed")
    body = candidate["body"]
    get(body, "authority", "") == CANDIDATE_AUTHORITY ||
        error("global-quotient candidate authority changed")
    get(body, "quotient_ruleset", "") == RULESET ||
        error("global-quotient ruleset changed")
    get(body, "scientific_verdict", nothing) == "NONE" ||
        error("untrusted global-quotient candidate carries a verdict")
    for field in (
            "solution_family_exhaustion_authority",
            "exact_equivalence_authority", "global_quotient_authority",
            "category_identity_authority", "admission_authority",
            "writer_authority", "product_authority")
        get(body, field, nothing) === false ||
            error("global-quotient candidate crossed authority at $field")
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

function replay_quotient(
        domain_path, candidate_path, proposal_root; progress=nothing)
    candidate = _strict_candidate(candidate_path)
    body = candidate["body"]
    claim = body["quotient_claim"]
    labels, unit, Nd = _load_domain(domain_path; progress=progress)
    tables = _load_proposals(
        candidate, proposal_root, labels, unit, Nd; progress=progress)
    checks = Dict{String,Any}()
    checks["proposal_count_bound"] =
        length(tables) == length(body["proposal_bindings"])
    checks["proposal_count_bound"] ||
        return _result(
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
        return _result(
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
        return _result(
            "UNRESOLVED",
            "the quotient candidate changed the exhaustive Aut(N) list",
            checks)

    fkeys, _ = GaugeClasses._scalar_parent_key_universe(labels, unit, Nd)
    trivial = isempty(fkeys) && length(tables) == 1
    checks["route_matches_exact_coordinate_universe"] =
        claim["route"] ==
            (trivial ? "trivial" : "exact_aut_gauge_orbits")
    checks["route_matches_exact_coordinate_universe"] ||
        return _result(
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
    _result(
        proved ? "PROVED" : "UNRESOLVED",
        proved ?
            "the exact Aut(N)-by-Gauge relation partitions the covered scalar-F family" :
            "the supplied global quotient did not replay exactly",
        checks;
        quotient = claim)
end

function main()
    length(ARGS) == 5 || error(
        "usage: scientific_scalar_fusion_quotient_driver.jl " *
        "DOMAIN CANDIDATE PROPOSALS RUNTIME OUTPUT")
    domain_path, candidate_path, proposal_root, runtime_path, output_path = ARGS
    result = try
        _validate_runtime_request(runtime_path)
        replay_quotient(
            domain_path, candidate_path, proposal_root;
            progress=_progress_callback())
    catch error
        if error isa InterruptException || error isa OutOfMemoryError
            rethrow()
        elseif error isa Verify.SpecificationInputError ||
               error isa Verify.Exact.ExactInputError
            _result(
                "IMPLEMENTATION_FAILURE",
                "a parent-proved scalar quotient input failed exact reconstruction",
                Dict{String,Any}("parent_input_reconstructed" => false))
        else
            if get(ENV, "AUTOTQFT_REPLAY_DEBUG", "0") == "1"
                showerror(stderr, error, catch_backtrace())
                println(stderr)
            end
            _result(
                "IMPLEMENTATION_FAILURE",
                "the exact scalar global-quotient replay process did not close",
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
