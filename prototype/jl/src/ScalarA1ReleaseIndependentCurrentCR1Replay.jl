"""Independent one-pass replay of the flat-current 33-profile CR-1 archive.

This reader validates the fixed 30-profile scalar/A1 archive surface plus the
three reviewed flat-current provenance registries and their source-bound
Runtime. It does not load the later release/admission/current88 replay ladder.

The result is exact-byte, typed-occurrence, and retained-join evidence only.
It does not recompute category algebra and grants no scientific, release,
admission, writer, product, census, novelty, external-union, or genesis
authority.
"""
module ScalarA1ReleaseIndependentCurrentCR1Replay

import SHA

include(joinpath(@__DIR__, "CompleteEnvelopeIndependentReplay.jl"))
using .CompleteEnvelopeIndependentReplay

const IR = CompleteEnvelopeIndependentReplay
const CI = CompleteEnvelopeIndependentReplay.CanonicalIdentity

export CurrentCR1ReplayRejected, validate_current33_registry,
       replay_current_cr1_archive, CURRENT_CR1_PROFILE_REGISTRY_ID

const CURRENT_CR1_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "49bfafccc3cd0bf52db73af06d8fe2c696e4e244c2671adeb9f11f15b4e71dea"
const CURRENT_CR1_PROFILE_COUNT = 33

const IDENTITY_REGISTRY_SCHEMA = "identity-domain-registry@v1"
const SUBJECT_REGISTRY_SCHEMA =
    "atlas-subject-artifact-current-registry@v1-candidate"
const COMPONENT_REGISTRY_SCHEMA =
    "atlas-validator-component-current-registry@v1-candidate"
const _CURRENT_PROVENANCE_SCHEMAS = Set((
    IDENTITY_REGISTRY_SCHEMA,
    SUBJECT_REGISTRY_SCHEMA,
    COMPONENT_REGISTRY_SCHEMA,
))
const _BASE30_SCHEMAS = union(
    copy(IR._BUILTIN_EXACT_JSON_PROFILES),
    Set(first.(IR._SOURCE_PROFILE_ROWS)),
    Set((
        IR.RUNTIME_CONTRACT_SCHEMA,
        IR.IDENTITY_NODE_SCHEMA,
        IR.LOGICAL_ROOT_SCHEMA,
    )))
const _CURRENT_CR1_SCHEMAS =
    union(copy(_BASE30_SCHEMAS), _CURRENT_PROVENANCE_SCHEMAS)

const _IDENTITY_RAW_SHA256 =
    "696021679b18967047b9a53cefe379a0df094558882462cd79bc3ef7f7dd41d7"
const _SUBJECT_RAW_SHA256 =
    "b053a985733859f57c7cc9bb71612eca58fbb1cea281b86e31739965dffa9e04"
const _COMPONENT_RAW_SHA256 =
    "12991a4a740052771b70b4fba3736a7fc8da5f7171f380ecc0d7dcf426775520"
const _IDENTITY_ARTIFACT_ID =
    "identity-domain-registry-current-sha256-" * _IDENTITY_RAW_SHA256
const _SUBJECT_ARTIFACT_ID =
    "atlas-subject-artifact-current-sha256-" * _SUBJECT_RAW_SHA256
const _COMPONENT_ARTIFACT_ID =
    "atlas-validator-component-current-sha256-" * _COMPONENT_RAW_SHA256

const _CURRENT_CR1_RUNTIME_ID =
    "atlas-runtime-contract-v2-sha256-" *
    "03bc77c08b63f8ffcb486f3afd741bc46374347ade0b4e6b76fe04af5d335e56"
const _CURRENT_CR1_PROFILE_REGISTRY_ID = CURRENT_CR1_PROFILE_REGISTRY_ID
const _CURRENT_CR1_RUNTIME_TAG = "autotqft-atlas-runtime-contract@v2"
const _CURRENT_CR1_RUNTIME_PREFIX = "atlas-runtime-contract-v2-sha256-"
const _CURRENT_CR1_COMPONENT_TAG = "autotqft-cr1-runtime-component@v1"
const _CURRENT_CR1_COMPONENT_PREFIX = "cr1-runtime-component-sha256-"

const _CURRENT_RUNTIME_SELECTION_PATHS = (
    "prototype/atlas_runtime_contract_current_candidate.py",
    "prototype/atlas_runtime_contract_current_candidate.json",
    "prototype/atlas_subject_artifact_current_candidate.py",
    "prototype/atlas_subject_artifact_current_candidate.json",
    "prototype/atlas_validator_component_current_candidate.py",
    "prototype/atlas_validator_component_current_candidate.json",
    "prototype/atlas_validator_component_current_runtime.py",
    "prototype/identity_domain_registry_current_candidate.py",
    "prototype/identity_domain_registry_current_candidate.json",
    "prototype/schemas/atlas_runtime_contract_v2_candidate.schema.json",
    "prototype/closed_artifact_archive.py",
    "prototype/solver_verifier_cr1_archive.py",
    "prototype/solver_verifier_cr1_fresh_replay.py",
    "prototype/solver_verifier_cr1_runtime_adapter.py",
    "prototype/complete_envelope_a1_oracle_capture.py",
    "prototype/complete_envelope_a1_fresh_replay.py",
    "prototype/complete_envelope_a1_scientific_crosswalk.py",
    "prototype/complete_envelope_a1_differential.py",
    "prototype/schemas/complete_envelope_a1_differential_v1_candidate.schema.json",
    "prototype/schemas/closed_artifact_fresh_process_replay_request_v1_candidate.schema.json",
    "prototype/schemas/closed_artifact_fresh_process_replay_receipt_v1_candidate.schema.json",
    "prototype/schemas/closed_artifact_durable_archive_result_v1_candidate.schema.json",
    "prototype/schemas/closed_artifact_collision_quarantine_v1_candidate.schema.json",
)

const _CURRENT_REFERENCE_FIELD_ROLES = merge(
    copy(IR._COMPACT_REFERENCE_FIELD_ROLES), Dict(
        "current_registry" => "runtime_component_registry_snapshot",
        "identity_domain_registry" => "identity_domain_registry",
        "subject_artifact_registry" => "subject_artifact_registry",
    ))

struct CurrentCR1ReplayRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::CurrentCR1ReplayRejected) =
    print(io, error.message)

_reject(message) = throw(CurrentCR1ReplayRejected(String(message)))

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

function _require_false_fields(value, fields, label)
    for field in fields
        get(value, field, nothing) === false ||
            _reject(label * " crossed " * String(field))
    end
    nothing
end

function _require_string(value, label)
    value isa AbstractString && !isempty(value) ||
        _reject(label * " is not a nonempty string")
    String(value)
end

function _parse_json_line(raw, label)
    raw isa AbstractVector{UInt8} && !isempty(raw) && raw[end] == 0x0a ||
        _reject(label * " is not one canonical JSON line")
    payload = raw[1:end-1]
    !isempty(payload) && payload[end] != 0x0a ||
        _reject(label * " has an empty or repeated transport newline")
    document = try
        IR.parse_exact_json_bytes(payload)
    catch error
        _reject(label * " is not canonical exact JSON: " * sprint(showerror, error))
    end
    IR.canonical_stream_bytes(document) == payload ||
        _reject(label * " is not canonical exact JSON")
    document
end

function _current_descriptor(schema, identity_profile, rules)
    Dict{String,Any}(
        "artifact_schema" => String(schema),
        "media_type" => "application/json",
        "byte_validation_profile" => "autotqft-exact-json-line@v1",
        "identity_validation_profile" => String(identity_profile),
        "dependency_extraction_profile" =>
            "exact-compact-reference-occurrences@v1",
        "dependency_rules" => Any[
            Dict{String,Any}(
                "role" => String(role),
                "target_artifact_schemas" => String[String.(targets)...],
            ) for (role, targets) in rules],
    )
end

function _expected_current_descriptors()
    Dict{String,Any}(
        IDENTITY_REGISTRY_SCHEMA => _current_descriptor(
            IDENTITY_REGISTRY_SCHEMA,
            "existing-exact-document-identity-identity-domain-registry@v1@v1",
            ()),
        SUBJECT_REGISTRY_SCHEMA => _current_descriptor(
            SUBJECT_REGISTRY_SCHEMA,
            "existing-exact-document-identity-atlas-subject-artifact-current-registry@v1-candidate@v1",
            (("identity_domain_registry", (IDENTITY_REGISTRY_SCHEMA,)),)),
        COMPONENT_REGISTRY_SCHEMA => _current_descriptor(
            COMPONENT_REGISTRY_SCHEMA,
            "existing-exact-document-identity-atlas-validator-component-current-registry@v1-candidate@v1",
            (
                ("identity_domain_registry", (IDENTITY_REGISTRY_SCHEMA,)),
                ("subject_artifact_registry", (SUBJECT_REGISTRY_SCHEMA,)),
            )),
    )
end

function _validate_current_runtime_descriptor(descriptor)
    projected = _copy_exact(descriptor)
    rules = projected["dependency_rules"]
    snapshot = Any[row for row in rules
                   if row["role"] == "runtime_component_registry_snapshot"]
    length(snapshot) == 1 && only(snapshot) == Dict{String,Any}(
        "role" => "runtime_component_registry_snapshot",
        "target_artifact_schemas" => Any[COMPONENT_REGISTRY_SCHEMA]) ||
        _reject("current Runtime descriptor changed its typed snapshot role")
    projected["dependency_rules"] = Any[
        row for row in rules
        if row["role"] != "runtime_component_registry_snapshot"]
    try
        IR._require_exact_runtime_descriptor(projected)
    catch error
        _reject("current Runtime descriptor changed its historical semantic core: " *
                sprint(showerror, error))
    end
    descriptor
end

function validate_current33_registry(registry)
    document = try
        IR.validate_profile_registry(registry)
    catch error
        _reject("current CR-1 registry failed generic exact validation: " *
                sprint(showerror, error))
    end
    document["registry_id"] == CURRENT_CR1_PROFILE_REGISTRY_ID &&
        length(document["body"]["profiles"]) == CURRENT_CR1_PROFILE_COUNT ||
        _reject("current CR-1 registry changed its exact identity or count")
    descriptors = IR._descriptor_map(document)
    Set(keys(descriptors)) == _CURRENT_CR1_SCHEMAS ||
        _reject("current CR-1 registry has a missing or extra profile")

    projected = _copy_exact(document)
    projected["body"]["profiles"] = Any[]
    for row in document["body"]["profiles"]
        schema = String(row["artifact_schema"])
        schema in _CURRENT_PROVENANCE_SCHEMAS && continue
        item = _copy_exact(row)
        if schema == IR.RUNTIME_CONTRACT_SCHEMA
            item["dependency_rules"] = Any[
                rule for rule in item["dependency_rules"]
                if rule["role"] != "runtime_component_registry_snapshot"]
        end
        push!(projected["body"]["profiles"], item)
    end
    projected["registry_id"] = IR._FIXED_PROFILE_REGISTRY_ID
    try
        IR.validate_profile_registry(projected)
    catch error
        _reject("current CR-1 registry does not project exactly to frozen 30: " *
                sprint(showerror, error))
    end
    length(projected["body"]["profiles"]) == 30 ||
        _reject("current CR-1 frozen projection changed cardinality")
    _validate_current_runtime_descriptor(
        descriptors[IR.RUNTIME_CONTRACT_SCHEMA])
    for (schema, expected) in _expected_current_descriptors()
        get(descriptors, schema, nothing) == expected ||
            _reject("current CR-1 provenance descriptor changed for " * schema)
    end
    document
end

function _visit_current_references(visitor, value, path=())
    if IR._is_artifact_reference(value)
        visitor(IR.validate_artifact_reference(value), path)
        return
    end
    if value isa AbstractDict
        all(key -> key isa AbstractString, keys(value)) ||
            _reject("current exact JSON has a non-string key")
        for key in sort(String.(collect(keys(value))))
            _visit_current_references(visitor, value[key], (path..., key))
        end
    elseif value isa AbstractVector
        for (one_based, item) in enumerate(value)
            _visit_current_references(
                visitor, item, (path..., one_based - 1))
        end
    end
    nothing
end

function _current_reference_role(path)
    for value in Iterators.reverse(path)
        value isa AbstractString || continue
        field = String(value)
        if field == "artifact" && any(item -> item == "components", path)
            return "validator_component"
        end
        return get(_CURRENT_REFERENCE_FIELD_ROLES, field, "embedded_artifact")
    end
    "embedded_artifact"
end

function _current_reference_occurrences(document, artifact_id)
    occurrences = IR.DependencyOccurrence[]
    _visit_current_references(document) do reference, path
        push!(occurrences, IR.DependencyOccurrence(
            String(artifact_id), IR._path_occurrence(path),
            _current_reference_role(path), String(reference["artifact_id"])))
    end
    occurrences
end

function _validate_identity_registry(document, raw, artifact_id)
    artifact_id == _IDENTITY_ARTIFACT_ID &&
        length(raw) == 49363 && _sha256(raw) == _IDENTITY_RAW_SHA256 ||
        _reject("flat-current identity registry changed its reviewed bytes")
    object = _require_keys(document, (
        "schema", "registry_version", "activation", "profile_set",
        "file_encoding", "entries"), "flat-current identity registry")
    object["schema"] == IDENTITY_REGISTRY_SCHEMA &&
        object["registry_version"] ==
            "autotqft-identity-domains@current-candidate-1" &&
        object["activation"] == "proposal-only" &&
        object["profile_set"] ==
            "autotqft-theory-successor-identity-surfaces@v1" &&
        object["file_encoding"] == "autotqft-exact-json-line@v1" ||
        _reject("flat-current identity registry header changed")
    entries = object["entries"]
    entries isa AbstractVector && length(entries) == 125 ||
        _reject("flat-current identity registry entry count changed")
    keys = Tuple{String,String,String,String}[]
    domains = String[]
    for row in entries
        item = _require_keys(row, (
            "canonicalizer", "digest_algorithm", "domain",
            "equivalence_ruleset", "identity_profile", "namespace",
            "object_kind", "value_language"),
            "flat-current identity registry entry")
        item["canonicalizer"] == "autotqft-exact-json@v1" &&
            item["digest_algorithm"] == "sha256" &&
            item["value_language"] == "autotqft-exact-json-values@v1" &&
            occursin(r"^[a-z0-9][a-z0-9._@/-]*$", String(item["domain"])) &&
            occursin(r"^[A-Z][A-Z0-9]*$", String(item["namespace"])) &&
            occursin(r"^[a-z][a-z0-9_]*$", String(item["object_kind"])) ||
            _reject("flat-current identity registry entry changed")
        push!(keys, (
            _require_string(item["object_kind"], "identity object kind"),
            _require_string(item["identity_profile"], "identity profile"),
            _require_string(item["equivalence_ruleset"], "equivalence ruleset"),
            String(item["canonicalizer"])))
        push!(domains, String(item["domain"]))
    end
    keys == sort(keys) && length(keys) == length(unique(keys)) &&
        length(domains) == length(unique(domains)) ||
        _reject("flat-current identity keys/domains are repeated or unordered")
    document, IR.DependencyOccurrence[]
end

const _EXPECTED_ARTIFACT_IDS = String[
    "balanced_coordinates", "based_ring_equivalence_context",
    "compatible_unitary_metric", "f_coordinates", "n_coordinates",
    "pivotal_coordinates", "r_coordinates", "scientific_edge_witness",
]
const _EXPECTED_SUBJECT_IDS = String[
    "balanced_child", "based_ring", "braided_parent",
    "construction_presentation", "fusion_parent", "pivotal_child",
    "ribbon_child", "scientific_edge_key", "spherical_child",
    "theorem_domain",
]
const _EXPECTED_POLICY_IDS = String[
    "balanced_braided_fusion_category", "braided_fusion_category",
    "compatible_unitary_ribbon_category", "fusion_category",
    "modular_category", "pivotal_fusion_category",
    "ribbon_fusion_category", "spherical_fusion_category",
    "unitary_modular_tensor_category",
]
const _EXPECTED_LEGACY_IDS = String[
    "balanced_coordinates", "f_coordinates", "n_coordinates",
    "pivotal_coordinates", "r_coordinates",
]

function _index_rows(rows, expected_ids, label)
    rows isa AbstractVector || _reject(label * " is not an array")
    ids = String[]
    result = Dict{String,Any}()
    for row in rows
        item = _require_dict(row, label * " row")
        id = _require_string(get(item, "id", nothing), label * " ID")
        haskey(result, id) && _reject(label * " repeats an ID")
        push!(ids, id)
        result[id] = item
    end
    ids == expected_ids || _reject(label * " changed its exact ID order")
    result
end

function _validate_subject_registry(document, raw, artifact_id)
    artifact_id == _SUBJECT_ARTIFACT_ID && length(raw) == 34682 &&
        _sha256(raw) == _SUBJECT_RAW_SHA256 ||
        _reject("flat-current subject registry changed its reviewed bytes")
    fields = (
        "schema", "registry_version", "activation", "authority",
        "identity_domain_registry", "artifact_bindings",
        "artifact_record_identity_profiles", "subject_bindings",
        "subject_default_artifacts", "profile_artifact_policies",
        "legacy_compatibility_dispositions", "open_requirements",
        "contract_semantics", "historical_source_chain_required_at_runtime",
        "scientific_authority", "admission_authority", "release_authority",
        "writer_authority", "product_authority", "migration_authority",
        "compatibility_authority")
    object = _require_keys(document, fields, "flat-current subject registry")
    object["schema"] == SUBJECT_REGISTRY_SCHEMA &&
        object["registry_version"] ==
            "autotqft-atlas-subject-artifacts@current-candidate-2" &&
        object["activation"] == "proposal-only" &&
        object["authority"] ==
            "flat_complete_effective_subject_artifact_contract_no_verdict_no_writer" &&
        object["contract_semantics"] ==
            "complete_effective_v12_projection_without_runtime_predecessor" &&
        object["historical_source_chain_required_at_runtime"] === false ||
        _reject("flat-current subject registry header changed")
    _require_false_fields(object, (
        "scientific_authority", "admission_authority", "release_authority",
        "writer_authority", "product_authority", "migration_authority",
        "compatibility_authority"), "flat-current subject registry")
    artifacts = _index_rows(
        object["artifact_bindings"], _EXPECTED_ARTIFACT_IDS,
        "subject artifact bindings")
    records = _index_rows(
        object["artifact_record_identity_profiles"], _EXPECTED_ARTIFACT_IDS,
        "subject artifact record profiles")
    subjects = _index_rows(
        object["subject_bindings"], _EXPECTED_SUBJECT_IDS,
        "subject bindings")
    defaults = _index_rows(
        object["subject_default_artifacts"], _EXPECTED_SUBJECT_IDS,
        "subject defaults")
    policies = _index_rows(
        object["profile_artifact_policies"], _EXPECTED_POLICY_IDS,
        "subject profile policies")
    legacy = _index_rows(
        object["legacy_compatibility_dispositions"], _EXPECTED_LEGACY_IDS,
        "subject legacy dispositions")
    artifact_ids = Set(keys(artifacts))
    Set(keys(records)) == artifact_ids ||
        _reject("subject artifact record projection changed")
    for row in values(defaults)
        Set(String.(row["required_artifact_profiles"])) <= artifact_ids ||
            _reject("subject default names an unknown artifact profile")
    end
    for row in values(artifacts), parent in get(row, "parent_artifact_roles", Any[])
        String(parent["artifact_profile"]) in artifact_ids ||
            _reject("subject artifact parent names an unknown profile")
    end
    for row in values(policies), field in (
            "local_required_artifact_roles", "effective_required_artifact_roles"),
            role in row[field]
        String(role["artifact_profile"]) in artifact_ids ||
            _reject("subject policy names an unknown artifact profile")
    end
    all(startswith(String(row["status"]), "compatibility_only_")
        for row in values(legacy)) ||
        _reject("legacy subject disposition acquired current authority")
    requirements = object["open_requirements"]
    requirements isa AbstractVector && length(requirements) == 21 &&
        length(requirements) == length(unique(requirements)) &&
        all(value -> value isa AbstractString && !isempty(value), requirements) ||
        _reject("subject open-requirement set changed")
    document, _current_reference_occurrences(document, artifact_id)
end

function _require_string_list(value, count, label)
    value isa AbstractVector && length(value) == count &&
        length(value) == length(unique(value)) &&
        all(row -> row isa AbstractString && !isempty(row), value) ||
        _reject(label * " changed")
    String[String.(value)...]
end

const _SCOPED_COMPONENT_FIELDS = Set((
    "call_signature", "component_profile", "dependency_paths",
    "dependency_sha256", "entrypoint", "implementation_status", "role",
    "semantic_contract", "supported_scopes", "unsupported_scope_semantics",
))
const _UNSCOPED_COMPONENT_FIELDS = Set((
    "component_profile", "dependency_paths", "dependency_sha256",
    "entrypoint", "implementation_status", "role", "semantic_contract",
))

function _validate_component_descriptor(component; scoped)
    item = _require_dict(component, "flat-current component descriptor")
    Set(String.(keys(item))) ==
        (scoped ? _SCOPED_COMPONENT_FIELDS : _UNSCOPED_COMPONENT_FIELDS) ||
        _reject("flat-current component descriptor shape changed")
    for field in (
            "component_profile", "dependency_sha256", "implementation_status",
            "role", "semantic_contract")
        _require_string(item[field], "component " * field)
    end
    paths = item["dependency_paths"]
    paths isa AbstractVector && !isempty(paths) &&
        length(paths) == length(unique(paths)) &&
        all(value -> value isa AbstractString && !isempty(value), paths) ||
        _reject("flat-current component dependency inventory changed")
    entrypoint = _require_keys(
        item["entrypoint"], ("module", "callable"), "component entrypoint")
    _require_string(entrypoint["module"], "component module")
    _require_string(entrypoint["callable"], "component callable")
    if scoped
        scopes = item["supported_scopes"]
        scopes isa AbstractVector && !isempty(scopes) &&
            length(scopes) == length(unique(scopes)) &&
            all(value -> value isa AbstractString && !isempty(value), scopes) &&
            item["unsupported_scope_semantics"] == "fail_closed" ||
            _reject("flat-current scoped component contract changed")
        _require_string(item["call_signature"], "component call signature")
    end
    item
end

function _validate_component_registry(document, raw, artifact_id)
    artifact_id == _COMPONENT_ARTIFACT_ID && length(raw) == 300206 &&
        _sha256(raw) == _COMPONENT_RAW_SHA256 ||
        _reject("flat-current component registry changed its reviewed bytes")
    fields = (
        "schema", "registry_version", "activation", "authority",
        "identity_domain_registry", "subject_artifact_registry",
        "required_roles", "unscoped_registry_components",
        "scoped_component_implementations", "scope_index",
        "scoped_implementation_count", "scope_count", "open_roles",
        "global_role_completion_claimed", "activation_blockers",
        "deferred_requirements", "open_requirements",
        "component_projection_semantics",
        "historical_source_chain_required_at_runtime", "callbacks_activated",
        "scientific_authority", "admission_authority", "release_authority",
        "writer_authority", "product_authority", "migration_authority",
        "compatibility_authority")
    object = _require_keys(document, fields, "flat-current component registry")
    object["schema"] == COMPONENT_REGISTRY_SCHEMA &&
        object["registry_version"] ==
            "autotqft-atlas-validator-components@current-candidate-1" &&
        object["activation"] == "proposal-only" &&
        object["authority"] ==
            "flat_complete_effective_v25_contract_no_verdict_no_writer" &&
        object["component_projection_semantics"] ==
            "complete_effective_v25_semantics_rebound_to_current_exact_source_bytes_without_runtime_predecessor_execution" &&
        object["historical_source_chain_required_at_runtime"] === false &&
        object["callbacks_activated"] === false &&
        object["global_role_completion_claimed"] === false ||
        _reject("flat-current component registry header changed")
    _require_false_fields(object, (
        "scientific_authority", "admission_authority", "release_authority",
        "writer_authority", "product_authority", "migration_authority",
        "compatibility_authority"), "flat-current component registry")
    required_roles = _require_string_list(
        object["required_roles"], 14, "component required-role set")
    open_roles = _require_string_list(
        object["open_roles"], 3, "component open-role set")
    open_roles == String[
        "assurance_bundle_validator", "claim_admission_validator",
        "claim_record_validator"] && Set(open_roles) <= Set(required_roles) ||
        _reject("flat-current component open-role universe changed")

    implementations = object["scoped_component_implementations"]
    implementations isa AbstractVector && length(implementations) == 43 &&
        object["scoped_implementation_count"] == 43 ||
        _reject("flat-current scoped implementation count changed")
    implementation_index = Dict{String,Any}()
    expected_scopes = Dict{Tuple{String,String},String}()
    implementation_ids = String[]
    for row in implementations
        item = _require_keys(
            row, ("implementation_id", "source_registry", "component"),
            "scoped implementation")
        component = _validate_component_descriptor(item["component"]; scoped=true)
        id = _require_string(item["implementation_id"], "implementation ID")
        expected_id = _sha256(IR.canonical_stream_bytes(Dict{String,Any}(
            "source_registry" => item["source_registry"],
            "component" => component)))
        id == expected_id && !haskey(implementation_index, id) ||
            _reject("flat-current scoped implementation identity changed")
        String(component["role"]) in required_roles ||
            _reject("scoped implementation has an unknown role")
        implementation_index[id] = item
        push!(implementation_ids, id)
        for scope in component["supported_scopes"]
            key = (String(component["role"]), String(scope))
            !haskey(expected_scopes, key) ||
                _reject("flat-current role/scope implementation is ambiguous")
            expected_scopes[key] = id
        end
    end
    implementation_ids == sort(implementation_ids) ||
        _reject("scoped implementations are not canonically ordered")

    scope_rows = object["scope_index"]
    scope_rows isa AbstractVector && length(scope_rows) == 57 &&
        object["scope_count"] == 57 ||
        _reject("flat-current component scope count changed")
    scope_index = Dict{Tuple{String,String},String}()
    scope_keys = Tuple{String,String}[]
    for row in scope_rows
        item = _require_keys(
            row, ("role", "scope", "implementation_id"),
            "component scope row")
        key = (String(item["role"]), String(item["scope"]))
        id = String(item["implementation_id"])
        !haskey(scope_index, key) && haskey(implementation_index, id) ||
            _reject("component scope is ambiguous or unresolved")
        scope_index[key] = id
        push!(scope_keys, key)
    end
    scope_keys == sort(scope_keys) && scope_index == expected_scopes ||
        _reject("component scope projection is incomplete")

    unscoped_rows = object["unscoped_registry_components"]
    unscoped_rows isa AbstractVector && length(unscoped_rows) == 4 ||
        _reject("flat-current unscoped component count changed")
    unscoped_roles = Set{String}()
    for row in unscoped_rows
        item = _require_keys(
            row, ("role", "source_registry", "component"),
            "unscoped component")
        component = _validate_component_descriptor(item["component"]; scoped=false)
        role = String(item["role"])
        role == component["role"] && role in required_roles &&
            !(role in unscoped_roles) ||
            _reject("flat-current unscoped component role changed")
        push!(unscoped_roles, role)
    end
    implemented_roles = Set(first(key) for key in keys(scope_index))
    isempty(intersect(
        Set(open_roles), union(unscoped_roles, implemented_roles))) ||
        _reject("an open component role acquired an implementation")
    blockers = _require_string_list(
        object["activation_blockers"], 4, "component activation blockers")
    deferred = _require_string_list(
        object["deferred_requirements"], 2, "component deferred requirements")
    requirements = _require_string_list(
        object["open_requirements"], 29, "component open requirements")
    Set(vcat(blockers, deferred)) <= Set(requirements) ||
        _reject("component blockers escaped the open-requirement set")
    document, _current_reference_occurrences(document, artifact_id)
end

function _collect_identity_selectors(value, selectors)
    if value isa AbstractDict
        required = Set(("object_kind", "identity_profile", "equivalence_ruleset"))
        if required <= Set(String.(keys(value)))
            key = (
                String(value["object_kind"]), String(value["identity_profile"]),
                String(value["equivalence_ruleset"]),
                String(get(value, "canonicalizer", "autotqft-exact-json@v1")))
            selectors[key] = true
        end
        for child in values(value)
            _collect_identity_selectors(child, selectors)
        end
    elseif value isa AbstractVector
        for child in value
            _collect_identity_selectors(child, selectors)
        end
    end
    selectors
end

function _validate_current_interface_joins(documents)
    identities = only(document for document in values(documents)
                      if document isa AbstractDict &&
                         get(document, "schema", nothing) ==
                            IDENTITY_REGISTRY_SCHEMA)
    subjects = only(document for document in values(documents)
                    if document isa AbstractDict &&
                       get(document, "schema", nothing) ==
                            SUBJECT_REGISTRY_SCHEMA)
    components = only(document for document in values(documents)
                      if document isa AbstractDict &&
                         get(document, "schema", nothing) ==
                            COMPONENT_REGISTRY_SCHEMA)
    expected_identity_reference = Dict{String,Any}(
        "schema" => IR.ARTIFACT_REFERENCE_SCHEMA,
        "artifact_id" => _IDENTITY_ARTIFACT_ID,
        "artifact_schema" => IDENTITY_REGISTRY_SCHEMA,
        "media_type" => "application/json",
        "byte_count" => 49363,
        "sha256" => _IDENTITY_RAW_SHA256,
    )
    expected_subject_reference = Dict{String,Any}(
        "schema" => IR.ARTIFACT_REFERENCE_SCHEMA,
        "artifact_id" => _SUBJECT_ARTIFACT_ID,
        "artifact_schema" => SUBJECT_REGISTRY_SCHEMA,
        "media_type" => "application/json",
        "byte_count" => 34682,
        "sha256" => _SUBJECT_RAW_SHA256,
    )
    subjects["identity_domain_registry"] == expected_identity_reference &&
        components["identity_domain_registry"] == expected_identity_reference &&
        components["subject_artifact_registry"] == expected_subject_reference ||
        _reject("flat-current semantic-interface references crossed snapshots")
    selectors = Dict{Tuple{String,String,String,String},Bool}()
    for field in (
            "artifact_bindings", "artifact_record_identity_profiles",
            "subject_bindings", "legacy_compatibility_dispositions")
        _collect_identity_selectors(subjects[field], selectors)
    end
    length(selectors) == 37 ||
        _reject("subject registry identity selector set changed")
    available = Set(Tuple{String,String,String,String}[
        (String(row["object_kind"]), String(row["identity_profile"]),
         String(row["equivalence_ruleset"]), String(row["canonicalizer"]))
        for row in identities["entries"]])
    Set(keys(selectors)) <= available ||
        _reject("subject registry names an unresolved identity profile")
    nothing
end

function _current_cr1_component_id(logical_name, digest)
    _CURRENT_CR1_COMPONENT_PREFIX * _sha256(
        IR.canonical_stream_bytes(Any[
            _CURRENT_CR1_COMPONENT_TAG, String(logical_name), String(digest)]))
end

function _current_source_profile(logical_name)
    name = String(logical_name)
    suffix = last(split(name, '.'))
    schema = if suffix == "jl"
        "julia-source@v1"
    elseif suffix == "json" &&
            (occursin("/schemas/", name) || endswith(name, ".schema.json"))
        "json-schema-source@v1"
    elseif suffix == "json"
        "json-document-source@v1"
    elseif suffix == "py"
        "python-source@v1"
    else
        "implementation-source@v1"
    end
    media_type = suffix == "json" ? "application/json" : "text/plain"
    schema, media_type
end

function _validate_current_cr1_runtime(document, raw, artifact_id)
    artifact_id == _CURRENT_CR1_RUNTIME_ID ||
        _reject("flat-current CR-1 Runtime selected another exact root")
    IR.canonical_stream_bytes(document) == raw ||
        _reject("flat-current CR-1 Runtime is not canonical exact JSON")
    object = _require_keys(document, (
        "schema", "canonicalizer", "digest_algorithm", "runtime_id", "body"),
        "flat-current CR-1 Runtime")
    body = _require_keys(object["body"], (
        "activation", "authority", "base_runtime_contract",
        "effective_component_registry", "profile_registry",
        "profile_component_binding", "components",
        "exact_source_bytes_required", "caller_selected_callbacks",
        "scientific_authority", "admission_authority", "writer_authority",
        "product_authority"), "flat-current CR-1 Runtime body")
    object["schema"] == IR.RUNTIME_CONTRACT_SCHEMA &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" &&
        body["activation"] == "release-candidate" &&
        body["authority"] ==
            "closed_artifact_runtime_binding_no_verdict_no_admission_no_writer" &&
        body["exact_source_bytes_required"] === true &&
        body["caller_selected_callbacks"] === false ||
        _reject("flat-current CR-1 Runtime header or authority changed")
    _require_false_fields(body, (
        "scientific_authority", "admission_authority", "writer_authority",
        "product_authority"), "flat-current CR-1 Runtime")
    expected_runtime_id = _CURRENT_CR1_RUNTIME_PREFIX * _sha256(
        IR.canonical_stream_bytes(Any[_CURRENT_CR1_RUNTIME_TAG, body]))
    object["runtime_id"] == expected_runtime_id == _CURRENT_CR1_RUNTIME_ID ||
        _reject("flat-current CR-1 Runtime ID does not bind its complete body")

    body["profile_registry"] == Dict{String,Any}(
        "schema" => IR.PROFILE_REGISTRY_SCHEMA,
        "registry_id" => _CURRENT_CR1_PROFILE_REGISTRY_ID) ||
        _reject("flat-current CR-1 Runtime selected another 33-profile base")
    base = IR.validate_artifact_reference(body["base_runtime_contract"])
    effective = IR.validate_artifact_reference(
        body["effective_component_registry"])
    base["artifact_schema"] == "json-document-source@v1" &&
        base["media_type"] == "application/json" &&
        base["sha256"] ==
            "a6c2004654fba2064eec0621f09c6790e99f299c5f7f9bc69a82c86d62656ab7" &&
        base["byte_count"] == 112313 &&
        effective["artifact_schema"] == "json-document-source@v1" &&
        effective["media_type"] == "application/json" &&
        effective["sha256"] == _COMPONENT_RAW_SHA256 &&
        effective["byte_count"] == 300206 ||
        _reject("flat-current CR-1 Runtime source roots changed")

    binding = body["profile_component_binding"]
    try
        CI.validate_identity(
            binding;
            expected_domain="autotqft.validator-component@atlas-current-candidate-v1",
            expected_namespace="VC")
    catch error
        _reject("flat-current CR-1 component identity changed: " *
                sprint(showerror, error))
    end
    payload = _require_keys(binding["payload"], (
        "schema", "current_registry", "source_registry", "role", "scope",
        "implementation_id", "component", "callbacks_activated",
        "released_authority", "product_authority"),
        "flat-current CR-1 component payload")
    payload["schema"] ==
            "atlas-current-validator-component-binding-body@v1" &&
        payload["role"] == "atlas_profile_registry_validator" &&
        payload["scope"] == "closed_artifact_scalar_a1" &&
        payload["callbacks_activated"] === false &&
        payload["released_authority"] === false &&
        payload["product_authority"] === false ||
        _reject("flat-current CR-1 component payload changed")
    current_registry = IR.validate_artifact_reference(
        payload["current_registry"])
    current_registry == Dict{String,Any}(
        "schema" => IR.ARTIFACT_REFERENCE_SCHEMA,
        "artifact_id" => _COMPONENT_ARTIFACT_ID,
        "artifact_schema" => COMPONENT_REGISTRY_SCHEMA,
        "media_type" => "application/json",
        "byte_count" => 300206,
        "sha256" => _COMPONENT_RAW_SHA256) ||
        _reject("flat-current CR-1 component snapshot changed")
    source_registry = _require_keys(
        payload["source_registry"],
        ("schema", "registry_version", "semantic_sha256"),
        "flat-current CR-1 source component registry")
    source_registry == Dict{String,Any}(
        "schema" => "atlas-validator-component-successor-registry@v14-candidate",
        "registry_version" =>
            "autotqft-atlas-validator-components@candidate-14-cr1-scalar-a1",
        "semantic_sha256" =>
            "763173467a146c03a9c970330bfe56ad3f2bbd888a0928ae8d135244b10f4354") ||
        _reject("flat-current CR-1 source component binding changed")
    component = _validate_component_descriptor(payload["component"]; scoped=true)
    component["role"] == "atlas_profile_registry_validator" &&
        component["entrypoint"] == Dict{String,Any}(
            "module" => "solver_verifier_cr1_adapter",
            "callable" =>
                "compile_scalar_a1_profile_registry_current_candidate") &&
        component["supported_scopes"] == Any["closed_artifact_scalar_a1"] &&
        component["unsupported_scope_semantics"] == "fail_closed" &&
        component["component_profile"] ==
            "exact-closed-artifact-scalar-a1-profile-compiler@candidate-1" &&
        component["semantic_contract"] ==
            "fixed-33-schema-scalar-category-a1-complete-envelope-and-typed-flat-current-provenance-profile-role-target-universe-with-exact-byte-validation-and-dependency-extraction@v1" ||
        _reject("flat-current CR-1 compiler proposition changed")
    implementation_id = _sha256(IR.canonical_stream_bytes(Dict{String,Any}(
        "source_registry" => source_registry, "component" => component)))
    payload["implementation_id"] == implementation_id ||
        _reject("flat-current CR-1 implementation ID changed")

    rows = body["components"]
    rows isa AbstractVector && length(rows) == 62 ||
        _reject("flat-current CR-1 Runtime source count changed")
    names = String[]
    references = Dict{String,Any}()
    for row in rows
        item = _require_keys(
            row, ("logical_name", "artifact"), "CR-1 Runtime source row")
        name = _require_string(item["logical_name"], "CR-1 source logical name")
        reference = IR.validate_artifact_reference(item["artifact"])
        schema, media_type = _current_source_profile(name)
        reference["artifact_schema"] == schema &&
            reference["media_type"] == media_type &&
            reference["artifact_id"] == _current_cr1_component_id(
                name, reference["sha256"]) ||
            _reject("flat-current CR-1 source reference changed")
        haskey(references, name) && _reject("CR-1 Runtime repeats a source name")
        references[name] = reference
        push!(names, name)
    end
    expected_names = sort(unique(vcat(
        String[String.(component["dependency_paths"])...],
        String[collect(_CURRENT_RUNTIME_SELECTION_PATHS)...])))
    names == expected_names ||
        _reject("flat-current CR-1 Runtime source closure is incomplete")
    dependency_rows = Any[
        Dict{String,Any}(
            "path" => name, "sha256" => references[name]["sha256"])
        for name in sort(String[String.(component["dependency_paths"])...])]
    component["dependency_sha256"] ==
        _sha256(IR.canonical_stream_bytes(dependency_rows)) ||
        _reject("flat-current CR-1 component digest differs from source bytes")
    body["base_runtime_contract"] == references[
            "prototype/atlas_runtime_contract_current_candidate.json"] &&
        body["effective_component_registry"] == references[
            "prototype/atlas_validator_component_current_candidate.json"] ||
        _reject("flat-current CR-1 roots differ from the source closure")
    current_registry["sha256"] == effective["sha256"] &&
        current_registry["byte_count"] == effective["byte_count"] ||
        _reject("typed and source component snapshots have different bytes")
    document, _current_reference_occurrences(document, artifact_id)
end


function _validate_profile_artifact(
        schema, reference, raw, artifact_id, current_registry)
    if schema in Set(first.(IR._SOURCE_PROFILE_ROWS))
        media = only(row[2] for row in IR._SOURCE_PROFILE_ROWS
                     if row[1] == schema)
        try
            IR._require_exact_source_descriptor(
                IR._descriptor_map(current_registry)[schema], schema, media)
        catch error
            _reject("current opaque source descriptor changed: " *
                    sprint(showerror, error))
        end
        return raw, IR.DependencyOccurrence[]
    end
    if schema in _CURRENT_PROVENANCE_SCHEMAS
        document = _parse_json_line(raw, "flat-current provenance artifact")
        return if schema == IDENTITY_REGISTRY_SCHEMA
            _validate_identity_registry(document, raw, artifact_id)
        elseif schema == SUBJECT_REGISTRY_SCHEMA
            _validate_subject_registry(document, raw, artifact_id)
        else
            _validate_component_registry(document, raw, artifact_id)
        end
    end
    document = try
        IR.parse_exact_json_bytes(raw)
    catch error
        _reject("current CR-1 artifact is not canonical exact JSON: " *
                sprint(showerror, error))
    end
    if schema == IR.RUNTIME_CONTRACT_SCHEMA
        return _validate_current_cr1_runtime(document, raw, artifact_id)
    elseif schema in _BASE30_SCHEMAS
        descriptor = IR._descriptor_map(current_registry)[schema]
        try
            return IR._validate_profile_artifact(
                descriptor, reference, raw,
                Dict{String,IR.ProfileHandler}(), artifact_id)
        catch error
            _reject("fixed predecessor artifact failed current CR-1 replay: " *
                    sprint(showerror, error))
        end
    end
    _reject("current CR-1 artifact is outside the fixed 33-profile universe")
end

function _validate_current_embedded_reference_bindings(document, references)
    try
        IR._validate_embedded_reference_bindings(document, references)
    catch error
        _reject("current CR-1 embedded-reference binding failed: " *
                sprint(showerror, error))
    end
    nothing
end

function _validate_occurrences!(
        extracted, occurrences, descriptor, artifact_id, references)
    rules = IR._profile_rules(descriptor)
    seen = Set{String}()
    for occurrence in occurrences
        occurrence isa IR.DependencyOccurrence ||
            _reject("current profile emitted an untyped dependency occurrence")
        occurrence.dependent_artifact_id == artifact_id ||
            _reject("current profile emitted a dependency for another artifact")
        occursin(IR._OCCURRENCE_RE, occurrence.occurrence) ||
            _reject("current profile emitted an invalid occurrence key")
        occurrence.occurrence in seen &&
            _reject("current profile repeated a dependency occurrence key")
        push!(seen, occurrence.occurrence)
        targets = get(rules, occurrence.role, nothing)
        targets === nothing &&
            _reject("current profile emitted an unregistered dependency role")
        target = get(references, occurrence.dependency_artifact_id, nothing)
        target === nothing &&
            _reject("current dependency has no exact archived bytes")
        target["artifact_schema"] in targets ||
            _reject("current dependency has a mistyped target")
        push!(extracted, occurrence)
    end
    extracted
end

function _edge_key(occurrence::IR.DependencyOccurrence)
    (occurrence.dependent_artifact_id, occurrence.occurrence,
     occurrence.role, occurrence.dependency_artifact_id)
end

function replay_current_cr1_archive(
        archive_directory::AbstractString, manifest_id::AbstractString)
    archive = try
        IR._assert_real_directory(archive_directory, "archive directory")
    catch error
        _reject("current CR-1 archive directory is unavailable: " *
                sprint(showerror, error))
    end
    objects_directory = IR._assert_real_directory(
        joinpath(archive, "objects"), "archive objects directory")
    roots_directory = IR._assert_real_directory(
        joinpath(archive, "roots"), "archive roots directory")
    manifest_name = IR.archive_address_filename(
        "manifest", manifest_id, ".json")
    manifest_raw = IR._read_regular_file(
        joinpath(roots_directory, manifest_name),
        "current CR-1 archive manifest")
    manifest = try
        IR.validate_closure_manifest(IR.parse_exact_json_bytes(manifest_raw))
    catch error
        _reject("current CR-1 manifest failed exact validation: " *
                sprint(showerror, error))
    end
    manifest["manifest_id"] == manifest_id ||
        _reject("current CR-1 archive root path and manifest differ")

    references = Dict(
        String(reference["artifact_id"]) => Dict{String,Any}(reference)
        for reference in manifest["body"]["artifact_index"])
    bytes_by_id = Dict{String,Vector{UInt8}}()
    for artifact_id in sort(collect(keys(references)))
        reference = references[artifact_id]
        name = IR.archive_address_filename("artifact", artifact_id, ".bin")
        raw = IR._read_regular_file(
            joinpath(objects_directory, name),
            "current CR-1 archived artifact")
        try
            IR._reference_matches_bytes(
                reference, raw, "current CR-1 archived artifact")
        catch error
            _reject("current CR-1 artifact differs from its reference: " *
                    sprint(showerror, error))
        end
        bytes_by_id[artifact_id] = raw
    end

    registry_reference = manifest["body"]["profile_registry"]
    registry_id = String(registry_reference["artifact_id"])
    registry_id == CURRENT_CR1_PROFILE_REGISTRY_ID ||
        _reject("current CR-1 manifest selected another registry")
    get(references, registry_id, nothing) == registry_reference ||
        _reject("current CR-1 registry reference is not indexed exactly")
    registry = try
        validate_current33_registry(
            IR.parse_exact_json_bytes(bytes_by_id[registry_id]))
    catch error
        error isa CurrentCR1ReplayRejected && rethrow()
        _reject("current CR-1 registry could not be decoded: " *
                sprint(showerror, error))
    end
    descriptors = IR._descriptor_map(registry)

    documents = Dict{String,Any}()
    extracted = IR.DependencyOccurrence[]
    for artifact_id in sort(collect(keys(references)))
        # The registry is the already-validated meta-object selecting these
        # profiles.  It is deliberately not self-profiled and manifest rules
        # forbid it from appearing as a record dependency.
        artifact_id == registry_id && continue
        reference = references[artifact_id]
        schema = String(reference["artifact_schema"])
        descriptor = get(descriptors, schema, nothing)
        descriptor === nothing &&
            _reject("current CR-1 artifact profile is absent from the registry")
        document, occurrences = try
            _validate_profile_artifact(
                schema, reference, bytes_by_id[artifact_id], artifact_id,
                registry)
        catch error
            error isa CurrentCR1ReplayRejected && rethrow()
            _reject("current CR-1 profile validation failed for " * schema *
                    ": " * sprint(showerror, error))
        end
        document isa AbstractDict && try
            _validate_current_embedded_reference_bindings(document, references)
        catch error
            _reject("current CR-1 embedded-reference binding failed for " *
                    schema * ": " * sprint(showerror, error))
        end
        documents[artifact_id] = document
        _validate_occurrences!(
            extracted, occurrences, descriptor, artifact_id, references)
    end
    sort!(extracted; by=_edge_key)
    declared = IR.DependencyOccurrence[
        IR.DependencyOccurrence(
            String(row["dependent_artifact_id"]),
            String(row["occurrence"]), String(row["role"]),
            String(row["dependency_artifact_id"]))
        for row in manifest["body"]["dependency_occurrences"]]
    sort!(declared; by=_edge_key)
    extracted == declared ||
        _reject("current CR-1 manifest graph differs from extracted edges")
    Set(String(reference["artifact_schema"])
        for (artifact_id, reference) in references
        if artifact_id != registry_id) <= _CURRENT_CR1_SCHEMAS ||
        _reject("current CR-1 archive contains an artifact outside 33 profiles")
    _validate_current_interface_joins(documents)
    try
        IR._validate_cross_document_bindings(
            documents, references, Any[String.(manifest["body"]["roots"])...])
    catch error
        _reject("current CR-1 retained document join failed: " *
                sprint(showerror, error))
    end

    resolved = IR.ResolvedArchive(
        archive, String(manifest_id), Dict{String,Any}(manifest),
        Dict{String,Any}(registry), references, bytes_by_id, documents,
        String.(manifest["body"]["roots"]), false)
    try
        IR._validate_bridge_identities_state!(resolved)
    catch error
        _reject("current CR-1 bridge identity replay failed: " *
                sprint(showerror, error))
    end
    resolved
end


end # module ScalarA1ReleaseIndependentCurrentCR1Replay
