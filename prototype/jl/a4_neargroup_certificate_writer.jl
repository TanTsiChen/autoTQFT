#!/usr/bin/env julia
"""Deterministically emit the proposal Rep(A4)-ring classification certificate.

The nontrivial-cocycle v2 file is an untrusted construction proposal produced
by `mult_control_a4_twisted.py`. This writer first admits both parents through
the exact matrix pentagon checker, converts their QQBar tables to
selector-free multiplicity `spec@v3`, reconstructs the theorem hypotheses and
canonical spherical indicators, and then emits canonical JSON.

This is a writer, not the independent certificate replayer.
"""

length(ARGS) == 2 ||
    error(
        "usage: a4_neargroup_certificate_writer.jl " *
        "TWISTED_V2 OUTPUT")

include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))
using .Solve
using .ScientificExactVerifierProgress: verifier_progress_callback
using Nemo
import JSON
import SHA

const V = Solve.Verify
const Q = Nemo.QQBarField()
const ORDINARY = joinpath(
    @__DIR__, "..", "fixtures",
    "mult_control_a4.spec.json")

canonical_json(value) = Solve.canonical_json(value)
sha256_text(value) =
    bytes2hex(SHA.sha256(codeunits(value)))

function all_permutations(values)
    isempty(values) && return [eltype(values)[]]
    result = Vector{Vector{eltype(values)}}()
    for index in eachindex(values)
        rest = [
            values[j]
            for j in eachindex(values)
            if j != index]
        for tail in all_permutations(rest)
            push!(result, [values[index]; tail])
        end
    end
    result
end

function based_ring_automorphisms(labels, unit, Nd)
    rows = Vector{Vector{String}}()
    for permutation in all_permutations(labels)
        sigma = Dict(
            labels[index] => permutation[index]
            for index in eachindex(labels))
        sigma[unit] == unit || continue
        all(
            get(Nd, (a, b, c), 0) ==
                get(
                    Nd,
                    (sigma[a], sigma[b], sigma[c]),
                    0)
            for a in labels,
                b in labels,
                c in labels) || continue
        push!(rows, [sigma[label] for label in labels])
    end
    sort!(rows; by = row -> join(row, "\0"))
end

function exact_v3_document(
        labels, unit, Nd, FM;
        ring, cat)
    directory = mktempdir()
    path = joinpath(directory, "parent.json")
    Solve.emit_matrix_spec(
        labels, unit, Nd, FM, path;
        rblocks = Dict(),
        ring = ring,
        cat = cat)
    document = JSON.parsefile(path)
    V.verify_fusion_category_v2(
        path;
        progress = verifier_progress_callback(
            "a4_neargroup_certificate_writer",
            "A4_NEARGROUP_WRITER_SELECTOR_FREE_PARENT",
            String(cat)))[1] == :PROVED ||
        error("selector-free matrix parent failed exact verification")
    document
end

function class_record(
        class_id, construction_id,
        cohomology, spec,
        labels, unit, Nd, FM)
    gamma = Dict(label => Q(1) for label in labels)
    pivotal =
        V.verify_pivotal_refinement_v2(
            labels, unit, Nd, FM, gamma)
    pivotal[1] == :PROVED ||
        error("$class_id failed exact pivotal verification")
    pivotal[3]["spherical"] === true ||
        error("$class_id is not spherical under the proposed positive structure")
    perron = V.perron_dims(labels, unit, Nd)
    perron !== nothing ||
        error("$class_id has no reconstructed Frobenius-Perron dimensions")
    all(
        pivotal[3]["quantum_dimensions"][label] ==
            perron[label] &&
        perron[label] > 0
        for label in labels) ||
        error("$class_id did not reconstruct the canonical pseudo-unitary structure")
    indicator =
        pivotal[3]["pivotal_indicators"]["3"]
    indicator in (-1, 1) ||
        error("$class_id has a non-sign pivotal indicator")

    spec_text = canonical_json(spec)
    Dict{String,Any}(
        "class_id" => class_id,
        "construction_id" => construction_id,
        "cohomology" => cohomology,
        "representative_spec" => spec,
        "representative_sha256" =>
            sha256_text(spec_text),
        "canonical_spherical_structure" =>
            Dict{String,Any}(
                "pivotal_scalars" => Dict(
                    label =>
                        V.Exact.serialize_qqbar(
                            gamma[label])
                    for label in labels),
                "quantum_dimensions" => Dict(
                    label =>
                        V.Exact.serialize_qqbar(
                            pivotal[3][
                                "quantum_dimensions"][
                                    label])
                    for label in labels),
                "spherical" => true,
                "pseudo_unitary" => true),
        "separating_invariant" =>
            Dict{String,Any}(
                "kind" =>
                    "canonical_self_dual_pivotal_indicator",
                "object_label" => "3",
                "value" => indicator,
                "derivation" =>
                    "exact_fair_duality_bubble_and_pivotal_operator_reconstruction@proposal-v1"))
end

twisted_path, output_path = ARGS
V.verify_fusion_category_v2(
    ORDINARY;
    progress = verifier_progress_callback(
        "a4_neargroup_certificate_writer",
        "A4_NEARGROUP_WRITER_INPUT_PARENT",
        "ordinary-v2-parent"))[1] == :PROVED ||
    error("ordinary Rep(A4) parent failed exact verification")
V.verify_fusion_category_v2(
    twisted_path;
    progress = verifier_progress_callback(
        "a4_neargroup_certificate_writer",
        "A4_NEARGROUP_WRITER_INPUT_PARENT",
        "twisted-v2-parent"))[1] == :PROVED ||
    error("twisted Rep(A4)-ring parent failed exact verification")

labels, unit, Nd, ordinary_F, _ =
    V.load_spec_v2(ORDINARY)
twisted_labels, twisted_unit, twisted_Nd,
    twisted_F, twisted_R =
    V.load_spec_v2(twisted_path)
twisted_labels == labels ||
    error("the two parents have different label bases")
twisted_unit == unit ||
    error("the two parents have different tensor units")
twisted_Nd == Nd ||
    error("the two parents have different fusion tensors")
isempty(twisted_R) ||
    error("the twisted construction must remain fusion-only")

ordinary_spec = exact_v3_document(
    labels, unit, Nd, ordinary_F;
    ring = "A4_NEARGROUP",
    cat = "trivial_v4_3cocycle_class")
twisted_spec = exact_v3_document(
    labels, unit, Nd, twisted_F;
    ring = "A4_NEARGROUP",
    cat = "nontrivial_v4_3cocycle_class")

trivial_cohomology = Dict{String,Any}(
    "group" => "V4_additive",
    "coefficient_group" => "U1",
    "z3_action" => "(x1,x2)->(x2,x1+x2)",
    "standard_h3_parameters" => [0, 0, 0],
    "invariant_representative_coboundary_negative_pairs" =>
        Any[],
    "restriction_generator" => [1, 0],
    "restriction_value" => 1,
    "class_kind" => "trivial")
nontrivial_cohomology = Dict{String,Any}(
    "group" => "V4_additive",
    "coefficient_group" => "U1",
    "z3_action" => "(x1,x2)->(x2,x1+x2)",
    "standard_h3_parameters" => [1, 1, 1],
    "invariant_representative_coboundary_negative_pairs" =>
        Any[
            Any[Any[0, 1], Any[1, 1]],
            Any[Any[1, 1], Any[1, 0]],
            Any[Any[1, 1], Any[0, 1]]],
    "restriction_generator" => [1, 0],
    "restriction_value" => -1,
    "class_kind" => "nontrivial")

classes = Any[
    class_record(
        "A4_NEARGROUP__trivial_v4_h3",
        "explicit_Rep_A4_intertwiners@v1",
        trivial_cohomology,
        ordinary_spec,
        labels, unit, Nd, ordinary_F),
    class_record(
        "A4_NEARGROUP__nontrivial_v4_h3",
        "explicit_Rep_A4_intertwiners_plus_invariant_v4_3cocycle@v1",
        nontrivial_cohomology,
        twisted_spec,
        labels, unit, Nd, twisted_F)]
sort!(
    classes;
    by = record -> record["class_id"])

fusion_rows = ordinary_spec["N"]
fusion_subject = Dict{String,Any}(
    "labels" => labels,
    "unit" => unit,
    "N" => fusion_rows)
automorphisms =
    based_ring_automorphisms(labels, unit, Nd)
length(automorphisms) == 2 ||
    error("Rep(A4) ring automorphism census is not two")

# scientific-ref: EGO_corollary_7_4_n3@arxiv_math_0304194v2
# scientific-ref: ENO_pseudo_unitary_canonical_pivotal@arxiv_math_0203060v11
# scientific-ref: Bartlett_pivotal_indicator_and_operator_formula@arxiv_1502_02882v2
# scientific-ref: Ng_Schauenburg_pseudo_unitary_FS_invariance@arxiv_math_0503167v2
document = Dict{String,Any}(
    "schema" =>
        "a4-neargroup-classification-certificate@proposal-v1",
    "release_status" =>
        "PROPOSAL_ONLY_RULE_GATE_REQUIRED",
    "certificate_id" =>
        "A4_NEARGROUP__complex_monoidal_classes",
    "claim" => Dict{String,Any}(
        "base_field" =>
            "complex_numbers_characteristic_zero",
        "equivalence_relation" =>
            "complex_linear_monoidal_equivalence_including_based_ring_relabelling",
        "fusion_ring" =>
            "Z3_plus_2_near_group__Rep_A4",
        "monoidal_class_count" => 2,
        "proof_strategy" =>
            "classification_theorem_upper_bound_plus_two_exact_indicator_separated_lifts"),
    "theorems" => Dict{String,Any}(
        "classification" => Dict{String,Any}(
            "id" =>
                "EGO_corollary_7_4_n3@arxiv_math_0304194v2",
            "title" =>
                "Classification of fusion categories of dimension pq",
            "authors" => [
                "Pavel Etingof",
                "Shlomo Gelaki",
                "Viktor Ostrik"],
            "source" =>
                "https://arxiv.org/abs/math/0304194",
            "source_version" =>
                "arXiv:math/0304194v2",
            "locator" => "Corollary 7.4, n=3",
            "role" =>
                "exactly two complex monoidal classes for the mechanically checked Z3-plus-one-dimension-three hypotheses"),
        "canonical_spherical_structure" =>
            Dict{String,Any}(
                "id" =>
                    "ENO_pseudo_unitary_canonical_pivotal@arxiv_math_0203060v11",
                "title" => "On fusion categories",
                "authors" => [
                    "Pavel Etingof",
                    "Dmitri Nikshych",
                    "Viktor Ostrik"],
                "source" =>
                    "https://arxiv.org/abs/math/0203060",
                "source_version" =>
                    "arXiv:math/0203060v11",
                "locator" => "Proposition 8.23",
                "role" =>
                    "unique canonical positive pivotal structure on each verified pseudo-unitary parent"),
        "pivotal_indicator_formula" =>
            Dict{String,Any}(
                "id" =>
                    "Bartlett_pivotal_indicator_and_operator_formula@arxiv_1502_02882v2",
                "title" =>
                    "Fusion categories via string diagrams",
                "authors" => ["Bruce Bartlett"],
                "source" =>
                    "https://arxiv.org/abs/1502.02882",
                "source_version" =>
                    "arXiv:1502.02882v2",
                "locator" =>
                    "pivotal indicators and pivotal-operator formula in Section 4",
                "role" =>
                    "exact reconstruction of the underlying self-dual pivotal indicator from associator data"),
        "indicator_invariance" =>
            Dict{String,Any}(
                "id" =>
                    "Ng_Schauenburg_pseudo_unitary_FS_invariance@arxiv_math_0503167v2",
                "title" =>
                    "Higher Frobenius-Schur Indicators for Pivotal Categories",
                "authors" => [
                    "Siu-Hung Ng",
                    "Peter Schauenburg"],
                "source" =>
                    "https://arxiv.org/abs/math/0503167",
                "source_version" =>
                    "arXiv:math/0503167v2",
                "locator" =>
                    "Section 5: canonical pivotal structures and Frobenius-Schur indicators under monoidal equivalence",
                "role" =>
                    "the opposite canonical self-dual indicators separate the two pseudo-unitary monoidal classes")),
    "fusion_ring" => Dict{String,Any}(
        "labels" => labels,
        "unit" => unit,
        "N" => fusion_rows,
        "fusion_tensor_sha256" =>
            sha256_text(canonical_json(fusion_subject)),
        "theorem_hypotheses" =>
            Dict{String,Any}(
                "invertible_labels" =>
                    ["1", "1p", "1pp"],
                "invertible_group" =>
                    "cyclic_order_3",
                "unique_noninvertible_label" => "3",
                "unique_noninvertible_fp_dimension" =>
                    V.Exact.serialize_qqbar(Q(3)),
                "near_group_multiplicity" => 2),
        "based_ring_automorphisms" =>
            automorphisms),
    "classes" => classes,
    "exactly_once" => Dict{String,Any}(
        "theorem_upper_bound" => 2,
        "verified_distinct_lower_bound" => 2,
        "class_ids" => sort([
            record["class_id"]
            for record in classes]),
        "representative_sha256" => sort([
            record["representative_sha256"]
            for record in classes]),
        "separating_indicator_values" =>
            sort([
                record["separating_invariant"]["value"]
                for record in classes]),
        "based_ring_automorphism_count" =>
            length(automorphisms),
        "combined_quotient_support_complete" =>
            true),
    "limitations" => Dict{String,Any}(
        "ring_specific" => true,
        "general_product_gl_quotient_closed" =>
            false,
        "general_matrix_solver_closed" =>
            false,
        "product_rule_released" => false,
        "statement" =>
            "This certificate closes only the combined gauge-and-relabelling support of the named Rep(A4) near-group ring under the cited classification theorem. It does not provide a general nonabelian gauge quotient or matrix F/R solver."))

open(output_path, "w") do io
    write(io, canonical_json(document))
end
println(
    stderr,
    "a4 near-group certificate writer: two exact " *
    "selector-free parent classes emitted")
