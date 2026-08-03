#!/usr/bin/env julia

"""Fresh exact C8 replay for one scalar R-domain over one fixed F parent.

The Python boundary consumes the positive fusion-parent receipt and, for a
nonempty locus, every positive dependent braided-child receipt.  This kernel
binds all supplied child N/F coordinates to the parent, checks the complete
R-coordinate universe and distinctness, and independently replays either an
exact hexagon point-count witness or an exact emptiness witness.  It does not
recheck pentagon or hexagon validity of individual children and does not
compute the joint F/R quotient.
"""

include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "exact_runtime_probe.jl"))
using .Solve
using .ExactRuntimeProbe
import JSON
import SHA

const SCHEMA =
    "scientific-scalar-braiding-coverage-kernel@v1-candidate"
const SCOPE =
    "declared_scalar_r_solution_domain_over_one_f_parent_only_no_joint_quotient"
const CANDIDATE_SCHEMA =
    "scientific-scalar-braiding-coverage-candidate@v1-candidate"
const CANDIDATE_AUTHORITY =
    "untrusted_scalar_braiding_coverage_candidate_no_verdict_no_quotient_no_writer"
const COVERAGE_DOMAIN =
    "all-nondegenerate-scalar-hexagon-solutions-over-one-exact-f-parent@v1"

function _result(
        outcome, route, detail, checks;
        contract_outcome = "PROVED", coverage_outcome = outcome)
    Dict{String,Any}(
        "schema" => SCHEMA,
        "scope" => SCOPE,
        "coverage_route" => route,
        "outcome" => outcome,
        "detail" => detail,
        "checks" => checks,
        "contract" => Dict{String,Any}(
            "outcome" => contract_outcome,
            "detail" => contract_outcome == "PROVED" ?
                "the exact F parent, R request, proposal accounting, and any dependent child receipts are bound" :
                detail),
        "coverage" => contract_outcome == "PROVED" ?
            Dict{String,Any}(
                "outcome" => coverage_outcome,
                "detail" => detail) : nothing,
        "unknown_coordinates_selected" => false,
        "solver_invoked" => false,
        "heuristic_pruning_used" => false,
        "fusion_validity_recomputed" => false,
        "braided_child_validity_recomputed" => false,
        "solution_family_coverage_replayed" => outcome == "PROVED",
        "exact_equivalence_computed" => false,
        "global_quotient_computed" => false,
        "category_identity_computed" => false,
        "writer_invoked" => false)
end

function _validate_runtime_request(path)
    runtime = JSON.parsefile(path)
    Set(keys(runtime)) == Set([
        "schema", "attestation_id", "observation_context", "body"]) ||
        error("braiding coverage runtime request fields changed")
    runtime["schema"] == "exact-runtime-attestation@v1" ||
        error("unsupported braiding coverage runtime request")
    runtime["observation_context"] ==
        "scalar_braiding_solution_family_coverage_replay_process" ||
        error("braiding coverage runtime context changed")
    body = runtime["body"]
    body isa AbstractDict ||
        error("braiding coverage runtime body is absent")
    observed = ExactRuntimeProbe.observe_julia_runtime()
    for key in (
            "julia_runtime", "oscar_environment", "singular_runtime",
            "platform", "thread_environment")
        get(body, key, nothing) == observed[key] ||
            error("braiding coverage scientific runtime changed at $key")
    end
    runtime
end

function _safe_artifact_path(root, logical_name)
    logical_name isa AbstractString ||
        error("braiding witness logical name is not a string")
    isabspath(logical_name) &&
        error("braiding witness logical name is absolute")
    parts = split(String(logical_name), '/')
    (isempty(parts) || any(part -> part in ("", ".", ".."), parts)) &&
        error("braiding witness logical name is not canonical")
    path = abspath(joinpath(root, parts...))
    root_path = abspath(root)
    prefix = root_path * string(Base.Filesystem.path_separator)
    startswith(path, prefix) ||
        error("braiding witness escaped its materialization root")
    isfile(path) || error("braiding witness is absent")
    path
end

_sha256(path) = bytes2hex(SHA.sha256(read(path)))

function _strict_candidate(path)
    candidate = JSON.parsefile(path)
    Set(keys(candidate)) == Set([
        "schema", "canonicalizer", "digest_algorithm", "candidate_id",
        "body"]) || error("braiding coverage candidate fields changed")
    candidate["schema"] == CANDIDATE_SCHEMA ||
        error("braiding coverage candidate schema changed")
    body = candidate["body"]
    get(body, "authority", "") == CANDIDATE_AUTHORITY ||
        error("braiding coverage candidate authority changed")
    get(body, "coverage_domain_profile", "") == COVERAGE_DOMAIN ||
        error("braiding coverage domain changed")
    get(body, "scientific_verdict", nothing) == "NONE" ||
        error("untrusted braiding coverage candidate carries a verdict")
    for field in (
            "solution_family_exhaustion_authority",
            "exact_equivalence_authority", "global_quotient_authority",
            "category_identity_authority", "admission_authority",
            "writer_authority", "product_authority")
        get(body, field, nothing) === false ||
            error("braiding coverage candidate crossed authority at $field")
    end
    candidate
end

function _load_parent(path)
    document = Solve.Verify.load_spec_document(path)
    get(document, "schema", nothing) == "spec@v3" ||
        throw(Solve.Verify.SpecificationInputError(
            "braiding coverage parent requires spec@v3"))
    get(document, "indexing", nothing) == "scalar@v1" ||
        throw(Solve.Verify.SpecificationInputError(
            "braiding coverage parent requires scalar@v1 indexing"))
    loaded = Solve.Verify._load_spec_v3_scalar_envelope(
        path; document = document)
    isempty(loaded.unrecognised) ||
        throw(Solve.Verify.SpecificationInputError(
            "braiding coverage parent contains unrecognised tokens"))
    loaded
end

function _rkeys(labels, unit, Nd)
    nonunit = [label for label in labels if label != unit]
    NTuple{3,String}[
        (a, b, c)
        for a in nonunit, b in nonunit, c in labels
        if get(Nd, (a, b, c), 0) > 0]
end

function _load_proposals(candidate, proposal_root, parent)
    labels, unit, Nd, Ftab, _ = parent.data
    expected_rkeys = Set(_rkeys(labels, unit, Nd))
    rows = candidate["body"]["proposal_bindings"]
    indices = Int[row["solver_index"] for row in rows]
    indices == collect(1:length(rows)) ||
        throw(Solve.Verify.SpecificationInputError(
            "braiding proposal indices are not consecutive"))
    tables = Any[]
    for index in indices
        path = joinpath(
            proposal_root,
            "proposal-" * lpad(string(index), 6, '0') * ".json")
        document = Solve.Verify.load_spec_document(path)
        get(document, "schema", nothing) == "spec@v3" ||
            throw(Solve.Verify.SpecificationInputError(
                "braiding proposal requires spec@v3"))
        loaded = Solve.Verify._load_spec_v3_scalar_envelope(
            path; document = document)
        labels2, unit2, Nd2, Ftab2, Rtab = loaded.data
        labels2 == labels && unit2 == unit && Nd2 == Nd && Ftab2 == Ftab ||
            throw(Solve.Verify.SpecificationInputError(
                "braiding proposal does not exactly match its F parent"))
        isempty(loaded.unrecognised) ||
            throw(Solve.Verify.SpecificationInputError(
                "braiding proposal contains unrecognised tokens"))
        Set(keys(Rtab)) == expected_rkeys ||
            throw(Solve.Verify.SpecificationInputError(
                "braiding proposal does not contain the complete exact R-coordinate universe"))
        push!(tables, Rtab)
    end
    for i in eachindex(tables), j in 1:(i - 1)
        tables[i] == tables[j] &&
            throw(Solve.Verify.SpecificationInputError(
                "braiding proposal family repeats one exact R point"))
    end
    tables, expected_rkeys
end

function _witness_index(candidate)
    rows = candidate["body"]["witness_artifacts"]
    index = Dict{String,Any}()
    for row in rows
        logical = String(row["logical_name"])
        haskey(index, logical) &&
            error("braiding coverage candidate repeats a witness")
        index[logical] = row
    end
    index
end

function _bound_witness(ref, witness_root, witness_index)
    logical = String(ref["file"])
    row = get(witness_index, logical, nothing)
    row isa AbstractDict ||
        error("hexagon witness is outside the coverage candidate")
    get(row, "witness_kind", nothing) == get(ref, "kind", nothing) ||
        error("hexagon witness kind changed")
    artifact = row["artifact"]
    get(artifact, "sha256", nothing) == get(ref, "sha256", nothing) ||
        error("hexagon witness digest binding changed")
    path = _safe_artifact_path(witness_root, logical)
    _sha256(path) == String(ref["sha256"]) ||
        error("hexagon witness bytes changed")
    path
end

function _replayed_distinct_count(replay)
    get(replay, "replayed", false) || return nothing
    checks = get(replay, "checks", Dict{String,Any}())
    for key in ("toric_point_count", "trace_form_rank", "standard_monomials")
        value = get(checks, key, nothing)
        value isa Integer && !(value isa Bool) && return BigInt(value)
    end
    nothing
end

function replay_coverage(
        parent_path, candidate_path, proposal_root, witness_root)
    candidate = _strict_candidate(candidate_path)
    body = candidate["body"]
    coverage = body["coverage"]
    route = String(body["coverage_route"])
    checks = Dict{String,Any}()
    expected_scope =
        route == "replayed_hexagon_empty_witness" ?
        "empty_raw_hexagon_solution_locus_over_exact_f_parent" :
        "all_raw_hexagon_solutions_over_exact_f_parent"
    checks["coverage_scope_bound"] =
        get(coverage, "scope", "") == expected_scope &&
        get(coverage, "certified", false) === true &&
        get(coverage, "route", "") == route &&
        route in (
            "trivial", "replayed_hexagon_witness",
            "replayed_hexagon_empty_witness")
    checks["coverage_scope_bound"] ||
        return _result(
            "UNRESOLVED", route,
            "the R-family candidate does not assert the selected exact scope",
            checks)

    parent = _load_parent(parent_path)
    labels, unit, Nd, Ftab, _ = parent.data
    tables, expected_rkeys = _load_proposals(
        candidate, proposal_root, parent)
    checks["proposal_manifest_and_coordinate_universe_bound"] =
        length(tables) == length(body["proposal_bindings"]) &&
        Int(get(coverage, "extracted", -1)) == length(tables)
    checks["proposal_manifest_and_coordinate_universe_bound"] ||
        return _result(
            "INPUT_INVALID", route,
            "the materialized R points differ from the coverage candidate",
            checks)
    checks["all_r_points_exactly_distinct"] = all(
        tables[i] != tables[j]
        for i in eachindex(tables) for j in 1:(i - 1))
    checks["all_r_points_exactly_distinct"] ||
        return _result(
            "INPUT_INVALID", route,
            "the materialized R family repeats an exact point",
            checks)
    witness_index = _witness_index(candidate)

    proved = if route == "trivial"
        checks["trivial_hexagon_theorem_hypotheses"] =
            isempty(expected_rkeys) && length(labels) == 1 &&
            unit == only(labels) && length(tables) == 1 &&
            isempty(only(tables)) && isempty(witness_index) &&
            Int(get(coverage, "vdim", -1)) == 1 &&
            get(coverage, "trust", "") == "theorem"
        checks["trivial_hexagon_theorem_hypotheses"]
    elseif route in (
            "replayed_hexagon_witness",
            "replayed_hexagon_empty_witness")
        witness = coverage["witness"]
        path = _bound_witness(witness, witness_root, witness_index)
        # scientific-ref:
        # EGNO_braiding_hexagons@tensor_categories_2015_def_8_1_1
        # The witness replay rebuilds the complete pair of repository-convention
        # hexagon systems over this fixed exact F parent; no equation is sampled.
        replay = Solve.Witness.replay_hexagon(
            path, labels, unit, Nd, Ftab)
        count = _replayed_distinct_count(replay)
        checks["fresh_hexagon_witness_replayed"] =
            get(replay, "replayed", false) &&
            get(coverage["replay"], "replayed", false) &&
            get(coverage["replay"], "checks", nothing) == replay["checks"]
        if route == "replayed_hexagon_empty_witness"
            witness_kind = String(get(witness, "kind", ""))
            checks["exact_empty_hexagon_locus_replayed"] =
                isempty(tables) &&
                Int(get(coverage, "dim", 0)) == -1 &&
                Int(get(coverage, "vdim", -1)) == 0 &&
                Int(get(coverage, "extracted", -1)) == 0 &&
                (witness_kind == "empty" ||
                 (witness_kind == "vdim" && count == BigInt(0)))
            checks["fresh_hexagon_witness_replayed"] &&
                checks["exact_empty_hexagon_locus_replayed"]
        else
            checks["distinct_root_count_equals_supplied_r_points"] =
                count !== nothing && count == BigInt(length(tables))
            checks["fresh_hexagon_witness_replayed"] &&
                checks["distinct_root_count_equals_supplied_r_points"]
        end
    else
        false
    end
    checks["all_candidate_witnesses_consumed"] = all(
        logical -> begin
            path = _safe_artifact_path(witness_root, logical)
            row = witness_index[logical]
            _sha256(path) == String(row["artifact"]["sha256"])
        end,
        keys(witness_index))
    proved &= checks["all_candidate_witnesses_consumed"]
    _result(
        proved ? "PROVED" : "UNRESOLVED", route,
        proved ?
            (route == "replayed_hexagon_empty_witness" ?
             "the exact per-parent scalar R solution locus replayed empty" :
             "the exact per-parent scalar R solution family replayed complete") :
            "the supplied R-domain candidate did not close its exact count",
        checks)
end

function main()
    length(ARGS) == 6 || error(
        "usage: scientific_scalar_braiding_coverage_driver.jl " *
        "PARENT CANDIDATE PROPOSALS WITNESSES RUNTIME OUTPUT")
    parent_path, candidate_path, proposal_root, witness_root,
        runtime_path, output_path = ARGS
    result = try
        _validate_runtime_request(runtime_path)
        replay_coverage(
            parent_path, candidate_path, proposal_root, witness_root)
    catch error
        if error isa Solve.Verify.SpecificationInputError ||
           error isa Solve.Verify.Exact.ExactInputError
            _result(
                "INPUT_INVALID", "UNKNOWN",
                "the R-family input failed its exact scalar presentation contract",
                Dict{String,Any}("exact_input_contract" => false);
                contract_outcome = "INPUT_INVALID",
                coverage_outcome = nothing)
        elseif error isa InterruptException || error isa OutOfMemoryError
            rethrow()
        else
            if get(ENV, "AUTOTQFT_REPLAY_DEBUG", "0") == "1"
                showerror(stderr, error, catch_backtrace())
                println(stderr)
            end
            _result(
                "IMPLEMENTATION_FAILURE", "UNKNOWN",
                "the exact scalar braiding coverage process did not close",
                Dict{String,Any}("exception_free" => false);
                contract_outcome = "IMPLEMENTATION_FAILURE",
                coverage_outcome = nothing)
        end
    end
    open(output_path, "w") do handle
        JSON.print(handle, result)
    end
end

main()
