"""Independent 66-to-70 profile replay for the scalar/A1 release graph.

This additive reader preserves the independently replayed 66-profile
candidate-membership predecessor and then validates the archived independent
C7 source closure, all typed dependency occurrences, and every resolved
membership/C6/logical-presentation join.  For each multiplicity-free F or R
presentation it independently enumerates the complete canonical-label
minimizer fibre, reconstructs the scalar gauge-character matrices, proves that
each archived row-Hermite basis is the complete saturated integer left kernel,
evaluates every invariant monomial with exact QQBar arithmetic, and remints the
complete SP2 envelope.

The layer does not recompute F/R category algebra, cover multiplicity-bearing
equivalence@v2, prove solution-family exhaustion or a global quotient,
establish category uniqueness, release a current canon, or grant scientific,
equivalence, admission, release, writer, or product authority.
"""
module ScalarA1ReleaseIndependentLayer70Replay

import Nemo
import SHA
import TOML

include(joinpath(@__DIR__, "ScalarA1ReleaseIndependentLayer66Replay.jl"))
include(joinpath(@__DIR__, "Exact.jl"))
using .ScalarA1ReleaseIndependentLayer66Replay
using .Exact

const L66 = ScalarA1ReleaseIndependentLayer66Replay
const L62 = L66.L62
const L58 = L66.L58
const L49 = L66.L49
const L37 = L66.L37
const IR = L66.IR
const CI = L66.CI

export Layer70ReplayRejected, Layer70ReplayResult,
       validate_layer70_registry, replay_terminal_layer70,
       layer70_receipt, validate_layer70_receipt,
       LAYER70_PROFILE_REGISTRY_ID, TERMINAL_PROFILE_REGISTRY_ID,
       TERMINAL_MANIFEST_ID

const TERMINAL_MANIFEST_ID = L66.TERMINAL_MANIFEST_ID
const TERMINAL_PROFILE_REGISTRY_ID = L66.TERMINAL_PROFILE_REGISTRY_ID
const TERMINAL_ROOT_ID = L66.TERMINAL_ROOT_ID
const LAYER66_PROFILE_REGISTRY_ID = L66.LAYER66_PROFILE_REGISTRY_ID
const LAYER70_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "61b3670874111b19da1d10a94cf1a6e9bc93a0869737c9cf31738721e2c8990e"

const IMPLEMENTATION_SCHEMA =
    "scientific-cr1-independent-c7-implementation@v1-candidate"
const RUNTIME_SCHEMA = "atlas-cr1-independent-c7-runtime@v1-candidate"
const REPLAY_SCHEMA = "scientific-cr1-independent-c7-replay@v1-candidate"
const MANIFEST_SCHEMA = "scientific-cr1-independent-c7-manifest@v1-candidate"
const MATH_SCHEMA = "scientific-cr1-independent-c7-math@v1-candidate"
const EVALUATOR_INPUT_SCHEMA =
    "scientific-cr1-independent-c7-invariant-input@v1-candidate"
const EVALUATOR_OUTPUT_SCHEMA =
    "scientific-cr1-independent-c7-invariant-output@v1-candidate"
const GAUGE_SIGNATURE_SCHEMA = "scalar-gauge-orbit-signature@v2"
const LATTICE_CANONICALIZATION = "autotqft-saturated-row-hnf@v1"

const _NEW_SCHEMAS = Set((
    IMPLEMENTATION_SCHEMA, RUNTIME_SCHEMA, REPLAY_SCHEMA, MANIFEST_SCHEMA,
))
const _LAYER70_SCHEMAS = union(copy(L66._LAYER66_SCHEMAS), _NEW_SCHEMAS)

const RECEIPT_SCHEMA =
    "scalar-a1-release-independent-layer70-replay@v1-candidate"
const _RECEIPT_TAG =
    "autotqft-scalar-a1-release-independent-layer70-replay@v1"
const _RECEIPT_PREFIX =
    "scalar-a1-release-independent-layer70-replay-sha256-"

const _IMPLEMENTATION_PREFIX = "cr1-independent-c7-implementation-sha256-"
const _IMPLEMENTATION_TAG = "autotqft-cr1-independent-c7-implementation@v1"
const _COMPONENT_PREFIX = "cr1-independent-c7-component-sha256-"
const _COMPONENT_TAG = "autotqft-cr1-independent-c7-component@v1"
const _RUNTIME_PREFIX = "atlas-independent-c7-runtime-sha256-"
const _RUNTIME_TAG = "autotqft-atlas-independent-c7-runtime@v1"
const _REPLAY_PREFIX = "cr1-independent-c7-replay-sha256-"
const _REPLAY_TAG = "autotqft-cr1-independent-c7-replay@v1"
const _MANIFEST_PREFIX = "cr1-independent-c7-manifest-sha256-"
const _MANIFEST_TAG = "autotqft-cr1-independent-c7-manifest@v1"

const _IMPLEMENTATION_AUTHORITY =
    "complete_independent_c7_math_candidate_no_release_no_writer"
const _RUNTIME_AUTHORITY =
    "source_bound_independent_c7_runtime_no_verdict_no_release"
const _REPLAY_AUTHORITY =
    "independent_complete_sp2_agreement_candidate_not_released"
const _MANIFEST_AUTHORITY =
    "closed_independent_c7_membership_chain_candidate_not_released"

const _NO_AUTHORITY_FIELDS = L66._NO_AUTHORITY_FIELDS
const _SOURCE_PROFILES = L66._SOURCE_PROFILES
const _SOURCE_MEDIA = L37._SOURCE_MEDIA
const _LOGICAL_SCHEMAS = Dict(
    "F" => L49.F_LOGICAL_SCHEMA,
    "R" => L49.R_LOGICAL_SCHEMA,
)
const _EQUIVALENCE_RULESETS = Dict(
    "F" => "equivalence@v1",
    "R" => "equivalence@v1-joint-fr-gauge@2",
)

# The independently archived C7 source universe is fixed, explicit, and
# content-addressed.  Shared exact-value, identity, and logical-presentation
# substrates are allowed; importing either primary C7 orbit implementation is
# not.  scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
const _MATH_COMPONENT_FILES = (
    "prototype/atlas_f_primary_artifact.py",
    "prototype/atlas_fr_independent_c7.py",
    "prototype/atlas_n_based_ring_independent.py",
    "prototype/atlas_n_primary_artifact.py",
    "prototype/atlas_profile_registry.py",
    "prototype/atlas_profile_registry_proposal.json",
    "prototype/atlas_r_primary_artifact.py",
    "prototype/atlas_subject_artifact_registry.py",
    "prototype/atlas_subject_artifact_registry_proposal.json",
    "prototype/atlas_subject_artifact_registry_v2.py",
    "prototype/atlas_subject_artifact_registry_v2_candidate.json",
    "prototype/atlas_subject_artifact_registry_v3.py",
    "prototype/atlas_subject_artifact_registry_v3_candidate.json",
    "prototype/atlas_subject_artifact_registry_v4.py",
    "prototype/atlas_subject_artifact_registry_v4_candidate.json",
    "prototype/atlas_subject_artifact_registry_v5.py",
    "prototype/atlas_subject_artifact_registry_v5_candidate.json",
    "prototype/canonical_gauge_lattice.py",
    "prototype/canonical_identity.py",
    "prototype/db_schema.py",
    "prototype/discovery_claims.py",
    "prototype/exact_runtime_attestation.py",
    "prototype/exact_runtime_attestation_v3.py",
    "prototype/identity_domain_registry.py",
    "prototype/identity_domain_registry_artifact_v2.py",
    "prototype/identity_domain_registry_artifact_v2_candidate.json",
    "prototype/identity_domain_registry_artifact_v3.py",
    "prototype/identity_domain_registry_artifact_v3_candidate.json",
    "prototype/identity_domain_registry_artifact_v4.py",
    "prototype/identity_domain_registry_artifact_v4_candidate.json",
    "prototype/identity_domain_registry_proposal.json",
    "prototype/identity_domain_registry_successor.py",
    "prototype/identity_domain_registry_successor_proposal.json",
    "prototype/jl/Manifest.toml",
    "prototype/jl/Project.toml",
    "prototype/jl/atlas_f_primary_artifact_driver.jl",
    "prototype/jl/atlas_r_primary_artifact_driver.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/scientific_cr1_independent_c7_invariant_driver.jl",
    "prototype/jl/scientific_exact_verifier_progress.jl",
    "prototype/jl/src/AtlasFIndependent.jl",
    "prototype/jl/src/AtlasRIndependent.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/kb_identity_v2.py",
    "prototype/schemas/atlas_f_coordinate_blob_v1_candidate.schema.json",
    "prototype/schemas/atlas_n_coordinate_blob_v1_candidate.schema.json",
    "prototype/schemas/atlas_profile_registry_v1_proposal.schema.json",
    "prototype/schemas/atlas_r_coordinate_blob_v1_candidate.schema.json",
    "prototype/schemas/atlas_subject_artifact_registry_v1_proposal.schema.json",
    "prototype/schemas/atlas_subject_artifact_registry_v2_candidate.schema.json",
    "prototype/schemas/atlas_subject_artifact_registry_v3_candidate.schema.json",
    "prototype/schemas/atlas_subject_artifact_registry_v4_candidate.schema.json",
    "prototype/schemas/atlas_subject_artifact_registry_v5_candidate.schema.json",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/schemas/exact_runtime_attestation_v3.schema.json",
    "prototype/schemas/identity_domain_registry_artifact_v2_candidate.schema.json",
    "prototype/schemas/identity_domain_registry_artifact_v3_candidate.schema.json",
    "prototype/schemas/identity_domain_registry_artifact_v4_candidate.schema.json",
    "prototype/schemas/identity_domain_registry_successor_v1_proposal.schema.json",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/spine_origin.py",
    "prototype/theory_candidate.py",
    "prototype/verify_based_ring.py",
    "requirements.txt",
)
const _PROHIBITED_MATH_IMPORTS = (
    "include(joinpath(@__DIR__, \"src\", \"Spine.jl\"))",
    "include(joinpath(@__DIR__, \"src\", \"GaugeClasses.jl\"))",
    "include(joinpath(@__DIR__, \"src\", \"CanonicalGaugeLattice.jl\"))",
    "atlas_fr_receipt_backed_subject_driver.jl",
)

struct Layer70ReplayRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::Layer70ReplayRejected) = print(io, error.message)

struct Layer70ReplayResult
    manifest_id::String
    terminal_profile_registry_id::String
    layer_profile_count::Int
    excluded_terminal_profile_count::Int
    physical_artifact_count::Int
    physical_occurrence_count::Int
    layer_artifact_count::Int
    layer_occurrence_count::Int
    layer_profiles::Vector{String}
    excluded_terminal_profiles::Vector{String}
    layer_artifact_ids::Vector{String}
    layer_occurrences::Vector{IR.DependencyOccurrence}
    archived_c7_source_closure_validated::Bool
    recorded_runtime_attestations_validated::Bool
    multiplicity_free_scope_enforced::Bool
    complete_minimizer_fibres_recomputed::Bool
    character_matrices_recomputed::Bool
    saturated_left_kernel_completeness_proven::Bool
    exact_invariant_vectors_recomputed::Bool
    complete_sp2_envelopes_reminted::Bool
    independent_c7_assurance_established::Bool
    category_algebra_recomputed::Bool
    category_uniqueness_established::Bool
    complete_terminal_profile_replay::Bool
    independent_full_release_closure::Bool
    scientific_authority::Bool
    release_authority::Bool
end

_reject(message) = throw(Layer70ReplayRejected(String(message)))
_sha256(raw::AbstractVector{UInt8}) = bytes2hex(SHA.sha256(raw))
_copy_exact(value) = IR.parse_exact_json_bytes(IR.canonical_stream_bytes(value))

function _require_dict(value, label)
    value isa AbstractDict || _reject(label * " is not an exact-JSON object")
    all(key -> key isa AbstractString, keys(value)) ||
        _reject(label * " has a non-string key")
    value
end

function _require_keys(value, expected, label)
    object = _require_dict(value, label)
    Set(String.(keys(object))) == Set(String.(collect(expected))) ||
        _reject(label * " has the wrong exact field set")
    object
end

function _require_false_fields(body, fields, label)
    for field in fields
        get(body, field, nothing) === false ||
            _reject(label * " crossed " * String(field))
    end
    nothing
end

function _document_id(prefix, tag, body)
    String(prefix) * _sha256(IR.canonical_stream_bytes(Any[String(tag), body]))
end

function _artifact_reference(artifact_id, artifact_schema, raw;
                             media_type="application/json")
    L66._artifact_reference(
        artifact_id, artifact_schema, raw; media_type=media_type)
end

function _require_reference(reference, expected, label;
                            media_type="application/json")
    L66._require_reference(
        reference, expected, label; media_type=media_type)
end

function _reference_for_document(document, id_field, schema)
    raw = IR.canonical_stream_bytes(document)
    _artifact_reference(document[id_field], schema, raw)
end

function _occurrence(artifact_id, role, occurrence, reference)
    IR.DependencyOccurrence(
        String(artifact_id), String(occurrence), String(role),
        String(reference["artifact_id"]))
end

function _descriptor(schema, identity_profile, rules)
    L49._descriptor(
        schema, identity_profile, rules,
        "fixed-independent-c7-occurrences@v1")
end

function _new_descriptors()
    Dict{String,Any}(
        IMPLEMENTATION_SCHEMA => _descriptor(
            IMPLEMENTATION_SCHEMA,
            "independent-c7-implementation-content-address@v1", (
                ("independent_c7_component", _SOURCE_PROFILES),
            )),
        MANIFEST_SCHEMA => _descriptor(
            MANIFEST_SCHEMA,
            "independent-c7-manifest-content-address@v1", (
                ("category_membership_manifest",
                 (L66.MEMBERSHIP_MANIFEST_SCHEMA,)),
                ("independent_c7_implementation", (IMPLEMENTATION_SCHEMA,)),
                ("independent_c7_replay", (REPLAY_SCHEMA,)),
                ("independent_c7_runtime", (RUNTIME_SCHEMA,)),
            )),
        REPLAY_SCHEMA => _descriptor(
            REPLAY_SCHEMA,
            "independent-c7-replay-content-address@v1", (
                ("c6_assurance", (L49.ASSURANCE_SCHEMA,)),
                ("candidate_admission_receipt",
                 (L62.ADMISSION_RECEIPT_SCHEMA,)),
                ("candidate_category_membership",
                 (L66.MEMBERSHIP_RECEIPT_SCHEMA,)),
                ("fusion_independent_c7_replay", (REPLAY_SCHEMA,)),
                ("independent_c7_implementation", (IMPLEMENTATION_SCHEMA,)),
                ("independent_c7_runtime", (RUNTIME_SCHEMA,)),
                ("logical_presentation", Tuple(values(_LOGICAL_SCHEMAS))),
            )),
        RUNTIME_SCHEMA => _descriptor(
            RUNTIME_SCHEMA,
            "independent-c7-runtime-content-address@v1", (
                ("base_category_membership_runtime", (L66.RUNTIME_SCHEMA,)),
                ("effective_component_registry", ("json-document-source@v1",)),
                ("independent_c7_runtime_component", _SOURCE_PROFILES),
            )),
    )
end

function _layer66_projection(registry)
    projected = _copy_exact(registry)
    projected["body"]["profiles"] = [
        row for row in projected["body"]["profiles"]
        if row["artifact_schema"] in L66._LAYER66_SCHEMAS]
    projected["registry_id"] = LAYER66_PROFILE_REGISTRY_ID
    L66.validate_layer66_registry(projected)
end

function validate_layer70_registry(registry;
                                   allow_terminal_superset::Bool=true)
    try
        IR.validate_profile_registry(registry)
    catch error
        _reject("profile registry failed generic exact validation: " *
                sprint(showerror, error))
    end
    registry_id = String(registry["registry_id"])
    if registry_id == LAYER70_PROFILE_REGISTRY_ID
        nothing
    elseif allow_terminal_superset && registry_id == TERMINAL_PROFILE_REGISTRY_ID
        nothing
    else
        _reject("layer-70 replay received an unbound registry")
    end
    _layer66_projection(registry)
    descriptors = IR._descriptor_map(registry)
    expected = _new_descriptors()
    for schema in sort(collect(_NEW_SCHEMAS))
        get(descriptors, schema, nothing) == expected[schema] ||
            _reject("independent C7 descriptor changed for " * schema)
    end
    if registry_id == LAYER70_PROFILE_REGISTRY_ID
        Set(keys(descriptors)) == _LAYER70_SCHEMAS ||
            _reject("native layer-70 registry has an extra profile")
    end
    registry
end

function _content_body(document, schema, id_field, prefix, tag, fields,
                       authority)
    object = _require_keys(
        document,
        ("schema", "canonicalizer", "digest_algorithm", id_field, "body"),
        schema)
    object["schema"] == schema &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" ||
        _reject(schema * " header changed")
    body = _require_keys(object["body"], fields, schema * " body")
    body["authority"] == authority ||
        _reject(schema * " crossed its fixed authority")
    object[id_field] == _document_id(prefix, tag, body) ||
        _reject(schema * " ID does not bind its complete body")
    body
end

function _component_profile(relative)
    name = String(relative)
    if endswith(name, ".jl")
        return "julia-source@v1", "text/plain"
    elseif endswith(name, ".py")
        return "python-source@v1", "text/plain"
    elseif endswith(name, ".json") &&
            (occursin("/schemas/", name) || endswith(name, ".schema.json"))
        return "json-schema-source@v1", "application/json"
    elseif endswith(name, ".json")
        return "json-document-source@v1", "application/json"
    else
        return "implementation-source@v1", "text/plain"
    end
end

function _component_reference(relative, raw)
    schema, media_type = _component_profile(relative)
    artifact_id = _COMPONENT_PREFIX * _sha256(IR.canonical_stream_bytes(Any[
        _COMPONENT_TAG, String(relative), _sha256(raw)]))
    _artifact_reference(artifact_id, schema, raw; media_type=media_type)
end

const _IMPLEMENTATION_FIELDS = (
    "authority", "implementation_profile", "components",
    "primary_c7_orbit_implementation_imported",
    "shared_exact_value_identity_and_logical_schema_substrate_only",
    "canonical_n_recomputed", "complete_minimizer_fibre_recomputed",
    "complete_f_character_matrix_recomputed",
    "complete_joint_fr_character_matrix_recomputed",
    "saturated_lattice_recomputed_with_distinct_backend",
    "complete_invariant_vector_recomputed", "complete_sp2_envelope_reminted",
    "category_algebra_recomputed", "unknown_coordinates_selected",
    "solver_invoked", "solution_family_exhaustion_authority",
    "global_quotient_authority", "c8_authority", "admission_authority",
    "released_authority", "writer_authority", "product_authority",
)

function _validate_implementation(document)
    body = _content_body(
        document, IMPLEMENTATION_SCHEMA, "implementation_id",
        _IMPLEMENTATION_PREFIX, _IMPLEMENTATION_TAG,
        _IMPLEMENTATION_FIELDS, _IMPLEMENTATION_AUTHORITY)
    body["implementation_profile"] ==
        "complete-minimizer-fibre-sympy-lattice-isolated-exact-monomials@v1" ||
        _reject("independent C7 implementation profile changed")
    for field in (
            "shared_exact_value_identity_and_logical_schema_substrate_only",
            "canonical_n_recomputed", "complete_minimizer_fibre_recomputed",
            "complete_f_character_matrix_recomputed",
            "complete_joint_fr_character_matrix_recomputed",
            "saturated_lattice_recomputed_with_distinct_backend",
            "complete_invariant_vector_recomputed",
            "complete_sp2_envelope_reminted")
        body[field] === true ||
            _reject("independent C7 implementation omitted " * field)
    end
    _require_false_fields(body, (
        "primary_c7_orbit_implementation_imported",
        "category_algebra_recomputed", "unknown_coordinates_selected",
        "solver_invoked", "solution_family_exhaustion_authority",
        "global_quotient_authority", "c8_authority", "admission_authority",
        "released_authority", "writer_authority", "product_authority",
    ), "independent C7 implementation")
    rows = body["components"]
    rows isa AbstractVector ||
        _reject("independent C7 implementation components are not an array")
    names = String[]
    for row in rows
        item = _require_keys(
            row, ("logical_name", "artifact"),
            "independent C7 implementation component")
        item["logical_name"] isa AbstractString ||
            _reject("independent C7 component name is invalid")
        name = String(item["logical_name"])
        push!(names, name)
        schema, media_type = _component_profile(name)
        reference = _require_reference(
            item["artifact"], schema,
            "independent C7 implementation component";
            media_type=media_type)
        expected_id = _COMPONENT_PREFIX * _sha256(
            IR.canonical_stream_bytes(Any[
                _COMPONENT_TAG, name, reference["sha256"]]))
        reference["artifact_id"] == expected_id ||
            _reject("independent C7 component identity changed")
    end
    names == sort(collect(_MATH_COMPONENT_FILES)) &&
        length(names) == length(_MATH_COMPONENT_FILES) ||
        _reject("independent C7 implementation component universe changed")
    document
end

const _RUNTIME_FIELDS = (
    "activation", "authority", "base_category_membership_runtime",
    "effective_component_registry", "profile_registry",
    "profile_component_binding", "components", "execution_runtime_schema",
    "exact_source_bytes_required", "caller_selected_callbacks",
    "primary_c7_orbit_implementation_selected",
    "independent_c7_implementation_selected", "category_algebra_recomputed",
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority",
    "current_view_authority", "released_authority", "writer_authority",
    "product_authority",
)

function _validate_profile_component(identity)
    try
        CI.validate_identity(
            identity;
            expected_domain=
                "autotqft.validator-component@atlas-effective-candidate-v22",
            expected_namespace="VC")
    catch error
        _reject("independent C7 component identity is invalid: " *
                sprint(showerror, error))
    end
    payload = _require_keys(identity["payload"], (
        "schema", "effective_registry", "source_registry", "role", "scope",
        "implementation_id", "component", "released_authority",
        "product_authority"), "independent C7 component binding")
    role = "atlas_profile_registry_validator"
    scope = "closed_artifact_scalar_a1_independent_c7_category_identity"
    payload["schema"] == "atlas-effective-validator-component-body@v3" &&
        payload["role"] == role && payload["scope"] == scope &&
        payload["released_authority"] === false &&
        payload["product_authority"] === false ||
        _reject("independent C7 component changed scope or authority")
    implementation = payload["implementation_id"]
    implementation isa AbstractString &&
        occursin(r"\A[0-9a-f]{64}\z", String(implementation)) ||
        _reject("independent C7 component implementation ID is invalid")
    component = _require_dict(
        payload["component"], "independent C7 component implementation")
    get(component, "role", nothing) == role &&
        get(component, "unsupported_scope_semantics", nothing) ==
            "fail_closed" &&
        scope in get(component, "supported_scopes", Any[]) ||
        _reject("independent C7 implementation changed supported scope")
    identity
end

function _validate_runtime(document)
    body = _content_body(
        document, RUNTIME_SCHEMA, "runtime_id", _RUNTIME_PREFIX,
        _RUNTIME_TAG, _RUNTIME_FIELDS, _RUNTIME_AUTHORITY)
    body["activation"] == "release-candidate" &&
        body["profile_registry"] == Dict{String,Any}(
            "schema" => IR.PROFILE_REGISTRY_SCHEMA,
            "registry_id" => LAYER70_PROFILE_REGISTRY_ID) &&
        body["execution_runtime_schema"] ==
            "exact-runtime-attestation@v3" &&
        body["exact_source_bytes_required"] === true &&
        body["caller_selected_callbacks"] === false &&
        body["primary_c7_orbit_implementation_selected"] === false &&
        body["independent_c7_implementation_selected"] === true &&
        body["category_algebra_recomputed"] === false ||
        _reject("independent C7 Runtime crossed its fixed boundary")
    _require_false_fields(body, _NO_AUTHORITY_FIELDS,
                          "independent C7 Runtime")
    _require_reference(
        body["base_category_membership_runtime"], L66.RUNTIME_SCHEMA,
        "independent C7 base membership Runtime")
    _require_reference(
        body["effective_component_registry"], "json-document-source@v1",
        "independent C7 effective component registry")
    _validate_profile_component(body["profile_component_binding"])
    rows = body["components"]
    rows isa AbstractVector ||
        _reject("independent C7 Runtime components are not an array")
    names = String[]
    for row in rows
        item = _require_keys(
            row, ("logical_name", "artifact"),
            "independent C7 Runtime component")
        item["logical_name"] isa AbstractString ||
            _reject("independent C7 Runtime component name is invalid")
        push!(names, String(item["logical_name"]))
        reference = item["artifact"]
        schema = String(get(reference, "artifact_schema", ""))
        schema in _SOURCE_PROFILES ||
            _reject("independent C7 Runtime component profile changed")
        _require_reference(
            reference, schema, "independent C7 Runtime component";
            media_type=_SOURCE_MEDIA[schema])
    end
    names == sort(unique(names)) ||
        _reject("independent C7 Runtime source list is not canonical")
    length(names) == 303 ||
        _reject("independent C7 Runtime source universe changed")
    document
end

const _MATH_FIELDS = (
    "level", "scope", "algorithm", "equivalence_ruleset",
    "logical_presentation", "primary_semantic_subject",
    "independent_semantic_subject", "independent_fusion_parent",
    "canonical_based_ring_payload", "canonical_to_source_minimizers",
    "complete_minimizer_fibre", "based_ring_automorphism_order",
    "scalar_f_coordinate_count", "scalar_r_coordinate_count",
    "scalar_gauge_vertex_count", "f_character_matrix_sha256",
    "joint_character_matrix_sha256", "invariant_evaluation_input",
    "invariant_evaluation_output", "exact_runtime_attestation",
    "all_f_signature_candidates", "all_joint_fr_signature_candidates",
    "canonical_f_orbit_signature", "canonical_joint_fr_orbit_signature",
    "complete_sp2_envelope_agreement", "category_algebra_recomputed",
    "unknown_coordinates_selected", "solver_invoked",
    "solution_family_exhaustion_computed",
    "solution_set_orbit_partition_computed",
    "global_braiding_enumeration_computed", "c8_computed",
    "admission_authority", "current_view_authority",
    "released_authority", "writer_authority", "product_authority",
)

function _validate_math_shape(math, level, logical, primary_identity)
    object = _require_keys(math, ("schema", "body"), "independent C7 math")
    object["schema"] == MATH_SCHEMA ||
        _reject("independent C7 math has the wrong profile")
    body = _require_keys(object["body"], _MATH_FIELDS,
                         "independent C7 math body")
    body["level"] == level &&
        body["scope"] ==
            "one-complete-multiplicity-free-presentation-full-sp2-replay" &&
        body["algorithm"] ==
            "complete-canonical-label-minimizer-fibre-plus-sympy-saturated-lattice-plus-isolated-exact-monomials@v1" &&
        body["equivalence_ruleset"] == _EQUIVALENCE_RULESETS[level] &&
        body["complete_minimizer_fibre"] === true &&
        body["complete_sp2_envelope_agreement"] === true ||
        _reject("independent C7 math changed level, scope, or completeness")
    _require_false_fields(body, (
        "category_algebra_recomputed", "unknown_coordinates_selected",
        "solver_invoked", "solution_family_exhaustion_computed",
        "solution_set_orbit_partition_computed",
        "global_braiding_enumeration_computed", "c8_computed",
        "admission_authority", "current_view_authority",
        "released_authority", "writer_authority", "product_authority",
    ), "independent C7 math")
    body["logical_presentation"] == logical ||
        _reject("independent C7 math changed its logical presentation")
    L66._same_identity(
        body["primary_semantic_subject"], primary_identity,
        "independent C7 math primary subject")
    L66._same_identity(
        body["independent_semantic_subject"], primary_identity,
        "independent C7 math independent subject")
    body
end

const _REPLAY_FIELDS = (
    "activation", "authority", "route", "level", "replay_profile",
    "runtime_contract", "implementation", "candidate_membership_receipt",
    "candidate_admission_receipt", "c6_assurance",
    "logical_presentation", "primary_category_identity", "independent_math",
    "independent_category_identity", "fusion_independent_replay",
    "equivalence_ruleset", "complete_membership_join_replayed",
    "complete_c6_input_consumed", "complete_minimizer_fibre_consumed",
    "complete_sp2_envelope_compared", "independent_c7_assurance_established",
    "category_algebra_recomputed", "unknown_coordinates_selected",
    "solver_invoked", "solution_family_exhaustion_computed",
    "global_quotient_computed", "c8_computed", "scientific_authority",
    "category_identity_authority", "equivalence_authority",
    "admission_authority", "current_view_authority", "released_authority",
    "writer_authority", "product_authority",
)

function _validate_replay(document)
    body = _content_body(
        document, REPLAY_SCHEMA, "replay_id", _REPLAY_PREFIX, _REPLAY_TAG,
        _REPLAY_FIELDS, _REPLAY_AUTHORITY)
    level = get(body, "level", nothing)
    level in ("F", "R") || _reject("independent C7 replay level is invalid")
    body["activation"] == "release-candidate" &&
        body["route"] in ("scalar_category", "a1_symmetry") &&
        body["replay_profile"] == (level == "F" ?
            "complete-independent-f-sp2@candidate-v1" :
            "complete-independent-joint-fr-sp2@candidate-v1") &&
        body["equivalence_ruleset"] == _EQUIVALENCE_RULESETS[level] ||
        _reject("independent C7 replay changed route or profile")
    for field in (
            "complete_membership_join_replayed", "complete_c6_input_consumed",
            "complete_minimizer_fibre_consumed",
            "complete_sp2_envelope_compared",
            "independent_c7_assurance_established")
        body[field] === true ||
            _reject("independent C7 replay omitted " * field)
    end
    _require_false_fields(body, (
        "category_algebra_recomputed", "unknown_coordinates_selected",
        "solver_invoked", "solution_family_exhaustion_computed",
        "global_quotient_computed", "c8_computed",
    ), "independent C7 replay")
    _require_false_fields(body, _NO_AUTHORITY_FIELDS,
                          "independent C7 replay")
    for (field, schema) in (
            ("runtime_contract", RUNTIME_SCHEMA),
            ("implementation", IMPLEMENTATION_SCHEMA),
            ("candidate_membership_receipt", L66.MEMBERSHIP_RECEIPT_SCHEMA),
            ("candidate_admission_receipt", L62.ADMISSION_RECEIPT_SCHEMA),
            ("c6_assurance", L49.ASSURANCE_SCHEMA),
            ("logical_presentation", _LOGICAL_SCHEMAS[level]))
        _require_reference(body[field], schema, "independent C7 " * field)
    end
    L66._validate_category_identity(body["primary_category_identity"], level)
    L66._validate_category_identity(
        body["independent_category_identity"], level)
    L66._same_identity(
        body["primary_category_identity"],
        body["independent_category_identity"],
        "independent C7 replay SP2 agreement")
    math_logical = body["independent_math"]["body"]["logical_presentation"]
    _validate_math_shape(
        body["independent_math"], level, math_logical,
        body["primary_category_identity"])
    body["logical_presentation"]["artifact_id"] == math_logical["id"] ||
        _reject("independent C7 replay logical reference changed")
    if level == "F"
        body["fusion_independent_replay"] === nothing ||
            _reject("independent F C7 replay acquired an F parent")
    else
        _require_reference(
            body["fusion_independent_replay"], REPLAY_SCHEMA,
            "independent R C7 F replay")
    end
    document
end

const _MANIFEST_FIELDS = (
    "activation", "authority", "route", "runtime_contract",
    "implementation", "category_membership_manifest", "replays",
    "root_replay", "replay_count", "replay_accounting_sha256",
    "complete_membership_chain_consumed",
    "independent_c7_assurance_established",
    "released_category_canon_established", "current_view_established",
    "category_uniqueness_established", "solution_family_exhaustion_computed",
    "global_quotient_computed", "scientific_authority",
    "category_identity_authority", "equivalence_authority",
    "admission_authority", "current_view_authority", "released_authority",
    "writer_authority", "product_authority",
)

function _validate_manifest(document)
    body = _content_body(
        document, MANIFEST_SCHEMA, "manifest_id", _MANIFEST_PREFIX,
        _MANIFEST_TAG, _MANIFEST_FIELDS, _MANIFEST_AUTHORITY)
    replays = body["replays"]
    replays isa AbstractVector && length(replays) in (1, 2) ||
        _reject("independent C7 manifest replay cardinality changed")
    levels = String[]
    for row in replays
        item = _require_keys(
            row, ("level", "replay", "category_identity"),
            "independent C7 manifest replay row")
        level = String(item["level"])
        level in ("F", "R") ||
            _reject("independent C7 manifest level is invalid")
        push!(levels, level)
        _require_reference(
            item["replay"], REPLAY_SCHEMA,
            "independent C7 manifest replay")
        L66._validate_category_identity(item["category_identity"], level)
    end
    levels == (length(replays) == 1 ? ["F"] : ["F", "R"]) ||
        _reject("independent C7 manifest changed F/R ordering")
    body["activation"] == "release-candidate" &&
        body["route"] in ("scalar_category", "a1_symmetry") &&
        body["root_replay"] == replays[end]["replay"] &&
        body["replay_count"] == length(replays) &&
        body["replay_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(replays)) &&
        body["complete_membership_chain_consumed"] === true &&
        body["independent_c7_assurance_established"] === true ||
        _reject("independent C7 manifest accounting changed")
    _require_false_fields(body, (
        "released_category_canon_established", "current_view_established",
        "category_uniqueness_established",
        "solution_family_exhaustion_computed", "global_quotient_computed",
    ), "independent C7 manifest")
    _require_false_fields(body, _NO_AUTHORITY_FIELDS,
                          "independent C7 manifest")
    _require_reference(
        body["runtime_contract"], RUNTIME_SCHEMA,
        "independent C7 manifest Runtime")
    _require_reference(
        body["implementation"], IMPLEMENTATION_SCHEMA,
        "independent C7 manifest implementation")
    _require_reference(
        body["category_membership_manifest"],
        L66.MEMBERSHIP_MANIFEST_SCHEMA,
        "independent C7 membership manifest")
    if length(replays) == 2
        L66._same_identity(
            L66._expected_f_parent_identity(
                replays[2]["category_identity"]),
            replays[1]["category_identity"],
            "independent C7 manifest R-to-F projection")
    end
    document
end

function _implementation_occurrences(document, artifact_id)
    body = _validate_implementation(document)["body"]
    IR.DependencyOccurrence[
        _occurrence(
            artifact_id, "independent_c7_component",
            "component-" * lpad(string(index - 1), 8, '0'),
            row["artifact"])
        for (index, row) in enumerate(body["components"])]
end

function _runtime_occurrences(document, artifact_id)
    body = _validate_runtime(document)["body"]
    rows = Any[
        ("base_category_membership_runtime", "base-membership-runtime",
         body["base_category_membership_runtime"]),
        ("effective_component_registry", "effective-component-registry",
         body["effective_component_registry"]),
    ]
    append!(rows, Any[
        ("independent_c7_runtime_component",
         "component-" * lpad(string(index - 1), 8, '0'), row["artifact"])
        for (index, row) in enumerate(body["components"])])
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
end

function _replay_occurrences(document, artifact_id)
    body = _validate_replay(document)["body"]
    rows = Any[
        ("independent_c7_runtime", "independent-c7-runtime",
         body["runtime_contract"]),
        ("independent_c7_implementation", "independent-c7-implementation",
         body["implementation"]),
        ("candidate_category_membership", "candidate-membership",
         body["candidate_membership_receipt"]),
        ("candidate_admission_receipt", "candidate-admission",
         body["candidate_admission_receipt"]),
        ("c6_assurance", "c6-assurance", body["c6_assurance"]),
        ("logical_presentation", "logical-presentation",
         body["logical_presentation"]),
    ]
    body["fusion_independent_replay"] === nothing || push!(rows, (
        "fusion_independent_c7_replay", "fusion-independent-replay",
        body["fusion_independent_replay"]))
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
end

function _manifest_occurrences(document, artifact_id)
    body = _validate_manifest(document)["body"]
    rows = Any[
        ("independent_c7_runtime", "independent-c7-runtime",
         body["runtime_contract"]),
        ("independent_c7_implementation", "independent-c7-implementation",
         body["implementation"]),
        ("category_membership_manifest", "category-membership-manifest",
         body["category_membership_manifest"]),
    ]
    append!(rows, Any[
        ("independent_c7_replay", "replay-" * lowercase(String(row["level"])),
         row["replay"])
        for row in body["replays"]])
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
end

function _validate_new_artifact(schema, document, artifact_id, raw)
    if schema == IMPLEMENTATION_SCHEMA
        validated = _validate_implementation(document)
        occurrences = _implementation_occurrences(validated, artifact_id)
        id_field = "implementation_id"
    elseif schema == RUNTIME_SCHEMA
        validated = _validate_runtime(document)
        occurrences = _runtime_occurrences(validated, artifact_id)
        id_field = "runtime_id"
    elseif schema == REPLAY_SCHEMA
        validated = _validate_replay(document)
        occurrences = _replay_occurrences(validated, artifact_id)
        id_field = "replay_id"
    elseif schema == MANIFEST_SCHEMA
        validated = _validate_manifest(document)
        occurrences = _manifest_occurrences(validated, artifact_id)
        id_field = "manifest_id"
    else
        _reject("unknown independent C7 profile")
    end
    validated[id_field] == artifact_id ||
        _reject("independent C7 outer artifact address changed")
    IR.canonical_stream_bytes(validated) == raw ||
        _reject("independent C7 parsed document changed exact bytes")
    validated, occurrences
end

function _n_data(n_identity)
    L49._validate_n_logical(n_identity)
    payload = n_identity["payload"]
    labels = String.(payload["basis_labels"])
    unit = String(payload["unit_label"])
    rank = length(labels)
    coefficients = payload["coefficients"]
    length(coefficients) == rank^3 ||
        _reject("logical N has the wrong complete tensor cardinality")
    tensor = Dict{NTuple{3,String},BigInt}()
    for a in 1:rank, b in 1:rank, c in 1:rank
        value = coefficients[(a - 1) * rank^2 + (b - 1) * rank + c]
        value isa Integer && !(value isa Bool) && value >= 0 ||
            _reject("logical N contains a nonnegative-integer violation")
        tensor[(labels[a], labels[b], labels[c])] = BigInt(value)
    end
    labels, unit, tensor
end

_nv(tensor, a, b, c) = get(tensor, (String(a), String(b), String(c)), BigInt(0))

function _source_dual(labels, unit, tensor)
    dual = Dict{String,String}()
    for a in labels
        partners = String[
            b for b in labels if _nv(tensor, a, b, unit) == 1]
        length(partners) == 1 &&
            all(_nv(tensor, a, b, unit) in (0, 1) for b in labels) ||
            _reject("logical N does not define a simple dual involution")
        dual[a] = only(partners)
    end
    dual[unit] == unit && all(dual[dual[a]] == a for a in labels) ||
        _reject("logical N dual pairing is not an involution")
    dual
end

function _target_dual_layout(rank, self_dual_count)
    expected = collect(1:(1 + self_dual_count))
    first_pair = 2 + self_dual_count
    for left in first_pair:2:rank
        left + 1 <= rank ||
            _reject("canonical dual layout has an unmatched target")
        push!(expected, left + 1, left)
    end
    length(expected) == rank ||
        _reject("canonical dual layout has the wrong rank")
    expected
end

function _visit_permutations(visit, values::Vector{String})
    used = falses(length(values))
    current = Vector{String}(undef, length(values))
    function descend(position)
        if position > length(values)
            visit(copy(current))
            return
        end
        for index in eachindex(values)
            used[index] && continue
            used[index] = true
            current[position] = values[index]
            descend(position + 1)
            used[index] = false
        end
    end
    descend(1)
    nothing
end

function _canonical_ring_and_minimizers(labels, unit, tensor)
    !isempty(labels) && length(labels) == length(unique(labels)) &&
        unit in labels || _reject("logical N label basis is invalid")
    for a in labels, b in labels
        _nv(tensor, unit, a, b) == (a == b ? 1 : 0) ||
            _reject("logical N left unit law changed")
        _nv(tensor, a, unit, b) == (a == b ? 1 : 0) ||
            _reject("logical N right unit law changed")
    end
    dual = _source_dual(labels, unit, tensor)
    nonunit = String[label for label in labels if label != unit]
    self_dual_count = count(label -> dual[label] == label, nonunit)
    iseven(length(nonunit) - self_dual_count) ||
        _reject("logical N dual partition is incomplete")
    rank = length(labels)
    expected_dual = _target_dual_layout(rank, self_dual_count)
    best_vector = nothing
    minimizers = Vector{Vector{String}}()
    _visit_permutations(nonunit) do tail
        canonical_to_source = vcat(String[unit], tail)
        source_to_target = Dict(
            source => target
            for (target, source) in enumerate(canonical_to_source))
        induced_dual = Int[
            source_to_target[dual[source]] for source in canonical_to_source]
        induced_dual == expected_dual || return
        vector = BigInt[
            _nv(
                tensor, canonical_to_source[a], canonical_to_source[b],
                canonical_to_source[c])
            for a in 2:rank for b in 2:rank for c in 2:rank]
        if best_vector === nothing || Tuple(vector) < Tuple(best_vector)
            best_vector = vector
            empty!(minimizers)
            push!(minimizers, canonical_to_source)
        elseif vector == best_vector
            push!(minimizers, canonical_to_source)
        end
    end
    best_vector === nothing &&
        _reject("independent based-ring canonicalization found no minimizer")
    sort!(minimizers; by=Tuple)
    primary = first(minimizers)
    canonical_rows = Any[]
    for a in 1:rank, b in 1:rank, c in 1:rank
        value = _nv(tensor, primary[a], primary[b], primary[c])
        iszero(value) || push!(canonical_rows, Any[
            string(a), string(b), string(c), value])
    end
    payload = Dict{String,Any}(
        "schema" => L37._BASED_RING_KEY_SCHEMA,
        "canonicalization" => L37._BASED_RING_CANONICALIZATION,
        "rank" => rank,
        "labels" => string.(1:rank),
        "unit" => "1",
        "dual_pair_count" => div(length(nonunit) - self_dual_count, 2),
        "dual" => string.(expected_dual),
        "canonical_cell_vector" => best_vector,
        "automorphism_order" => length(minimizers),
        "N" => canonical_rows,
    )
    payload, minimizers
end

function _coordinate_data(labels, unit, tensor)
    nonunit = String[label for label in labels if label != unit]
    fkeys = Tuple{String,String,String,String,String,String}[
        (a, b, c, d, e, f)
        for a in nonunit for b in nonunit for c in nonunit
        for d in labels for e in labels for f in labels
        if _nv(tensor, a, b, e) > 0 &&
           _nv(tensor, e, c, d) > 0 &&
           _nv(tensor, b, c, f) > 0 &&
           _nv(tensor, a, f, d) > 0]
    rkeys = Tuple{String,String,String}[
        (a, b, c)
        for a in nonunit for b in nonunit for c in labels
        if _nv(tensor, a, b, c) > 0]
    vertices = copy(rkeys)
    vertex_index = Dict(vertex => index
                        for (index, vertex) in enumerate(vertices))
    gauge_dimension = max(length(vertices), 1)
    f_matrix = Vector{Vector{BigInt}}()
    for (a, b, c, d, e, f) in fkeys
        row = fill(BigInt(0), gauge_dimension)
        for (vertex, sign) in (
                ((a, b, e), 1), ((e, c, d), 1),
                ((b, c, f), -1), ((a, f, d), -1))
            index = get(vertex_index, vertex, nothing)
            if vertex[1] != unit && vertex[2] != unit && index !== nothing
                row[index] += sign
            end
        end
        push!(f_matrix, row)
    end
    r_matrix = Vector{Vector{BigInt}}()
    for (a, b, c) in rkeys
        row = fill(BigInt(0), gauge_dimension)
        direct = get(vertex_index, (a, b, c), nothing)
        reverse = get(vertex_index, (b, a, c), nothing)
        direct === nothing || (row[direct] += 1)
        reverse === nothing || (row[reverse] -= 1)
        push!(r_matrix, row)
    end
    fkeys, rkeys, vertices, f_matrix, vcat(f_matrix, r_matrix)
end

function _exact_integer(value, label)
    value isa Integer && !(value isa Bool) ||
        _reject(String(label) * " is not an exact integer")
    BigInt(value)
end

function _exact_value(document)
    object = _require_dict(document, "exact algebraic value")
    fields = Set(String.(keys(object)))
    if fields == Set(["rat"])
        pair = object["rat"]
        pair isa AbstractVector && length(pair) == 2 ||
            _reject("exact rational has the wrong shape")
        numerator = _exact_integer(pair[1], "rational numerator")
        denominator = _exact_integer(pair[2], "rational denominator")
        denominator > 0 && gcd(abs(numerator), denominator) == 1 ||
            _reject("exact rational is not reduced")
        return Exact.QQb(numerator) / Exact.QQb(denominator)
    end
    fields == Set(["coeffs", "root_order", "root_index"]) ||
        _reject("exact algebraic value has the wrong field set")
    coefficients = object["coeffs"]
    coefficients isa AbstractVector ||
        _reject("algebraic coefficients are not an array")
    try
        Exact.qqbar_from_root_index(
            BigInt[_exact_integer(value, "algebraic coefficient")
                   for value in coefficients],
            String(object["root_order"]),
            _exact_integer(object["root_index"], "algebraic root index"))
    catch error
        _reject("exact algebraic value failed reconstruction: " *
                sprint(showerror, error))
    end
end

function _is_exact_zero(value)
    iszero(_exact_value(value))
end

function _source_f_table(logical_f, labels, unit, tensor)
    L49._validate_f_logical(logical_f)
    table = Dict{Tuple{String,String,String,String,String,String},Any}()
    for entry in logical_f["payload"]["coordinates"]
        unit in (entry["a"], entry["b"], entry["c"]) && continue
        all(entry[field] == 1
            for field in ("alpha", "beta", "gamma", "delta")) ||
            _reject("independent scalar F replay received a matrix coordinate")
        key = Tuple(String(entry[field])
                    for field in ("a", "b", "c", "d", "e", "f"))
        haskey(table, key) &&
            _reject("independent scalar F replay received a duplicate coordinate")
        _exact_value(entry["value"])
        table[key] = _copy_exact(entry["value"])
    end
    expected, _rkeys, _vertices, _fm, _jm =
        _coordinate_data(labels, unit, tensor)
    Set(keys(table)) == Set(expected) ||
        _reject("independent scalar F replay lacks its complete coordinate universe")
    table
end

function _source_r_table(logical_r, labels, unit, tensor)
    L49._validate_r_logical(logical_r)
    table = Dict{Tuple{String,String,String},Any}()
    for entry in logical_r["payload"]["coordinates"]
        if entry["a"] == unit || entry["b"] == unit
            continue
        end
        entry["source_row"] == 1 && entry["target_column"] == 1 ||
            _reject("independent scalar R replay received a matrix coordinate")
        key = (String(entry["a"]), String(entry["b"]), String(entry["c"]))
        haskey(table, key) &&
            _reject("independent scalar R replay received a duplicate coordinate")
        _exact_value(entry["value"])
        table[key] = _copy_exact(entry["value"])
    end
    _fkeys, expected, _vertices, _fm, _jm =
        _coordinate_data(labels, unit, tensor)
    Set(keys(table)) == Set(expected) ||
        _reject("independent scalar R replay lacks its complete coordinate universe")
    table
end

function _pull_values(keys, table, canonical_to_source)
    pullback = Dict(string(index) => source
                    for (index, source) in enumerate(canonical_to_source))
    Any[
        _copy_exact(get(table, Tuple(pullback[label] for label in key)) do
            _reject("canonical pullback requested an absent logical coordinate")
        end)
        for key in keys]
end

function _nemo_matrix(rows, columns, entries)
    Nemo.matrix(
        Nemo.ZZ, rows, columns,
        [Nemo.ZZ(_exact_integer(value, "integer matrix entry"))
         for value in entries])
end

function _is_row_hnf(basis::Nemo.ZZMatrix)
    previous_pivot = 0
    for row in 1:Nemo.nrows(basis)
        pivot = findfirst(
            column -> !iszero(basis[row, column]),
            1:Nemo.ncols(basis))
        pivot === nothing && return false
        pivot > previous_pivot || return false
        pivot_value = basis[row, pivot]
        pivot_value > 0 || return false
        all(iszero(basis[lower, pivot])
            for lower in (row + 1):Nemo.nrows(basis)) || return false
        all(0 <= basis[upper, pivot] < pivot_value
            for upper in 1:(row - 1)) || return false
        previous_pivot = pivot
    end
    true
end

"""Prove a recorded basis equals the complete saturated integer left kernel.

Containment, full rational nullity, and saturation prove equality with the
entire integer kernel rather than a finite-index sublattice.  Row-Hermite
conditions then prove that the recorded basis is the unique canonical basis.
This is implemented locally and does not import CanonicalGaugeLattice.jl.
"""
function _prove_complete_saturated_left_kernel(exponent_rows, raw_basis)
    support_size = length(exponent_rows)
    gauge_dimension = isempty(exponent_rows) ? 1 : length(first(exponent_rows))
    all(length(row) == gauge_dimension for row in exponent_rows) ||
        _reject("gauge-character exponent matrix is ragged")
    exponent = _nemo_matrix(
        support_size, gauge_dimension,
        [value for row in exponent_rows for value in row])
    raw_basis isa AbstractVector ||
        _reject("gauge-character kernel basis is not an array")
    all(row -> row isa AbstractVector && length(row) == support_size,
        raw_basis) ||
        _reject("gauge-character kernel basis has the wrong ambient dimension")
    basis = _nemo_matrix(
        length(raw_basis), support_size,
        [value for row in raw_basis for value in row])
    expected_rank = support_size - Nemo.rank(exponent)
    Nemo.nrows(basis) == expected_rank ||
        _reject("gauge-character kernel basis has the wrong rank")
    if expected_rank > 0
        _is_row_hnf(basis) ||
            _reject("gauge-character kernel basis is not canonical row-Hermite")
        basis * exponent == Nemo.zero_matrix(
            Nemo.ZZ, expected_rank, gauge_dimension) ||
            _reject("gauge-character kernel basis does not annihilate the matrix")
        Nemo.rank(basis) == expected_rank ||
            _reject("gauge-character kernel basis rows are dependent")
        smith = Nemo.snf(basis)
        all(abs(smith[index, index]) == 1 for index in 1:expected_rank) ||
            _reject("gauge-character kernel basis is not saturated")
    end
    basis
end

function _manifest_version(manifest, name)
    deps = get(manifest, "deps", nothing)
    deps isa AbstractDict ||
        _reject("pinned Julia Manifest lacks its dependency table")
    entry = get(deps, String(name), nothing)
    entry === nothing && return nothing
    if entry isa AbstractVector
        length(entry) == 1 ||
            _reject("pinned Julia Manifest repeats " * String(name))
        entry = only(entry)
    end
    entry isa AbstractDict ||
        _reject("pinned Julia Manifest has an invalid " * String(name) *
                " entry")
    version = get(entry, "version", nothing)
    version isa AbstractString ||
        _reject("pinned Julia Manifest omits the " * String(name) *
                " version")
    String(version)
end

_pinned_environment_paths() = (
    normpath(joinpath(@__DIR__, "..", "Project.toml")),
    normpath(joinpath(@__DIR__, "..", "Manifest.toml")),
)

function _validate_recorded_runtime_attestation(attestation)
    object = _require_keys(attestation, (
        "schema", "attestation_id", "observation_context", "body"),
        "recorded independent C7 Runtime attestation")
    body = _require_keys(object["body"], (
        "python_runtime", "julia_runtime", "oscar_environment",
        "singular_runtime", "platform", "thread_environment",
        "resource_controls"), "recorded Runtime attestation body")
    object["schema"] == "exact-runtime-attestation@v3" &&
        object["observation_context"] == "cr1_independent_c7_process" ||
        _reject("recorded independent C7 Runtime context changed")
    prefix = UInt8[codeunits("autoTQFT\0exact-runtime-attestation@v3\0")...]
    append!(prefix, IR.canonical_stream_bytes(Dict{String,Any}(
        "observation_context" => object["observation_context"],
        "body" => body)))
    object["attestation_id"] ==
        "exact-runtime-attestation-v3-sha256:" * _sha256(prefix) ||
        _reject("recorded independent C7 Runtime attestation ID is stale")

    python = _require_keys(
        body["python_runtime"], ("implementation", "version"),
        "recorded Python Runtime")
    julia = _require_keys(
        body["julia_runtime"], ("implementation", "version"),
        "recorded Julia Runtime")
    python["implementation"] == "CPython" &&
        python["version"] isa AbstractString &&
        julia["implementation"] == "Julia" &&
        julia["version"] isa AbstractString ||
        _reject("recorded language Runtime identity changed")

    environment = _require_keys(body["oscar_environment"], (
        "project_identity", "project_toml_sha256", "manifest_toml_sha256",
        "manifest_julia_version", "package_versions"),
        "recorded exact Julia environment")
    project_path, manifest_path = _pinned_environment_paths()
    isfile(project_path) && isfile(manifest_path) ||
        _reject("repository-pinned exact Julia environment is absent")
    project_raw = read(project_path)
    manifest_raw = read(manifest_path)
    manifest = try
        TOML.parse(String(copy(manifest_raw)))
    catch error
        _reject("repository-pinned Julia Manifest is invalid TOML: " *
                sprint(showerror, error))
    end
    environment["project_identity"] ==
        "prototype/jl/Project.toml+Manifest.toml" ||
        _reject("recorded Runtime project identity changed")
    environment["project_toml_sha256"] == _sha256(project_raw) ||
        _reject("recorded Runtime Project.toml binding is stale")
    environment["manifest_toml_sha256"] == _sha256(manifest_raw) ||
        _reject("recorded Runtime Manifest.toml binding is stale")
    environment["manifest_julia_version"] ==
        get(manifest, "julia_version", nothing) ||
        _reject("recorded Runtime manifest Julia version is stale")
    julia["version"] == environment["manifest_julia_version"] ||
        _reject("recorded Julia Runtime differs from its Manifest pin")
    packages = _require_keys(
        environment["package_versions"],
        ("Hecke", "Nemo", "Singular", "Oscar"),
        "recorded exact-package versions")
    for name in ("Hecke", "Nemo", "Singular")
        row = _require_keys(
            packages[name], ("manifest", "runtime"),
            "recorded " * name * " version")
        row["manifest"] == row["runtime"] &&
            row["manifest"] == _manifest_version(manifest, name) ||
            _reject("recorded " * name * " Runtime differs from its pin")
    end
    oscar = _require_keys(
        packages["Oscar"], ("manifest", "runtime"),
        "recorded Oscar version")
    pinned_oscar = _manifest_version(manifest, "Oscar")
    if pinned_oscar === nothing
        oscar == Dict{String,Any}(
            "manifest" => "NOT_IN_PINNED_MANIFEST",
            "runtime" => "NOT_IN_PINNED_PROJECT") ||
            _reject("recorded Oscar absence differs from the pinned Manifest")
    else
        oscar["manifest"] == pinned_oscar &&
            oscar["runtime"] == pinned_oscar ||
            _reject("recorded Oscar Runtime differs from its pin")
    end

    singular = _require_keys(
        body["singular_runtime"],
        ("julia_package_version", "singular_jll_manifest_version"),
        "recorded Singular Runtime")
    singular["julia_package_version"] == packages["Singular"]["runtime"] &&
        singular["singular_jll_manifest_version"] ==
            _manifest_version(manifest, "Singular_jll") ||
        _reject("recorded Singular Runtime differs from its pins")
    platform = _require_keys(
        body["platform"], ("kernel", "architecture", "word_size_bits"),
        "recorded Runtime platform")
    platform["kernel"] isa AbstractString &&
        platform["architecture"] isa AbstractString &&
        platform["word_size_bits"] in (32, 64, 128) ||
        _reject("recorded Runtime platform is invalid")
    threads = _require_keys(
        body["thread_environment"], ("julia_threads", "variables"),
        "recorded Runtime thread environment")
    threads["julia_threads"] isa Integer &&
        !(threads["julia_threads"] isa Bool) &&
        threads["julia_threads"] >= 1 ||
        _reject("recorded Julia thread count is invalid")
    variables = _require_keys(threads["variables"], (
        "JULIA_NUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS",
        "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS",
        "NUMEXPR_NUM_THREADS"), "recorded Runtime thread variables")
    all(value -> value isa AbstractString, values(variables)) ||
        _reject("recorded Runtime thread variable is invalid")
    controls = _require_keys(
        body["resource_controls"],
        ("wall_time_seconds", "memory_limit", "semantics"),
        "recorded Runtime resource controls")
    controls["memory_limit"] == "NOT_INSTALLED" &&
        controls["semantics"] ==
            "operational_only_nonterminal_on_exhaustion" ||
        _reject("recorded Runtime resource controls changed semantics")
    wall = controls["wall_time_seconds"]
    wall isa AbstractString ||
        _reject("recorded Runtime wall-time control is invalid")
    if wall != "DISABLED"
        parsed = tryparse(BigFloat, String(wall))
        parsed !== nothing && isfinite(parsed) && parsed > 0 ||
            _reject("recorded Runtime wall-time control is not positive")
    end
    object
end

function _evaluate_invariants(values, raw_basis)
    exact_values = [_exact_value(value) for value in values]
    all(!iszero(value) for value in exact_values) ||
        _reject("independent C7 support contains an exact zero")
    invariants = Any[]
    for row in raw_basis
        row isa AbstractVector && length(row) == length(exact_values) ||
            _reject("independent C7 kernel row has the wrong width")
        invariant = Exact.QQb(1)
        for (value, exponent_raw) in zip(exact_values, row)
            exponent = _exact_integer(exponent_raw, "kernel exponent")
            iszero(exponent) || (invariant *= value^exponent)
        end
        push!(invariants, Exact.serialize_qqbar(invariant))
    end
    invariants
end

function _signature_row(candidate_id, support_pattern, basis, invariants)
    signature_document = Dict{String,Any}(
        "schema" => GAUGE_SIGNATURE_SCHEMA,
        "lattice_canonicalization" => LATTICE_CANONICALIZATION,
        "support_pattern" => support_pattern,
        "saturated_kernel_basis" => basis,
        "invariant_vector" => invariants,
    )
    Dict{String,Any}(
        "candidate_id" => candidate_id,
        "signature" => String(IR.canonical_stream_bytes(signature_document)),
    )
end

function _replay_math(math, level, logical_identity, expected_subject)
    body = _validate_math_shape(
        math, level, logical_identity, expected_subject)
    if level == "F"
        L49._validate_f_logical(logical_identity)
        logical_f = logical_identity
        logical_r = nothing
    else
        L49._validate_r_logical(logical_identity)
        logical_r = logical_identity
        logical_f = logical_r["payload"]["f_logical_presentation"]
        L49._validate_f_logical(logical_f)
    end
    n_logical = logical_f["payload"]["n_logical_presentation"]
    labels, unit, tensor = _n_data(n_logical)
    all(value <= 1 for value in values(tensor)) ||
        _reject("independent C7 layer-70 replay is multiplicity-free only; " *
                "genuine multiplicity requires unresolved equivalence@v2")

    canonical_payload, minimizers = _canonical_ring_and_minimizers(
        labels, unit, tensor)
    canonical_payload == body["canonical_based_ring_payload"] ||
        _reject("independent C7 canonical N differs from the archived replay")
    body["canonical_to_source_minimizers"] == minimizers &&
        body["based_ring_automorphism_order"] == length(minimizers) ||
        _reject("independent C7 complete minimizer fibre changed")

    based_ring_identity = CI.mint_identity(
        L37._BASED_RING_DOMAIN, "BR", _copy_exact(canonical_payload))
    L37._validate_based_ring_identity(based_ring_identity)
    expected_based_ring = expected_subject["payload"]["based_ring_identity"]
    based_ring_identity == expected_based_ring ||
        _reject("independent C7 canonical N identity differs from primary SP2")

    canonical_labels = String.(canonical_payload["labels"])
    canonical_unit = String(canonical_payload["unit"])
    canonical_tensor = Dict{NTuple{3,String},BigInt}(
        (String(row[1]), String(row[2]), String(row[3])) => BigInt(row[4])
        for row in canonical_payload["N"])
    fkeys, rkeys, vertices, f_matrix, joint_matrix = _coordinate_data(
        canonical_labels, canonical_unit, canonical_tensor)
    source_f = _source_f_table(logical_f, labels, unit, tensor)
    source_r = logical_r === nothing ? nothing :
        _source_r_table(logical_r, labels, unit, tensor)
    body["scalar_f_coordinate_count"] == length(fkeys) &&
        body["scalar_r_coordinate_count"] ==
            (level == "R" ? length(rkeys) : 0) &&
        body["scalar_gauge_vertex_count"] == length(vertices) &&
        body["f_character_matrix_sha256"] ==
            _sha256(IR.canonical_stream_bytes(f_matrix)) &&
        body["joint_character_matrix_sha256"] ==
            (level == "R" ?
             _sha256(IR.canonical_stream_bytes(joint_matrix)) : nothing) ||
        _reject("independent C7 scalar character matrices changed")

    archived_input = _require_keys(
        body["invariant_evaluation_input"], ("schema", "candidates"),
        "independent C7 invariant input")
    archived_input["schema"] == EVALUATOR_INPUT_SCHEMA ||
        _reject("independent C7 invariant input profile changed")
    archived_candidates = archived_input["candidates"]
    archived_candidates isa AbstractVector ||
        _reject("independent C7 invariant candidates are not an array")
    by_id = Dict{String,Any}()
    for candidate in archived_candidates
        item = _require_keys(candidate, (
            "candidate_id", "support_values", "saturated_kernel_basis"),
            "independent C7 invariant candidate")
        candidate_id = String(item["candidate_id"])
        haskey(by_id, candidate_id) &&
            _reject("independent C7 invariant candidate is duplicated")
        by_id[candidate_id] = item
    end

    expected_candidates = Any[]
    signature_rows = Any[]
    result_rows = Any[]
    for (index, minimizer) in enumerate(minimizers)
        f_values = _pull_values(fkeys, source_f, minimizer)
        candidates = Any[(
            "F-" * lpad(string(index - 1), 8, '0'),
            f_values, f_matrix)]
        if level == "R"
            r_values = _pull_values(rkeys, source_r, minimizer)
            push!(candidates, (
                "R-" * lpad(string(index - 1), 8, '0'),
                vcat(f_values, r_values), joint_matrix))
        end
        for (candidate_id, values_all, exponent_matrix) in candidates
            archived = get(by_id, candidate_id, nothing)
            archived === nothing &&
                _reject("independent C7 invariant candidate is absent")
            support_pattern = Int[
                _is_exact_zero(value) ? 0 : 1 for value in values_all]
            support = Int[
                index for (index, present) in enumerate(support_pattern)
                if present == 1]
            support_values = Any[values_all[position] for position in support]
            archived["support_values"] == support_values ||
                _reject("independent C7 invariant support values changed")
            support_matrix = [exponent_matrix[position] for position in support]
            basis = archived["saturated_kernel_basis"]
            _prove_complete_saturated_left_kernel(support_matrix, basis)
            candidate_document = Dict{String,Any}(
                "candidate_id" => candidate_id,
                "support_values" => _copy_exact(support_values),
                "saturated_kernel_basis" => _copy_exact(basis),
            )
            push!(expected_candidates, candidate_document)
            invariants = _evaluate_invariants(support_values, basis)
            push!(result_rows, Dict{String,Any}(
                "candidate_id" => candidate_id,
                "invariant_vector" => invariants))
            push!(signature_rows, _signature_row(
                candidate_id, support_pattern, _copy_exact(basis),
                invariants))
        end
    end
    sort!(expected_candidates; by=row -> String(row["candidate_id"]))
    sort!(result_rows; by=row -> String(row["candidate_id"]))
    sort!(signature_rows; by=row -> String(row["candidate_id"]))
    archived_candidates == expected_candidates ||
        _reject("independent C7 invariant candidate universe changed")
    length(by_id) == length(expected_candidates) ||
        _reject("independent C7 invariant input contains an extra candidate")

    evaluator_input = Dict{String,Any}(
        "schema" => EVALUATOR_INPUT_SCHEMA,
        "candidates" => expected_candidates)
    evaluator_output = Dict{String,Any}(
        "schema" => EVALUATOR_OUTPUT_SCHEMA,
        "input_sha256" =>
            _sha256(IR.canonical_stream_bytes(evaluator_input)),
        "candidate_count" => length(expected_candidates),
        "results" => result_rows,
        "exact_algebraic_arithmetic" => true,
        "primary_c7_orbit_implementation_imported" => false,
        "category_identity_minted" => false,
        "category_verdict_issued" => false,
        "released_authority" => false,
        "product_authority" => false,
    )
    body["invariant_evaluation_output"] == evaluator_output ||
        _reject("independent C7 exact invariant vector changed")
    _validate_recorded_runtime_attestation(body["exact_runtime_attestation"])

    f_rows = Any[row for row in signature_rows
                 if startswith(String(row["candidate_id"]), "F-")]
    r_rows = Any[row for row in signature_rows
                 if startswith(String(row["candidate_id"]), "R-")]
    length(f_rows) == length(minimizers) &&
        (level == "F" || length(r_rows) == length(minimizers)) ||
        _reject("independent C7 signature sweep is incomplete")
    f_signature = minimum(String(row["signature"]) for row in f_rows)
    joint_signature = level == "R" ?
        minimum(String(row["signature"]) for row in r_rows) : nothing
    body["all_f_signature_candidates"] == f_rows &&
        body["all_joint_fr_signature_candidates"] == r_rows &&
        body["canonical_f_orbit_signature"] == f_signature &&
        body["canonical_joint_fr_orbit_signature"] == joint_signature ||
        _reject("independent C7 complete signature sweep changed")

    fusion_payload = Dict{String,Any}(
        "schema" => L37._SPINE_KEY_SCHEMA,
        "level" => "F",
        "based_ring_identity" => _copy_exact(based_ring_identity),
        "canonical_f_orbit_signature" => f_signature,
    )
    fusion_subject = CI.mint_identity(
        L37._SPINE_DOMAINS["F"], "SP", fusion_payload)
    independent_subject = if level == "F"
        fusion_subject
    else
        CI.mint_identity(
            L37._SPINE_DOMAINS["R"], "SP", Dict{String,Any}(
                "schema" => L37._SPINE_KEY_SCHEMA,
                "level" => "R",
                "based_ring_identity" => _copy_exact(based_ring_identity),
                "canonical_f_orbit_signature" => f_signature,
                "canonical_joint_fr_orbit_signature" => joint_signature,
            ))
    end
    L66._validate_category_identity(independent_subject, level)
    L66._same_identity(
        independent_subject, expected_subject,
        "independent C7 complete SP2 envelope")
    if level == "R"
        L66._same_identity(
            fusion_subject, L66._expected_f_parent_identity(expected_subject),
            "independent joint C7 reconstructed F parent")
    end
    body["independent_fusion_parent"] == fusion_subject ||
        _reject("independent C7 fusion-parent envelope changed")

    expected_body = Dict{String,Any}(
        "level" => level,
        "scope" =>
            "one-complete-multiplicity-free-presentation-full-sp2-replay",
        "algorithm" =>
            "complete-canonical-label-minimizer-fibre-plus-sympy-saturated-lattice-plus-isolated-exact-monomials@v1",
        "equivalence_ruleset" => _EQUIVALENCE_RULESETS[level],
        "logical_presentation" => _copy_exact(logical_identity),
        "primary_semantic_subject" => _copy_exact(expected_subject),
        "independent_semantic_subject" => _copy_exact(independent_subject),
        "independent_fusion_parent" => _copy_exact(fusion_subject),
        "canonical_based_ring_payload" => _copy_exact(canonical_payload),
        "canonical_to_source_minimizers" => _copy_exact(minimizers),
        "complete_minimizer_fibre" => true,
        "based_ring_automorphism_order" => length(minimizers),
        "scalar_f_coordinate_count" => length(fkeys),
        "scalar_r_coordinate_count" => level == "R" ? length(rkeys) : 0,
        "scalar_gauge_vertex_count" => length(vertices),
        "f_character_matrix_sha256" =>
            _sha256(IR.canonical_stream_bytes(f_matrix)),
        "joint_character_matrix_sha256" => level == "R" ?
            _sha256(IR.canonical_stream_bytes(joint_matrix)) : nothing,
        "invariant_evaluation_input" => evaluator_input,
        "invariant_evaluation_output" => evaluator_output,
        "exact_runtime_attestation" =>
            _copy_exact(body["exact_runtime_attestation"]),
        "all_f_signature_candidates" => f_rows,
        "all_joint_fr_signature_candidates" => r_rows,
        "canonical_f_orbit_signature" => f_signature,
        "canonical_joint_fr_orbit_signature" => joint_signature,
        "complete_sp2_envelope_agreement" => true,
        "category_algebra_recomputed" => false,
        "unknown_coordinates_selected" => false,
        "solver_invoked" => false,
        "solution_family_exhaustion_computed" => false,
        "solution_set_orbit_partition_computed" => false,
        "global_braiding_enumeration_computed" => false,
        "c8_computed" => false,
        "admission_authority" => false,
        "current_view_authority" => false,
        "released_authority" => false,
        "writer_authority" => false,
        "product_authority" => false,
    )
    body == expected_body ||
        _reject("independent C7 math differs from fresh exact replay")
    independent_subject
end

function _resolved_document(references, bytes_by_id, documents,
                            reference, expected_schema, label)
    _require_reference(reference, expected_schema, label)
    artifact_id = String(reference["artifact_id"])
    raw = try
        L49._resolved_raw(references, bytes_by_id, reference, label)
    catch error
        _reject(label * " failed exact resolution: " * sprint(showerror, error))
    end
    document = get!(documents, artifact_id) do
        try
            IR.parse_exact_json_bytes(raw)
        catch error
            _reject(label * " is not canonical exact JSON: " *
                    sprint(showerror, error))
        end
    end
    schema = String(reference["artifact_schema"])
    if schema in _NEW_SCHEMAS
        _validate_new_artifact(schema, document, artifact_id, raw)
    elseif schema in L66._LAYER66_SCHEMAS
        try
            L66._resolved_document(
                references, bytes_by_id, documents, reference,
                expected_schema, label)
        catch error
            _reject(label * " failed predecessor validation: " *
                    sprint(showerror, error))
        end
    end
    document
end

function _validate_resolved_implementation(
        document, references, bytes_by_id, validated=Set{String}())
    _validate_implementation(document)
    implementation_id = String(document["implementation_id"])
    implementation_id in validated && return document
    for row in document["body"]["components"]
        name = String(row["logical_name"])
        reference = row["artifact"]
        raw = try
            L49._resolved_raw(
                references, bytes_by_id, reference,
                "independent C7 mathematical source " * name)
        catch error
            _reject("independent C7 mathematical source failed resolution: " *
                    sprint(showerror, error))
        end
        _component_reference(name, raw) == reference ||
            _reject("independent C7 mathematical source bytes changed")
        text = try
            String(copy(raw))
        catch error
            _reject("independent C7 mathematical source is not UTF-8: " *
                    sprint(showerror, error))
        end
        all(!occursin(token, text) for token in _PROHIBITED_MATH_IMPORTS) ||
            _reject("independent C7 mathematical closure imports primary C7")
    end
    push!(validated, implementation_id)
    document
end

function _validate_resolved_runtime(
        document, references, bytes_by_id, documents,
        validated=Set{String}())
    _validate_runtime(document)
    runtime_id = String(document["runtime_id"])
    runtime_id in validated && return document
    body = document["body"]
    base = _resolved_document(
        references, bytes_by_id, documents,
        body["base_category_membership_runtime"], L66.RUNTIME_SCHEMA,
        "independent C7 membership Runtime")
    try
        L66._validate_resolved_runtime(
            base, references, bytes_by_id, documents)
    catch error
        _reject("independent C7 membership Runtime failed: " *
                sprint(showerror, error))
    end
    source_by_name = Dict{String,Tuple{Any,Vector{UInt8}}}()
    for row in body["components"]
        reference = row["artifact"]
        raw = try
            L49._resolved_raw(
                references, bytes_by_id, reference,
                "independent C7 Runtime source " * String(row["logical_name"]))
        catch error
            _reject("independent C7 Runtime source failed resolution: " *
                    sprint(showerror, error))
        end
        source_by_name[String(row["logical_name"])] =
            (_copy_exact(reference), raw)
    end
    effective_name =
        "prototype/atlas_validator_component_effective_v22_candidate.json"
    haskey(source_by_name, effective_name) ||
        _reject("independent C7 effective v22 registry is absent")
    effective_reference, effective_raw = source_by_name[effective_name]
    effective_reference == body["effective_component_registry"] ||
        _reject("independent C7 effective registry reference changed")
    effective = try
        L58._parse_source_json(
            effective_raw, "independent C7 effective v22 registry")
    catch error
        _reject("independent C7 effective registry failed parsing: " *
                sprint(showerror, error))
    end
    binding = body["profile_component_binding"]["payload"]
    effective_binding = binding["effective_registry"]
    get(effective, "schema", nothing) == effective_binding["schema"] &&
        get(effective, "registry_version", nothing) ==
            effective_binding["registry_version"] &&
        _sha256(IR.canonical_stream_bytes(effective)) ==
            effective_binding["semantic_sha256"] ||
        _reject("independent C7 effective registry semantic binding changed")
    implementations = get(effective, "scoped_component_implementations", nothing)
    implementations isa AbstractVector ||
        _reject("independent C7 effective registry lacks implementations")
    matches = [row for row in implementations
               if get(row, "implementation_id", nothing) ==
                    binding["implementation_id"]]
    length(matches) == 1 ||
        _reject("independent C7 effective registry does not select one component")
    selected = only(matches)
    selected["component"] == binding["component"] &&
        selected["source_registry"] == binding["source_registry"] &&
        selected["component"]["role"] == binding["role"] &&
        binding["scope"] in selected["component"]["supported_scopes"] ||
        _reject("independent C7 effective component binding changed")
    source_candidates = [raw for (name, (_reference, raw)) in source_by_name
                         if endswith(
                             name,
                             "atlas_validator_component_registry_v22_candidate.json")]
    length(source_candidates) == 1 ||
        _reject("independent C7 v22 source registry is absent or repeated")
    source = try
        L58._parse_source_json(
            only(source_candidates), "independent C7 v22 source registry")
    catch error
        _reject("independent C7 source registry failed parsing: " *
                sprint(showerror, error))
    end
    source_binding = binding["source_registry"]
    get(source, "schema", nothing) == source_binding["schema"] &&
        get(source, "registry_version", nothing) ==
            source_binding["registry_version"] &&
        _sha256(IR.canonical_stream_bytes(source)) ==
            source_binding["semantic_sha256"] ||
        _reject("independent C7 source registry semantic binding changed")
    push!(validated, runtime_id)
    document
end

function _fresh_membership_state()
    (
        receipt_active=Set{String}(), receipt_validated=Set{String}(),
        assurance_active=Set{String}(), assurance_validated=Set{String}(),
        runtime_validated=Set{String}(), admission_active=Set{String}(),
        admission_validated=Set{String}(),
        admission_assurance_active=Set{String}(),
        admission_assurance_validated=Set{String}(),
        native_active=Set{String}(), native_validated=Set{String}(),
    )
end

function _membership_inputs(
        receipt, references, bytes_by_id, documents, state)
    try
        L66._validate_resolved_membership_receipt(
            receipt, references, bytes_by_id, documents,
            state.receipt_active, state.receipt_validated,
            state.assurance_active, state.assurance_validated,
            state.runtime_validated, state.admission_active,
            state.admission_validated, state.admission_assurance_active,
            state.admission_assurance_validated, state.native_active,
            state.native_validated)
    catch error
        _reject("independent C7 membership predecessor failed: " *
                sprint(showerror, error))
    end
    receipt_body = receipt["body"]
    admission = _resolved_document(
        references, bytes_by_id, documents,
        receipt_body["candidate_admission_receipt"],
        L62.ADMISSION_RECEIPT_SCHEMA,
        "independent C7 candidate admission")
    target, _semantic, identity = try
        L66._membership_inputs(
            admission, references, bytes_by_id, documents,
            state.admission_active, state.admission_validated,
            state.admission_assurance_active,
            state.admission_assurance_validated,
            state.native_active, state.native_validated)
    catch error
        _reject("independent C7 membership inputs failed: " *
                sprint(showerror, error))
    end
    level = String(receipt_body["level"])
    target["body"]["level"] == level ||
        _reject("independent C7 membership target changed level")
    L66._same_identity(
        identity, receipt_body["category_identity"],
        "independent C7 membership category identity")
    c6_reference = target["body"]["c6_assurance"]
    c6 = _resolved_document(
        references, bytes_by_id, documents, c6_reference,
        L49.ASSURANCE_SCHEMA, "independent C7 C6 assurance")
    try
        L49._validate_resolved_assurance(
            c6, references, bytes_by_id, documents)
    catch error
        _reject("independent C7 C6 assurance failed: " *
                sprint(showerror, error))
    end
    rows = [row["presentation"]
            for row in c6["body"]["logical_coordinates"]
            if get(row, "level", nothing) == level]
    length(rows) == 1 ||
        _reject("independent C7 C6 input did not resolve exactly once")
    logical_reference = only(rows)
    _require_reference(
        logical_reference, _LOGICAL_SCHEMAS[level],
        "independent C7 logical presentation")
    logical = _resolved_document(
        references, bytes_by_id, documents, logical_reference,
        _LOGICAL_SCHEMAS[level], "independent C7 logical presentation")
    try
        level == "F" ? L49._validate_f_logical(logical) :
                       L49._validate_r_logical(logical)
    catch error
        _reject("independent C7 logical presentation failed: " *
                sprint(showerror, error))
    end
    (
        admission=admission, target=target, c6=c6,
        logical_reference=logical_reference, logical=logical,
        category_identity=identity,
    )
end

function _expected_replay_body(
        runtime, implementation, membership_receipt, inputs, math,
        fusion_replay)
    level = String(membership_receipt["body"]["level"])
    route = String(membership_receipt["body"]["route"])
    identity = inputs.category_identity
    independent = _replay_math(math, level, inputs.logical, identity)
    runtime_reference = _reference_for_document(
        runtime, "runtime_id", RUNTIME_SCHEMA)
    implementation_reference = _reference_for_document(
        implementation, "implementation_id", IMPLEMENTATION_SCHEMA)
    runtime["body"]["base_category_membership_runtime"] ==
        membership_receipt["body"]["runtime_contract"] ||
        _reject("independent C7 Runtime differs from membership Runtime")
    parent_reference = nothing
    if level == "F"
        fusion_replay === nothing ||
            _reject("independent F C7 construction received an F parent")
    else
        fusion_replay === nothing &&
            _reject("independent R C7 construction lacks its F replay")
        fusion_body = _validate_replay(fusion_replay)["body"]
        fusion_body["level"] == "F" && fusion_body["route"] == route &&
            membership_receipt["body"]["fusion_membership_receipt"] ==
                fusion_body["candidate_membership_receipt"] ||
            _reject("independent R C7 construction changed F evidence")
        L66._same_identity(
            L66._expected_f_parent_identity(identity),
            fusion_body["independent_category_identity"],
            "independent R C7 projected F parent")
        parent_reference = _reference_for_document(
            fusion_replay, "replay_id", REPLAY_SCHEMA)
    end
    Dict{String,Any}(
        "activation" => "release-candidate",
        "authority" => _REPLAY_AUTHORITY,
        "route" => route,
        "level" => level,
        "replay_profile" => level == "F" ?
            "complete-independent-f-sp2@candidate-v1" :
            "complete-independent-joint-fr-sp2@candidate-v1",
        "runtime_contract" => runtime_reference,
        "implementation" => implementation_reference,
        "candidate_membership_receipt" => _reference_for_document(
            membership_receipt, "receipt_id", L66.MEMBERSHIP_RECEIPT_SCHEMA),
        "candidate_admission_receipt" => _reference_for_document(
            inputs.admission, "receipt_id", L62.ADMISSION_RECEIPT_SCHEMA),
        "c6_assurance" => _reference_for_document(
            inputs.c6, "assurance_id", L49.ASSURANCE_SCHEMA),
        "logical_presentation" => _copy_exact(inputs.logical_reference),
        "primary_category_identity" => _copy_exact(identity),
        "independent_math" => _copy_exact(math),
        "independent_category_identity" => _copy_exact(independent),
        "fusion_independent_replay" => parent_reference,
        "equivalence_ruleset" => _EQUIVALENCE_RULESETS[level],
        "complete_membership_join_replayed" => true,
        "complete_c6_input_consumed" => true,
        "complete_minimizer_fibre_consumed" => true,
        "complete_sp2_envelope_compared" => true,
        "independent_c7_assurance_established" => true,
        "category_algebra_recomputed" => false,
        "unknown_coordinates_selected" => false,
        "solver_invoked" => false,
        "solution_family_exhaustion_computed" => false,
        "global_quotient_computed" => false,
        "c8_computed" => false,
        "scientific_authority" => false,
        "category_identity_authority" => false,
        "equivalence_authority" => false,
        "admission_authority" => false,
        "current_view_authority" => false,
        "released_authority" => false,
        "writer_authority" => false,
        "product_authority" => false,
    )
end

function _validate_resolved_replay(
        document, references, bytes_by_id, documents,
        replay_active=Set{String}(), replay_validated=Set{String}(),
        implementation_validated=Set{String}(),
        runtime_validated=Set{String}(),
        membership_state=_fresh_membership_state())
    _validate_replay(document)
    replay_id = String(document["replay_id"])
    replay_id in replay_validated && return document
    replay_id in replay_active &&
        _reject("independent C7 replay parent cycle detected")
    push!(replay_active, replay_id)
    try
        body = document["body"]
        runtime = _resolved_document(
            references, bytes_by_id, documents, body["runtime_contract"],
            RUNTIME_SCHEMA, "independent C7 replay Runtime")
        _validate_resolved_runtime(
            runtime, references, bytes_by_id, documents, runtime_validated)
        implementation = _resolved_document(
            references, bytes_by_id, documents, body["implementation"],
            IMPLEMENTATION_SCHEMA, "independent C7 replay implementation")
        _validate_resolved_implementation(
            implementation, references, bytes_by_id,
            implementation_validated)
        receipt = _resolved_document(
            references, bytes_by_id, documents,
            body["candidate_membership_receipt"],
            L66.MEMBERSHIP_RECEIPT_SCHEMA,
            "independent C7 membership receipt")
        inputs = _membership_inputs(
            receipt, references, bytes_by_id, documents, membership_state)
        body["candidate_admission_receipt"] ==
            _reference_for_document(
                inputs.admission, "receipt_id", L62.ADMISSION_RECEIPT_SCHEMA) &&
            body["c6_assurance"] == _reference_for_document(
                inputs.c6, "assurance_id", L49.ASSURANCE_SCHEMA) &&
            body["logical_presentation"] == inputs.logical_reference ||
            _reject("independent C7 replay changed admission/C6/logical input")
        fusion = nothing
        if body["fusion_independent_replay"] !== nothing
            fusion = _resolved_document(
                references, bytes_by_id, documents,
                body["fusion_independent_replay"], REPLAY_SCHEMA,
                "independent C7 F replay")
            _validate_resolved_replay(
                fusion, references, bytes_by_id, documents,
                replay_active, replay_validated, implementation_validated,
                runtime_validated, membership_state)
        end
        expected = _expected_replay_body(
            runtime, implementation, receipt, inputs,
            body["independent_math"], fusion)
        body == expected ||
            _reject("independent C7 replay differs from fresh complete replay")
        push!(replay_validated, replay_id)
    finally
        delete!(replay_active, replay_id)
    end
    document
end

function _expected_manifest_body(
        runtime, implementation, membership_manifest, replays)
    length(replays) in (1, 2) ||
        _reject("independent C7 manifest requires F or exact F/R replays")
    levels = String[replay["body"]["level"] for replay in replays]
    levels == (length(replays) == 1 ? ["F"] : ["F", "R"]) ||
        _reject("independent C7 manifest replay levels changed")
    runtime_reference = _reference_for_document(
        runtime, "runtime_id", RUNTIME_SCHEMA)
    implementation_reference = _reference_for_document(
        implementation, "implementation_id", IMPLEMENTATION_SCHEMA)
    route = String(replays[1]["body"]["route"])
    all(replay -> replay["body"]["route"] == route &&
                  replay["body"]["runtime_contract"] == runtime_reference &&
                  replay["body"]["implementation"] == implementation_reference,
        replays) ||
        _reject("independent C7 manifest crossed route/Runtime/implementation")
    membership_rows = membership_manifest["body"]["memberships"]
    [row["receipt"] for row in membership_rows] == [
        replay["body"]["candidate_membership_receipt"]
        for replay in replays] ||
        _reject("independent C7 manifest changed membership accounting")
    rows = Any[Dict{String,Any}(
        "level" => replay["body"]["level"],
        "replay" => _reference_for_document(
            replay, "replay_id", REPLAY_SCHEMA),
        "category_identity" => _copy_exact(
            replay["body"]["independent_category_identity"]),
    ) for replay in replays]
    Dict{String,Any}(
        "activation" => "release-candidate",
        "authority" => _MANIFEST_AUTHORITY,
        "route" => route,
        "runtime_contract" => runtime_reference,
        "implementation" => implementation_reference,
        "category_membership_manifest" => _reference_for_document(
            membership_manifest, "manifest_id", L66.MEMBERSHIP_MANIFEST_SCHEMA),
        "replays" => rows,
        "root_replay" => rows[end]["replay"],
        "replay_count" => length(rows),
        "replay_accounting_sha256" =>
            _sha256(IR.canonical_stream_bytes(rows)),
        "complete_membership_chain_consumed" => true,
        "independent_c7_assurance_established" => true,
        "released_category_canon_established" => false,
        "current_view_established" => false,
        "category_uniqueness_established" => false,
        "solution_family_exhaustion_computed" => false,
        "global_quotient_computed" => false,
        "scientific_authority" => false,
        "category_identity_authority" => false,
        "equivalence_authority" => false,
        "admission_authority" => false,
        "current_view_authority" => false,
        "released_authority" => false,
        "writer_authority" => false,
        "product_authority" => false,
    )
end

function _validate_resolved_manifest(
        document, references, bytes_by_id, documents,
        replay_active=Set{String}(), replay_validated=Set{String}(),
        implementation_validated=Set{String}(),
        runtime_validated=Set{String}(),
        membership_state=_fresh_membership_state())
    body = _validate_manifest(document)["body"]
    runtime = _resolved_document(
        references, bytes_by_id, documents, body["runtime_contract"],
        RUNTIME_SCHEMA, "independent C7 manifest Runtime")
    _validate_resolved_runtime(
        runtime, references, bytes_by_id, documents, runtime_validated)
    implementation = _resolved_document(
        references, bytes_by_id, documents, body["implementation"],
        IMPLEMENTATION_SCHEMA, "independent C7 manifest implementation")
    _validate_resolved_implementation(
        implementation, references, bytes_by_id, implementation_validated)
    membership_manifest = _resolved_document(
        references, bytes_by_id, documents,
        body["category_membership_manifest"],
        L66.MEMBERSHIP_MANIFEST_SCHEMA,
        "independent C7 membership manifest")
    try
        L66._validate_resolved_membership_manifest(
            membership_manifest, references, bytes_by_id, documents,
            membership_state.receipt_active,
            membership_state.receipt_validated,
            membership_state.assurance_active,
            membership_state.assurance_validated,
            membership_state.runtime_validated,
            membership_state.admission_active,
            membership_state.admission_validated,
            membership_state.admission_assurance_active,
            membership_state.admission_assurance_validated,
            membership_state.native_active,
            membership_state.native_validated)
    catch error
        _reject("independent C7 membership manifest failed: " *
                sprint(showerror, error))
    end
    replays = Any[_resolved_document(
        references, bytes_by_id, documents, row["replay"], REPLAY_SCHEMA,
        "independent C7 manifest " * String(row["level"]) * " replay")
        for row in body["replays"]]
    _validate_resolved_replay(
        replays[end], references, bytes_by_id, documents,
        replay_active, replay_validated, implementation_validated,
        runtime_validated, membership_state)
    expected = _expected_manifest_body(
        runtime, implementation, membership_manifest, replays)
    body == expected ||
        _reject("independent C7 manifest differs from fresh exact joins")
    document
end

function _validate_new_joins(references, bytes_by_id, documents)
    new_documents = [document for document in values(documents)
                     if document isa AbstractDict &&
                        get(document, "schema", nothing) in _NEW_SCHEMAS]
    runtimes = [document for document in new_documents
                if document["schema"] == RUNTIME_SCHEMA]
    implementations = [document for document in new_documents
                       if document["schema"] == IMPLEMENTATION_SCHEMA]
    replays = [document for document in new_documents
               if document["schema"] == REPLAY_SCHEMA]
    manifests = [document for document in new_documents
                 if document["schema"] == MANIFEST_SCHEMA]
    length(runtimes) == 1 && length(implementations) == 1 &&
        length(replays) == 4 && length(manifests) == 4 ||
        _reject("independent C7 artifact surface changed cardinality")
    replay_by_key = Dict{Tuple{String,String},Any}()
    for replay in replays
        key = (String(replay["body"]["route"]),
               String(replay["body"]["level"]))
        haskey(replay_by_key, key) &&
            _reject("independent C7 replay route/level is duplicated")
        replay_by_key[key] = replay
    end
    expected_keys = Set((
        ("scalar_category", "F"), ("scalar_category", "R"),
        ("a1_symmetry", "F"), ("a1_symmetry", "R")))
    Set(keys(replay_by_key)) == expected_keys ||
        _reject("independent C7 replay route/level universe changed")
    manifest_by_key = Dict{Tuple{String,Int},Any}()
    for manifest in manifests
        key = (String(manifest["body"]["route"]),
               Int(manifest["body"]["replay_count"]))
        haskey(manifest_by_key, key) &&
            _reject("independent C7 manifest route/count is duplicated")
        manifest_by_key[key] = manifest
    end
    Set(keys(manifest_by_key)) == Set((
        ("scalar_category", 1), ("scalar_category", 2),
        ("a1_symmetry", 1), ("a1_symmetry", 2))) ||
        _reject("independent C7 manifest route/count universe changed")
    replay_active = Set{String}()
    replay_validated = Set{String}()
    implementation_validated = Set{String}()
    runtime_validated = Set{String}()
    membership_state = _fresh_membership_state()
    for manifest in manifests
        _validate_resolved_manifest(
            manifest, references, bytes_by_id, documents,
            replay_active, replay_validated, implementation_validated,
            runtime_validated, membership_state)
    end
    length(replay_validated) == 4 &&
        length(implementation_validated) == 1 &&
        length(runtime_validated) == 1 ||
        _reject("independent C7 resolved validation was incomplete")
    nothing
end

function _edge_key(occurrence::IR.DependencyOccurrence)
    (
        occurrence.dependent_artifact_id,
        occurrence.occurrence,
        occurrence.role,
        occurrence.dependency_artifact_id,
    )
end

function _occurrence_document(occurrence::IR.DependencyOccurrence)
    Dict{String,Any}(
        "dependent_artifact_id" => occurrence.dependent_artifact_id,
        "occurrence" => occurrence.occurrence,
        "role" => occurrence.role,
        "dependency_artifact_id" => occurrence.dependency_artifact_id,
    )
end

const _RECEIPT_BODY_FIELDS = (
    "activation", "authority", "terminal_manifest", "terminal_root",
    "terminal_profile_registry", "layer70_profile_registry_id",
    "terminal_profile_count", "layer_profile_count",
    "excluded_terminal_profile_count", "physical_artifact_count",
    "physical_occurrence_count", "layer_artifact_count",
    "layer_occurrence_count", "layer_profiles", "excluded_terminal_profiles",
    "layer_artifact_ids", "layer_dependency_occurrences",
    "all_terminal_bytes_hash_checked", "generic_terminal_graph_validated",
    "fixed66_replay_consumed", "independent_c7_4_artifacts_validated",
    "independent_c7_4_typed_occurrence_extraction_replayed",
    "runtime_source_bindings_replayed", "archived_c7_source_closure_validated",
    "candidate_membership_joins_replayed", "complete_c6_inputs_consumed",
    "recorded_runtime_attestations_validated",
    "multiplicity_free_scope_enforced", "canonical_n_recomputed",
    "complete_minimizer_fibres_recomputed", "character_matrices_recomputed",
    "saturated_left_kernel_completeness_proven",
    "exact_invariant_vectors_recomputed", "complete_sp2_envelopes_reminted",
    "independent_c7_assurance_established",
    "independent_c7_manifests_replayed", "independent_layer70_implementation",
    "independent_layer70_execution_observed", "category_algebra_recomputed",
    "multiplicity_bearing_equivalence_v2_established",
    "solution_family_exhaustion_computed",
    "solution_set_orbit_partition_computed",
    "global_braiding_enumeration_computed", "global_quotient_computed",
    "c8_computed", "category_uniqueness_established",
    "released_category_identity_membership_established",
    "current_canon_membership_established", "complete_terminal_profile_replay",
    "independent_full_release_closure",
    "complete_authority_acceptance_closure",
    "complete_execution_influence_closure", "exact_source_byte_closure",
    "complete_artifact_occurrence_release_closure",
    "portable_package_complete", "out_of_package_trust_selected",
    "fresh_release_replay_complete", "scientific_authority",
    "category_identity_authority", "equivalence_authority",
    "admission_authority", "current_view_authority", "released_authority",
    "release_authority", "writer_authority", "product_authority",
    "external_union_authority", "genesis_authority",
)

function layer70_receipt(result::Layer70ReplayResult)
    body = Dict{String,Any}(
        "activation" => "local-independent-layer-replay-candidate",
        "authority" =>
            "independent_70_profile_subset_replay_no_scientific_or_release_authority",
        "terminal_manifest" => L37._terminal_manifest_reference(),
        "terminal_root" => L37._terminal_root_reference(),
        "terminal_profile_registry" => L37._terminal_registry_reference(),
        "layer70_profile_registry_id" => LAYER70_PROFILE_REGISTRY_ID,
        "terminal_profile_count" => 85,
        "layer_profile_count" => result.layer_profile_count,
        "excluded_terminal_profile_count" =>
            result.excluded_terminal_profile_count,
        "physical_artifact_count" => result.physical_artifact_count,
        "physical_occurrence_count" => result.physical_occurrence_count,
        "layer_artifact_count" => result.layer_artifact_count,
        "layer_occurrence_count" => result.layer_occurrence_count,
        "layer_profiles" => copy(result.layer_profiles),
        "excluded_terminal_profiles" =>
            copy(result.excluded_terminal_profiles),
        "layer_artifact_ids" => copy(result.layer_artifact_ids),
        "layer_dependency_occurrences" =>
            [_occurrence_document(row) for row in result.layer_occurrences],
        "all_terminal_bytes_hash_checked" => true,
        "generic_terminal_graph_validated" => true,
        "fixed66_replay_consumed" => true,
        "independent_c7_4_artifacts_validated" => true,
        "independent_c7_4_typed_occurrence_extraction_replayed" => true,
        "runtime_source_bindings_replayed" => true,
        "archived_c7_source_closure_validated" =>
            result.archived_c7_source_closure_validated,
        "candidate_membership_joins_replayed" => true,
        "complete_c6_inputs_consumed" => true,
        "recorded_runtime_attestations_validated" =>
            result.recorded_runtime_attestations_validated,
        "multiplicity_free_scope_enforced" =>
            result.multiplicity_free_scope_enforced,
        "canonical_n_recomputed" => true,
        "complete_minimizer_fibres_recomputed" =>
            result.complete_minimizer_fibres_recomputed,
        "character_matrices_recomputed" =>
            result.character_matrices_recomputed,
        "saturated_left_kernel_completeness_proven" =>
            result.saturated_left_kernel_completeness_proven,
        "exact_invariant_vectors_recomputed" =>
            result.exact_invariant_vectors_recomputed,
        "complete_sp2_envelopes_reminted" =>
            result.complete_sp2_envelopes_reminted,
        "independent_c7_assurance_established" =>
            result.independent_c7_assurance_established,
        "independent_c7_manifests_replayed" => true,
        "independent_layer70_implementation" => true,
        "independent_layer70_execution_observed" => true,
        "category_algebra_recomputed" => result.category_algebra_recomputed,
        "multiplicity_bearing_equivalence_v2_established" => false,
        "solution_family_exhaustion_computed" => false,
        "solution_set_orbit_partition_computed" => false,
        "global_braiding_enumeration_computed" => false,
        "global_quotient_computed" => false,
        "c8_computed" => false,
        "category_uniqueness_established" =>
            result.category_uniqueness_established,
        "released_category_identity_membership_established" => false,
        "current_canon_membership_established" => false,
        "complete_terminal_profile_replay" =>
            result.complete_terminal_profile_replay,
        "independent_full_release_closure" =>
            result.independent_full_release_closure,
        "complete_authority_acceptance_closure" => false,
        "complete_execution_influence_closure" => false,
        "exact_source_byte_closure" => false,
        "complete_artifact_occurrence_release_closure" => false,
        "portable_package_complete" => false,
        "out_of_package_trust_selected" => false,
        "fresh_release_replay_complete" => false,
        "scientific_authority" => result.scientific_authority,
        "category_identity_authority" => false,
        "equivalence_authority" => false,
        "admission_authority" => false,
        "current_view_authority" => false,
        "released_authority" => false,
        "release_authority" => result.release_authority,
        "writer_authority" => false,
        "product_authority" => false,
        "external_union_authority" => false,
        "genesis_authority" => false,
    )
    document = Dict{String,Any}(
        "schema" => RECEIPT_SCHEMA,
        "canonicalizer" => "autotqft-exact-json@v1",
        "digest_algorithm" => "sha256",
        "receipt_id" => _RECEIPT_PREFIX * _sha256(
            IR.canonical_stream_bytes(Any[_RECEIPT_TAG, body])),
        "body" => body,
    )
    validate_layer70_receipt(document)
end

function validate_layer70_receipt(document)
    object = _require_keys(
        document,
        ("schema", "canonicalizer", "digest_algorithm", "receipt_id", "body"),
        "layer-70 receipt")
    object["schema"] == RECEIPT_SCHEMA &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" ||
        _reject("layer-70 receipt header changed")
    body = _require_keys(
        object["body"], _RECEIPT_BODY_FIELDS, "layer-70 receipt body")
    object["receipt_id"] == _RECEIPT_PREFIX * _sha256(
        IR.canonical_stream_bytes(Any[_RECEIPT_TAG, body])) ||
        _reject("layer-70 receipt ID does not bind its complete body")
    body["activation"] == "local-independent-layer-replay-candidate" &&
        body["authority"] ==
            "independent_70_profile_subset_replay_no_scientific_or_release_authority" &&
        body["terminal_manifest"] == L37._terminal_manifest_reference() &&
        body["terminal_root"] == L37._terminal_root_reference() &&
        body["terminal_profile_registry"] ==
            L37._terminal_registry_reference() &&
        body["layer70_profile_registry_id"] == LAYER70_PROFILE_REGISTRY_ID &&
        body["terminal_profile_count"] == 85 &&
        body["layer_profile_count"] == 70 &&
        body["excluded_terminal_profile_count"] == 15 &&
        body["physical_artifact_count"] == 1015 &&
        body["physical_occurrence_count"] == 6639 &&
        body["layer_artifact_count"] == 983 &&
        body["layer_occurrence_count"] == 2966 ||
        _reject("layer-70 receipt changed its fixed terminal scope")
    body["layer_profiles"] == sort(collect(_LAYER70_SCHEMAS)) ||
        _reject("layer-70 receipt changed its explicit profile set")
    excluded = body["excluded_terminal_profiles"]
    excluded isa AbstractVector && length(excluded) == 15 &&
        excluded == sort(unique(String.(excluded))) &&
        isempty(intersect(Set(String.(excluded)), _LAYER70_SCHEMAS)) ||
        _reject("layer-70 receipt changed its excluded profile set")
    artifact_ids = body["layer_artifact_ids"]
    artifact_ids isa AbstractVector && length(artifact_ids) == 983 &&
        artifact_ids == sort(unique(String.(artifact_ids))) ||
        _reject("layer-70 receipt artifact set is not canonical and complete")
    rows = body["layer_dependency_occurrences"]
    rows isa AbstractVector && length(rows) == 2966 ||
        _reject("layer-70 receipt occurrence set changed cardinality")
    keys = Tuple{String,String,String,String}[]
    for row in rows
        item = _require_keys(row, (
            "dependent_artifact_id", "occurrence", "role",
            "dependency_artifact_id"), "layer-70 receipt occurrence")
        push!(keys, (
            String(item["dependent_artifact_id"]), String(item["occurrence"]),
            String(item["role"]), String(item["dependency_artifact_id"])))
    end
    keys == sort(unique(keys)) ||
        _reject("layer-70 receipt occurrences are not a canonical set")
    for field in (
            "all_terminal_bytes_hash_checked", "generic_terminal_graph_validated",
            "fixed66_replay_consumed", "independent_c7_4_artifacts_validated",
            "independent_c7_4_typed_occurrence_extraction_replayed",
            "runtime_source_bindings_replayed",
            "archived_c7_source_closure_validated",
            "candidate_membership_joins_replayed", "complete_c6_inputs_consumed",
            "recorded_runtime_attestations_validated",
            "multiplicity_free_scope_enforced", "canonical_n_recomputed",
            "complete_minimizer_fibres_recomputed",
            "character_matrices_recomputed",
            "saturated_left_kernel_completeness_proven",
            "exact_invariant_vectors_recomputed",
            "complete_sp2_envelopes_reminted",
            "independent_c7_assurance_established",
            "independent_c7_manifests_replayed",
            "independent_layer70_implementation",
            "independent_layer70_execution_observed")
        body[field] === true ||
            _reject("layer-70 receipt omitted positive scoped evidence")
    end
    for field in (
            "category_algebra_recomputed",
            "multiplicity_bearing_equivalence_v2_established",
            "solution_family_exhaustion_computed",
            "solution_set_orbit_partition_computed",
            "global_braiding_enumeration_computed", "global_quotient_computed",
            "c8_computed", "category_uniqueness_established",
            "released_category_identity_membership_established",
            "current_canon_membership_established",
            "complete_terminal_profile_replay", "independent_full_release_closure",
            "complete_authority_acceptance_closure",
            "complete_execution_influence_closure", "exact_source_byte_closure",
            "complete_artifact_occurrence_release_closure",
            "portable_package_complete", "out_of_package_trust_selected",
            "fresh_release_replay_complete", "scientific_authority",
            "category_identity_authority", "equivalence_authority",
            "admission_authority", "current_view_authority",
            "released_authority", "release_authority", "writer_authority",
            "product_authority", "external_union_authority",
            "genesis_authority")
        body[field] === false ||
            _reject("layer-70 receipt crossed its scientific or authority boundary")
    end
    object
end

"""Replay the first 70 profiles inside the fixed 85-profile terminal archive."""
function replay_terminal_layer70(
        archive_directory::AbstractString,
        manifest_id::AbstractString=TERMINAL_MANIFEST_ID)
    predecessor = try
        L66.replay_terminal_layer66(archive_directory, manifest_id)
    catch error
        _reject("fixed layer-66 predecessor replay failed: " *
                sprint(showerror, error))
    end
    predecessor.layer_profile_count == 66 ||
        _reject("layer-66 predecessor profile scope changed")

    archive = try
        IR._assert_real_directory(archive_directory, "archive directory")
    catch error
        _reject("archive directory is unavailable: " * sprint(showerror, error))
    end
    objects_directory = IR._assert_real_directory(
        joinpath(archive, "objects"), "archive objects directory")
    roots_directory = IR._assert_real_directory(
        joinpath(archive, "roots"), "archive roots directory")
    manifest_name = IR.archive_address_filename(
        "manifest", manifest_id, ".json")
    manifest_raw = IR._read_regular_file(
        joinpath(roots_directory, manifest_name), "archive manifest root")
    manifest = try
        IR.validate_closure_manifest(IR.parse_exact_json_bytes(manifest_raw))
    catch error
        _reject("terminal manifest failed exact validation: " *
                sprint(showerror, error))
    end
    manifest["manifest_id"] == manifest_id ||
        _reject("archive root path and terminal manifest differ")
    references = Dict(
        String(reference["artifact_id"]) => Dict{String,Any}(reference)
        for reference in manifest["body"]["artifact_index"])
    bytes_by_id = Dict{String,Vector{UInt8}}()
    for artifact_id in sort(collect(keys(references)))
        reference = references[artifact_id]
        name = IR.archive_address_filename("artifact", artifact_id, ".bin")
        raw = IR._read_regular_file(
            joinpath(objects_directory, name), "archived artifact")
        try
            IR._reference_matches_bytes(reference, raw, "archived artifact")
        catch error
            _reject("archived artifact bytes differ from their reference: " *
                    sprint(showerror, error))
        end
        bytes_by_id[artifact_id] = raw
    end

    registry_reference = manifest["body"]["profile_registry"]
    registry_id = String(registry_reference["artifact_id"])
    registry_id == TERMINAL_PROFILE_REGISTRY_ID ||
        _reject("terminal manifest selected another profile registry")
    predecessor.manifest_id == manifest_id &&
        predecessor.terminal_profile_registry_id == registry_id &&
        predecessor.physical_artifact_count == length(references) &&
        predecessor.physical_occurrence_count ==
            length(manifest["body"]["dependency_occurrences"]) ||
        _reject("layer-66 predecessor selected another terminal root")
    registry = validate_layer70_registry(
        IR.parse_exact_json_bytes(bytes_by_id[registry_id]))
    registry["registry_id"] == registry_id ||
        _reject("terminal registry outer address changed")
    descriptors = IR._descriptor_map(registry)
    layer_profiles = sort(collect(_LAYER70_SCHEMAS))
    excluded_profiles = sort(collect(
        setdiff(Set(keys(descriptors)), _LAYER70_SCHEMAS)))

    documents = Dict{String,Any}()
    extracted_new = IR.DependencyOccurrence[]
    new_artifact_ids = String[]
    for artifact_id in sort(collect(keys(references)))
        artifact_id == registry_id && continue
        reference = references[artifact_id]
        schema = String(reference["artifact_schema"])
        schema in _NEW_SCHEMAS || continue
        push!(new_artifact_ids, artifact_id)
        raw = bytes_by_id[artifact_id]
        document = try
            IR.parse_exact_json_bytes(raw)
        catch error
            _reject("independent C7 artifact is not canonical exact JSON: " *
                    sprint(showerror, error))
        end
        validated_document, occurrences = _validate_new_artifact(
            schema, document, artifact_id, raw)
        try
            IR._validate_embedded_reference_bindings(
                validated_document, references)
        catch error
            _reject("independent C7 embedded reference binding failed: " *
                    sprint(showerror, error))
        end
        documents[artifact_id] = validated_document
        rules = IR._profile_rules(descriptors[schema])
        seen = Set{String}()
        for occurrence in occurrences
            occurrence.dependent_artifact_id == artifact_id ||
                _reject("independent C7 profile emitted another artifact ID")
            occursin(IR._OCCURRENCE_RE, occurrence.occurrence) ||
                _reject("independent C7 profile emitted an invalid occurrence key")
            occurrence.occurrence in seen &&
                _reject("independent C7 profile repeated an occurrence key")
            push!(seen, occurrence.occurrence)
            targets = get(rules, occurrence.role, nothing)
            targets === nothing &&
                _reject("independent C7 profile emitted an unregistered role")
            target = get(references, occurrence.dependency_artifact_id, nothing)
            target === nothing &&
                _reject("independent C7 occurrence target has no exact bytes")
            target["artifact_schema"] in targets ||
                _reject("independent C7 occurrence target has the wrong profile")
            push!(extracted_new, occurrence)
        end
    end
    _validate_new_joins(references, bytes_by_id, documents)

    layer_artifact_ids = sort(vcat(
        copy(predecessor.layer_artifact_ids), new_artifact_ids))
    length(layer_artifact_ids) == length(unique(layer_artifact_ids)) ||
        _reject("layer-70 artifact union contains a duplicate")
    extracted = vcat(copy(predecessor.layer_occurrences), extracted_new)
    sort!(extracted; by=_edge_key)
    declared = IR.DependencyOccurrence[]
    for edge in manifest["body"]["dependency_occurrences"]
        dependent = String(edge["dependent_artifact_id"])
        reference = references[dependent]
        String(reference["artifact_schema"]) in _LAYER70_SCHEMAS || continue
        push!(declared, IR.DependencyOccurrence(
            dependent, String(edge["occurrence"]), String(edge["role"]),
            String(edge["dependency_artifact_id"])))
    end
    extracted == declared ||
        _reject("terminal manifest differs from layer-70 extracted occurrences")
    length(new_artifact_ids) == 10 && length(extracted_new) == 414 ||
        _reject("four independent C7 profiles changed artifact/occurrence surface")
    expected_layer_artifact_ids = sort(String[
        artifact_id for (artifact_id, reference) in references
        if String(reference["artifact_schema"]) in _LAYER70_SCHEMAS])
    length(layer_profiles) == 70 && length(excluded_profiles) == 15 &&
        layer_artifact_ids == expected_layer_artifact_ids ||
        _reject("layer-70 terminal profile/artifact projection changed")

    Layer70ReplayResult(
        manifest_id, registry_id, 70, length(registry["body"]["profiles"]) - 70,
        length(references), length(manifest["body"]["dependency_occurrences"]),
        length(layer_artifact_ids), length(extracted), layer_profiles,
        excluded_profiles, layer_artifact_ids, extracted,
        true, true, true, true, true, true, true, true, true,
        false, false, false, false, false, false)
end

end # module ScalarA1ReleaseIndependentLayer70Replay
