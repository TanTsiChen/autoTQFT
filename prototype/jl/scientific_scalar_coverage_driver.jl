#!/usr/bin/env julia

"""Exact C8 coverage replay, selected as fusion or braiding by the consumer.

The fusion path binds one N-only domain and complete F proposals; the braiding
path binds one fixed N/F parent and complete R proposals. Their mathematical
coverage tests remain separate. Python consumes the positive object receipts;
this driver neither rechecks object validity nor computes identity or quotient.
"""

const KIND = length(ARGS) == 7 && ARGS[1] in ("fusion", "braiding") ?
    ARGS[1] : error(
        "usage: scientific_scalar_coverage_driver.jl " *
        "fusion|braiding DOMAIN_OR_PARENT CANDIDATE PROPOSALS WITNESSES RUNTIME OUTPUT")
const IS_FUSION = KIND == "fusion"

include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "exact_runtime_probe.jl"))
using .Solve
using .ExactRuntimeProbe
import JSON
import SHA

const SCHEMA = "scientific-scalar-$(KIND)-coverage-kernel@v1-candidate"
const SCOPE = IS_FUSION ?
    "declared_scalar_fusion_solution_family_coverage_only_no_quotient_no_writer" :
    "declared_scalar_r_solution_domain_over_one_f_parent_only_no_joint_quotient"
const CANDIDATE_SCHEMA = "scientific-scalar-$(KIND)-coverage-candidate@v1-candidate"
const CANDIDATE_AUTHORITY =
    "untrusted_scalar_$(KIND)_coverage_candidate_no_verdict_no_quotient_no_writer"
const COVERAGE_DOMAIN = IS_FUSION ?
    "all-nondegenerate-scalar-pentagon-solutions-mod-gauge@v1" :
    "all-nondegenerate-scalar-hexagon-solutions-over-one-exact-f-parent@v1"
const REPLAY_PROGRESS = (event, details) -> begin
    println(stderr, "coverage_", KIND, ": ", event, " ", details)
    flush(stderr)
end

function _result(
        outcome, route, detail, checks;
        contract_outcome = "PROVED", coverage_outcome = outcome)
    result = Dict{String,Any}(
        "schema" => SCHEMA,
        "scope" => SCOPE,
        "coverage_route" => route,
        "outcome" => outcome,
        "detail" => detail,
        "checks" => checks,
        "contract" => Dict{String,Any}(
            "outcome" => contract_outcome,
            "detail" => contract_outcome == "PROVED" ?
                (IS_FUSION ?
                 "the exact request, candidate, domain, proposals, and parents are bound" :
                 "the exact F parent, R request, proposal accounting, and any dependent child receipts are bound") :
                detail),
        "coverage" => contract_outcome == "PROVED" ?
            Dict{String,Any}(
                "outcome" => coverage_outcome,
                "detail" => detail) : nothing,
        "unknown_coordinates_selected" => false,
        "solver_invoked" => false,
        "heuristic_pruning_used" => false,
        "solution_family_coverage_replayed" => outcome == "PROVED",
        "exact_equivalence_computed" => false,
        "global_quotient_computed" => false,
        "category_identity_computed" => false,
        "writer_invoked" => false)
    if IS_FUSION
        result["object_validity_recomputed"] = false
    else
        result["fusion_validity_recomputed"] = false
        result["braided_child_validity_recomputed"] = false
    end
    result
end

function _validate_runtime_request(path)
    runtime = JSON.parsefile(path)
    Set(keys(runtime)) == Set([
        "schema", "attestation_id", "observation_context", "body"]) ||
        error("coverage runtime request fields changed")
    runtime["schema"] == "exact-runtime-attestation@v1" ||
        error("unsupported coverage runtime request")
    runtime["observation_context"] ==
        "scalar_$(KIND)_solution_family_coverage_replay_process" ||
        error("coverage runtime context changed")
    body = runtime["body"]
    body isa AbstractDict || error("coverage runtime body is absent")
    observed = ExactRuntimeProbe.observe_julia_runtime()
    for key in (
            "julia_runtime", "oscar_environment", "singular_runtime",
            "platform", "thread_environment")
        get(body, key, nothing) == observed[key] ||
            error("coverage scientific runtime changed at $key")
    end
    runtime
end

function _safe_artifact_path(root, logical_name)
    logical_name isa AbstractString ||
        error("coverage artifact logical name is not a string")
    isabspath(logical_name) &&
        error("coverage artifact logical name is absolute")
    parts = split(String(logical_name), '/')
    (isempty(parts) || any(part -> part in ("", ".", ".."), parts)) &&
        error("coverage artifact logical name is not canonical")
    path = abspath(joinpath(root, parts...))
    root_path = abspath(root)
    prefix = root_path * string(Base.Filesystem.path_separator)
    startswith(path, prefix) ||
        error("coverage artifact escaped its materialization root")
    isfile(path) || error("coverage artifact is absent")
    path
end

_sha256(path) = bytes2hex(SHA.sha256(read(path)))

_plain(value::AbstractDict) = Dict{String,Any}(
    String(key) => _plain(item) for (key, item) in value)
_plain(value::AbstractVector) = Any[_plain(item) for item in value]
_plain(value) = value

function _strict_candidate(path)
    candidate = JSON.parsefile(path)
    Set(keys(candidate)) == Set([
        "schema", "canonicalizer", "digest_algorithm", "candidate_id",
        "body"]) || error("coverage candidate fields changed")
    candidate["schema"] == CANDIDATE_SCHEMA ||
        error("coverage candidate schema changed")
    body = candidate["body"]
    get(body, "authority", "") == CANDIDATE_AUTHORITY ||
        error("coverage candidate authority changed")
    get(body, "coverage_domain_profile", "") == COVERAGE_DOMAIN ||
        error("coverage domain profile changed")
    get(body, "scientific_verdict", nothing) == "NONE" ||
        error("untrusted coverage candidate carries a verdict")
    for field in (
            "solution_family_exhaustion_authority",
            "exact_equivalence_authority", "global_quotient_authority",
            "category_identity_authority", "admission_authority",
            "writer_authority", "product_authority")
        get(body, field, nothing) === false ||
            error("coverage candidate crossed authority at $field")
    end
    candidate
end

function _load_domain(path)
    document = Solve.Verify.load_spec_document(path)
    get(document, "schema", nothing) == "spec@v3" ||
        throw(Solve.Verify.SpecificationInputError(
            "coverage domain requires spec@v3"))
    loaded = Solve.Verify._load_spec_v3_scalar_envelope(
        path; document = document)
    labels, unit, Nd, Ftab, Rtab = loaded.data
    isempty(Ftab) && isempty(Rtab) ||
        throw(Solve.Verify.SpecificationInputError(
            "coverage coordinate domain must be N-only"))
    isempty(loaded.unrecognised) ||
        throw(Solve.Verify.SpecificationInputError(
            "coverage coordinate domain contains unrecognised tokens"))
    labels, unit, Nd
end

function _load_f_proposals(candidate, proposal_root, labels, unit, Nd)
    rows = candidate["body"]["proposal_bindings"]
    indices = Int[row["solver_index"] for row in rows]
    indices == collect(1:length(rows)) ||
        throw(Solve.Verify.SpecificationInputError(
            "coverage proposal indices are not consecutive"))
    tables = Solve.FTable[]
    for index in indices
        path = joinpath(
            proposal_root,
            "proposal-" * lpad(string(index), 6, '0') * ".json")
        document = Solve.Verify.load_spec_document(path)
        get(document, "schema", nothing) == "spec@v3" ||
            throw(Solve.Verify.SpecificationInputError(
                "coverage proposal requires spec@v3"))
        loaded = Solve.Verify._load_spec_v3_scalar_envelope(
            path; document = document)
        labels2, unit2, Nd2, Ftab, Rtab = loaded.data
        labels2 == labels && unit2 == unit && Nd2 == Nd ||
            throw(Solve.Verify.SpecificationInputError(
                "coverage proposal belongs to another based ring"))
        isempty(Rtab) ||
            throw(Solve.Verify.SpecificationInputError(
                "scalar fusion coverage proposal contains R data"))
        isempty(loaded.unrecognised) ||
            throw(Solve.Verify.SpecificationInputError(
                "coverage proposal contains unrecognised tokens"))
        push!(tables, Ftab)
    end
    for i in eachindex(tables), j in 1:(i - 1)
        tables[i] == tables[j] &&
            throw(Solve.Verify.SpecificationInputError(
                "coverage proposal family repeats one exact F point"))
    end
    tables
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

function _load_r_proposals(candidate, proposal_root, parent)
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
            error("coverage candidate repeats a witness logical name")
        index[logical] = row
    end
    index
end

function _bound_witness(ref, witness_root, witness_index)
    logical = String(ref["file"])
    row = get(witness_index, logical, nothing)
    row isa AbstractDict || error("coverage witness is outside the candidate")
    get(row, "witness_kind", nothing) == get(ref, "kind", nothing) ||
        error("coverage witness kind changed")
    artifact = row["artifact"]
    get(artifact, "sha256", nothing) == get(ref, "sha256", nothing) ||
        error("coverage witness digest binding changed")
    path = _safe_artifact_path(witness_root, logical)
    _sha256(path) == String(ref["sha256"]) ||
        error("coverage witness bytes changed")
    path
end

function _count_from_replay(replay, declared)
    get(replay, "replayed", false) || return false
    checks = get(replay, "checks", Dict{String,Any}())
    standard = get(checks, "standard_monomials", nothing)
    distinct = get(checks, "trace_form_rank", standard)
    distinct isa Integer && !(distinct isa Bool) &&
        Int(distinct) == declared
end

function _exact_strata_manifest(
        rows, paths, keys, expected_complement, declared_cover)
    expected_labels = sort([
        join(keys[index], "|") for index in expected_complement])
    row_labels = try
        sort([String(row["pivot"]) for row in rows])
    catch
        return false
    end
    row_labels == expected_labels || return false
    length(paths) == length(expected_complement) || return false
    isempty(expected_complement) && return isempty(paths)

    documents = try
        [JSON.parsefile(path) for path in paths]
    catch
        return false
    end
    contexts = try
        [document["context"] for document in documents]
    catch
        return false
    end
    if declared_cover == "per_pivot"
        pivots = try
            [Int(context["pivot_index"]) for context in contexts
             if String(get(context, "system", "")) == "strata"]
        catch
            return false
        end
        length(pivots) == length(contexts) || return false
        sort(pivots) == sort(expected_complement) || return false
        return all(
            String(row["pivot"]) == join(keys[pivot], "|")
            for (row, pivot) in zip(rows, pivots))
    elseif declared_cover == "product"
        return all(
            String(get(context, "system", "")) == "strata_product" &&
            try
                Int.(context["pivot_indices"]) == expected_complement
            catch
                false
            end
            for context in contexts)
    end
    false
end

function _main_slice_cover(
        coverage, tables, labels, unit, Nc, witness_root, witness_index,
        checks)
    slice = coverage["slice"]
    slice_path = _bound_witness(
        slice["witness"], witness_root, witness_index)
    replay = Solve.Witness.replay_pentagon(
        slice_path, labels, unit, Nc; progress = REPLAY_PROGRESS)
    declared = Int(slice["extracted"])
    checks["main_slice_count_replayed"] =
        declared == length(tables) &&
        _count_from_replay(replay, declared) &&
        get(slice["replay"], "replayed", false) &&
        get(slice["replay"], "checks", nothing) == replay["checks"]
    checks["main_slice_count_replayed"] || return false

    witness_document = JSON.parsefile(slice_path)
    context = witness_document["context"]
    keys = Solve.pentagon_keys(labels, unit, Nc)
    complement = Int.(get(context, "gauge_complement_indices", Int[]))
    fixed = isempty(complement) ?
        Solve.gauge_fixed_keys(keys, labels, unit, Nc) :
        Solve.c4_gauge_basis(keys, labels, unit, Nc, complement)
    checks["every_proposal_is_in_replayed_main_slice"] = all(
        table -> all(index -> isone(table[keys[index]]), fixed),
        tables)
    checks["every_proposal_is_in_replayed_main_slice"] || return false

    strata = coverage["strata"]
    rows = get(strata, "strata", Any[])
    paths = [
        _bound_witness(row["witness"], witness_root, witness_index)
        for row in rows]
    expected_complement = [
        index for index in fixed
        if !(index in Solve.m1_unit_keys(keys))]
    checks["strata_manifest_is_exact_pivot_cover"] =
        _exact_strata_manifest(
            rows, paths, keys, expected_complement,
            String(get(strata, "strata_cover", "")))
    checks["strata_manifest_is_exact_pivot_cover"] || return false
    replays = Solve.Witness.replay_pentagon_strata(
        paths, labels, unit, Nc; progress = REPLAY_PROGRESS)
    replay_exact = length(replays) == length(rows) && all(
        get(replay, "replayed", false) &&
        get(row["replay"], "replayed", false) &&
        get(row["replay"], "checks", nothing) == replay["checks"]
        for (row, replay) in zip(rows, replays))
    checks["every_pivot_zero_stratum_replayed_empty"] =
        get(strata, "certified", false) && replay_exact &&
        Int.(get(strata, "gauge_complement_indices", expected_complement)) ==
            expected_complement &&
        Int(get(strata, "pivots", -1)) == length(fixed) &&
        Int(get(strata, "m1_pivots", -1)) ==
            length(Solve.m1_gauge_fixed_keys(keys, labels, unit, Nc)) &&
        Int(get(strata, "strata_pivots", -1)) ==
            length(expected_complement)
    checks["every_pivot_zero_stratum_replayed_empty"]
end

function _matching_atlas_leaf(table, keys, leaves)
    matches = String[]
    for row in leaves
        get(row, "kind", "") == "full_rank" || continue
        fixed = Int.(row["fixed_indices"])
        zeros = Int.(row["zero_indices"])
        if all(index -> isone(table[keys[index]]), fixed) &&
           all(index -> iszero(table[keys[index]]), zeros)
            push!(matches, String(row["leaf_id"]))
        end
    end
    length(matches) == 1 ? only(matches) : nothing
end

function _atlas_cover(
        coverage, tables, labels, unit, Nc, witness_root, witness_index,
        checks)
    atlas = _plain(coverage["atlas"])
    for row in atlas["leaves"]
        _bound_witness(row["witness"], witness_root, witness_index)
    end
    replay = Solve.replay_full_ideal_child_atlas(
        atlas, labels, unit, Nc,
        joinpath(witness_root, "f_completeness"); progress = REPLAY_PROGRESS)
    checks["full_atlas_replayed"] =
        get(replay, "replayed", false) &&
        get(atlas["replay"], "replayed", false) &&
        get(atlas["replay"], "checks", nothing) == replay["checks"]
    checks["full_atlas_replayed"] || return false

    keys = Solve.pentagon_keys(labels, unit, Nc)
    origins = [
        _matching_atlas_leaf(table, keys, atlas["leaves"])
        for table in tables]
    checks["every_proposal_has_one_replayed_chart"] =
        all(origin -> origin !== nothing, origins)
    checks["every_proposal_has_one_replayed_chart"] || return false
    counts = Dict{String,Int}()
    for origin in origins
        counts[origin] = get(counts, origin, 0) + 1
    end
    checks["proposal_count_equals_every_leaf_count"] = all(
        get(counts, String(row["leaf_id"]), 0) == Int(row["extracted"])
        for row in atlas["leaves"] if row["kind"] == "full_rank") &&
        all(
            Int(row["extracted"]) == 0
            for row in atlas["leaves"] if row["kind"] == "rank_deficient")
    checks["proposal_count_equals_every_leaf_count"] || return false
    expected_origins = [
        Dict{String,Any}("k" => index, "leaf_id" => origin)
        for (index, origin) in enumerate(origins)]
    checks["solver_origin_manifest_recomputed"] =
        get(atlas, "solution_origins", nothing) == expected_origins
    checks["solver_origin_manifest_recomputed"] || return false
    checks["atlas_total_and_distinct_counts_bound"] =
        Int(get(atlas, "raw_extracted", -1)) == length(tables) &&
        Int(get(atlas, "distinct_extracted", -1)) == length(tables)
    checks["atlas_total_and_distinct_counts_bound"]
end

function replay_fusion_coverage(domain_path, candidate_path, proposal_root, witness_root)
    candidate = _strict_candidate(candidate_path)
    body = candidate["body"]
    route = String(body["coverage_route"])
    coverage = body["coverage"]
    checks = Dict{String,Any}()
    checks["coverage_scope_bound"] =
        get(coverage, "scope", "") ==
            "all_nondegenerate_gauge_orbits" &&
        get(coverage, "certified", false) === true &&
        get(coverage, "route", "") == route
    checks["coverage_scope_bound"] ||
        return _result(
            "UNRESOLVED", route,
            "the coverage candidate does not assert the selected exact scope",
            checks)

    labels, unit, Nd = _load_domain(domain_path)
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    tables = _load_f_proposals(
        candidate, proposal_root, labels, unit, Nd)
    checks["proposal_count_bound"] =
        length(tables) == length(body["proposal_bindings"])
    checks["proposal_count_bound"] ||
        return _result(
            "INPUT_INVALID", route,
            "the materialized proposal set differs from the candidate",
            checks)
    witness_index = _witness_index(candidate)

    proved = if route == "trivial"
        fkeys = Solve.pentagon_keys(labels, unit, Nc)
        checks["rank_one_trivial_theorem_hypotheses"] =
            isempty(fkeys) && length(labels) == 1 && unit == only(labels) &&
            length(tables) == 1 && isempty(only(tables)) &&
            isempty(witness_index)
        checks["rank_one_trivial_theorem_hypotheses"]
    elseif route == "main_slice_plus_empty_pivot_strata"
        _main_slice_cover(
            coverage, tables, labels, unit, Nc,
            witness_root, witness_index, checks)
    elseif route == "full_ideal_child_chart_atlas"
        _atlas_cover(
            coverage, tables, labels, unit, Nc,
            witness_root, witness_index, checks)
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
            "the exact declared scalar fusion solution-family cover replayed" :
            "the supplied coverage candidate did not close the declared family",
        checks)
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

function replay_braiding_coverage(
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
    tables, expected_rkeys = _load_r_proposals(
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
            path, labels, unit, Nd, Ftab; progress = REPLAY_PROGRESS)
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
    domain_path, candidate_path, proposal_root, witness_root,
        runtime_path, output_path = ARGS[2:end]
    result = try
        _validate_runtime_request(runtime_path)
        replay = IS_FUSION ? replay_fusion_coverage : replay_braiding_coverage
        replay(
            domain_path, candidate_path, proposal_root, witness_root)
    catch error
        if error isa Solve.Verify.SpecificationInputError ||
           error isa Solve.Verify.Exact.ExactInputError
            _result(
                "INPUT_INVALID", "UNKNOWN",
                IS_FUSION ?
                    "the C8 input failed its exact scalar presentation contract" :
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
                IS_FUSION ?
                    "the exact scalar coverage replay process did not close" :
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
