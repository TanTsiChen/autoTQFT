module ScalarOrbitIdentity

"""Shared exact scalar orbit/SP2 construction after local validity.

The caller owns the local-validity premise.  These functions only check the
complete N-derived scalar coordinate universes and compute the exact
``Aut(N) ⋉ Gauge`` orbit data.  They never run pentagon or hexagon
certification, select unknown coordinates, enumerate a solution family, or
grant admission/product authority.
"""

export fusion_orbit_fields, braided_orbit_fields

function _signature_document(Spine, signature, label)
    document = Spine.CanonicalIdentity.loads_exact_json(signature)
    get(document, "schema", nothing) ==
        Spine.SCALAR_GAUGE_SIGNATURE_SCHEMA ||
        error("$label signature schema changed")
    get(document, "lattice_canonicalization", nothing) ==
        Spine.CanonicalGaugeLattice.CANONICALIZATION ||
        error("$label canonical lattice rule changed")
    document
end

function fusion_orbit_fields(
        Spine, labels, unit, Nd, F, R, Nrows, context;
        include_scope_flags = true)
    isempty(R) || error("scalar F orbit input retained R coordinates")
    all(value <= 1 for value in values(Nd)) ||
        error("scalar F orbit refuses genuine fusion multiplicity")
    fkeys, _rkeys = Spine.GaugeClasses._scalar_parent_key_universe(
        labels, unit, Nd)
    length(F) == length(fkeys) && Set(keys(F)) == Set(fkeys) ||
        error("scalar F orbit input is not coordinate-complete")

    signature = Spine._canonical_f_orbit_signature_v2(F, context)
    _signature_document(Spine, signature, "scalar F orbit")
    subject = Spine._full_spine_identity(
        "F", labels, unit, Nrows; f_orbit_signature = signature)
    fields = Dict{String,Any}(
        "equivalence_ruleset" => "equivalence@v1",
        "canonicalization" =>
            "canonical-based-ring-aut-n-saturated-character-lattice@v1",
        "complete_coordinate_universe" => true,
        "scalar_coordinate_count" => length(fkeys),
        "based_ring_automorphism_order" => length(context.automorphisms),
        "semantic_subject" => subject,
    )
    if include_scope_flags
        merge!(fields, Dict{String,Any}(
            "semantic_orbit_identity_computed" => true,
            "solution_family_exhaustion_computed" => false,
            "solution_set_orbit_partition_computed" => false,
            "global_braiding_enumeration_computed" => false,
        ))
    end
    fields
end

function braided_orbit_fields(
        Spine, labels, unit, Nd, F, R, Nrows, context)
    all(value <= 1 for value in values(Nd)) ||
        error("joint F/R orbit refuses genuine fusion multiplicity")
    fkeys, rkeys = Spine.GaugeClasses._scalar_parent_key_universe(
        labels, unit, Nd)
    length(F) == length(fkeys) && Set(keys(F)) == Set(fkeys) ||
        error("joint F/R orbit input has an incomplete F universe")
    length(R) == length(rkeys) && Set(keys(R)) == Set(rkeys) ||
        error("joint F/R orbit input has an incomplete R universe")

    f_signature = Spine._canonical_f_orbit_signature_v2(F, context)
    joint_signature =
        Spine._canonical_joint_fr_orbit_signature_v2(F, R, context)
    f_document = _signature_document(
        Spine, f_signature, "joint F/R fusion parent")
    joint_document = _signature_document(
        Spine, joint_signature, "joint F/R orbit")
    fusion_parent = Spine._full_spine_identity(
        "F", labels, unit, Nrows; f_orbit_signature = f_signature)
    subject = Spine._full_spine_identity(
        "R", labels, unit, Nrows;
        f_orbit_signature = f_signature,
        joint_fr_orbit_signature = joint_signature)
    nonunit = [label for label in labels if label != unit]
    scalar_gauge_vertices = [
        (a, b, c)
        for a in nonunit for b in nonunit for c in labels
        if get(Nd, (a, b, c), 0) > 0
    ]
    Dict{String,Any}(
        "equivalence_ruleset" => Spine.GaugeClasses.JOINT_GAUGE_RULESET,
        "fusion_parent_equivalence_ruleset" => "equivalence@v1",
        "canonicalization" =>
            "canonical-based-ring-aut-n-saturated-joint-character-lattice@v1",
        "complete_f_coordinate_universe" => true,
        "complete_r_coordinate_universe" => true,
        "complete_joint_coordinate_universe" => true,
        "scalar_f_coordinate_count" => length(fkeys),
        "scalar_r_coordinate_count" => length(rkeys),
        "joint_coordinate_count" => length(fkeys) + length(rkeys),
        "scalar_gauge_vertex_count" => length(scalar_gauge_vertices),
        "f_character_lattice_rank" =>
            length(f_document["saturated_kernel_basis"]),
        "joint_character_lattice_rank" =>
            length(joint_document["saturated_kernel_basis"]),
        "based_ring_automorphism_order" => length(context.automorphisms),
        "fusion_semantic_parent" => fusion_parent,
        "semantic_subject" => subject,
        "semantic_orbit_identity_computed" => true,
        "solution_family_exhaustion_computed" => false,
        "solution_set_orbit_partition_computed" => false,
        "global_braiding_enumeration_computed" => false,
    )
end

end
