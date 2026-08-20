"""Independent one-pass replay of the flat-current 88-profile terminal graph.

This reader is additive.  It does not reinterpret the frozen 85-profile
milestone.  It validates one exact current registry, every archived payload,
every typed dependency occurrence, and the retained scalar/A1 cross-document
joins.  The three flat semantic-interface profiles, changed CR-1 Runtime
descriptor, and exact closure-manifest/release-route target extensions are
selected explicitly; historical/current fallback is not inferred from caller
data.

The result is artifact/occurrence and retained-join evidence only.  It does
not recompute all category algebra and grants no scientific, release, writer,
product, census, novelty, external-union, or genesis authority.
"""
module ScalarA1ReleaseIndependentCurrent88Replay

import SHA

include(joinpath(@__DIR__, "ScalarA1ReleaseIndependentLayer85Replay.jl"))
using .ScalarA1ReleaseIndependentLayer85Replay

const L85 = ScalarA1ReleaseIndependentLayer85Replay
const L83 = L85.L83
const L80 = L85.L80
const L70 = L85.L70
const L66 = L85.L66
const L62 = L85.L62
const L58 = L85.L58
const L49 = L85.L49
const L37 = L85.L37
const IR = L85.IR
const CI = L85.CI

export Current88ReplayRejected, Current88ReplayResult,
       validate_current33_registry, validate_current88_registry,
       replay_current_cr1_archive, replay_current88,
       CURRENT_CR1_PROFILE_REGISTRY_ID,
       CURRENT_TERMINAL_PROFILE_REGISTRY_ID,
       CURRENT_LAYER73_PROFILE_REGISTRY_ID

const CURRENT_TERMINAL_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "1bf070c0684082a4232e29f7f4299920a2a11925bb6e4cb3d78b78cf3a7adde6"
const CURRENT_LAYER73_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "675ff06abf4fdb5db13b11be09734671c3e5852e9b69427014295d6d793e671e"
const CURRENT_LAYER83_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "46834b2003000a6b52dd479238a3e5748dad1cddd2bb79e669a816718cd15b49"
const CURRENT_SUCCESSOR_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "7b29c848541d65d02e5e2529605f4eb22db3c7184a8521dd0ad2b4146dfcd4e8"
const CURRENT_C6_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "5d9fafbb901d7894da5d6f4a6b98f5b086d46151f53fd499594e80397a325c3b"
const CURRENT_C6_ASSURANCE_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "5696d4f51e9c1979ebb0c8f51ab37aa39e2873a88b127dac4fbb2ac3653ab166"
const CURRENT_NATIVE_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "09d1815c4ac0660322b6ffa1a74392c465270bbcd9ad708bf3f5305e5d462d7d"
const CURRENT_ADMISSION_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "b1b222cce3d7114367742a2f307b46cc91914aec0b316077caf12761c33a2c37"
const CURRENT_MEMBERSHIP_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "f5fd72404977792dd2938f790db9a7870fc390b4302fc5c9f24109a71e9792fb"
const CURRENT_PROFILE_COUNT = 88
const CURRENT_CR1_PROFILE_COUNT = 33

const IDENTITY_REGISTRY_SCHEMA = "identity-domain-registry@v1"
const SUBJECT_REGISTRY_SCHEMA =
    "atlas-subject-artifact-current-registry@v1-candidate"
const COMPONENT_REGISTRY_SCHEMA =
    "atlas-validator-component-current-registry@v1-candidate"
const _CURRENT_PROVENANCE_SCHEMAS = Set((
    IDENTITY_REGISTRY_SCHEMA, SUBJECT_REGISTRY_SCHEMA,
    COMPONENT_REGISTRY_SCHEMA,
))
const _CURRENT_RELEASE_EXPANDED_ROLES = Dict(
    "closed-artifact-closure-manifest@v1-candidate" =>
        Set(("embedded_closure_artifact",)),
    "scientific-category-release-route-manifest@v1-candidate" => Set((
        "additional_release_artifact",
        "route_role_artifact",
        "source_closure_artifact",
    )),
)
const _CURRENT_LAYER73_SCHEMAS =
    union(copy(L70._LAYER70_SCHEMAS), _CURRENT_PROVENANCE_SCHEMAS)
const _CURRENT_LAYER83_SCHEMAS =
    union(copy(L80._LAYER80_SCHEMAS), _CURRENT_PROVENANCE_SCHEMAS)
const _CURRENT_LAYER86_SCHEMAS =
    union(copy(L83._LAYER83_SCHEMAS), _CURRENT_PROVENANCE_SCHEMAS)
const _CURRENT_LAYER88_SCHEMAS =
    union(copy(L85._LAYER85_SCHEMAS), _CURRENT_PROVENANCE_SCHEMAS)
const _CURRENT_SUCCESSOR_SCHEMAS =
    union(copy(L37._LAYER37_SCHEMAS), _CURRENT_PROVENANCE_SCHEMAS)
const _CURRENT_C6_SCHEMAS = union(
    copy(L37._LAYER37_SCHEMAS),
    setdiff(copy(L49._NEW_SCHEMAS),
            Set((L49.ASSURANCE_RUNTIME_SCHEMA, L49.ASSURANCE_SCHEMA))),
    _CURRENT_PROVENANCE_SCHEMAS)
const _CURRENT_C6_ASSURANCE_SCHEMAS =
    union(copy(L49._LAYER49_SCHEMAS), _CURRENT_PROVENANCE_SCHEMAS)
const _CURRENT_NATIVE_SCHEMAS =
    union(copy(L58._LAYER58_SCHEMAS), _CURRENT_PROVENANCE_SCHEMAS)
const _CURRENT_ADMISSION_SCHEMAS =
    union(copy(L62._LAYER62_SCHEMAS), _CURRENT_PROVENANCE_SCHEMAS)
const _CURRENT_MEMBERSHIP_SCHEMAS =
    union(copy(L66._LAYER66_SCHEMAS), _CURRENT_PROVENANCE_SCHEMAS)
const _CURRENT_DISPATCH_SCHEMAS = union(
    Set(first.(IR._SOURCE_PROFILE_ROWS)),
    _CURRENT_PROVENANCE_SCHEMAS,
    Set((IR.RUNTIME_CONTRACT_SCHEMA, L80.PROFILE_REGISTRY_SCHEMA,
         L83.RUNTIME_SCHEMA)),
    L37._OVERLAY_SCHEMAS, L49._NEW_SCHEMAS, L58._NEW_SCHEMAS,
    L62._NEW_SCHEMAS, L66._NEW_SCHEMAS, L70._NEW_SCHEMAS,
    L80._NEW_SCHEMAS, L83._NEW_SCHEMAS, L85._NEW_SCHEMAS,
    L37._BASE30_SCHEMAS,
)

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
const _CURRENT_CR1_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "49bfafccc3cd0bf52db73af06d8fe2c696e4e244c2671adeb9f11f15b4e71dea"
const CURRENT_CR1_PROFILE_REGISTRY_ID = _CURRENT_CR1_PROFILE_REGISTRY_ID
const _CURRENT_CR1_RUNTIME_TAG = "autotqft-atlas-runtime-contract@v2"
const _CURRENT_CR1_RUNTIME_PREFIX = "atlas-runtime-contract-v2-sha256-"
const _CURRENT_CR1_COMPONENT_TAG = "autotqft-cr1-runtime-component@v1"
const _CURRENT_CR1_COMPONENT_PREFIX = "cr1-runtime-component-sha256-"
const _CURRENT_QUALIFICATION_RUNTIME_ID =
    "atlas-category-release-qualification-runtime-sha256-" *
    "2830ef8bc93fa6afefc335b82cd0fbc622acf3a69092e397b06492975bef9387"
const _CURRENT_QUALIFICATION_EXPECTED = (
    base_runtime_id=
        "scalar-a1-release-runtime-sha256-1d5e0b9b4011b1c120b6643075584f403519bff98701106927aed3cbc8cb755f",
    effective_id=
        "scalar-a1-release-profile-effective-sha256-ff49c0f2544cb5332a28e473b5d0cac046f5cca2e1b8d1733bf7be6df727c106",
    component_id=
        "scalar-a1-release-profile-component-sha256-f573b9827bc42ffc38cd25371e43280296a1256a8644e07f9f58fc5201dc2bd1",
    repository_projection_sha256=
        "79f5786275d3a9045f21019d1213f9d86b9426c2ba2c319e9820008162b804ac",
    identity_path="prototype/identity_domain_registry_current_candidate.json",
    identity_semantic_sha256=
        "8eb43f6f6a8d0e79bdad8c539a4837c2880813d3750974e9e464bd0258798387",
    bootstrap_sha256=
        "79190c6ceb61906eda77e0e9cfdeb4779a3e5690be1938171d2a3c1a6f784cc9",
    bootstrap_byte_count=20822,
    component_count=256,
    component_source_count=255,
    source_schema_counts=Dict(
        "implementation-source@v1" => 3,
        "json-document-source@v1" => 38,
        "json-schema-source@v1" => 69,
        "julia-source@v1" => 37,
        "python-source@v1" => 109,
    ),
)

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
const _CURRENT_CR1_SCHEMAS = union(
    copy(L37._BASE30_SCHEMAS), _CURRENT_PROVENANCE_SCHEMAS)

const _CURRENT_COMPONENT_SOURCE_REFERENCE = Dict{String,Any}(
    "schema" => IR.ARTIFACT_REFERENCE_SCHEMA,
    "artifact_id" =>
        "cr1-runtime-component-sha256-" *
        "35d69a4171ae827b6e6621204470df72a2b360c24e4afad8a88bbd89d1f06c15",
    "artifact_schema" => "json-document-source@v1",
    "media_type" => "application/json",
    "byte_count" => 300206,
    "sha256" => _COMPONENT_RAW_SHA256,
)
const _CURRENT_ATLAS_SOURCE_REFERENCE = Dict{String,Any}(
    "schema" => IR.ARTIFACT_REFERENCE_SCHEMA,
    "artifact_id" =>
        "cr1-runtime-component-sha256-" *
        "4ec1e6f673408f21d60b7e8de79cea204eda84c496302b7adbb063cef67b0885",
    "artifact_schema" => "json-document-source@v1",
    "media_type" => "application/json",
    "byte_count" => 112313,
    "sha256" =>
        "a6c2004654fba2064eec0621f09c6790e99f299c5f7f9bc69a82c86d62656ab7",
)
const _CURRENT_PROFILE_COMPONENT_ROLE = "atlas_profile_registry_validator"
const _CURRENT_PROFILE_COMPONENT_MODULE =
    "scalar_a1_release_current_direct_profile_registry"
const _CURRENT_PROFILE_DEPENDENCY_COUNT = 179
const _CURRENT_PROFILE_DEPENDENCY_SHA256 =
    "c638b3c12b7fb899926fcbdcef5707a1ddf0cfcd0650a8c3a11b82b205865bc9"
const _CURRENT_CONTROL_SOURCE_PATH =
    "prototype/scalar_a1_release_current_control_runtime.py"
const _CURRENT_CONTROL_FALSE_AUTHORITY_FIELDS = (
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority",
    "current_view_authority", "released_authority", "writer_authority",
    "product_authority",
)
const _CURRENT_C6_RUNTIME_FIELDS = (
    "activation", "authority", "base_successor_runtime_contract",
    "effective_component_registry", "profile_registry",
    "profile_component_binding", "components", "execution_runtime_schema",
    "exact_source_bytes_required", "caller_selected_callbacks",
    "category_algebra_recomputed", _CURRENT_CONTROL_FALSE_AUTHORITY_FIELDS...,
)
const _CURRENT_ASSURANCE_RUNTIME_FIELDS = (
    "activation", "authority", "base_c6_profile_runtime_contract",
    "effective_component_registry", "profile_registry",
    "profile_component_binding", "components",
    "exact_source_bytes_required", "caller_selected_callbacks",
    "category_algebra_recomputed", _CURRENT_CONTROL_FALSE_AUTHORITY_FIELDS...,
)

const _CURRENT_CONTROL_RUNTIME_ORDER = (
    L37.RUNTIME_SCHEMA, L49.C6_RUNTIME_SCHEMA,
    L49.ASSURANCE_RUNTIME_SCHEMA, L58.RUNTIME_SCHEMA,
    L62.RUNTIME_SCHEMA, L66.RUNTIME_SCHEMA, L70.RUNTIME_SCHEMA,
)
const _CURRENT_CONTROL_RUNTIME_SPECS = Dict{String,Any}(
    L37.RUNTIME_SCHEMA => (
        stage="successor",
        runtime_id=
            "atlas-runtime-contract-v3-sha256-" *
            "d4857cb3b0e4dc9f9ccb2c01c7b871b3b16afc15ee09ace9e31dd59b8fd3e831",
        prefix=L37._RUNTIME_PREFIX, tag=L37._RUNTIME_TAG,
        authority="combined_exact_byte_runtime_no_verdict_no_writer",
        fields=L37._RUNTIME_BODY_FIELDS,
        registry_id=CURRENT_SUCCESSOR_PROFILE_REGISTRY_ID,
        profile_count=40, profile_schemas=_CURRENT_SUCCESSOR_SCHEMAS,
        base_field="base_cr1_runtime_contract",
        base_schema=IR.RUNTIME_CONTRACT_SCHEMA,
        base_id=_CURRENT_CR1_RUNTIME_ID,
        base_role="base_cr1_runtime", base_occurrence="base-cr1-runtime",
        component_role="validator_component",
        component_occurrence_prefix="component-source-",
        occurrence_count=137,
        scope="closed_artifact_scalar_a1_receipt_backed_successor",
        callable="compile_current_successor_profile_registry_candidate",
        implementation_id=
            "431158922c21642e61063c93c34696d90766d3e5cf57f26cab5f20e80265270a",
        binding_id=
            "VC2-sha256-8c082ddfd03306fda0cefb6de08c1d4e550358173ded7f831aa190998bdae760",
        local_paths=nothing,
    ),
    L49.C6_RUNTIME_SCHEMA => (
        stage="c6",
        runtime_id=
            "atlas-independent-c6-runtime-sha256-" *
            "b6f5a04b9c2dcab05cb5c0a482f3791c4cd7a259e932c8b8a15efcf8f717a035",
        prefix=L49._C6_RUNTIME_PREFIX, tag=L49._C6_RUNTIME_TAG,
        authority=L49._C6_RUNTIME_AUTHORITY,
        fields=_CURRENT_C6_RUNTIME_FIELDS,
        registry_id=CURRENT_C6_PROFILE_REGISTRY_ID,
        profile_count=50, profile_schemas=_CURRENT_C6_SCHEMAS,
        base_field="base_successor_runtime_contract",
        base_schema=L37.RUNTIME_SCHEMA,
        base_id=
            "atlas-runtime-contract-v3-sha256-" *
            "d4857cb3b0e4dc9f9ccb2c01c7b871b3b16afc15ee09ace9e31dd59b8fd3e831",
        base_role="base_successor_runtime",
        base_occurrence="base-successor-runtime",
        component_role="c6_profile_component",
        component_occurrence_prefix="component-", occurrence_count=5,
        scope="closed_artifact_scalar_a1_receipt_backed_independent_c6",
        callable="compile_current_c6_profile_registry_candidate",
        implementation_id=
            "1c17c03446d60ef40beccd65c3d8f65e5e8982551c9fb45ad655528195c4da9a",
        binding_id=
            "VC2-sha256-a4c870edf18d1c4e20088e5ac5bb5c8cc3e2b56f5340cd7d002f274b2fbd6e35",
        local_paths=(
            _CURRENT_CONTROL_SOURCE_PATH,
            "prototype/solver_verifier_cr1_independent_c6_records.py",
            "prototype/solver_verifier_cr1_successor_compact_c6.py",
        ),
    ),
    L49.ASSURANCE_RUNTIME_SCHEMA => (
        stage="assurance",
        runtime_id=
            "atlas-c6-assurance-runtime-sha256-" *
            "79d38a57235cb14947b5ae41007f7119ec6f9a83b28920feab60914fb4bcaf5c",
        prefix=L49._ASSURANCE_RUNTIME_PREFIX,
        tag=L49._ASSURANCE_RUNTIME_TAG,
        authority=L49._ASSURANCE_RUNTIME_AUTHORITY,
        fields=_CURRENT_ASSURANCE_RUNTIME_FIELDS,
        registry_id=CURRENT_C6_ASSURANCE_PROFILE_REGISTRY_ID,
        profile_count=52, profile_schemas=_CURRENT_C6_ASSURANCE_SCHEMAS,
        base_field="base_c6_profile_runtime_contract",
        base_schema=L49.C6_RUNTIME_SCHEMA,
        base_id=
            "atlas-independent-c6-runtime-sha256-" *
            "b6f5a04b9c2dcab05cb5c0a482f3791c4cd7a259e932c8b8a15efcf8f717a035",
        base_role="base_c6_profile_runtime",
        base_occurrence="base-c6-profile-runtime",
        component_role="assurance_profile_component",
        component_occurrence_prefix="component-", occurrence_count=4,
        scope="closed_artifact_scalar_a1_c6_assurance",
        callable="compile_current_c6_assurance_profile_registry_candidate",
        implementation_id=
            "3cedb663760e4544d70f6d9b56f9d757f5ae0ac3cf017c85b45167485bdd62ff",
        binding_id=
            "VC2-sha256-f7ecb93a81636821ac67ec505d98de001f8d7e2635ec7133dd79029adefef56c",
        local_paths=(
            _CURRENT_CONTROL_SOURCE_PATH,
            "prototype/solver_verifier_cr1_c6_assurance.py",
        ),
    ),
    L58.RUNTIME_SCHEMA => (
        stage="native",
        runtime_id=
            "atlas-native-n-context-runtime-sha256-" *
            "83e6bab6090dcad190d5fb454764fc400d8270e1871cb282e8227ef14c348cd1",
        prefix=L58._RUNTIME_PREFIX, tag=L58._RUNTIME_TAG,
        authority=L58._RUNTIME_AUTHORITY, fields=L58._RUNTIME_FIELDS,
        registry_id=CURRENT_NATIVE_PROFILE_REGISTRY_ID,
        profile_count=61, profile_schemas=_CURRENT_NATIVE_SCHEMAS,
        base_field="base_assurance_runtime_contract",
        base_schema=L49.ASSURANCE_RUNTIME_SCHEMA,
        base_id=
            "atlas-c6-assurance-runtime-sha256-" *
            "79d38a57235cb14947b5ae41007f7119ec6f9a83b28920feab60914fb4bcaf5c",
        base_role="base_assurance_runtime",
        base_occurrence="base-assurance-runtime",
        component_role="native_profile_component",
        component_occurrence_prefix="component-", occurrence_count=4,
        scope="closed_artifact_scalar_a1_native_n_context_claim_validation",
        callable="compile_current_native_profile_registry_candidate",
        implementation_id=
            "6ba393a82f04640165c2442a909b414e9d4cbb30100ac0c25512ed2a8ec62c21",
        binding_id=
            "VC2-sha256-59478a17d48103694e6516af44dab135ef68ec2f984828c4ef7c4ef8b607a4c3",
        local_paths=(
            _CURRENT_CONTROL_SOURCE_PATH,
            "prototype/solver_verifier_cr1_native_n_context.py",
        ),
    ),
    L62.RUNTIME_SCHEMA => (
        stage="admission",
        runtime_id=
            "atlas-candidate-admission-runtime-sha256-" *
            "db425df6944c64edfd6a9ee92558f36eff8efeffe8fd5c48e822172895ee496e",
        prefix=L62._RUNTIME_PREFIX, tag=L62._RUNTIME_TAG,
        authority=L62._RUNTIME_AUTHORITY, fields=L62._RUNTIME_FIELDS,
        registry_id=CURRENT_ADMISSION_PROFILE_REGISTRY_ID,
        profile_count=65, profile_schemas=_CURRENT_ADMISSION_SCHEMAS,
        base_field="base_native_runtime_contract",
        base_schema=L58.RUNTIME_SCHEMA,
        base_id=
            "atlas-native-n-context-runtime-sha256-" *
            "83e6bab6090dcad190d5fb454764fc400d8270e1871cb282e8227ef14c348cd1",
        base_role="base_native_runtime", base_occurrence="base-native-runtime",
        component_role="admission_profile_component",
        component_occurrence_prefix="component-", occurrence_count=4,
        scope="closed_artifact_scalar_a1_candidate_admission",
        callable="compile_current_admission_profile_registry_candidate",
        implementation_id=
            "095667b1550ed08077498a6af7c928587432b444114036078d9afa13996ab12b",
        binding_id=
            "VC2-sha256-43f119389a534b1d1aa7dc02beb00616b28fad1a71fa7d1a1dd2027a820de80a",
        local_paths=(
            _CURRENT_CONTROL_SOURCE_PATH,
            "prototype/solver_verifier_cr1_candidate_admission.py",
        ),
    ),
    L66.RUNTIME_SCHEMA => (
        stage="membership",
        runtime_id=
            "atlas-category-membership-runtime-sha256-" *
            "3fbff3ffe99fdbfd0b5eafda32e5020318d6ace77d8f8c5a17f74c21c8176daa",
        prefix=L66._RUNTIME_PREFIX, tag=L66._RUNTIME_TAG,
        authority=L66._RUNTIME_AUTHORITY, fields=L66._RUNTIME_FIELDS,
        registry_id=CURRENT_MEMBERSHIP_PROFILE_REGISTRY_ID,
        profile_count=69, profile_schemas=_CURRENT_MEMBERSHIP_SCHEMAS,
        base_field="base_candidate_admission_runtime",
        base_schema=L62.RUNTIME_SCHEMA,
        base_id=
            "atlas-candidate-admission-runtime-sha256-" *
            "db425df6944c64edfd6a9ee92558f36eff8efeffe8fd5c48e822172895ee496e",
        base_role="base_candidate_admission_runtime",
        base_occurrence="base-admission-runtime",
        component_role="membership_profile_component",
        component_occurrence_prefix="component-", occurrence_count=4,
        scope="closed_artifact_scalar_a1_category_identity_membership",
        callable="compile_current_membership_profile_registry_candidate",
        implementation_id=
            "dc349eb9536ee4283e066e17da80c653b361244621c43004bc299788ac684584",
        binding_id=
            "VC2-sha256-81550b2e0025706dacb7ca9237bfc50c85593edf5159245750f5fd6a2e5ed037",
        local_paths=(
            _CURRENT_CONTROL_SOURCE_PATH,
            "prototype/solver_verifier_cr1_category_membership.py",
        ),
    ),
    L70.RUNTIME_SCHEMA => (
        stage="independent_c7",
        runtime_id=
            "atlas-independent-c7-runtime-sha256-" *
            "a4deb82807a895807bb4e263e1d20e74b6c38b45751b379ea3bb1974f45cfd86",
        prefix=L70._RUNTIME_PREFIX, tag=L70._RUNTIME_TAG,
        authority=L70._RUNTIME_AUTHORITY, fields=L70._RUNTIME_FIELDS,
        registry_id=CURRENT_LAYER73_PROFILE_REGISTRY_ID,
        profile_count=73, profile_schemas=_CURRENT_LAYER73_SCHEMAS,
        base_field="base_category_membership_runtime",
        base_schema=L66.RUNTIME_SCHEMA,
        base_id=
            "atlas-category-membership-runtime-sha256-" *
            "3fbff3ffe99fdbfd0b5eafda32e5020318d6ace77d8f8c5a17f74c21c8176daa",
        base_role="base_category_membership_runtime",
        base_occurrence="base-membership-runtime",
        component_role="independent_c7_runtime_component",
        component_occurrence_prefix="component-", occurrence_count=4,
        scope="closed_artifact_scalar_a1_independent_c7_category_identity",
        callable="compile_current_independent_c7_profile_registry_candidate",
        implementation_id=
            "d4340ec50a96897eca187b01f4fd74c18f2229623e198feecb524efbb99b1375",
        binding_id=
            "VC2-sha256-a976c24820afd6c22ca46f6160b1bfe761dee4bdcd804d85e66971db731c50e5",
        local_paths=(
            _CURRENT_CONTROL_SOURCE_PATH,
            "prototype/solver_verifier_cr1_independent_c7.py",
        ),
    ),
)

struct Current88ReplayRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::Current88ReplayRejected) =
    print(io, error.message)

struct Current88ReplayResult
    manifest_id::String
    terminal_profile_registry_id::String
    profile_count::Int
    unsupported_profile_count::Int
    artifact_count::Int
    typed_occurrence_count::Int
    profiles::Vector{String}
    artifact_ids::Vector{String}
    occurrences::Vector{IR.DependencyOccurrence}
    all_artifact_payload_digests_checked::Bool
    complete_88_profile_registry_independently_validated::Bool
    every_archived_artifact_independently_profile_validated::Bool
    all_typed_occurrences_independently_extracted::Bool
    retained_cross_document_joins_replayed::Bool
    selected_origin_support_projection_replayed::Bool
    category_algebra_recomputed::Bool
    scientific_authority::Bool
    release_authority::Bool
end

_reject(message) = throw(Current88ReplayRejected(String(message)))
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

function _historical85_projection(registry)
    projected = _copy_exact(registry)
    rows = Any[]
    for row in projected["body"]["profiles"]
        schema = String(row["artifact_schema"])
        schema in _CURRENT_PROVENANCE_SCHEMAS && continue
        item = _copy_exact(row)
        if schema == IR.RUNTIME_CONTRACT_SCHEMA
            item["dependency_rules"] = Any[
                rule for rule in item["dependency_rules"]
                if rule["role"] != "runtime_component_registry_snapshot"]
        end
        expanded_roles = get(_CURRENT_RELEASE_EXPANDED_ROLES, schema, Set())
        if !isempty(expanded_roles)
            for rule in item["dependency_rules"]
                role = String(rule["role"])
                if role in expanded_roles
                    targets = Set(String.(rule["target_artifact_schemas"]))
                    _CURRENT_PROVENANCE_SCHEMAS <= targets ||
                        _reject("current " * schema * " omitted a flat-current " *
                                "target from role " * role)
                    rule["target_artifact_schemas"] = Any[
                        target for target in rule["target_artifact_schemas"]
                        if !(String(target) in _CURRENT_PROVENANCE_SCHEMAS)]
                end
            end
        end
        push!(rows, item)
    end
    projected["body"]["profiles"] = rows
    projected["registry_id"] = L85.TERMINAL_PROFILE_REGISTRY_ID
    try
        L85.validate_layer85_registry(projected)
    catch error
        _reject("current registry does not project exactly to frozen layer 85: " *
                sprint(showerror, error))
    end
    projected
end

function validate_current88_registry(registry)
    document = try
        IR.validate_profile_registry(registry)
    catch error
        _reject("current terminal registry failed generic exact validation: " *
                sprint(showerror, error))
    end
    document["registry_id"] == CURRENT_TERMINAL_PROFILE_REGISTRY_ID &&
        length(document["body"]["profiles"]) == CURRENT_PROFILE_COUNT ||
        _reject("current terminal registry changed its exact identity or count")
    descriptors = IR._descriptor_map(document)
    Set(keys(descriptors)) == _CURRENT_LAYER88_SCHEMAS ||
        _reject("current terminal registry has a missing or extra profile")
    _CURRENT_DISPATCH_SCHEMAS == _CURRENT_LAYER88_SCHEMAS ||
        _reject("current reader does not dispatch every registered profile")
    _historical85_projection(document)
    _validate_current_runtime_descriptor(descriptors[IR.RUNTIME_CONTRACT_SCHEMA])
    for (schema, expected) in _expected_current_descriptors()
        get(descriptors, schema, nothing) == expected ||
            _reject("current provenance descriptor changed for " * schema)
    end
    document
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

function _validate_current73_registry(registry, terminal_registry)
    document = try
        IR.validate_profile_registry(registry)
    catch error
        _reject("current layer-73 registry failed generic validation: " *
                sprint(showerror, error))
    end
    document["registry_id"] == CURRENT_LAYER73_PROFILE_REGISTRY_ID &&
        length(document["body"]["profiles"]) == 73 ||
        _reject("current layer-73 registry changed its exact identity or count")
    expected = _copy_exact(terminal_registry)
    expected["body"]["profiles"] = Any[
        row for row in expected["body"]["profiles"]
        if row["artifact_schema"] in _CURRENT_LAYER73_SCHEMAS]
    expected["registry_id"] = CURRENT_LAYER73_PROFILE_REGISTRY_ID
    document == expected ||
        _reject("current layer-73 registry is not the exact terminal projection")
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

# Layer 58 fixed one historical Atlas Runtime identity into its independent
# reader.  The flat-current records deliberately mint a different identity:
# their mathematical record semantics are unchanged, but their Runtime and
# validator-component provenance is rebound to the reviewed current source
# snapshot.  Keep the frozen reader untouched and validate that new binding
# here.  In particular, no current identity is rewritten to a historical ID.
const _CURRENT_ATLAS_RUNTIME_ID =
    "RC2-sha256-26b5e19cb38144c1df8cfa7f8aa45b1ce67216b4095d5b3504027c12bfa9a9ba"
const _CURRENT_ATLAS_RUNTIME_DOMAIN =
    "autotqft.atlas.runtime-contract@candidate-v1"
const _CURRENT_ATLAS_RUNTIME_BODY_SCHEMA =
    "scientific-runtime-contract-body@v1"
const _CURRENT_COMPONENT_DOMAIN =
    "autotqft.validator-callback@atlas-current-source-bound-candidate-v1"
const _CURRENT_COMPONENT_BODY_SCHEMA =
    "atlas-current-validator-callback-binding-body@v1"
const _CURRENT_DESCRIPTOR_DOMAIN =
    "autotqft.validator-component@atlas-current-candidate-v1"
const _CURRENT_DESCRIPTOR_BODY_SCHEMA =
    "atlas-current-validator-component-binding-body@v1"
const _CURRENT_ATLAS_COMPONENT_IDS = Dict{Tuple{String,String},String}(
    ("additional_artifact_relation_validator",
     "based_ring_equivalence_context_for_f_or_fr") =>
        "VC2-sha256-59206922866c911b114265b58b7242d621a16a70681b00b4ed0d736cae40b67a",
    ("artifact_locator", "based_ring_canonical_evidence_package") =>
        "VC2-sha256-7a2b00de43fb834b5dbf904df87d10bf796b7ca1aebf539a5731d4eaba04b12a",
    ("artifact_parser", "based_ring_canonical_evidence_package") =>
        "VC2-sha256-798c7346852df3c25fa4681a6e3d33a8721a0752245e6688e9e299fa73e519fd",
    ("evidence_replayer", "based_ring_canonicalization_e3") =>
        "VC2-sha256-514e9cf9112959e4dd9571a0483c14b1820047791ec044c3d9a5f04f793e0008",
    ("proposition_validator", "based_ring_canonical_identity") =>
        "VC2-sha256-008a42368c243a48f9a23831230405c7c6e57fd03739a7543a84fa487ac057d2",
    ("proposition_validator", "n_based_ring_validity_v2") =>
        "VC2-sha256-eef238fc96a7b9369f6e22a15f88129edb60194c092b388dd025de7f521b1f49",
    ("subject_and_parent_validator",
     "based_ring_subject_from_validity_and_canonical") =>
        "VC2-sha256-58fcf4ab798edb8a6cc9644a13aaaca70a6ea98f365ff0671da8344cc8901cce",
    ("subject_and_parent_validator",
     "braided_fusion_category_scalar_with_based_ring_context") =>
        "VC2-sha256-869cc3e44214cbf8049e4df4eca1918fb73a569b88cad0713e0e959156226b51",
    ("subject_and_parent_validator",
     "fusion_category_scalar_with_based_ring_context") =>
        "VC2-sha256-812aa17bcb6a5fca52fc85bc218656100beb4f8738d522e6378456c6eae7ea61",
)
const _CURRENT_RUNTIME_ARTIFACT_REFERENCE = Dict{String,Any}(
    "schema" => IR.ARTIFACT_REFERENCE_SCHEMA,
    "artifact_id" =>
        "atlas-runtime-contract-current-sha256-a6c2004654fba2064eec0621f09c6790e99f299c5f7f9bc69a82c86d62656ab7",
    "artifact_schema" => "atlas-runtime-contract-current@v1-candidate",
    "media_type" => "application/json",
    "byte_count" => 112313,
    "sha256" =>
        "a6c2004654fba2064eec0621f09c6790e99f299c5f7f9bc69a82c86d62656ab7",
)
const _CURRENT_COMPONENT_REGISTRY_REFERENCE = Dict{String,Any}(
    "schema" => IR.ARTIFACT_REFERENCE_SCHEMA,
    "artifact_id" => _COMPONENT_ARTIFACT_ID,
    "artifact_schema" => COMPONENT_REGISTRY_SCHEMA,
    "media_type" => "application/json",
    "byte_count" => 300206,
    "sha256" => _COMPONENT_RAW_SHA256,
)

function _validate_current_component_descriptor(identity, role, scope)
    L58._identity(
        identity, _CURRENT_DESCRIPTOR_DOMAIN, "VC",
        _CURRENT_DESCRIPTOR_BODY_SCHEMA, "current validator descriptor")
    payload = _require_keys(identity["payload"], (
        "schema", "source_registry", "current_registry", "role", "scope",
        "implementation_id", "component", "callbacks_activated",
        "released_authority", "product_authority"),
        "current validator descriptor payload")
    payload["role"] == role && payload["scope"] == scope &&
        payload["callbacks_activated"] === false &&
        payload["released_authority"] === false &&
        payload["product_authority"] === false &&
        payload["current_registry"] == _CURRENT_COMPONENT_REGISTRY_REFERENCE ||
        _reject("current validator descriptor changed role, scope, registry, or authority")
    implementation = payload["implementation_id"]
    implementation isa AbstractString &&
        occursin(r"\A[0-9a-f]{64}\z", String(implementation)) ||
        _reject("current validator descriptor implementation ID is invalid")
    component = _require_dict(
        payload["component"], "current validator component implementation")
    get(component, "role", nothing) == role &&
        get(component, "unsupported_scope_semantics", nothing) == "fail_closed" &&
        scope in get(component, "supported_scopes", Any[]) ||
        _reject("current validator descriptor changed its scientific scope")
    identity
end

function _validate_current_component_identity(identity, role, scope)
    L58._identity(
        identity, _CURRENT_COMPONENT_DOMAIN, "VC",
        _CURRENT_COMPONENT_BODY_SCHEMA, "current validator callback")
    payload = _require_keys(identity["payload"], (
        "schema", "role", "scope", "implementation_id", "component",
        "descriptor_binding", "callbacks_activated", "released_authority",
        "product_authority"), "current validator callback payload")
    payload["role"] == role && payload["scope"] == scope &&
        payload["callbacks_activated"] === true &&
        payload["released_authority"] === false &&
        payload["product_authority"] === false ||
        _reject("current validator callback changed role, scope, or authority")
    descriptor = _validate_current_component_descriptor(
        payload["descriptor_binding"], role, scope)
    payload["implementation_id"] == descriptor["payload"]["implementation_id"] &&
        payload["component"] == descriptor["payload"]["component"] ||
        _reject("current callback differs from its exact descriptor binding")
    expected_id = get(_CURRENT_ATLAS_COMPONENT_IDS, (String(role), String(scope)), nothing)
    expected_id !== nothing && identity["id"] == expected_id ||
        _reject("current callback is not the exact Runtime-bound component")
    identity
end

function _validate_current_atlas_runtime(identity)
    L58._identity(
        identity, _CURRENT_ATLAS_RUNTIME_DOMAIN, "RC",
        _CURRENT_ATLAS_RUNTIME_BODY_SCHEMA, "current Atlas Runtime")
    identity["id"] == _CURRENT_ATLAS_RUNTIME_ID ||
        _reject("current Atlas Runtime differs from the exact reviewed identity")
    payload = _require_keys(identity["payload"], (
        "schema", "runtime_contract_artifact", "contract",
        "released_authority", "product_authority"),
        "current Atlas Runtime payload")
    payload["runtime_contract_artifact"] ==
            _CURRENT_RUNTIME_ARTIFACT_REFERENCE &&
        payload["released_authority"] === false &&
        payload["product_authority"] === false ||
        _reject("current Atlas Runtime artifact binding or authority changed")
    contract = _require_dict(payload["contract"], "current Atlas Runtime contract")
    get(contract, "schema", nothing) ==
            "atlas-runtime-contract-current@v1-candidate" &&
        get(contract, "contract_version", nothing) ==
            "autotqft-atlas-runtime@flat-current-interface-candidate-1" &&
        get(contract, "activation", nothing) == "release-candidate" &&
        get(contract, "authority", nothing) ==
            "runtime_binding_only_no_admission_no_writer_no_product" &&
        get(contract, "contract_semantics", nothing) ==
            "v1-record-and-engine-semantics-rebound-to-one-flat-current-interface-snapshot-without-runtime-predecessor-execution" &&
        get(contract, "historical_source_chain_required_at_runtime", nothing) === false &&
        get(contract, "callbacks_activated", nothing) === true ||
        _reject("current Atlas Runtime crossed its reviewed semantic boundary")
    _require_false_fields(contract, (
        "scientific_authority", "admission_authority", "release_authority",
        "writer_authority", "product_authority", "migration_authority",
        "compatibility_authority"), "current Atlas Runtime contract")
    identity
end

function _current_runtime_component_map(runtime_identity)
    _validate_current_atlas_runtime(runtime_identity)
    rows = runtime_identity["payload"]["contract"]["required_component_scopes"]
    rows isa AbstractVector && length(rows) == 9 ||
        _reject("current Atlas Runtime changed its nine component scopes")
    result = Dict{Tuple{String,String},Any}()
    for row in rows
        item = _require_keys(
            row, ("role", "scope", "component"),
            "current Atlas Runtime component scope")
        role = String(item["role"])
        scope = String(item["scope"])
        key = (role, scope)
        haskey(result, key) &&
            _reject("current Atlas Runtime repeats a component scope")
        component = _validate_current_component_identity(
            item["component"], role, scope)
        result[key] = component
    end
    result
end

function _validate_current_component_rows(rows, runtime_identity, expected, label)
    rows isa AbstractVector && length(rows) == length(expected) ||
        _reject(label * " changed its current component accounting")
    runtime_components = _current_runtime_component_map(runtime_identity)
    for (row, key) in zip(rows, expected)
        item = _require_keys(
            row, ("role", "scope", "component"),
            label * " current component binding")
        (String(item["role"]), String(item["scope"])) == key ||
            _reject(label * " current component role/scope order changed")
        component = L58._identity_reference(
            item["component"], label * " current component reference")
        _validate_current_component_identity(component, key[1], key[2])
        L58._same_exact(
            component, runtime_components[key], label * " current Runtime component")
    end
    rows
end

function _validate_current_e3(identity, logical_n, package, runtime_components)
    L58._identity(identity, L58._E3_DOMAIN, "ER", L58._E3_BODY_SCHEMA,
                  "current E3 result")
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
        "released_authority", "product_authority"), "current E3 result body")
    body["authority"] == L58._CANDIDATE_AUTHORITY &&
        body["assurance_profile"] == L58._E3_PROFILE &&
        body["assurance_level"] == 3 &&
        body["all_required_replays_completed"] === true &&
        body["solver_or_producer_return_is_authority"] === false &&
        body["reference_checker_alone_is_authority"] === false &&
        body["runtime_paths_in_identity"] === false &&
        body["released_authority"] === false &&
        body["product_authority"] === false ||
        _reject("current E3 result crossed its retained-evidence boundary")
    L58._validate_evidence_package(body["evidence_package"])
    L58._same_exact(body["evidence_package"], package,
                    "current E3 evidence package")
    component = body["evidence_replayer_component"]
    key = ("evidence_replayer", "based_ring_canonicalization_e3")
    _validate_current_component_identity(component, key...)
    L58._same_exact(component, runtime_components[key],
                    "current E3 Runtime component")
    body["certificate_sha256"] ==
        L58._package_member(package, "canonicalization_certificate")["sha256"] ||
        _reject("current E3 certificate digest differs from its package")
    occursin(r"\A[0-9a-f]{64}\z", String(body["source_presentation_sha256"])) &&
        occursin(r"\A[0-9a-f]{64}\z", String(body["toolchain_manifest_sha256"])) ||
        _reject("current E3 retained digests are invalid")
    body["canonical_payload_sha256"] ==
        _sha256(IR.canonical_stream_bytes(body["canonical_payload"])) ||
        _reject("current E3 canonical payload digest is stale")
    expected_canonical = L58._canonical_from_n(logical_n)
    L58._same_exact(body["canonical_payload"], expected_canonical,
                    "current E3 independently reconstructed based ring")
    body["python_full_reconstruction_and_replay"] == Dict{String,Any}(
        "profile" => "python-lrat-full-reconstruction@candidate-v1",
        "completed" => true, "both_propositions_replayed" => true) ||
        _reject("current E3 Python replay statement changed")
    body["julia_full_reconstruction_and_replay"] == Dict{String,Any}(
        "profile" => "julia-lrat-independent-reconstruction@candidate-v1",
        "completed" => true, "both_propositions_replayed" => true,
        "normalized_result_agrees" => true) ||
        _reject("current E3 Julia replay statement changed")
    references = body["third_party_reference_replays"]
    references isa AbstractVector && length(references) == 2 ||
        _reject("current E3 reference replay accounting changed")
    for (row, statement) in zip(references, (
            "strictly_smaller_relabeling_does_not_exist",
            "unlisted_minimizer_does_not_exist"))
        item = _require_keys(row, (
            "checker_profile", "statement", "returncode", "completed",
            "checker_alone_is_authority"), "current E3 reference replay")
        item == Dict{String,Any}(
            "checker_profile" =>
                "source-pinned-lrat-trim-development-reference@v1",
            "statement" => statement, "returncode" => 20,
            "completed" => true, "checker_alone_is_authority" => false) ||
            _reject("current E3 reference replay statement changed")
    end
    body
end

function _validate_current_canonical_proposition(
        identity, logical_n, package, e3, runtime_components)
    L58._identity(
        identity, L58._CANONICAL_DOMAIN, "CP", L58._CANONICAL_BODY_SCHEMA,
        "current canonical based-ring proposition")
    body = _require_keys(identity["payload"], (
        "schema", "authority", "logical_presentation", "canonical_payload",
        "canonicalization_ruleset", "route", "evidence_package",
        "evidence_replay_result", "automorphism_order_established",
        "equivalence_context_required_for_n_subject", "released_authority",
        "product_authority"), "current canonical proposition body")
    body["authority"] == L58._CANDIDATE_AUTHORITY &&
        body["canonicalization_ruleset"] == L58._CANONICAL_RULESET &&
        body["route"] == L58._E3_ROUTE &&
        body["automorphism_order_established"] === true &&
        body["equivalence_context_required_for_n_subject"] === false &&
        body["released_authority"] === false &&
        body["product_authority"] === false ||
        _reject("current canonical proposition crossed its candidate boundary")
    L58._same_exact(body["logical_presentation"], logical_n,
                    "current canonical proposition logical N")
    L58._same_exact(body["evidence_package"], package,
                    "current canonical proposition package")
    L58._same_exact(body["evidence_replay_result"], e3,
                    "current canonical proposition E3 result")
    e3_body = _validate_current_e3(
        e3, logical_n, package, runtime_components)
    L58._same_exact(body["canonical_payload"], e3_body["canonical_payload"],
                    "current canonical proposition E3 payload")
    L58._same_exact(body["canonical_payload"], L58._canonical_from_n(logical_n),
                    "current independently reconstructed canonical proposition")
    identity
end

function _validate_current_equivalence_context(identity, runtime_components)
    L58._identity(
        identity, L58._CONTEXT_DOMAIN, "EC", L58._CONTEXT_BODY_SCHEMA,
        "current based-ring equivalence context")
    body = _require_keys(identity["payload"], (
        "schema", "authority", "logical_presentation",
        "canonical_proposition", "canonical_payload", "selector",
        "canonical_to_source_labels", "automorphism_representation",
        "canonical_label_image_permutations", "evidence_package",
        "evidence_replay_result", "required_for_n_subject",
        "required_for_complete_f_or_fr_quotient", "released_authority",
        "product_authority"), "current equivalence-context body")
    body["authority"] == L58._CANDIDATE_AUTHORITY &&
        body["selector"] == L58._CONTEXT_SELECTOR &&
        body["automorphism_representation"] == L58._AUT_REPRESENTATION &&
        body["required_for_n_subject"] === false &&
        body["required_for_complete_f_or_fr_quotient"] === true &&
        body["released_authority"] === false &&
        body["product_authority"] === false ||
        _reject("current equivalence context crossed its candidate boundary")
    logical_n = body["logical_presentation"]
    L58._validate_n_mathematics(logical_n)
    package = L58._validate_evidence_package(body["evidence_package"])
    e3 = body["evidence_replay_result"]
    e3_body = _validate_current_e3(
        e3, logical_n, package, runtime_components)
    _validate_current_canonical_proposition(
        body["canonical_proposition"], logical_n, package, e3,
        runtime_components)
    L58._same_exact(body["canonical_payload"], e3_body["canonical_payload"],
                    "current equivalence-context E3 payload")
    context_material = Dict{String,Any}(
        "selector" => body["selector"],
        "canonical_to_source_labels" => body["canonical_to_source_labels"],
        "automorphism_representation" => body["automorphism_representation"],
        "canonical_label_image_permutations" =>
            body["canonical_label_image_permutations"],
    )
    L58._same_exact(
        context_material, e3_body["normalized_equivalence_context"],
        "current equivalence-context E3 normalized action")
    # This is the frozen Layer58 scientific relation semantics: reconstruct N,
    # prove that every declared permutation preserves it, and prove the exact
    # action is a complete finite group.  Only its provenance binding differs.
    L58._validate_context_action(body, logical_n)
    identity
end

function _validate_current_equivalence_context(identity)
    body = _require_dict(identity["payload"], "current equivalence-context body")
    e3 = _require_dict(
        get(body, "evidence_replay_result", nothing), "current context E3")
    e3_body = _require_dict(get(e3, "payload", nothing), "current context E3 body")
    component = get(e3_body, "evidence_replayer_component", nothing)
    key = ("evidence_replayer", "based_ring_canonicalization_e3")
    _validate_current_component_identity(component, key...)
    _validate_current_equivalence_context(identity, Dict(key => component))
end

function _validate_current_subject_identity(identity)
    L58._identity(
        identity, L58._SUBJECT_DOMAIN, "SR", L58._SUBJECT_BODY_SCHEMA,
        "current subject record")
    body = _require_keys(identity["payload"], (
        "schema", "runtime_contract", "support_profile", "subject_kind",
        "subject", "primary_artifacts", "propositions", "evidence_package",
        "evidence_replay_results", "component_bindings",
        "support_dependencies", "outcome", "equivalence_context_consumed",
        "complete_support_accounting", "released_authority",
        "product_authority"), "current subject record body")
    body["support_profile"] ==
            "based-ring-from-n-validity-and-canonical@candidate-v1" &&
        body["subject_kind"] == "based_ring" &&
        body["support_dependencies"] == Any[] &&
        body["outcome"] == "PROVED_RESOLVED" &&
        body["equivalence_context_consumed"] === false &&
        body["complete_support_accounting"] === true &&
        body["released_authority"] === false &&
        body["product_authority"] === false ||
        _reject("current subject record crossed its exact candidate boundary")
    runtime = L58._identity_reference(
        body["runtime_contract"], "current subject runtime")
    runtime_components = _current_runtime_component_map(runtime)
    _validate_current_component_rows(
        body["component_bindings"], runtime, L58._SUBJECT_COMPONENTS,
        "current subject record")
    artifacts = body["primary_artifacts"]
    artifacts isa AbstractVector && length(artifacts) == 1 ||
        _reject("current subject record does not have exactly one logical N")
    artifact = _require_keys(only(artifacts),
        ("role", "artifact_profile", "artifact"),
        "current subject primary artifact")
    artifact["role"] == "subject_coordinates" &&
        artifact["artifact_profile"] == "n_coordinates" ||
        _reject("current subject primary artifact changed role")
    logical_n = L58._identity_reference(
        artifact["artifact"], "current subject logical N")
    L58._validate_n_mathematics(logical_n)
    based_ring = L58._identity_reference(body["subject"],
                                          "current subject based ring")
    try
        L37._validate_based_ring_identity(based_ring)
    catch error
        _reject("current subject based ring is invalid: " * sprint(showerror, error))
    end
    propositions = body["propositions"]
    propositions isa AbstractVector && length(propositions) == 2 ||
        _reject("current subject proposition accounting changed")
    roles = String[]
    proposition_map = Dict{String,Any}()
    for row in propositions
        item = _require_keys(row, ("role", "proposition"),
                             "current subject proposition")
        role = String(item["role"])
        haskey(proposition_map, role) &&
            _reject("current subject repeats a proposition role")
        push!(roles, role)
        proposition_map[role] = L58._identity_reference(
            item["proposition"], "current subject proposition identity")
    end
    roles == ["based_ring_canonical_identity", "n_based_ring_validity_v2"] ||
        _reject("current subject proposition order or universe changed")
    package = L58._identity_reference(
        body["evidence_package"], "current subject evidence package")
    L58._validate_evidence_package(package)
    replays = body["evidence_replay_results"]
    replays isa AbstractVector && length(replays) == 1 ||
        _reject("current subject E3 accounting changed")
    e3 = L58._identity_reference(only(replays), "current subject E3 result")
    _validate_current_e3(e3, logical_n, package, runtime_components)
    canonical = proposition_map["based_ring_canonical_identity"]
    validity = proposition_map["n_based_ring_validity_v2"]
    _validate_current_canonical_proposition(
        canonical, logical_n, package, e3, runtime_components)
    L58._validate_n_validity(validity, logical_n)
    L58._same_exact(
        based_ring["payload"], canonical["payload"]["canonical_payload"],
        "current subject based-ring/canonical proposition")
    L58._same_exact(
        based_ring["payload"], L58._canonical_from_n(logical_n),
        "current subject independently canonicalized based ring")
    Dict{String,Any}(
        "identity" => identity, "runtime" => runtime,
        "runtime_components" => runtime_components, "logical_n" => logical_n,
        "based_ring" => based_ring, "canonical_proposition" => canonical,
        "n_validity" => validity, "evidence_package" => package,
        "e3" => e3,
    )
end

function _validate_current_subject_record(document)
    identity = L58._typed_identity(
        document, L58.SUBJECT_RECORD_SCHEMA, "support_record_id",
        L58._SUBJECT_DOMAIN, "SR", L58._SUBJECT_BODY_SCHEMA,
        "current subject record")
    _validate_current_subject_identity(identity)
end

function _validate_current_relation_identity(identity)
    L58._identity(
        identity, L58._RELATION_DOMAIN, "AR", L58._RELATION_BODY_SCHEMA,
        "current relation record")
    body = _require_keys(identity["payload"], (
        "schema", "runtime_contract", "relation_profile", "artifact_class",
        "artifact", "subject_kind", "subject", "primary_artifact",
        "propositions", "evidence_package", "evidence_replay_results",
        "component_bindings", "support_dependencies", "endpoints",
        "allowed_consumer_scopes", "outcome", "required_for_n_subject",
        "context_is_category_identity", "complete_support_accounting",
        "released_authority", "product_authority"),
        "current relation record body")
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
        _reject("current relation record crossed its exact candidate boundary")
    runtime = L58._identity_reference(
        body["runtime_contract"], "current relation runtime")
    runtime_components = _current_runtime_component_map(runtime)
    _validate_current_component_rows(
        body["component_bindings"], runtime, L58._RELATION_COMPONENTS,
        "current relation record")
    dependencies = body["support_dependencies"]
    dependencies isa AbstractVector && length(dependencies) == 1 ||
        _reject("current relation record lacks its unique subject dependency")
    subject_identity = L58._identity_reference(
        only(dependencies), "current relation subject dependency")
    subject = _validate_current_subject_identity(subject_identity)
    L58._same_exact(subject["runtime"], runtime,
                    "current relation/subject runtime")
    logical_n = L58._identity_reference(
        body["primary_artifact"], "current relation logical N")
    based_ring = L58._identity_reference(body["subject"],
                                          "current relation based ring")
    context = L58._identity_reference(
        body["artifact"], "current relation equivalence context")
    L58._same_exact(logical_n, subject["logical_n"],
                    "current relation/subject logical N")
    L58._same_exact(based_ring, subject["based_ring"],
                    "current relation/subject based ring")
    _validate_current_equivalence_context(context, runtime_components)
    L58._same_exact(context["payload"]["logical_presentation"], logical_n,
                    "current relation/context logical N")
    propositions = body["propositions"]
    propositions isa AbstractVector && length(propositions) == 1 ||
        _reject("current relation proposition accounting changed")
    proposition = _require_keys(
        only(propositions), ("role", "proposition"),
        "current relation proposition")
    proposition["role"] == "based_ring_canonical_identity" ||
        _reject("current relation proposition changed role")
    L58._same_exact(
        L58._identity_reference(
            proposition["proposition"], "current relation canonical proposition"),
        context["payload"]["canonical_proposition"],
        "current relation/context canonical proposition")
    package = L58._identity_reference(
        body["evidence_package"], "current relation evidence package")
    L58._same_exact(package, context["payload"]["evidence_package"],
                    "current relation/context evidence package")
    replays = body["evidence_replay_results"]
    replays isa AbstractVector && length(replays) == 1 ||
        _reject("current relation E3 accounting changed")
    L58._same_exact(
        L58._identity_reference(only(replays), "current relation E3 result"),
        context["payload"]["evidence_replay_result"],
        "current relation/context E3 result")
    endpoints = _require_keys(
        body["endpoints"], ("logical_presentation", "based_ring_subject"),
        "current relation endpoints")
    L58._same_exact(
        L58._identity_reference(
            endpoints["logical_presentation"], "current relation logical endpoint"),
        logical_n, "current relation logical endpoint")
    L58._same_exact(
        L58._identity_reference(
            endpoints["based_ring_subject"], "current relation based-ring endpoint"),
        based_ring, "current relation based-ring endpoint")
    Dict{String,Any}(
        "identity" => identity, "runtime" => runtime,
        "runtime_components" => runtime_components, "subject" => subject,
        "logical_n" => logical_n, "based_ring" => based_ring,
        "equivalence_context" => context,
    )
end

function _validate_current_relation_record(document)
    identity = L58._typed_identity(
        document, L58.RELATION_RECORD_SCHEMA, "support_record_id",
        L58._RELATION_DOMAIN, "AR", L58._RELATION_BODY_SCHEMA,
        "current relation record")
    _validate_current_relation_identity(identity)
end

function _current_record_projection(identity)
    kind = L58._record_kind(identity)
    kind == "scientific_subject_resolution_record" ?
        _validate_current_subject_identity(identity) :
        _validate_current_relation_identity(identity)
end

function _validate_current_assurance_identity(identity, record_identity)
    L58._identity(
        identity, L58._ASSURANCE_DOMAIN, "AB", L58._ASSURANCE_BODY_SCHEMA,
        "current successor assurance")
    record = _current_record_projection(record_identity)
    record_body = record_identity["payload"]
    body = _require_keys(identity["payload"], (
        "schema", "activation", "runtime_contract", "target_record_kind",
        "target_record", "asserted_outcome", "evidence_package",
        "composite_e3_result", "checker_results", "propositions",
        "component_bindings", "support_dependencies", "support_item_index",
        "support_item_accounting_sha256", "fresh_replay",
        "complete_support_accounting", "released_authority",
        "product_authority"), "current successor assurance body")
    e3 = L58._record_kind(record_identity) ==
        "scientific_subject_resolution_record" ? record["e3"] :
        record["equivalence_context"]["payload"]["evidence_replay_result"]
    e3_body = e3["payload"]
    items = Any[
        L58._support_item("runtime_contract", record_body["runtime_contract"]),
        L58._support_item("target_record", L58._identity_ref(record_identity)),
        L58._support_item("evidence_package", record_body["evidence_package"]),
        L58._support_item(
            "composite_e3_result", record_body["evidence_replay_results"][1]),
    ]
    for (index, row) in enumerate(record_body["propositions"])
        push!(items, L58._support_item(
            "proposition_" * lpad(string(index - 1), 2, '0') * "_" *
                String(row["role"]), row["proposition"]))
    end
    for (index, row) in enumerate(record_body["component_bindings"])
        push!(items, L58._support_item(
            "component_" * lpad(string(index - 1), 2, '0') * "_" *
                String(row["role"]) * "_" * String(row["scope"]),
            row["component"]))
    end
    for (index, dependency) in enumerate(record_body["support_dependencies"])
        push!(items, L58._support_item(
            "support_dependency_" * lpad(string(index - 1), 2, '0'),
            dependency))
    end
    push!(items, L58._support_item(
        "checker_python", e3_body["python_full_reconstruction_and_replay"]))
    push!(items, L58._support_item(
        "checker_julia", e3_body["julia_full_reconstruction_and_replay"]))
    for (index, result) in enumerate(e3_body["third_party_reference_replays"])
        push!(items, L58._support_item(
            "checker_reference_" * lpad(string(index - 1), 2, '0'), result))
    end
    items = L58._canonical_sort(items)
    expected = Dict{String,Any}(
        "schema" => L58._ASSURANCE_BODY_SCHEMA,
        "activation" => "release-candidate",
        "runtime_contract" => _copy_exact(record_body["runtime_contract"]),
        "target_record_kind" => L58._record_kind(record_identity),
        "target_record" => L58._identity_ref(record_identity),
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
        "propositions" => Any[
            _copy_exact(row["proposition"])
            for row in record_body["propositions"]],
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
    L58._same_exact(
        body, expected, "current successor assurance exact reconstruction")
    identity
end

function _validate_current_admission_receipt(document)
    identity = L58._typed_identity(
        document, L58.ADMISSION_RECEIPT_SCHEMA, "receipt_id",
        L58._RECEIPT_DOMAIN, "RA", L58._RECEIPT_BODY_SCHEMA,
        "current admission receipt")
    body = _require_keys(identity["payload"], (
        "schema", "activation", "runtime_contract", "record_kind", "record",
        "assurance_bundle", "support_dependencies", "decision",
        "baseline_validity", "baseline_lifecycle", "record_is_product_row",
        "released_authority", "product_authority"),
        "current admission receipt body")
    body["activation"] == "release-candidate" &&
        body["decision"] == "CANDIDATE_VALIDATED_NOT_RELEASED" &&
        body["baseline_validity"] == "VALID" &&
        body["baseline_lifecycle"] == "ACTIVE" &&
        body["record_is_product_row"] === false &&
        body["released_authority"] === false &&
        body["product_authority"] === false ||
        _reject("current admission receipt crossed its candidate boundary")
    record_identity = L58._identity_reference(
        body["record"], "current admission receipt record")
    record = _current_record_projection(record_identity)
    body["record_kind"] == L58._record_kind(record_identity) ||
        _reject("current admission receipt changed its record kind")
    L58._same_exact(
        L58._identity_reference(
            body["runtime_contract"], "current admission receipt runtime"),
        record["runtime"], "current admission receipt/record runtime")
    L58._same_exact(
        body["support_dependencies"],
        record_identity["payload"]["support_dependencies"],
        "current admission receipt support dependencies")
    assurance = L58._identity_reference(
        body["assurance_bundle"], "current admission receipt assurance")
    _validate_current_assurance_identity(assurance, record_identity)
    Dict{String,Any}(
        "identity" => identity, "record_identity" => record_identity,
        "record" => record, "assurance" => assurance,
        "kind" => body["record_kind"],
    )
end

function _current_manifest_dependency_edges(records)
    rows = Any[]
    for record in values(records)
        for dependency_reference in record["payload"]["support_dependencies"]
            dependency = L58._identity_reference(
                dependency_reference, "current manifest record dependency")
            dependency_id = String(dependency["id"])
            haskey(records, dependency_id) ||
                _reject("current admission manifest is not closed over record dependencies")
            L58._same_exact(
                dependency, records[dependency_id],
                "current admission manifest dependency endpoint")
            push!(rows, Dict{String,Any}(
                "schema" => "scientific-record-dependency-edge@v1",
                "role" => "support_dependency",
                "dependency_record" => L58._identity_ref(dependency),
                "dependent_record" => L58._identity_ref(record),
            ))
        end
    end
    rows = L58._canonical_sort(rows)
    length(rows) == length(Set(
        String(IR.canonical_stream_bytes(row)) for row in rows)) ||
        _reject("current admission manifest repeats a dependency edge")
    rows
end

function _validate_current_manifest_acyclic(records, edges)
    dependencies = Dict(
        String(record_id) => Set{String}() for record_id in keys(records))
    for edge in edges
        dependency = String(edge["dependency_record"]["id"])
        dependent = String(edge["dependent_record"]["id"])
        haskey(dependencies, dependency) && haskey(dependencies, dependent) ||
            _reject("current admission dependency edge escapes the record set")
        push!(dependencies[dependent], dependency)
    end
    state = Dict{String,Symbol}()
    function visit(record_id)
        get(state, record_id, :new) == :visiting &&
            _reject("current admission record graph contains a cycle")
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

function _validate_current_admission_manifest(document)
    identity = L58._typed_identity(
        document, L58.ADMISSION_MANIFEST_SCHEMA, "manifest_id",
        L58._MANIFEST_DOMAIN, "RM", L58._MANIFEST_BODY_SCHEMA,
        "current admission manifest")
    body = _require_keys(identity["payload"], (
        "schema", "activation", "runtime_contract", "lineage_status",
        "extends", "admission_receipts", "record_count",
        "record_kind_counts", "dependency_edge_index",
        "receipt_accounting_sha256", "dependency_accounting_sha256",
        "released_admission_established", "product_authority"),
        "current admission manifest body")
    body["activation"] == "release-candidate" &&
        body["lineage_status"] ==
            "single-revision-candidate-state-lineage-deferred" &&
        body["extends"] == Any[] &&
        body["released_admission_established"] === false &&
        body["product_authority"] === false ||
        _reject("current admission manifest crossed its fixed boundary")

    references = body["admission_receipts"]
    references isa AbstractVector &&
        references == L58._canonical_sort(references) &&
        length(references) == length(Set(
            String(IR.canonical_stream_bytes(row)) for row in references)) ||
        _reject("current admission manifest receipt index is not canonical")
    receipts = Dict{String,Any}()
    records = Dict{String,Any}()
    kinds = Dict{String,Int}()
    runtime = nothing
    for reference in references
        receipt_identity = L58._identity_reference(
            reference, "current manifest receipt")
        receipt = _validate_current_admission_receipt(
            L58._receipt_document(receipt_identity))
        receipt_id = String(receipt_identity["id"])
        record_identity = receipt["record_identity"]
        record_id = String(record_identity["id"])
        haskey(receipts, receipt_id) &&
            _reject("current admission manifest repeats a receipt")
        haskey(records, record_id) &&
            _reject("current admission manifest gives one record multiple receipts")
        receipts[receipt_id] = receipt
        records[record_id] = record_identity
        kind = String(receipt["kind"])
        kinds[kind] = get(kinds, kind, 0) + 1
        candidate_runtime = receipt["record"]["runtime"]
        runtime === nothing ? (runtime = candidate_runtime) :
            L58._same_exact(
                runtime, candidate_runtime,
                "current admission manifest record runtimes")
    end
    runtime === nothing && _reject("current admission manifest has no receipt")
    manifest_runtime = L58._identity_reference(
        body["runtime_contract"], "current admission manifest runtime")
    _validate_current_atlas_runtime(manifest_runtime)
    L58._same_exact(
        manifest_runtime, runtime, "current admission manifest fixed runtime")

    edges = _current_manifest_dependency_edges(records)
    _validate_current_manifest_acyclic(records, edges)
    counts = [Dict{String,Any}(
        "record_kind" => kind, "count" => kinds[kind])
        for kind in sort(collect(keys(kinds)))]
    body["record_count"] == length(records) &&
        body["record_kind_counts"] == counts &&
        body["dependency_edge_index"] == edges &&
        body["receipt_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(references)) &&
        body["dependency_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(edges)) ||
        _reject("current admission manifest exact accounting changed")
    Dict{String,Any}(
        "identity" => identity, "runtime" => runtime,
        "receipts" => receipts, "records" => records, "edges" => edges,
    )
end

function _current_subject_occurrences(document, artifact_id)
    projection = _validate_current_subject_record(document)
    IR.DependencyOccurrence[
        L58._occurrence(
            artifact_id, "logical_n", "logical-n",
            L58._logical_reference(projection["logical_n"])),
        L58._occurrence(
            artifact_id, "based_ring_subject", "based-ring-subject",
            L58._based_ring_reference(projection["based_ring"])),
    ]
end

function _current_relation_occurrences(document, artifact_id)
    projection = _validate_current_relation_record(document)
    subject_document = L58._subject_document(projection["subject"]["identity"])
    IR.DependencyOccurrence[
        L58._occurrence(
            artifact_id, "n_subject_support", "n-subject-support",
            L58._subject_reference(subject_document)),
        L58._occurrence(
            artifact_id, "logical_n", "logical-n",
            L58._logical_reference(projection["logical_n"])),
        L58._occurrence(
            artifact_id, "based_ring_subject", "based-ring-subject",
            L58._based_ring_reference(projection["based_ring"])),
        L58._occurrence(
            artifact_id, "equivalence_context", "equivalence-context",
            L58._context_reference(projection["equivalence_context"])),
    ]
end

function _current_context_occurrences(identity, artifact_id)
    _validate_current_equivalence_context(identity)
    logical_n = identity["payload"]["logical_presentation"]
    IR.DependencyOccurrence[
        L58._occurrence(
            artifact_id, "logical_n", "logical-n",
            L58._logical_reference(logical_n)),
    ]
end

function _current_receipt_occurrences(document, artifact_id)
    projection = _validate_current_admission_receipt(document)
    record = projection["record_identity"]
    target = L58._record_kind(record) ==
        "scientific_subject_resolution_record" ?
        L58._subject_reference(L58._subject_document(record)) :
        L58._relation_reference(L58._relation_document(record))
    IR.DependencyOccurrence[
        L58._occurrence(
            artifact_id, "admitted_record", "admitted-record", target),
    ]
end

function _current_manifest_occurrences(document, artifact_id)
    projection = _validate_current_admission_manifest(document)
    IR.DependencyOccurrence[
        L58._occurrence(
            artifact_id, "admission_receipt",
            "admission-receipt-" * lpad(string(index - 1), 8, '0'),
            L58._admission_receipt_reference(L58._receipt_document(
                projection["receipts"][receipt_id]["identity"])))
        for (index, receipt_id) in enumerate(sort(collect(keys(
            projection["receipts"]))))
    ]
end

function _validate_current_route_reference_index(rows, allowed_schemas, label)
    rows isa AbstractVector || _reject(label * " is not an array")
    ids = String[]
    index = Dict{String,Any}()
    for row in rows
        reference = try
            IR.validate_artifact_reference(row)
        catch error
            _reject(label * " row is not an exact artifact reference: " *
                    sprint(showerror, error))
        end
        String(reference["artifact_schema"]) in allowed_schemas ||
            _reject(label * " row has an unregistered current artifact profile")
        artifact_id = String(reference["artifact_id"])
        haskey(index, artifact_id) && _reject(label * " repeats an artifact")
        index[artifact_id] = reference
        push!(ids, artifact_id)
    end
    ids == sort(ids) || _reject(label * " is not canonically ordered")
    index
end

function _validate_current_route(document)
    body = L80._document_identity(document, L80.ROUTE_SCHEMA)["payload"]
    fields = (
        "schema", "activation", "authority", "route", "category_level",
        "source_closure_manifest", "source_profile_registry", "source_roots",
        "source_artifact_index", "additional_artifact_index",
        "role_requirements", "role_bindings", "role_count",
        "source_artifact_count", "additional_artifact_count",
        "source_artifact_accounting_sha256",
        "additional_artifact_accounting_sha256",
        "role_requirement_accounting_sha256",
        "role_binding_accounting_sha256", "candidate_closure_exactly_bound",
        "route_role_inventory_complete", "claim_scope_limited_to_one_membership",
        "released_roots_established", "fresh_release_assurance_established",
        L80._FALSE_AUTHORITY_FIELDS...,
    )
    body = _require_keys(body, fields, "current release route body")
    level = get(body, "category_level", nothing)
    body["schema"] == L80.ROUTE_BODY_SCHEMA &&
        body["activation"] == "release-candidate" &&
        body["authority"] ==
            "exact_scalar_a1_route_role_accounting_no_release" &&
        body["route"] in L80._SUPPORTED_ROUTES && level in ("F", "R") &&
        body["candidate_closure_exactly_bound"] === true &&
        body["route_role_inventory_complete"] === true &&
        body["claim_scope_limited_to_one_membership"] === true &&
        body["released_roots_established"] === false &&
        body["fresh_release_assurance_established"] === false ||
        _reject("current release route crossed its candidate boundary")
    L80._require_false_fields(
        body, L80._FALSE_AUTHORITY_FIELDS, "current release route")
    L80._require_reference(
        body["source_closure_manifest"], L80.CLOSURE_MANIFEST_SCHEMA,
        "current release route source closure")
    L80._require_reference(
        body["source_profile_registry"], L80.PROFILE_REGISTRY_SCHEMA,
        "current release route source registry")
    source_index = _validate_current_route_reference_index(
        body["source_artifact_index"], union(
            _CURRENT_LAYER73_SCHEMAS,
            Set((L80.PROFILE_REGISTRY_SCHEMA,))),
        "current release route source inventory")
    additional_index = _validate_current_route_reference_index(
        body["additional_artifact_index"], _CURRENT_LAYER83_SCHEMAS,
        "current release route additional inventory")
    isempty(intersect(Set(keys(source_index)), Set(keys(additional_index)))) ||
        _reject("current release route source and additional inventories overlap")
    body["source_profile_registry"]["artifact_id"] in keys(source_index) ||
        _reject("current release route source registry is outside its source closure")
    roots = body["source_roots"]
    roots isa AbstractVector && length(roots) == length(unique(roots)) &&
        roots == sort(String.(roots)) &&
        all(root -> root in keys(source_index), roots) ||
        _reject("current release route source roots are not an exact source subset")

    requirements = L80._role_requirements(level)
    body["role_requirements"] == requirements ||
        _reject("current release route role requirements changed")
    bindings = body["role_bindings"]
    bindings isa AbstractVector ||
        _reject("current release route bindings are not an array")
    expected_roles = String[row["role"] for row in requirements]
    actual_roles = String[]
    inventory = merge(copy(source_index), additional_index)
    requirement_index = Dict(String(row["role"]) => row for row in requirements)
    for row in bindings
        item = _require_keys(
            row, ("schema", "role", "occurrence", "artifact"),
            "current release route role binding")
        role = String(item["role"])
        item["schema"] == L80.ROLE_BINDING_SCHEMA &&
            item["occurrence"] == replace(role, "_" => "-") &&
            haskey(requirement_index, role) ||
            _reject("current release route role binding changed")
        reference = L80._require_reference(
            item["artifact"], requirement_index[role]["artifact_schemas"],
            "current release route role " * role)
        get(inventory, String(reference["artifact_id"]), nothing) == reference ||
            _reject("current release route role is outside its exact inventory")
        push!(actual_roles, role)
    end
    actual_roles == expected_roles &&
        length(actual_roles) == length(unique(actual_roles)) ||
        _reject("current release route roles are missing, repeated, or unordered")
    body["role_count"] == length(bindings) &&
        body["source_artifact_count"] == length(source_index) &&
        body["additional_artifact_count"] == length(additional_index) &&
        body["source_artifact_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(body["source_artifact_index"])) &&
        body["additional_artifact_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(body["additional_artifact_index"])) &&
        body["role_requirement_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(requirements)) &&
        body["role_binding_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(bindings)) ||
        _reject("current release route exact accounting changed")
    body
end

function _current_route_role(body, role)
    matches = Any[row["artifact"] for row in body["role_bindings"]
                  if row["role"] == role]
    length(matches) == 1 ||
        _reject("current release route role does not resolve once")
    only(matches)
end

function _current_route_occurrences(document, artifact_id)
    body = _validate_current_route(document)
    rows = IR.DependencyOccurrence[
        L80._occurrence(
            artifact_id, "source_closure_manifest",
            "source-closure-manifest", body["source_closure_manifest"]),
        L80._occurrence(
            artifact_id, "source_profile_registry",
            "source-profile-registry", body["source_profile_registry"]),
    ]
    for (index, reference) in enumerate(body["source_artifact_index"])
        push!(rows, L80._occurrence(
            artifact_id, "source_closure_artifact",
            "source-artifact-" * lpad(string(index - 1), 8, '0'), reference))
    end
    for (index, reference) in enumerate(body["additional_artifact_index"])
        push!(rows, L80._occurrence(
            artifact_id, "additional_release_artifact",
            "additional-artifact-" * lpad(string(index - 1), 8, '0'),
            reference))
    end
    for (index, binding) in enumerate(body["role_bindings"])
        push!(rows, L80._occurrence(
            artifact_id, "route_role_artifact",
            "role-" * lpad(string(index - 1), 8, '0') * "-" *
                String(binding["role"]), binding["artifact"]))
    end
    rows
end

function _validate_current_control_profile_projection(spec, terminal_registry)
    length(spec.profile_schemas) == spec.profile_count ||
        _reject("current " * spec.stage * " profile universe changed cardinality")
    projected = _copy_exact(terminal_registry)
    projected["body"]["profiles"] = Any[
        row for row in projected["body"]["profiles"]
        if String(row["artifact_schema"]) in spec.profile_schemas]
    projected["registry_id"] = spec.registry_id
    length(projected["body"]["profiles"]) == spec.profile_count &&
        Set(String(row["artifact_schema"])
            for row in projected["body"]["profiles"]) == spec.profile_schemas ||
        _reject("current " * spec.stage * " profile projection is incomplete")
    try
        IR.validate_profile_registry(projected)
    catch error
        _reject("current " * spec.stage *
                " profile projection has the wrong exact identity: " *
                sprint(showerror, error))
    end
    projected["registry_id"] == spec.registry_id ||
        _reject("current " * spec.stage * " profile projection ID changed")
    projected
end

function _validate_current_control_logical_name(value, label)
    name = _require_string(value, label)
    startswith(name, "/") && _reject(label * " is absolute")
    occursin('\\', name) && _reject(label * " is not portable")
    parts = split(name, '/')
    all(part -> !isempty(part) && part != "." && part != "..", parts) ||
        _reject(label * " is not normalized")
    name
end

function _validate_current_control_binding(identity, spec)
    try
        CI.validate_identity(
            identity; expected_domain=_CURRENT_DESCRIPTOR_DOMAIN,
            expected_namespace="VC")
    catch error
        _reject("current " * spec.stage * " component binding is invalid: " *
                sprint(showerror, error))
    end
    identity["id"] == spec.binding_id ||
        _reject("current " * spec.stage * " component binding ID changed")
    payload = _require_keys(identity["payload"], (
        "schema", "current_registry", "source_registry", "role", "scope",
        "implementation_id", "component", "callbacks_activated",
        "released_authority", "product_authority"),
        "current " * spec.stage * " component binding")
    payload["schema"] == _CURRENT_DESCRIPTOR_BODY_SCHEMA &&
        payload["role"] == _CURRENT_PROFILE_COMPONENT_ROLE &&
        payload["scope"] == spec.scope &&
        payload["implementation_id"] == spec.implementation_id &&
        payload["current_registry"] == _CURRENT_COMPONENT_REGISTRY_REFERENCE &&
        payload["callbacks_activated"] === false &&
        payload["released_authority"] === false &&
        payload["product_authority"] === false ||
        _reject("current " * spec.stage *
                " component binding changed scope, registry, or authority")
    component = _validate_component_descriptor(
        payload["component"]; scoped=true)
    paths = String[String.(component["dependency_paths"])...]
    component["role"] == _CURRENT_PROFILE_COMPONENT_ROLE &&
        component["supported_scopes"] == Any[spec.scope] &&
        component["unsupported_scope_semantics"] == "fail_closed" &&
        component["entrypoint"] == Dict{String,Any}(
            "module" => _CURRENT_PROFILE_COMPONENT_MODULE,
            "callable" => spec.callable) &&
        length(paths) == _CURRENT_PROFILE_DEPENDENCY_COUNT &&
        paths == sort(unique(paths)) &&
        component["dependency_sha256"] ==
            _CURRENT_PROFILE_DEPENDENCY_SHA256 ||
        _reject("current " * spec.stage *
                " profile compiler or dependency proposition changed")
    implementation_id = _sha256(IR.canonical_stream_bytes(Dict{String,Any}(
        "source_registry" => payload["source_registry"],
        "component" => component)))
    implementation_id == spec.implementation_id ||
        _reject("current " * spec.stage * " implementation identity changed")
    expected = CI.mint_identity(
        _CURRENT_DESCRIPTOR_DOMAIN, "VC", _copy_exact(payload))
    identity == expected ||
        _reject("current " * spec.stage *
                " component binding is not its exact canonical identity")
    component
end

function _validate_current_control_source_rows(rows, spec)
    rows isa AbstractVector ||
        _reject("current " * spec.stage * " source list is not an array")
    names = String[]
    result = Dict{String,Any}()
    for row in rows
        item = _require_keys(
            row, ("logical_name", "artifact"),
            "current " * spec.stage * " source row")
        name = _validate_current_control_logical_name(
            item["logical_name"], "current " * spec.stage * " source name")
        haskey(result, name) &&
            _reject("current " * spec.stage * " repeats a source name")
        reference = try
            IR.validate_artifact_reference(item["artifact"])
        catch error
            _reject("current " * spec.stage * " source reference is invalid: " *
                    sprint(showerror, error))
        end
        source_schema, media_type = _current_source_profile(name)
        reference["artifact_schema"] == source_schema &&
            reference["media_type"] == media_type &&
            reference["artifact_id"] == _current_cr1_component_id(
                name, reference["sha256"]) ||
            _reject("current " * spec.stage *
                    " source profile or content address changed")
        push!(names, name)
        result[name] = reference
    end
    names == sort(unique(names)) ||
        _reject("current " * spec.stage * " source list is not canonical")
    if spec.local_paths !== nothing
        names == String[spec.local_paths...] ||
            _reject("current " * spec.stage * " stage-local source set changed")
    end
    result
end

function _validate_current_control_runtime(document, terminal_registry)
    schema = String(get(document, "schema", ""))
    spec = get(_CURRENT_CONTROL_RUNTIME_SPECS, schema, nothing)
    spec === nothing && _reject("unknown current control Runtime schema")
    body = L49._content_addressed_body(
        document, schema, "runtime_id", spec.prefix, spec.tag, spec.fields)
    document["runtime_id"] == spec.runtime_id &&
        body["activation"] == "release-candidate" &&
        body["authority"] == spec.authority &&
        body["profile_registry"] == Dict{String,Any}(
            "schema" => IR.PROFILE_REGISTRY_SCHEMA,
            "registry_id" => spec.registry_id) &&
        body["exact_source_bytes_required"] === true &&
        body["caller_selected_callbacks"] === false &&
        body["effective_component_registry"] ==
            _CURRENT_COMPONENT_SOURCE_REFERENCE ||
        _reject("current " * spec.stage *
                " Runtime identity, registry, source root, or boundary changed")
    false_fields = schema == L37.RUNTIME_SCHEMA ?
        L37._NO_AUTHORITY_FIELDS : _CURRENT_CONTROL_FALSE_AUTHORITY_FIELDS
    _require_false_fields(body, false_fields, "current " * spec.stage * " Runtime")
    base = try
        IR.validate_artifact_reference(body[spec.base_field])
    catch error
        _reject("current " * spec.stage * " predecessor is invalid: " *
                sprint(showerror, error))
    end
    base["artifact_schema"] == spec.base_schema &&
        base["media_type"] == "application/json" &&
        base["artifact_id"] == spec.base_id ||
        _reject("current " * spec.stage * " selected another predecessor")
    _validate_current_control_profile_projection(spec, terminal_registry)
    _validate_current_control_binding(body["profile_component_binding"], spec)
    sources = _validate_current_control_source_rows(body["components"], spec)

    if schema == L37.RUNTIME_SCHEMA
        body["compatibility_scopes"] == L37.COMPATIBILITY_SCOPES &&
            body["matrix_or_additional_family_completion_claimed"] === false &&
            body["base_atlas_runtime_contract"] ==
                _CURRENT_ATLAS_SOURCE_REFERENCE ||
            _reject("current successor Runtime crossed its exact scope boundary")
        bindings = body["receipt_backed_c7_component_bindings"]
        bindings isa AbstractVector && length(bindings) == 2 &&
            [row["level"] for row in bindings] == ["F", "R"] ||
            _reject("current successor Runtime C7 bindings changed")
        for row in bindings
            _require_keys(row, ("level", "component"),
                          "current successor C7 binding")
            try
                CI.validate_identity(
                    row["component"];
                    expected_domain=_CURRENT_COMPONENT_DOMAIN,
                    expected_namespace="VC")
            catch error
                _reject("current successor C7 callback binding is invalid: " *
                        sprint(showerror, error))
            end
        end
    else
        body["category_algebra_recomputed"] === false ||
            _reject("current " * spec.stage * " Runtime claimed category algebra")
    end
    if schema == L49.C6_RUNTIME_SCHEMA
        body["execution_runtime_schema"] == L49.EXACT_RUNTIME_V2_SCHEMA ||
            _reject("current C6 execution Runtime schema changed")
    elseif schema == L66.RUNTIME_SCHEMA
        body["independent_c7_implementation_bound"] === false ||
            _reject("current membership Runtime preclaimed independent C7")
    elseif schema == L70.RUNTIME_SCHEMA
        body["execution_runtime_schema"] == "exact-runtime-attestation@v3" &&
            body["primary_c7_orbit_implementation_selected"] === false &&
            body["independent_c7_implementation_selected"] === true ||
            _reject("current independent-C7 implementation selection changed")
    end
    expected_source_count = spec.occurrence_count -
        (schema == L37.RUNTIME_SCHEMA ? 3 : 2)
    length(sources) == expected_source_count ||
        _reject("current " * spec.stage * " source occurrence count changed")
    body
end

_validate_current_c6_runtime(document, terminal_registry) =
    (_validate_current_control_runtime(document, terminal_registry); document)
_validate_current_c6_assurance_runtime(document, terminal_registry) =
    (_validate_current_control_runtime(document, terminal_registry); document)

function _current_control_runtime_occurrences(
        document, artifact_id, terminal_registry)
    body = _validate_current_control_runtime(document, terminal_registry)
    schema = String(document["schema"])
    spec = _CURRENT_CONTROL_RUNTIME_SPECS[schema]
    rows = Any[
        (spec.base_role, spec.base_occurrence, body[spec.base_field]),
    ]
    if schema == L37.RUNTIME_SCHEMA
        push!(rows, (
            "base_atlas_runtime", "base-atlas-runtime",
            body["base_atlas_runtime_contract"]))
    end
    push!(rows, (
        "effective_component_registry", "effective-component-registry",
        body["effective_component_registry"]))
    append!(rows, Any[
        (spec.component_role,
         spec.component_occurrence_prefix * lpad(string(index - 1), 8, '0'),
         row["artifact"])
        for (index, row) in enumerate(body["components"])])
    occurrences = IR.DependencyOccurrence[
        L49._occurrence(artifact_id, role, occurrence, reference)
        for (role, occurrence, reference) in rows]
    length(occurrences) == spec.occurrence_count ||
        _reject("current " * spec.stage * " typed occurrence count changed")
    occurrences
end

function _current_c6_runtime_occurrences(
        document, artifact_id, terminal_registry; assurance::Bool)
    expected_schema = assurance ?
        L49.ASSURANCE_RUNTIME_SCHEMA : L49.C6_RUNTIME_SCHEMA
    document["schema"] == expected_schema ||
        _reject("current C6 occurrence helper received another Runtime")
    _current_control_runtime_occurrences(
        document, artifact_id, terminal_registry)
end

function _collect_current_atlas_runtimes!(result, value)
    if value isa AbstractDict
        if get(value, "schema", nothing) == "canonical-identity@v1" &&
                get(value, "id", nothing) == _CURRENT_ATLAS_RUNTIME_ID
            _validate_current_atlas_runtime(value)
            push!(result, value)
            return result
        end
        for child in values(value)
            _collect_current_atlas_runtimes!(result, child)
        end
    elseif value isa AbstractVector
        for child in value
            _collect_current_atlas_runtimes!(result, child)
        end
    end
    result
end

function _validate_current_layer58_embedded_bindings(
        document, references, bytes_by_id)
    runtimes = Any[]
    _collect_current_atlas_runtimes!(runtimes, document)
    runtime_contracts = Any[
        runtime["payload"]["contract"] for runtime in runtimes]
    if !isempty(runtime_contracts)
        first_contract = first(runtime_contracts)
        all(contract -> contract == first_contract, runtime_contracts) ||
            _reject("one current Layer58 artifact mixed Atlas Runtime contracts")
    end
    runtime_references = Dict{String,Any}()
    if !isempty(runtime_contracts)
        IR._visit_compact_references(first(runtime_contracts)) do reference, _path
            runtime_references[String(IR.canonical_stream_bytes(reference))] = reference
        end
        runtime_references[String(IR.canonical_stream_bytes(
            _CURRENT_RUNTIME_ARTIFACT_REFERENCE))] =
                _CURRENT_RUNTIME_ARTIFACT_REFERENCE
    end

    IR._visit_compact_references(document) do reference, _path
        artifact_id = String(reference["artifact_id"])
        assigned = get(references, artifact_id, nothing)
        if assigned !== nothing
            reference == assigned ||
                _reject("current embedded reference differs from its exact assignment")
            return
        end
        haskey(runtime_references,
               String(IR.canonical_stream_bytes(reference))) ||
            _reject("current embedded reference has no exact assignment")
        !isempty(runtime_contracts) ||
            _reject("current Runtime source binding has no enclosing Runtime identity")
        candidates = String[
            candidate_id for (candidate_id, candidate) in references
            if candidate["media_type"] == reference["media_type"] &&
               candidate["sha256"] == reference["sha256"] &&
               candidate["byte_count"] == reference["byte_count"]]
        !isempty(candidates) ||
            _reject("current Runtime dependency bytes are absent from the archive")
        if reference == _CURRENT_RUNTIME_ARTIFACT_REFERENCE
            for candidate_id in candidates
                raw = bytes_by_id[candidate_id]
                parsed = _parse_json_line(raw, "current Atlas Runtime source")
                parsed == first(runtime_contracts) ||
                    _reject("current Runtime identity differs from its archived source bytes")
            end
        end
    end
    nothing
end

"""Resolve current embedded references without reclassifying inline C6 bytes.

The Layer49 C6 wrapper stores its generic independent receipt inline and binds
those exact canonical bytes with `embedded_receipt_reference`; the receipt is
deliberately not a second physical closure artifact.  Preserve that frozen
contract only for the exact wrapper profile: validate the complete wrapper
first (including the inline receipt content address), remove only that one
logical reference from a projection, and physically resolve every remaining
reference through the unchanged generic validator.
"""
function _validate_current_embedded_reference_bindings(document, references)
    if get(document, "schema", nothing) != L49.WRAPPER_SCHEMA
        IR._validate_embedded_reference_bindings(document, references)
        return nothing
    end

    validated = try
        L49._validate_wrapper(document)
    catch error
        _reject("current inline C6 wrapper validation failed: " *
                sprint(showerror, error))
    end
    body = validated["body"]
    body["embedded_receipt_is_separate_closure_artifact"] === false ||
        _reject("current C6 wrapper changed its inline-receipt boundary")
    receipt = body["embedded_receipt"]
    receipt_raw = IR.canonical_stream_bytes(receipt)
    expected_reference = L49._artifact_reference(
        receipt["receipt_id"], IR.VERIFICATION_RECEIPT_SCHEMA, receipt_raw)
    body["embedded_receipt_reference"] == expected_reference ||
        _reject(
            "current C6 wrapper inline receipt bytes differ from their reference")

    projected = deepcopy(validated)
    removed_reference = pop!(
        projected["body"], "embedded_receipt_reference")
    removed_reference == expected_reference ||
        _reject("current C6 wrapper removed another embedded reference")
    try
        IR._validate_embedded_reference_bindings(projected, references)
    catch error
        _reject("current C6 wrapper physical reference binding failed: " *
                sprint(showerror, error))
    end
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

function _current_scoped_implementation(component_registry, role, scope, label)
    scope_rows = Any[
        row for row in component_registry["scope_index"]
        if row["role"] == role && row["scope"] == scope]
    length(scope_rows) == 1 ||
        _reject(label * " does not resolve exactly one current role/scope")
    implementation_id = String(only(scope_rows)["implementation_id"])
    implementations = Any[
        row for row in component_registry["scoped_component_implementations"]
        if row["implementation_id"] == implementation_id]
    length(implementations) == 1 ||
        _reject(label * " does not resolve exactly one current implementation")
    only(implementations)
end

function _validate_current_control_binding_against_registry(
        binding, component_registry, spec)
    component = _validate_current_control_binding(binding, spec)
    implementation = _current_scoped_implementation(
        component_registry, _CURRENT_PROFILE_COMPONENT_ROLE, spec.scope,
        "current " * spec.stage * " profile compiler")
    payload = binding["payload"]
    implementation["implementation_id"] == spec.implementation_id &&
        payload["source_registry"] == implementation["source_registry"] &&
        component == implementation["component"] ||
        _reject("current " * spec.stage *
                " binding differs from the typed component registry")
    expected_payload = Dict{String,Any}(
        "schema" => _CURRENT_DESCRIPTOR_BODY_SCHEMA,
        "current_registry" => _copy_exact(_CURRENT_COMPONENT_REGISTRY_REFERENCE),
        "source_registry" => _copy_exact(implementation["source_registry"]),
        "role" => _CURRENT_PROFILE_COMPONENT_ROLE,
        "scope" => spec.scope,
        "implementation_id" => spec.implementation_id,
        "component" => _copy_exact(implementation["component"]),
        "callbacks_activated" => false,
        "released_authority" => false,
        "product_authority" => false,
    )
    expected = CI.mint_identity(
        _CURRENT_DESCRIPTOR_DOMAIN, "VC", expected_payload)
    binding == expected && binding["id"] == spec.binding_id ||
        _reject("current " * spec.stage *
                " binding is not the exact typed-registry projection")
    implementation["component"]
end

function _validate_current_successor_callback(
        identity, component_registry, role, scope, expected_id, label)
    implementation = _current_scoped_implementation(
        component_registry, role, scope, label)
    descriptor_payload = Dict{String,Any}(
        "schema" => _CURRENT_DESCRIPTOR_BODY_SCHEMA,
        "current_registry" => _copy_exact(_CURRENT_COMPONENT_REGISTRY_REFERENCE),
        "source_registry" => _copy_exact(implementation["source_registry"]),
        "role" => String(role), "scope" => String(scope),
        "implementation_id" => implementation["implementation_id"],
        "component" => _copy_exact(implementation["component"]),
        "callbacks_activated" => false,
        "released_authority" => false, "product_authority" => false,
    )
    descriptor = CI.mint_identity(
        _CURRENT_DESCRIPTOR_DOMAIN, "VC", descriptor_payload)
    callback_payload = Dict{String,Any}(
        "schema" => _CURRENT_COMPONENT_BODY_SCHEMA,
        "descriptor_binding" => descriptor,
        "role" => String(role), "scope" => String(scope),
        "implementation_id" => implementation["implementation_id"],
        "component" => _copy_exact(implementation["component"]),
        "callbacks_activated" => true,
        "released_authority" => false, "product_authority" => false,
    )
    expected = CI.mint_identity(
        _CURRENT_COMPONENT_DOMAIN, "VC", callback_payload)
    identity == expected && identity["id"] == expected_id ||
        _reject(label * " differs from its typed current implementation")
    identity
end

function _resolved_current_source_rows(
        rows, references, bytes_by_id, label)
    result = Dict{String,Any}()
    for row in rows
        item = _require_keys(row, ("logical_name", "artifact"), label * " row")
        name = _validate_current_control_logical_name(
            item["logical_name"], label * " logical name")
        haskey(result, name) && _reject(label * " repeats a logical path")
        reference = IR.validate_artifact_reference(item["artifact"])
        raw = try
            L49._resolved_raw(
                references, bytes_by_id, reference, label * " " * name)
        catch error
            _reject(label * " source resolution failed: " *
                    sprint(showerror, error))
        end
        schema, media_type = _current_source_profile(name)
        expected = L49._artifact_reference(
            _current_cr1_component_id(name, _sha256(raw)), schema, raw;
            media_type=media_type)
        reference == expected ||
            _reject(label * " source bytes differ at " * name)
        result[name] = (reference=reference, raw=raw)
    end
    result
end

function _merge_current_source!(target, name, source, label)
    prior = get(target, name, nothing)
    if prior !== nothing
        prior.reference == source.reference && prior.raw == source.raw ||
            _reject(label * " collided at logical path " * name)
    else
        target[name] = source
    end
    target
end

function _validate_current_control_dependency_closure(component, sources, label)
    paths = String[String.(component["dependency_paths"])...]
    length(paths) == _CURRENT_PROFILE_DEPENDENCY_COUNT &&
        paths == sort(unique(paths)) ||
        _reject(label * " dependency path inventory changed")
    missing = String[path for path in paths if !haskey(sources, path)]
    isempty(missing) ||
        _reject(label * " lacks transitive source " * first(missing))
    rows = Any[
        Dict{String,Any}(
            "path" => path, "sha256" => sources[path].reference["sha256"])
        for path in paths]
    digest = _sha256(IR.canonical_stream_bytes(rows))
    digest == component["dependency_sha256"] ==
            _CURRENT_PROFILE_DEPENDENCY_SHA256 ||
        _reject(label * " dependency digest differs from exact source bytes")
    paths
end

function _validate_current_control_runtime_stack(
        references, bytes_by_id, documents, terminal_registry)
    component_registry = get(documents, _COMPONENT_ARTIFACT_ID, nothing)
    component_registry isa AbstractDict ||
        _reject("current control stack lacks the typed component registry")
    component_raw = L49._resolved_raw(
        references, bytes_by_id, _CURRENT_COMPONENT_REGISTRY_REFERENCE,
        "current control typed component registry")
    _validate_component_registry(
        component_registry, component_raw, _COMPONENT_ARTIFACT_ID)

    cr1 = get(documents, _CURRENT_CR1_RUNTIME_ID, nothing)
    cr1 isa AbstractDict ||
        _reject("current control stack lacks its current CR-1 predecessor")
    cr1_raw = get(bytes_by_id, _CURRENT_CR1_RUNTIME_ID, nothing)
    cr1_raw === nothing &&
        _reject("current control stack lacks current CR-1 exact bytes")
    _validate_current_cr1_runtime(cr1, cr1_raw, _CURRENT_CR1_RUNTIME_ID)

    runtimes = Dict{String,Any}()
    runtime_raw = Dict{String,Vector{UInt8}}()
    components = Dict{String,Any}()
    for schema in _CURRENT_CONTROL_RUNTIME_ORDER
        spec = _CURRENT_CONTROL_RUNTIME_SPECS[schema]
        matches = Any[
            document for document in values(documents)
            if document isa AbstractDict &&
               get(document, "schema", nothing) == schema]
        length(matches) == 1 ||
            _reject("current control stack requires exactly one " * spec.stage *
                    " Runtime")
        runtime = only(matches)
        runtime["runtime_id"] == spec.runtime_id &&
            get(documents, spec.runtime_id, nothing) == runtime ||
            _reject("current " * spec.stage * " Runtime address changed")
        raw = get(bytes_by_id, spec.runtime_id, nothing)
        raw === nothing &&
            _reject("current " * spec.stage * " Runtime bytes are absent")
        IR.canonical_stream_bytes(runtime) == raw ||
            _reject("current " * spec.stage * " Runtime is not canonical JSON")
        expected_reference = L49._artifact_reference(
            spec.runtime_id, schema, raw)
        get(references, spec.runtime_id, nothing) == expected_reference ||
            _reject("current " * spec.stage *
                    " Runtime differs from its closure reference")
        _validate_current_control_runtime(runtime, terminal_registry)
        occurrences = _current_control_runtime_occurrences(
            runtime, spec.runtime_id, terminal_registry)
        length(occurrences) == spec.occurrence_count ||
            _reject("current " * spec.stage * " occurrence count changed")
        components[schema] =
            _validate_current_control_binding_against_registry(
                runtime["body"]["profile_component_binding"],
                component_registry, spec)
        runtimes[schema] = runtime
        runtime_raw[schema] = raw
    end

    predecessor = cr1
    predecessor_raw = cr1_raw
    predecessor_schema = IR.RUNTIME_CONTRACT_SCHEMA
    for schema in _CURRENT_CONTROL_RUNTIME_ORDER
        spec = _CURRENT_CONTROL_RUNTIME_SPECS[schema]
        expected = L49._artifact_reference(
            predecessor["runtime_id"], predecessor_schema, predecessor_raw)
        runtimes[schema]["body"][spec.base_field] == expected ||
            _reject("current " * spec.stage *
                    " Runtime does not name its exact predecessor bytes")
        predecessor = runtimes[schema]
        predecessor_raw = runtime_raw[schema]
        predecessor_schema = schema
    end

    successor = runtimes[L37.RUNTIME_SCHEMA]
    successor["body"]["base_atlas_runtime_contract"] ==
            cr1["body"]["base_runtime_contract"] ==
            _CURRENT_ATLAS_SOURCE_REFERENCE ||
        _reject("current successor and CR-1 Runtimes select different Atlas bases")
    atlas_raw = L49._resolved_raw(
        references, bytes_by_id, _CURRENT_ATLAS_SOURCE_REFERENCE,
        "current Atlas Runtime source")
    _sha256(atlas_raw) == _CURRENT_ATLAS_SOURCE_REFERENCE["sha256"] ||
        _reject("current Atlas Runtime source bytes changed")

    typed_component_raw = L49._resolved_raw(
        references, bytes_by_id, _CURRENT_COMPONENT_REGISTRY_REFERENCE,
        "typed current component registry")
    for schema in _CURRENT_CONTROL_RUNTIME_ORDER
        spec = _CURRENT_CONTROL_RUNTIME_SPECS[schema]
        effective = runtimes[schema]["body"]["effective_component_registry"]
        effective == cr1["body"]["effective_component_registry"] ==
                _CURRENT_COMPONENT_SOURCE_REFERENCE ||
            _reject("current " * spec.stage *
                    " Runtime selected another effective component alias")
        effective_raw = L49._resolved_raw(
            references, bytes_by_id, effective,
            "current " * spec.stage * " component alias")
        effective_raw == typed_component_raw ||
            _reject("current " * spec.stage *
                    " typed and source component bytes differ")
    end

    callback_specs = (
        ("F", "subject_and_parent_validator",
         "fusion_category_scalar_from_cr1_receipt_with_based_ring_context",
         "VC2-sha256-5445c84fcbf0231174116d38490f53f1ae555a8d1d35a9dfe71d0f9f1818199b"),
        ("R", "subject_and_parent_validator",
         "braided_fusion_category_scalar_from_cr1_receipt_with_based_ring_context",
         "VC2-sha256-0d257b764f32a5a4ab477e14f3b98454ff804ef95d8d635fb520dd2d7468db90"),
    )
    successor_bindings = successor["body"][
        "receipt_backed_c7_component_bindings"]
    for (row, expected) in zip(successor_bindings, callback_specs)
        level, role, scope, expected_id = expected
        row["level"] == level ||
            _reject("current successor C7 callback level changed")
        _validate_current_successor_callback(
            row["component"], component_registry, role, scope, expected_id,
            "current successor " * level * " callback")
    end

    available = Dict{String,Any}()
    cr1_sources = _resolved_current_source_rows(
        cr1["body"]["components"], references, bytes_by_id,
        "current CR-1 Runtime")
    for (name, source) in cr1_sources
        _merge_current_source!(available, name, source, "current CR-1 Runtime")
    end
    common_dependency_paths = nothing
    for schema in _CURRENT_CONTROL_RUNTIME_ORDER
        spec = _CURRENT_CONTROL_RUNTIME_SPECS[schema]
        local_sources = _resolved_current_source_rows(
            runtimes[schema]["body"]["components"], references, bytes_by_id,
            "current " * spec.stage * " Runtime")
        local_names = sort(collect(keys(local_sources)))
        if schema == L37.RUNTIME_SCHEMA
            dependency_paths = Set(String.(
                components[schema]["dependency_paths"]))
            expected_names = sort(collect(union(
                setdiff(dependency_paths, Set(keys(cr1_sources))),
                Set((_CURRENT_CONTROL_SOURCE_PATH,)))))
            local_names == expected_names ||
                _reject("current successor stage-local source set changed")
        else
            local_names == String[spec.local_paths...] ||
                _reject("current " * spec.stage *
                        " stage-local source set changed after byte resolution")
        end
        for (name, source) in local_sources
            _merge_current_source!(
                available, name, source, "current " * spec.stage * " Runtime")
        end
        paths = _validate_current_control_dependency_closure(
            components[schema], available,
            "current " * spec.stage * " profile compiler")
        if common_dependency_paths === nothing
            common_dependency_paths = paths
        else
            paths == common_dependency_paths ||
                _reject("current control Runtimes do not share one exact " *
                        "179-path component boundary")
        end
    end
    length(common_dependency_paths) == _CURRENT_PROFILE_DEPENDENCY_COUNT ||
        _reject("current control dependency closure changed cardinality")
    nothing
end

function _validate_current_qualification_runtime(document)
    expected = _CURRENT_QUALIFICATION_EXPECTED
    object = L83._require_keys(document, (
        "schema", "canonicalizer", "digest_algorithm", "runtime_id", "body"),
        "current qualification Runtime")
    body = L83._require_keys(
        object["body"], L83._RUNTIME_BODY_FIELDS,
        "current qualification Runtime body")
    object["schema"] == L83.RUNTIME_SCHEMA &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" &&
        object["runtime_id"] == _CURRENT_QUALIFICATION_RUNTIME_ID &&
        object["runtime_id"] == L83._runtime_content_id(body) &&
        body["activation"] == "release-candidate" &&
        body["authority"] == L83._RUNTIME_AUTHORITY &&
        body["contract_version"] == L83._RUNTIME_CONTRACT_VERSION &&
        body["identity_registry_semantic_sha256"] ==
            expected.identity_semantic_sha256 &&
        body["execution_runtime_schema"] == L80.RUNTIME_ATTESTATION_SCHEMA &&
        body["activation_blockers"] == L83._ACTIVATION_BLOCKERS &&
        body["deferred_requirements"] == L83._DEFERRED_REQUIREMENTS &&
        body["open_requirements"] == L83._OPEN_REQUIREMENTS ||
        _reject("current qualification Runtime fixed identity changed")
    L83._require_true_fields(body, (
        "exact_source_bytes_required", "scalar_a1_release_adapter_selected",
        "assurance_qualification_candidate_bridge_selected",
        "pair_exact_membership_assurance_coverage_selected",
        "partition_exact_membership_and_pair_coverage_selected",
        "transitive_runtime_source_closure_selected",
        "assurance_qualification_candidate_bridge_established",
    ), "current qualification Runtime")
    L83._require_false_fields(body, (
        "caller_selected_callbacks", "released_roots_established",
        "fresh_release_assurance_established",
        "released_assurance_qualified_pair_partition_established",
        "identical_presentation_multiple_origin_qualified",
        "current_scope_closure_established",
        "general_matrix_category_identity_established",
        "normalized_state_assembly_runtime_unified",
        L83._RUNTIME_FALSE_AUTHORITY_FIELDS...,
    ), "current qualification Runtime")
    L83._require_reference(
        body["base_category_release_runtime"], "json-document-source@v1",
        "current qualification base Runtime")
    L83._require_reference(
        body["effective_component_registry"], "json-document-source@v1",
        "current qualification effective component")
    L83._require_reference(
        body["qualification_identity_registry"], "json-document-source@v1",
        "current qualification identity registry")
    L83._require_reference(
        body["profile_registry"], L80.PROFILE_REGISTRY_SCHEMA,
        "current qualification profile registry")
    body["profile_registry"]["artifact_id"] ==
            CURRENT_TERMINAL_PROFILE_REGISTRY_ID ||
        _reject("current qualification Runtime selected another registry")
    components = body["components"]
    components isa AbstractVector &&
        length(components) == expected.component_count ||
        _reject("current qualification Runtime source count changed")
    names = String[]
    references = Dict{String,Any}()
    schema_counts = Dict{String,Int}()
    for row in components
        item = L83._require_keys(
            row, ("logical_name", "artifact"),
            "current qualification Runtime source row")
        name = L83._validate_logical_name(item["logical_name"])
        schema, media_type = L83._source_profile(name)
        reference = L83._require_reference(
            item["artifact"], schema, "current qualification Runtime source";
            media_type=media_type)
        haskey(references, name) &&
            _reject("current qualification Runtime repeats a logical source")
        references[name] = reference
        push!(names, name)
        schema_counts[schema] = get(schema_counts, schema, 0) + 1
    end
    names == sort(names) && schema_counts == expected.source_schema_counts ||
        _reject("current qualification Runtime source projection changed")
    for (field, name) in (
            ("base_category_release_runtime", L83._BASE_RUNTIME_PATH),
            ("effective_component_registry", L83._EFFECTIVE_PATH),
            ("qualification_identity_registry", expected.identity_path))
        get(references, name, nothing) == body[field] ||
            _reject("current qualification Runtime root differs from source row")
    end
    alias = get(references, L83._PROFILE_ALIAS, nothing)
    alias !== nothing ||
        _reject("current qualification Runtime lacks its profile alias")
    for field in ("sha256", "byte_count", "media_type")
        alias[field] == body["profile_registry"][field] ||
            _reject("current qualification profile alias changed")
    end
    binding = try
        L83._validate_component_binding(body["profile_component_binding"], expected)
    catch error
        _reject("current qualification component binding changed: " *
                sprint(showerror, error))
    end
    bootstrap_id = String(binding["package_bootstrap_source"]["artifact_id"])
    all(row -> row["artifact"]["artifact_id"] != bootstrap_id, components) ||
        _reject("current qualification bootstrap entered its own components")
    body
end

function _current_qualification_occurrences(document, artifact_id)
    body = _validate_current_qualification_runtime(document)
    rows = IR.DependencyOccurrence[
        L83._occurrence(
            artifact_id, "base_runtime_source", "base-runtime-source",
            body["base_category_release_runtime"]),
        L83._occurrence(
            artifact_id, "effective_component_registry",
            "effective-component-registry",
            body["effective_component_registry"]),
        L83._occurrence(
            artifact_id, "qualification_identity_registry", "identity-registry",
            body["qualification_identity_registry"]),
    ]
    for (index, row) in enumerate(body["components"])
        push!(rows, L83._occurrence(
            artifact_id, "runtime_source_artifact",
            "source-" * lpad(string(index - 1), 8, '0'), row["artifact"]))
    end
    length(rows) == 259 ||
        _reject("current qualification Runtime occurrence count changed")
    rows
end

function _validate_current_qualification_embedded_bindings(
        document, references)
    body = _validate_current_qualification_runtime(document)
    bootstrap = body["profile_component_binding"]["package_bootstrap_source"]
    bootstrap_id = String(bootstrap["artifact_id"])
    haskey(references, bootstrap_id) &&
        _reject("current qualification bootstrap unexpectedly entered archive")
    reference_index = copy(references)
    reference_index[bootstrap_id] = Dict{String,Any}(bootstrap)
    try
        IR._validate_embedded_reference_bindings(document, reference_index)
    catch error
        _reject("current qualification embedded reference failed: " *
                sprint(showerror, error))
    end
    nothing
end

function _validate_current_qualification_root_documents(
        body, references, bytes_by_id)
    expected = _CURRENT_QUALIFICATION_EXPECTED
    base_ref = body["base_category_release_runtime"]
    effective_ref = body["effective_component_registry"]
    identity_ref = body["qualification_identity_registry"]
    base = L83._parse_json_transport(
        bytes_by_id[String(base_ref["artifact_id"])],
        "current qualification base Runtime source")
    effective = L83._parse_json_transport(
        bytes_by_id[String(effective_ref["artifact_id"])],
        "current qualification effective source")
    identities = L83._parse_json_transport(
        bytes_by_id[String(identity_ref["artifact_id"])],
        "current qualification identity source")
    get(base, "schema", nothing) ==
            "scalar-a1-release-runtime-contract@v1-candidate" &&
        get(base, "runtime_id", nothing) == expected.base_runtime_id &&
        get(get(base, "body", Dict()), "scientific_authority", nothing) === false &&
        get(get(base, "body", Dict()), "release_authority", nothing) === false ||
        _reject("current qualification base Runtime source changed")
    get(effective, "schema", nothing) ==
            "scalar-a1-release-profile-effective-projection@v1-candidate" &&
        get(effective, "effective_id", nothing) == expected.effective_id ||
        _reject("current qualification effective source changed")
    effective_body = L83._require_dict(
        get(effective, "body", nothing), "current qualification effective body")
    get(effective_body, "source_component", nothing) isa AbstractDict &&
        get(effective_body["source_component"], "component_id", nothing) ==
            expected.component_id &&
        get(effective_body, "scientific_authority", nothing) === false &&
        get(effective_body, "release_authority", nothing) === false ||
        _reject("current qualification effective component changed")
    _sha256(IR.canonical_stream_bytes(identities)) ==
            expected.identity_semantic_sha256 ||
        _reject("current qualification identity digest changed")
    L83._require_keys(identities, (
        "schema", "registry_version", "activation", "profile_set",
        "file_encoding", "entries"), "current qualification identity registry")
    identities["schema"] == IDENTITY_REGISTRY_SCHEMA &&
        identities["registry_version"] ==
            "autotqft-identity-domains@current-candidate-1" &&
        identities["activation"] == "proposal-only" &&
        identities["profile_set"] ==
            "autotqft-theory-successor-identity-surfaces@v1" &&
        identities["file_encoding"] == "autotqft-exact-json-line@v1" &&
        identities["entries"] isa AbstractVector &&
        length(identities["entries"]) == 125 ||
        _reject("current qualification identity source changed")
    nothing
end

function _validate_current_qualification_dependencies(
        runtime, predecessor, references, bytes_by_id, terminal_registry)
    body = _validate_current_qualification_runtime(runtime)
    predecessor_ids = Set(String.(predecessor.layer_artifact_ids))
    component_ids = Set{String}()
    for row in body["components"]
        name = String(row["logical_name"])
        reference = row["artifact"]
        artifact_id = String(reference["artifact_id"])
        artifact_id in predecessor_ids ||
            _reject("current qualification source was not in layer 83")
        raw = try
            L49._resolved_raw(
                references, bytes_by_id, reference,
                "current qualification source " * name)
        catch error
            _reject("current qualification source resolution failed: " *
                    sprint(showerror, error))
        end
        L83._source_reference(name, raw) == reference ||
            _reject("current qualification source address differs from bytes")
        artifact_id in component_ids &&
            _reject("current qualification source artifact repeats")
        push!(component_ids, artifact_id)
    end
    alias = only(row["artifact"] for row in body["components"]
                 if row["logical_name"] == L83._PROFILE_ALIAS)
    alias_raw = L49._resolved_raw(
        references, bytes_by_id, alias, "current qualification profile alias")
    registry_ref = body["profile_registry"]
    registry_raw = L49._resolved_raw(
        references, bytes_by_id, registry_ref,
        "current qualification typed profile registry")
    alias_raw == registry_raw ||
        _reject("current qualification alias and typed registry bytes differ")
    parsed_registry = IR.parse_exact_json_bytes(registry_raw)
    parsed_registry == terminal_registry ||
        _reject("current qualification Runtime bound another terminal registry")
    validate_current88_registry(parsed_registry)
    _validate_current_qualification_root_documents(
        body, references, bytes_by_id)
    nothing
end

function _validate_profile_registry_artifact(
        document, artifact_id, terminal_registry)
    IR.canonical_stream_bytes(document)
    if artifact_id == CURRENT_TERMINAL_PROFILE_REGISTRY_ID
        document == terminal_registry ||
            _reject("terminal registry artifact differs from the selected root")
        validate_current88_registry(document)
    elseif artifact_id == CURRENT_LAYER73_PROFILE_REGISTRY_ID
        _validate_current73_registry(document, terminal_registry)
    elseif artifact_id == CURRENT_CR1_PROFILE_REGISTRY_ID
        document == terminal_registry ||
            _reject("current CR-1 registry artifact differs from its root")
        validate_current33_registry(document)
    else
        _reject("current archive contains an unbound profile-registry artifact")
    end
    document, IR.DependencyOccurrence[]
end

"""Replay one exact flat-current 33-profile CR-1 archive in one pass."""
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
        error isa Current88ReplayRejected && rethrow()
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
            error isa Current88ReplayRejected && rethrow()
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

function _validate_profile_artifact(
        schema, reference, raw, artifact_id, terminal_registry)
    if schema in Set(first.(IR._SOURCE_PROFILE_ROWS))
        media = only(row[2] for row in IR._SOURCE_PROFILE_ROWS
                     if row[1] == schema)
        try
            IR._require_exact_source_descriptor(
                IR._descriptor_map(terminal_registry)[schema], schema, media)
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
        _reject("current artifact is not canonical exact JSON: " *
                sprint(showerror, error))
    end
    if schema == IR.RUNTIME_CONTRACT_SCHEMA
        return _validate_current_cr1_runtime(document, raw, artifact_id)
    elseif schema == L80.PROFILE_REGISTRY_SCHEMA
        return _validate_profile_registry_artifact(
            document, artifact_id, terminal_registry)
    elseif haskey(_CURRENT_CONTROL_RUNTIME_SPECS, String(schema))
        IR.canonical_stream_bytes(document) == raw ||
            _reject("current control Runtime is not canonical exact JSON")
        _validate_current_control_runtime(document, terminal_registry)
        document["runtime_id"] == artifact_id ||
            _reject("current control Runtime outer address changed")
        return document, _current_control_runtime_occurrences(
            document, artifact_id, terminal_registry)
    elseif schema in L37._OVERLAY_SCHEMAS
        return L37._validate_overlay_artifact(schema, document, artifact_id)
    elseif schema in L49._NEW_SCHEMAS
        return L49._validate_new_artifact(schema, document, artifact_id, raw)
    elseif schema in L58._NEW_SCHEMAS
        if schema == L58.SUBJECT_RECORD_SCHEMA
            _validate_current_subject_record(document)
            document["support_record_id"] == artifact_id ||
                _reject("current subject record outer address changed")
            return document, _current_subject_occurrences(document, artifact_id)
        elseif schema == L58.RELATION_RECORD_SCHEMA
            _validate_current_relation_record(document)
            document["support_record_id"] == artifact_id ||
                _reject("current relation record outer address changed")
            return document, _current_relation_occurrences(document, artifact_id)
        elseif schema == L58.EQUIVALENCE_CONTEXT_SCHEMA
            _validate_current_equivalence_context(document)
            document["id"] == artifact_id ||
                _reject("current equivalence-context outer address changed")
            return document, _current_context_occurrences(document, artifact_id)
        elseif schema == L58.ADMISSION_RECEIPT_SCHEMA
            _validate_current_admission_receipt(document)
            document["receipt_id"] == artifact_id ||
                _reject("current admission receipt outer address changed")
            return document, _current_receipt_occurrences(document, artifact_id)
        elseif schema == L58.ADMISSION_MANIFEST_SCHEMA
            _validate_current_admission_manifest(document)
            document["manifest_id"] == artifact_id ||
                _reject("current admission manifest outer address changed")
            IR.canonical_stream_bytes(document) == raw ||
                _reject("current admission manifest is not canonical exact JSON")
            return document, _current_manifest_occurrences(document, artifact_id)
        end
        return L58._validate_new_artifact(schema, document, artifact_id, raw)
    elseif schema in L62._NEW_SCHEMAS
        return L62._validate_new_artifact(schema, document, artifact_id, raw)
    elseif schema in L66._NEW_SCHEMAS
        return L66._validate_new_artifact(schema, document, artifact_id, raw)
    elseif schema in L70._NEW_SCHEMAS
        return L70._validate_new_artifact(schema, document, artifact_id, raw)
    elseif schema == L80.ROUTE_SCHEMA
        _validate_current_route(document)
        document["route_manifest_id"] == artifact_id ||
            _reject("current release route outer address changed")
        IR.canonical_stream_bytes(document) == raw ||
            _reject("current release route is not canonical exact JSON")
        return document, _current_route_occurrences(document, artifact_id)
    elseif schema in L80._NEW_SCHEMAS
        return L80._validate_new_artifact(schema, document, artifact_id, raw)
    elseif schema == L83.RUNTIME_SCHEMA
        IR.canonical_stream_bytes(document) == raw ||
            _reject("current qualification Runtime is not canonical JSON")
        _validate_current_qualification_runtime(document)
        artifact_id == _CURRENT_QUALIFICATION_RUNTIME_ID ||
            _reject("current qualification Runtime outer address changed")
        return document, _current_qualification_occurrences(
            document, artifact_id)
    elseif schema in L83._NEW_SCHEMAS
        return L83._validate_new_artifact(schema, document, artifact_id, raw)
    elseif schema in L85._NEW_SCHEMAS
        return L85._validate_new_artifact(schema, document, artifact_id, raw)
    elseif schema in L37._BASE30_SCHEMAS
        descriptor = IR._descriptor_map(terminal_registry)[schema]
        try
            return IR._validate_profile_artifact(
                descriptor, reference, raw,
                Dict{String,IR.ProfileHandler}(), artifact_id)
        catch error
            _reject("fixed predecessor artifact failed current replay: " *
                    sprint(showerror, error))
        end
    end
    _reject("current terminal artifact is outside the fixed 88-profile universe")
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

function _resolved_document(
        references, bytes_by_id, documents, reference, expected_schema, label)
    try
        L80._require_reference(reference, expected_schema, label)
    catch error
        _reject(label * " changed its exact reference: " * sprint(showerror, error))
    end
    artifact_id = String(reference["artifact_id"])
    get(references, artifact_id, nothing) == reference ||
        _reject(label * " differs from the terminal exact reference")
    haskey(bytes_by_id, artifact_id) ||
        _reject(label * " has no exact archived bytes")
    document = get(documents, artifact_id, nothing)
    document isa AbstractDict ||
        _reject(label * " has no independently validated document")
    document
end

function _projection(schema_set, references, occurrences)
    ids = sort(String[
        artifact_id for (artifact_id, reference) in references
        if String(reference["artifact_schema"]) in schema_set])
    id_set = Set(ids)
    rows = IR.DependencyOccurrence[
        occurrence for occurrence in occurrences
        if occurrence.dependent_artifact_id in id_set]
    sort!(rows; by=_edge_key)
    all(row -> row.dependency_artifact_id in id_set, rows) ||
        _reject("current predecessor occurrence escapes its profile projection")
    (layer_artifact_ids=ids, layer_occurrences=rows)
end

function _validate_current_source_closure(
        manifest, predecessor, references, bytes_by_id, documents,
        terminal_registry)
    try
        IR.validate_closure_manifest(manifest)
    catch error
        _reject("current route source closure failed exact validation: " *
                sprint(showerror, error))
    end
    body = manifest["body"]
    body["profile_registry"]["artifact_id"] ==
            CURRENT_LAYER73_PROFILE_REGISTRY_ID ||
        _reject("current route source closure selected another layer-73 registry")
    registry = _resolved_document(
        references, bytes_by_id, documents, body["profile_registry"],
        L80.PROFILE_REGISTRY_SCHEMA, "current route source registry")
    _validate_current73_registry(registry, terminal_registry)
    source_index = L80._reference_index_from_terminal(
        references, body["artifact_index"], "current route source inventory")
    source_ids = Set(keys(source_index))
    CURRENT_LAYER73_PROFILE_REGISTRY_ID in source_ids ||
        _reject("current route source closure omitted its profile registry")
    all(root -> root in source_ids, body["roots"]) ||
        _reject("current route source root is outside its inventory")
    predecessor_ids = Set(String.(predecessor.layer_artifact_ids))
    setdiff(source_ids, Set((CURRENT_LAYER73_PROFILE_REGISTRY_ID,))) <=
        predecessor_ids ||
        _reject("current route source closure contains a non-layer-73 artifact")
    expected = IR.DependencyOccurrence[
        occurrence for occurrence in predecessor.layer_occurrences
        if occurrence.dependent_artifact_id in source_ids]
    sort!(expected; by=_edge_key)
    declared = IR.DependencyOccurrence[
        IR.DependencyOccurrence(
            String(row["dependent_artifact_id"]), String(row["occurrence"]),
            String(row["role"]), String(row["dependency_artifact_id"]))
        for row in body["dependency_occurrences"]]
    sort!(declared; by=_edge_key)
    expected == declared ||
        _reject("current route source closure differs from extracted layer-73 edges")
    all(row -> row.dependency_artifact_id in source_ids, declared) ||
        _reject("current route source closure has an external dependency edge")
    length(body["roots"]) == 2 ||
        _reject("current route source closure changed its exact two-root scope")
    manifest
end

function _validate_current_embedded_registries(registries, terminal_registry)
    length(registries) == 2 ||
        _reject("current release archive changed embedded registry cardinality")
    by_id = Dict(String(row["registry_id"]) => row for row in registries)
    Set(keys(by_id)) == Set((
        CURRENT_LAYER73_PROFILE_REGISTRY_ID,
        CURRENT_TERMINAL_PROFILE_REGISTRY_ID)) ||
        _reject("current release archive changed embedded registry identities")
    _validate_current73_registry(
        by_id[CURRENT_LAYER73_PROFILE_REGISTRY_ID], terminal_registry)
    validate_current88_registry(
        by_id[CURRENT_TERMINAL_PROFILE_REGISTRY_ID])
    native = _copy_exact(terminal_registry)
    native["body"]["profiles"] = Any[
        row for row in native["body"]["profiles"]
        if row["artifact_schema"] in _CURRENT_LAYER83_SCHEMAS]
    native["registry_id"] = CURRENT_LAYER83_PROFILE_REGISTRY_ID
    IR.validate_profile_registry(native)
    native["registry_id"] == CURRENT_LAYER83_PROFILE_REGISTRY_ID &&
        length(native["body"]["profiles"]) == 83 ||
        _reject("current layer-83 release projection changed")
    native
end

function _validate_current_route_join(
        route, predecessor, references, bytes_by_id, documents,
        validated_source_manifests, terminal_registry)
    body = _validate_current_route(route)
    source_manifest = _resolved_document(
        references, bytes_by_id, documents, body["source_closure_manifest"],
        L80.CLOSURE_MANIFEST_SCHEMA, "current release route source closure")
    manifest_id = String(source_manifest["manifest_id"])
    if !(manifest_id in validated_source_manifests)
        _validate_current_source_closure(
            source_manifest, predecessor, references, bytes_by_id, documents,
            terminal_registry)
        push!(validated_source_manifests, manifest_id)
    end
    source_body = source_manifest["body"]
    body["source_profile_registry"] == source_body["profile_registry"] &&
        body["source_roots"] == source_body["roots"] &&
        body["source_artifact_index"] == source_body["artifact_index"] ||
        _reject("current release route differs from its source closure")
    body["source_closure_manifest"] == L80._artifact_reference(
        source_manifest["manifest_id"], L80.CLOSURE_MANIFEST_SCHEMA,
        bytes_by_id[manifest_id]) ||
        _reject("current release route source-manifest reference changed")
    for reference in body["source_artifact_index"]
        get(references, String(reference["artifact_id"]), nothing) == reference ||
            _reject("current release route changed a source reference")
        haskey(bytes_by_id, String(reference["artifact_id"])) ||
            _reject("current release route source lacks exact bytes")
    end
    predecessor_ids = Set(String.(predecessor.layer_artifact_ids))
    for reference in body["additional_artifact_index"]
        get(references, String(reference["artifact_id"]), nothing) == reference ||
            _reject("current release route changed an additional reference")
        if reference["artifact_schema"] in L80._NEW_SCHEMAS
            _resolved_document(
                references, bytes_by_id, documents, reference,
                reference["artifact_schema"], "current release inventory artifact")
        else
            String(reference["artifact_id"]) in predecessor_ids ||
                _reject("current release additional source was not in layer 73")
            haskey(bytes_by_id, String(reference["artifact_id"])) ||
                _reject("current release additional source lacks exact bytes")
        end
    end
    _current_route_role(body, "candidate_closure_manifest") ==
        body["source_closure_manifest"] ||
        _reject("current release route names another source manifest")

    level = String(body["category_level"])
    logical_f = _resolved_document(
        references, bytes_by_id, documents,
        _current_route_role(body, "logical_f_presentation"),
        L49.F_LOGICAL_SCHEMA, "current release logical F")
    logical_n = _resolved_document(
        references, bytes_by_id, documents,
        _current_route_role(body, "logical_n_presentation"),
        L49.N_LOGICAL_SCHEMA, "current release logical N")
    logical_f["payload"]["n_logical_presentation"] == logical_n ||
        _reject("current release logical F changed its exact N parent")
    logical = if level == "F"
        logical_f
    else
        logical_r = _resolved_document(
            references, bytes_by_id, documents,
            _current_route_role(body, "logical_r_presentation"),
            L49.R_LOGICAL_SCHEMA, "current release logical R")
        logical_r["payload"]["f_logical_presentation"] == logical_f ||
            _reject("current release logical R changed its exact F parent")
        logical_r
    end
    spec_ref = _current_route_role(body, "production_spec_v3")
    spec = _resolved_document(
        references, bytes_by_id, documents, spec_ref, L80.SPEC_SCHEMA,
        "current release production spec")
    L80._validate_spec_against_logical(spec, logical, level)
    spec_raw = bytes_by_id[String(spec_ref["artifact_id"])]
    spec_ref == L80._artifact_reference(
        L80._SPEC_PREFIX * _sha256(spec_raw), L80.SPEC_SCHEMA, spec_raw) ||
        _reject("current release spec reference is not its canonical address")
    runtime = _resolved_document(
        references, bytes_by_id, documents,
        _current_route_role(body, "portable_environment_attestation"),
        L80.RUNTIME_ATTESTATION_SCHEMA, "current release Runtime attestation")
    L70._validate_recorded_runtime_attestation(runtime)
    c7 = _resolved_document(
        references, bytes_by_id, documents,
        _current_route_role(body, "independent_c7_replay"), L70.REPLAY_SCHEMA,
        "current release independent C7 replay")
    c7_body = c7["body"]
    c7_body["route"] == body["route"] && c7_body["level"] == level &&
        c7_body["logical_presentation"] == _current_route_role(
            body, level == "F" ? "logical_f_presentation" :
            "logical_r_presentation") &&
        c7_body["candidate_admission_receipt"] ==
            _current_route_role(body, "candidate_admission_receipt") &&
        c7_body["candidate_membership_receipt"] ==
            _current_route_role(body, "candidate_membership_receipt") &&
        c7_body["c6_assurance"] ==
            _current_route_role(body, "independent_c6_assurance") ||
        _reject("current release route changed an independently replayed role")
    expected_math = L80._mathematical_identity_from_sp2(
        c7_body["primary_category_identity"])
    (route=route, body=body, source_manifest=source_manifest,
     logical=logical, spec=spec, runtime=runtime, c7=c7,
     mathematical_identity=expected_math)
end

function _validate_current_release_joins(
        predecessor, references, bytes_by_id, documents, terminal_registry)
    new_documents = [document for document in values(documents)
                     if document isa AbstractDict &&
                        get(document, "schema", nothing) in L80._NEW_SCHEMAS]
    registries = [row for row in new_documents
                  if row["schema"] == L80.PROFILE_REGISTRY_SCHEMA]
    manifests = [row for row in new_documents
                 if row["schema"] == L80.CLOSURE_MANIFEST_SCHEMA]
    specs = [row for row in new_documents if row["schema"] == L80.SPEC_SCHEMA]
    runtimes = [row for row in new_documents
                if row["schema"] == L80.RUNTIME_ATTESTATION_SCHEMA]
    routes = [row for row in new_documents if row["schema"] == L80.ROUTE_SCHEMA]
    assurances = [row for row in new_documents
                  if row["schema"] == L80.ASSURANCE_SCHEMA]
    memberships = [row for row in new_documents
                   if row["schema"] == L80.MEMBERSHIP_SCHEMA]
    pairs = [row for row in new_documents if row["schema"] == L80.PAIR_SCHEMA]
    scopes = [row for row in new_documents if row["schema"] == L80.SCOPE_SCHEMA]
    partitions = [row for row in new_documents
                  if row["schema"] == L80.PARTITION_SCHEMA]
    (length(registries), length(manifests), length(specs), length(runtimes),
     length(routes), length(assurances), length(memberships), length(pairs),
     length(scopes), length(partitions)) == (2, 2, 4, 1, 4, 4, 4, 1, 1, 1) ||
        _reject("current release-basis artifact cardinalities changed")
    _validate_current_embedded_registries(registries, terminal_registry)
    L70._validate_recorded_runtime_attestation(only(runtimes))

    route_joins = Dict{String,Any}()
    route_keys = Set{Tuple{String,String}}()
    validated_source_manifests = Set{String}()
    for route in routes
        join = _validate_current_route_join(
            route, predecessor, references, bytes_by_id, documents,
            validated_source_manifests, terminal_registry)
        route_id = String(route["route_manifest_id"])
        haskey(route_joins, route_id) && _reject("current release route repeats")
        route_joins[route_id] = join
        key = (String(join.body["route"]), String(join.body["category_level"]))
        key in route_keys && _reject("current release route/level repeats")
        push!(route_keys, key)
    end
    route_keys == Set((
        ("scalar_category", "F"), ("scalar_category", "R"),
        ("a1_symmetry", "F"), ("a1_symmetry", "R"))) &&
        length(validated_source_manifests) == 2 ||
        _reject("current release route universe or source cover changed")
    assurance_joins = Any[
        L80._validate_assurance_join(
            assurance, route_joins, references, bytes_by_id, documents)
        for assurance in assurances]
    membership_ids = String[join.membership["membership_id"]
                            for join in assurance_joins]
    length(membership_ids) == length(unique(membership_ids)) == 4 &&
        Set(membership_ids) == Set(String[row["membership_id"]
                                         for row in memberships]) ||
        _reject("current release assurance/membership cover changed")
    route_ids = String[join.route_join.route["route_manifest_id"]
                       for join in assurance_joins]
    length(route_ids) == length(unique(route_ids)) == 4 ||
        _reject("current release assurances do not cover four routes")

    memberships_by_id = Dict(
        String(row["membership_id"]) => row for row in memberships)
    f_memberships = [row for row in memberships
                     if L80._validate_membership(row)["category_level"] == "F"]
    r_memberships = [row for row in memberships
                     if L80._validate_membership(row)["category_level"] == "R"]
    length(f_memberships) == 2 && length(r_memberships) == 2 ||
        _reject("current release membership level counts changed")
    length(unique(String[
        L80._validate_membership(row)["presentation"]["artifact_id"]
        for row in f_memberships])) == 2 &&
        length(unique(String[
        L80._validate_membership(row)["presentation"]["artifact_id"]
        for row in r_memberships])) == 2 ||
        _reject("current route-distinct presentations collapsed")
    L80._same_identity(
        L80._validate_membership(f_memberships[1])[
            "mathematical_category_identity"],
        L80._validate_membership(f_memberships[2])[
            "mathematical_category_identity"],
        "current two-route F mathematical identity")
    L80._same_identity(
        L80._validate_membership(r_memberships[1])[
            "mathematical_category_identity"],
        L80._validate_membership(r_memberships[2])[
            "mathematical_category_identity"],
        "current two-route R mathematical identity")
    pair = only(pairs)
    L80._validate_pair_join(pair, memberships_by_id)
    pair_memberships = Set(String[
        row["membership"]["artifact_id"]
        for row in L80._validate_pair(pair)["subjects"]])
    pair_memberships == Set(String[row["membership_id"]
                                  for row in r_memberships]) ||
        _reject("current pair is not exactly the two R memberships")
    scope = only(scopes)
    L80._validate_scope_join(scope, memberships_by_id)
    L80._validate_scope(scope)["members"] ==
        L80._validate_pair(pair)["subjects"] ||
        _reject("current selected scope differs from pair subjects")
    partition = only(partitions)
    L80._validate_partition_join(
        partition, scope, Dict(String(pair["pair_disposition_id"]) => pair))
    nothing
end

function _validate_current_origin_joins(
        predecessor, references, bytes_by_id, documents, terminal_registry)
    new_documents = [document for document in values(documents)
                     if document isa AbstractDict &&
                        get(document, "schema", nothing) in L85._NEW_SCHEMAS]
    supports = [document for document in new_documents
                if document["schema"] == L85.MEMBERSHIP_ORIGIN_SUPPORT_SCHEMA]
    partitions = [document for document in new_documents
                  if document["schema"] == L85.PARTITION_ORIGIN_SUPPORT_SCHEMA]
    length(supports) == 4 && length(partitions) == 1 ||
        _reject("current origin-support artifact cardinalities changed")

    predecessor73 = _projection(
        _CURRENT_LAYER73_SCHEMAS, references, predecessor.layer_occurrences)
    route_documents = Dict{String,Any}()
    for support in supports
        body = L85._validate_membership_origin_support(support)
        route = _resolved_document(
            references, bytes_by_id, documents, body["route_manifest"],
            L80.ROUTE_SCHEMA, "current origin-support route manifest")
        route_documents[String(route["route_manifest_id"])] = route
    end
    length(route_documents) == 4 ||
        _reject("current origin supports do not select four release routes")
    route_joins = Dict{String,Any}()
    validated_manifests = Set{String}()
    for route_id in sort(collect(keys(route_documents)))
        route_joins[route_id] = _validate_current_route_join(
            route_documents[route_id], predecessor73, references, bytes_by_id,
            documents, validated_manifests, terminal_registry)
    end
    length(validated_manifests) == 2 ||
        _reject("current origin support did not cover both source closures")

    validated_roots = Set{String}()
    joined_supports = Any[
        L85._validate_membership_support_join(
            support, route_joins, references, bytes_by_id, documents,
            validated_roots)
        for support in supports]
    length(validated_roots) == 2 ||
        _reject("current origin projection did not replay both proposal roots")

    partition = only(partitions)
    partition_body = L85._validate_partition_origin_support(partition)
    qualification = _resolved_document(
        references, bytes_by_id, documents,
        partition_body["partition_qualification"],
        L83.PARTITION_QUALIFICATION_SCHEMA,
        "current origin-support partition qualification")
    q_body = L83._validate_partition_qualification(qualification)
    runtime = _resolved_document(
        references, bytes_by_id, documents, q_body["runtime_contract_root"],
        L83.RUNTIME_SCHEMA, "current origin-support qualification Runtime")
    _validate_current_qualification_runtime(runtime)
    runtime_reference = L83._artifact_reference(
        runtime["runtime_id"], L83.RUNTIME_SCHEMA,
        IR.canonical_stream_bytes(runtime))
    q_body, obligations = L85._qualification_obligations(
        qualification, runtime_reference, references, bytes_by_id, documents)

    L85._reference_equal(
        partition_body["partition_qualification"],
        L83._reference_for_document(
            qualification, L83.PARTITION_QUALIFICATION_SCHEMA),
        "current partition origin-support qualification")
    L85._reference_equal(
        partition_body["partition_claim"], q_body["partition_claim"],
        "current partition origin-supported claim")
    L85._reference_equal(
        partition_body["selected_scope"], q_body["selected_scope"],
        "current partition origin-supported scope")
    L85._reference_equal(
        partition_body["runtime_contract_root"], runtime_reference,
        "current partition origin-support Runtime")

    support_by_key = Dict{Tuple{String,String},Any}()
    for joined in joined_supports
        key = (String(joined.body["membership_claim"]["artifact_id"]),
               String(joined.body["matching_assurance"]["artifact_id"]))
        haskey(support_by_key, key) &&
            _reject("current partition membership origin support repeats")
        support_by_key[key] = joined
    end
    expected_rows = Any[]
    for obligation in obligations
        key = (String(obligation.membership_reference["artifact_id"]),
               String(obligation.assurance_reference["artifact_id"]))
        joined = get(support_by_key, key, nothing)
        joined === nothing &&
            _reject("current qualified pair lacks proposal-origin support")
        L85._reference_equal(
            joined.body["membership_claim"], obligation.membership_reference,
            "current origin-support obligation membership")
        L85._reference_equal(
            joined.body["matching_assurance"], obligation.assurance_reference,
            "current origin-support obligation assurance")
        push!(expected_rows, Dict{String,Any}(
            "schema" => L85.ORIGIN_SUPPORT_ROW_SCHEMA,
            "subject_key" => obligation.subject_key,
            "membership" => _copy_exact(obligation.membership_reference),
            "assurance" => _copy_exact(obligation.assurance_reference),
            "origin_support" => L85._reference_for_document(
                joined.support, L85.MEMBERSHIP_ORIGIN_SUPPORT_SCHEMA),
        ))
    end
    length(support_by_key) == length(obligations) ||
        _reject("current partition received unrelated origin support")
    sort!(expected_rows; by=row -> (
        String(row["subject_key"]), String(row["membership"]["artifact_id"]),
        String(row["assurance"]["artifact_id"])))
    L85._validate_origin_support_rows(expected_rows)
    partition_body["origin_support_rows"] == expected_rows ||
        _reject("current partition origin support differs from qualification")
    partition_body["membership_count"] == 4 &&
        partition_body["assurance_count"] == 4 &&
        partition_body["support_count"] == 4 &&
        partition_body["support_accounting_sha256"] ==
            _sha256(IR.canonical_stream_bytes(expected_rows)) ||
        _reject("current partition origin-support cover changed")
    nothing
end

function _validate_current_qualification_joins(
        predecessor, references, bytes_by_id, documents, terminal_registry)
    new_documents = [document for document in values(documents)
                     if document isa AbstractDict &&
                        get(document, "schema", nothing) in L83._NEW_SCHEMAS]
    runtimes = [row for row in new_documents
                if row["schema"] == L83.RUNTIME_SCHEMA]
    pair_qualifications = [row for row in new_documents
                           if row["schema"] == L83.PAIR_QUALIFICATION_SCHEMA]
    partition_qualifications = [
        row for row in new_documents
        if row["schema"] == L83.PARTITION_QUALIFICATION_SCHEMA]
    (length(runtimes), length(pair_qualifications),
     length(partition_qualifications)) == (1, 1, 1) ||
        _reject("current qualification artifact cardinalities changed")
    runtime = only(runtimes)
    runtime_reference = L83._artifact_reference(
        runtime["runtime_id"], L83.RUNTIME_SCHEMA,
        IR.canonical_stream_bytes(runtime))
    _validate_current_qualification_dependencies(
        runtime, predecessor, references, bytes_by_id, terminal_registry)
    pair_join = L83._validate_pair_join(
        only(pair_qualifications), runtime_reference,
        references, bytes_by_id, documents)
    partition_join = L83._validate_partition_join(
        only(partition_qualifications), runtime_reference,
        references, bytes_by_id, documents)
    pair_join.body["membership_assurance_supports"] ==
        partition_join.body["membership_assurance_supports"] ||
        _reject("current pair and partition support universes differ")
    pair_join.body["membership_count"] == 2 &&
        pair_join.body["assurance_count"] == 2 &&
        partition_join.body["scope_member_count"] == 2 &&
        partition_join.body["assurance_count"] == 2 &&
        partition_join.body["pair_proof_count"] == 1 ||
        _reject("current scalar/A1 qualification cardinalities changed")
    pair_join.pair_body["category_level"] == "R" &&
        pair_join.pair_body["disposition"] == "EQUIVALENT" ||
        _reject("current qualified pair changed mathematical disposition")
    nothing
end

function _current_layer49_runtime_instance!(
        cache, schema, references, bytes_by_id, documents, terminal_registry,
        active=Set{String}())
    schema = String(schema)
    cached = get(cache, schema, nothing)
    cached === nothing || return cached
    schema in (L37.RUNTIME_SCHEMA, L49.C6_RUNTIME_SCHEMA,
               L49.ASSURANCE_RUNTIME_SCHEMA, L58.RUNTIME_SCHEMA,
               L62.RUNTIME_SCHEMA, L66.RUNTIME_SCHEMA,
               L70.RUNTIME_SCHEMA) ||
        _reject("current retained Runtime chain selected another schema")
    schema in active &&
        _reject("current Layer49 Runtime predecessor cycle detected")
    push!(active, schema)
    try
        spec = _CURRENT_CONTROL_RUNTIME_SPECS[schema]
        artifact_id = spec.runtime_id
        document = get(documents, artifact_id, nothing)
        document isa AbstractDict &&
            get(document, "schema", nothing) == schema &&
            get(document, "runtime_id", nothing) == artifact_id ||
            _reject("current " * spec.stage *
                    " Runtime is absent from its exact document address")
        raw = get(bytes_by_id, artifact_id, nothing)
        raw isa Vector{UInt8} && IR.canonical_stream_bytes(document) == raw ||
            _reject("current " * spec.stage *
                    " Runtime differs from its canonical archived bytes")
        reference = L49._artifact_reference(artifact_id, schema, raw)
        get(references, artifact_id, nothing) == reference ||
            _reject("current " * spec.stage *
                    " Runtime differs from its exact closure reference")
        _validate_current_control_runtime(document, terminal_registry)
        for row in document["body"]["components"]
            L49._resolved_raw(
                references, bytes_by_id, row["artifact"],
                "current " * spec.stage * " Runtime source " *
                    String(row["logical_name"]))
        end
        L49._resolved_raw(
            references, bytes_by_id,
            document["body"]["effective_component_registry"],
            "current " * spec.stage * " effective component registry")

        predecessor = if spec.base_schema == IR.RUNTIME_CONTRACT_SCHEMA
            predecessor_id = _CURRENT_CR1_RUNTIME_ID
            predecessor_document = get(documents, predecessor_id, nothing)
            predecessor_raw = get(bytes_by_id, predecessor_id, nothing)
            predecessor_document isa AbstractDict &&
                predecessor_raw isa Vector{UInt8} ||
                _reject("current Layer49 chain lacks its exact CR-1 predecessor")
            _validate_current_cr1_runtime(
                predecessor_document, predecessor_raw, predecessor_id)
            IR.canonical_stream_bytes(predecessor_document) == predecessor_raw ||
                _reject("current CR-1 predecessor is not canonical exact JSON")
            predecessor_reference = L49._artifact_reference(
                predecessor_id, IR.RUNTIME_CONTRACT_SCHEMA, predecessor_raw)
            get(references, predecessor_id, nothing) == predecessor_reference ||
                _reject("current CR-1 predecessor closure reference changed")
            (document=predecessor_document, raw=predecessor_raw,
             reference=predecessor_reference)
        else
            _current_layer49_runtime_instance!(
                cache, spec.base_schema, references, bytes_by_id, documents,
                terminal_registry, active)
        end
        document["body"][spec.base_field] == predecessor.reference ||
            _reject("current " * spec.stage *
                    " Runtime does not bind its exact predecessor bytes")
        result = (document=document, raw=raw, reference=reference)
        cache[schema] = result
        result
    finally
        delete!(active, schema)
    end
end

function _resolved_current_layer49_document(
        references, bytes_by_id, documents, reference, expected_schema, label,
        runtime_cache, terminal_registry)
    document = _resolved_document(
        references, bytes_by_id, documents, reference, expected_schema, label)
    schema = String(expected_schema)
    if schema in (L37.RUNTIME_SCHEMA, L49.C6_RUNTIME_SCHEMA,
                  L49.ASSURANCE_RUNTIME_SCHEMA, L58.RUNTIME_SCHEMA,
                  L62.RUNTIME_SCHEMA, L66.RUNTIME_SCHEMA,
                  L70.RUNTIME_SCHEMA)
        instance = _current_layer49_runtime_instance!(
            runtime_cache, schema, references, bytes_by_id, documents,
            terminal_registry)
        reference == instance.reference && document == instance.document ||
            _reject(String(label) *
                    " selected another current Runtime instance")
    end
    document
end

function _validate_current_resolved_c6_wrapper(
        document, references, bytes_by_id, documents, runtime_cache,
        terminal_registry, active=Set{String}())
    try
        L49._validate_wrapper(document)
    catch error
        _reject("current resolved C6 wrapper is invalid: " *
                sprint(showerror, error))
    end
    wrapper_id = String(document["c6_receipt_id"])
    wrapper_reference = L49._reference_for_document(
        document, "c6_receipt_id", L49.WRAPPER_SCHEMA)
    L49._resolved_raw(
        references, bytes_by_id, wrapper_reference,
        "current resolved C6 wrapper")
    wrapper_id in active && _reject("current C6 wrapper parent cycle detected")
    push!(active, wrapper_id)
    try
        body = document["body"]
        kernel = _resolved_current_layer49_document(
            references, bytes_by_id, documents, body["kernel"],
            L49.KERNEL_SCHEMA, "current C6 kernel", runtime_cache,
            terminal_registry)
        kernel["kernel_id"] == body["kernel"]["artifact_id"] ||
            _reject("current C6 kernel outer address differs from content identity")
        kernel_body = kernel["body"]
        for field in (
                "adapter_records", "primary_evidence", "logical_coordinates",
                "transports", "runtime_contract", "implementation")
            body[field] == kernel_body[field] ||
                _reject("current C6 wrapper differs from kernel field " * field)
        end

        runtime = _resolved_current_layer49_document(
            references, bytes_by_id, documents, body["runtime_contract"],
            L49.EXACT_RUNTIME_V2_SCHEMA, "current C6 exact Runtime",
            runtime_cache, terminal_registry)
        runtime["attestation_id"] == body["runtime_contract"]["artifact_id"] ||
            _reject("current C6 exact Runtime outer address changed")
        c6_runtime = _resolved_current_layer49_document(
            references, bytes_by_id, documents,
            body["closure_runtime_contract"], L49.C6_RUNTIME_SCHEMA,
            "current C6 profile Runtime", runtime_cache, terminal_registry)
        c6_runtime["runtime_id"] ==
            body["closure_runtime_contract"]["artifact_id"] ||
            _reject("current C6 profile Runtime outer address changed")
        implementation = _resolved_current_layer49_document(
            references, bytes_by_id, documents, body["implementation"],
            L49.IMPLEMENTATION_SCHEMA, "current C6 implementation",
            runtime_cache, terminal_registry)
        implementation["implementation_id"] ==
            body["implementation"]["artifact_id"] ||
            _reject("current C6 implementation outer address changed")
        implementation_components = sort(
            [row["artifact"] for row in implementation["body"]["components"]];
            by=reference -> String(reference["artifact_id"]))
        body["component_closure"] == implementation_components ||
            _reject("current C6 wrapper component closure differs from implementation")
        for row in implementation["body"]["components"]
            reference = row["artifact"]
            raw = L49._resolved_raw(
                references, bytes_by_id, reference,
                "current C6 implementation component")
            expected_id = "cr1-independent-c6-component-sha256-" *
                _sha256(IR.canonical_stream_bytes(Any[
                    "autotqft-cr1-independent-c6-component@v1",
                    row["logical_name"], _sha256(raw),
                ]))
            reference["artifact_id"] == expected_id ||
                _reject("current C6 implementation component bytes changed")
        end

        logical = Dict{String,Any}()
        logical_schemas = Dict(
            "N" => L49.N_LOGICAL_SCHEMA, "F" => L49.F_LOGICAL_SCHEMA,
            "R" => L49.R_LOGICAL_SCHEMA)
        for row in body["logical_coordinates"]
            level = String(row["level"])
            identity = _resolved_current_layer49_document(
                references, bytes_by_id, documents, row["presentation"],
                logical_schemas[level], "current C6 logical " * level,
                runtime_cache, terminal_registry)
            identity["id"] == row["presentation"]["artifact_id"] ||
                _reject("current C6 logical coordinate outer address changed")
            logical[level] = identity
        end

        adapters = Dict{String,Any}()
        for row in body["adapter_records"]
            level = String(row["level"])
            adapter = _resolved_current_layer49_document(
                references, bytes_by_id, documents, row["record"],
                L37.ADAPTER_SCHEMA, "current C6 adapter " * level,
                runtime_cache, terminal_registry)
            adapter["adapter_record_id"] == row["record"]["artifact_id"] ||
                _reject("current C6 adapter outer address changed")
            adapters[level] = adapter
        end
        for adapter in values(adapters), level in keys(logical)
            field = Dict(
                "N" => "n_logical_presentation",
                "F" => "f_logical_presentation",
                "R" => "r_logical_presentation")[level]
            adapter["canonical_identity"]["payload"][
                "logical_coordinates"][field] === nothing && continue
            L49._logical_identity_from_adapter(adapter, level) == logical[level] ||
                _reject("current C6 logical coordinate differs across exact adapters")
        end
        logical["F"]["payload"]["n_logical_presentation"] == logical["N"] ||
            _reject("current C6 logical F changed its exact N parent")
        if haskey(logical, "R")
            logical["R"]["payload"]["f_logical_presentation"] == logical["F"] ||
                _reject("current C6 logical R changed its exact F parent")
        end

        primary = Dict(String(row["level"]) => row
                       for row in body["primary_evidence"])
        for (level, row) in primary
            receipt = _resolved_current_layer49_document(
                references, bytes_by_id, documents, row["receipt"],
                IR.VERIFICATION_RECEIPT_SCHEMA,
                "current C6 primary receipt " * level, runtime_cache,
                terminal_registry)
            receipt["receipt_id"] == row["receipt"]["artifact_id"] ||
                _reject("current C6 primary receipt outer address changed")
            L49._resolved_raw(
                references, bytes_by_id, row["source_presentation"],
                "current C6 primary source presentation")
            L49._resolved_raw(
                references, bytes_by_id, row["implementation"],
                "current C6 primary implementation")
            adapter_body = adapters[level]["canonical_identity"]["payload"]
            adapter_body["source_receipt_reference"] == row["receipt"] &&
                adapter_body["source_presentation"] ==
                    row["source_presentation"] &&
                adapter_body["source_receipt"]["body"]["implementation"] ==
                    row["implementation"] ||
                _reject("current C6 primary evidence differs from its adapter")
        end

        for row in body["transports"]
            level = String(row["level"])
            transport = _resolved_current_layer49_document(
                references, bytes_by_id, documents, row["transport"],
                level == "F" ? L49.F_TRANSPORT_SCHEMA :
                    L49.R_TRANSPORT_SCHEMA,
                "current C6 deterministic " * level * " transport",
                runtime_cache, terminal_registry)
            expected = level == "F" ? L49._f_transport(logical["F"]) :
                L49._r_transport(logical["R"], logical["F"])
            expected_raw = IR.canonical_stream_bytes(expected)
            expected_id = "cr1-independent-c6-" * lowercase(level) *
                "-transport-sha256-" * _sha256(expected_raw)
            expected_reference = L49._artifact_reference(
                expected_id,
                level == "F" ? L49.F_TRANSPORT_SCHEMA :
                    L49.R_TRANSPORT_SCHEMA,
                expected_raw)
            transport == expected && row["transport"] == expected_reference &&
                L49._resolved_raw(
                    references, bytes_by_id, row["transport"],
                    "current C6 deterministic transport") == expected_raw ||
                _reject(
                    "current C6 transport differs from complete logical coordinates")
        end

        embedded = body["embedded_receipt"]
        embedded["body"]["runtime_contract"] ==
            kernel_body["runtime_contract"] &&
            embedded["body"]["implementation"] ==
                kernel_body["implementation"] ||
            _reject("current C6 embedded receipt differs from resolved kernel")

        parent_reference = body["fusion_independent_receipt"]
        if parent_reference !== nothing
            parent = _resolved_current_layer49_document(
                references, bytes_by_id, documents, parent_reference,
                L49.WRAPPER_SCHEMA, "current C6 F wrapper parent",
                runtime_cache, terminal_registry)
            parent["c6_receipt_id"] == parent_reference["artifact_id"] ||
                _reject("current C6 F wrapper parent outer address changed")
            _validate_current_resolved_c6_wrapper(
                parent, references, bytes_by_id, documents, runtime_cache,
                terminal_registry, active)
            parent_body = parent["body"]
            parent_body["level"] == "F" &&
                parent_body["route"] == body["route"] ||
                _reject("current R C6 wrapper changed its F evidence parent")
            adapter_levels, logical_levels, transport_levels =
                L49._levels_for_kernel(body["route"], "F")
            expected_rows = Dict(
                "adapter_records" => [
                    row for row in body["adapter_records"]
                    if row["level"] in adapter_levels],
                "primary_evidence" => [
                    row for row in body["primary_evidence"]
                    if row["level"] in adapter_levels],
                "logical_coordinates" => [
                    row for row in body["logical_coordinates"]
                    if row["level"] in logical_levels],
                "transports" => [
                    row for row in body["transports"]
                    if row["level"] in transport_levels],
            )
            for (field, expected_rows_for_field) in expected_rows
                parent_body[field] == expected_rows_for_field ||
                    _reject("current R/F C6 wrapper evidence is discontinuous")
            end
            for field in (
                    "runtime_contract", "implementation",
                    "closure_runtime_contract", "component_closure")
                parent_body[field] == body[field] ||
                    _reject("current R/F C6 wrapper changed shared " * field)
            end
        end
    finally
        delete!(active, wrapper_id)
    end
    document
end

function _validate_current_resolved_c6_assurance(
        document, references, bytes_by_id, documents, runtime_cache,
        terminal_registry, active=Set{String}())
    try
        L49._validate_assurance(document)
    catch error
        _reject("current resolved C6 assurance is invalid: " *
                sprint(showerror, error))
    end
    assurance_id = String(document["assurance_id"])
    assurance_reference = L49._reference_for_document(
        document, "assurance_id", L49.ASSURANCE_SCHEMA)
    L49._resolved_raw(
        references, bytes_by_id, assurance_reference,
        "current resolved C6 assurance")
    assurance_id in active &&
        _reject("current C6 assurance parent cycle detected")
    push!(active, assurance_id)
    try
        body = document["body"]
        runtime = _resolved_current_layer49_document(
            references, bytes_by_id, documents, body["assurance_runtime"],
            L49.ASSURANCE_RUNTIME_SCHEMA, "current C6 assurance Runtime",
            runtime_cache, terminal_registry)
        claim = _resolved_current_layer49_document(
            references, bytes_by_id, documents, body["primary_claim"],
            L37.CLAIM_SCHEMA, "current C6 assurance primary claim",
            runtime_cache, terminal_registry)
        wrapper = _resolved_current_layer49_document(
            references, bytes_by_id, documents, body["c6_wrapper"],
            L49.WRAPPER_SCHEMA, "current C6 assurance wrapper",
            runtime_cache, terminal_registry)
        _validate_current_resolved_c6_wrapper(
            wrapper, references, bytes_by_id, documents, runtime_cache,
            terminal_registry)

        level = String(claim["body"]["level"])
        wrapper["body"]["level"] == level ||
            _reject("current C6 assurance claim/wrapper levels differ")
        claim_body = claim["body"]
        support = _resolved_current_layer49_document(
            references, bytes_by_id, documents, claim_body["support_record"],
            L37.SUPPORT_SCHEMA, "current C6 assurance primary support",
            runtime_cache, terminal_registry)
        support_body = support["body"]
        c7 = _resolved_current_layer49_document(
            references, bytes_by_id, documents,
            support_body["direct_c7_result"], L37.C7_RESULT_SCHEMA,
            "current C6 assurance direct C7 result", runtime_cache,
            terminal_registry)
        c7_body = c7["body"]
        subject = _resolved_current_layer49_document(
            references, bytes_by_id, documents,
            claim_body["semantic_subject"], L37.SEMANTIC_SUBJECT_SCHEMA,
            "current C6 assurance semantic subject", runtime_cache,
            terminal_registry)
        adapter = _resolved_current_layer49_document(
            references, bytes_by_id, documents,
            c7_body["presentation_evidence"], L37.ADAPTER_SCHEMA,
            "current C6 assurance presentation evidence", runtime_cache,
            terminal_registry)
        adapter_body = adapter["canonical_identity"]["payload"]

        wrapper_body = wrapper["body"]
        current_adapter = L49._row_for_level(
            wrapper_body["adapter_records"], level, "record",
            "current C6 assurance wrapper adapter")
        primary_row = only(row for row in wrapper_body["primary_evidence"]
                           if row["level"] == level)
        primary_receipt = _resolved_current_layer49_document(
            references, bytes_by_id, documents, primary_row["receipt"],
            IR.VERIFICATION_RECEIPT_SCHEMA,
            "current C6 assurance primary receipt", runtime_cache,
            terminal_registry)
        L49._resolved_raw(
            references, bytes_by_id, primary_row["implementation"],
            "current C6 assurance primary implementation")
        implementation = _resolved_current_layer49_document(
            references, bytes_by_id, documents,
            wrapper_body["implementation"], L49.IMPLEMENTATION_SCHEMA,
            "current C6 assurance independent implementation", runtime_cache,
            terminal_registry)
        c6_runtime = _resolved_current_layer49_document(
            references, bytes_by_id, documents,
            wrapper_body["closure_runtime_contract"], L49.C6_RUNTIME_SCHEMA,
            "current C6 assurance profile Runtime", runtime_cache,
            terminal_registry)
        _resolved_current_layer49_document(
            references, bytes_by_id, documents, claim_body["runtime_contract"],
            L37.RUNTIME_SCHEMA, "current C6 assurance successor Runtime",
            runtime_cache, terminal_registry)

        route = String(wrapper_body["route"])
        proposition = L49._ASSURANCE_PROPOSITIONS[level]
        receipt_profile = level == "F" ?
            "fusion-category-validity@v1" :
            "braided-fusion-category-validity@v1"
        independent_receipt = wrapper_body["embedded_receipt"]
        support_body["level"] == level && c7_body["level"] == level &&
            adapter_body["record_level"] == level &&
            adapter_body["route"] == route &&
            claim_body["asserted_proposition"] == proposition &&
            claim_body["asserted_value"] == "PROVED" &&
            independent_receipt["body"]["proposition_profile"] ==
                receipt_profile &&
            independent_receipt["body"]["outcome"] == "PROVED" &&
            wrapper_body["receipt_outcome"] == "PROVED" ||
            _reject("current C6 assurance proposition/outcome differs")
        pairs = (
            (claim_body["support_record"],
             L49._reference_for_document(
                 support, "support_id", L37.SUPPORT_SCHEMA)),
            (claim_body["runtime_contract"], support_body["runtime_contract"]),
            (claim_body["semantic_subject"], support_body["semantic_subject"]),
            (support_body["direct_c7_result"],
             L49._reference_for_document(
                 c7, "result_id", L37.C7_RESULT_SCHEMA)),
            (support_body["runtime_contract"], c7_body["runtime_contract"]),
            (support_body["semantic_subject"], c7_body["semantic_subject"]),
            (claim_body["semantic_subject"],
             L49._reference_for_document(
                 subject, "semantic_subject_id",
                 L37.SEMANTIC_SUBJECT_SCHEMA)),
            (c7_body["presentation_evidence"], current_adapter),
            (adapter_body["source_receipt_reference"],
             primary_row["receipt"]),
            (adapter_body["source_receipt"]["body"]["implementation"],
             primary_row["implementation"]),
            (wrapper_body["closure_runtime_contract"],
             runtime["body"]["base_c6_profile_runtime_contract"]),
            (c6_runtime["body"]["base_successor_runtime_contract"],
             claim_body["runtime_contract"]),
        )
        all(pair -> pair[1] == pair[2], pairs) ||
            _reject("current C6 assurance exact cross-lane join changed")
        current_adapter == c7_body["presentation_evidence"] ||
            _reject("current C6 assurance adapter bytes differ across lanes")
        primary_row["implementation"] != wrapper_body["implementation"] ||
            _reject("current C6 assurance repeated the primary implementation")
        primary_receipt["body"]["outcome"] == "PROVED" ||
            _reject("current C6 assurance primary receipt is not proved")

        fusion = nothing
        fusion_reference = nothing
        if level == "R"
            body["fusion_assurance"] === nothing &&
                _reject("current R assurance lacks its F assurance")
            fusion = _resolved_current_layer49_document(
                references, bytes_by_id, documents, body["fusion_assurance"],
                L49.ASSURANCE_SCHEMA, "current R assurance F parent",
                runtime_cache, terminal_registry)
            _validate_current_resolved_c6_assurance(
                fusion, references, bytes_by_id, documents, runtime_cache,
                terminal_registry, active)
            fusion_claim = _resolved_current_layer49_document(
                references, bytes_by_id, documents,
                claim_body["required_parent_claim"], L37.CLAIM_SCHEMA,
                "current R assurance F claim", runtime_cache,
                terminal_registry)
            fusion_wrapper = _resolved_current_layer49_document(
                references, bytes_by_id, documents,
                wrapper_body["fusion_independent_receipt"],
                L49.WRAPPER_SCHEMA, "current R assurance F wrapper",
                runtime_cache, terminal_registry)
            fusion_body = fusion["body"]
            fusion_body["level"] == "F" &&
                fusion_body["route"] == route &&
                fusion_body["primary_claim"] == L49._reference_for_document(
                    fusion_claim, "claim_id", L37.CLAIM_SCHEMA) &&
                fusion_body["c6_wrapper"] == L49._reference_for_document(
                    fusion_wrapper, "c6_receipt_id", L49.WRAPPER_SCHEMA) &&
                fusion_body["assurance_runtime"] == L49._reference_for_document(
                    runtime, "runtime_id", L49.ASSURANCE_RUNTIME_SCHEMA) ||
                _reject("current R assurance changed its exact F assurance chain")
            fusion_reference = L49._reference_for_document(
                fusion, "assurance_id", L49.ASSURANCE_SCHEMA)
        else
            body["fusion_assurance"] === nothing ||
                _reject("current F assurance acquired an F parent")
        end

        expected_body = Dict{String,Any}(
            "activation" => "proposal-only",
            "authority" => L49._ASSURANCE_AUTHORITY,
            "scope" => L49._ASSURANCE_SCOPE,
            "route" => route,
            "level" => level,
            "assurance_profile" => L49._ASSURANCE_PROFILES[level],
            "assurance_runtime" => L49._reference_for_document(
                runtime, "runtime_id", L49.ASSURANCE_RUNTIME_SCHEMA),
            "primary_successor_runtime" =>
                L49._copy_exact(claim_body["runtime_contract"]),
            "c6_profile_runtime" =>
                L49._copy_exact(wrapper_body["closure_runtime_contract"]),
            "primary_claim" => L49._reference_for_document(
                claim, "claim_id", L37.CLAIM_SCHEMA),
            "primary_support" => L49._reference_for_document(
                support, "support_id", L37.SUPPORT_SCHEMA),
            "direct_c7_result" => L49._reference_for_document(
                c7, "result_id", L37.C7_RESULT_SCHEMA),
            "semantic_subject" => L49._copy_exact(
                claim_body["semantic_subject"]),
            "presentation_evidence" =>
                L49._copy_exact(c7_body["presentation_evidence"]),
            "primary_receipt" => L49._copy_exact(primary_row["receipt"]),
            "primary_implementation" =>
                L49._copy_exact(primary_row["implementation"]),
            "c6_wrapper" => L49._reference_for_document(
                wrapper, "c6_receipt_id", L49.WRAPPER_SCHEMA),
            "independent_implementation" => L49._reference_for_document(
                implementation, "implementation_id",
                L49.IMPLEMENTATION_SCHEMA),
            "independent_receipt_id" => independent_receipt["receipt_id"],
            "logical_coordinates" =>
                L49._copy_exact(wrapper_body["logical_coordinates"]),
            "fusion_assurance" => fusion_reference,
            "asserted_proposition" => proposition,
            "primary_outcome" => "PROVED",
            "independent_outcome" => "PROVED",
            "primary_claim_resolved_validation_performed" => true,
            "independent_wrapper_resolved_validation_performed" => true,
            "exact_cross_lane_agreement" => true,
            "independent_mathematical_replay_consumed" => true,
            "native_compact_n_context_consumed" => false,
            "admission_eligible" => false,
            "assurance_fold_recomputed_c7" => false,
            "category_algebra_recomputed" => false,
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
        body == expected_body ||
            _reject("current resolved C6 assurance differs from its exact joins")
    finally
        delete!(active, assurance_id)
    end
    document
end

function _validate_current_layer49_joins(
        references, bytes_by_id, documents, terminal_registry)
    runtime_cache = Dict{String,Any}()
    c6_runtime = _current_layer49_runtime_instance!(
        runtime_cache, L49.C6_RUNTIME_SCHEMA, references, bytes_by_id,
        documents, terminal_registry)
    assurance_runtime = _current_layer49_runtime_instance!(
        runtime_cache, L49.ASSURANCE_RUNTIME_SCHEMA, references, bytes_by_id,
        documents, terminal_registry)
    assurance_runtime.document["body"][
        "base_c6_profile_runtime_contract"] == c6_runtime.reference ||
        _reject("current assurance Runtime changed its exact C6 Runtime parent")

    wrappers = Dict{Tuple{String,String},Any}()
    assurances = Dict{Tuple{String,String},Any}()
    for document in values(documents)
        document isa AbstractDict || continue
        schema = get(document, "schema", nothing)
        if schema == L49.WRAPPER_SCHEMA
            body = document["body"]
            key = (String(body["route"]), String(body["level"]))
            haskey(wrappers, key) &&
                _reject("current Layer49 repeats a C6 wrapper")
            wrappers[key] = document
            _validate_current_resolved_c6_wrapper(
                document, references, bytes_by_id, documents, runtime_cache,
                terminal_registry)
        elseif schema == L49.ASSURANCE_SCHEMA
            body = document["body"]
            key = (String(body["route"]), String(body["level"]))
            haskey(assurances, key) &&
                _reject("current Layer49 repeats a C6 assurance")
            assurances[key] = document
        end
    end
    expected_keys = Set((
        ("scalar_category", "F"), ("scalar_category", "R"),
        ("a1_symmetry", "F"), ("a1_symmetry", "R")))
    Set(keys(wrappers)) == expected_keys ||
        _reject("current Layer49 changed its complete C6 wrapper surface")
    Set(keys(assurances)) == expected_keys ||
        _reject("current Layer49 changed its complete assurance surface")
    for document in values(assurances)
        _validate_current_resolved_c6_assurance(
            document, references, bytes_by_id, documents, runtime_cache,
            terminal_registry)
    end
    nothing
end

function _validate_current_resolved_native_runtime(
        document, references, bytes_by_id, documents, runtime_cache,
        terminal_registry)
    instance = _current_layer49_runtime_instance!(
        runtime_cache, L58.RUNTIME_SCHEMA, references, bytes_by_id,
        documents, terminal_registry)
    document == instance.document ||
        _reject("current native join selected another Runtime document")
    instance.document
end

function _validate_current_resolved_n_support(
        document, references, bytes_by_id, documents, runtime_cache,
        terminal_registry)
    try
        L58._validate_n_support(document)
    catch error
        _reject("current native N support is invalid: " *
                sprint(showerror, error))
    end
    body = document["body"]
    runtime = _resolved_current_layer49_document(
        references, bytes_by_id, documents, body["runtime_contract"],
        L58.RUNTIME_SCHEMA, "current native N Runtime", runtime_cache,
        terminal_registry)
    _validate_current_resolved_native_runtime(
        runtime, references, bytes_by_id, documents, runtime_cache,
        terminal_registry)
    logical_n = _resolved_current_layer49_document(
        references, bytes_by_id, documents, body["logical_n"],
        L49.N_LOGICAL_SCHEMA, "current native N logical presentation",
        runtime_cache, terminal_registry)
    L58._validate_n_mathematics(logical_n)
    based_ring = _resolved_current_layer49_document(
        references, bytes_by_id, documents, body["based_ring_subject"],
        L37.BASED_RING_IDENTITY_SCHEMA, "current native N based-ring subject",
        runtime_cache, terminal_registry)
    try
        L37._validate_based_ring_identity(based_ring)
    catch error
        _reject("current native N based ring failed exact validation: " *
                sprint(showerror, error))
    end
    subject = _resolved_current_layer49_document(
        references, bytes_by_id, documents, body["subject_record"],
        L58.SUBJECT_RECORD_SCHEMA, "current native N subject record",
        runtime_cache, terminal_registry)
    subject_projection = _validate_current_subject_record(subject)
    receipt = _resolved_current_layer49_document(
        references, bytes_by_id, documents,
        body["subject_admission_receipt"], L58.ADMISSION_RECEIPT_SCHEMA,
        "current native N subject receipt", runtime_cache, terminal_registry)
    receipt_projection = _validate_current_admission_receipt(receipt)
    manifest = _resolved_current_layer49_document(
        references, bytes_by_id, documents,
        body["subject_admission_manifest"], L58.ADMISSION_MANIFEST_SCHEMA,
        "current native N subject manifest", runtime_cache,
        terminal_registry)
    manifest_projection = _validate_current_admission_manifest(manifest)
    L58._same_exact(
        subject_projection["logical_n"], logical_n,
        "current native N subject/logical N")
    L58._same_exact(
        subject_projection["based_ring"], based_ring,
        "current native N subject/based ring")
    L58._same_exact(
        receipt_projection["record_identity"],
        subject_projection["identity"], "current native N receipt target")
    Set(keys(manifest_projection["receipts"])) ==
            Set([receipt["receipt_id"]]) &&
        Set(keys(manifest_projection["records"])) ==
            Set([subject["support_record_id"]]) &&
        isempty(manifest_projection["edges"]) ||
        _reject("current native N manifest is not the exact subject-only closure")
    L58._same_exact(
        manifest_projection["runtime"], subject_projection["runtime"],
        "current native N manifest/subject runtime")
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

function _validate_current_resolved_context_support(
        document, references, bytes_by_id, documents, runtime_cache,
        terminal_registry)
    try
        L58._validate_context_support(document)
    catch error
        _reject("current native context support is invalid: " *
                sprint(showerror, error))
    end
    body = document["body"]
    runtime = _resolved_current_layer49_document(
        references, bytes_by_id, documents, body["runtime_contract"],
        L58.RUNTIME_SCHEMA, "current native context Runtime", runtime_cache,
        terminal_registry)
    _validate_current_resolved_native_runtime(
        runtime, references, bytes_by_id, documents, runtime_cache,
        terminal_registry)
    n_support = _resolved_current_layer49_document(
        references, bytes_by_id, documents, body["native_n_support"],
        L58.N_SUPPORT_SCHEMA, "current native context N support",
        runtime_cache, terminal_registry)
    n_projection = _validate_current_resolved_n_support(
        n_support, references, bytes_by_id, documents, runtime_cache,
        terminal_registry)
    body["runtime_contract"] == n_support["body"]["runtime_contract"] ||
        _reject("current native context and N support use different Runtimes")
    relation = _resolved_current_layer49_document(
        references, bytes_by_id, documents,
        body["context_relation_record"], L58.RELATION_RECORD_SCHEMA,
        "current native context relation record", runtime_cache,
        terminal_registry)
    relation_projection = _validate_current_relation_record(relation)
    context = _resolved_current_layer49_document(
        references, bytes_by_id, documents, body["equivalence_context"],
        L58.EQUIVALENCE_CONTEXT_SCHEMA, "current native equivalence context",
        runtime_cache, terminal_registry)
    _validate_current_equivalence_context(
        context, relation_projection["runtime_components"])
    receipt = _resolved_current_layer49_document(
        references, bytes_by_id, documents,
        body["context_relation_admission_receipt"],
        L58.ADMISSION_RECEIPT_SCHEMA,
        "current native context relation receipt", runtime_cache,
        terminal_registry)
    receipt_projection = _validate_current_admission_receipt(receipt)
    manifest = _resolved_current_layer49_document(
        references, bytes_by_id, documents,
        body["context_admission_manifest"], L58.ADMISSION_MANIFEST_SCHEMA,
        "current native context admission manifest", runtime_cache,
        terminal_registry)
    manifest_projection = _validate_current_admission_manifest(manifest)
    L58._same_exact(
        relation_projection["subject"]["identity"],
        n_projection["subject_projection"]["identity"],
        "current native context N subject")
    L58._same_exact(
        relation_projection["logical_n"], n_projection["logical_n"],
        "current native context logical N")
    L58._same_exact(
        relation_projection["based_ring"], n_projection["based_ring"],
        "current native context based ring")
    L58._same_exact(
        relation_projection["equivalence_context"], context,
        "current native context relation/context")
    L58._same_exact(
        receipt_projection["record_identity"],
        relation_projection["identity"],
        "current native context relation receipt")
    subject_receipt_id = String(n_projection["subject_receipt"]["receipt_id"])
    haskey(manifest_projection["receipts"], subject_receipt_id) ||
        _reject("current native context manifest omits the exact subject receipt")
    haskey(
        manifest_projection["records"],
        String(relation_projection["identity"]["id"])) ||
        _reject("current native context manifest omits the exact relation record")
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

function _validate_current_n_parent_claim(
        document, runtime_identity, subject_record)
    object = _require_keys(
        document, ("schema", "claim_id", "canonical_identity"),
        "current N-parent claim")
    object["schema"] == "scientific-successor-claim-record@v1-candidate" ||
        _reject("current N-parent claim has the wrong document schema")
    claim = L58._identity(
        object["canonical_identity"],
        "autotqft.atlas.claim-record.successor@candidate-v3", "CL",
        "scientific-successor-claim-record-body@v1",
        "current N-parent claim")
    object["claim_id"] == claim["id"] ||
        _reject("current N-parent claim outer address changed")
    subject = _validate_current_subject_record(subject_record)
    L58._same_exact(
        runtime_identity, subject["runtime"],
        "current N-parent claim Atlas runtime")
    body = _require_keys(claim["payload"], (
        "schema", "activation", "runtime_contract", "claim_contract",
        "claim_level", "assertion", "augments", "supersedes",
        "complete_support_accounting", "released_authority",
        "product_authority"), "current N-parent claim body")
    body["activation"] == "release-candidate" &&
        body["claim_contract"] ==
            "successor-nfr-predicate-claims@candidate-v1" &&
        body["claim_level"] == "N" && body["augments"] == Any[] &&
        body["supersedes"] == Any[] &&
        body["complete_support_accounting"] === true &&
        body["released_authority"] === false &&
        body["product_authority"] === false ||
        _reject("current N-parent claim crossed its candidate boundary")
    L58._same_exact(
        L58._identity_reference(
            body["runtime_contract"], "current N-parent runtime"),
        runtime_identity, "current N-parent runtime")
    assertion = _require_keys(body["assertion"], (
        "schema", "claim_key", "value", "primary_artifacts",
        "validity_proposition", "subject_support", "support_dependencies",
        "required_claims", "claim_scope"), "current N-parent assertion")
    assertion["schema"] == "scientific-successor-claim-assertion@v1" ||
        _reject("current N-parent assertion schema changed")
    key = L58._identity_reference(
        assertion["claim_key"], "current N-parent claim key")
    L58._validate_claim_key(key, "N", subject["based_ring"])
    value = _require_keys(
        assertion["value"], ("schema", "value_profile", "exact_value"),
        "current N-parent value")
    value["schema"] == "scientific-successor-claim-exact-value@v1" &&
        value["value_profile"] == "canonical-based-ring-reference@v1" ||
        _reject("current N-parent exact value profile changed")
    L58._same_exact(
        L58._identity_reference(
            value["exact_value"], "current N-parent value"),
        subject["based_ring"], "current N-parent exact based ring")
    primary = assertion["primary_artifacts"]
    primary isa AbstractVector && length(primary) == 1 ||
        _reject("current N-parent primary artifact accounting changed")
    primary_row = _require_keys(
        only(primary), ("schema", "role", "artifact_profile", "artifact"),
        "current N-parent primary artifact")
    primary_row["schema"] ==
            "scientific-successor-claim-primary-artifact@v1" &&
        primary_row["role"] == "subject_coordinates" &&
        primary_row["artifact_profile"] == "n_coordinates" ||
        _reject("current N-parent primary artifact changed profile")
    L58._same_exact(
        L58._identity_reference(
            primary_row["artifact"], "current N-parent logical N"),
        subject["logical_n"], "current N-parent logical N")
    L58._same_exact(
        L58._identity_reference(
            assertion["validity_proposition"], "current N-parent validity"),
        subject["n_validity"], "current N-parent validity proposition")
    record_identity = subject["identity"]
    L58._same_exact(
        L58._identity_reference(
            assertion["subject_support"], "current N-parent subject support"),
        record_identity, "current N-parent subject support")
    assertion["support_dependencies"] ==
            Any[L58._identity_ref(record_identity)] &&
        assertion["required_claims"] == Any[] ||
        _reject("current N-parent support/required-claim accounting changed")
    assertion["claim_scope"] == Dict{String,Any}(
        "schema" => "scientific-successor-claim-scope-boundary@v1",
        "single_valid_presentation_orbit_only" => true,
        "solution_family_exhaustion_computed" => false,
        "solution_set_orbit_partition_computed" => false,
        "global_braiding_enumeration_computed" => false,
        "category_census_completeness_computed" => false) ||
        _reject("current N-parent claim scope changed")
    claim
end

function _validate_current_context_compatibility(
        document, logical_n, native_projection)
    expected = Set((
        "schema", "activation", "authority", "compatibility_scope",
        "context_relation_record", "subject_record", "equivalence_context",
        "context_relation_admission_receipt", "context_admission_manifest",
        L58._NO_AUTHORITY_FIELDS...))
    Set(String.(keys(L58._require_dict(
        document, "current context compatibility input")))) == expected ||
        _reject("current context compatibility input has the wrong field set")
    document["schema"] == L58._CONTEXT_COMPATIBILITY_SCHEMA &&
        document["activation"] == "differential-compatibility-only" &&
        document["authority"] ==
            "exact_atlas_n_context_input_no_new_scientific_authority" &&
        document["compatibility_scope"] == L58._CONTEXT_COMPATIBILITY_SCOPE ||
        _reject("current context compatibility input crossed its boundary")
    _require_false_fields(
        document, L58._NO_AUTHORITY_FIELDS,
        "current context compatibility input")

    subject = _validate_current_subject_record(document["subject_record"])
    relation = _validate_current_relation_record(
        document["context_relation_record"])
    context = _validate_current_equivalence_context(
        document["equivalence_context"], relation["runtime_components"])
    receipt = _validate_current_admission_receipt(
        document["context_relation_admission_receipt"])
    manifest = _validate_current_admission_manifest(
        document["context_admission_manifest"])

    L58._same_exact(
        subject["logical_n"], logical_n,
        "current compatibility logical N")
    L58._same_exact(
        relation["subject"]["identity"], subject["identity"],
        "current compatibility relation/subject")
    L58._same_exact(
        relation["logical_n"], logical_n,
        "current compatibility relation/logical N")
    L58._same_exact(
        relation["equivalence_context"], context,
        "current compatibility relation/context")
    L58._same_exact(
        receipt["record_identity"], relation["identity"],
        "current compatibility relation receipt")
    haskey(manifest["records"], String(subject["identity"]["id"])) &&
        haskey(manifest["records"], String(relation["identity"]["id"])) &&
        haskey(manifest["receipts"], String(receipt["identity"]["id"])) ||
        _reject("current compatibility manifest is not closed over its inputs")

    exact_pairs = (
        (document["subject_record"],
         native_projection["n_projection"]["subject_record"],
         "subject record"),
        (document["context_relation_record"],
         native_projection["relation_record"], "relation record"),
        (document["equivalence_context"],
         native_projection["equivalence_context"], "equivalence context"),
        (document["context_relation_admission_receipt"],
         native_projection["relation_receipt"], "relation receipt"),
        (document["context_admission_manifest"],
         native_projection["admission_manifest"], "admission manifest"),
    )
    for (left, right, label) in exact_pairs
        L58._same_exact(
            left, right, "current native/compatibility " * label)
    end
    Dict{String,Any}(
        "subject" => subject, "relation" => relation,
        "context" => context, "receipt" => receipt,
        "manifest" => manifest,
    )
end

function _validate_current_legacy_compatibility(
        claim, support, semantic_subject, native_projection,
        references, bytes_by_id, documents)
    claim_body = claim["body"]
    level = String(claim_body["level"])
    key_input = L58._expand_complete_envelope_root(
        claim_body["semantic_claim_key_compatibility_root"],
        L58._CLAIM_COMPATIBILITY_SCOPE, references, bytes_by_id, documents)
    L58._validate_compatibility_boundary(
        key_input, L58._CLAIM_KEY_INPUT_SCHEMA,
        ("claim_level", "claim_key"))
    key_input["claim_level"] == level ||
        _reject("current compatibility claim key changed level")
    L58._validate_claim_key(key_input["claim_key"], level, semantic_subject)

    logical_n = native_projection["n_projection"]["logical_n"]
    context_input = L58._expand_complete_envelope_root(
        support["body"]["context_compatibility_root"],
        L58._CONTEXT_COMPATIBILITY_SCOPE,
        references, bytes_by_id, documents)
    _validate_current_context_compatibility(
        context_input, logical_n, native_projection)

    if level == "F"
        n_input = L58._expand_complete_envelope_root(
            claim_body["required_parent_claim"],
            L58._CLAIM_COMPATIBILITY_SCOPE,
            references, bytes_by_id, documents)
        L58._validate_compatibility_boundary(
            n_input, L58._N_PARENT_INPUT_SCHEMA, ("n_claim",))
        subject_record = native_projection["n_projection"]["subject_record"]
        atlas_runtime = native_projection["n_projection"][
            "subject_projection"]["runtime"]
        _validate_current_n_parent_claim(
            n_input["n_claim"], atlas_runtime, subject_record)
    end
    nothing
end

function _validate_current_resolved_claim_validation(
        document, references, bytes_by_id, documents, runtime_cache,
        terminal_registry, active=Set{String}(), validated=Set{String}())
    try
        L58._validate_claim_validation(document)
    catch error
        _reject("current native claim validation is invalid: " *
                sprint(showerror, error))
    end
    validation_id = String(document["claim_validation_id"])
    validation_id in validated && return document
    validation_id in active &&
        _reject("current claim-validation parent graph contains a cycle")
    push!(active, validation_id)
    try
        body = document["body"]
        runtime = _resolved_current_layer49_document(
            references, bytes_by_id, documents, body["runtime_contract"],
            L58.RUNTIME_SCHEMA, "current resolved claim-validation Runtime",
            runtime_cache, terminal_registry)
        _validate_current_resolved_native_runtime(
            runtime, references, bytes_by_id, documents, runtime_cache,
            terminal_registry)
        assurance = _resolved_current_layer49_document(
            references, bytes_by_id, documents, body["c6_assurance"],
            L49.ASSURANCE_SCHEMA, "current resolved C6 assurance",
            runtime_cache, terminal_registry)
        _validate_current_resolved_c6_assurance(
            assurance, references, bytes_by_id, documents, runtime_cache,
            terminal_registry)
        n_support = _resolved_current_layer49_document(
            references, bytes_by_id, documents, body["native_n_support"],
            L58.N_SUPPORT_SCHEMA, "current resolved native N support",
            runtime_cache, terminal_registry)
        n_projection = _validate_current_resolved_n_support(
            n_support, references, bytes_by_id, documents, runtime_cache,
            terminal_registry)
        context_support = _resolved_current_layer49_document(
            references, bytes_by_id, documents,
            body["native_equivalence_context"], L58.CONTEXT_SUPPORT_SCHEMA,
            "current resolved native equivalence context", runtime_cache,
            terminal_registry)
        context_projection = _validate_current_resolved_context_support(
            context_support, references, bytes_by_id, documents,
            runtime_cache, terminal_registry)

        claim = _resolved_current_layer49_document(
            references, bytes_by_id, documents, body["primary_claim"],
            L37.CLAIM_SCHEMA, "current claim-validation primary claim",
            runtime_cache, terminal_registry)
        try
            L37._validate_claim(claim)
        catch error
            _reject("current primary claim failed predecessor validation: " *
                    sprint(showerror, error))
        end
        claim_body = claim["body"]
        support = _resolved_current_layer49_document(
            references, bytes_by_id, documents, claim_body["support_record"],
            L37.SUPPORT_SCHEMA, "current claim-validation primary support",
            runtime_cache, terminal_registry)
        try
            L37._validate_support(support)
        catch error
            _reject("current primary support failed predecessor validation: " *
                    sprint(showerror, error))
        end
        semantic_subject_document = _resolved_current_layer49_document(
            references, bytes_by_id, documents, body["semantic_subject"],
            L37.SEMANTIC_SUBJECT_SCHEMA,
            "current claim-validation semantic subject", runtime_cache,
            terminal_registry)
        subject_body = try
            L37._validate_semantic_subject(semantic_subject_document)["body"]
        catch error
            _reject("current semantic subject failed predecessor validation: " *
                    sprint(showerror, error))
        end
        _resolved_current_layer49_document(
            references, bytes_by_id, documents,
            subject_body["based_ring_identity"],
            L37.BASED_RING_IDENTITY_SCHEMA,
            "current claim-validation semantic based ring", runtime_cache,
            terminal_registry)
        semantic_subject = try
            L37._reconstruct_semantic_subject(
                semantic_subject_document, documents)
        catch error
            _reject("current semantic subject SP2 reconstruction failed: " *
                    sprint(showerror, error))
        end

        assurance_body = assurance["body"]
        level = String(assurance_body["level"])
        route = String(assurance_body["route"])
        level == body["level"] && route == body["route"] &&
            claim_body["level"] == level ||
            _reject("current claim validation changed its assured route or level")
        runtime_reference = L58._reference_for_document(
            runtime, "runtime_id", L58.RUNTIME_SCHEMA)
        n_reference = L58._reference_for_document(
            n_support, "n_support_id", L58.N_SUPPORT_SCHEMA)
        context_reference = L58._reference_for_document(
            context_support, "context_support_id", L58.CONTEXT_SUPPORT_SCHEMA)
        body["runtime_contract"] == n_support["body"]["runtime_contract"] &&
            body["runtime_contract"] ==
                context_support["body"]["runtime_contract"] &&
            context_support["body"]["native_n_support"] == n_reference ||
            _reject(
                "current claim validation changed native Runtime/N/context parentage")
        runtime["body"]["base_assurance_runtime_contract"] ==
            assurance_body["assurance_runtime"] ||
            _reject("current native Runtime names another assurance Runtime")
        assurance_body["primary_claim"] == body["primary_claim"] &&
            assurance_body["semantic_subject"] == body["semantic_subject"] ||
            _reject("current claim validation changed its assured claim or subject")
        L58._logical_coordinate(assurance_body, "N") ==
            n_support["body"]["logical_n"] ||
            _reject("current claim validation changed the assured logical N")
        L58._same_exact(
            n_projection["based_ring"],
            semantic_subject["payload"]["based_ring_identity"],
            "current claim-validation based ring")

        try
            _validate_current_legacy_compatibility(
                claim, support, semantic_subject, context_projection,
                references, bytes_by_id, documents)
        catch error
            _reject("current claim legacy-compatibility replay failed: " *
                    sprint(showerror, error))
        end

        fusion_reference = nothing
        if level == "F"
            body["fusion_claim_validation"] === nothing ||
                _reject("current F claim validation acquired a fusion parent")
        else
            fusion = _resolved_current_layer49_document(
                references, bytes_by_id, documents,
                body["fusion_claim_validation"], L58.CLAIM_VALIDATION_SCHEMA,
                "current resolved R-to-F claim-validation parent",
                runtime_cache, terminal_registry)
            _validate_current_resolved_claim_validation(
                fusion, references, bytes_by_id, documents, runtime_cache,
                terminal_registry, active, validated)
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
                _reject("current R claim validation changed its exact F parent chain")
            fusion_reference = L58._reference_for_document(
                fusion, "claim_validation_id", L58.CLAIM_VALIDATION_SCHEMA)
        end

        expected_body = Dict{String,Any}(
            "activation" => "proposal-only",
            "authority" => L58._CLAIM_VALIDATION_AUTHORITY,
            "route" => route,
            "level" => level,
            "claim_validation_profile" => level == "F" ?
                "fusion-category-assured-native-context-validated@candidate-v1" :
                "braided-fusion-category-assured-native-context-validated@candidate-v1",
            "runtime_contract" => runtime_reference,
            "c6_assurance" => L58._reference_for_document(
                assurance, "assurance_id", L49.ASSURANCE_SCHEMA),
            "primary_claim" => L58._reference_for_document(
                claim, "claim_id", L37.CLAIM_SCHEMA),
            "semantic_subject" => L58._reference_for_document(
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
        L58._same_exact(
            body, expected_body,
            "current resolved native claim-validation reconstruction")
        push!(validated, validation_id)
    finally
        delete!(active, validation_id)
    end
    document
end

function _validate_current_layer58_joins(
        references, bytes_by_id, documents, terminal_registry)
    runtime_cache = Dict{String,Any}()
    native_instance = _current_layer49_runtime_instance!(
        runtime_cache, L58.RUNTIME_SCHEMA, references, bytes_by_id,
        documents, terminal_registry)
    assurance_instance = _current_layer49_runtime_instance!(
        runtime_cache, L49.ASSURANCE_RUNTIME_SCHEMA, references, bytes_by_id,
        documents, terminal_registry)
    native_instance.document["body"][
        "base_assurance_runtime_contract"] == assurance_instance.reference ||
        _reject("current native Runtime changed its exact assurance predecessor")

    new_documents = Any[
        document for document in values(documents)
        if document isa AbstractDict &&
           get(document, "schema", nothing) in L58._NEW_SCHEMAS]
    runtimes = Any[document for document in new_documents
                   if document["schema"] == L58.RUNTIME_SCHEMA]
    n_supports = Any[document for document in new_documents
                     if document["schema"] == L58.N_SUPPORT_SCHEMA]
    contexts = Any[document for document in new_documents
                   if document["schema"] == L58.CONTEXT_SUPPORT_SCHEMA]
    validations = Any[document for document in new_documents
                      if document["schema"] == L58.CLAIM_VALIDATION_SCHEMA]
    length(runtimes) == 1 && length(n_supports) == 2 &&
        length(contexts) == 2 && length(validations) == 4 ||
        _reject(
            "current Layer58 graph changed its Runtime/N/context/claim surface")
    runtime = only(runtimes)
    _validate_current_resolved_native_runtime(
        runtime, references, bytes_by_id, documents, runtime_cache,
        terminal_registry)
    runtime_reference = L58._reference_for_document(
        runtime, "runtime_id", L58.RUNTIME_SCHEMA)
    runtime_reference == native_instance.reference ||
        _reject("current Layer58 selected another native Runtime reference")
    for support in n_supports
        support["body"]["runtime_contract"] == runtime_reference ||
            _reject("current native N support selected another Runtime")
        _validate_current_resolved_n_support(
            support, references, bytes_by_id, documents, runtime_cache,
            terminal_registry)
    end
    for context in contexts
        context["body"]["runtime_contract"] == runtime_reference ||
            _reject("current native context selected another Runtime")
        _validate_current_resolved_context_support(
            context, references, bytes_by_id, documents, runtime_cache,
            terminal_registry)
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
            _reject("current Layer58 repeats a route/level claim validation")
        by_key[key] = document
        push!(consumed_n, String(body["native_n_support"]["artifact_id"]))
        push!(
            consumed_context,
            String(body["native_equivalence_context"]["artifact_id"]))
        _validate_current_resolved_claim_validation(
            document, references, bytes_by_id, documents, runtime_cache,
            terminal_registry, active, validated)
    end
    expected_keys = Set((
        ("scalar_category", "F"), ("scalar_category", "R"),
        ("a1_symmetry", "F"), ("a1_symmetry", "R")))
    Set(keys(by_key)) == expected_keys ||
        _reject("current Layer58 changed its complete route/level surface")
    for route in ("scalar_category", "a1_symmetry")
        fusion = by_key[(route, "F")]["body"]
        braided = by_key[(route, "R")]["body"]
        fusion["native_n_support"] == braided["native_n_support"] &&
            fusion["native_equivalence_context"] ==
                braided["native_equivalence_context"] ||
            _reject("current F/R native support differs within one route")
    end
    Set(String(document["n_support_id"]) for document in n_supports) ==
        consumed_n || _reject("a current native N support is unconsumed")
    Set(String(document["context_support_id"]) for document in contexts) ==
        consumed_context ||
        _reject("a current native context support is unconsumed")
    nothing
end

function _validate_current_resolved_admission_runtime(
        document, references, bytes_by_id, documents, runtime_cache,
        terminal_registry)
    instance = _current_layer49_runtime_instance!(
        runtime_cache, L62.RUNTIME_SCHEMA, references, bytes_by_id,
        documents, terminal_registry)
    document == instance.document ||
        _reject("current candidate-admission join selected another Runtime")
    instance.document
end

function _validate_current_resolved_admission_assurance(
        document, references, bytes_by_id, documents, runtime_cache,
        terminal_registry, active=Set{String}(), validated=Set{String}(),
        native_active=Set{String}(), native_validated=Set{String}())
    try
        L62._validate_assurance(document)
    catch error
        _reject("current candidate-admission assurance is invalid: " *
                sprint(showerror, error))
    end
    assurance_id = String(document["assurance_id"])
    assurance_id in validated && return document
    assurance_id in active &&
        _reject("current candidate-admission assurance graph contains a cycle")
    push!(active, assurance_id)
    try
        body = document["body"]
        runtime = _resolved_current_layer49_document(
            references, bytes_by_id, documents, body["runtime_contract"],
            L62.RUNTIME_SCHEMA, "current candidate-admission assurance Runtime",
            runtime_cache, terminal_registry)
        _validate_current_resolved_admission_runtime(
            runtime, references, bytes_by_id, documents, runtime_cache,
            terminal_registry)
        target = _resolved_current_layer49_document(
            references, bytes_by_id, documents, body["target_validation"],
            L58.CLAIM_VALIDATION_SCHEMA,
            "current candidate-admission assurance target", runtime_cache,
            terminal_registry)
        _validate_current_resolved_claim_validation(
            target, references, bytes_by_id, documents, runtime_cache,
            terminal_registry, native_active, native_validated)
        fusion = nothing
        if body["fusion_admission_assurance"] !== nothing
            fusion = _resolved_current_layer49_document(
                references, bytes_by_id, documents,
                body["fusion_admission_assurance"], L62.ASSURANCE_SCHEMA,
                "current candidate-admission F assurance", runtime_cache,
                terminal_registry)
            _validate_current_resolved_admission_assurance(
                fusion, references, bytes_by_id, documents, runtime_cache,
                terminal_registry, active, validated, native_active,
                native_validated)
        end
        _copy_exact(body) ==
            L62._expected_assurance_body(runtime, target, fusion) ||
            _reject(
                "current candidate-admission assurance differs from exact joins")
        push!(validated, assurance_id)
    finally
        delete!(active, assurance_id)
    end
    document
end

function _validate_current_resolved_admission_receipt(
        document, references, bytes_by_id, documents, runtime_cache,
        terminal_registry, active=Set{String}(), validated=Set{String}(),
        assurance_active=Set{String}(),
        assurance_validated=Set{String}(),
        native_active=Set{String}(), native_validated=Set{String}())
    try
        L62._validate_admission_receipt(document)
    catch error
        _reject("current candidate-admission receipt is invalid: " *
                sprint(showerror, error))
    end
    receipt_id = String(document["receipt_id"])
    receipt_id in validated && return document
    receipt_id in active &&
        _reject("current candidate-admission receipt graph contains a cycle")
    push!(active, receipt_id)
    try
        body = document["body"]
        runtime = _resolved_current_layer49_document(
            references, bytes_by_id, documents, body["runtime_contract"],
            L62.RUNTIME_SCHEMA, "current candidate-admission receipt Runtime",
            runtime_cache, terminal_registry)
        target = _resolved_current_layer49_document(
            references, bytes_by_id, documents, body["target_validation"],
            L58.CLAIM_VALIDATION_SCHEMA,
            "current candidate-admission receipt target", runtime_cache,
            terminal_registry)
        assurance = _resolved_current_layer49_document(
            references, bytes_by_id, documents, body["admission_assurance"],
            L62.ASSURANCE_SCHEMA,
            "current candidate-admission receipt assurance", runtime_cache,
            terminal_registry)
        fusion = nothing
        if body["fusion_admission_receipt"] !== nothing
            fusion = _resolved_current_layer49_document(
                references, bytes_by_id, documents,
                body["fusion_admission_receipt"],
                L62.ADMISSION_RECEIPT_SCHEMA,
                "current candidate-admission F receipt", runtime_cache,
                terminal_registry)
        end
        _copy_exact(body) == L62._expected_admission_receipt_body(
            runtime, target, assurance, fusion) ||
            _reject(
                "current candidate-admission receipt differs from exact joins")
        _validate_current_resolved_admission_assurance(
            assurance, references, bytes_by_id, documents, runtime_cache,
            terminal_registry, assurance_active, assurance_validated,
            native_active, native_validated)
        if fusion !== nothing
            _validate_current_resolved_admission_receipt(
                fusion, references, bytes_by_id, documents, runtime_cache,
                terminal_registry, active, validated, assurance_active,
                assurance_validated, native_active, native_validated)
        end
        push!(validated, receipt_id)
    finally
        delete!(active, receipt_id)
    end
    document
end

function _validate_current_layer62_joins(
        references, bytes_by_id, documents, terminal_registry)
    runtime_cache = Dict{String,Any}()
    admission_instance = _current_layer49_runtime_instance!(
        runtime_cache, L62.RUNTIME_SCHEMA, references, bytes_by_id,
        documents, terminal_registry)
    native_instance = _current_layer49_runtime_instance!(
        runtime_cache, L58.RUNTIME_SCHEMA, references, bytes_by_id,
        documents, terminal_registry)
    admission_instance.document["body"]["base_native_runtime_contract"] ==
        native_instance.reference ||
        _reject(
            "current candidate-admission Runtime changed its native predecessor")

    new_documents = Any[
        document for document in values(documents)
        if document isa AbstractDict &&
           get(document, "schema", nothing) in L62._NEW_SCHEMAS]
    runtimes = Any[document for document in new_documents
                   if document["schema"] == L62.RUNTIME_SCHEMA]
    assurances = Any[document for document in new_documents
                     if document["schema"] == L62.ASSURANCE_SCHEMA]
    receipts = Any[document for document in new_documents
                   if document["schema"] == L62.ADMISSION_RECEIPT_SCHEMA]
    manifests = Any[document for document in new_documents
                    if document["schema"] == L62.ADMISSION_MANIFEST_SCHEMA]
    length(runtimes) == 1 && length(assurances) == 4 &&
        length(receipts) == 4 && isempty(manifests) ||
        _reject(
            "current Layer62 changed its Runtime/assurance/receipt/manifest surface")
    only(runtimes) == admission_instance.document ||
        _reject("current Layer62 selected another candidate-admission Runtime")
    _validate_current_resolved_admission_runtime(
        admission_instance.document, references, bytes_by_id, documents,
        runtime_cache, terminal_registry)
    runtime_reference = admission_instance.reference

    assurance_by_key = Dict{Tuple{String,String},Any}()
    receipt_by_key = Dict{Tuple{String,String},Any}()
    for assurance in assurances
        try
            L62._validate_assurance(assurance)
        catch error
            _reject("current Layer62 assurance failed exact validation: " *
                    sprint(showerror, error))
        end
        body = assurance["body"]
        key = (String(body["route"]), String(body["level"]))
        haskey(assurance_by_key, key) &&
            _reject("current Layer62 repeats an admission assurance")
        assurance_by_key[key] = assurance
    end
    expected_keys = Set((
        ("scalar_category", "F"), ("scalar_category", "R"),
        ("a1_symmetry", "F"), ("a1_symmetry", "R")))
    Set(keys(assurance_by_key)) == expected_keys ||
        _reject("current Layer62 changed its complete assurance surface")

    receipt_active = Set{String}()
    receipt_validated = Set{String}()
    assurance_active = Set{String}()
    assurance_validated = Set{String}()
    native_active = Set{String}()
    native_validated = Set{String}()
    for receipt in receipts
        try
            L62._validate_admission_receipt(receipt)
        catch error
            _reject("current Layer62 receipt failed exact validation: " *
                    sprint(showerror, error))
        end
        body = receipt["body"]
        key = (String(body["route"]), String(body["level"]))
        haskey(receipt_by_key, key) &&
            _reject("current Layer62 repeats an admission receipt")
        receipt_by_key[key] = receipt
        body["runtime_contract"] == runtime_reference ||
            _reject("current candidate-admission receipt selected another Runtime")
        assurance = assurance_by_key[key]
        body["admission_assurance"] == L62._reference_for_document(
            assurance, "assurance_id", L62.ASSURANCE_SCHEMA) ||
            _reject(
                "current candidate-admission receipt selected another assurance")
        _validate_current_resolved_admission_receipt(
            receipt, references, bytes_by_id, documents, runtime_cache,
            terminal_registry, receipt_active, receipt_validated,
            assurance_active, assurance_validated, native_active,
            native_validated)
    end
    Set(keys(receipt_by_key)) == expected_keys ||
        _reject("current Layer62 changed its complete receipt surface")
    for route in ("scalar_category", "a1_symmetry")
        fusion_assurance = assurance_by_key[(route, "F")]
        braided_assurance = assurance_by_key[(route, "R")]
        fusion_receipt = receipt_by_key[(route, "F")]
        braided_receipt = receipt_by_key[(route, "R")]
        braided_assurance["body"]["fusion_admission_assurance"] ==
            L62._reference_for_document(
                fusion_assurance, "assurance_id", L62.ASSURANCE_SCHEMA) &&
            braided_receipt["body"]["fusion_admission_receipt"] ==
                L62._reference_for_document(
                    fusion_receipt, "receipt_id",
                    L62.ADMISSION_RECEIPT_SCHEMA) ||
            _reject("current Layer62 changed an F-to-R admission edge")
    end
    nothing
end

function _validate_current_resolved_membership_runtime(
        document, references, bytes_by_id, documents, runtime_cache,
        terminal_registry)
    instance = _current_layer49_runtime_instance!(
        runtime_cache, L66.RUNTIME_SCHEMA, references, bytes_by_id,
        documents, terminal_registry)
    document == instance.document ||
        _reject("current category-membership join selected another Runtime")
    instance.document
end

function _validate_current_predecessor_admission(
        admission, references, bytes_by_id, documents, runtime_cache,
        terminal_registry, admission_active, admission_validated,
        admission_assurance_active, admission_assurance_validated,
        native_active, native_validated)
    admission_id = String(admission["receipt_id"])
    admission_id in admission_validated && return admission
    try
        _validate_current_resolved_admission_receipt(
            admission, references, bytes_by_id, documents, runtime_cache,
            terminal_registry, admission_active, admission_validated,
            admission_assurance_active, admission_assurance_validated,
            native_active, native_validated)
    catch error
        _reject("current category-membership predecessor admission failed: " *
                sprint(showerror, error))
    end
    admission
end

function _validate_current_membership_inputs(
        admission, references, bytes_by_id, documents, runtime_cache,
        terminal_registry, admission_active, admission_validated,
        admission_assurance_active, admission_assurance_validated,
        native_active, native_validated)
    _validate_current_predecessor_admission(
        admission, references, bytes_by_id, documents, runtime_cache,
        terminal_registry, admission_active, admission_validated,
        admission_assurance_active, admission_assurance_validated,
        native_active, native_validated)
    admission_body = admission["body"]
    target = _resolved_current_layer49_document(
        references, bytes_by_id, documents,
        admission_body["target_validation"], L58.CLAIM_VALIDATION_SCHEMA,
        "current category-membership target validation", runtime_cache,
        terminal_registry)
    target_body = target["body"]
    target_body["level"] == admission_body["level"] &&
        target_body["route"] == admission_body["route"] ||
        _reject("current category membership admission changed its native target")
    semantic = _resolved_current_layer49_document(
        references, bytes_by_id, documents, target_body["semantic_subject"],
        L37.SEMANTIC_SUBJECT_SCHEMA,
        "current category-membership semantic subject", runtime_cache,
        terminal_registry)
    semantic_body = try
        L37._validate_semantic_subject(semantic)["body"]
    catch error
        _reject("current category-membership semantic subject failed: " *
                sprint(showerror, error))
    end
    _resolved_current_layer49_document(
        references, bytes_by_id, documents,
        semantic_body["based_ring_identity"], L37.BASED_RING_IDENTITY_SCHEMA,
        "current category-membership semantic based ring", runtime_cache,
        terminal_registry)
    identity = try
        L37._reconstruct_semantic_subject(semantic, documents)
    catch error
        _reject("current category-membership SP2 reconstruction failed: " *
                sprint(showerror, error))
    end
    try
        L66._validate_category_identity(identity, String(target_body["level"]))
    catch error
        _reject("current category-membership identity failed exact validation: " *
                sprint(showerror, error))
    end
    target, semantic, identity
end

function _validate_current_resolved_membership_assurance(
        document, references, bytes_by_id, documents, runtime_cache,
        terminal_registry, active=Set{String}(), validated=Set{String}(),
        admission_active=Set{String}(), admission_validated=Set{String}(),
        admission_assurance_active=Set{String}(),
        admission_assurance_validated=Set{String}(),
        native_active=Set{String}(), native_validated=Set{String}())
    try
        L66._validate_assurance(document)
    catch error
        _reject("current category-membership assurance is invalid: " *
                sprint(showerror, error))
    end
    assurance_id = String(document["assurance_id"])
    assurance_id in validated && return document
    assurance_id in active &&
        _reject("current category-membership assurance graph contains a cycle")
    push!(active, assurance_id)
    try
        body = document["body"]
        runtime = _resolved_current_layer49_document(
            references, bytes_by_id, documents, body["runtime_contract"],
            L66.RUNTIME_SCHEMA, "current category-membership assurance Runtime",
            runtime_cache, terminal_registry)
        _validate_current_resolved_membership_runtime(
            runtime, references, bytes_by_id, documents, runtime_cache,
            terminal_registry)
        admission = _resolved_current_layer49_document(
            references, bytes_by_id, documents,
            body["candidate_admission_receipt"],
            L62.ADMISSION_RECEIPT_SCHEMA,
            "current category-membership candidate admission", runtime_cache,
            terminal_registry)
        target, semantic, identity = _validate_current_membership_inputs(
            admission, references, bytes_by_id, documents, runtime_cache,
            terminal_registry, admission_active, admission_validated,
            admission_assurance_active, admission_assurance_validated,
            native_active, native_validated)
        fusion = nothing
        if body["fusion_membership_assurance"] !== nothing
            fusion = _resolved_current_layer49_document(
                references, bytes_by_id, documents,
                body["fusion_membership_assurance"], L66.ASSURANCE_SCHEMA,
                "current category-membership F assurance", runtime_cache,
                terminal_registry)
            _validate_current_resolved_membership_assurance(
                fusion, references, bytes_by_id, documents, runtime_cache,
                terminal_registry, active, validated, admission_active,
                admission_validated, admission_assurance_active,
                admission_assurance_validated, native_active,
                native_validated)
        end
        _copy_exact(body) == L66._expected_assurance_body(
            runtime, admission, target, semantic, identity, fusion) ||
            _reject(
                "current category-membership assurance differs from exact joins")
        push!(validated, assurance_id)
    finally
        delete!(active, assurance_id)
    end
    document
end

function _validate_current_resolved_membership_receipt(
        document, references, bytes_by_id, documents, runtime_cache,
        terminal_registry, active=Set{String}(), validated=Set{String}(),
        assurance_active=Set{String}(), assurance_validated=Set{String}(),
        admission_active=Set{String}(), admission_validated=Set{String}(),
        admission_assurance_active=Set{String}(),
        admission_assurance_validated=Set{String}(),
        native_active=Set{String}(), native_validated=Set{String}())
    try
        L66._validate_membership_receipt(document)
    catch error
        _reject("current category-membership receipt is invalid: " *
                sprint(showerror, error))
    end
    receipt_id = String(document["receipt_id"])
    receipt_id in validated && return document
    receipt_id in active &&
        _reject("current category-membership receipt graph contains a cycle")
    push!(active, receipt_id)
    try
        body = document["body"]
        runtime = _resolved_current_layer49_document(
            references, bytes_by_id, documents, body["runtime_contract"],
            L66.RUNTIME_SCHEMA, "current category-membership receipt Runtime",
            runtime_cache, terminal_registry)
        _validate_current_resolved_membership_runtime(
            runtime, references, bytes_by_id, documents, runtime_cache,
            terminal_registry)
        admission = _resolved_current_layer49_document(
            references, bytes_by_id, documents,
            body["candidate_admission_receipt"],
            L62.ADMISSION_RECEIPT_SCHEMA,
            "current category-membership receipt admission", runtime_cache,
            terminal_registry)
        assurance = _resolved_current_layer49_document(
            references, bytes_by_id, documents, body["membership_assurance"],
            L66.ASSURANCE_SCHEMA,
            "current category-membership receipt assurance", runtime_cache,
            terminal_registry)
        fusion = nothing
        if body["fusion_membership_receipt"] !== nothing
            fusion = _resolved_current_layer49_document(
                references, bytes_by_id, documents,
                body["fusion_membership_receipt"],
                L66.MEMBERSHIP_RECEIPT_SCHEMA,
                "current category-membership F receipt", runtime_cache,
                terminal_registry)
            _validate_current_resolved_membership_receipt(
                fusion, references, bytes_by_id, documents, runtime_cache,
                terminal_registry, active, validated, assurance_active,
                assurance_validated, admission_active, admission_validated,
                admission_assurance_active, admission_assurance_validated,
                native_active, native_validated)
        end
        _copy_exact(body) == L66._expected_membership_receipt_body(
            runtime, admission, assurance, fusion) ||
            _reject(
                "current category-membership receipt differs from exact joins")
        _validate_current_resolved_membership_assurance(
            assurance, references, bytes_by_id, documents, runtime_cache,
            terminal_registry, assurance_active, assurance_validated,
            admission_active, admission_validated,
            admission_assurance_active, admission_assurance_validated,
            native_active, native_validated)
        push!(validated, receipt_id)
    finally
        delete!(active, receipt_id)
    end
    document
end

function _validate_current_resolved_membership_manifest(
        document, references, bytes_by_id, documents, runtime_cache,
        terminal_registry, receipt_active=Set{String}(),
        receipt_validated=Set{String}(), assurance_active=Set{String}(),
        assurance_validated=Set{String}(), admission_active=Set{String}(),
        admission_validated=Set{String}(),
        admission_assurance_active=Set{String}(),
        admission_assurance_validated=Set{String}(),
        native_active=Set{String}(), native_validated=Set{String}())
    try
        L66._validate_membership_manifest(document)
    catch error
        _reject("current category-membership manifest is invalid: " *
                sprint(showerror, error))
    end
    body = document["body"]
    runtime = _resolved_current_layer49_document(
        references, bytes_by_id, documents, body["runtime_contract"],
        L66.RUNTIME_SCHEMA, "current category-membership manifest Runtime",
        runtime_cache, terminal_registry)
    _validate_current_resolved_membership_runtime(
        runtime, references, bytes_by_id, documents, runtime_cache,
        terminal_registry)
    receipts = Any[_resolved_current_layer49_document(
        references, bytes_by_id, documents, row["receipt"],
        L66.MEMBERSHIP_RECEIPT_SCHEMA,
        "current category-membership manifest " *
            String(row["level"]) * " receipt",
        runtime_cache, terminal_registry)
        for row in body["memberships"]]
    for receipt in receipts
        try
            L66._validate_membership_receipt(receipt)
        catch error
            _reject("current manifest receipt failed exact validation: " *
                    sprint(showerror, error))
        end
    end
    levels = String[receipt["body"]["level"] for receipt in receipts]
    levels == (length(receipts) == 1 ? ["F"] : ["F", "R"]) ||
        _reject("current category-membership manifest changed F/R ordering")
    runtime_reference = L66._reference_for_document(
        runtime, "runtime_id", L66.RUNTIME_SCHEMA)
    all(receipt ->
            receipt["body"]["route"] == body["route"] &&
            receipt["body"]["runtime_contract"] == runtime_reference,
        receipts) ||
        _reject("current category-membership manifest crossed route/Runtime")
    expected_memberships = Any[Dict{String,Any}(
        "level" => receipt["body"]["level"],
        "receipt" => L66._reference_for_document(
            receipt, "receipt_id", L66.MEMBERSHIP_RECEIPT_SCHEMA),
        "candidate_admission_receipt" =>
            _copy_exact(receipt["body"]["candidate_admission_receipt"]),
        "category_identity" =>
            _copy_exact(receipt["body"]["category_identity"]),
    ) for receipt in receipts]
    body["memberships"] == expected_memberships ||
        _reject(
            "current category-membership manifest differs from exact receipt joins")
    if length(receipts) == 2
        receipts[2]["body"]["fusion_membership_receipt"] ==
            L66._reference_for_document(
                receipts[1], "receipt_id", L66.MEMBERSHIP_RECEIPT_SCHEMA) ||
            _reject("current category-membership manifest changed the F-to-R edge")
        L66._same_identity(
            L66._expected_f_parent_identity(
                receipts[2]["body"]["category_identity"]),
            receipts[1]["body"]["category_identity"],
            "current category-membership manifest projected F parent")
    end
    _validate_current_resolved_membership_receipt(
        receipts[end], references, bytes_by_id, documents, runtime_cache,
        terminal_registry, receipt_active, receipt_validated,
        assurance_active, assurance_validated, admission_active,
        admission_validated, admission_assurance_active,
        admission_assurance_validated, native_active, native_validated)
    document
end

function _validate_current_layer66_joins(
        references, bytes_by_id, documents, terminal_registry)
    runtime_cache = Dict{String,Any}()
    membership_instance = _current_layer49_runtime_instance!(
        runtime_cache, L66.RUNTIME_SCHEMA, references, bytes_by_id,
        documents, terminal_registry)
    admission_instance = _current_layer49_runtime_instance!(
        runtime_cache, L62.RUNTIME_SCHEMA, references, bytes_by_id,
        documents, terminal_registry)
    membership_instance.document["body"][
        "base_candidate_admission_runtime"] == admission_instance.reference ||
        _reject(
            "current category-membership Runtime changed its admission predecessor")

    new_documents = Any[
        document for document in values(documents)
        if document isa AbstractDict &&
           get(document, "schema", nothing) in L66._NEW_SCHEMAS]
    runtimes = Any[document for document in new_documents
                   if document["schema"] == L66.RUNTIME_SCHEMA]
    assurances = Any[document for document in new_documents
                     if document["schema"] == L66.ASSURANCE_SCHEMA]
    receipts = Any[document for document in new_documents
                   if document["schema"] == L66.MEMBERSHIP_RECEIPT_SCHEMA]
    manifests = Any[document for document in new_documents
                    if document["schema"] == L66.MEMBERSHIP_MANIFEST_SCHEMA]
    length(runtimes) == 1 && length(assurances) == 4 &&
        length(receipts) == 4 && length(manifests) == 4 ||
        _reject(
            "current Layer66 changed its Runtime/assurance/receipt/manifest surface")
    only(runtimes) == membership_instance.document ||
        _reject("current Layer66 selected another category-membership Runtime")
    _validate_current_resolved_membership_runtime(
        membership_instance.document, references, bytes_by_id, documents,
        runtime_cache, terminal_registry)
    runtime_reference = membership_instance.reference

    assurance_by_key = Dict{Tuple{String,String},Any}()
    receipt_by_key = Dict{Tuple{String,String},Any}()
    manifest_by_key = Dict{Tuple{String,Int},Any}()
    for assurance in assurances
        L66._validate_assurance(assurance)
        body = assurance["body"]
        key = (String(body["route"]), String(body["level"]))
        haskey(assurance_by_key, key) &&
            _reject("current Layer66 repeats a category-membership assurance")
        assurance_by_key[key] = assurance
    end
    for receipt in receipts
        L66._validate_membership_receipt(receipt)
        body = receipt["body"]
        key = (String(body["route"]), String(body["level"]))
        haskey(receipt_by_key, key) &&
            _reject("current Layer66 repeats a category-membership receipt")
        receipt_by_key[key] = receipt
    end
    for manifest in manifests
        L66._validate_membership_manifest(manifest)
        body = manifest["body"]
        key = (String(body["route"]), Int(body["membership_count"]))
        haskey(manifest_by_key, key) &&
            _reject("current Layer66 repeats a category-membership manifest")
        manifest_by_key[key] = manifest
    end
    expected_route_levels = Set((
        ("scalar_category", "F"), ("scalar_category", "R"),
        ("a1_symmetry", "F"), ("a1_symmetry", "R")))
    expected_manifests = Set((
        ("scalar_category", 1), ("scalar_category", 2),
        ("a1_symmetry", 1), ("a1_symmetry", 2)))
    Set(keys(assurance_by_key)) == expected_route_levels &&
        Set(keys(receipt_by_key)) == expected_route_levels &&
        Set(keys(manifest_by_key)) == expected_manifests ||
        _reject("current Layer66 changed its complete membership surface")

    receipt_active = Set{String}()
    receipt_validated = Set{String}()
    assurance_active = Set{String}()
    assurance_validated = Set{String}()
    admission_active = Set{String}()
    admission_validated = Set{String}()
    admission_assurance_active = Set{String}()
    admission_assurance_validated = Set{String}()
    native_active = Set{String}()
    native_validated = Set{String}()
    for route in ("scalar_category", "a1_symmetry")
        fusion_assurance = assurance_by_key[(route, "F")]
        braided_assurance = assurance_by_key[(route, "R")]
        fusion_receipt = receipt_by_key[(route, "F")]
        braided_receipt = receipt_by_key[(route, "R")]
        for (assurance, receipt) in (
                (fusion_assurance, fusion_receipt),
                (braided_assurance, braided_receipt))
            receipt["body"]["runtime_contract"] == runtime_reference &&
                receipt["body"]["membership_assurance"] ==
                    L66._reference_for_document(
                        assurance, "assurance_id", L66.ASSURANCE_SCHEMA) ||
                _reject(
                    "current membership receipt selected another Runtime/assurance")
        end
        braided_assurance["body"]["fusion_membership_assurance"] ==
            L66._reference_for_document(
                fusion_assurance, "assurance_id", L66.ASSURANCE_SCHEMA) &&
            braided_receipt["body"]["fusion_membership_receipt"] ==
                L66._reference_for_document(
                    fusion_receipt, "receipt_id",
                    L66.MEMBERSHIP_RECEIPT_SCHEMA) ||
            _reject("current Layer66 changed an F-to-R membership edge")
        L66._same_identity(
            L66._expected_f_parent_identity(
                braided_receipt["body"]["category_identity"]),
            fusion_receipt["body"]["category_identity"],
            "current Layer66 route R-to-F identity projection")
        _validate_current_resolved_membership_manifest(
            manifest_by_key[(route, 1)], references, bytes_by_id, documents,
            runtime_cache, terminal_registry, receipt_active,
            receipt_validated, assurance_active, assurance_validated,
            admission_active, admission_validated,
            admission_assurance_active, admission_assurance_validated,
            native_active, native_validated)
        _validate_current_resolved_membership_manifest(
            manifest_by_key[(route, 2)], references, bytes_by_id, documents,
            runtime_cache, terminal_registry, receipt_active,
            receipt_validated, assurance_active, assurance_validated,
            admission_active, admission_validated,
            admission_assurance_active, admission_assurance_validated,
            native_active, native_validated)
    end
    length(receipt_validated) == 4 && length(assurance_validated) == 4 &&
        length(admission_validated) == 4 ||
        _reject(
            "current Layer66 failed complete receipt/assurance/admission consumption")
    nothing
end

function _validate_current_resolved_independent_c7_runtime(
        document, references, bytes_by_id, documents, runtime_cache,
        terminal_registry)
    instance = _current_layer49_runtime_instance!(
        runtime_cache, L70.RUNTIME_SCHEMA, references, bytes_by_id,
        documents, terminal_registry)
    document == instance.document ||
        _reject("current independent-C7 join selected another Runtime")
    instance.document
end

function _validate_current_resolved_independent_c7_implementation(
        document, references, bytes_by_id,
        validated=Set{String}())
    try
        L70._validate_resolved_implementation(
            document, references, bytes_by_id, validated)
    catch error
        _reject("current independent-C7 implementation closure failed: " *
                sprint(showerror, error))
    end
    document
end

function _fresh_current_membership_state()
    (
        receipt_active=Set{String}(), receipt_validated=Set{String}(),
        assurance_active=Set{String}(), assurance_validated=Set{String}(),
        admission_active=Set{String}(), admission_validated=Set{String}(),
        admission_assurance_active=Set{String}(),
        admission_assurance_validated=Set{String}(),
        native_active=Set{String}(), native_validated=Set{String}(),
    )
end

function _validate_current_independent_c7_membership_inputs(
        receipt, references, bytes_by_id, documents, runtime_cache,
        terminal_registry, state)
    try
        _validate_current_resolved_membership_receipt(
            receipt, references, bytes_by_id, documents, runtime_cache,
            terminal_registry, state.receipt_active, state.receipt_validated,
            state.assurance_active, state.assurance_validated,
            state.admission_active, state.admission_validated,
            state.admission_assurance_active,
            state.admission_assurance_validated, state.native_active,
            state.native_validated)
    catch error
        _reject("current independent-C7 membership predecessor failed: " *
                sprint(showerror, error))
    end
    receipt_body = receipt["body"]
    admission = _resolved_current_layer49_document(
        references, bytes_by_id, documents,
        receipt_body["candidate_admission_receipt"],
        L62.ADMISSION_RECEIPT_SCHEMA,
        "current independent-C7 candidate admission", runtime_cache,
        terminal_registry)
    target, _semantic, identity = try
        _validate_current_membership_inputs(
            admission, references, bytes_by_id, documents, runtime_cache,
            terminal_registry, state.admission_active,
            state.admission_validated, state.admission_assurance_active,
            state.admission_assurance_validated, state.native_active,
            state.native_validated)
    catch error
        _reject("current independent-C7 membership inputs failed: " *
                sprint(showerror, error))
    end
    level = String(receipt_body["level"])
    target["body"]["level"] == level ||
        _reject("current independent-C7 membership target changed level")
    try
        L66._same_identity(
            identity, receipt_body["category_identity"],
            "current independent-C7 membership category identity")
    catch error
        _reject("current independent-C7 membership identity changed: " *
                sprint(showerror, error))
    end
    c6_reference = target["body"]["c6_assurance"]
    c6 = _resolved_current_layer49_document(
        references, bytes_by_id, documents, c6_reference,
        L49.ASSURANCE_SCHEMA, "current independent-C7 C6 assurance",
        runtime_cache, terminal_registry)
    _validate_current_resolved_c6_assurance(
        c6, references, bytes_by_id, documents, runtime_cache,
        terminal_registry)
    rows = Any[row["presentation"]
               for row in c6["body"]["logical_coordinates"]
               if get(row, "level", nothing) == level]
    length(rows) == 1 ||
        _reject("current independent-C7 C6 input did not resolve exactly once")
    logical_reference = only(rows)
    try
        L70._require_reference(
            logical_reference, L70._LOGICAL_SCHEMAS[level],
            "current independent-C7 logical presentation")
    catch error
        _reject("current independent-C7 logical reference failed: " *
                sprint(showerror, error))
    end
    logical = _resolved_current_layer49_document(
        references, bytes_by_id, documents, logical_reference,
        L70._LOGICAL_SCHEMAS[level],
        "current independent-C7 logical presentation", runtime_cache,
        terminal_registry)
    try
        level == "F" ? L49._validate_f_logical(logical) :
                       L49._validate_r_logical(logical)
    catch error
        _reject("current independent-C7 logical presentation failed: " *
                sprint(showerror, error))
    end
    (
        admission=admission, target=target, c6=c6,
        logical_reference=logical_reference, logical=logical,
        category_identity=identity,
    )
end

function _validate_current_resolved_independent_c7_replay(
        document, references, bytes_by_id, documents, runtime_cache,
        terminal_registry, replay_active=Set{String}(),
        replay_validated=Set{String}(),
        implementation_validated=Set{String}(),
        membership_state=_fresh_current_membership_state())
    try
        L70._validate_replay(document)
    catch error
        _reject("current independent-C7 replay is invalid: " *
                sprint(showerror, error))
    end
    replay_id = String(document["replay_id"])
    replay_id in replay_validated && return document
    replay_id in replay_active &&
        _reject("current independent-C7 replay parent cycle detected")
    push!(replay_active, replay_id)
    try
        body = document["body"]
        runtime = _resolved_current_layer49_document(
            references, bytes_by_id, documents, body["runtime_contract"],
            L70.RUNTIME_SCHEMA, "current independent-C7 replay Runtime",
            runtime_cache, terminal_registry)
        _validate_current_resolved_independent_c7_runtime(
            runtime, references, bytes_by_id, documents, runtime_cache,
            terminal_registry)
        implementation = _resolved_current_layer49_document(
            references, bytes_by_id, documents, body["implementation"],
            L70.IMPLEMENTATION_SCHEMA,
            "current independent-C7 replay implementation", runtime_cache,
            terminal_registry)
        _validate_current_resolved_independent_c7_implementation(
            implementation, references, bytes_by_id,
            implementation_validated)
        receipt = _resolved_current_layer49_document(
            references, bytes_by_id, documents,
            body["candidate_membership_receipt"],
            L66.MEMBERSHIP_RECEIPT_SCHEMA,
            "current independent-C7 membership receipt", runtime_cache,
            terminal_registry)
        receipt["body"]["route"] == body["route"] &&
            receipt["body"]["level"] == body["level"] ||
            _reject(
                "current independent-C7 replay crossed membership subject")
        inputs = _validate_current_independent_c7_membership_inputs(
            receipt, references, bytes_by_id, documents, runtime_cache,
            terminal_registry, membership_state)
        body["candidate_admission_receipt"] == L70._reference_for_document(
                inputs.admission, "receipt_id",
                L62.ADMISSION_RECEIPT_SCHEMA) &&
            body["c6_assurance"] == L70._reference_for_document(
                inputs.c6, "assurance_id", L49.ASSURANCE_SCHEMA) &&
            body["logical_presentation"] == inputs.logical_reference ||
            _reject(
                "current independent-C7 replay changed admission/C6/logical input")
        fusion = nothing
        if body["fusion_independent_replay"] !== nothing
            fusion = _resolved_current_layer49_document(
                references, bytes_by_id, documents,
                body["fusion_independent_replay"], L70.REPLAY_SCHEMA,
                "current independent-C7 F replay", runtime_cache,
                terminal_registry)
            _validate_current_resolved_independent_c7_replay(
                fusion, references, bytes_by_id, documents, runtime_cache,
                terminal_registry, replay_active, replay_validated,
                implementation_validated, membership_state)
        end
        expected = L70._expected_replay_body(
            runtime, implementation, receipt, inputs,
            body["independent_math"], fusion)
        body == expected ||
            _reject(
                "current independent-C7 replay differs from fresh complete replay")
        push!(replay_validated, replay_id)
    finally
        delete!(replay_active, replay_id)
    end
    document
end

function _validate_current_resolved_independent_c7_manifest(
        document, references, bytes_by_id, documents, runtime_cache,
        terminal_registry, replay_active=Set{String}(),
        replay_validated=Set{String}(),
        implementation_validated=Set{String}(),
        membership_state=_fresh_current_membership_state())
    body = try
        L70._validate_manifest(document)["body"]
    catch error
        _reject("current independent-C7 manifest is invalid: " *
                sprint(showerror, error))
    end
    runtime = _resolved_current_layer49_document(
        references, bytes_by_id, documents, body["runtime_contract"],
        L70.RUNTIME_SCHEMA, "current independent-C7 manifest Runtime",
        runtime_cache, terminal_registry)
    _validate_current_resolved_independent_c7_runtime(
        runtime, references, bytes_by_id, documents, runtime_cache,
        terminal_registry)
    implementation = _resolved_current_layer49_document(
        references, bytes_by_id, documents, body["implementation"],
        L70.IMPLEMENTATION_SCHEMA,
        "current independent-C7 manifest implementation", runtime_cache,
        terminal_registry)
    _validate_current_resolved_independent_c7_implementation(
        implementation, references, bytes_by_id, implementation_validated)
    membership_manifest = _resolved_current_layer49_document(
        references, bytes_by_id, documents,
        body["category_membership_manifest"],
        L66.MEMBERSHIP_MANIFEST_SCHEMA,
        "current independent-C7 membership manifest", runtime_cache,
        terminal_registry)
    replays = Any[_resolved_current_layer49_document(
        references, bytes_by_id, documents, row["replay"],
        L70.REPLAY_SCHEMA,
        "current independent-C7 manifest " *
            String(row["level"]) * " replay",
        runtime_cache, terminal_registry)
        for row in body["replays"]]
    membership_rows = membership_manifest["body"]["memberships"]
    membership_manifest["body"]["route"] == body["route"] &&
        [row["receipt"] for row in membership_rows] == Any[
            replay["body"]["candidate_membership_receipt"]
            for replay in replays] ||
        _reject(
            "current independent-C7 manifest crossed membership subject")
    runtime_reference = L70._reference_for_document(
        runtime, "runtime_id", L70.RUNTIME_SCHEMA)
    implementation_reference = L70._reference_for_document(
        implementation, "implementation_id", L70.IMPLEMENTATION_SCHEMA)
    all(replay ->
            replay["body"]["route"] == body["route"] &&
            replay["body"]["runtime_contract"] == runtime_reference &&
            replay["body"]["implementation"] == implementation_reference,
        replays) ||
        _reject(
            "current independent-C7 manifest crossed replay Runtime/implementation")
    _validate_current_resolved_membership_manifest(
        membership_manifest, references, bytes_by_id, documents,
        runtime_cache, terminal_registry, membership_state.receipt_active,
        membership_state.receipt_validated,
        membership_state.assurance_active,
        membership_state.assurance_validated,
        membership_state.admission_active,
        membership_state.admission_validated,
        membership_state.admission_assurance_active,
        membership_state.admission_assurance_validated,
        membership_state.native_active, membership_state.native_validated)
    _validate_current_resolved_independent_c7_replay(
        replays[end], references, bytes_by_id, documents, runtime_cache,
        terminal_registry, replay_active, replay_validated,
        implementation_validated, membership_state)
    expected = L70._expected_manifest_body(
        runtime, implementation, membership_manifest, replays)
    body == expected ||
        _reject(
            "current independent-C7 manifest differs from fresh exact joins")
    document
end

function _validate_current_layer70_joins(
        references, bytes_by_id, documents, terminal_registry)
    runtime_cache = Dict{String,Any}()
    independent_instance = _current_layer49_runtime_instance!(
        runtime_cache, L70.RUNTIME_SCHEMA, references, bytes_by_id,
        documents, terminal_registry)
    membership_instance = _current_layer49_runtime_instance!(
        runtime_cache, L66.RUNTIME_SCHEMA, references, bytes_by_id,
        documents, terminal_registry)
    independent_instance.document["body"][
        "base_category_membership_runtime"] == membership_instance.reference ||
        _reject(
            "current independent-C7 Runtime changed its membership predecessor")

    new_documents = Any[
        document for document in values(documents)
        if document isa AbstractDict &&
           get(document, "schema", nothing) in L70._NEW_SCHEMAS]
    runtimes = Any[document for document in new_documents
                   if document["schema"] == L70.RUNTIME_SCHEMA]
    implementations = Any[document for document in new_documents
                          if document["schema"] == L70.IMPLEMENTATION_SCHEMA]
    replays = Any[document for document in new_documents
                  if document["schema"] == L70.REPLAY_SCHEMA]
    manifests = Any[document for document in new_documents
                    if document["schema"] == L70.MANIFEST_SCHEMA]
    length(runtimes) == 1 && length(implementations) == 1 &&
        length(replays) == 4 && length(manifests) == 4 ||
        _reject("current independent-C7 artifact surface changed cardinality")
    only(runtimes) == independent_instance.document ||
        _reject("current Layer70 selected another independent-C7 Runtime")
    _validate_current_resolved_independent_c7_runtime(
        independent_instance.document, references, bytes_by_id, documents,
        runtime_cache, terminal_registry)

    replay_by_key = Dict{Tuple{String,String},Any}()
    for replay in replays
        L70._validate_replay(replay)
        key = (String(replay["body"]["route"]),
               String(replay["body"]["level"]))
        haskey(replay_by_key, key) &&
            _reject("current independent-C7 replay route/level is duplicated")
        replay_by_key[key] = replay
    end
    expected_keys = Set((
        ("scalar_category", "F"), ("scalar_category", "R"),
        ("a1_symmetry", "F"), ("a1_symmetry", "R")))
    Set(keys(replay_by_key)) == expected_keys ||
        _reject("current independent-C7 replay route/level universe changed")
    manifest_by_key = Dict{Tuple{String,Int},Any}()
    for manifest in manifests
        L70._validate_manifest(manifest)
        key = (String(manifest["body"]["route"]),
               Int(manifest["body"]["replay_count"]))
        haskey(manifest_by_key, key) &&
            _reject("current independent-C7 manifest route/count is duplicated")
        manifest_by_key[key] = manifest
    end
    Set(keys(manifest_by_key)) == Set((
        ("scalar_category", 1), ("scalar_category", 2),
        ("a1_symmetry", 1), ("a1_symmetry", 2))) ||
        _reject("current independent-C7 manifest route/count universe changed")

    replay_active = Set{String}()
    replay_validated = Set{String}()
    implementation_validated = Set{String}()
    membership_state = _fresh_current_membership_state()
    for manifest in manifests
        _validate_current_resolved_independent_c7_manifest(
            manifest, references, bytes_by_id, documents, runtime_cache,
            terminal_registry, replay_active, replay_validated,
            implementation_validated, membership_state)
    end
    length(replay_validated) == 4 &&
        length(implementation_validated) == 1 ||
        _reject("current independent-C7 resolved validation was incomplete")
    nothing
end

function _validate_retained_joins(
        references, bytes_by_id, documents, occurrences, terminal_registry)
    try
        L37._validate_overlay_joins(documents)
        _validate_current_layer49_joins(
            references, bytes_by_id, documents, terminal_registry)
        _validate_current_layer58_joins(
            references, bytes_by_id, documents, terminal_registry)
        _validate_current_layer62_joins(
            references, bytes_by_id, documents, terminal_registry)
        _validate_current_layer66_joins(
            references, bytes_by_id, documents, terminal_registry)
        _validate_current_layer70_joins(
            references, bytes_by_id, documents, terminal_registry)
        predecessor73 = _projection(
            _CURRENT_LAYER73_SCHEMAS, references, occurrences)
        _validate_current_release_joins(
            predecessor73, references, bytes_by_id, documents,
            terminal_registry)
        predecessor83 = _projection(
            _CURRENT_LAYER83_SCHEMAS, references, occurrences)
        _validate_current_qualification_joins(
            predecessor83, references, bytes_by_id, documents,
            terminal_registry)
        predecessor86 = _projection(
            _CURRENT_LAYER86_SCHEMAS, references, occurrences)
        _validate_current_origin_joins(
            predecessor86, references, bytes_by_id, documents,
            terminal_registry)
    catch error
        error isa Current88ReplayRejected && rethrow()
        _reject("current retained cross-document replay failed: " *
                sprint(showerror, error))
    end
    nothing
end

"""Replay one exact flat-current 88-profile terminal archive in one pass."""
function replay_current88(
        archive_directory::AbstractString, manifest_id::AbstractString)
    archive = try
        IR._assert_real_directory(archive_directory, "archive directory")
    catch error
        _reject("current archive directory is unavailable: " *
                sprint(showerror, error))
    end
    objects_directory = IR._assert_real_directory(
        joinpath(archive, "objects"), "archive objects directory")
    roots_directory = IR._assert_real_directory(
        joinpath(archive, "roots"), "archive roots directory")
    manifest_name = IR.archive_address_filename(
        "manifest", manifest_id, ".json")
    manifest_raw = IR._read_regular_file(
        joinpath(roots_directory, manifest_name), "current archive manifest")
    manifest = try
        IR.validate_closure_manifest(IR.parse_exact_json_bytes(manifest_raw))
    catch error
        _reject("current manifest failed exact validation: " *
                sprint(showerror, error))
    end
    manifest["manifest_id"] == manifest_id ||
        _reject("current archive root path and manifest differ")
    references = Dict(
        String(reference["artifact_id"]) => Dict{String,Any}(reference)
        for reference in manifest["body"]["artifact_index"])
    bytes_by_id = Dict{String,Vector{UInt8}}()
    for artifact_id in sort(collect(keys(references)))
        reference = references[artifact_id]
        name = IR.archive_address_filename("artifact", artifact_id, ".bin")
        raw = IR._read_regular_file(
            joinpath(objects_directory, name), "current archived artifact")
        try
            IR._reference_matches_bytes(reference, raw, "current archived artifact")
        catch error
            _reject("current artifact bytes differ from their reference: " *
                    sprint(showerror, error))
        end
        bytes_by_id[artifact_id] = raw
    end

    registry_reference = manifest["body"]["profile_registry"]
    registry_id = String(registry_reference["artifact_id"])
    registry_id == CURRENT_TERMINAL_PROFILE_REGISTRY_ID ||
        _reject("current manifest selected another terminal registry")
    get(references, registry_id, nothing) == registry_reference ||
        _reject("current terminal registry reference is not indexed exactly")
    terminal_registry = try
        validate_current88_registry(
            IR.parse_exact_json_bytes(bytes_by_id[registry_id]))
    catch error
        error isa Current88ReplayRejected && rethrow()
        _reject("current terminal registry could not be decoded: " *
                sprint(showerror, error))
    end
    descriptors = IR._descriptor_map(terminal_registry)

    documents = Dict{String,Any}()
    extracted = IR.DependencyOccurrence[]
    for artifact_id in sort(collect(keys(references)))
        reference = references[artifact_id]
        schema = String(reference["artifact_schema"])
        descriptor = get(descriptors, schema, nothing)
        descriptor === nothing &&
            _reject("current artifact profile is absent from the registry")
        document, occurrences = try
            _validate_profile_artifact(
                schema, reference, bytes_by_id[artifact_id], artifact_id,
                terminal_registry)
        catch error
            error isa Current88ReplayRejected && rethrow()
            _reject("current profile validation failed for " * schema * ": " *
                    sprint(showerror, error))
        end
        if document isa AbstractDict
            try
                if schema == L83.RUNTIME_SCHEMA
                    _validate_current_qualification_embedded_bindings(
                        document, references)
                elseif schema in L58._NEW_SCHEMAS
                    _validate_current_layer58_embedded_bindings(
                        document, references, bytes_by_id)
                else
                    _validate_current_embedded_reference_bindings(
                        document, references)
                end
            catch error
                _reject("current embedded-reference binding failed for " *
                        schema * ": " * sprint(showerror, error))
            end
        end
        documents[artifact_id] = document
        _validate_occurrences!(
            extracted, occurrences, descriptor, artifact_id, references)
    end
    sort!(extracted; by=_edge_key)
    declared = IR.DependencyOccurrence[
        IR.DependencyOccurrence(
            String(row["dependent_artifact_id"]), String(row["occurrence"]),
            String(row["role"]), String(row["dependency_artifact_id"]))
        for row in manifest["body"]["dependency_occurrences"]]
    sort!(declared; by=_edge_key)
    extracted == declared ||
        _reject("current manifest graph differs from independently extracted edges")
    Set(String(reference["artifact_schema"])
        for reference in values(references)) <= _CURRENT_LAYER88_SCHEMAS ||
        _reject("current archive contains an artifact outside 88 profiles")
    _validate_current_interface_joins(documents)
    _validate_current_control_runtime_stack(
        references, bytes_by_id, documents, terminal_registry)
    _validate_retained_joins(
        references, bytes_by_id, documents, extracted, terminal_registry)

    profiles = sort(collect(_CURRENT_LAYER88_SCHEMAS))
    artifact_ids = sort(collect(keys(references)))
    length(profiles) == 88 &&
        manifest["body"]["artifact_count"] == length(artifact_ids) &&
        manifest["body"]["dependency_occurrence_count"] == length(extracted) ||
        _reject("current replay changed its exact finite accounting")
    Current88ReplayResult(
        String(manifest_id), registry_id, 88, 0, length(artifact_ids),
        length(extracted), profiles, artifact_ids, extracted,
        true, true, true, true, true, true, false, false, false)
end

end # module ScalarA1ReleaseIndependentCurrent88Replay
