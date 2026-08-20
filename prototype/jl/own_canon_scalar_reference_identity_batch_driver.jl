#!/usr/bin/env julia

"""Batch F-SP2 and R-SP2 identities after Python establishes C4/C5.

The request groups exact presentation occurrences by complete N identity.  A
group constructs one canonical based-ring orbit context, while every F parent
still runs ``fusion_orbit_fields`` and every R child still runs
``braided_orbit_fields``.  Caller order and occurrence multiplicity are
retained.  This driver never reruns C4/C5 or performs catalogue comparison.
"""

include(joinpath(@__DIR__, "src", "Spine.jl"))
include(joinpath(@__DIR__, "src", "ScalarOrbitIdentity.jl"))
using .Spine
using .ScalarOrbitIdentity
import JSON

const Verify = Spine.Solve.Verify
const REQUEST_SCHEMA =
    "own-canon-scalar-reference-identity-batch-request@v2-candidate"
const OUTPUT_SCHEMA =
    "own-canon-scalar-reference-identity-batch-kernel@v2-candidate"
const F_KERNEL_SCHEMA =
    "own-canon-scalar-f-reference-identity-kernel@v1-candidate"
const R_KERNEL_SCHEMA =
    "causal-survivor-scalar-identity-kernel@v1-candidate"

function _within_root(root, value)
    value isa String && !isempty(value) ||
        error("identity-batch input path is absent")
    direct = abspath(value)
    relative = relpath(direct, root)
    (relative == ".." || startswith(relative, "../") ||
     startswith(relative, "..\\")) &&
        error("identity-batch input escapes its private root")
    isfile(direct) || error("identity-batch input is absent")
    realpath(direct) == direct ||
        error("identity-batch input traverses a symlink")
    direct
end

function _load_scalar(path)
    loaded, input_error =
        Verify._safe_load(Verify._load_scalar_spec_envelope, path)
    input_error === nothing ||
        error("identity-batch scalar input failed: " * String(input_error[1]))
    loaded.schema == "spec@v3" ||
        error("identity-batch requires scalar spec@v3")
    loaded
end

function _nrows(labels, Nd)
    Any[
        Any[a, b, c, get(Nd, (a, b, c), 0)]
        for a in labels for b in labels for c in labels
        if get(Nd, (a, b, c), 0) > 0
    ]
end

function _f_kernel(loaded, context)
    labels, unit, Nd, F, R = loaded.data
    orbit = ScalarOrbitIdentity.fusion_orbit_fields(
        Spine, labels, unit, Nd, F, R, _nrows(labels, Nd), context)
    output = Dict{String,Any}(
        "schema" => F_KERNEL_SCHEMA,
        "profile_outcome" => "PROVED",
        "gauge_signature_schema" =>
            Spine.SCALAR_GAUGE_SIGNATURE_SCHEMA,
        "upstream_validity_receipt_consumed_by_python" => true,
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

function _r_kernel(loaded, context)
    labels, unit, Nd, F, R = loaded.data
    orbit = ScalarOrbitIdentity.braided_orbit_fields(
        Spine, labels, unit, Nd, F, R, _nrows(labels, Nd), context)
    output = Dict{String,Any}(
        "schema" => R_KERNEL_SCHEMA,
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

function _request(path, root)
    request = JSON.parsefile(path)
    request isa AbstractDict || error("identity-batch request is not an object")
    Set(keys(request)) == Set(["schema", "n_groups"]) ||
        error("identity-batch request fields changed")
    request["schema"] == REQUEST_SCHEMA ||
        error("identity-batch request schema changed")
    groups = request["n_groups"]
    groups isa AbstractVector && !isempty(groups) ||
        error("identity-batch N groups are absent")

    seen = Set{String}()
    item_ids = String[]
    results = Any[]
    f_count = 0
    r_count = 0
    for group in groups
        group isa AbstractDict || error("identity-batch N group is malformed")
        Set(keys(group)) == Set(["n_identity_id", "items"]) ||
            error("identity-batch N-group fields changed")
        n_identity_id = group["n_identity_id"]
        n_identity_id isa String && !isempty(n_identity_id) ||
            error("identity-batch N identity is absent")
        items = group["items"]
        items isa AbstractVector && !isempty(items) ||
            error("identity-batch N group is empty")

        first = items[1]
        first isa AbstractDict || error("identity-batch item is malformed")
        Set(keys(first)) == Set(["item_id", "level", "spec_path"]) ||
            error("identity-batch item fields changed")
        first_loaded = _load_scalar(_within_root(root, first["spec_path"]))
        labels, unit, Nd, _F, _R = first_loaded.data
        context = Spine._canonical_orbit_context(
            labels, unit, _nrows(labels, Nd))

        for item in items
            item isa AbstractDict || error("identity-batch item is malformed")
            Set(keys(item)) == Set(["item_id", "level", "spec_path"]) ||
                error("identity-batch item fields changed")
            item_id = item["item_id"]
            level = item["level"]
            item_id isa String && !isempty(item_id) ||
                error("identity-batch item identity is absent")
            item_id in seen && error("identity-batch item identity is repeated")
            level in ("F", "R") || error("identity-batch level is unsupported")
            push!(seen, item_id)
            loaded = _load_scalar(_within_root(root, item["spec_path"]))
            child_labels, child_unit, child_Nd, _child_F, _child_R = loaded.data
            child_labels == labels && child_unit == unit && child_Nd == Nd ||
                error("identity-batch item changed its exact N domain")
            kernel = if level == "F"
                f_count += 1
                _f_kernel(loaded, context)
            else
                r_count += 1
                _r_kernel(loaded, context)
            end
            push!(item_ids, item_id)
            push!(results, Dict{String,Any}(
                "item_id" => item_id,
                "level" => level,
                "kernel" => kernel))
        end
    end
    Dict{String,Any}(
        "schema" => OUTPUT_SCHEMA,
        "item_ids" => item_ids,
        "item_count" => length(item_ids),
        "result_count" => length(results),
        "results" => results,
        "diagnostics" => Dict{String,Any}(
            "n_domain_count" => length(groups),
            "orbit_context_construction_count" => length(groups),
            "fusion_identity_evaluation_count" => f_count,
            "braided_identity_evaluation_count" => r_count,
            "one_process_for_complete_batch" => true,
            "n_context_reused_within_group" => true,
            "local_category_algebra_recomputed" => false,
            "pairwise_comparison_computed" => false,
            "catalogue_loaded" => false,
        ))
end

function main()
    length(ARGS) == 2 || error(
        "usage: own_canon_scalar_reference_identity_batch_driver.jl " *
        "REQUEST_JSON PRIVATE_ROOT")
    root = realpath(ARGS[2])
    isdir(root) || error("identity-batch private root is absent")
    request_path = _within_root(root, ARGS[1])
    write(stdout, Spine.CanonicalIdentity.canonical_bytes(
        _request(request_path, root)))
end

main()
