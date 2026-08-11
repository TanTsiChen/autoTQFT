"""Exact positive matrix-gauge witness replay across two label bases.

The candidate is the target presentation and the reference is the source
presentation.  `target_to_source_labels` is therefore a unit-fixing based-ring
isomorphism from candidate labels to reference labels.  This checker validates
that cross-basis proposition separately from witness search, pulls the complete
explicit source F/R tables onto the target object-label basis, and only then
delegates the matrix equations to the landed same-basis exact checker in
`GaugeClasses`.  It is not an implementation-independent checker.

Multiplicity-space indices are not object labels and are not permuted by the
pullback.  The supplied gauge contains one full-rank block on every target
fusion space.  Non-unit blocks describe the arbitrary change between the
pulled source Hom basis and the target Hom basis; unit-adjacent blocks remain
the convention-fixed identities required by the landed same-basis checker.

This module is a proposal-only adapter.  It issues no pairwise negative,
quotient, census, admission, writer, or product claim.

scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
  Only the general fixed-fusion gauge-orbit semantics and the finite
  based-ring relabelling upgrade are used here.  The code below mechanically
  checks the complete proposed relabelling and one exact gauge witness; it
  does not invoke the paper's multiplicity-free monomial classifier or claim
  a computed global quotient.
scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
  The braided branch uses the indexed convention
  `R_target = U_ab R_source U_ba^-1` already implemented by the landed core.
  The source-label pullback and every matrix equality are checked locally;
  no stabilizer, enumeration, quotient, or completeness claim is inherited.
"""
module MatrixGaugeWitnessDualBasis

using ..GaugeClasses

export verify_matrix_parent_gauge_witness_dual_basis,
       DUAL_BASIS_WITNESS_RULESET, MAPPING_DIRECTION

const DUAL_BASIS_WITNESS_RULESET =
    "equivalence@v2-matrix-gauge-witness-dual-basis@proposal-v1"
const MAPPING_DIRECTION =
    "candidate_target_labels_to_reference_source_labels"

function _basis_error(labels, unit, fusion, role)
    labels isa AbstractVector &&
        all(label -> label isa String, labels) &&
        length(Set(labels)) == length(labels) ||
        return "$role matrix-gauge label basis is invalid"
    unit isa String && unit in labels ||
        return "$role matrix-gauge unit is not in its label basis"
    fusion isa AbstractDict ||
        return "$role matrix-gauge fusion tensor is not a dictionary"
    label_set = Set(labels)
    for (key, multiplicity) in fusion
        key isa Tuple && length(key) == 3 &&
            all(label -> label isa String && label in label_set, key) ||
            return "$role matrix-gauge fusion tensor has an invalid key"
        multiplicity isa Integer && !(multiplicity isa Bool) &&
            multiplicity >= 0 ||
            return "$role matrix-gauge fusion tensor has an invalid multiplicity"
    end
    nothing
end

function _mapping_error(
        target_labels, target_unit, target_fusion,
        source_labels, source_unit, source_fusion,
        target_to_source_labels)
    target_to_source_labels isa AbstractDict ||
        return "dual-basis matrix-gauge label map is not a dictionary"
    length(target_labels) == length(source_labels) ||
        return "dual-basis matrix-gauge target and source ranks differ"
    all(key -> key isa String, keys(target_to_source_labels)) &&
        Set(keys(target_to_source_labels)) == Set(target_labels) ||
        return "dual-basis matrix-gauge label map has the wrong target domain"
    source_images = collect(values(target_to_source_labels))
    all(value -> value isa String, source_images) ||
        return "dual-basis matrix-gauge label map has a non-string source image"
    length(Set(source_images)) == length(target_labels) ||
        return "dual-basis matrix-gauge label map has a repeated source image"
    Set(source_images) == Set(source_labels) ||
        return "dual-basis matrix-gauge label map has the wrong source codomain"
    target_to_source_labels[target_unit] == source_unit ||
        return "dual-basis matrix-gauge label map does not preserve the unit"
    all(
        get(target_fusion, (a, b, c), 0) ==
            get(source_fusion, (
                target_to_source_labels[a],
                target_to_source_labels[b],
                target_to_source_labels[c]), 0)
        for a in target_labels
        for b in target_labels
        for c in target_labels) ||
        return "dual-basis matrix-gauge label map does not preserve the complete fusion tensor"
    nothing
end

function _transport_f_table(source_F, source_to_target)
    source_F isa AbstractDict ||
        return (nothing, "dual-basis matrix-gauge source F parent is not a dictionary")
    pulled = Dict{NTuple{6,String},Any}()
    for (key, block) in source_F
        key isa NTuple{6,String} ||
            return (nothing, "dual-basis matrix-gauge source F parent has an invalid key")
        all(label -> haskey(source_to_target, label), key) ||
            return (nothing, "dual-basis matrix-gauge source F key uses an unknown source label")
        target_key = NTuple{6,String}(
            source_to_target[label] for label in key)
        haskey(pulled, target_key) &&
            return (nothing, "dual-basis matrix-gauge F transport is not injective")
        pulled[target_key] = block
    end
    (pulled, nothing)
end

function _transport_r_table(source_R, source_to_target)
    source_R === nothing && return (nothing, nothing)
    source_R isa AbstractDict ||
        return (nothing, "dual-basis matrix-gauge source R parent is not a dictionary")
    pulled = Dict{NTuple{3,String},Any}()
    for (key, block) in source_R
        key isa NTuple{3,String} ||
            return (nothing, "dual-basis matrix-gauge source R parent has an invalid key")
        all(label -> haskey(source_to_target, label), key) ||
            return (nothing, "dual-basis matrix-gauge source R key uses an unknown source label")
        target_key = NTuple{3,String}(
            source_to_target[label] for label in key)
        haskey(pulled, target_key) &&
            return (nothing, "dual-basis matrix-gauge R transport is not injective")
        pulled[target_key] = block
    end
    (pulled, nothing)
end

"""Verify one exact positive orbit witness across separately named label bases.

Both parents are assumed to have passed their bound category-profile
checkers.  This function rechecks every datum needed by the cross-basis
proposition itself: both finite label bases and units, both fusion-tensor
encodings, the complete unit-fixing target-to-source based-ring isomorphism,
the exact source F/R key pullback, and the full target-indexed gauge equation.
The final matrix equations use the landed same-basis core, so this replay is
separate from search but not implementation-independent.
"""
function verify_matrix_parent_gauge_witness_dual_basis(
        target_labels, target_unit, target_fusion,
        source_labels, source_unit, source_fusion,
        source_F, source_R,
        target_F, target_R,
        target_to_source_labels, target_gauge)
    target_error = _basis_error(
        target_labels, target_unit, target_fusion, "target")
    target_error === nothing || return (:INPUT_INVALID, target_error)
    source_error = _basis_error(
        source_labels, source_unit, source_fusion, "source")
    source_error === nothing || return (:INPUT_INVALID, source_error)
    mapping_error = _mapping_error(
        target_labels, target_unit, target_fusion,
        source_labels, source_unit, source_fusion,
        target_to_source_labels)
    mapping_error === nothing || return (:INPUT_INVALID, mapping_error)

    source_to_target = Dict(
        source => target
        for (target, source) in target_to_source_labels)
    pulled_F, f_error = _transport_f_table(
        source_F, source_to_target)
    f_error === nothing || return (:INPUT_INVALID, f_error)
    pulled_R, r_error = _transport_r_table(
        source_R, source_to_target)
    r_error === nothing || return (:INPUT_INVALID, r_error)

    identity_target_map = Dict(label => label for label in target_labels)
    replay = GaugeClasses.verify_matrix_parent_gauge_witness(
        target_labels, target_unit, target_fusion,
        pulled_F, pulled_R,
        target_F, target_R,
        identity_target_map, target_gauge)
    replay[1] == :PROVED || return replay
    core = replay[3]
    (
        :PROVED,
        "exact dual-label-basis matrix parent gauge witness holds",
        Dict{String,Any}(
            "ruleset" => DUAL_BASIS_WITNESS_RULESET,
            "mapping_direction" => MAPPING_DIRECTION,
            "target_to_source_labels" => Dict(
                label => target_to_source_labels[label]
                for label in target_labels),
            "gauge_coordinate_basis" => "candidate_target",
            "same_basis_checker_ruleset" => core["ruleset"],
            "f_blocks_checked" => core["f_blocks_checked"],
            "r_blocks_checked" => core["r_blocks_checked"],
            "claim_scope" => "positive orbit membership only"))
end

end # module
