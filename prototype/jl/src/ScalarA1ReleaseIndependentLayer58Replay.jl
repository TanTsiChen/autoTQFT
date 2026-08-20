"""Independent 49-to-58 profile replay for the scalar/A1 release graph.

This additive reader leaves the historical layer-49 replay unchanged.  It
recompiles the nine native N/context descriptors, validates their exact bytes
and dependency occurrences, independently checks the complete based-ring
axioms, reconstructs the canonical based ring, checks the finite Aut(N) action
as a complete group action, and replays the subject/relation/admission and
resolved F/R claim joins.

The archived records say that LRAT/E3 and F/R category-algebra computations
were completed upstream.  This module validates those retained statements and
their exact bindings; it does not replay the LRAT files, pentagon, hexagon,
C6, or C7 kernels.  It grants no scientific, equivalence, admission, release,
writer, database, external-union, or genesis authority.
"""
module ScalarA1ReleaseIndependentLayer58Replay

import SHA

include(joinpath(@__DIR__, "ScalarA1ReleaseIndependentLayer49Replay.jl"))
using .ScalarA1ReleaseIndependentLayer49Replay

const L49 = ScalarA1ReleaseIndependentLayer49Replay
const L37 = L49.L37
const IR = L49.IR
const CI = L49.CI

export Layer58ReplayRejected, Layer58ReplayResult,
       validate_layer58_registry, replay_terminal_layer58,
       layer58_receipt, validate_layer58_receipt,
       LAYER58_PROFILE_REGISTRY_ID, TERMINAL_PROFILE_REGISTRY_ID,
       TERMINAL_MANIFEST_ID

const TERMINAL_MANIFEST_ID = L49.TERMINAL_MANIFEST_ID
const TERMINAL_PROFILE_REGISTRY_ID = L49.TERMINAL_PROFILE_REGISTRY_ID
const TERMINAL_ROOT_ID = L49.TERMINAL_ROOT_ID
const LAYER49_PROFILE_REGISTRY_ID = L49.LAYER49_PROFILE_REGISTRY_ID
const LAYER58_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "9280a66ba9feb8dbff246a05b6dbed6d6601d63b8a513878b8e613d87c91425a"

const RECEIPT_SCHEMA =
    "scalar-a1-release-independent-layer58-replay@v1-candidate"
const _RECEIPT_TAG =
    "autotqft-scalar-a1-release-independent-layer58-replay@v1"
const _RECEIPT_PREFIX =
    "scalar-a1-release-independent-layer58-replay-sha256-"

const SUBJECT_RECORD_SCHEMA =
    "scientific-subject-resolution-record@v1-candidate"
const RELATION_RECORD_SCHEMA =
    "scientific-artifact-relation-record@v1-candidate"
const EQUIVALENCE_CONTEXT_SCHEMA =
    "atlas-based-ring-equivalence-context@v1-candidate"
const ADMISSION_RECEIPT_SCHEMA =
    "scientific-record-admission-receipt@v1-candidate"
const ADMISSION_MANIFEST_SCHEMA =
    "scientific-record-admission-manifest@v1-candidate"
const N_SUPPORT_SCHEMA = "atlas-native-compact-n-support@v1-candidate"
const CONTEXT_SUPPORT_SCHEMA =
    "atlas-native-compact-equivalence-context@v1-candidate"
const CLAIM_VALIDATION_SCHEMA =
    "scientific-cr1-resolved-claim-validation@v1-candidate"
const RUNTIME_SCHEMA = "atlas-native-n-context-claim-runtime@v1-candidate"

const _NEW_SCHEMAS = Set((
    SUBJECT_RECORD_SCHEMA, RELATION_RECORD_SCHEMA,
    EQUIVALENCE_CONTEXT_SCHEMA, ADMISSION_RECEIPT_SCHEMA,
    ADMISSION_MANIFEST_SCHEMA, N_SUPPORT_SCHEMA, CONTEXT_SUPPORT_SCHEMA,
    CLAIM_VALIDATION_SCHEMA, RUNTIME_SCHEMA,
))
const _LAYER58_SCHEMAS = union(copy(L49._LAYER49_SCHEMAS), _NEW_SCHEMAS)

const _SOURCE_PROFILES = L49._SOURCE_PROFILES
const _NO_AUTHORITY_FIELDS = (
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority",
    "current_view_authority", "released_authority", "writer_authority",
    "product_authority",
)

const _RUNTIME_AUTHORITY =
    "source_bound_native_n_context_claim_validation_no_admission_no_writer"
const _N_SUPPORT_AUTHORITY =
    "native_compact_admitted_based_ring_subject_no_category_claim"
const _CONTEXT_SUPPORT_AUTHORITY =
    "native_compact_complete_equivalence_context_no_category_identity"
const _CLAIM_VALIDATION_AUTHORITY =
    "assured_primary_claim_native_context_validation_no_admission"
const _CANDIDATE_AUTHORITY =
    "release_candidate_only_no_admission_no_writer_no_product_authority"

const _RUNTIME_PREFIX = "atlas-native-n-context-runtime-sha256-"
const _RUNTIME_TAG = "autotqft-atlas-native-n-context-runtime@v1"
const _N_SUPPORT_PREFIX = "atlas-native-n-support-sha256-"
const _N_SUPPORT_TAG = "autotqft-atlas-native-n-support@v1"
const _CONTEXT_SUPPORT_PREFIX = "atlas-native-context-support-sha256-"
const _CONTEXT_SUPPORT_TAG = "autotqft-atlas-native-context-support@v1"
const _CLAIM_VALIDATION_PREFIX = "cr1-resolved-claim-validation-sha256-"
const _CLAIM_VALIDATION_TAG = "autotqft-cr1-resolved-claim-validation@v1"

const _SUBJECT_DOMAIN =
    "autotqft.atlas.support.subject-resolution@candidate-v1"
const _RELATION_DOMAIN =
    "autotqft.atlas.support.artifact-relation@candidate-v1"
const _CONTEXT_DOMAIN =
    "autotqft.atlas.equivalence-context.based-ring@legacy-pullback-complete-aut-v1"
const _RECEIPT_DOMAIN =
    "autotqft.atlas.admission.record-receipt@candidate-v1"
const _MANIFEST_DOMAIN =
    "autotqft.atlas.admission.record-manifest@candidate-v1"
const _ASSURANCE_DOMAIN = "autotqft.atlas.assurance.successor@candidate-v1"
const _PACKAGE_DOMAIN =
    "autotqft.evidence-package.based-ring-canonicalization@candidate-v1"
const _CANONICAL_DOMAIN =
    "autotqft.atlas.canonicalization-proposition.based-ring@unit-duality-layout-lexmin-v1"
const _N_VALIDITY_DOMAIN =
    "autotqft.atlas.validity-proposition.n@based-ring-v2-no-subject"
const _E3_DOMAIN = "autotqft.atlas.scientific-evidence-replay@v1"
const _ATLAS_RUNTIME_DOMAIN = "autotqft.atlas.runtime-contract@candidate-v1"
const _ATLAS_RUNTIME_ID =
    "RC2-sha256-31a80640359fc5246b15ee18ab08dbd887465fbc98fa3515d60a0ba4359e2188"

const _SUBJECT_BODY_SCHEMA =
    "scientific-subject-resolution-record-body@v1"
const _RELATION_BODY_SCHEMA =
    "scientific-artifact-relation-record-body@v1"
const _CONTEXT_BODY_SCHEMA = "based-ring-equivalence-context@candidate-v1"
const _RECEIPT_BODY_SCHEMA =
    "scientific-record-admission-receipt-body@v1"
const _MANIFEST_BODY_SCHEMA =
    "scientific-record-admission-manifest-body@v1"
const _ASSURANCE_BODY_SCHEMA =
    "scientific-successor-assurance-bundle-body@v1"
const _PACKAGE_BODY_SCHEMA =
    "based-ring-canonicalization-evidence-package-body@v1"
const _CANONICAL_BODY_SCHEMA =
    "based-ring-canonical-identity-proposition@candidate-v1"
const _N_VALIDITY_BODY_SCHEMA =
    "atlas-n-based-ring-validity-proposition@v2-candidate"
const _E3_BODY_SCHEMA = "based-ring-canonical-e3-replay-result@candidate-v1"
const _ATLAS_RUNTIME_BODY_SCHEMA = "scientific-runtime-contract-body@v1"

const _CANONICAL_RULESET = "unit-duality-layout-lexmin@v1"
const _E3_ROUTE = "lrat-certificate-e3@candidate-v1"
const _E3_PROFILE = "independent-python-julia-lrat-replay@proposal-v1"
const _AUT_REPRESENTATION =
    "complete-canonical-label-image-permutations@v1"
const _CONTEXT_SELECTOR = "legacy-exhaustive-primary@v1"

const _CONTEXT_COMPATIBILITY_SCHEMA =
    "atlas-receipt-backed-c7-context-compatibility-input@v1"
const _CLAIM_KEY_INPUT_SCHEMA =
    "atlas-successor-claim-key-compatibility-input@v1"
const _N_PARENT_INPUT_SCHEMA =
    "atlas-successor-n-parent-claim-compatibility-input@v1"
const _CONTEXT_COMPATIBILITY_SCOPE = L37.CONTEXT_COMPATIBILITY_SCOPE
const _CLAIM_COMPATIBILITY_SCOPE = L37.CLAIM_COMPATIBILITY_SCOPE

struct Layer58ReplayRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::Layer58ReplayRejected) =
    print(io, error.message)

struct Layer58ReplayResult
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
    complete_terminal_profile_replay::Bool
    n_based_ring_mathematics_recomputed::Bool
    canonical_based_ring_recomputed::Bool
    complete_aut_n_action_recomputed::Bool
    e3_certificate_replayed::Bool
    f_r_category_algebra_recomputed::Bool
    independent_full_release_closure::Bool
    scientific_authority::Bool
    release_authority::Bool
end

_reject(message) = throw(Layer58ReplayRejected(String(message)))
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
            _reject(label * " crossed " * field)
    end
    nothing
end

function _document_id(prefix, tag, body)
    String(prefix) * _sha256(IR.canonical_stream_bytes(Any[String(tag), body]))
end

function _identity(identity, domain, namespace, payload_schema, label)
    try
        CI.validate_identity(
            identity; expected_domain = domain,
            expected_namespace = namespace)
    catch error
        _reject(label * " identity envelope is invalid: " *
                sprint(showerror, error))
    end
    get(identity["payload"], "schema", nothing) == payload_schema ||
        _reject(label * " has the wrong payload profile")
    identity
end

function _identity_reference(reference, label)
    object = _require_keys(
        reference, ("schema", "id", "canonical_identity"), label)
    object["schema"] == IR.IDENTITY_REFERENCE_SCHEMA ||
        _reject(label * " has the wrong identity-reference schema")
    identity = object["canonical_identity"]
    try
        CI.validate_identity(identity)
    catch error
        _reject(label * " contains an invalid identity: " *
                sprint(showerror, error))
    end
    object["id"] == identity["id"] ||
        _reject(label * " address differs from its identity")
    identity
end

function _identity_ref(identity)
    try
        CI.validate_identity(identity)
    catch error
        _reject("cannot reference an invalid identity: " * sprint(showerror, error))
    end
    Dict{String,Any}(
        "schema" => IR.IDENTITY_REFERENCE_SCHEMA,
        "id" => identity["id"],
        "canonical_identity" => _copy_exact(identity),
    )
end

function _same_exact(left, right, label)
    IR.canonical_stream_bytes(left) == IR.canonical_stream_bytes(right) ||
        _reject(label * " differs in exact canonical bytes")
    nothing
end

function _artifact_reference(artifact_id, artifact_schema, raw;
                             media_type = "application/json")
    L49._artifact_reference(
        artifact_id, artifact_schema, raw; media_type = media_type)
end

function _require_reference(reference, expected, label;
                            media_type = "application/json")
    L49._require_reference(
        reference, expected, label; media_type = media_type)
end

function _occurrence(artifact_id, role, occurrence, reference)
    IR.DependencyOccurrence(
        String(artifact_id), String(occurrence), String(role),
        String(reference["artifact_id"]))
end

function _descriptor(schema, identity_profile, rules)
    L49._descriptor(
        schema, identity_profile, rules,
        "fixed-native-n-context-claim-occurrences@v1")
end

function _new_descriptors()
    Dict{String,Any}(
        SUBJECT_RECORD_SCHEMA => _descriptor(
            SUBJECT_RECORD_SCHEMA, "atlas-subject-record-exact-identity@v1", (
                ("based_ring_subject", (L37.BASED_RING_IDENTITY_SCHEMA,)),
                ("logical_n", (L49.N_LOGICAL_SCHEMA,)),
            )),
        RELATION_RECORD_SCHEMA => _descriptor(
            RELATION_RECORD_SCHEMA, "atlas-relation-record-exact-identity@v1", (
                ("based_ring_subject", (L37.BASED_RING_IDENTITY_SCHEMA,)),
                ("equivalence_context", (EQUIVALENCE_CONTEXT_SCHEMA,)),
                ("logical_n", (L49.N_LOGICAL_SCHEMA,)),
                ("n_subject_support", (SUBJECT_RECORD_SCHEMA,)),
            )),
        EQUIVALENCE_CONTEXT_SCHEMA => _descriptor(
            EQUIVALENCE_CONTEXT_SCHEMA,
            "atlas-equivalence-context-exact-identity@v1", (
                ("logical_n", (L49.N_LOGICAL_SCHEMA,)),
            )),
        ADMISSION_RECEIPT_SCHEMA => _descriptor(
            ADMISSION_RECEIPT_SCHEMA,
            "atlas-candidate-admission-receipt-exact-identity@v1", (
                ("admitted_record", (
                    RELATION_RECORD_SCHEMA, SUBJECT_RECORD_SCHEMA)),
            )),
        ADMISSION_MANIFEST_SCHEMA => _descriptor(
            ADMISSION_MANIFEST_SCHEMA,
            "atlas-candidate-admission-manifest-exact-identity@v1", (
                ("admission_receipt", (ADMISSION_RECEIPT_SCHEMA,)),
            )),
        N_SUPPORT_SCHEMA => _descriptor(
            N_SUPPORT_SCHEMA, "native-compact-n-support-content-address@v1", (
                ("based_ring_subject", (L37.BASED_RING_IDENTITY_SCHEMA,)),
                ("logical_n", (L49.N_LOGICAL_SCHEMA,)),
                ("n_subject_record", (SUBJECT_RECORD_SCHEMA,)),
                ("native_runtime", (RUNTIME_SCHEMA,)),
                ("subject_admission_manifest", (ADMISSION_MANIFEST_SCHEMA,)),
                ("subject_admission_receipt", (ADMISSION_RECEIPT_SCHEMA,)),
            )),
        CONTEXT_SUPPORT_SCHEMA => _descriptor(
            CONTEXT_SUPPORT_SCHEMA,
            "native-compact-equivalence-context-content-address@v1", (
                ("context_admission_manifest", (ADMISSION_MANIFEST_SCHEMA,)),
                ("context_relation_admission_receipt", (
                    ADMISSION_RECEIPT_SCHEMA,)),
                ("context_relation_record", (RELATION_RECORD_SCHEMA,)),
                ("equivalence_context", (EQUIVALENCE_CONTEXT_SCHEMA,)),
                ("native_n_support", (N_SUPPORT_SCHEMA,)),
                ("native_runtime", (RUNTIME_SCHEMA,)),
            )),
        CLAIM_VALIDATION_SCHEMA => _descriptor(
            CLAIM_VALIDATION_SCHEMA,
            "resolved-claim-validation-content-address@v1", (
                ("c6_assurance", (L49.ASSURANCE_SCHEMA,)),
                ("fusion_claim_validation", (CLAIM_VALIDATION_SCHEMA,)),
                ("native_equivalence_context", (CONTEXT_SUPPORT_SCHEMA,)),
                ("native_n_support", (N_SUPPORT_SCHEMA,)),
                ("native_runtime", (RUNTIME_SCHEMA,)),
                ("primary_claim", (L37.CLAIM_SCHEMA,)),
                ("semantic_subject", (L37.SEMANTIC_SUBJECT_SCHEMA,)),
            )),
        RUNTIME_SCHEMA => _descriptor(
            RUNTIME_SCHEMA, "native-n-context-runtime-content-address@v1", (
                ("base_assurance_runtime", (L49.ASSURANCE_RUNTIME_SCHEMA,)),
                ("effective_component_registry", ("json-document-source@v1",)),
                ("native_profile_component", _SOURCE_PROFILES),
            )),
    )
end

function _layer49_projection(registry)
    projected = _copy_exact(registry)
    projected["body"]["profiles"] = [
        row for row in projected["body"]["profiles"]
        if row["artifact_schema"] in L49._LAYER49_SCHEMAS]
    projected["registry_id"] = LAYER49_PROFILE_REGISTRY_ID
    L49.validate_layer49_registry(projected)
end

function validate_layer58_registry(registry;
                                   allow_terminal_superset::Bool = true)
    try
        IR.validate_profile_registry(registry)
    catch error
        _reject("profile registry failed generic exact validation: " *
                sprint(showerror, error))
    end
    registry_id = String(registry["registry_id"])
    if registry_id == LAYER58_PROFILE_REGISTRY_ID
        nothing
    elseif allow_terminal_superset && registry_id == TERMINAL_PROFILE_REGISTRY_ID
        nothing
    else
        _reject("layer-58 replay received an unbound registry")
    end
    _layer49_projection(registry)
    descriptors = IR._descriptor_map(registry)
    expected = _new_descriptors()
    for schema in sort(collect(_NEW_SCHEMAS))
        get(descriptors, schema, nothing) == expected[schema] ||
            _reject("native N/context descriptor changed for " * schema)
    end
    if registry_id == LAYER58_PROFILE_REGISTRY_ID
        Set(keys(descriptors)) == _LAYER58_SCHEMAS ||
            _reject("native layer-58 registry has an extra profile")
    end
    registry
end

function _n_coordinates(logical_n)
    L49._validate_n_logical(logical_n)
    payload = logical_n["payload"]
    labels = String.(payload["basis_labels"])
    rank = length(labels)
    positions = Dict(label => index for (index, label) in enumerate(labels))
    unit = get(positions, String(payload["unit_label"]), nothing)
    unit === nothing && _reject("logical N unit is absent")
    dual = Int[]
    for label in payload["dual_labels"]
        index = get(positions, String(label), nothing)
        index === nothing && _reject("logical N dual leaves the label set")
        push!(dual, index)
    end
    coefficients = BigInt[BigInt(value) for value in payload["coefficients"]]
    n(a, b, c) = coefficients[(a - 1) * rank^2 + (b - 1) * rank + c]
    labels, rank, unit::Int, dual, n
end

"""Independently check every BasedRingProfile@v1 predicate in exact integers."""
function _validate_n_mathematics(logical_n)
    _labels, rank, unit, dual, n = _n_coordinates(logical_n)
    for a in 1:rank, c in 1:rank
        wanted = a == c ? BigInt(1) : BigInt(0)
        n(unit, a, c) == wanted && n(a, unit, c) == wanted ||
            _reject("logical N fails an exact unit equation")
    end
    dual[unit] == unit || _reject("logical N dual does not fix the unit")
    for a in 1:rank
        dual[dual[a]] == a ||
            _reject("logical N dual is not an involution")
        for b in 1:rank
            n(a, b, unit) == (b == dual[a] ? 1 : 0) ||
                _reject("logical N fails simple-unit pairing")
        end
    end
    for a in 1:rank, b in 1:rank, c in 1:rank, d in 1:rank
        lhs = sum(n(a, b, e) * n(e, c, d) for e in 1:rank;
                  init = BigInt(0))
        rhs = sum(n(b, c, e) * n(a, e, d) for e in 1:rank;
                  init = BigInt(0))
        lhs == rhs || _reject("logical N fails exact associativity")
    end
    for a in 1:rank, b in 1:rank, c in 1:rank
        value = n(a, b, c)
        value == n(dual[b], dual[a], dual[c]) ||
            _reject("logical N fails the dual anti-involution")
        value == n(dual[a], c, b) && value == n(c, dual[b], a) ||
            _reject("logical N fails exact Frobenius reciprocity")
    end
    logical_n
end

function _canonical_from_n(logical_n)
    labels, rank, unit, _dual, n = _n_coordinates(logical_n)
    rows = Any[]
    for a in 1:rank, b in 1:rank, c in 1:rank
        value = n(a, b, c)
        iszero(value) || push!(rows, Any[labels[a], labels[b], labels[c], value])
    end
    L37._canonical_based_ring(labels, labels[unit], rows)
end

function _validate_atlas_runtime(identity)
    _identity(
        identity, _ATLAS_RUNTIME_DOMAIN, "RC", _ATLAS_RUNTIME_BODY_SCHEMA,
        "Atlas Runtime-v1")
    identity["id"] == _ATLAS_RUNTIME_ID ||
        _reject("Atlas Runtime-v1 differs from the fixed admitted runtime")
    payload = _require_keys(identity["payload"], (
        "schema", "runtime_contract_registry", "contract",
        "released_authority", "product_authority"),
        "Atlas Runtime-v1 payload")
    payload["released_authority"] === false &&
        payload["product_authority"] === false ||
        _reject("Atlas Runtime-v1 crossed authority")
    registry = _require_keys(payload["runtime_contract_registry"], (
        "schema", "contract_version", "semantic_sha256"),
        "Atlas Runtime-v1 registry binding")
    registry == Dict{String,Any}(
        "schema" => "atlas-runtime-contract@v1-candidate",
        "contract_version" =>
            "autotqft-atlas-runtime@transaction-validation-session-candidate-6",
        "semantic_sha256" =>
            "2eda5b1b7b70255751abc9634ce4f1cd89519311b6aecf7d91adc30a736aab97",
    ) || _reject("Atlas Runtime-v1 registry binding changed")
    contract = _require_dict(payload["contract"], "Atlas Runtime-v1 contract")
    get(contract, "schema", nothing) == "atlas-runtime-contract@v1-candidate" &&
        get(contract, "contract_version", nothing) ==
            "autotqft-atlas-runtime@transaction-validation-session-candidate-6" &&
        get(contract, "activation", nothing) == "release-candidate" &&
        get(contract, "authority", nothing) ==
            "runtime_binding_only_no_admission_no_writer_no_product" &&
        get(contract, "product_authority", nothing) === false ||
        _reject("Atlas Runtime-v1 fixed boundary changed")
    identity
end

function _validate_component_identity(identity, role, scope;
                                      runtime_v19::Bool = false)
    expected_domain = runtime_v19 ?
        "autotqft.validator-component@atlas-effective-candidate-v19" :
        "autotqft.validator-component@atlas-effective-candidate-v13"
    expected_schema = runtime_v19 ?
        "atlas-effective-validator-component-body@v3" :
        "atlas-effective-validator-component-body@v1"
    _identity(identity, expected_domain, "VC", expected_schema,
              "validator component")
    payload = _require_keys(identity["payload"], (
        "schema", "effective_registry", "source_registry", "role", "scope",
        "implementation_id", "component", "released_authority",
        "product_authority"), "validator component payload")
    payload["role"] == role && payload["scope"] == scope &&
        payload["released_authority"] === false &&
        payload["product_authority"] === false ||
        _reject("validator component changed role, scope, or authority")
    implementation = payload["implementation_id"]
    implementation isa AbstractString &&
        occursin(r"\A[0-9a-f]{64}\z", String(implementation)) ||
        _reject("validator component implementation ID is invalid")
    component = _require_dict(payload["component"], "validator component")
    get(component, "role", nothing) == role &&
        get(component, "unsupported_scope_semantics", nothing) == "fail_closed" &&
        scope in get(component, "supported_scopes", Any[]) ||
        _reject("validator component implementation changed scope")
    identity
end

function _runtime_component_map(runtime_identity)
    _validate_atlas_runtime(runtime_identity)
    rows = runtime_identity["payload"]["contract"]["required_component_scopes"]
    rows isa AbstractVector ||
        _reject("Atlas Runtime-v1 component scopes are not an array")
    result = Dict{Tuple{String,String},Any}()
    for row in rows
        item = _require_keys(
            row, ("role", "scope", "component"),
            "Atlas Runtime-v1 component scope")
        role = String(item["role"])
        scope = String(item["scope"])
        key = (role, scope)
        haskey(result, key) &&
            _reject("Atlas Runtime-v1 repeats a component scope")
        _validate_component_identity(item["component"], role, scope)
        result[key] = item["component"]
    end
    length(result) == 9 ||
        _reject("Atlas Runtime-v1 changed its nine required component scopes")
    result
end

function _validate_component_rows(rows, runtime_identity, expected, label)
    rows isa AbstractVector && length(rows) == length(expected) ||
        _reject(label * " changed its component accounting")
    runtime_components = _runtime_component_map(runtime_identity)
    for (row, key) in zip(rows, expected)
        item = _require_keys(row, ("role", "scope", "component"),
                             label * " component binding")
        (String(item["role"]), String(item["scope"])) == key ||
            _reject(label * " component role/scope order changed")
        component = _identity_reference(
            item["component"], label * " component reference")
        _validate_component_identity(component, key[1], key[2])
        _same_exact(component, runtime_components[key],
                    label * " fixed runtime component")
    end
    rows
end

const _PACKAGE_ROLES = [
    "canonicalization_certificate", "lex_minimality_cnf",
    "lex_minimality_lrat", "minimizer_completeness_cnf",
    "minimizer_completeness_lrat",
]

function _validate_evidence_package(identity)
    _identity(identity, _PACKAGE_DOMAIN, "EP", _PACKAGE_BODY_SCHEMA,
              "canonicalization evidence package")
    body = _require_keys(identity["payload"], (
        "schema", "package_profile", "digest_algorithm", "member_addressing",
        "required_roles", "members", "member_count",
        "operational_root_in_identity", "manifest_address_is_proof_verdict"),
        "canonicalization evidence package body")
    body["package_profile"] ==
        "based-ring-canonicalization-lrat-e3-package@candidate-v1" &&
        body["digest_algorithm"] == "sha256" &&
        body["member_addressing"] ==
            "safe-logical-basename-plus-sha256@v1" &&
        body["required_roles"] == _PACKAGE_ROLES &&
        body["member_count"] == 5 &&
        body["operational_root_in_identity"] === false &&
        body["manifest_address_is_proof_verdict"] === false ||
        _reject("canonicalization evidence package boundary changed")
    members = body["members"]
    members isa AbstractVector && length(members) == 5 ||
        _reject("canonicalization evidence package member count changed")
    roles = String[]
    for row in members
        item = _require_keys(row, (
            "role", "logical_name", "media_type", "encoding_profile",
            "sha256", "byte_count"), "canonicalization package member")
        push!(roles, String(item["role"]))
        item["logical_name"] isa AbstractString &&
            !isempty(item["logical_name"]) &&
            !occursin('/', String(item["logical_name"])) &&
            occursin(r"\A[0-9a-f]{64}\z", String(item["sha256"])) &&
            item["byte_count"] isa Integer &&
            !(item["byte_count"] isa Bool) && item["byte_count"] > 0 ||
            _reject("canonicalization package member metadata is invalid")
    end
    roles == _PACKAGE_ROLES ||
        _reject("canonicalization evidence package roles changed")
    identity
end

function _package_member(identity, role)
    _validate_evidence_package(identity)
    matches = [row for row in identity["payload"]["members"]
               if row["role"] == role]
    length(matches) == 1 || _reject("evidence package role is not unique")
    only(matches)
end

function _validate_e3(identity, logical_n, package, runtime_components)
    _identity(identity, _E3_DOMAIN, "ER", _E3_BODY_SCHEMA, "E3 result")
    body = _require_keys(identity["payload"], (
        "schema", "authority", "assurance_profile", "assurance_level",
        "evidence_package", "evidence_replayer_component",
        "certificate_sha256", "source_presentation_sha256",
        "canonical_payload_sha256", "canonical_payload",
        "normalized_equivalence_context",
        "python_full_reconstruction_and_replay",
        "julia_full_reconstruction_and_replay",
        "third_party_reference_replays", "toolchain_manifest_sha256",
        "all_required_replays_completed",
        "solver_or_producer_return_is_authority",
        "reference_checker_alone_is_authority", "runtime_paths_in_identity",
        "released_authority", "product_authority"), "E3 result body")
    body["authority"] == _CANDIDATE_AUTHORITY &&
        body["assurance_profile"] == _E3_PROFILE &&
        body["assurance_level"] == 3 &&
        body["all_required_replays_completed"] === true &&
        body["solver_or_producer_return_is_authority"] === false &&
        body["reference_checker_alone_is_authority"] === false &&
        body["runtime_paths_in_identity"] === false &&
        body["released_authority"] === false &&
        body["product_authority"] === false ||
        _reject("E3 result crossed its retained-evidence boundary")
    _validate_evidence_package(body["evidence_package"])
    _same_exact(body["evidence_package"], package, "E3 evidence package")
    component = body["evidence_replayer_component"]
    _validate_component_identity(
        component, "evidence_replayer", "based_ring_canonicalization_e3")
    _same_exact(
        component,
        runtime_components[("evidence_replayer",
                            "based_ring_canonicalization_e3")],
        "E3 fixed component")
    body["certificate_sha256"] == _package_member(
        package, "canonicalization_certificate")["sha256"] ||
        _reject("E3 certificate digest differs from its package")
    occursin(r"\A[0-9a-f]{64}\z", String(body["source_presentation_sha256"])) &&
        occursin(r"\A[0-9a-f]{64}\z", String(body["toolchain_manifest_sha256"])) ||
        _reject("E3 retained digests are invalid")
    body["canonical_payload_sha256"] ==
        _sha256(IR.canonical_stream_bytes(body["canonical_payload"])) ||
        _reject("E3 canonical payload digest is stale")
    expected_canonical = _canonical_from_n(logical_n)
    _same_exact(body["canonical_payload"], expected_canonical,
                "E3 independently reconstructed canonical based ring")
    python = _require_keys(body["python_full_reconstruction_and_replay"], (
        "profile", "completed", "both_propositions_replayed"),
        "E3 Python replay statement")
    python == Dict{String,Any}(
        "profile" => "python-lrat-full-reconstruction@candidate-v1",
        "completed" => true, "both_propositions_replayed" => true) ||
        _reject("E3 Python replay statement changed")
    julia = _require_keys(body["julia_full_reconstruction_and_replay"], (
        "profile", "completed", "both_propositions_replayed",
        "normalized_result_agrees"), "E3 Julia replay statement")
    julia == Dict{String,Any}(
        "profile" => "julia-lrat-independent-reconstruction@candidate-v1",
        "completed" => true, "both_propositions_replayed" => true,
        "normalized_result_agrees" => true) ||
        _reject("E3 Julia replay statement changed")
    references = body["third_party_reference_replays"]
    references isa AbstractVector && length(references) == 2 ||
        _reject("E3 reference replay accounting changed")
    expected_statements = [
        "strictly_smaller_relabeling_does_not_exist",
        "unlisted_minimizer_does_not_exist",
    ]
    for (row, statement) in zip(references, expected_statements)
        item = _require_keys(row, (
            "checker_profile", "statement", "returncode", "completed",
            "checker_alone_is_authority"), "E3 reference replay")
        item == Dict{String,Any}(
            "checker_profile" =>
                "source-pinned-lrat-trim-development-reference@v1",
            "statement" => statement, "returncode" => 20,
            "completed" => true, "checker_alone_is_authority" => false) ||
            _reject("E3 reference replay statement changed")
    end
    body
end

function _validate_n_validity(identity, logical_n)
    _identity(identity, _N_VALIDITY_DOMAIN, "VP", _N_VALIDITY_BODY_SCHEMA,
              "N-validity proposition")
    body = _require_keys(identity["payload"], (
        "schema", "authority", "logical_presentation", "profile",
        "ordinary_replay", "independent_replay", "outcome",
        "semantic_subject_present", "canonicalization_premise_present",
        "released_authority", "product_authority"),
        "N-validity proposition body")
    body["authority"] == _CANDIDATE_AUTHORITY &&
        body["profile"] == "BasedRingProfile@v1" &&
        body["ordinary_replay"] == Dict{String,Any}(
            "outcome" => "PROVED", "profile" => "BasedRingProfile@v1",
            "checker" => "prototype-based-ring-checker@v0",
            "predicate" => nothing,
            "detail" => "all BasedRingProfile@v1 predicates hold") &&
        body["independent_replay"] == Dict{String,Any}(
            "schema" => "atlas-n-independent-based-ring-replay@v1",
            "checker" =>
                "independent-dense-left-regular-based-ring-replay@v1",
            "outcome" => "PROVED", "predicate" => nothing,
            "witness" => Dict{String,Any}()) &&
        body["outcome"] == "PROVED_VALID" &&
        body["semantic_subject_present"] === false &&
        body["canonicalization_premise_present"] === false &&
        body["released_authority"] === false &&
        body["product_authority"] === false ||
        _reject("N-validity proposition changed its exact positive boundary")
    _same_exact(body["logical_presentation"], logical_n,
                "N-validity logical N")
    _validate_n_mathematics(logical_n)
    identity
end

function _validate_canonical_proposition(
        identity, logical_n, package, e3, runtime_components)
    _identity(identity, _CANONICAL_DOMAIN, "CP", _CANONICAL_BODY_SCHEMA,
              "canonical based-ring proposition")
    body = _require_keys(identity["payload"], (
        "schema", "authority", "logical_presentation", "canonical_payload",
        "canonicalization_ruleset", "route", "evidence_package",
        "evidence_replay_result", "automorphism_order_established",
        "equivalence_context_required_for_n_subject", "released_authority",
        "product_authority"), "canonical proposition body")
    body["authority"] == _CANDIDATE_AUTHORITY &&
        body["canonicalization_ruleset"] == _CANONICAL_RULESET &&
        body["route"] == _E3_ROUTE &&
        body["automorphism_order_established"] === true &&
        body["equivalence_context_required_for_n_subject"] === false &&
        body["released_authority"] === false &&
        body["product_authority"] === false ||
        _reject("canonical proposition crossed its candidate boundary")
    _same_exact(body["logical_presentation"], logical_n,
                "canonical proposition logical N")
    _same_exact(body["evidence_package"], package,
                "canonical proposition package")
    _same_exact(body["evidence_replay_result"], e3,
                "canonical proposition E3 result")
    e3_body = _validate_e3(e3, logical_n, package, runtime_components)
    _same_exact(body["canonical_payload"], e3_body["canonical_payload"],
                "canonical proposition E3 payload")
    _same_exact(body["canonical_payload"], _canonical_from_n(logical_n),
                "independently reconstructed canonical proposition")
    identity
end

function _canonical_n(canonical_payload)
    body = _require_keys(canonical_payload, (
        "schema", "canonicalization", "rank", "labels", "unit",
        "dual_pair_count", "dual", "canonical_cell_vector",
        "automorphism_order", "N"), "canonical based-ring payload")
    body["schema"] == "based-ring-canonical-key@v1" &&
        body["canonicalization"] == _CANONICAL_RULESET ||
        _reject("canonical based-ring payload changed profile")
    labels = String.(body["labels"])
    rank = length(labels)
    rank == body["rank"] && length(Set(labels)) == rank &&
        body["unit"] in labels ||
        _reject("canonical based-ring label universe is invalid")
    coefficients = Dict{NTuple{3,String},BigInt}()
    for row in body["N"]
        row isa AbstractVector && length(row) == 4 &&
            all(index -> row[index] isa AbstractString, 1:3) &&
            row[4] isa Integer && !(row[4] isa Bool) && row[4] > 0 ||
            _reject("canonical based-ring sparse row is invalid")
        key = (String(row[1]), String(row[2]), String(row[3]))
        all(label -> label in labels, key) && !haskey(coefficients, key) ||
            _reject("canonical based-ring sparse row is invalid or repeated")
        coefficients[key] = BigInt(row[4])
    end
    n(a, b, c) = get(coefficients, (a, b, c), BigInt(0))
    labels, n
end

function _mapping_indices(mapping, labels, label)
    mapping isa AbstractVector && length(mapping) == length(labels) &&
        all(value -> value isa AbstractString, mapping) ||
        _reject(label * " is not a total string-valued mapping")
    values = String.(mapping)
    Set(values) == Set(labels) || _reject(label * " is not a permutation")
    positions = Dict(value => index for (index, value) in enumerate(labels))
    Int[positions[value] for value in values]
end

function _inverse_permutation(mapping)
    inverse = fill(0, length(mapping))
    for (source, target) in enumerate(mapping)
        1 <= target <= length(mapping) && inverse[target] == 0 ||
            _reject("automorphism permutation is invalid")
        inverse[target] = source
    end
    all(value -> !iszero(value), inverse) ||
        _reject("automorphism permutation is not total")
    Tuple(inverse)
end

_compose_permutations(left, right) =
    Tuple(left[right[index]] for index in eachindex(right))

function _validate_context_action(body, logical_n)
    expected_canonical = _canonical_from_n(logical_n)
    _same_exact(body["canonical_payload"], expected_canonical,
                "equivalence-context canonical based ring")
    source_labels, source_rank, _unit, _dual, source_n =
        _n_coordinates(logical_n)
    canonical_labels, canonical_n = _canonical_n(expected_canonical)
    source_rank == length(canonical_labels) ||
        _reject("equivalence-context rank changed")
    pullback = _mapping_indices(
        body["canonical_to_source_labels"], source_labels,
        "canonical-to-source pullback")
    for a in 1:source_rank, b in 1:source_rank, c in 1:source_rank
        source_n(pullback[a], pullback[b], pullback[c]) ==
            canonical_n(canonical_labels[a], canonical_labels[b],
                        canonical_labels[c]) ||
            _reject("equivalence-context pullback does not reconstruct N")
    end
    rows = body["canonical_label_image_permutations"]
    rows isa AbstractVector && !isempty(rows) ||
        _reject("equivalence context has no automorphism action")
    encoded = [Tuple(_mapping_indices(row, canonical_labels,
                                      "canonical automorphism"))
               for row in rows]
    encoded == sort(unique(encoded)) ||
        _reject("equivalence-context automorphisms are not canonical and unique")
    length(encoded) == expected_canonical["automorphism_order"] ||
        _reject("equivalence-context action is not complete")
    unit_index = findfirst(==(String(expected_canonical["unit"])),
                           canonical_labels)
    unit_index === nothing && _reject("canonical unit is absent")
    for mapping in encoded
        mapping[unit_index] == unit_index ||
            _reject("canonical automorphism moves the unit")
        for a in 1:source_rank, b in 1:source_rank, c in 1:source_rank
            canonical_n(canonical_labels[mapping[a]],
                        canonical_labels[mapping[b]],
                        canonical_labels[mapping[c]]) ==
                canonical_n(canonical_labels[a], canonical_labels[b],
                            canonical_labels[c]) ||
                _reject("declared canonical permutation does not preserve N")
        end
    end
    group = Set(encoded)
    Tuple(1:source_rank) in group ||
        _reject("equivalence-context action omits the identity")
    for left in encoded, right in encoded
        _compose_permutations(left, right) in group ||
            _reject("equivalence-context action is not closed")
    end
    for mapping in encoded
        _inverse_permutation(mapping) in group ||
            _reject("equivalence-context action omits an inverse")
    end
    nothing
end

function _validate_equivalence_context(identity, runtime_components)
    _identity(identity, _CONTEXT_DOMAIN, "EC", _CONTEXT_BODY_SCHEMA,
              "based-ring equivalence context")
    body = _require_keys(identity["payload"], (
        "schema", "authority", "logical_presentation",
        "canonical_proposition", "canonical_payload", "selector",
        "canonical_to_source_labels", "automorphism_representation",
        "canonical_label_image_permutations", "evidence_package",
        "evidence_replay_result", "required_for_n_subject",
        "required_for_complete_f_or_fr_quotient", "released_authority",
        "product_authority"), "based-ring equivalence-context body")
    body["authority"] == _CANDIDATE_AUTHORITY &&
        body["selector"] == _CONTEXT_SELECTOR &&
        body["automorphism_representation"] == _AUT_REPRESENTATION &&
        body["required_for_n_subject"] === false &&
        body["required_for_complete_f_or_fr_quotient"] === true &&
        body["released_authority"] === false &&
        body["product_authority"] === false ||
        _reject("equivalence context crossed its candidate boundary")
    logical_n = body["logical_presentation"]
    _validate_n_mathematics(logical_n)
    package = _validate_evidence_package(body["evidence_package"])
    e3 = body["evidence_replay_result"]
    e3_body = _validate_e3(e3, logical_n, package, runtime_components)
    _validate_canonical_proposition(
        body["canonical_proposition"], logical_n, package, e3,
        runtime_components)
    _same_exact(body["canonical_payload"], e3_body["canonical_payload"],
                "equivalence context E3 payload")
    context_material = Dict{String,Any}(
        "selector" => body["selector"],
        "canonical_to_source_labels" => body["canonical_to_source_labels"],
        "automorphism_representation" => body["automorphism_representation"],
        "canonical_label_image_permutations" =>
            body["canonical_label_image_permutations"],
    )
    _same_exact(context_material, e3_body["normalized_equivalence_context"],
                "equivalence context E3 normalized action")
    _validate_context_action(body, logical_n)
    identity
end

const _SUBJECT_COMPONENTS = [
    ("artifact_locator", "based_ring_canonical_evidence_package"),
    ("artifact_parser", "based_ring_canonical_evidence_package"),
    ("evidence_replayer", "based_ring_canonicalization_e3"),
    ("proposition_validator", "based_ring_canonical_identity"),
    ("proposition_validator", "n_based_ring_validity_v2"),
    ("subject_and_parent_validator",
     "based_ring_subject_from_validity_and_canonical"),
]
const _RELATION_COMPONENTS = [
    ("additional_artifact_relation_validator",
     "based_ring_equivalence_context_for_f_or_fr"),
    ("artifact_locator", "based_ring_canonical_evidence_package"),
    ("artifact_parser", "based_ring_canonical_evidence_package"),
    ("evidence_replayer", "based_ring_canonicalization_e3"),
    ("proposition_validator", "based_ring_canonical_identity"),
]

function _typed_identity(document, schema, id_field, domain, namespace,
                         payload_schema, label)
    object = _require_keys(
        document, ("schema", id_field, "canonical_identity"), label)
    object["schema"] == schema || _reject(label * " has the wrong schema")
    identity = _identity(
        object["canonical_identity"], domain, namespace, payload_schema, label)
    object[id_field] == identity["id"] ||
        _reject(label * " outer address differs from its identity")
    identity
end

function _logical_reference(identity)
    raw = IR.canonical_stream_bytes(identity)
    _artifact_reference(identity["id"], L49.N_LOGICAL_SCHEMA, raw)
end

function _based_ring_reference(identity)
    raw = IR.canonical_stream_bytes(identity)
    _artifact_reference(identity["id"], L37.BASED_RING_IDENTITY_SCHEMA, raw)
end

function _context_reference(identity)
    raw = IR.canonical_stream_bytes(identity)
    _artifact_reference(identity["id"], EQUIVALENCE_CONTEXT_SCHEMA, raw)
end

function _subject_document(identity)
    Dict{String,Any}(
        "schema" => SUBJECT_RECORD_SCHEMA,
        "support_record_id" => identity["id"],
        "canonical_identity" => _copy_exact(identity),
    )
end

function _relation_document(identity)
    Dict{String,Any}(
        "schema" => RELATION_RECORD_SCHEMA,
        "support_record_id" => identity["id"],
        "canonical_identity" => _copy_exact(identity),
    )
end

function _receipt_document(identity)
    Dict{String,Any}(
        "schema" => ADMISSION_RECEIPT_SCHEMA,
        "receipt_id" => identity["id"],
        "canonical_identity" => _copy_exact(identity),
    )
end

function _manifest_document(identity)
    Dict{String,Any}(
        "schema" => ADMISSION_MANIFEST_SCHEMA,
        "manifest_id" => identity["id"],
        "canonical_identity" => _copy_exact(identity),
    )
end

function _subject_reference(document)
    identity = _typed_identity(
        document, SUBJECT_RECORD_SCHEMA, "support_record_id", _SUBJECT_DOMAIN,
        "SR", _SUBJECT_BODY_SCHEMA, "subject record")
    _artifact_reference(
        identity["id"], SUBJECT_RECORD_SCHEMA,
        IR.canonical_stream_bytes(document))
end

function _relation_reference(document)
    identity = _typed_identity(
        document, RELATION_RECORD_SCHEMA, "support_record_id", _RELATION_DOMAIN,
        "AR", _RELATION_BODY_SCHEMA, "relation record")
    _artifact_reference(
        identity["id"], RELATION_RECORD_SCHEMA,
        IR.canonical_stream_bytes(document))
end

function _admission_receipt_reference(document)
    identity = _typed_identity(
        document, ADMISSION_RECEIPT_SCHEMA, "receipt_id", _RECEIPT_DOMAIN,
        "RA", _RECEIPT_BODY_SCHEMA, "admission receipt")
    _artifact_reference(
        identity["id"], ADMISSION_RECEIPT_SCHEMA,
        IR.canonical_stream_bytes(document))
end

function _admission_manifest_reference(document)
    identity = _typed_identity(
        document, ADMISSION_MANIFEST_SCHEMA, "manifest_id", _MANIFEST_DOMAIN,
        "RM", _MANIFEST_BODY_SCHEMA, "admission manifest")
    _artifact_reference(
        identity["id"], ADMISSION_MANIFEST_SCHEMA,
        IR.canonical_stream_bytes(document))
end

function _validate_subject_identity(identity)
    _identity(identity, _SUBJECT_DOMAIN, "SR", _SUBJECT_BODY_SCHEMA,
              "subject record")
    body = _require_keys(identity["payload"], (
        "schema", "runtime_contract", "support_profile", "subject_kind",
        "subject", "primary_artifacts", "propositions", "evidence_package",
        "evidence_replay_results", "component_bindings",
        "support_dependencies", "outcome", "equivalence_context_consumed",
        "complete_support_accounting", "released_authority",
        "product_authority"), "subject record body")
    body["support_profile"] ==
        "based-ring-from-n-validity-and-canonical@candidate-v1" &&
        body["subject_kind"] == "based_ring" &&
        body["support_dependencies"] == Any[] &&
        body["outcome"] == "PROVED_RESOLVED" &&
        body["equivalence_context_consumed"] === false &&
        body["complete_support_accounting"] === true &&
        body["released_authority"] === false &&
        body["product_authority"] === false ||
        _reject("subject record crossed its exact candidate boundary")
    runtime = _identity_reference(body["runtime_contract"], "subject runtime")
    _validate_atlas_runtime(runtime)
    runtime_components = _runtime_component_map(runtime)
    _validate_component_rows(
        body["component_bindings"], runtime, _SUBJECT_COMPONENTS,
        "subject record")
    artifacts = body["primary_artifacts"]
    artifacts isa AbstractVector && length(artifacts) == 1 ||
        _reject("subject record does not have exactly one logical N")
    artifact = _require_keys(only(artifacts),
        ("role", "artifact_profile", "artifact"),
        "subject primary artifact")
    artifact["role"] == "subject_coordinates" &&
        artifact["artifact_profile"] == "n_coordinates" ||
        _reject("subject primary artifact changed role")
    logical_n = _identity_reference(
        artifact["artifact"], "subject logical N")
    _validate_n_mathematics(logical_n)
    based_ring = _identity_reference(body["subject"], "subject based ring")
    try
        L37._validate_based_ring_identity(based_ring)
    catch error
        _reject("subject based ring is invalid: " * sprint(showerror, error))
    end
    propositions = body["propositions"]
    propositions isa AbstractVector && length(propositions) == 2 ||
        _reject("subject proposition accounting changed")
    roles = String[]
    proposition_map = Dict{String,Any}()
    for row in propositions
        item = _require_keys(
            row, ("role", "proposition"), "subject proposition")
        role = String(item["role"])
        haskey(proposition_map, role) &&
            _reject("subject repeats a proposition role")
        push!(roles, role)
        proposition_map[role] = _identity_reference(
            item["proposition"], "subject proposition identity")
    end
    roles == ["based_ring_canonical_identity", "n_based_ring_validity_v2"] ||
        _reject("subject proposition order or universe changed")
    package = _identity_reference(
        body["evidence_package"], "subject evidence package")
    _validate_evidence_package(package)
    replays = body["evidence_replay_results"]
    replays isa AbstractVector && length(replays) == 1 ||
        _reject("subject E3 accounting changed")
    e3 = _identity_reference(only(replays), "subject E3 result")
    _validate_e3(e3, logical_n, package, runtime_components)
    canonical = proposition_map["based_ring_canonical_identity"]
    validity = proposition_map["n_based_ring_validity_v2"]
    _validate_canonical_proposition(
        canonical, logical_n, package, e3, runtime_components)
    _validate_n_validity(validity, logical_n)
    _same_exact(based_ring["payload"], canonical["payload"]["canonical_payload"],
                "subject based-ring/canonical proposition")
    _same_exact(based_ring["payload"], _canonical_from_n(logical_n),
                "subject independently canonicalized based ring")
    Dict{String,Any}(
        "identity" => identity, "runtime" => runtime,
        "runtime_components" => runtime_components, "logical_n" => logical_n,
        "based_ring" => based_ring, "canonical_proposition" => canonical,
        "n_validity" => validity, "evidence_package" => package,
        "e3" => e3,
    )
end

function _validate_subject_record(document)
    identity = _typed_identity(
        document, SUBJECT_RECORD_SCHEMA, "support_record_id", _SUBJECT_DOMAIN,
        "SR", _SUBJECT_BODY_SCHEMA, "subject record")
    _validate_subject_identity(identity)
end

function _validate_relation_identity(identity)
    _identity(identity, _RELATION_DOMAIN, "AR", _RELATION_BODY_SCHEMA,
              "relation record")
    body = _require_keys(identity["payload"], (
        "schema", "runtime_contract", "relation_profile", "artifact_class",
        "artifact", "subject_kind", "subject", "primary_artifact",
        "propositions", "evidence_package", "evidence_replay_results",
        "component_bindings", "support_dependencies", "endpoints",
        "allowed_consumer_scopes", "outcome", "required_for_n_subject",
        "context_is_category_identity", "complete_support_accounting",
        "released_authority", "product_authority"), "relation record body")
    body["relation_profile"] ==
        "based-ring-equivalence-context-to-f-or-fr@candidate-v1" &&
        body["artifact_class"] == "equivalence_context" &&
        body["subject_kind"] == "based_ring" &&
        body["allowed_consumer_scopes"] ==
            ["based_ring_equivalence_context_for_f_or_fr"] &&
        body["outcome"] == "PROVED_RELATED" &&
        body["required_for_n_subject"] === false &&
        body["context_is_category_identity"] === false &&
        body["complete_support_accounting"] === true &&
        body["released_authority"] === false &&
        body["product_authority"] === false ||
        _reject("relation record crossed its exact candidate boundary")
    runtime = _identity_reference(body["runtime_contract"], "relation runtime")
    _validate_atlas_runtime(runtime)
    runtime_components = _runtime_component_map(runtime)
    _validate_component_rows(
        body["component_bindings"], runtime, _RELATION_COMPONENTS,
        "relation record")
    dependencies = body["support_dependencies"]
    dependencies isa AbstractVector && length(dependencies) == 1 ||
        _reject("relation record lacks its unique subject dependency")
    subject_identity = _identity_reference(
        only(dependencies), "relation subject dependency")
    subject = _validate_subject_identity(subject_identity)
    _same_exact(subject["runtime"], runtime, "relation/subject runtime")
    logical_n = _identity_reference(body["primary_artifact"],
                                    "relation logical N")
    based_ring = _identity_reference(body["subject"],
                                     "relation based ring")
    context = _identity_reference(body["artifact"],
                                  "relation equivalence context")
    _same_exact(logical_n, subject["logical_n"], "relation/subject logical N")
    _same_exact(based_ring, subject["based_ring"],
                "relation/subject based ring")
    _validate_equivalence_context(context, runtime_components)
    _same_exact(context["payload"]["logical_presentation"], logical_n,
                "relation/context logical N")
    propositions = body["propositions"]
    propositions isa AbstractVector && length(propositions) == 1 ||
        _reject("relation proposition accounting changed")
    proposition = _require_keys(
        only(propositions), ("role", "proposition"),
        "relation proposition")
    proposition["role"] == "based_ring_canonical_identity" ||
        _reject("relation proposition changed role")
    _same_exact(
        _identity_reference(proposition["proposition"],
                            "relation canonical proposition"),
        context["payload"]["canonical_proposition"],
        "relation/context canonical proposition")
    package = _identity_reference(body["evidence_package"],
                                  "relation evidence package")
    _same_exact(package, context["payload"]["evidence_package"],
                "relation/context evidence package")
    replays = body["evidence_replay_results"]
    replays isa AbstractVector && length(replays) == 1 ||
        _reject("relation E3 accounting changed")
    _same_exact(
        _identity_reference(only(replays), "relation E3 result"),
        context["payload"]["evidence_replay_result"],
        "relation/context E3 result")
    endpoints = _require_keys(body["endpoints"],
        ("logical_presentation", "based_ring_subject"),
        "relation endpoints")
    _same_exact(
        _identity_reference(endpoints["logical_presentation"],
                            "relation logical endpoint"),
        logical_n, "relation logical endpoint")
    _same_exact(
        _identity_reference(endpoints["based_ring_subject"],
                            "relation based-ring endpoint"),
        based_ring, "relation based-ring endpoint")
    Dict{String,Any}(
        "identity" => identity, "runtime" => runtime,
        "runtime_components" => runtime_components, "subject" => subject,
        "logical_n" => logical_n, "based_ring" => based_ring,
        "equivalence_context" => context,
    )
end

function _validate_relation_record(document)
    identity = _typed_identity(
        document, RELATION_RECORD_SCHEMA, "support_record_id",
        _RELATION_DOMAIN, "AR", _RELATION_BODY_SCHEMA, "relation record")
    _validate_relation_identity(identity)
end

function _support_item(role, value)
    Dict{String,Any}(
        "schema" => "scientific-successor-assurance-support-item@v1",
        "role" => String(role), "value" => _copy_exact(value))
end

function _canonical_less(left, right)
    a = IR.canonical_stream_bytes(left)
    b = IR.canonical_stream_bytes(right)
    limit = min(length(a), length(b))
    for index in 1:limit
        a[index] == b[index] || return a[index] < b[index]
    end
    length(a) < length(b)
end

function _canonical_sort(values)
    sort(collect(values); lt = _canonical_less)
end

function _record_kind(identity)
    schema = get(identity["payload"], "schema", nothing)
    schema == _SUBJECT_BODY_SCHEMA && return "scientific_subject_resolution_record"
    schema == _RELATION_BODY_SCHEMA && return "scientific_artifact_relation_record"
    _reject("admission target has an unknown record kind")
end

function _record_projection(identity)
    kind = _record_kind(identity)
    kind == "scientific_subject_resolution_record" ?
        _validate_subject_identity(identity) : _validate_relation_identity(identity)
end

function _validate_assurance_identity(identity, record_identity)
    _identity(identity, _ASSURANCE_DOMAIN, "AB", _ASSURANCE_BODY_SCHEMA,
              "successor assurance")
    record = _record_projection(record_identity)
    record_body = record_identity["payload"]
    body = _require_keys(identity["payload"], (
        "schema", "activation", "runtime_contract", "target_record_kind",
        "target_record", "asserted_outcome", "evidence_package",
        "composite_e3_result", "checker_results", "propositions",
        "component_bindings", "support_dependencies", "support_item_index",
        "support_item_accounting_sha256", "fresh_replay",
        "complete_support_accounting", "released_authority",
        "product_authority"), "successor assurance body")
    e3 = _record_kind(record_identity) ==
        "scientific_subject_resolution_record" ?
        record["e3"] :
        record["equivalence_context"]["payload"]["evidence_replay_result"]
    e3_body = e3["payload"]
    items = Any[
        _support_item("runtime_contract", record_body["runtime_contract"]),
        _support_item("target_record", _identity_ref(record_identity)),
        _support_item("evidence_package", record_body["evidence_package"]),
        _support_item("composite_e3_result",
                      record_body["evidence_replay_results"][1]),
    ]
    for (index, row) in enumerate(record_body["propositions"])
        push!(items, _support_item(
            "proposition_" * lpad(string(index - 1), 2, '0') * "_" *
                String(row["role"]), row["proposition"]))
    end
    for (index, row) in enumerate(record_body["component_bindings"])
        push!(items, _support_item(
            "component_" * lpad(string(index - 1), 2, '0') * "_" *
                String(row["role"]) * "_" * String(row["scope"]),
            row["component"]))
    end
    for (index, dependency) in enumerate(record_body["support_dependencies"])
        push!(items, _support_item(
            "support_dependency_" * lpad(string(index - 1), 2, '0'),
            dependency))
    end
    push!(items, _support_item(
        "checker_python", e3_body["python_full_reconstruction_and_replay"]))
    push!(items, _support_item(
        "checker_julia", e3_body["julia_full_reconstruction_and_replay"]))
    for (index, result) in enumerate(e3_body["third_party_reference_replays"])
        push!(items, _support_item(
            "checker_reference_" * lpad(string(index - 1), 2, '0'), result))
    end
    items = _canonical_sort(items)
    expected = Dict{String,Any}(
        "schema" => _ASSURANCE_BODY_SCHEMA,
        "activation" => "release-candidate",
        "runtime_contract" => _copy_exact(record_body["runtime_contract"]),
        "target_record_kind" => _record_kind(record_identity),
        "target_record" => _identity_ref(record_identity),
        "asserted_outcome" => record_body["outcome"],
        "evidence_package" => _copy_exact(record_body["evidence_package"]),
        "composite_e3_result" =>
            _copy_exact(record_body["evidence_replay_results"][1]),
        "checker_results" => Dict{String,Any}(
            "python_full_reconstruction_and_replay" =>
                _copy_exact(e3_body["python_full_reconstruction_and_replay"]),
            "julia_full_reconstruction_and_replay" =>
                _copy_exact(e3_body["julia_full_reconstruction_and_replay"]),
            "third_party_reference_replays" =>
                _copy_exact(e3_body["third_party_reference_replays"])),
        "propositions" =>
            [_copy_exact(row["proposition"]) for row in record_body["propositions"]],
        "component_bindings" => _copy_exact(record_body["component_bindings"]),
        "support_dependencies" =>
            _copy_exact(record_body["support_dependencies"]),
        "support_item_index" => items,
        "support_item_accounting_sha256" =>
            _sha256(IR.canonical_stream_bytes(items)),
        "fresh_replay" => Dict{String,Any}(
            "profile" =>
                "fresh-runtime-bound-support-admission-replay@candidate-v1",
            "completed" => true,
            "composite_e3_identity_matches_target" => true,
            "target_support_replayed" => true,
            "typed_failure_policy" =>
                "validator-rejection-only-other-failures-are-nonverdicts@v1"),
        "complete_support_accounting" => true,
        "released_authority" => false,
        "product_authority" => false,
    )
    _same_exact(body, expected, "successor assurance exact reconstruction")
    identity
end

function _validate_admission_receipt(document)
    identity = _typed_identity(
        document, ADMISSION_RECEIPT_SCHEMA, "receipt_id", _RECEIPT_DOMAIN,
        "RA", _RECEIPT_BODY_SCHEMA, "admission receipt")
    body = _require_keys(identity["payload"], (
        "schema", "activation", "runtime_contract", "record_kind", "record",
        "assurance_bundle", "support_dependencies", "decision",
        "baseline_validity", "baseline_lifecycle", "record_is_product_row",
        "released_authority", "product_authority"), "admission receipt body")
    body["activation"] == "release-candidate" &&
        body["decision"] == "CANDIDATE_VALIDATED_NOT_RELEASED" &&
        body["baseline_validity"] == "VALID" &&
        body["baseline_lifecycle"] == "ACTIVE" &&
        body["record_is_product_row"] === false &&
        body["released_authority"] === false &&
        body["product_authority"] === false ||
        _reject("admission receipt crossed its candidate boundary")
    record_identity = _identity_reference(body["record"],
                                          "admission receipt record")
    record = _record_projection(record_identity)
    body["record_kind"] == _record_kind(record_identity) ||
        _reject("admission receipt changed its record kind")
    _same_exact(
        _identity_reference(body["runtime_contract"],
                            "admission receipt runtime"),
        record["runtime"], "admission receipt/record runtime")
    _same_exact(body["support_dependencies"],
                record_identity["payload"]["support_dependencies"],
                "admission receipt support dependencies")
    assurance = _identity_reference(body["assurance_bundle"],
                                    "admission receipt assurance")
    _validate_assurance_identity(assurance, record_identity)
    Dict{String,Any}(
        "identity" => identity, "record_identity" => record_identity,
        "record" => record, "assurance" => assurance,
        "kind" => body["record_kind"],
    )
end

function _dependency_edges(records)
    rows = Any[]
    for record in values(records)
        for dependency_reference in record["payload"]["support_dependencies"]
            dependency = _identity_reference(
                dependency_reference, "manifest record dependency")
            haskey(records, String(dependency["id"])) ||
                _reject("admission manifest is not closed over record dependencies")
            _same_exact(dependency, records[String(dependency["id"])],
                        "manifest dependency endpoint")
            push!(rows, Dict{String,Any}(
                "schema" => "scientific-record-dependency-edge@v1",
                "role" => "support_dependency",
                "dependency_record" => _identity_ref(dependency),
                "dependent_record" => _identity_ref(record),
            ))
        end
    end
    rows = _canonical_sort(rows)
    length(rows) == length(Set(String(IR.canonical_stream_bytes(row))
                               for row in rows)) ||
        _reject("admission manifest repeats a dependency edge")
    rows
end

function _validate_acyclic(records, edges)
    dependencies = Dict(String(key) => Set{String}() for key in keys(records))
    for edge in edges
        dependency = String(edge["dependency_record"]["id"])
        dependent = String(edge["dependent_record"]["id"])
        haskey(dependencies, dependency) && haskey(dependencies, dependent) ||
            _reject("admission dependency edge escapes the record set")
        push!(dependencies[dependent], dependency)
    end
    state = Dict{String,Symbol}()
    function visit(record_id)
        get(state, record_id, :new) == :visiting &&
            _reject("admission record graph contains a cycle")
        get(state, record_id, :new) == :done && return
        state[record_id] = :visiting
        for dependency in sort(collect(dependencies[record_id]))
            visit(dependency)
        end
        state[record_id] = :done
    end
    for record_id in sort(collect(keys(dependencies)))
        visit(record_id)
    end
    nothing
end

function _validate_admission_manifest(document)
    identity = _typed_identity(
        document, ADMISSION_MANIFEST_SCHEMA, "manifest_id", _MANIFEST_DOMAIN,
        "RM", _MANIFEST_BODY_SCHEMA, "admission manifest")
    body = _require_keys(identity["payload"], (
        "schema", "activation", "runtime_contract", "lineage_status",
        "extends", "admission_receipts", "record_count",
        "record_kind_counts", "dependency_edge_index",
        "receipt_accounting_sha256", "dependency_accounting_sha256",
        "released_admission_established", "product_authority"),
        "admission manifest body")
    body["activation"] == "release-candidate" &&
        body["lineage_status"] ==
            "single-revision-candidate-state-lineage-deferred" &&
        body["extends"] == Any[] &&
        body["released_admission_established"] === false &&
        body["product_authority"] === false ||
        _reject("admission manifest crossed its fixed boundary")
    references = body["admission_receipts"]
    references isa AbstractVector && references == _canonical_sort(references) &&
        length(references) == length(Set(
            String(IR.canonical_stream_bytes(row)) for row in references)) ||
        _reject("admission manifest receipt index is not canonical")
    receipts = Dict{String,Any}()
    records = Dict{String,Any}()
    kinds = Dict{String,Int}()
    runtime = nothing
    for reference in references
        receipt_identity = _identity_reference(reference, "manifest receipt")
        receipt = _validate_admission_receipt(_receipt_document(receipt_identity))
        receipt_id = String(receipt_identity["id"])
        record_identity = receipt["record_identity"]
        record_id = String(record_identity["id"])
        haskey(receipts, receipt_id) &&
            _reject("admission manifest repeats a receipt")
        haskey(records, record_id) &&
            _reject("admission manifest gives one record multiple receipts")
        receipts[receipt_id] = receipt
        records[record_id] = record_identity
        kind = String(receipt["kind"])
        kinds[kind] = get(kinds, kind, 0) + 1
        candidate_runtime = receipt["record"]["runtime"]
        runtime === nothing ? (runtime = candidate_runtime) :
            _same_exact(runtime, candidate_runtime, "manifest record runtimes")
    end
    runtime === nothing && _reject("admission manifest has no receipt")
    manifest_runtime = _identity_reference(
        body["runtime_contract"], "admission manifest runtime")
    _validate_atlas_runtime(manifest_runtime)
    _same_exact(manifest_runtime, runtime, "manifest fixed runtime")
    edges = _dependency_edges(records)
    _validate_acyclic(records, edges)
    counts = [Dict{String,Any}("record_kind" => kind, "count" => kinds[kind])
              for kind in sort(collect(keys(kinds)))]
    body["record_count"] == length(records) &&
        body["record_kind_counts"] == counts &&
        body["dependency_edge_index"] == edges &&
        body["receipt_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(references)) &&
        body["dependency_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(edges)) ||
        _reject("admission manifest exact accounting changed")
    Dict{String,Any}(
        "identity" => identity, "runtime" => runtime,
        "receipts" => receipts, "records" => records, "edges" => edges,
    )
end

function _content_body(document, schema, id_field, prefix, tag, fields,
                       authority)
    body = L49._content_addressed_body(
        document, schema, id_field, prefix, tag, fields)
    body["activation"] == (schema == RUNTIME_SCHEMA ?
                           "release-candidate" : "proposal-only") &&
        body["authority"] == authority ||
        _reject(schema * " crossed its fixed activation or authority")
    _require_false_fields(body, _NO_AUTHORITY_FIELDS, schema)
    body
end

const _RUNTIME_FIELDS = (
    "activation", "authority", "base_assurance_runtime_contract",
    "effective_component_registry", "profile_registry",
    "profile_component_binding", "components", "exact_source_bytes_required",
    "caller_selected_callbacks", "category_algebra_recomputed",
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority", "current_view_authority",
    "released_authority", "writer_authority", "product_authority",
)

function _validate_runtime(document)
    body = _content_body(
        document, RUNTIME_SCHEMA, "runtime_id", _RUNTIME_PREFIX, _RUNTIME_TAG,
        _RUNTIME_FIELDS, _RUNTIME_AUTHORITY)
    body["profile_registry"] == Dict{String,Any}(
        "schema" => IR.PROFILE_REGISTRY_SCHEMA,
        "registry_id" => LAYER58_PROFILE_REGISTRY_ID) &&
        body["exact_source_bytes_required"] === true &&
        body["caller_selected_callbacks"] === false &&
        body["category_algebra_recomputed"] === false ||
        _reject("native N/context Runtime crossed its fixed boundary")
    _require_reference(
        body["base_assurance_runtime_contract"], L49.ASSURANCE_RUNTIME_SCHEMA,
        "native Runtime assurance base")
    _require_reference(
        body["effective_component_registry"], "json-document-source@v1",
        "native Runtime effective component registry")
    binding = _validate_component_identity(
        body["profile_component_binding"], "atlas_profile_registry_validator",
        "closed_artifact_scalar_a1_native_n_context_claim_validation";
        runtime_v19 = true)
    rows = body["components"]
    rows isa AbstractVector && length(rows) == 272 ||
        _reject("native Runtime changed its fixed source-component universe")
    names = String[]
    references = Dict{String,Any}()
    for row in rows
        item = _require_keys(row, ("logical_name", "artifact"),
                             "native Runtime component")
        item["logical_name"] isa AbstractString ||
            _reject("native Runtime component name is invalid")
        logical_name = String(item["logical_name"])
        push!(names, logical_name)
        schema, media = L49._component_schema(logical_name)
        reference = _require_reference(
            item["artifact"], schema, "native Runtime component";
            media_type = media)
        expected_id = "cr1-runtime-component-sha256-" * _sha256(
            IR.canonical_stream_bytes(Any[
                "autotqft-cr1-runtime-component@v1", logical_name,
                reference["sha256"],
            ]))
        reference["artifact_id"] == expected_id ||
            _reject("native Runtime component address changed")
        references[logical_name] = reference
    end
    names == sort(unique(names)) ||
        _reject("native Runtime source list is not canonical and unique")
    effective_name =
        "prototype/atlas_validator_component_effective_v19_candidate.json"
    get(references, effective_name, nothing) ==
        body["effective_component_registry"] ||
        _reject("native Runtime effective registry is outside its source list")
    dependencies = binding["payload"]["component"]["dependency_paths"]
    dependencies isa AbstractVector &&
        all(path -> path isa AbstractString &&
                    haskey(references, String(path)), dependencies) ||
        _reject("native Runtime omits a profile-component dependency")
    document
end

const _N_SUPPORT_FIELDS = (
    "activation", "authority", "runtime_contract", "logical_n",
    "based_ring_subject", "subject_record", "subject_admission_receipt",
    "subject_admission_manifest", "n_subject_support_admitted_candidate",
    "equivalence_context_consumed", "complete_support_accounting",
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority", "current_view_authority",
    "released_authority", "writer_authority", "product_authority",
)

function _validate_n_support(document)
    body = _content_body(
        document, N_SUPPORT_SCHEMA, "n_support_id", _N_SUPPORT_PREFIX,
        _N_SUPPORT_TAG, _N_SUPPORT_FIELDS, _N_SUPPORT_AUTHORITY)
    body["n_subject_support_admitted_candidate"] === true &&
        body["equivalence_context_consumed"] === false &&
        body["complete_support_accounting"] === true ||
        _reject("native N support crossed its scientific boundary")
    for (field, schema) in (
            ("runtime_contract", RUNTIME_SCHEMA),
            ("logical_n", L49.N_LOGICAL_SCHEMA),
            ("based_ring_subject", L37.BASED_RING_IDENTITY_SCHEMA),
            ("subject_record", SUBJECT_RECORD_SCHEMA),
            ("subject_admission_receipt", ADMISSION_RECEIPT_SCHEMA),
            ("subject_admission_manifest", ADMISSION_MANIFEST_SCHEMA))
        _require_reference(body[field], schema, "native N " * field)
    end
    document
end

const _CONTEXT_SUPPORT_FIELDS = (
    "activation", "authority", "runtime_contract", "native_n_support",
    "context_relation_record", "equivalence_context",
    "context_relation_admission_receipt", "context_admission_manifest",
    "complete_automorphism_action_consumed", "context_is_category_identity",
    "complete_support_accounting", "scientific_authority",
    "category_identity_authority", "equivalence_authority",
    "admission_authority", "current_view_authority", "released_authority",
    "writer_authority", "product_authority",
)

function _validate_context_support(document)
    body = _content_body(
        document, CONTEXT_SUPPORT_SCHEMA, "context_support_id",
        _CONTEXT_SUPPORT_PREFIX, _CONTEXT_SUPPORT_TAG,
        _CONTEXT_SUPPORT_FIELDS, _CONTEXT_SUPPORT_AUTHORITY)
    body["complete_automorphism_action_consumed"] === true &&
        body["context_is_category_identity"] === false &&
        body["complete_support_accounting"] === true ||
        _reject("native context support crossed its scientific boundary")
    for (field, schema) in (
            ("runtime_contract", RUNTIME_SCHEMA),
            ("native_n_support", N_SUPPORT_SCHEMA),
            ("context_relation_record", RELATION_RECORD_SCHEMA),
            ("equivalence_context", EQUIVALENCE_CONTEXT_SCHEMA),
            ("context_relation_admission_receipt", ADMISSION_RECEIPT_SCHEMA),
            ("context_admission_manifest", ADMISSION_MANIFEST_SCHEMA))
        _require_reference(body[field], schema, "native context " * field)
    end
    document
end

const _CLAIM_VALIDATION_FIELDS = (
    "activation", "authority", "route", "level", "claim_validation_profile",
    "runtime_contract", "c6_assurance", "primary_claim", "semantic_subject",
    "native_n_support", "native_equivalence_context",
    "fusion_claim_validation", "asserted_proposition",
    "primary_claim_validated", "c6_assurance_consumed",
    "native_n_support_consumed", "native_equivalence_context_consumed",
    "candidate_admission_prerequisites_validated",
    "claim_validation_recomputed_category_algebra",
    "solution_family_exhaustion_computed", "global_quotient_computed",
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority", "current_view_authority",
    "released_authority", "writer_authority", "product_authority",
)

function _validate_claim_validation(document)
    body = _content_body(
        document, CLAIM_VALIDATION_SCHEMA, "claim_validation_id",
        _CLAIM_VALIDATION_PREFIX, _CLAIM_VALIDATION_TAG,
        _CLAIM_VALIDATION_FIELDS, _CLAIM_VALIDATION_AUTHORITY)
    level = get(body, "level", nothing)
    level in ("F", "R") || _reject("claim validation has an invalid level")
    expected_profile = level == "F" ?
        "fusion-category-assured-native-context-validated@candidate-v1" :
        "braided-fusion-category-assured-native-context-validated@candidate-v1"
    expected_proposition = level == "F" ?
        "fusion_category" : "braided_fusion_category"
    body["route"] in ("scalar_category", "a1_symmetry") &&
        body["claim_validation_profile"] == expected_profile &&
        body["asserted_proposition"] == expected_proposition &&
        body["primary_claim_validated"] === true &&
        body["c6_assurance_consumed"] === true &&
        body["native_n_support_consumed"] === true &&
        body["native_equivalence_context_consumed"] === true &&
        body["candidate_admission_prerequisites_validated"] === true &&
        body["claim_validation_recomputed_category_algebra"] === false &&
        body["solution_family_exhaustion_computed"] === false &&
        body["global_quotient_computed"] === false ||
        _reject("resolved claim validation crossed its scientific boundary")
    for (field, schema) in (
            ("runtime_contract", RUNTIME_SCHEMA),
            ("c6_assurance", L49.ASSURANCE_SCHEMA),
            ("primary_claim", L37.CLAIM_SCHEMA),
            ("semantic_subject", L37.SEMANTIC_SUBJECT_SCHEMA),
            ("native_n_support", N_SUPPORT_SCHEMA),
            ("native_equivalence_context", CONTEXT_SUPPORT_SCHEMA))
        _require_reference(body[field], schema,
                           "claim validation " * field)
    end
    if level == "F"
        body["fusion_claim_validation"] === nothing ||
            _reject("F claim validation acquired an F parent")
    else
        _require_reference(
            body["fusion_claim_validation"], CLAIM_VALIDATION_SCHEMA,
            "R claim validation F parent")
    end
    document
end

function _subject_occurrences(document, artifact_id)
    projection = _validate_subject_record(document)
    IR.DependencyOccurrence[
        _occurrence(artifact_id, "logical_n", "logical-n",
                    _logical_reference(projection["logical_n"])),
        _occurrence(artifact_id, "based_ring_subject", "based-ring-subject",
                    _based_ring_reference(projection["based_ring"])),
    ]
end

function _relation_occurrences(document, artifact_id)
    projection = _validate_relation_record(document)
    subject_document = _subject_document(projection["subject"]["identity"])
    IR.DependencyOccurrence[
        _occurrence(artifact_id, "n_subject_support", "n-subject-support",
                    _subject_reference(subject_document)),
        _occurrence(artifact_id, "logical_n", "logical-n",
                    _logical_reference(projection["logical_n"])),
        _occurrence(artifact_id, "based_ring_subject", "based-ring-subject",
                    _based_ring_reference(projection["based_ring"])),
        _occurrence(artifact_id, "equivalence_context", "equivalence-context",
                    _context_reference(projection["equivalence_context"])),
    ]
end

function _context_local_occurrences(identity, artifact_id)
    _identity(identity, _CONTEXT_DOMAIN, "EC", _CONTEXT_BODY_SCHEMA,
              "equivalence context")
    logical_n = identity["payload"]["logical_presentation"]
    _validate_n_mathematics(logical_n)
    IR.DependencyOccurrence[
        _occurrence(artifact_id, "logical_n", "logical-n",
                    _logical_reference(logical_n)),
    ]
end

function _receipt_occurrences(document, artifact_id)
    projection = _validate_admission_receipt(document)
    record = projection["record_identity"]
    target = _record_kind(record) == "scientific_subject_resolution_record" ?
        _subject_reference(_subject_document(record)) :
        _relation_reference(_relation_document(record))
    IR.DependencyOccurrence[
        _occurrence(artifact_id, "admitted_record", "admitted-record", target),
    ]
end

function _manifest_occurrences(document, artifact_id)
    projection = _validate_admission_manifest(document)
    IR.DependencyOccurrence[
        _occurrence(
            artifact_id, "admission_receipt",
            "admission-receipt-" * lpad(string(index - 1), 8, '0'),
            _admission_receipt_reference(
                _receipt_document(projection["receipts"][receipt_id]["identity"])))
        for (index, receipt_id) in enumerate(sort(collect(keys(
            projection["receipts"]))))
    ]
end

function _n_support_occurrences(document, artifact_id)
    _validate_n_support(document)
    body = document["body"]
    rows = (
        ("native_runtime", "native-runtime", body["runtime_contract"]),
        ("logical_n", "logical-n", body["logical_n"]),
        ("based_ring_subject", "based-ring-subject", body["based_ring_subject"]),
        ("n_subject_record", "n-subject-record", body["subject_record"]),
        ("subject_admission_receipt", "subject-admission-receipt",
         body["subject_admission_receipt"]),
        ("subject_admission_manifest", "subject-admission-manifest",
         body["subject_admission_manifest"]),
    )
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
end

function _context_support_occurrences(document, artifact_id)
    _validate_context_support(document)
    body = document["body"]
    rows = (
        ("native_runtime", "native-runtime", body["runtime_contract"]),
        ("native_n_support", "native-n-support", body["native_n_support"]),
        ("context_relation_record", "context-relation-record",
         body["context_relation_record"]),
        ("equivalence_context", "equivalence-context",
         body["equivalence_context"]),
        ("context_relation_admission_receipt",
         "context-relation-admission-receipt",
         body["context_relation_admission_receipt"]),
        ("context_admission_manifest", "context-admission-manifest",
         body["context_admission_manifest"]),
    )
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
end

function _claim_validation_occurrences(document, artifact_id)
    _validate_claim_validation(document)
    body = document["body"]
    rows = Any[
        ("native_runtime", "native-runtime", body["runtime_contract"]),
        ("c6_assurance", "c6-assurance", body["c6_assurance"]),
        ("primary_claim", "primary-claim", body["primary_claim"]),
        ("semantic_subject", "semantic-subject", body["semantic_subject"]),
        ("native_n_support", "native-n-support", body["native_n_support"]),
        ("native_equivalence_context", "native-context",
         body["native_equivalence_context"]),
    ]
    body["fusion_claim_validation"] === nothing || push!(rows, (
        "fusion_claim_validation", "fusion-claim-validation",
        body["fusion_claim_validation"]))
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
end

function _runtime_occurrences(document, artifact_id)
    _validate_runtime(document)
    body = document["body"]
    rows = Any[
        ("base_assurance_runtime", "base-assurance-runtime",
         body["base_assurance_runtime_contract"]),
        ("effective_component_registry", "effective-component-registry",
         body["effective_component_registry"]),
    ]
    append!(rows, Any[
        ("native_profile_component",
         "component-" * lpad(string(index - 1), 8, '0'), row["artifact"])
        for (index, row) in enumerate(body["components"])])
    IR.DependencyOccurrence[
        _occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
end

function _validate_new_artifact(schema, document, artifact_id, raw)
    occurrences = IR.DependencyOccurrence[]
    if schema == SUBJECT_RECORD_SCHEMA
        projection = _validate_subject_record(document)
        document["support_record_id"] == artifact_id ||
            _reject("subject record outer address changed")
        occurrences = _subject_occurrences(document, artifact_id)
    elseif schema == RELATION_RECORD_SCHEMA
        _validate_relation_record(document)
        document["support_record_id"] == artifact_id ||
            _reject("relation record outer address changed")
        occurrences = _relation_occurrences(document, artifact_id)
    elseif schema == EQUIVALENCE_CONTEXT_SCHEMA
        _identity(document, _CONTEXT_DOMAIN, "EC", _CONTEXT_BODY_SCHEMA,
                  "equivalence context")
        document["id"] == artifact_id ||
            _reject("equivalence-context outer address changed")
        occurrences = _context_local_occurrences(document, artifact_id)
    elseif schema == ADMISSION_RECEIPT_SCHEMA
        _validate_admission_receipt(document)
        document["receipt_id"] == artifact_id ||
            _reject("admission receipt outer address changed")
        occurrences = _receipt_occurrences(document, artifact_id)
    elseif schema == ADMISSION_MANIFEST_SCHEMA
        _validate_admission_manifest(document)
        document["manifest_id"] == artifact_id ||
            _reject("admission manifest outer address changed")
        occurrences = _manifest_occurrences(document, artifact_id)
    elseif schema == N_SUPPORT_SCHEMA
        _validate_n_support(document)
        document["n_support_id"] == artifact_id ||
            _reject("native N support outer address changed")
        occurrences = _n_support_occurrences(document, artifact_id)
    elseif schema == CONTEXT_SUPPORT_SCHEMA
        _validate_context_support(document)
        document["context_support_id"] == artifact_id ||
            _reject("native context support outer address changed")
        occurrences = _context_support_occurrences(document, artifact_id)
    elseif schema == CLAIM_VALIDATION_SCHEMA
        _validate_claim_validation(document)
        document["claim_validation_id"] == artifact_id ||
            _reject("claim-validation outer address changed")
        occurrences = _claim_validation_occurrences(document, artifact_id)
    elseif schema == RUNTIME_SCHEMA
        _validate_runtime(document)
        document["runtime_id"] == artifact_id ||
            _reject("native Runtime outer address changed")
        occurrences = _runtime_occurrences(document, artifact_id)
    else
        _reject("artifact is outside the nine native N/context profiles")
    end
    IR.canonical_stream_bytes(document) == raw ||
        _reject("native N/context parsed document changed exact bytes")
    document, occurrences
end

function _reference_for_document(document, id_field, schema)
    raw = IR.canonical_stream_bytes(document)
    _artifact_reference(document[id_field], schema, raw)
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
    elseif schema in L49._LAYER49_SCHEMAS
        try
            L49._resolved_document(
                references, bytes_by_id, documents, reference,
                expected_schema, label)
        catch error
            _reject(label * " failed predecessor validation: " *
                    sprint(showerror, error))
        end
    end
    document
end

function _parse_source_json(raw, label)
    raw isa AbstractVector{UInt8} || _reject(label * " is not exact bytes")
    candidate = if !isempty(raw) && raw[end] == UInt8('\n')
        Vector{UInt8}(raw[1:(end - 1)])
    else
        Vector{UInt8}(raw)
    end
    try
        IR.parse_exact_json_bytes(candidate)
    catch error
        _reject(label * " is not canonical JSON with at most one POSIX newline: " *
                sprint(showerror, error))
    end
end

function _validate_resolved_runtime(document, references, bytes_by_id,
                                    documents)
    _validate_runtime(document)
    body = document["body"]
    _resolved_document(
        references, bytes_by_id, documents,
        body["base_assurance_runtime_contract"],
        L49.ASSURANCE_RUNTIME_SCHEMA, "native Runtime assurance parent")
    source_by_name = Dict{String,Tuple{Any,Vector{UInt8}}}()
    for row in body["components"]
        reference = row["artifact"]
        raw = try
            L49._resolved_raw(
                references, bytes_by_id, reference,
                "native Runtime source " * String(row["logical_name"]))
        catch error
            _reject("native Runtime source failed exact resolution: " *
                    sprint(showerror, error))
        end
        source_by_name[String(row["logical_name"])] =
            (_copy_exact(reference), raw)
    end
    effective_name =
        "prototype/atlas_validator_component_effective_v19_candidate.json"
    effective_reference, effective_raw = source_by_name[effective_name]
    effective_reference == body["effective_component_registry"] ||
        _reject("native Runtime effective registry reference changed")
    effective = _parse_source_json(effective_raw, "effective v19 registry")
    binding = body["profile_component_binding"]
    binding_payload = binding["payload"]
    effective_binding = binding_payload["effective_registry"]
    get(effective, "schema", nothing) == effective_binding["schema"] &&
        get(effective, "registry_version", nothing) ==
            effective_binding["registry_version"] &&
        _sha256(IR.canonical_stream_bytes(effective)) ==
            effective_binding["semantic_sha256"] ||
        _reject("native Runtime effective registry semantic binding changed")
    rows = get(effective, "scoped_component_implementations", nothing)
    rows isa AbstractVector ||
        _reject("effective v19 registry lacks scoped implementations")
    matches = [row for row in rows
               if get(row, "implementation_id", nothing) ==
                    binding_payload["implementation_id"]]
    length(matches) == 1 ||
        _reject("effective v19 registry does not select one native component")
    implementation = only(matches)
    implementation_component = implementation["component"]
    implementation["implementation_id"] ==
        binding_payload["implementation_id"] &&
        implementation["component"] == binding_payload["component"] &&
        implementation["source_registry"] == binding_payload["source_registry"] &&
        implementation_component["role"] == binding_payload["role"] &&
        binding_payload["scope"] in
            implementation_component["supported_scopes"] ||
        _reject("native Runtime component differs from effective v19")
    source_registry_binding = binding_payload["source_registry"]
    source_candidates = [
        (name, raw) for (name, (_reference, raw)) in source_by_name
        if endswith(name, "atlas_validator_component_registry_v19_candidate.json")]
    length(source_candidates) == 1 ||
        _reject("native Runtime source registry is absent or repeated")
    source_registry = _parse_source_json(
        only(source_candidates)[2], "native v19 source registry")
    get(source_registry, "schema", nothing) == source_registry_binding["schema"] &&
        get(source_registry, "registry_version", nothing) ==
            source_registry_binding["registry_version"] &&
        _sha256(IR.canonical_stream_bytes(source_registry)) ==
            source_registry_binding["semantic_sha256"] ||
        _reject("native Runtime source registry semantic binding changed")
    document
end

function _validate_resolved_n_support(document, references, bytes_by_id,
                                      documents)
    _validate_n_support(document)
    body = document["body"]
    runtime = _resolved_document(
        references, bytes_by_id, documents, body["runtime_contract"],
        RUNTIME_SCHEMA, "native N Runtime")
    _validate_resolved_runtime(runtime, references, bytes_by_id, documents)
    logical_n = _resolved_document(
        references, bytes_by_id, documents, body["logical_n"],
        L49.N_LOGICAL_SCHEMA, "native N logical presentation")
    _validate_n_mathematics(logical_n)
    based_ring = _resolved_document(
        references, bytes_by_id, documents, body["based_ring_subject"],
        L37.BASED_RING_IDENTITY_SCHEMA, "native N based-ring subject")
    try
        L37._validate_based_ring_identity(based_ring)
    catch error
        _reject("native N based ring failed exact validation: " *
                sprint(showerror, error))
    end
    subject = _resolved_document(
        references, bytes_by_id, documents, body["subject_record"],
        SUBJECT_RECORD_SCHEMA, "native N subject record")
    subject_projection = _validate_subject_record(subject)
    receipt = _resolved_document(
        references, bytes_by_id, documents, body["subject_admission_receipt"],
        ADMISSION_RECEIPT_SCHEMA, "native N subject receipt")
    receipt_projection = _validate_admission_receipt(receipt)
    manifest = _resolved_document(
        references, bytes_by_id, documents, body["subject_admission_manifest"],
        ADMISSION_MANIFEST_SCHEMA, "native N subject manifest")
    manifest_projection = _validate_admission_manifest(manifest)
    _same_exact(subject_projection["logical_n"], logical_n,
                "native N subject/logical N")
    _same_exact(subject_projection["based_ring"], based_ring,
                "native N subject/based ring")
    _same_exact(receipt_projection["record_identity"],
                subject_projection["identity"], "native N receipt target")
    Set(keys(manifest_projection["receipts"])) == Set([receipt["receipt_id"]]) &&
        Set(keys(manifest_projection["records"])) ==
            Set([subject["support_record_id"]]) &&
        isempty(manifest_projection["edges"]) ||
        _reject("native N manifest is not the exact subject-only closure")
    _same_exact(manifest_projection["runtime"],
                subject_projection["runtime"],
                "native N manifest/subject runtime")
    Dict{String,Any}(
        "runtime" => runtime, "logical_n" => logical_n,
        "based_ring" => based_ring, "subject_record" => subject,
        "subject_projection" => subject_projection,
        "subject_receipt" => receipt,
        "subject_receipt_projection" => receipt_projection,
        "subject_manifest" => manifest,
        "subject_manifest_projection" => manifest_projection,
    )
end

function _validate_resolved_context_support(
        document, references, bytes_by_id, documents)
    _validate_context_support(document)
    body = document["body"]
    runtime = _resolved_document(
        references, bytes_by_id, documents, body["runtime_contract"],
        RUNTIME_SCHEMA, "native context Runtime")
    _validate_resolved_runtime(runtime, references, bytes_by_id, documents)
    n_support = _resolved_document(
        references, bytes_by_id, documents, body["native_n_support"],
        N_SUPPORT_SCHEMA, "native context N support")
    n_projection = _validate_resolved_n_support(
        n_support, references, bytes_by_id, documents)
    body["runtime_contract"] == n_support["body"]["runtime_contract"] ||
        _reject("native context and N support use different runtimes")
    relation = _resolved_document(
        references, bytes_by_id, documents, body["context_relation_record"],
        RELATION_RECORD_SCHEMA, "native context relation record")
    relation_projection = _validate_relation_record(relation)
    context = _resolved_document(
        references, bytes_by_id, documents, body["equivalence_context"],
        EQUIVALENCE_CONTEXT_SCHEMA, "native equivalence context")
    _validate_equivalence_context(
        context, relation_projection["runtime_components"])
    receipt = _resolved_document(
        references, bytes_by_id, documents,
        body["context_relation_admission_receipt"],
        ADMISSION_RECEIPT_SCHEMA, "native context relation receipt")
    receipt_projection = _validate_admission_receipt(receipt)
    manifest = _resolved_document(
        references, bytes_by_id, documents, body["context_admission_manifest"],
        ADMISSION_MANIFEST_SCHEMA, "native context admission manifest")
    manifest_projection = _validate_admission_manifest(manifest)
    _same_exact(relation_projection["subject"]["identity"],
                n_projection["subject_projection"]["identity"],
                "native context N subject")
    _same_exact(relation_projection["logical_n"], n_projection["logical_n"],
                "native context logical N")
    _same_exact(relation_projection["based_ring"], n_projection["based_ring"],
                "native context based ring")
    _same_exact(relation_projection["equivalence_context"], context,
                "native context relation/context")
    _same_exact(receipt_projection["record_identity"],
                relation_projection["identity"],
                "native context relation receipt")
    subject_receipt_id = String(n_projection["subject_receipt"]["receipt_id"])
    haskey(manifest_projection["receipts"], subject_receipt_id) ||
        _reject("native context manifest omits the exact subject receipt")
    haskey(manifest_projection["records"],
           String(relation_projection["identity"]["id"])) ||
        _reject("native context manifest omits the exact relation record")
    Dict{String,Any}(
        "runtime" => runtime, "n_support" => n_support,
        "n_projection" => n_projection, "relation_record" => relation,
        "relation_projection" => relation_projection,
        "equivalence_context" => context, "relation_receipt" => receipt,
        "relation_receipt_projection" => receipt_projection,
        "admission_manifest" => manifest,
        "manifest_projection" => manifest_projection,
    )
end

function _expand_complete_envelope_root(
        reference, expected_profile, references, bytes_by_id, documents)
    root = _resolved_document(
        references, bytes_by_id, documents, reference,
        IR.LOGICAL_ROOT_SCHEMA, "complete-envelope logical root")
    root["body"]["root_profile"] == expected_profile ||
        _reject("complete-envelope root has a different compatibility scope")
    memo = Dict{String,Any}()
    active = Set{String}()
    function expand(marker)
        target_reference = marker["artifact"]
        artifact_id = String(target_reference["artifact_id"])
        get(references, artifact_id, nothing) == target_reference ||
            _reject("complete-envelope node reference changed")
        haskey(memo, artifact_id) && return memo[artifact_id]
        artifact_id in active &&
            _reject("complete-envelope identity graph contains a cycle")
        push!(active, artifact_id)
        node = _resolved_document(
            references, bytes_by_id, documents, target_reference,
            IR.IDENTITY_NODE_SCHEMA, "complete-envelope identity node")
        node["body"]["original_identity_id"] ==
            marker["original_identity_id"] ||
            _reject("complete-envelope node changed original identity")
        identity = try
            IR.decode_wire(node["body"]["packed_identity"], expand)
        catch error
            _reject("complete-envelope identity expansion failed: " *
                    sprint(showerror, error))
        end
        identity["id"] == node["body"]["original_identity_id"] ||
            _reject("complete-envelope identity address changed")
        memo[artifact_id] = identity
        delete!(active, artifact_id)
        identity
    end
    expanded = try
        IR.decode_wire(root["body"]["packed_root"], expand)
    catch error
        _reject("complete-envelope root expansion failed: " *
                sprint(showerror, error))
    end
    raw = IR.canonical_stream_bytes(expanded)
    length(raw) == root["body"]["expanded_root_byte_count"] &&
        _sha256(raw) == root["body"]["expanded_root_sha256"] &&
        get(expanded, "schema", nothing) ==
            root["body"]["expanded_root_schema"] ||
        _reject("complete-envelope expanded bytes differ from their root")
    expanded
end

const _ATLAS_PROFILE_BINDING = Dict{String,Any}(
    "schema" => "atlas-profile-registry@v1",
    "registry_version" => "autotqft-atlas-profiles@proposal-3",
    "semantic_sha256" =>
        "0601662b4053d61a2ab2da71275ad9761e4f149119445f6200ac9be2f358fb9d",
)

const _PROPOSITION_ENTRIES = Dict{String,Any}(
    "N" => Dict{String,Any}(
        "applicabilities" => Any[Dict{String,Any}(
            "requires_profiles" => Any[], "subject_kind" => "based_ring")],
        "id" => "based_ring_identity",
        "value_profile" => "canonical-based-ring-reference@v1"),
    "F" => Dict{String,Any}(
        "composition" => "base_profile", "display_aliases" => Any[],
        "id" => "fusion_category",
        "local_obligations" => Any[
            "complete_exact_n_f_presentation", "exact_based_ring_axioms",
            "exact_associator_block_invertibility", "exact_pentagon",
            "exact_rigidity"],
        "parent_requirements" => Any[],
        "primary_data_layers" => Any["fusion_tensor_n", "associator_f"],
        "subject_kind" => "fusion_parent"),
    "R" => Dict{String,Any}(
        "composition" => "refinement_profile", "display_aliases" => Any[],
        "id" => "braided_fusion_category",
        "local_obligations" => Any[
            "complete_exact_r_presentation", "exact_hexagons",
            "exact_muger_center"],
        "parent_requirements" => Any[Dict{String,Any}(
            "profile" => "fusion_category", "subject_binding" => "exact_parent")],
        "primary_data_layers" => Any["braiding_r"],
        "subject_kind" => "braided_parent"),
)

const _CLAIM_SUBJECT_KIND = Dict(
    "N" => "based_ring", "F" => "fusion_parent", "R" => "braided_parent")
const _CLAIM_EQUIVALENCE = Dict(
    "N" => "unit-duality-layout-lexmin@v1",
    "F" => "equivalence@v1",
    "R" => "equivalence@v1-joint-fr-gauge@2")

function _validate_claim_key(identity, level, subject)
    _identity(
        identity, "autotqft.atlas.claim-key.successor@candidate-v2", "CK",
        "scientific-successor-claim-key-body@v1", "legacy claim key")
    body = _require_keys(identity["payload"], (
        "schema", "claim_contract", "subject_kind", "subject",
        "proposition", "semantic_context"), "legacy claim-key body")
    body["claim_contract"] == "successor-nfr-predicate-claims@candidate-v1" &&
        body["subject_kind"] == _CLAIM_SUBJECT_KIND[level] ||
        _reject("legacy claim key changed contract or subject kind")
    _same_exact(_identity_reference(body["subject"], "claim-key subject"),
                subject, "legacy claim-key subject")
    proposition = _require_keys(body["proposition"], (
        "schema", "atlas_profile_registry", "section", "entry"),
        "legacy claim-key proposition")
    expected_section = level == "N" ? "core_data" : "categorical_profiles"
    proposition["schema"] == "atlas-proposition-entry-reference@v2" &&
        proposition["atlas_profile_registry"] == _ATLAS_PROFILE_BINDING &&
        proposition["section"] == expected_section &&
        proposition["entry"] == _PROPOSITION_ENTRIES[level] ||
        _reject("legacy claim-key proposition changed")
    context = _require_keys(body["semantic_context"], (
        "schema", "hypotheses", "quantifier", "conventions",
        "equivalence_scope"), "legacy claim semantic context")
    context == Dict{String,Any}(
        "schema" => "scientific-claim-semantic-context@v2",
        "hypotheses" => Any[],
        "quantifier" => Dict{String,Any}(
            "schema" => "single-exact-subject-quantifier@v1"),
        "conventions" => Any[],
        "equivalence_scope" => Dict{String,Any}(
            "schema" => "scientific-claim-equivalence-scope@v2",
            "subject_identity_domain" => subject["domain"],
            "equivalence_profile" => _CLAIM_EQUIVALENCE[level])) ||
        _reject("legacy claim-key semantic context changed")
    identity
end

function _validate_compatibility_boundary(document, schema, payload_fields)
    expected = Set((
        "schema", "activation", "authority", "compatibility_scope",
        payload_fields..., _NO_AUTHORITY_FIELDS...))
    Set(String.(keys(_require_dict(document, "compatibility input")))) == expected ||
        _reject("compatibility input has the wrong exact field set")
    document["schema"] == schema &&
        document["activation"] == "differential-compatibility-only" &&
        document["compatibility_scope"] == _CLAIM_COMPATIBILITY_SCOPE &&
        document["authority"] ==
            "exact_legacy_claim_semantics_input_no_new_scientific_authority" ||
        _reject("claim compatibility input crossed its fixed boundary")
    _require_false_fields(document, _NO_AUTHORITY_FIELDS,
                          "claim compatibility input")
    document
end

function _validate_n_parent_claim(document, runtime_identity, subject_record)
    object = _require_keys(document,
        ("schema", "claim_id", "canonical_identity"), "N-parent claim")
    object["schema"] == "scientific-successor-claim-record@v1-candidate" ||
        _reject("N-parent claim has the wrong document schema")
    claim = _identity(
        object["canonical_identity"],
        "autotqft.atlas.claim-record.successor@candidate-v3", "CL",
        "scientific-successor-claim-record-body@v1", "N-parent claim")
    object["claim_id"] == claim["id"] ||
        _reject("N-parent claim outer address changed")
    subject = _validate_subject_record(subject_record)
    _same_exact(runtime_identity, subject["runtime"],
                "N-parent claim Atlas runtime")
    body = _require_keys(claim["payload"], (
        "schema", "activation", "runtime_contract", "claim_contract",
        "claim_level", "assertion", "augments", "supersedes",
        "complete_support_accounting", "released_authority",
        "product_authority"), "N-parent claim body")
    body["activation"] == "release-candidate" &&
        body["claim_contract"] == "successor-nfr-predicate-claims@candidate-v1" &&
        body["claim_level"] == "N" && body["augments"] == Any[] &&
        body["supersedes"] == Any[] &&
        body["complete_support_accounting"] === true &&
        body["released_authority"] === false &&
        body["product_authority"] === false ||
        _reject("N-parent claim crossed its candidate boundary")
    _same_exact(_identity_reference(body["runtime_contract"],
                                    "N-parent runtime"),
                runtime_identity, "N-parent runtime")
    assertion = _require_keys(body["assertion"], (
        "schema", "claim_key", "value", "primary_artifacts",
        "validity_proposition", "subject_support", "support_dependencies",
        "required_claims", "claim_scope"), "N-parent assertion")
    assertion["schema"] == "scientific-successor-claim-assertion@v1" ||
        _reject("N-parent assertion schema changed")
    key = _identity_reference(assertion["claim_key"], "N-parent claim key")
    _validate_claim_key(key, "N", subject["based_ring"])
    value = _require_keys(assertion["value"],
        ("schema", "value_profile", "exact_value"), "N-parent value")
    value["schema"] == "scientific-successor-claim-exact-value@v1" &&
        value["value_profile"] == "canonical-based-ring-reference@v1" ||
        _reject("N-parent exact value profile changed")
    _same_exact(_identity_reference(value["exact_value"], "N-parent value"),
                subject["based_ring"], "N-parent exact based ring")
    primary = assertion["primary_artifacts"]
    primary isa AbstractVector && length(primary) == 1 ||
        _reject("N-parent primary artifact accounting changed")
    primary_row = _require_keys(only(primary),
        ("schema", "role", "artifact_profile", "artifact"),
        "N-parent primary artifact")
    primary_row["schema"] ==
        "scientific-successor-claim-primary-artifact@v1" &&
        primary_row["role"] == "subject_coordinates" &&
        primary_row["artifact_profile"] == "n_coordinates" ||
        _reject("N-parent primary artifact changed profile")
    _same_exact(_identity_reference(primary_row["artifact"],
                                    "N-parent logical N"),
                subject["logical_n"], "N-parent logical N")
    _same_exact(_identity_reference(assertion["validity_proposition"],
                                    "N-parent validity"),
                subject["n_validity"], "N-parent validity proposition")
    record_identity = subject["identity"]
    _same_exact(_identity_reference(assertion["subject_support"],
                                    "N-parent subject support"),
                record_identity, "N-parent subject support")
    assertion["support_dependencies"] == Any[_identity_ref(record_identity)] &&
        assertion["required_claims"] == Any[] ||
        _reject("N-parent support/required-claim accounting changed")
    assertion["claim_scope"] == Dict{String,Any}(
        "schema" => "scientific-successor-claim-scope-boundary@v1",
        "single_valid_presentation_orbit_only" => true,
        "solution_family_exhaustion_computed" => false,
        "solution_set_orbit_partition_computed" => false,
        "global_braiding_enumeration_computed" => false,
        "category_census_completeness_computed" => false) ||
        _reject("N-parent claim scope changed")
    claim
end

function _validate_context_compatibility(
        document, logical_n, native_projection)
    expected = Set((
        "schema", "activation", "authority", "compatibility_scope",
        "context_relation_record", "subject_record", "equivalence_context",
        "context_relation_admission_receipt", "context_admission_manifest",
        _NO_AUTHORITY_FIELDS...))
    Set(String.(keys(_require_dict(
        document, "legacy context compatibility input")))) == expected ||
        _reject("legacy context compatibility input has the wrong field set")
    document["schema"] == _CONTEXT_COMPATIBILITY_SCHEMA &&
        document["activation"] == "differential-compatibility-only" &&
        document["authority"] ==
            "exact_atlas_n_context_input_no_new_scientific_authority" &&
        document["compatibility_scope"] == _CONTEXT_COMPATIBILITY_SCOPE ||
        _reject("legacy context compatibility input crossed its boundary")
    _require_false_fields(
        document, _NO_AUTHORITY_FIELDS, "legacy context compatibility input")

    subject = _validate_subject_record(document["subject_record"])
    relation = _validate_relation_record(document["context_relation_record"])
    context = _validate_equivalence_context(
        document["equivalence_context"], relation["runtime_components"])
    receipt = _validate_admission_receipt(
        document["context_relation_admission_receipt"])
    manifest = _validate_admission_manifest(
        document["context_admission_manifest"])

    _same_exact(subject["logical_n"], logical_n,
                "legacy context logical N")
    _same_exact(relation["subject"]["identity"], subject["identity"],
                "legacy context relation/subject")
    _same_exact(relation["logical_n"], logical_n,
                "legacy context relation/logical N")
    _same_exact(relation["equivalence_context"], context,
                "legacy context relation/context")
    _same_exact(receipt["record_identity"], relation["identity"],
                "legacy context relation receipt")
    haskey(manifest["records"], String(subject["identity"]["id"])) &&
        haskey(manifest["records"], String(relation["identity"]["id"])) &&
        haskey(manifest["receipts"],
               String(receipt["identity"]["id"])) ||
        _reject("legacy context manifest is not closed over its exact inputs")

    exact_pairs = (
        (document["subject_record"],
         native_projection["n_projection"]["subject_record"],
         "subject record"),
        (document["context_relation_record"],
         native_projection["relation_record"], "relation record"),
        (document["equivalence_context"],
         native_projection["equivalence_context"],
         "equivalence context"),
        (document["context_relation_admission_receipt"],
         native_projection["relation_receipt"], "relation receipt"),
        (document["context_admission_manifest"],
         native_projection["admission_manifest"], "admission manifest"),
    )
    for (left, right, label) in exact_pairs
        _same_exact(left, right,
                    "native/legacy compatibility " * label)
    end
    Dict{String,Any}(
        "subject" => subject, "relation" => relation,
        "context" => context, "receipt" => receipt,
        "manifest" => manifest,
    )
end

function _logical_coordinate(assurance_body, level)
    rows = [row["presentation"] for row in assurance_body["logical_coordinates"]
            if get(row, "level", nothing) == level]
    length(rows) == 1 ||
        _reject("C6 assurance logical coordinate is not unique for " * level)
    only(rows)
end

function _validate_legacy_compatibility(
        claim, support, semantic_subject, native_projection,
        references, bytes_by_id, documents)
    claim_body = claim["body"]
    level = String(claim_body["level"])

    key_input = _expand_complete_envelope_root(
        claim_body["semantic_claim_key_compatibility_root"],
        _CLAIM_COMPATIBILITY_SCOPE, references, bytes_by_id, documents)
    _validate_compatibility_boundary(
        key_input, _CLAIM_KEY_INPUT_SCHEMA,
        ("claim_level", "claim_key"))
    key_input["claim_level"] == level ||
        _reject("legacy claim-key compatibility input changed level")
    _validate_claim_key(key_input["claim_key"], level, semantic_subject)

    logical_n = native_projection["n_projection"]["logical_n"]
    context_input = _expand_complete_envelope_root(
        support["body"]["context_compatibility_root"],
        _CONTEXT_COMPATIBILITY_SCOPE, references, bytes_by_id, documents)
    _validate_context_compatibility(
        context_input, logical_n, native_projection)

    if level == "F"
        n_input = _expand_complete_envelope_root(
            claim_body["required_parent_claim"],
            _CLAIM_COMPATIBILITY_SCOPE, references, bytes_by_id, documents)
        _validate_compatibility_boundary(
            n_input, _N_PARENT_INPUT_SCHEMA, ("n_claim",))
        subject_record = native_projection["n_projection"]["subject_record"]
        atlas_runtime = native_projection["n_projection"][
            "subject_projection"]["runtime"]
        _validate_n_parent_claim(
            n_input["n_claim"], atlas_runtime, subject_record)
    end
    nothing
end

function _validate_resolved_claim_validation(
        document, references, bytes_by_id, documents,
        active = Set{String}(), validated = Set{String}())
    _validate_claim_validation(document)
    validation_id = String(document["claim_validation_id"])
    validation_id in validated && return document
    validation_id in active &&
        _reject("claim-validation parent graph contains a cycle")
    push!(active, validation_id)
    try
        body = document["body"]
        runtime = _resolved_document(
            references, bytes_by_id, documents, body["runtime_contract"],
            RUNTIME_SCHEMA, "resolved claim-validation Runtime")
        _validate_resolved_runtime(runtime, references, bytes_by_id, documents)
        assurance = _resolved_document(
            references, bytes_by_id, documents, body["c6_assurance"],
            L49.ASSURANCE_SCHEMA, "resolved C6 assurance")
        try
            L49._validate_resolved_assurance(
                assurance, references, bytes_by_id, documents)
        catch error
            _reject("resolved C6 assurance failed predecessor replay: " *
                    sprint(showerror, error))
        end
        n_support = _resolved_document(
            references, bytes_by_id, documents, body["native_n_support"],
            N_SUPPORT_SCHEMA, "resolved native N support")
        n_projection = _validate_resolved_n_support(
            n_support, references, bytes_by_id, documents)
        context_support = _resolved_document(
            references, bytes_by_id, documents,
            body["native_equivalence_context"], CONTEXT_SUPPORT_SCHEMA,
            "resolved native equivalence context")
        context_projection = _validate_resolved_context_support(
            context_support, references, bytes_by_id, documents)

        claim = _resolved_document(
            references, bytes_by_id, documents, body["primary_claim"],
            L37.CLAIM_SCHEMA, "claim-validation primary claim")
        try
            L37._validate_claim(claim)
        catch error
            _reject("primary claim failed predecessor validation: " *
                    sprint(showerror, error))
        end
        claim_body = claim["body"]
        support = _resolved_document(
            references, bytes_by_id, documents, claim_body["support_record"],
            L37.SUPPORT_SCHEMA, "claim-validation primary support")
        try
            L37._validate_support(support)
        catch error
            _reject("primary support failed predecessor validation: " *
                    sprint(showerror, error))
        end
        semantic_subject_document = _resolved_document(
            references, bytes_by_id, documents, body["semantic_subject"],
            L37.SEMANTIC_SUBJECT_SCHEMA,
            "claim-validation semantic subject")
        subject_body = try
            L37._validate_semantic_subject(semantic_subject_document)["body"]
        catch error
            _reject("semantic subject failed predecessor validation: " *
                    sprint(showerror, error))
        end
        _resolved_document(
            references, bytes_by_id, documents,
            subject_body["based_ring_identity"],
            L37.BASED_RING_IDENTITY_SCHEMA,
            "claim-validation semantic based ring")
        semantic_subject = try
            L37._reconstruct_semantic_subject(
                semantic_subject_document, documents)
        catch error
            _reject("semantic subject SP2 reconstruction failed: " *
                    sprint(showerror, error))
        end

        assurance_body = assurance["body"]
        level = String(assurance_body["level"])
        route = String(assurance_body["route"])
        level == body["level"] && route == body["route"] &&
            claim_body["level"] == level ||
            _reject("claim validation changed its assured route or level")
        runtime_reference = _reference_for_document(
            runtime, "runtime_id", RUNTIME_SCHEMA)
        n_reference = _reference_for_document(
            n_support, "n_support_id", N_SUPPORT_SCHEMA)
        context_reference = _reference_for_document(
            context_support, "context_support_id", CONTEXT_SUPPORT_SCHEMA)
        body["runtime_contract"] == n_support["body"]["runtime_contract"] &&
            body["runtime_contract"] ==
                context_support["body"]["runtime_contract"] &&
            context_support["body"]["native_n_support"] == n_reference ||
            _reject("claim validation changed native Runtime/N/context parentage")
        runtime["body"]["base_assurance_runtime_contract"] ==
            assurance_body["assurance_runtime"] ||
            _reject("native Runtime names a different assurance Runtime")
        assurance_body["primary_claim"] == body["primary_claim"] &&
            assurance_body["semantic_subject"] == body["semantic_subject"] ||
            _reject("claim validation changed its assured claim or subject")
        _logical_coordinate(assurance_body, "N") ==
            n_support["body"]["logical_n"] ||
            _reject("claim validation changed the assured logical N")
        _same_exact(
            n_projection["based_ring"],
            semantic_subject["payload"]["based_ring_identity"],
            "claim-validation based ring")

        _validate_legacy_compatibility(
            claim, support, semantic_subject, context_projection,
            references, bytes_by_id, documents)

        fusion_reference = nothing
        if level == "F"
            body["fusion_claim_validation"] === nothing ||
                _reject("F claim validation acquired a fusion parent")
        else
            fusion = _resolved_document(
                references, bytes_by_id, documents,
                body["fusion_claim_validation"], CLAIM_VALIDATION_SCHEMA,
                "resolved R-to-F claim-validation parent")
            _validate_resolved_claim_validation(
                fusion, references, bytes_by_id, documents,
                active, validated)
            fusion_body = fusion["body"]
            fusion_body["level"] == "F" &&
                fusion_body["route"] == route &&
                fusion_body["runtime_contract"] == runtime_reference &&
                fusion_body["native_n_support"] == n_reference &&
                fusion_body["native_equivalence_context"] ==
                    context_reference &&
                fusion_body["c6_assurance"] ==
                    assurance_body["fusion_assurance"] &&
                fusion_body["primary_claim"] ==
                    claim_body["required_parent_claim"] ||
                _reject("R claim validation changed its exact F parent chain")
            fusion_reference = _reference_for_document(
                fusion, "claim_validation_id", CLAIM_VALIDATION_SCHEMA)
        end

        expected_body = Dict{String,Any}(
            "activation" => "proposal-only",
            "authority" => _CLAIM_VALIDATION_AUTHORITY,
            "route" => route,
            "level" => level,
            "claim_validation_profile" => level == "F" ?
                "fusion-category-assured-native-context-validated@candidate-v1" :
                "braided-fusion-category-assured-native-context-validated@candidate-v1",
            "runtime_contract" => runtime_reference,
            "c6_assurance" => _reference_for_document(
                assurance, "assurance_id", L49.ASSURANCE_SCHEMA),
            "primary_claim" => _reference_for_document(
                claim, "claim_id", L37.CLAIM_SCHEMA),
            "semantic_subject" => _reference_for_document(
                semantic_subject_document, "semantic_subject_id",
                L37.SEMANTIC_SUBJECT_SCHEMA),
            "native_n_support" => n_reference,
            "native_equivalence_context" => context_reference,
            "fusion_claim_validation" => fusion_reference,
            "asserted_proposition" => assurance_body["asserted_proposition"],
            "primary_claim_validated" => true,
            "c6_assurance_consumed" => true,
            "native_n_support_consumed" => true,
            "native_equivalence_context_consumed" => true,
            "candidate_admission_prerequisites_validated" => true,
            "claim_validation_recomputed_category_algebra" => false,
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
        _same_exact(body, expected_body,
                    "resolved native claim-validation reconstruction")
        push!(validated, validation_id)
    finally
        delete!(active, validation_id)
    end
    document
end

function _validate_new_joins(references, bytes_by_id, documents)
    new_documents = [document for document in values(documents)
                     if document isa AbstractDict &&
                        get(document, "schema", nothing) in _NEW_SCHEMAS]
    runtimes = [document for document in new_documents
                if document["schema"] == RUNTIME_SCHEMA]
    n_supports = [document for document in new_documents
                  if document["schema"] == N_SUPPORT_SCHEMA]
    contexts = [document for document in new_documents
                if document["schema"] == CONTEXT_SUPPORT_SCHEMA]
    validations = [document for document in new_documents
                   if document["schema"] == CLAIM_VALIDATION_SCHEMA]
    length(runtimes) == 1 && length(n_supports) == 2 &&
        length(contexts) == 2 && length(validations) == 4 ||
        _reject("layer-58 graph changed its Runtime/N/context/claim surface")
    runtime = only(runtimes)
    _validate_resolved_runtime(runtime, references, bytes_by_id, documents)
    runtime_reference = _reference_for_document(
        runtime, "runtime_id", RUNTIME_SCHEMA)
    for support in n_supports
        support["body"]["runtime_contract"] == runtime_reference ||
            _reject("native N support selected another Runtime")
        _validate_resolved_n_support(
            support, references, bytes_by_id, documents)
    end
    for context in contexts
        context["body"]["runtime_contract"] == runtime_reference ||
            _reject("native context selected another Runtime")
        _validate_resolved_context_support(
            context, references, bytes_by_id, documents)
    end

    by_key = Dict{Tuple{String,String},Any}()
    consumed_n = Set{String}()
    consumed_context = Set{String}()
    active = Set{String}()
    validated = Set{String}()
    for document in validations
        body = document["body"]
        key = (String(body["route"]), String(body["level"]))
        haskey(by_key, key) &&
            _reject("layer-58 repeats a route/level claim validation")
        by_key[key] = document
        push!(consumed_n, String(body["native_n_support"]["artifact_id"]))
        push!(consumed_context,
              String(body["native_equivalence_context"]["artifact_id"]))
        _validate_resolved_claim_validation(
            document, references, bytes_by_id, documents,
            active, validated)
    end
    expected_keys = Set((
        ("scalar_category", "F"), ("scalar_category", "R"),
        ("a1_symmetry", "F"), ("a1_symmetry", "R")))
    Set(keys(by_key)) == expected_keys ||
        _reject("layer-58 changed its complete route/level validation surface")
    for route in ("scalar_category", "a1_symmetry")
        fusion = by_key[(route, "F")]["body"]
        braided = by_key[(route, "R")]["body"]
        fusion["native_n_support"] == braided["native_n_support"] &&
            fusion["native_equivalence_context"] ==
                braided["native_equivalence_context"] ||
            _reject("F/R native support differs within one route")
    end
    Set(String(document["n_support_id"]) for document in n_supports) ==
        consumed_n || _reject("a native N support is unconsumed")
    Set(String(document["context_support_id"]) for document in contexts) ==
        consumed_context || _reject("a native context support is unconsumed")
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
    "terminal_profile_registry", "layer58_profile_registry_id",
    "terminal_profile_count", "layer_profile_count",
    "excluded_terminal_profile_count", "physical_artifact_count",
    "physical_occurrence_count", "layer_artifact_count",
    "layer_occurrence_count", "layer_profiles",
    "excluded_terminal_profiles", "layer_artifact_ids",
    "layer_dependency_occurrences", "all_terminal_bytes_hash_checked",
    "generic_terminal_graph_validated", "fixed49_replay_consumed",
    "native9_identity_validation_replayed",
    "native9_typed_occurrence_extraction_replayed",
    "native_runtime_source_bindings_replayed",
    "n_based_ring_mathematics_recomputed",
    "canonical_based_ring_recomputed", "complete_aut_n_action_recomputed",
    "subject_relation_admission_joins_replayed",
    "resolved_f_r_claim_joins_replayed",
    "legacy_compatibility_roots_roundtripped",
    "historical_e3_evidence_validated",
    "independent_layer58_implementation",
    "independent_layer58_execution_observed",
    "e3_certificate_replayed", "f_r_category_algebra_recomputed",
    "solution_family_exhaustion_computed", "global_quotient_computed",
    "complete_terminal_profile_replay", "independent_full_release_closure",
    "complete_authority_acceptance_closure",
    "complete_execution_influence_closure", "exact_source_byte_closure",
    "complete_artifact_occurrence_release_closure",
    "portable_package_complete", "out_of_package_trust_selected",
    "fresh_release_replay_complete", "scientific_authority",
    "release_authority", "admission_authority", "current_view_authority",
    "writer_authority", "product_authority", "external_union_authority",
    "genesis_authority",
)

function layer58_receipt(result::Layer58ReplayResult)
    body = Dict{String,Any}(
        "activation" => "local-independent-layer-replay-candidate",
        "authority" =>
            "independent_58_profile_subset_replay_no_scientific_or_release_authority",
        "terminal_manifest" => L37._terminal_manifest_reference(),
        "terminal_root" => L37._terminal_root_reference(),
        "terminal_profile_registry" => L37._terminal_registry_reference(),
        "layer58_profile_registry_id" => LAYER58_PROFILE_REGISTRY_ID,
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
        "fixed49_replay_consumed" => true,
        "native9_identity_validation_replayed" => true,
        "native9_typed_occurrence_extraction_replayed" => true,
        "native_runtime_source_bindings_replayed" => true,
        "n_based_ring_mathematics_recomputed" =>
            result.n_based_ring_mathematics_recomputed,
        "canonical_based_ring_recomputed" =>
            result.canonical_based_ring_recomputed,
        "complete_aut_n_action_recomputed" =>
            result.complete_aut_n_action_recomputed,
        "subject_relation_admission_joins_replayed" => true,
        "resolved_f_r_claim_joins_replayed" => true,
        "legacy_compatibility_roots_roundtripped" => true,
        "historical_e3_evidence_validated" => true,
        "independent_layer58_implementation" => true,
        "independent_layer58_execution_observed" => true,
        "e3_certificate_replayed" => result.e3_certificate_replayed,
        "f_r_category_algebra_recomputed" =>
            result.f_r_category_algebra_recomputed,
        "solution_family_exhaustion_computed" => false,
        "global_quotient_computed" => false,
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
        "release_authority" => result.release_authority,
        "admission_authority" => false,
        "current_view_authority" => false,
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
    validate_layer58_receipt(document)
end

function validate_layer58_receipt(document)
    object = _require_keys(
        document,
        ("schema", "canonicalizer", "digest_algorithm", "receipt_id", "body"),
        "layer-58 receipt")
    object["schema"] == RECEIPT_SCHEMA &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" ||
        _reject("layer-58 receipt header changed")
    body = _require_keys(object["body"], _RECEIPT_BODY_FIELDS,
                         "layer-58 receipt body")
    object["receipt_id"] == _RECEIPT_PREFIX * _sha256(
        IR.canonical_stream_bytes(Any[_RECEIPT_TAG, body])) ||
        _reject("layer-58 receipt ID does not bind its complete body")
    body["activation"] == "local-independent-layer-replay-candidate" &&
        body["authority"] ==
            "independent_58_profile_subset_replay_no_scientific_or_release_authority" &&
        body["terminal_manifest"] == L37._terminal_manifest_reference() &&
        body["terminal_root"] == L37._terminal_root_reference() &&
        body["terminal_profile_registry"] ==
            L37._terminal_registry_reference() &&
        body["layer58_profile_registry_id"] == LAYER58_PROFILE_REGISTRY_ID &&
        body["terminal_profile_count"] == 85 &&
        body["layer_profile_count"] == 58 &&
        body["excluded_terminal_profile_count"] == 27 &&
        body["physical_artifact_count"] == 1015 &&
        body["physical_occurrence_count"] == 6639 &&
        body["layer_artifact_count"] == 951 &&
        body["layer_occurrence_count"] == 1905 ||
        _reject("layer-58 receipt changed its fixed terminal scope")
    body["layer_profiles"] == sort(collect(_LAYER58_SCHEMAS)) ||
        _reject("layer-58 receipt changed its explicit profile set")
    excluded = body["excluded_terminal_profiles"]
    excluded isa AbstractVector && length(excluded) == 27 &&
        excluded == sort(unique(String.(excluded))) &&
        isempty(intersect(Set(String.(excluded)), _LAYER58_SCHEMAS)) ||
        _reject("layer-58 receipt changed its excluded profile set")
    artifact_ids = body["layer_artifact_ids"]
    artifact_ids isa AbstractVector && length(artifact_ids) == 951 &&
        artifact_ids == sort(unique(String.(artifact_ids))) ||
        _reject("layer-58 receipt artifact set is not canonical and complete")
    rows = body["layer_dependency_occurrences"]
    rows isa AbstractVector && length(rows) == 1905 ||
        _reject("layer-58 receipt occurrence set changed cardinality")
    keys = Tuple{String,String,String,String}[]
    for row in rows
        item = _require_keys(row, (
            "dependent_artifact_id", "occurrence", "role",
            "dependency_artifact_id"), "layer-58 receipt occurrence")
        push!(keys, (
            String(item["dependent_artifact_id"]), String(item["occurrence"]),
            String(item["role"]), String(item["dependency_artifact_id"])))
    end
    keys == sort(unique(keys)) ||
        _reject("layer-58 receipt occurrences are not a canonical set")
    for field in (
            "all_terminal_bytes_hash_checked", "generic_terminal_graph_validated",
            "fixed49_replay_consumed", "native9_identity_validation_replayed",
            "native9_typed_occurrence_extraction_replayed",
            "native_runtime_source_bindings_replayed",
            "n_based_ring_mathematics_recomputed",
            "canonical_based_ring_recomputed",
            "complete_aut_n_action_recomputed",
            "subject_relation_admission_joins_replayed",
            "resolved_f_r_claim_joins_replayed",
            "legacy_compatibility_roots_roundtripped",
            "historical_e3_evidence_validated",
            "independent_layer58_implementation",
            "independent_layer58_execution_observed")
        body[field] === true ||
            _reject("layer-58 receipt omitted positive scoped evidence")
    end
    for field in (
            "e3_certificate_replayed", "f_r_category_algebra_recomputed",
            "solution_family_exhaustion_computed", "global_quotient_computed",
            "complete_terminal_profile_replay", "independent_full_release_closure",
            "complete_authority_acceptance_closure",
            "complete_execution_influence_closure", "exact_source_byte_closure",
            "complete_artifact_occurrence_release_closure",
            "portable_package_complete", "out_of_package_trust_selected",
            "fresh_release_replay_complete", "scientific_authority",
            "release_authority", "admission_authority",
            "current_view_authority", "writer_authority", "product_authority",
            "external_union_authority", "genesis_authority")
        body[field] === false ||
            _reject("layer-58 receipt crossed its no-authority boundary")
    end
    object
end

"""Replay the first 58 profiles inside the fixed 85-profile terminal archive."""
function replay_terminal_layer58(
        archive_directory::AbstractString,
        manifest_id::AbstractString = TERMINAL_MANIFEST_ID)
    predecessor = try
        L49.replay_terminal_layer49(archive_directory, manifest_id)
    catch error
        _reject("fixed layer-49 predecessor replay failed: " *
                sprint(showerror, error))
    end
    predecessor.layer_profile_count == 49 ||
        _reject("layer-49 predecessor profile scope changed")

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
        _reject("layer-49 predecessor selected another terminal root")
    registry = validate_layer58_registry(
        IR.parse_exact_json_bytes(bytes_by_id[registry_id]))
    registry["registry_id"] == registry_id ||
        _reject("terminal registry outer address changed")
    descriptors = IR._descriptor_map(registry)
    layer_profiles = sort(collect(_LAYER58_SCHEMAS))
    excluded_profiles = sort(collect(
        setdiff(Set(keys(descriptors)), _LAYER58_SCHEMAS)))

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
            _reject("native N/context artifact is not canonical exact JSON: " *
                    sprint(showerror, error))
        end
        validated_document, occurrences = _validate_new_artifact(
            schema, document, artifact_id, raw)
        try
            IR._validate_embedded_reference_bindings(
                validated_document, references)
        catch error
            _reject("native N/context embedded reference binding failed: " *
                    sprint(showerror, error))
        end
        documents[artifact_id] = validated_document
        rules = IR._profile_rules(descriptors[schema])
        seen = Set{String}()
        for occurrence in occurrences
            occurrence.dependent_artifact_id == artifact_id ||
                _reject("native profile emitted an occurrence for another artifact")
            occursin(IR._OCCURRENCE_RE, occurrence.occurrence) ||
                _reject("native profile emitted an invalid occurrence key")
            occurrence.occurrence in seen &&
                _reject("native profile repeated an occurrence key")
            push!(seen, occurrence.occurrence)
            targets = get(rules, occurrence.role, nothing)
            targets === nothing &&
                _reject("native profile emitted an unregistered dependency role")
            target = get(references, occurrence.dependency_artifact_id, nothing)
            target === nothing &&
                _reject("native occurrence target has no exact bytes")
            target["artifact_schema"] in targets ||
                _reject("native occurrence target has the wrong profile")
            push!(extracted_new, occurrence)
        end
    end
    _validate_new_joins(references, bytes_by_id, documents)

    layer_artifact_ids = sort(vcat(
        copy(predecessor.layer_artifact_ids), new_artifact_ids))
    length(layer_artifact_ids) == length(unique(layer_artifact_ids)) ||
        _reject("layer-58 artifact union contains a duplicate")
    extracted = vcat(copy(predecessor.layer_occurrences), extracted_new)
    sort!(extracted; by = _edge_key)
    declared = IR.DependencyOccurrence[]
    for edge in manifest["body"]["dependency_occurrences"]
        dependent = String(edge["dependent_artifact_id"])
        reference = references[dependent]
        String(reference["artifact_schema"]) in _LAYER58_SCHEMAS || continue
        push!(declared, IR.DependencyOccurrence(
            dependent, String(edge["occurrence"]), String(edge["role"]),
            String(edge["dependency_artifact_id"])))
    end
    extracted == declared ||
        _reject("terminal manifest differs from layer-58 extracted occurrences")
    length(new_artifact_ids) == 23 && length(extracted_new) == 348 ||
        _reject("nine native profiles changed their artifact/occurrence surface")
    expected_layer_artifact_ids = sort(String[
        artifact_id for (artifact_id, reference) in references
        if String(reference["artifact_schema"]) in _LAYER58_SCHEMAS])
    length(layer_profiles) == 58 && length(excluded_profiles) == 27 &&
        layer_artifact_ids == expected_layer_artifact_ids ||
        _reject("layer-58 terminal profile/artifact projection changed")

    Layer58ReplayResult(
        manifest_id, registry_id, 58, length(registry["body"]["profiles"]) - 58,
        length(references), length(manifest["body"]["dependency_occurrences"]),
        length(layer_artifact_ids), length(extracted), layer_profiles,
        excluded_profiles, layer_artifact_ids, extracted,
        false, true, true, true, false, false, false, false, false)
end

end # module ScalarA1ReleaseIndependentLayer58Replay
