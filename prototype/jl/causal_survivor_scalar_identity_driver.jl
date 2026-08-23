#!/usr/bin/env julia

"""Compute scalar braided SP2 identities from upstream-valid survivors.

The Python caller binds each exact archive-qualified F receipt and its exact
dependent R receipt to complete ``spec@v3`` bytes before this process starts.
The singleton and batch entrypoints below therefore share one mathematical
kernel and compute only one-presentation orbit identities.  Batch mode groups
by complete exact N in Python, rechecks every grouped N here, constructs one
orbit context per group, and still evaluates every occurrence.  Neither mode
reruns pentagon/hexagon certification, enumerates a solution family, compares
a catalogue, admits a category, or writes product state.
"""

include(joinpath(@__DIR__, "src", "Spine.jl"))
include(joinpath(@__DIR__, "src", "ScalarOrbitIdentity.jl"))
using .Spine
using .ScalarOrbitIdentity
import JSON

const Verify = Spine.Solve.Verify
const OUTPUT_SCHEMA =
    "causal-survivor-scalar-identity-kernel@v1-candidate"
const BATCH_REQUEST_SCHEMA =
    "causal-survivor-scalar-identity-batch-request@v1-candidate"
const BATCH_OUTPUT_SCHEMA =
    "causal-survivor-scalar-identity-batch-kernel@v1-candidate"
const PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
const PROGRESS_SCHEMA =
    "scientific-operational-progress-event@v1-candidate"

function _emit_progress(
        phase, unit_kind, unit_id, unit_ordinal, unit_count, state)
    try
        event = Dict{String,Any}(
            "schema" => PROGRESS_SCHEMA,
            "lane" => "sp2_identity_batch",
            "context" => "BATCH_KERNEL",
            "phase" => String(phase),
            "unit_kind" => String(unit_kind),
            "unit_id" => String(unit_id),
            "unit_ordinal" => unit_ordinal,
            "unit_count" => unit_count,
            "state" => String(state),
            "scientific_authority" => false,
            "execution_authority" => false,
            "resume_authority" => false,
            "standalone_authority" => false,
        )
        write(stderr, PROGRESS_PREFIX)
        write(stderr, Spine.CanonicalIdentity.canonical_bytes(event))
        write(stderr, "\n")
        flush(stderr)
    catch
        nothing
    end
end

# The complete multiplicity-free character-lattice invariant and the
# simultaneous F/R gauge action are the mathematical identity route.
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1

function _within_root(root, value)
    value isa String && !isempty(value) ||
        error("causal survivor batch input path is absent")
    direct = abspath(value)
    relative = relpath(direct, root)
    (relative == ".." || startswith(relative, "../") ||
     startswith(relative, "..\\")) &&
        error("causal survivor batch input escapes its private root")
    isfile(direct) || error("causal survivor batch input is absent")
    realpath(direct) == direct ||
        error("causal survivor batch input traverses a symlink")
    direct
end

function _load_scalar(path)
    loaded, input_error =
        Verify._safe_load(Verify._load_scalar_spec_envelope, path)
    input_error === nothing ||
        error(
            "causal survivor identity input failed: " *
            String(input_error[1]))
    loaded.schema == "spec@v3" ||
        error("causal survivor identity requires scalar spec@v3")
    loaded
end

function _nrows(labels, Nd)
    Any[
        Any[a, b, c, get(Nd, (a, b, c), 0)]
        for a in labels for b in labels for c in labels
        if get(Nd, (a, b, c), 0) > 0
    ]
end

function _braided_kernel(loaded, context=nothing)
    labels, unit, Nd, F, R = loaded.data
    Nrows = _nrows(labels, Nd)
    orbit_context = context === nothing ?
        Spine._canonical_orbit_context(labels, unit, Nrows) : context
    orbit = ScalarOrbitIdentity.braided_orbit_fields(
        Spine, labels, unit, Nd, F, R, Nrows, orbit_context)
    output = Dict{String,Any}(
        "schema" => OUTPUT_SCHEMA,
        "profile_outcome" => "PROVED",
        "gauge_signature_schema" =>
            Spine.SCALAR_GAUGE_SIGNATURE_SCHEMA,
        "upstream_validity_receipts_consumed_by_python" => true,
        "local_category_algebra_recomputed" => false,
        "unknown_coordinates_selected" => false,
        "solver_invoked" => false,
        "reference_catalogue_loaded" => false,
        "pairwise_reference_comparison_computed" => false,
        "admission_authority" => false,
        "released_authority" => false,
        "writer_authority" => false,
        "product_authority" => false,
    )
    merge!(output, orbit)
    output
end

function _batch(request_path, root)
    request = JSON.parsefile(request_path)
    request isa AbstractDict ||
        error("causal survivor batch request is not an object")
    Set(keys(request)) == Set(["schema", "occurrence_ids", "n_groups"]) ||
        error("causal survivor batch request fields changed")
    request["schema"] == BATCH_REQUEST_SCHEMA ||
        error("causal survivor batch request schema changed")
    occurrence_ids = request["occurrence_ids"]
    occurrence_ids isa AbstractVector && !isempty(occurrence_ids) ||
        error("causal survivor batch occurrence identities are absent")
    all(value -> value isa String && !isempty(value), occurrence_ids) ||
        error("causal survivor batch occurrence identity is invalid")
    length(Set(occurrence_ids)) == length(occurrence_ids) ||
        error("causal survivor batch occurrence identity is repeated")
    declared = Set(String.(occurrence_ids))

    groups = request["n_groups"]
    groups isa AbstractVector && !isempty(groups) ||
        error("causal survivor batch N groups are absent")
    seen = Set{String}()
    result_by_occurrence = Dict{String,Any}()
    occurrence_ordinal = 0
    group_count = length(groups)
    occurrence_count = length(occurrence_ids)
    for (group_ordinal, group) in enumerate(groups)
        group isa AbstractDict ||
            error("causal survivor batch N group is malformed")
        Set(keys(group)) == Set(["n_identity_id", "items"]) ||
            error("causal survivor batch N-group fields changed")
        n_identity_id = group["n_identity_id"]
        n_identity_id isa String && !isempty(n_identity_id) ||
            error("causal survivor batch N identity is absent")
        items = group["items"]
        items isa AbstractVector && !isempty(items) ||
            error("causal survivor batch N group is empty")
        _emit_progress(
            "N_GROUP", "EXACT_N_GROUP", n_identity_id,
            group_ordinal, group_count, "STARTED")

        first = items[1]
        first isa AbstractDict ||
            error("causal survivor batch item is malformed")
        Set(keys(first)) == Set(["occurrence_id", "spec_path"]) ||
            error("causal survivor batch item fields changed")
        first_loaded = _load_scalar(
            _within_root(root, first["spec_path"]))
        labels, unit, Nd, _F, _R = first_loaded.data
        context = Spine._canonical_orbit_context(
            labels, unit, _nrows(labels, Nd))

        for item in items
            item isa AbstractDict ||
                error("causal survivor batch item is malformed")
            Set(keys(item)) == Set(["occurrence_id", "spec_path"]) ||
                error("causal survivor batch item fields changed")
            occurrence_id = item["occurrence_id"]
            occurrence_id isa String && occurrence_id in declared ||
                error("causal survivor batch item identity is undeclared")
            occurrence_id in seen &&
                error("causal survivor batch item identity is repeated")
            occurrence_ordinal += 1
            _emit_progress(
                "OCCURRENCE", "SP2_OCCURRENCE", occurrence_id,
                occurrence_ordinal, occurrence_count, "STARTED")
            loaded = _load_scalar(
                _within_root(root, item["spec_path"]))
            child_labels, child_unit, child_Nd, _child_F, _child_R =
                loaded.data
            child_labels == labels && child_unit == unit && child_Nd == Nd ||
                error("causal survivor batch item changed its exact N domain")
            push!(seen, occurrence_id)
            result_by_occurrence[occurrence_id] = Dict{String,Any}(
                "occurrence_id" => occurrence_id,
                "kernel" => _braided_kernel(loaded, context))
            _emit_progress(
                "OCCURRENCE", "SP2_OCCURRENCE", occurrence_id,
                occurrence_ordinal, occurrence_count, "RETURNED")
        end
        _emit_progress(
            "N_GROUP", "EXACT_N_GROUP", n_identity_id,
            group_ordinal, group_count, "RETURNED")
    end
    seen == declared ||
        error("causal survivor batch lost an occurrence")
    ordered_ids = String.(occurrence_ids)
    results = Any[result_by_occurrence[value] for value in ordered_ids]
    Dict{String,Any}(
        "schema" => BATCH_OUTPUT_SCHEMA,
        "occurrence_ids" => ordered_ids,
        "occurrence_count" => length(ordered_ids),
        "result_count" => length(results),
        "results" => results,
        "diagnostics" => Dict{String,Any}(
            "n_domain_count" => length(groups),
            "orbit_context_construction_count" => length(groups),
            "braided_identity_evaluation_count" => length(results),
            "one_process_for_complete_batch" => true,
            "n_context_reused_within_group" => true,
            "local_category_algebra_recomputed" => false,
            "pairwise_comparison_computed" => false,
            "catalogue_loaded" => false,
        ))
end

function main()
    if length(ARGS) == 1
        loaded = _load_scalar(only(ARGS))
        write(stdout, Spine.CanonicalIdentity.canonical_bytes(
            _braided_kernel(loaded)))
        return
    end
    if length(ARGS) == 3 && ARGS[1] == "--batch"
        root = abspath(ARGS[3])
        isdir(root) || error("causal survivor batch private root is absent")
        realpath(root) == root ||
            error("causal survivor batch private root traverses a symlink")
        request_path = _within_root(root, ARGS[2])
        write(stdout, Spine.CanonicalIdentity.canonical_bytes(
            _batch(request_path, root)))
        return
    end
    error(
        "usage: causal_survivor_scalar_identity_driver.jl SPEC_V3 | " *
        "--batch REQUEST_JSON PRIVATE_ROOT")
end

main()
