"""Proposal-only exact artifacts for the common multiplicity D3.4 source.

The artifact binds the complete strict-unit matrix fusion scheme and the
complete product-GL representation data from which every admissible D3.4
quotient presentation must start.  It deliberately does not solve the
scheme, choose a quotient algorithm, decide a negative orbit-membership
claim, or carry product authority.

Every coordinate and every retained sparse polynomial is embedded.  The
based ring is first moved to the ADR 0023 canonical coordinate system, so
source labels and sparse-row order cannot change the artifact.  A fresh Julia
replay rebuilds the complete body.  The adjacent Python implementation
reconstructs the coordinates, contractions, localizations, finite path
spaces, and gauge-action descriptors independently.
"""
module MatrixFusionSchemeArtifacts

include(joinpath(@__DIR__, "MatrixFusionScheme.jl"))
include(joinpath(@__DIR__, "Spine.jl"))
using .MatrixFusionScheme
using .Spine
import Nemo
import SHA
import Singular

export build_matrix_fusion_scheme_artifact,
       replay_matrix_fusion_scheme_artifact,
       write_matrix_fusion_scheme_artifact,
       load_matrix_fusion_scheme_artifact

const Verify = MatrixFusionScheme.Verify
const CanonicalIdentity = Spine.CanonicalIdentity
const IdentityDomainRegistry = Spine.IdentityDomainRegistry

const ARTIFACT_SCHEMA =
    "matrix-fusion-scheme-and-gauge-action@proposal-v1"
const SOURCE_SCHEME_SCHEMA =
    "strict-unit-matrix-fusion-scheme@proposal-v1"
const GAUGE_ACTION_SCHEMA =
    "strict-unit-product-gl-action@proposal-v1"
const POLYNOMIAL_SCHEMA =
    "sparse-rational-polynomial@v1"
const IDENTITY_REFERENCE_SCHEMA =
    "canonical-identity-reference@v1"
const AUTHORITY_SCOPE =
    "proposal_only_common_source_for_d3_4_quotient_presentations"

const SOURCE_RULES = Dict{String,Any}(
    "coordinate_profile" =>
        "complete-strict-unit-matrix-associator-coordinates@v1",
    "pentagon_profile" =>
        "complete-matrix-pentagon-contraction@v1",
    "associator_localization_profile" =>
        "two-sided-explicit-inverse-matrices@v1",
    "rigidity_localization_profile" =>
        "explicit-duality-bubble-inverses@v1",
    "polynomial_profile" =>
        "sparse-rational-monomials-by-coordinate-index@v1",
    "deduplication_profile" =>
        "exact-polynomial-first-occurrence-within-family@v1",
    "based_ring_coordinates" =>
        "unit-duality-layout-lexmin@v1",
    "configured_truncation" => false)

const GAUGE_RULES = Dict{String,Any}(
    "full_group" =>
        "product-over-nonzero-Hom(a_tensor_b,c)-of-GL(Nabc)",
    "strict_unit_subgroup" =>
        "unit-adjacent-factors-fixed-to-identity@v1",
    "strict_unit_bridge" =>
        "equivalence@v2-strict-unit-gauge-bridge@proposal",
    "f_action" =>
        "F_target=U_left*F_source*inverse(U_right)",
    "left_path_action" =>
        "U_ab^e[alpha,alpha_prime]*U_ec^d[beta,beta_prime]",
    "right_path_action" =>
        "U_bc^f[gamma,gamma_prime]*U_af^d[delta,delta_prime]",
    "parent_witness_profile" =>
        "equivalence@v2-matrix-gauge-witness@proposal")

# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: ENO_Ocneanu_rigidity_fixed_fusion_rules@arxiv_math_0203060v11
const THEOREM_BINDINGS = Dict{String,Any}(
    "closed_orbit_stabilizer" => Dict{String,Any}(
        "id" =>
            "Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1",
        "source" => "https://arxiv.org/abs/1305.2229",
        "source_version" => "arXiv:1305.2229v1",
        "locator" => "Section 4.1 (fusion-system stabilizer paragraph)",
        "role" =>
            "the full gauge stabilizer is the point-independent scalar coboundary subgroup on the valid fusion-system locus"),
    "geometric_quotient" => Dict{String,Any}(
        "id" =>
            "Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1",
        "source" => "https://arxiv.org/abs/1509.03275",
        "source_version" => "arXiv:1509.03275v1",
        "locator" => "Theorem 1.5",
        "role" =>
            "Spec(O(X)^G) is the geometric quotient whose set-theoretic fibers are gauge orbits"),
    "finite_orbit_support" => Dict{String,Any}(
        "id" =>
            "ENO_Ocneanu_rigidity_fixed_fusion_rules@arxiv_math_0203060v11",
        "source" => "https://arxiv.org/abs/math/0203060",
        "source_version" => "arXiv:math/0203060v11",
        "locator" => "Theorem 2.28",
        "role" =>
            "fixed fusion rules admit finitely many equivalence classes; this does not itself enumerate the quotient"))

const LIMITATIONS = Any[
    "NO_GENERAL_PRODUCT_GL_QUOTIENT_COMPUTED",
    "NO_STRICT_UNIT_FULL_G_THEOREM_BRIDGE_VERIFIED",
    "NO_MATRIX_F_SYMBOL_SOLVER",
    "NO_NEGATIVE_ORBIT_DECISION",
    "NO_QUOTIENT_POINT_COUNT",
    "NO_BRAIDED_OR_REFINEMENT_EXTENSION",
    "NO_PRODUCT_OR_DATABASE_AUTHORITY",
]

_exact_copy(value) =
    CanonicalIdentity.loads_exact_json(
        CanonicalIdentity.canonical_json(value))

function _identity_reference(identity)
    CanonicalIdentity.validate_identity(identity)
    canonical = _exact_copy(identity)
    Dict{String,Any}(
        "schema" => IDENTITY_REFERENCE_SCHEMA,
        "id" => canonical["id"],
        "canonical_identity" => canonical)
end

function _sha256(value)
    bytes2hex(
        SHA.sha256(
            codeunits(
                CanonicalIdentity.canonical_json(value))))
end

_path(path) =
    Any[path[1], Int(path[2]), Int(path[3])]

function _coordinate_descriptor(descriptor)
    kind, key = descriptor
    if kind == :F
        base, indices = key
        return Dict{String,Any}(
            "kind" => "F",
            "base" => Any[base...],
            "indices" => Int[indices...])
    elseif kind == :inverse
        block, col, row = key
        return Dict{String,Any}(
            "kind" => "associator_inverse",
            "block" => Any[block...],
            "column_path" => _path(col),
            "row_path" => _path(row))
    elseif kind == :bubble_inverse
        return Dict{String,Any}(
            "kind" => "duality_bubble_inverse",
            "label" => String(key))
    elseif kind == :algebraic_anchor
        return Dict{String,Any}(
            "kind" => "zero_coordinate_anchor")
    end
    error("unknown matrix fusion-scheme coordinate descriptor")
end

function _rational_pair(raw_coefficient)
    rational =
        Nemo.QQ(
            Rational{BigInt}(
                Singular.QQ(raw_coefficient)))
    Any[
        BigInt(Nemo.numerator(rational)),
        BigInt(Nemo.denominator(rational))]
end

function _serialize_polynomial(polynomial)
    terms = Any[]
    for (raw_exponents, raw_coefficient) in zip(
            Singular.exponent_vectors(polynomial),
            Singular.coefficients(polynomial))
        monomial = Any[
            Any[index, Int(exponent)]
            for (index, exponent) in
                enumerate(raw_exponents)
            if exponent != 0]
        push!(
            terms,
            Dict{String,Any}(
                "coefficient" =>
                    _rational_pair(raw_coefficient),
                "monomial" => monomial))
    end
    sort!(
        terms;
        by = term ->
            CanonicalIdentity.canonical_json(
                term["monomial"]))
    Dict{String,Any}(
        "schema" => POLYNOMIAL_SCHEMA,
        "terms" => terms)
end

function _pentagon_descriptor(descriptor)
    Dict{String,Any}(
        "labels" => Dict{String,Any}(
            name => String(getproperty(descriptor, Symbol(name)))
            for name in
                ("a", "b", "c", "d", "e", "f", "g", "k", "l")),
        "indices" => Dict{String,Any}(
            name => Int(getproperty(descriptor, Symbol(name)))
            for name in
                ("m1", "m2", "m3", "n1", "r1", "r2")))
end

function _inverse_descriptor(descriptor)
    body = Dict{String,Any}(
        "side" => String(descriptor.side),
        "block" => Any[descriptor.block...])
    if descriptor.side == "F_times_inverse"
        body["row_path"] = _path(descriptor.row)
        body["target_row_path"] =
            _path(descriptor.target_row)
    elseif descriptor.side == "inverse_times_F"
        body["column_path"] =
            _path(descriptor.col)
        body["target_column_path"] =
            _path(descriptor.target_col)
    else
        error("unknown associator-inverse equation side")
    end
    body
end

_rigidity_descriptor(descriptor) =
    Dict{String,Any}(
        "label" => String(descriptor.label),
        "dual" => String(descriptor.dual))

_anchor_descriptor(descriptor) =
    Dict{String,Any}(
        "meaning" => String(descriptor.meaning))

function _equation_family(
        name, generators, descriptors,
        descriptor_builder)
    length(generators) == length(descriptors) ||
        error("$name generator/descriptor cardinality mismatch")
    polynomials =
        _serialize_polynomial.(generators)
    descriptor_rows =
        descriptor_builder.(descriptors)
    Dict{String,Any}(
        "name" => name,
        "count" => length(polynomials),
        "polynomials" => polynomials,
        "descriptors" => descriptor_rows,
        "polynomial_list_sha256" =>
            _sha256(polynomials),
        "descriptor_list_sha256" =>
            _sha256(descriptor_rows))
end

function _block_descriptor(block)
    Dict{String,Any}(
        "block" => Any[block.key...],
        "dimension" => Int(block.dimension),
        "left_paths" =>
            _path.(block.rows),
        "right_paths" =>
            _path.(block.cols))
end

function _gauge_action(labels, unit, Nd, blocks)
    Nv(a, b, c) =
        get(Nd, (a, b, c), 0)
    full_factors = Any[]
    for a in labels, b in labels, c in labels
        Nv(a, b, c) > 0 || continue
        push!(
            full_factors,
            Dict{String,Any}(
                "vertex" => Any[a, b, c],
                "dimension" =>
                    Int(Nv(a, b, c))))
    end
    strict_factors = Any[
        factor for factor in full_factors
        if factor["vertex"][1] != unit &&
           factor["vertex"][2] != unit]
    fixed_factors = Any[
        factor for factor in full_factors
        if factor["vertex"][1] == unit ||
           factor["vertex"][2] == unit]
    Dict{String,Any}(
        "schema" => GAUGE_ACTION_SCHEMA,
        "rules" => _exact_copy(GAUGE_RULES),
        "full_product_gl_factors" =>
            full_factors,
        "strict_unit_variable_factors" =>
            strict_factors,
        "strict_unit_fixed_identity_factors" =>
            fixed_factors,
        "associator_action_blocks" =>
            _block_descriptor.(blocks),
        "theorem_bindings" =>
            _exact_copy(THEOREM_BINDINGS),
        "theorem_hypotheses_verified_by_this_artifact" =>
            false,
        "positive_parent_witness_decider_only" =>
            true,
        "negative_orbit_decision_available" =>
            false)
end

function _canonical_ring_data(labels, unit, Nd)
    Nrows = Any[
        Any[a, b, c, BigInt(value)]
        for ((a, b, c), value) in
            sort!(
                collect(Nd);
                by = pair -> pair[1])
        if value > 0]
    layout =
        Spine._canonical_based_ring_layout(
            String.(labels), String(unit), Nrows)
    payload = layout.payload
    canonical_labels =
        String.(payload["labels"])
    canonical_unit =
        String(payload["unit"])
    canonical_N =
        Dict{NTuple{3,String},BigInt}(
            (
                String(row[1]),
                String(row[2]),
                String(row[3])) =>
                    BigInt(row[4])
            for row in payload["N"])
    based_ring_identity =
        Spine._full_based_ring_identity(
            canonical_labels,
            canonical_unit,
            payload["N"])
    (
        labels = canonical_labels,
        unit = canonical_unit,
        Nd = canonical_N,
        identity = based_ring_identity,
    )
end

function _metadata(scheme)
    metadata = scheme.metadata
    Dict{String,Any}(
        "base_field" => metadata.base_field,
        "convention" => metadata.convention,
        "localization_encoding" =>
            metadata.localization_encoding,
        "configured_truncation" => false,
        "addressability" => metadata.addressability,
        "scientific_variable_count" =>
            metadata.scientific_variable_count,
        "ambient_variable_count" =>
            metadata.ambient_variable_count,
        "f_variable_count" =>
            metadata.f_variable_count,
        "inverse_variable_count" =>
            metadata.inverse_variable_count,
        "bubble_inverse_variable_count" =>
            metadata.bubble_inverse_variable_count,
        "associator_block_count" =>
            metadata.associator_block_count,
        "pentagon_equation_count" =>
            metadata.pentagon_equation_count,
        "inverse_equation_count" =>
            metadata.inverse_equation_count,
        "rigidity_equation_count" =>
            metadata.rigidity_equation_count,
        "algebraic_anchor_equation_count" =>
            metadata.algebraic_anchor_equation_count)
end

function _source_scheme(scheme)
    coordinates =
        _coordinate_descriptor.(
            scheme.coordinate_descriptors)
    families = Any[
        _equation_family(
            "pentagon",
            scheme.pentagon_generators,
            scheme.pentagon_descriptors,
            _pentagon_descriptor),
        _equation_family(
            "associator_inverse",
            scheme.inverse_generators,
            scheme.inverse_descriptors,
            _inverse_descriptor),
        _equation_family(
            "rigidity",
            scheme.rigidity_generators,
            scheme.rigidity_descriptors,
            _rigidity_descriptor),
        _equation_family(
            "algebraic_anchor",
            scheme.anchor_generators,
            scheme.anchor_descriptors,
            _anchor_descriptor)]
    Dict{String,Any}(
        "schema" => SOURCE_SCHEME_SCHEMA,
        "rules" => _exact_copy(SOURCE_RULES),
        "metadata" => _metadata(scheme),
        "coordinates" => coordinates,
        "coordinate_list_sha256" =>
            _sha256(coordinates),
        "associator_blocks" =>
            _block_descriptor.(
                scheme.associator_blocks),
        "equation_families" => families,
        "complete_equation_count" =>
            sum(family["count"] for family in families))
end

"""Build the complete proposal artifact from one proved based ring."""
function build_matrix_fusion_scheme_artifact(
        labels, unit, Nd)
    canonical =
        _canonical_ring_data(
            labels, unit, Nd)
    scheme =
        MatrixFusionScheme.matrix_fusion_scheme(
            canonical.labels,
            canonical.unit,
            canonical.Nd)
    source_scheme =
        _source_scheme(scheme)
    gauge_action =
        _gauge_action(
            canonical.labels,
            canonical.unit,
            canonical.Nd,
            scheme.associator_blocks)
    bound_body = Dict{String,Any}(
        "based_ring" =>
            _identity_reference(
                canonical.identity),
        "source_scheme" => source_scheme,
        "gauge_action" => gauge_action)
    Dict{String,Any}(
        "schema" => ARTIFACT_SCHEMA,
        "activation" => "proposal-only",
        "authority_scope" => AUTHORITY_SCOPE,
        "product_authority" => false,
        "identity_domain_registry_sha256" =>
            Spine.IDENTITY_DOMAIN_REGISTRY_SHA256,
        "based_ring" => bound_body["based_ring"],
        "source_scheme" => source_scheme,
        "gauge_action" => gauge_action,
        "bound_body_sha256" =>
            _sha256(bound_body),
        "certified_claims" => Dict{String,Any}(
            "based_ring_exactly_verified" => true,
            "canonical_based_ring_coordinates" => true,
            "complete_strict_unit_coordinate_set" => true,
            "complete_matrix_pentagon_contraction" => true,
            "all_associator_blocks_two_sided_inverted" => true,
            "all_duality_bubbles_inverted" => true,
            "complete_product_gl_factor_census" => true,
            "complete_associator_action_path_census" => true),
        "limitations" => _exact_copy(LIMITATIONS))
end

function build_matrix_fusion_scheme_artifact(
        spec_path::AbstractString)
    labels, unit, Nd, _, _ =
        Verify.load_spec_v2(spec_path)
    build_matrix_fusion_scheme_artifact(
        labels, unit, Nd)
end

"""Freshly rebuild and canonical-byte compare the proposal artifact."""
function replay_matrix_fusion_scheme_artifact(artifact)
    checks = Dict{String,Any}()
    try
        artifact isa AbstractDict ||
            error("matrix fusion-scheme artifact must be an object")
        checks["proposal_authority_boundary"] =
            get(artifact, "schema", nothing) ==
                ARTIFACT_SCHEMA &&
            get(artifact, "activation", nothing) ==
                "proposal-only" &&
            get(artifact, "authority_scope", nothing) ==
                AUTHORITY_SCOPE &&
            get(artifact, "product_authority", nothing) ===
                false
        checks["registry_binding"] =
            get(
                artifact,
                "identity_domain_registry_sha256",
                nothing) ==
            Spine.IDENTITY_DOMAIN_REGISTRY_SHA256
        all(values(checks)) ||
            return Dict{String,Any}(
                "replayed" => false,
                "checks" => checks,
                "reason" =>
                    "proposal authority or registry binding differs")
        reference = artifact["based_ring"]
        reference isa AbstractDict &&
            get(reference, "schema", nothing) ==
                IDENTITY_REFERENCE_SCHEMA &&
            get(reference, "id", nothing) ==
                reference["canonical_identity"]["id"] ||
            error("invalid based-ring identity reference")
        identity =
            IdentityDomainRegistry.validate_registered_identity(
                Spine.IDENTITY_DOMAIN_REGISTRY,
                Spine.BASED_RING_PROFILE,
                reference["canonical_identity"];
                expected_registry_sha256 =
                    Spine.IDENTITY_DOMAIN_REGISTRY_SHA256)
        payload = identity["payload"]
        Nd = Dict{NTuple{3,String},BigInt}(
            (
                String(row[1]),
                String(row[2]),
                String(row[3])) =>
                    BigInt(row[4])
            for row in payload["N"])
        expected =
            build_matrix_fusion_scheme_artifact(
                String.(payload["labels"]),
                String(payload["unit"]),
                Nd)
        checks["canonical_bundle_bytes"] =
            CanonicalIdentity.canonical_bytes(expected) ==
            CanonicalIdentity.canonical_bytes(artifact)
        Dict{String,Any}(
            "replayed" => all(values(checks)),
            "checks" => checks,
            "reason" =>
                all(values(checks)) ? "" :
                "matrix fusion-scheme artifact differs from fresh exact replay")
    catch exception
        (exception isa InterruptException ||
         exception isa OutOfMemoryError) &&
            rethrow()
        checks["exception_free_exact_replay"] = false
        Dict{String,Any}(
            "replayed" => false,
            "checks" => checks,
            "reason" =>
                "fresh exact matrix fusion-scheme replay rejected the artifact")
    end
end

function write_matrix_fusion_scheme_artifact(
        spec_path::AbstractString,
        output_path::AbstractString)
    artifact =
        build_matrix_fusion_scheme_artifact(
            spec_path)
    replay =
        replay_matrix_fusion_scheme_artifact(
            artifact)
    get(replay, "replayed", false) ||
        error(
            "new matrix fusion-scheme artifact failed its own fresh replay")
    open(output_path, "w") do io
        write(
            io,
            CanonicalIdentity.canonical_json(
                artifact))
        write(io, '\n')
    end
    output_path
end

function load_matrix_fusion_scheme_artifact(
        path::AbstractString)
    raw = read(path, String)
    artifact =
        CanonicalIdentity.loads_exact_json(raw)
    raw ==
        CanonicalIdentity.canonical_json(
            artifact) * "\n" ||
        error(
            "matrix fusion-scheme artifact is not one canonical exact-JSON line")
    replay =
        replay_matrix_fusion_scheme_artifact(
            artifact)
    get(replay, "replayed", false) ||
        error(
            "matrix fusion-scheme artifact failed fresh exact replay")
    artifact
end

end
