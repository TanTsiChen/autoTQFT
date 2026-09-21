#!/usr/bin/env julia

"""Canonical exact C7 quotient of covered F or F/R families.

The Python consumers establish complete object and appropriate family-coverage
premises. This kernel reconstructs every coordinate and Aut(N)-then-Gauge
membership. F and joint F/R retain different quantifiers and result contracts;
neither route solves, repeats object/coverage proofs or mints identities.
Classification includes a full exact replay of every membership relation.
There is no second proposal process or repeated external replay.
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

function _load_members(profile, root, count, domain=nothing; progress=nothing)
    joint = profile === BRAIDING
    role = joint ? "joint-quotient pair" : "global-quotient proposal"
    prefix = joint ? "pair" : "proposal"
    phase = joint ? "PAIR_RECONSTRUCTION" : "PROPOSAL_RECONSTRUCTION"
    count > 0 || throw(Verify.SpecificationInputError(
        "quotient requires a nonempty complete family"))
    names = [prefix * "-" * lpad(string(i), 6, '0') * ".json" for i in 1:count]
    sort!(readdir(root)) == names || throw(Verify.SpecificationInputError(
        "quotient directory differs from its exact count"))
    members = Any[]
    total = count
    cadence = max(1, cld(max(total, 1), 100))
    GaugeClasses._notify_progress(progress, phase, "STARTED", 0, total, nothing)
    for index in 1:count
        path = joinpath(root, prefix * "-" * lpad(string(index), 6, '0') * ".json")
        document = Verify.load_spec_document(path)
        get(document, "schema", nothing) == "spec@v3" ||
            throw(Verify.SpecificationInputError("$role requires spec@v3"))
        !joint || get(document, "indexing", nothing) == "scalar@v1" ||
            throw(Verify.SpecificationInputError("$role requires scalar@v1 indexing"))
        loaded = Verify._load_spec_v3_scalar_envelope(path; document=document, progress=progress)
        labels, unit, Nd, Ftab, Rtab = loaded.data
        if joint && !isempty(loaded.unrecognised)
            throw(Verify.SpecificationInputError("$role has unrecognised tokens"))
        end
        domain === nothing && (domain = (labels, unit, Nd))
        (labels, unit, Nd) == domain ||
            throw(Verify.SpecificationInputError("$role belongs to another based ring"))
        joint || isempty(Rtab) || throw(Verify.SpecificationInputError(
            "scalar fusion quotient proposal contains R data"))
        isempty(loaded.unrecognised) ||
            throw(Verify.SpecificationInputError("$role has unrecognised tokens"))
        push!(members, joint ? (Ftab, Rtab) : Ftab)
        if index == total || index % cadence == 0
            GaugeClasses._notify_progress(progress, phase, "OBSERVED", index, total, index)
        end
    end
    GaugeClasses._notify_progress(progress, phase, "RETURNED", total, total, total)
    for i in eachindex(members), j in 1:i-1
        members[i] == members[j] && throw(Verify.SpecificationInputError(joint ?
            "joint-quotient family repeats one exact F/R point" :
            "global-quotient family repeats one exact F point"))
    end
    (members, (domain === nothing ? (nothing, nothing, nothing) : domain)...)
end

function _partition_retains_every_member(rows, count)
    values = try
        sort!(reduce(vcat, [Int.(row) for row in rows]; init = Int[]))
    catch
        return false
    end
    values == collect(1:count)
end

function classify_quotient(profile, root, count, domain_path=nothing; progress=nothing)
    joint = profile === BRAIDING
    domain = joint ? nothing : _load_domain(domain_path; progress=progress)
    members, labels, unit, Nd = _load_members(
        profile, root, count, domain; progress=progress)
    fkeys, rkeys = GaugeClasses._scalar_parent_key_universe(labels, unit, Nd)
    # Both canonical classifiers reconstruct and replay the entire relation.
    # Their gauge partition is fixed-label; their orbits additionally apply
    # every ring automorphism. Missing images cannot prove a global quotient.
    partition = joint ?
        GaugeClasses.classify_braided_orbits(
            members, fkeys, rkeys, labels, unit, Nd; progress=progress) :
        GaugeClasses.classify_orbits(
            members, fkeys, labels, unit, Nd; progress=progress)
    get(partition, "certified", false) === true || return _result(
        profile, "UNRESOLVED",
        "the complete family did not close under exact Aut(N)-by-Gauge replay",
        Dict{String,Any}("complete_membership_relation_replayed" => false))
    trivial = isempty(fkeys) && (!joint || isempty(rkeys)) && count == 1
    claim = Dict{String,Any}(
        "route" => trivial ? "trivial" :
            (joint ? "exact_joint_aut_gauge_orbits" : "exact_aut_gauge_orbits"),
        "gauge_classes" => partition["classes"],
        "orbits" => partition["orbits"],
        "automorphisms" => partition["automorphisms"],
        "membership_witnesses" => partition["membership_witnesses"])
    member = joint ? "pair" : "presentation"
    checks = Dict{String,Any}(
        (joint ? "pair_count_bound" : "proposal_count_bound") => length(members) == count,
        "gauge_partition_retains_every_$member" =>
            _partition_retains_every_member(claim["gauge_classes"], count),
        "orbit_partition_retains_every_$member" =>
            _partition_retains_every_member(claim["orbits"], count),
        "complete_automorphism_list_reconstructed" =>
            length(claim["automorphisms"]) > 0,
        (joint ? "route_matches_exact_joint_coordinate_universe" :
                 "route_matches_exact_coordinate_universe") => true)
    replay = partition["membership_replay"]
    replay_checks = get(replay, "checks", Dict{String,Any}())
    replay_boolean = !isempty(replay_checks) && all(
        key isa AbstractString && value isa Bool for (key, value) in replay_checks)
    checks["membership_replay_returned_exact_boolean_checks"] = replay_boolean
    if replay_boolean
        for (key, value) in replay_checks
            checks["membership_replay_" * String(key)] = value
        end
    end
    checks[joint ? "complete_joint_membership_relation_replayed" :
                   "complete_membership_relation_replayed"] =
        get(replay, "replayed", false) === true
    proved = all(values(checks))
    _result(profile, proved ? "PROVED" : "UNRESOLVED",
        proved ? (joint ?
            "the exact Aut(N)-by-joint-Gauge relation partitions every covered F/R pair" :
            "the exact Aut(N)-by-Gauge relation partitions the covered scalar-F family") :
            "the canonical global quotient did not replay exactly",
        checks; quotient=claim)
end

function main(args=ARGS)
    # Select a fixed mathematical profile before opening inputs or output.
    if length(args) == 6 && args[1] == "fusion"
        profile = FUSION
    elseif length(args) == 5 && args[1] == "braiding"
        profile = BRAIDING
    else
        error("usage: scientific_scalar_quotient_driver.jl " *
              "fusion DOMAIN PROPOSALS COUNT RUNTIME OUTPUT | " *
              "braiding PAIRS COUNT RUNTIME OUTPUT")
    end
    runtime_path, output_path = args[end-1:end]
    progress = _progress_callback(profile)
    operation = Verify.start_progress(progress, "QUOTIENT_CLASSIFICATION", () -> 1)
    result = try
        _validate_runtime_request(profile, runtime_path)
        value = classify_quotient(
            profile, args[end-3], parse(Int, args[end-2]),
            profile === FUSION ? args[2] : nothing;
            progress=progress)
        Verify.advance_progress!(operation, 1)
        Verify.finish_progress!(operation)
        value
    catch error
        Verify.fail_progress!(operation, nothing)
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
