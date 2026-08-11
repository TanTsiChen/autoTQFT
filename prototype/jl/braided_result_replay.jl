#!/usr/bin/env julia
# Independently replay one strict N-only ring_result@v2 braided closure.
#
# This process does not trust the producer's in-memory replay.  It reloads every
# emitted F/R spec, reruns the exact terminal checkers, replays the full F atlas
# and every hexagon witness, and reconstructs both the F-only and joint (F,R)
# Aut(N)-by-Gauge membership partitions from their explicit edges.
#
# Usage:
#   OUT=<optional-json> julia --project=<env> braided_result_replay.jl \
#       <ring_result.json>

include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "src", "GaugeClasses.jl"))
using .Solve, .GaugeClasses
import JSON, SHA

const PROFILE_DATA_FIELDS = (
    "rank", "twist_h", "twist_h_exact",
    "twist_h_by_label_exact", "gauss",
    "gauss_phase_exact", "central_charge_mod_8_exact",
    "pseudo_unitary", "unitarizability",
    "spherical_structure", "spherical_structure_origin",
    "ribbon_structure", "ribbon_structure_origin",
    "muger_center_kind", "muger_center_simple_labels",
    "global_dimension", "fp_global_dimension", "lower_rung")

# Independent copy by design.  A changed set requires a successor contract ID;
# observed/future tags are never unioned into this set.
const BRAIDED_TERMINAL_ROUTING_CONTRACT_ID =
    "ring-result-v2-braided-terminal-routing@v1"
const CURRENT_BRAIDED_TERMINAL_VERDICTS = Set([
    "MTC_pseudounitary",
    "premodular",
    "symmetric",
    "nondegenerate_braided_nonunitary",
    "degenerate_braided_nonunitary",
    "symmetric_nonunitary",
])

function braided_terminal_routing_contract()
    Dict{String,Any}(
        "schema" => "braided-terminal-routing-contract-export@v1",
        "contract_id" => BRAIDED_TERMINAL_ROUTING_CONTRACT_ID,
        "current_braided_terminal_verdicts" =>
            sort!(collect(CURRENT_BRAIDED_TERMINAL_VERDICTS)))
end


const F_POINT_COUNT_MODEL =
    "scheme_length_plus_trace_form_distinct_points_char0@v1"
const OUTPUT_AUTHORITY =
    "fusion_and_braided_parents_only_no_refinement_children"
const F_PARENT_ROW_REQUIRED_FIELDS =
    Set(["k", "spec", "verdict", "detail"])
const F_PARENT_ROW_ALLOWED_FIELDS =
    union(
        F_PARENT_ROW_REQUIRED_FIELDS,
        Set(["chart_leaf", "gauge_class"]))
const BRAIDED_PARENT_ROW_REQUIRED_FIELDS = Set([
    "f_k", "k", "spec", "verdict", "detail", "seconds",
    "braided_gauge_class", "braided_equivalence_orbit",
])
const BRAIDED_PARENT_ROW_ALLOWED_FIELDS =
    union(
        BRAIDED_PARENT_ROW_REQUIRED_FIELDS,
        Set(PROFILE_DATA_FIELDS))

_sha256(path) =
    SHA.bytes2hex(SHA.sha256(read(path)))

function _artifact_path(root::String, relative)
    relative isa AbstractString ||
        error("artifact reference is not a string")
    isabspath(relative) &&
        error("artifact reference is absolute")
    normalized = normpath(String(relative))
    any(==(".."), splitpath(normalized)) &&
        error("artifact reference escapes its ring directory")
    path = abspath(joinpath(root, normalized))
    isfile(path) ||
        error("referenced artifact is absent")
    # Lexical `..` rejection is insufficient when a referenced path contains
    # a symlink.  Bind replay to the physical ring directory as well.
    resolved_root = realpath(root)
    resolved_path = realpath(path)
    root_prefix =
        resolved_root *
        string(Base.Filesystem.path_separator)
    (resolved_path == resolved_root ||
     startswith(resolved_path, root_prefix)) ||
        error("artifact reference escapes its ring directory")
    resolved_path
end

function _strict_scalar_v3_data(loaded, labels, unit, Nd)
    loaded.schema == "spec@v3" || return nothing
    labels2, unit2, Nd2, Ftab, Rtab = loaded.data
    labels2 == labels || return nothing
    unit2 == unit || return nothing
    Nd2 == Nd || return nothing
    Ftab, Rtab
end

_partition(raw) = [Int.(members) for members in raw]

_plain(value::AbstractDict) =
    Dict{String,Any}(
        String(key) => _plain(item)
        for (key, item) in value)
_plain(value::AbstractVector) =
    Any[_plain(item) for item in value]
_plain(value) = value

function _profile_matches(row, data)
    all(
        haskey(row, field) == haskey(data, field) &&
        (!haskey(data, field) || row[field] == data[field])
        for field in PROFILE_DATA_FIELDS)
end

function _parent_row_shape(row, required, allowed)
    row isa AbstractDict || return false
    fields = Set(String.(keys(row)))
    issubset(required, fields) &&
        issubset(fields, allowed)
end

"""Bind an optional atlas-derived R4 projection to the freshly replayed leaf.

Artifacts emitted before this route existed remain replayable when both new
fields are absent.  Once either field is present, the entire local count,
witness reference, and fresh replay receipt must be exactly the preferred
determinant-open chart of the complete atlas.  The predicate is enforced for
every artifact, but its named check is emitted only when the route is present:
the absence-only legacy case is not a new proposition in a historical v1
replay document.
"""
function _atlas_preferred_r4_projection_bound(r4, atlas)
    route_present = haskey(r4, "route")
    leaf_present = haskey(r4, "atlas_leaf_id")
    route_present == leaf_present || return false
    route_present || return true
    get(r4, "route", "") ==
        Solve.FULL_IDEAL_ATLAS_R4_ROUTE || return false

    rows = get(atlas, "leaves", Any[])
    preferred = [
        row for row in rows
        if get(row, "kind", "") == "full_rank" &&
           isempty(get(row, "zero_indices", Any[])) &&
           all(
               decision ->
                   get(decision, "nonzero", false) === true,
               get(row, "decision_path", Any[]))]
    length(preferred) == 1 || return false
    leaf = only(preferred)
    decisions = get(leaf, "decision_path", Any[])
    pivots = try
        Int[decision["pivot_index"] for decision in decisions]
    catch
        return false
    end
    preferred_complement = try
        Int.(atlas["preferred_complement_indices"])
    catch
        return false
    end
    full_rank = try
        Int(atlas["full_gauge_rank"])
    catch
        return false
    end
    m1_rank = try
        Int(atlas["m1_gauge_rank"])
    catch
        return false
    end
    get(leaf, "leaf_id", "") == "leaf-000001" ||
        return false
    pivots == preferred_complement || return false
    length(get(leaf, "fixed_indices", Any[])) ==
        full_rank || return false
    length(pivots) == full_rank - m1_rank || return false
    get(r4, "atlas_leaf_id", "") ==
        get(leaf, "leaf_id", nothing) || return false
    get(r4, "certified", false) === true || return false
    get(r4, "trust", "") == "witnessed" || return false
    get(r4, "method", "") ==
        Solve.FULL_IDEAL_ATLAS_R4_METHOD || return false
    isempty(intersect(
        Set(String.(keys(r4))),
        Set([
            "localization", "gauge_complement_indices",
            "witness_error"]))) || return false
    bindings = (
        ("dim", "dimension"),
        ("vdim", "vdim"),
        ("extracted", "extracted"),
        ("witness", "witness"),
        ("replay", "replay"))
    all(
        get(r4, target, nothing) ==
            get(leaf, source, nothing)
        for (target, source) in bindings) || return false
    if get(leaf, "point_count_method", "") ==
       "trace_form_rank_char0"
        get(r4, "vdim_radical", nothing) ==
            get(leaf, "distinct_points", nothing)
    else
        !haskey(r4, "vdim_radical")
    end
end

function _main(result_path::String)
    result_path = abspath(result_path)
    ringdir = dirname(result_path)
    doc = JSON.parsefile(result_path)
    get(doc, "schema", "") == "ring_result@v2" ||
        error("input is not ring_result@v2")
    get(doc, "pipeline_status", "") == "OK" ||
        error("strict braided replay requires pipeline_status=OK")
    braided = get(doc, "braided_completeness", nothing)
    braided isa AbstractDict &&
        get(braided, "certified", false) ||
        error("ring_result does not claim strict braided completeness")

    object = doc["object"]
    labels = String.(object["labels"])
    unit = String(object["unit"])
    Nd = Dict{Tuple{String,String,String},Int}()
    for row in object["N"]
        Nd[(
            String(row[1]), String(row[2]),
            String(row[3]))] = Int(row[4])
    end
    Nc(a, b, c) =
        get(Nd, (a, b, c), 0) > 0

    checks = Dict{String,Any}()
    out(ok) = Dict{String,Any}(
        "schema" => "braided-result-replay@v1",
        "ring" => String(doc["ring"]),
        "ring_result_sha256" => _sha256(result_path),
        "replayed" => ok,
        "checks" => checks)
    checks["parent_only_authority_bound"] =
        get(doc, "output_authority", "") ==
            OUTPUT_AUTHORITY
    checks["f_parent_row_shapes_bound"] =
        all(
            row -> _parent_row_shape(
                row,
                F_PARENT_ROW_REQUIRED_FIELDS,
                F_PARENT_ROW_ALLOWED_FIELDS),
            doc["f_classes"])
    checks["braided_parent_row_shapes_bound"] =
        all(
            row -> _parent_row_shape(
                row,
                BRAIDED_PARENT_ROW_REQUIRED_FIELDS,
                BRAIDED_PARENT_ROW_ALLOWED_FIELDS),
            doc["braidings"])
    (checks["parent_only_authority_bound"] &&
     checks["f_parent_row_shapes_bound"] &&
     checks["braided_parent_row_shapes_bound"]) ||
        return out(false)
    checks["multiplicity_free_input_bound"] =
        Int(object["rank"]) == length(labels) &&
        unit in labels &&
        length(Nd) == length(object["N"]) &&
        all(
            length(row) == 4 &&
            row[4] isa Integer &&
            !(row[4] isa Bool) &&
            Int(row[4]) == 1
            for row in object["N"])
    checks["multiplicity_free_input_bound"] ||
        return out(false)
    run_env = get(
        doc, "env", Dict{String,Any}())
    checks["strict_request_bound"] =
        get(
            run_env,
            "global_f_coverage_requested",
            false) === true &&
        get(
            run_env,
            "global_f_completeness_requested",
            false) === true &&
        get(
            run_env,
            "global_braided_completeness_requested",
            false) === true &&
        get(run_env, "f_coverage_route", "") ==
            "full_ideal_atlas"
    checks["strict_request_bound"] ||
        return out(false)

    f_rows = sort(
        [row for row in doc["f_classes"]
         if get(row, "verdict", "") == "PROVED"];
        by = row -> Int(row["k"]))
    f_indices = Int.(getindex.(f_rows, "k"))
    checks["terminal_f_index_set"] =
        f_indices == collect(1:length(f_rows)) &&
        length(f_rows) == length(doc["f_classes"])
    checks["terminal_f_index_set"] ||
        return out(false)

    ftabs = Any[]
    fusion_parents = Dict{Int,Any}()
    for row in f_rows
        path = _artifact_path(
            ringdir, row["spec"])
        prepared =
            Solve.Verify._prepare_scalar_fusion_parent(path)
        prepared.parent === nothing &&
            return out(false)
        bound = _strict_scalar_v3_data(
            prepared.parent.loaded, labels, unit, Nd)
        bound === nothing && return out(false)
        Ftab, Rtab = bound
        isempty(Rtab) ||
            return out(false)
        verdict = prepared.verdict
        String(verdict[1]) == String(row["verdict"]) &&
            verdict[2] == row["detail"] ||
            return out(false)
        fusion_parents[Int(row["k"])] =
            prepared.parent
        push!(ftabs, Ftab)
    end
    checks["all_f_specs_exactly_reverified"] = true

    fcomp = doc["f_completeness"]
    coverage = fcomp["coverage"]
    checks["f_completeness_claim_bound"] =
        get(fcomp, "certified", false) &&
        get(coverage, "certified", false) &&
        get(
            fcomp["quotient"],
            "certified", false)
    checks["f_completeness_claim_bound"] ||
        return out(false)
    fkeys = Solve.pentagon_keys(
        labels, unit, Nc)
    r4_projection_fields_present =
        haskey(doc["r4"], "route") ||
        haskey(doc["r4"], "atlas_leaf_id")
    atlas_preferred_r4_projection_bound = true
    if isempty(fkeys)
        checks["f_point_count_model_current"] =
            !haskey(coverage, "atlas")
        checks["f_coverage_replayed"] =
            length(ftabs) == 1 &&
            isempty(first(ftabs)) &&
            get(coverage, "certified", false)
        atlas_preferred_r4_projection_bound =
            !haskey(doc["r4"], "route") &&
            !haskey(doc["r4"], "atlas_leaf_id")
    else
        replayed_atlas =
            haskey(coverage, "atlas") ?
            _plain(coverage["atlas"]) :
            Dict{String,Any}()
        atlas_replay =
            isempty(replayed_atlas) ?
            Dict{String,Any}("replayed" => false) :
            Solve.replay_full_ideal_child_atlas(
                replayed_atlas,
                labels, unit, Nc,
                joinpath(
                    ringdir,
                    "f_completeness"))
        checks["f_point_count_model_current"] =
            haskey(coverage, "atlas") &&
            get(
                coverage["atlas"],
                "point_count_model", "") ==
            F_POINT_COUNT_MODEL
        checks["f_coverage_replayed"] =
            get(coverage, "route", "") ==
                "full_ideal_child_chart_atlas" &&
            haskey(coverage, "atlas") &&
            get(atlas_replay, "replayed", false)
        atlas_preferred_r4_projection_bound =
            _atlas_preferred_r4_projection_bound(
                doc["r4"], replayed_atlas)
    end
    if r4_projection_fields_present
        checks["atlas_preferred_r4_projection_bound"] =
            atlas_preferred_r4_projection_bound
    end
    checks["f_point_count_model_current"] ||
        return out(false)
    checks["f_coverage_replayed"] ||
        return out(false)
    atlas_preferred_r4_projection_bound ||
        return out(false)

    fquotient = fcomp["quotient"]
    f_classes =
        _partition(fquotient["gauge_classes"])
    f_orbits =
        _partition(fquotient["orbits"])
    f_replay =
        GaugeClasses.replay_orbit_memberships(
            ftabs, fkeys, labels, unit, Nd,
            f_classes, f_orbits,
            fquotient["membership_witnesses"])
    checks["f_quotient_replayed"] =
        get(f_replay, "replayed", false) &&
        get(
            fquotient["membership_replay"],
            "replayed", false) &&
        get(
            f_replay, "checks",
            Dict{String,Any}()) ==
        get(
            fquotient["membership_replay"],
            "checks", nothing) &&
        Int(fquotient["n_gauge_classes"]) ==
            length(f_classes) &&
        Int(fquotient["n_orbits"]) ==
            length(f_orbits)
    checks["f_quotient_replayed"] ||
        return out(false)
    f_automorphisms = [
        [sigma[label] for label in labels]
        for sigma in
            GaugeClasses.ring_automorphisms(
                labels, unit, Nd)]
    checks["f_automorphisms_complete"] =
        f_automorphisms ==
        fquotient["automorphisms"]
    checks["f_automorphisms_complete"] ||
        return out(false)

    raw_rows = [
        row for row in doc["braidings"]
        if get(row, "f_k", nothing) isa Integer &&
           !(get(row, "f_k", nothing) isa Bool) &&
           get(row, "k", nothing) isa Integer &&
           !(get(row, "k", nothing) isa Bool)]
    checks["all_braiding_rows_are_terminal_pairs"] =
        length(raw_rows) == length(doc["braidings"])
    checks["all_braiding_rows_are_terminal_pairs"] ||
        return out(false)
    all(
        Int(row["f_k"]) in f_indices
        for row in raw_rows) ||
        return out(false)
    pairs = Any[]
    pair_counts = Dict(
        k => 0 for k in f_indices)
    terminal_ok = true
    for row in raw_rows
        f_k = Int(row["f_k"])
        f_k in f_indices || begin
            terminal_ok = false
            break
        end
        path = _artifact_path(
            ringdir, row["spec"])
        result = Solve.Verify._verify_modular_child(
            fusion_parents[f_k], path)
        result.loaded === nothing && begin
            terminal_ok = false
            break
        end
        bound = _strict_scalar_v3_data(
            result.loaded, labels, unit, Nd)
        bound === nothing && begin
            terminal_ok = false
            break
        end
        Ftab, Rtab = bound
        Ftab == ftabs[f_k] || begin
            terminal_ok = false
            break
        end
        verdict = result.verdict
        data =
            length(verdict) >= 3 ?
            verdict[3] : Dict{String,Any}()
        tag = String(verdict[1])
        if tag != String(row["verdict"]) ||
           verdict[2] != row["detail"] ||
           !(tag in
             CURRENT_BRAIDED_TERMINAL_VERDICTS) ||
           !_profile_matches(row, data)
            terminal_ok = false
            break
        end
        pair_counts[f_k] += 1
        pair_counts[f_k] == Int(row["k"]) || begin
            terminal_ok = false
            break
        end
        push!(pairs, (Ftab, Rtab))
    end
    checks["all_pair_specs_exactly_reverified"] =
        terminal_ok
    terminal_ok || return out(false)

    hex_rows = Dict(
        Int(row["f_k"]) => row
        for row in doc["hex_completeness"])
    hex_ok =
        Set(keys(hex_rows)) == Set(f_indices)
    for f_k in f_indices
        hex_ok || break
        row = hex_rows[f_k]
        declared_count =
            haskey(row, "vdim_radical") ?
            row["vdim_radical"] :
            get(row, "vdim", nothing)
        hex_ok =
            get(row, "certified", false) &&
            declared_count isa Integer &&
            !(declared_count isa Bool) &&
            Int(declared_count) ==
                Int(row["extracted"]) &&
            Int(row["extracted"]) ==
                pair_counts[f_k]
        hex_ok || break
        if get(row, "trust", "") == "theorem"
            non = [label for label in labels
                   if label != unit]
            rkeys = [
                (a, b, c) for a in non
                for b in non for c in labels
                if Nc(a, b, c)]
            hex_ok =
                isempty(rkeys) &&
                Int(row["dim"]) == 0 &&
                Int(row["vdim"]) == 1 &&
                Int(row["extracted"]) == 1 &&
                pair_counts[f_k] == 1
        elseif get(row, "trust", "") ==
               "witnessed"
            ref = row["witness"]
            witness_path = _artifact_path(
                ringdir, ref["file"])
            hex_ok =
                _sha256(witness_path) ==
                    String(ref["sha256"])
            hex_ok || break
            replay =
                Solve.Witness.replay_hexagon(
                    witness_path, labels, unit,
                    Nd, ftabs[f_k])
            hex_ok =
                get(replay, "replayed", false) &&
                get(
                    row["replay"],
                    "replayed", false) &&
                replay["checks"] ==
                    row["replay"]["checks"] &&
                Int(row["extracted"]) ==
                    pair_counts[f_k]
        else
            hex_ok = false
        end
    end
    checks["all_hexagon_counts_replayed"] =
        hex_ok
    hex_ok || return out(false)

    quotient = braided["quotient"]
    pair_manifest = [
        Dict{String,Any}(
            "pair" => i,
            "f_k" => Int(row["f_k"]),
            "r_k" => Int(row["k"]))
        for (i, row) in enumerate(raw_rows)]
    checks["binding_pair_manifest"] =
        pair_manifest == quotient["pairs"]
    checks["binding_pair_manifest"] ||
        return out(false)

    non = [label for label in labels
           if label != unit]
    rkeys = NTuple{3,String}[
        (a, b, c) for a in non for b in non
        for c in labels if Nc(a, b, c)]
    joint_classes =
        _partition(quotient["gauge_classes"])
    joint_orbits =
        _partition(quotient["orbits"])
    joint_replay =
        GaugeClasses.replay_braided_orbit_memberships(
            pairs, fkeys, rkeys, labels, unit, Nd,
            joint_classes, joint_orbits,
            quotient["membership_witnesses"])
    checks["joint_quotient_replayed"] =
        get(quotient, "certified", false) &&
        get(joint_replay, "replayed", false) &&
        get(
            quotient["membership_replay"],
            "replayed", false) &&
        get(
            joint_replay, "checks",
            Dict{String,Any}()) ==
        get(
            quotient["membership_replay"],
            "checks", nothing) &&
        Int(quotient["n_gauge_classes"]) ==
            length(joint_classes) &&
        Int(quotient["n_orbits"]) ==
            length(joint_orbits)
    checks["joint_quotient_replayed"] ||
        return out(false)
    checks["joint_ruleset_current"] =
        get(quotient, "gauge_action_ruleset", "") ==
        GaugeClasses.JOINT_GAUGE_RULESET
    checks["joint_ruleset_current"] ||
        return out(false)
    checks["joint_automorphisms_complete"] =
        f_automorphisms ==
        quotient["automorphisms"]
    checks["joint_automorphisms_complete"] ||
        return out(false)

    assignments_ok = true
    for (class_index, members) in
        enumerate(joint_classes), member in members
        assignments_ok &=
            Int(raw_rows[member][
                "braided_gauge_class"]) ==
            class_index
    end
    for (orbit_index, members) in
        enumerate(joint_orbits), member in members
        assignments_ok &=
            Int(raw_rows[member][
                "braided_equivalence_orbit"]) ==
            orbit_index
    end
    checks["pair_class_assignments_exact"] =
        assignments_ok
    assignments_ok || return out(false)

    terminal = braided["terminal_verifier"]
    checks["terminal_accounting_exact"] =
        Int(terminal["total"]) == length(raw_rows) &&
        Int(terminal["classified"]) ==
            length(raw_rows) &&
        Int(terminal["rejected"]) == 0 &&
        Int(terminal["unresolved"]) == 0
    checks["terminal_accounting_exact"] ||
        return out(false)
    checks["solution_coverage_exact"] =
        get(
            braided["solution_coverage"],
            "certified", false) &&
        Int.(braided["solution_coverage"][
            "parent_f_indices"]) == f_indices &&
        Int.(braided["solution_coverage"][
            "covered_f_indices"]) == f_indices
    checks["solution_coverage_exact"] ||
        return out(false)
    out(all(values(checks)))
end

function main()
    length(ARGS) == 1 ||
        error("usage: braided_result_replay.jl <ring_result.json>")
    result = try
        _main(ARGS[1])
    catch err
        if get(
                ENV, "AUTOTQFT_REPLAY_DEBUG",
                "0") == "1"
            showerror(
                stderr, err,
                catch_backtrace())
            println(stderr)
        end
        Dict{String,Any}(
            "schema" => "braided-result-replay@v1",
            "replayed" => false,
            "checks" => Dict{String,Any}(
                "exception_free" => false),
            "error_type" =>
                string(nameof(typeof(err))))
    end
    output = get(ENV, "OUT", "")
    if isempty(output)
        JSON.print(stdout, result)
        println()
    else
        open(output, "w") do io
            JSON.print(io, result)
        end
    end
    get(result, "replayed", false) ||
        exit(1)
end

if ARGS == ["--export-routing-contract-json"]
    JSON.print(stdout, braided_terminal_routing_contract())
    println()
else
    main()
end
