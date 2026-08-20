#!/usr/bin/env julia

"""Compute exact SP2 identities for one already verified scalar family.

The caller binds every input presentation to a positive object-verification
receipt before invoking this process.  This driver therefore performs no
pentagon, hexagon, solver, coverage, or family-quotient replay.  It validates
the complete scalar coordinate universes, constructs the based-ring
automorphism context once, computes each F orbit identity once, and reuses
that exact F result for every R child.  The Python caller independently
remints every returned SP2 envelope and compares the resulting identity
partition with the separately proved family quotient.
"""

include(joinpath(@__DIR__, "src", "Spine.jl"))
using .Spine
import JSON

const Verify = Spine.Solve.Verify
const GaugeClasses = Spine.GaugeClasses

const INPUT_SCHEMA =
    "scientific-scalar-family-identity-input@v1-candidate"
const OUTPUT_SCHEMA =
    "scientific-scalar-family-identity-kernel@v1-candidate"
const SCOPE =
    "one_verified_multiplicity_free_scalar_family_identity_only"

# The scalar orbit classifier is the same exact Aut(N) semidirect Gauge
# character-lattice construction used by the single-presentation SP2
# resolvers.  Batching changes only reuse of the common based-ring context and
# of each already computed F parent.
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1

function _strict_manifest(path)
    document = JSON.parsefile(path)
    Set(keys(document)) == Set([
        "schema", "scope", "package_id", "fusion", "braided"]) ||
        error("scalar family identity input fields changed")
    document["schema"] == INPUT_SCHEMA ||
        error("scalar family identity input schema changed")
    document["scope"] == SCOPE ||
        error("scalar family identity input scope changed")
    document["package_id"] isa AbstractString &&
        !isempty(document["package_id"]) ||
        error("scalar family identity package identity is absent")
    document["fusion"] isa AbstractVector ||
        error("scalar family identity F rows are absent")
    document["braided"] isa AbstractVector ||
        error("scalar family identity R rows are absent")
    document
end

function _safe_relative(value, prefix)
    value isa AbstractString ||
        error("scalar family identity input path is not a string")
    occursin(Regex("^" * prefix * "-[0-9]{6}\\.json\$"), value) ||
        error("scalar family identity input path escaped its fixed layout")
    String(value)
end

function _load_scalar(root, relative, prefix)
    path = joinpath(root, _safe_relative(relative, prefix))
    loaded, input_error =
        Verify._safe_load(Verify._load_scalar_spec_envelope, path)
    input_error === nothing ||
        error("scalar family identity input failed: " * String(input_error[1]))
    loaded.schema == "spec@v3" ||
        error("scalar family identity requires spec@v3")
    isempty(loaded.unrecognised) ||
        error("scalar family identity input has unrecognised coordinates")
    labels, unit, Nd, F, R = loaded.data
    all(value <= 1 for value in values(Nd)) ||
        error("scalar family identity refuses genuine fusion multiplicity")
    loaded, labels, unit, Nd, F, R
end

function _nrows(labels, Nd)
    Any[
        Any[a, b, c, get(Nd, (a, b, c), 0)]
        for a in labels for b in labels for c in labels
        if get(Nd, (a, b, c), 0) > 0
    ]
end

function _same_parent(labels, unit, Nd, expected)
    labels == expected.labels && unit == expected.unit && Nd == expected.Nd ||
        error("scalar family identity mixed based-ring coordinate domains")
end

function _validate_row(row, fields, label)
    row isa AbstractDict && Set(keys(row)) == fields ||
        error("scalar family identity $label row fields changed")
    row["presentation_id"] isa AbstractString &&
        !isempty(row["presentation_id"]) ||
        error("scalar family identity $label row lacks a presentation identity")
end

function main()
    length(ARGS) == 2 ||
        error("usage: scientific_scalar_family_identity_driver.jl MANIFEST ROOT")
    manifest = _strict_manifest(ARGS[1])
    root = abspath(ARGS[2])
    isdir(root) || error("scalar family identity root is unavailable")

    fusion_rows = manifest["fusion"]
    isempty(fusion_rows) && !isempty(manifest["braided"]) &&
        error("scalar family identity R rows lack F parents")

    fusion_output = Any[]
    braided_output = Any[]
    fusion_state = Dict{String,Any}()
    parent = nothing
    context = nothing
    fkeys = nothing
    rkeys = nothing

    for (ordinal, row) in enumerate(fusion_rows)
        _validate_row(
            row, Set(["presentation_id", "relative_path"]), "fusion")
        expected_path = "fusion-" * lpad(string(ordinal), 6, '0') * ".json"
        row["relative_path"] == expected_path ||
            error("scalar family identity F row order changed")
        _loaded, labels, unit, Nd, F, R =
            _load_scalar(root, row["relative_path"], "fusion")
        isempty(R) || error("scalar family identity F row contains R data")
        if parent === nothing
            parent = (labels = labels, unit = unit, Nd = Nd)
            fkeys, rkeys = GaugeClasses._scalar_parent_key_universe(
                labels, unit, Nd)
            context = Spine._canonical_orbit_context(
                labels, unit, _nrows(labels, Nd))
        else
            _same_parent(labels, unit, Nd, parent)
        end
        length(F) == length(fkeys) && Set(keys(F)) == Set(fkeys) ||
            error("scalar family identity F coordinate universe is incomplete")
        presentation_id = String(row["presentation_id"])
        haskey(fusion_state, presentation_id) &&
            error("scalar family identity repeats one F presentation")
        signature = Spine._canonical_f_orbit_signature_v2(F, context)
        identity = Spine._full_spine_identity(
            "F", labels, unit, _nrows(labels, Nd);
            f_orbit_signature = signature)
        fusion_state[presentation_id] = (
            table = F, signature = signature, identity = identity)
        push!(fusion_output, Dict{String,Any}(
            "presentation_id" => presentation_id,
            "category_identity" => identity,
            "scalar_f_coordinate_count" => length(fkeys),
        ))
    end

    for (ordinal, row) in enumerate(manifest["braided"])
        _validate_row(
            row,
            Set([
                "presentation_id", "parent_fusion_presentation_id",
                "relative_path",
            ]),
            "braided")
        expected_path = "braided-" * lpad(string(ordinal), 6, '0') * ".json"
        row["relative_path"] == expected_path ||
            error("scalar family identity R row order changed")
        _loaded, labels, unit, Nd, F, R =
            _load_scalar(root, row["relative_path"], "braided")
        parent === nothing &&
            error("scalar family identity R row lacks a based-ring parent")
        _same_parent(labels, unit, Nd, parent)
        length(F) == length(fkeys) && Set(keys(F)) == Set(fkeys) ||
            error("scalar family identity R row has an incomplete F universe")
        length(R) == length(rkeys) && Set(keys(R)) == Set(rkeys) ||
            error("scalar family identity R coordinate universe is incomplete")
        parent_id = String(row["parent_fusion_presentation_id"])
        haskey(fusion_state, parent_id) ||
            error("scalar family identity R row names an absent F parent")
        parent_state = fusion_state[parent_id]
        F == parent_state.table ||
            error("scalar family identity R row changed its exact F parent")
        presentation_id = String(row["presentation_id"])
        any(value["presentation_id"] == presentation_id
            for value in braided_output) &&
            error("scalar family identity repeats one R presentation")
        joint_signature =
            Spine._canonical_joint_fr_orbit_signature_v2(F, R, context)
        identity = Spine._full_spine_identity(
            "R", labels, unit, _nrows(labels, Nd);
            f_orbit_signature = parent_state.signature,
            joint_fr_orbit_signature = joint_signature)
        push!(braided_output, Dict{String,Any}(
            "presentation_id" => presentation_id,
            "parent_fusion_presentation_id" => parent_id,
            "fusion_parent_identity" => parent_state.identity,
            "category_identity" => identity,
            "scalar_f_coordinate_count" => length(fkeys),
            "scalar_r_coordinate_count" => length(rkeys),
            "joint_coordinate_count" => length(fkeys) + length(rkeys),
        ))
    end

    JSON.print(stdout, Dict{String,Any}(
        "schema" => OUTPUT_SCHEMA,
        "scope" => SCOPE,
        "package_id" => manifest["package_id"],
        "outcome" => "PROVED",
        "detail" =>
            "complete scalar SP2 identities computed with one shared based-ring context",
        "based_ring_automorphism_order" =>
            (context === nothing ? 0 : length(context.automorphisms)),
        "fusion" => fusion_output,
        "braided" => braided_output,
        "complete_scalar_coordinate_universes_checked" => true,
        "shared_based_ring_context_used" => true,
        "each_fusion_identity_computed_once" => true,
        "fusion_parent_identity_reused_for_braided_children" => true,
        "object_validity_recomputed" => false,
        "solution_family_exhaustion_recomputed" => false,
        "global_quotient_recomputed" => false,
        "solver_invoked" => false,
        "heuristic_pruning_used" => false,
        "matrix_equivalence_claimed" => false,
        "admission_authority" => false,
        "current_view_authority" => false,
        "writer_authority" => false,
        "product_authority" => false,
    ))
end

main()
