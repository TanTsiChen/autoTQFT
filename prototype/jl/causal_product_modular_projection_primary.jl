#!/usr/bin/env julia

"""Source-blind exact modular-data projection for one qualified scalar R spec.

This driver consumes only one canonical ``spec@v3`` file.  It first reruns the
complete closed scalar verifier, then emits the exact pseudo-unitary modular
projection used by the later external-comparison lane.  It reads no external
database, source registry, native profile, or source-derived mapping.
"""

# scientific-ref: EGNO_modular_S_twist_projective_data@tensor_categories_2015_sections_8_13_8_17
# scientific-ref: ENO_pseudo_unitary_canonical_pivotal@arxiv_math_0203060v11

include(joinpath(@__DIR__, "src", "Verify.jl"))
using .Verify
using Nemo
import JSON

length(ARGS) == 1 || error(
    "usage: causal_product_modular_projection_primary.jl SPEC_V3")

function typed_stop(outcome, detail, classification)
    JSON.print(stdout, Dict{String,Any}(
        "schema" =>
            "scientific-causal-product-modular-projection-status@v1-candidate",
        "outcome" => outcome,
        "detail" => detail,
        "classification" => classification,
        "source_input_used" => false,
        "external_mapping_used" => false,
        "source_correctness_authority" => false,
        "external_error_authority" => false,
        "record_disposition_authority" => false,
        "category_admission_authority" => false,
        "release_authority" => false,
        "writer_authority" => false,
        "product_authority" => false,
        "external_union_authority" => false))
    exit(0)
end

prepared = Verify._prepare_closed_scalar_object(ARGS[1])
verification = prepared.verification
verification.fusion[1] == :PROVED || typed_stop(
    "REJECTED_LOWER_REPLAY",
    "qualified product subject failed exact fusion replay",
    String(verification.fusion[1]))
verification.braided !== nothing &&
    verification.braided[1] == :PROVED || typed_stop(
        "REJECTED_LOWER_REPLAY",
        "qualified product subject failed exact braided replay",
        verification.braided === nothing ? "NOT_EXECUTED" :
            String(verification.braided[1]))
verification.classification !== nothing &&
    verification.classification[1] == :MTC_pseudounitary || typed_stop(
        "INAPPLICABLE",
        "qualified product subject is outside the exact pseudo-unitary " *
        "modular projection profile",
        verification.classification === nothing ? "NOT_EXECUTED" :
            String(verification.classification[1]))

loaded = prepared.loaded
loaded === nothing && error("qualified product subject was not loaded")
labels, unit, Nd, _Ftab, Rtab = loaded.data
isempty(loaded.unrecognised) || error(
    "qualified product subject retains unrecognised coordinates")
loaded.multiplicity_free || error(
    "scalar product projection received a matrix-valued subject")

Q = Verify.QQBAR
Z = Verify.QQb(0)
O = Verify.QQb(1)
Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
Nv(a, b, c) = Verify.QQb(get(Nd, (a, b, c), 0))

dual = Dict{String,String}()
for a in labels
    partners = [b for b in labels if get(Nd, (a, b, unit), 0) == 1]
    length(partners) == 1 || error(
        "qualified product subject lacks one exact simple dual for " * a)
    dual[a] = only(partners)
end

d = Verify.perron_dims(labels, unit, Nd)
d === nothing && error(
    "qualified product subject lacks exact positive FP dimensions")
all(isreal(d[a]) && d[a] > 0 for a in labels) || error(
    "qualified product subject has a nonpositive FP dimension")

R(a, b, c) = !Nc(a, b, c) ? Z :
    (a == unit || b == unit) ? O : get(Rtab, (a, b, c), Z)

theta = Dict(
    a => sum(Nv(a, a, c) * d[c] * R(a, a, c) for c in labels) / d[a]
    for a in labels)
all(Verify.is_root_of_unity(theta[a]) for a in labels) || error(
    "qualified product subject has a non-torsion canonical twist")
theta[unit] == O || error("canonical unit twist is not one")
all(theta[a] == theta[dual[a]] for a in labels) || error(
    "canonical twist is not dual symmetric")

D2 = sum(d[a]^2 for a in labels)
D = sqrt(D2)
iszero(D) && error("canonical total dimension is zero")

s_egno(a, b) = sum(
    Nv(a, b, c) * theta[c] / (theta[a] * theta[b]) * d[c]
    for c in labels)
s_aw(a, b) = s_egno(dual[a], b) / D
S = matrix(Q, [s_aw(labels[i], labels[j])
               for i in eachindex(labels), j in eachindex(labels)])
C = matrix(Q, [labels[j] == dual[labels[i]] ? O : Z
               for i in eachindex(labels), j in eachindex(labels)])
T = diagonal_matrix([theta[a] for a in labels])
gauss = sum(d[a]^2 * theta[a] for a in labels) / D

S == transpose(S) || error("projected S is not symmetric")
S * S == C || error("projected S squared is not charge conjugation")
iszero(det(S)) && error("projected S is degenerate")
(S * T)^3 == gauss * (S * S) || error(
    "projected S/T data fail the exact modular relation")
iszero(gauss * conj(gauss) - O) || error(
    "projected Gauss phase is not unit modulus")
Verify.is_root_of_unity(gauss) || error(
    "projected Gauss phase is not a root of unity")
all(S[findfirst(==(unit), labels), j] == d[labels[j]] / D
    for j in eachindex(labels)) || error(
        "projected S first row differs from positive dimensions")

phase = Dict(a => Verify._root_of_unity_phase(theta[a]) for a in labels)
all(0 <= phase[a] < 1 for a in labels) || error(
    "canonical twist phase escaped Q/Z representative interval")
phase[unit] == 0 || error("canonical unit phase is not zero")
gauss_phase = Verify._root_of_unity_phase(gauss)

serialize_map(values) = Dict{String,Any}(
    a => Verify.Exact.serialize_qqbar(values[a]) for a in labels)
serialize_matrix(f) = [
    Dict{String,Any}(
        "row_label" => a,
        "column_label" => b,
        "exact_value" => Verify.Exact.serialize_qqbar(f(a, b)))
    for a in labels for b in labels]
rational_pair(value) = [
    BigInt(numerator(value)), BigInt(denominator(value))]

JSON.print(stdout, Dict{String,Any}(
    "schema" =>
        "scientific-causal-product-modular-projection-kernel@v1-candidate",
    "outcome" => "PROVED",
    "profile" =>
        "pseudo-unitary-modular-data-source-blind-projection@v1",
    "labels" => labels,
    "unit_label" => unit,
    "dual_labels" => dual,
    "quantum_dimensions" => serialize_map(d),
    "global_dimension_squared" => Verify.Exact.serialize_qqbar(D2),
    "total_dimension" => Verify.Exact.serialize_qqbar(D),
    "canonical_twists" => serialize_map(theta),
    "twist_phases_mod_1" => Dict(
        a => rational_pair(phase[a]) for a in labels),
    "unnormalized_s_egno" => serialize_matrix(s_egno),
    "anyonwiki_convention_s" => serialize_matrix(s_aw),
    "gauss_phase" => Verify.Exact.serialize_qqbar(gauss),
    "gauss_phase_mod_1" => rational_pair(gauss_phase),
    "central_charge_mod_8" => rational_pair(8 * gauss_phase),
    "checks" => Dict{String,Any}(
        "closed_fusion_replayed" => true,
        "closed_braided_replayed" => true,
        "pseudo_unitarity_replayed" => true,
        "canonical_positive_spherical_structure_used" => true,
        "finite_order_twists_proved" => true,
        "trivial_muger_center_proved" => true,
        "nondegenerate_s_proved" => true,
        "s_symmetric_proved" => true,
        "s_squared_charge_conjugation_proved" => true,
        "modular_st_relation_proved" => true,
        "gauss_unit_phase_proved" => true,
        "positive_first_row_proved" => true),
    "source_input_used" => false,
    "external_mapping_used" => false,
    "source_correctness_authority" => false,
    "external_error_authority" => false,
    "record_disposition_authority" => false,
    "category_admission_authority" => false,
    "release_authority" => false,
    "writer_authority" => false,
    "product_authority" => false,
    "external_union_authority" => false))
