"""Independent, read-only CR-1 exact-byte replay primitives.

This module deliberately does not load the Python CR-1 resolver, bridge, runtime,
fresh-replay, or differential implementations.  It consumes only frozen bytes
and the proposal-only formats those bytes declare.  Its result is structural
and exact-byte evidence only: it has no category-algebra, scientific-verdict,
equivalence, admission, writer, database, or product authority.

The implementation is intentionally a reader.  It does not create archives,
publish roots, choose validators from caller data, or recompute N/F/R.
"""
module CompleteEnvelopeIndependentReplay

import SHA
import Nemo

include(joinpath(@__DIR__, "CanonicalIdentity.jl"))
using .CanonicalIdentity

export ReplayRejected, ReplayUnresolved, DependencyOccurrence,
       ProfileHandler, ResolvedArchive, OracleComparison,
       write_canonical_json, canonical_stream_bytes,
       parse_exact_json_bytes, validate_artifact_reference,
       validate_profile_registry, validate_closure_manifest,
       validate_wire, decode_wire, archive_address_filename,
       verify_archive, validate_bridge_identities!,
       emit_logical_root, measure_logical_root,
       compare_logical_root_oracle

const PROFILE_REGISTRY_SCHEMA =
    "closed-artifact-profile-registry@v1-candidate"
const CLOSURE_MANIFEST_SCHEMA =
    "closed-artifact-closure-manifest@v1-candidate"
const ARTIFACT_REFERENCE_SCHEMA = "scientific-artifact-reference@v1"
const IDENTITY_NODE_SCHEMA = "complete-envelope-identity-node@v1-candidate"
const LOGICAL_ROOT_SCHEMA = "complete-envelope-logical-root@v1-candidate"
const IDENTITY_REFERENCE_SCHEMA = "canonical-identity-reference@v1"
const RUNTIME_CONTRACT_SCHEMA = "atlas-runtime-contract@v2-candidate"
const RECEIPT_ASSEMBLY_SCHEMA =
    "closed-artifact-receipt-assembly@v1-candidate"
const RECEIPT_STATE_SCHEMA = "closed-artifact-receipt-state@v1-candidate"
const N_PRESENTATION_SCHEMA = "complete-exact-n-presentation@v1"
const NF_PRESENTATION_SCHEMA = "complete-exact-nf-presentation@v1"
const NFR_PRESENTATION_SCHEMA = "complete-exact-nfr-presentation@v1"
const EXACT_RUNTIME_ATTESTATION_SCHEMA = "exact-runtime-attestation@v1"
const A1_ROOT_SCHEMA = "scientific-a1-symmetry-receipt-root@v1-candidate"
const A1_RUNTIME_ROOT_SCHEMA =
    "scientific-a1-symmetry-receipt-root@v2-candidate"
const BRAIDED_IMPLEMENTATION_SCHEMA =
    "scientific-braided-child-implementation@v1-candidate"
const BRAIDED_KERNEL_SCHEMA =
    "scientific-braided-child-kernel@v1-candidate"
const CLOSED_IMPLEMENTATION_SCHEMA =
    "scientific-closed-object-implementation@v1-candidate"
const CLOSED_KERNEL_SCHEMA = "scientific-closed-object-kernel@v1-candidate"
const PROPOSAL_ORIGIN_SCHEMA = "scientific-proposal-origin@v1-candidate"
const CATEGORY_OUTPUT_SCHEMA =
    "scientific-scalar-category-proposal-output@v1-candidate"
const SCALAR_ROOT_SCHEMA =
    "scientific-scalar-category-receipt-chain-root@v1-candidate"
const SCALAR_RUNTIME_ROOT_SCHEMA =
    "scientific-scalar-category-receipt-chain-root@v2-candidate"
const PROPOSAL_BUNDLE_SCHEMA =
    "scientific-solver-proposal-bundle@v1-candidate"
const SOLVER_REQUEST_SCHEMA = "scientific-solver-request@v1-candidate"
const VERIFICATION_RECEIPT_SCHEMA =
    "scientific-verification-receipt@v1-candidate"
const A1_PRIMARY_SCHEMA = "symmetry-a1-s1-primary-output@v1"
const SYMMETRY_RULESET_SCHEMA =
    "symmetry-construction-ruleset@v1-candidate"
const SYMMETRY_PARAMETER_SCHEMA =
    "symmetry-constructor-parameter@v1-candidate"

const _FIXED_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "2c82ab2b55a7d0b10eddfe43ee8172cec0694d31fbde0fce116a9e607d75e262"
const _RUNTIME_AUTHORITY =
    "closed_artifact_runtime_binding_no_verdict_no_admission_no_writer"
const _RUNTIME_TAG = "autotqft-atlas-runtime-contract@v2"
const _RUNTIME_PREFIX = "atlas-runtime-contract-v2-sha256-"
const _FIXED_RUNTIME_ID =
    "atlas-runtime-contract-v2-sha256-" *
    "6a5798d0e20f76019ecec14a0c97846897bce7b25c850b4e5ca91b221c906a55"
const _CURRENT_FIXED_RUNTIME_ID =
    "atlas-runtime-contract-v2-sha256-" *
    "c002d6e76b84f61d3ac5fd89037bc3a377bcf9c778b7f07a9f2c121ae7014435"
const _FIXED_PROJECT_TOML_SHA256 =
    "7a42115c361ecb7b07a1730d433aa05a8cfcc63a5f5bb26bad0b8ef9181371c5"
const _FIXED_MANIFEST_TOML_SHA256 =
    "cf539c9613515c851b95ecf04b25c2e7025ca45befd0594486bc882d6ded37dd"
const _RUNTIME_COMPONENT_TAG = "autotqft-cr1-runtime-component@v1"
const _RUNTIME_COMPONENT_PREFIX = "cr1-runtime-component-sha256-"

const _EFFECTIVE_COMPONENT_DOMAIN =
    "autotqft.validator-component@atlas-effective-candidate-v14"
const _EFFECTIVE_COMPONENT_NAMESPACE = "VC"
const _EFFECTIVE_COMPONENT_SCHEMA =
    "atlas-validator-component-effective-contract@v14-candidate"
const _EFFECTIVE_COMPONENT_VERSION =
    "autotqft-atlas-validator-components@effective-candidate-14-v1"
const _EFFECTIVE_COMPONENT_SEMANTIC_SHA256 =
    "5406ec1c0b62b5760426d54165142960f8a1e21aeff5bcba71661f96a54abad2"
const _SOURCE_COMPONENT_SCHEMA =
    "atlas-validator-component-successor-registry@v14-candidate"
const _SOURCE_COMPONENT_VERSION =
    "autotqft-atlas-validator-components@candidate-14-cr1-scalar-a1"
const _SOURCE_COMPONENT_SEMANTIC_SHA256 =
    "4ed5662be779ea5606c60c09f3bd2595192e2f12b43bba9ba2ff9984f44a3cfb"
const _CURRENT_EFFECTIVE_COMPONENT_SEMANTIC_SHA256 =
    "292bb11c67e74d19962adff6500f5193ed5d817a584117905f8e9e7972937d88"
const _CURRENT_SOURCE_COMPONENT_SEMANTIC_SHA256 =
    "763173467a146c03a9c970330bfe56ad3f2bbd888a0928ae8d135244b10f4354"
const _FIXED_RUNTIME_COMPONENT_BINDINGS = Dict(
    _FIXED_RUNTIME_ID => (
        effective = _EFFECTIVE_COMPONENT_SEMANTIC_SHA256,
        source = _SOURCE_COMPONENT_SEMANTIC_SHA256),
    _CURRENT_FIXED_RUNTIME_ID => (
        effective = _CURRENT_EFFECTIVE_COMPONENT_SEMANTIC_SHA256,
        source = _CURRENT_SOURCE_COMPONENT_SEMANTIC_SHA256),
)
const _COMPONENT_ROLE = "atlas_profile_registry_validator"
const _COMPONENT_SCOPE = "closed_artifact_scalar_a1"

# These paths are part of the fixed v14 component-selection proposition.  They
# are compiled here as data, not discovered from the ambient checkout.
const _RUNTIME_DEPENDENCY_PATHS = (
    "prototype/atlas_record_engine.py",
    "prototype/canonical_identity.py",
    "prototype/category_l0_canon.py",
    "prototype/category_l0_release.py",
    "prototype/closed_artifact_closure.py",
    "prototype/complete_envelope_cr1_bridge.py",
    "prototype/db_schema.py",
    "prototype/discovery_campaign.py",
    "prototype/discovery_claims.py",
    "prototype/exact_runtime_attestation.py",
    "prototype/identity_domain_registry.py",
    "prototype/jl/Manifest.toml",
    "prototype/jl/Project.toml",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/scientific_braided_child_driver.jl",
    "prototype/jl/scientific_closed_object_driver.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/kb_identity_v2.py",
    "prototype/schemas/closed_artifact_closure_manifest_v1_candidate.schema.json",
    "prototype/schemas/closed_artifact_profile_registry_v1_candidate.schema.json",
    "prototype/schemas/complete_envelope_cr1_bridge_v1_candidate.schema.json",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/schemas/scientific_solver_proposal_bundle_v1_candidate.schema.json",
    "prototype/schemas/scientific_solver_request_v1_candidate.schema.json",
    "prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/solver_verifier_braided_child_executor.py",
    "prototype/solver_verifier_contract.py",
    "prototype/solver_verifier_cr1_adapter.py",
    "prototype/solver_verifier_object_executor.py",
    "prototype/solver_verifier_proposal_adapters.py",
    "prototype/spine_origin.py",
    "prototype/symmetry_a1_s1.py",
    "prototype/theory_boundary_gate.py",
    "prototype/theory_boundary_registry.json",
    "prototype/theory_candidate.py",
    "prototype/verify_based_ring.py",
    "requirements.txt",
)

const _RUNTIME_SELECTION_PATHS = (
    "prototype/atlas_runtime_contract_v1_candidate.json",
    "prototype/atlas_validator_component_registry_v14.py",
    "prototype/atlas_validator_component_registry_v14_candidate.json",
    "prototype/schemas/atlas_validator_component_registry_v14_candidate.schema.json",
    "prototype/atlas_validator_component_effective_v14.py",
    "prototype/atlas_validator_component_effective_v14_candidate.json",
    "prototype/schemas/atlas_validator_component_effective_v14_candidate.schema.json",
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

const _CLOSED_OBJECT_COMPONENT_PATHS = (
    "prototype/solver_verifier_object_executor.py",
    "prototype/solver_verifier_contract.py",
    "prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json",
    "prototype/canonical_identity.py",
    "prototype/discovery_campaign.py",
    "prototype/theory_candidate.py",
    "prototype/theory_boundary_registry.json",
    "prototype/exact_runtime_attestation.py",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/jl/scientific_closed_object_driver.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/Verify.jl",
)

const _BRAIDED_CHILD_COMPONENT_PATHS = (
    "prototype/solver_verifier_braided_child_executor.py",
    "prototype/solver_verifier_object_executor.py",
    "prototype/solver_verifier_contract.py",
    "prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json",
    "prototype/canonical_identity.py",
    "prototype/discovery_campaign.py",
    "prototype/theory_candidate.py",
    "prototype/theory_boundary_registry.json",
    "prototype/exact_runtime_attestation.py",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/jl/scientific_braided_child_driver.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/Verify.jl",
)

const _SOURCE_PROFILE_ROWS = (
    ("implementation-source@v1", "text/plain"),
    ("json-document-source@v1", "application/json"),
    ("json-schema-source@v1", "application/json"),
    ("julia-source@v1", "text/plain"),
    ("python-source@v1", "text/plain"),
)

# Compact-reference roles are part of the fixed CR-1 graph proposition.  Keep
# this table independent of the Python compiler: the reader derives every
# occurrence again from exact artifact bytes and compares the result with the
# archive manifest.
const _COMPACT_REFERENCE_FIELD_ROLES = Dict(
    "request_reference" => "solver_request",
    "input_artifacts" => "solver_input",
    "exact_coordinate_domain" => "coordinate_domain",
    "proposal_artifact" => "proposed_presentation",
    "producer_artifacts" => "producer_output",
    "resume_frontiers" => "resume_frontier",
    "artifact" => "embedded_artifact",
    "subject" => "verified_subject",
    "runtime_contract" => "runtime_contract",
    "implementation" => "verifier_implementation",
    "component_closure" => "validator_component",
    "evidence_artifacts" => "predicate_evidence",
    "fusion_bundle" => "fusion_proposal_bundle",
    "fusion_origins" => "fusion_proposal_origin",
    "fusion_proposal" => "fusion_selected_proposal",
    "fusion_receipt" => "fusion_verification_receipt",
    "braiding_bundle" => "braiding_proposal_bundle",
    "braiding_origins" => "braiding_proposal_origin",
    "braided_proposal" => "braiding_selected_proposal",
    "braided_receipt" => "braided_verification_receipt",
    "symmetry_bundle" => "symmetry_proposal_bundle",
    "symmetry_origins" => "symmetry_proposal_origin",
    "symmetry_proposal" => "symmetry_selected_proposal",
    "symmetry_receipt" => "symmetry_verification_receipt",
    "base_runtime_contract" => "runtime_base_contract",
    "effective_component_registry" => "runtime_component_registry",
    "closure_runtime_contract" => "closed_artifact_runtime",
    "legacy_root" => "legacy_receipt_root",
    "receipt_root" => "receipt_root",
    "receipt" => "state_receipt",
    "receipt_state" => "receipt_state",
)

const _COMPONENT_SOURCE_PROFILES = (
    "implementation-source@v1",
    "json-document-source@v1",
    "json-schema-source@v1",
    "julia-source@v1",
    "python-source@v1",
)

# The exact-JSON portion of the fixed scalar/A1 registry.  This is compiled
# policy, not learned from an archive.  Target tuples are already canonical.
const _FIXED_EXACT_JSON_PROFILE_RULES = Dict(
    N_PRESENTATION_SCHEMA => (),
    NF_PRESENTATION_SCHEMA => (),
    NFR_PRESENTATION_SCHEMA => (),
    EXACT_RUNTIME_ATTESTATION_SCHEMA => (),
    BRAIDED_IMPLEMENTATION_SCHEMA => (
        ("validator_component", _COMPONENT_SOURCE_PROFILES),),
    BRAIDED_KERNEL_SCHEMA => (),
    CLOSED_IMPLEMENTATION_SCHEMA => (
        ("validator_component", _COMPONENT_SOURCE_PROFILES),),
    CLOSED_KERNEL_SCHEMA => (),
    PROPOSAL_ORIGIN_SCHEMA => (
        ("producer_output", (CATEGORY_OUTPUT_SCHEMA, A1_PRIMARY_SCHEMA)),
        ("proposed_presentation", (
            NF_PRESENTATION_SCHEMA, NFR_PRESENTATION_SCHEMA)),
        ("solver_input", (
            N_PRESENTATION_SCHEMA, NF_PRESENTATION_SCHEMA,
            VERIFICATION_RECEIPT_SCHEMA, SYMMETRY_RULESET_SCHEMA,
            SYMMETRY_PARAMETER_SCHEMA)),
    ),
    CATEGORY_OUTPUT_SCHEMA => (),
    RECEIPT_ASSEMBLY_SCHEMA => (
        ("receipt_root", (
            A1_RUNTIME_ROOT_SCHEMA, SCALAR_RUNTIME_ROOT_SCHEMA)),
        ("receipt_state", (RECEIPT_STATE_SCHEMA,)),
    ),
    RECEIPT_STATE_SCHEMA => (
        ("receipt_root", (
            A1_RUNTIME_ROOT_SCHEMA, SCALAR_RUNTIME_ROOT_SCHEMA)),
        ("state_receipt", (VERIFICATION_RECEIPT_SCHEMA,)),
    ),
    SCALAR_ROOT_SCHEMA => (
        ("braided_verification_receipt", (VERIFICATION_RECEIPT_SCHEMA,)),
        ("braiding_proposal_bundle", (PROPOSAL_BUNDLE_SCHEMA,)),
        ("braiding_proposal_origin", (PROPOSAL_ORIGIN_SCHEMA,)),
        ("braiding_selected_proposal", (NFR_PRESENTATION_SCHEMA,)),
        ("fusion_proposal_bundle", (PROPOSAL_BUNDLE_SCHEMA,)),
        ("fusion_proposal_origin", (PROPOSAL_ORIGIN_SCHEMA,)),
        ("fusion_selected_proposal", (NF_PRESENTATION_SCHEMA,)),
        ("fusion_verification_receipt", (VERIFICATION_RECEIPT_SCHEMA,)),
    ),
    PROPOSAL_BUNDLE_SCHEMA => (
        ("proposed_presentation", (
            NF_PRESENTATION_SCHEMA, NFR_PRESENTATION_SCHEMA)),
        ("solver_request", (SOLVER_REQUEST_SCHEMA,)),
    ),
    SOLVER_REQUEST_SCHEMA => (
        ("coordinate_domain", (
            N_PRESENTATION_SCHEMA, NF_PRESENTATION_SCHEMA,
            SYMMETRY_PARAMETER_SCHEMA)),
        ("solver_input", (
            N_PRESENTATION_SCHEMA, NF_PRESENTATION_SCHEMA,
            VERIFICATION_RECEIPT_SCHEMA, SYMMETRY_RULESET_SCHEMA,
            SYMMETRY_PARAMETER_SCHEMA)),
    ),
    VERIFICATION_RECEIPT_SCHEMA => (
        ("predicate_evidence", (
            NF_PRESENTATION_SCHEMA, NFR_PRESENTATION_SCHEMA,
            BRAIDED_KERNEL_SCHEMA, CLOSED_KERNEL_SCHEMA,
            VERIFICATION_RECEIPT_SCHEMA)),
        ("runtime_contract", (EXACT_RUNTIME_ATTESTATION_SCHEMA,)),
        ("validator_component", _COMPONENT_SOURCE_PROFILES),
        ("verified_subject", (
            NF_PRESENTATION_SCHEMA, NFR_PRESENTATION_SCHEMA)),
        ("verifier_implementation", (
            BRAIDED_IMPLEMENTATION_SCHEMA, CLOSED_IMPLEMENTATION_SCHEMA)),
    ),
    A1_ROOT_SCHEMA => (
        ("symmetry_proposal_bundle", (PROPOSAL_BUNDLE_SCHEMA,)),
        ("symmetry_proposal_origin", (PROPOSAL_ORIGIN_SCHEMA,)),
        ("symmetry_selected_proposal", (NFR_PRESENTATION_SCHEMA,)),
        ("symmetry_verification_receipt", (VERIFICATION_RECEIPT_SCHEMA,)),
    ),
    SCALAR_RUNTIME_ROOT_SCHEMA => (
        ("closed_artifact_runtime", (RUNTIME_CONTRACT_SCHEMA,)),
        ("legacy_receipt_root", (SCALAR_ROOT_SCHEMA,)),
    ),
    A1_RUNTIME_ROOT_SCHEMA => (
        ("closed_artifact_runtime", (RUNTIME_CONTRACT_SCHEMA,)),
        ("legacy_receipt_root", (A1_ROOT_SCHEMA,)),
    ),
    A1_PRIMARY_SCHEMA => (),
    SYMMETRY_RULESET_SCHEMA => (),
    SYMMETRY_PARAMETER_SCHEMA => (
        ("embedded_artifact", (SYMMETRY_RULESET_SCHEMA,)),),
)

const _BUILTIN_EXACT_JSON_PROFILES = Set((
    RECEIPT_ASSEMBLY_SCHEMA,
    RECEIPT_STATE_SCHEMA,
    N_PRESENTATION_SCHEMA,
    NF_PRESENTATION_SCHEMA,
    NFR_PRESENTATION_SCHEMA,
    EXACT_RUNTIME_ATTESTATION_SCHEMA,
    A1_PRIMARY_SCHEMA,
    BRAIDED_IMPLEMENTATION_SCHEMA,
    BRAIDED_KERNEL_SCHEMA,
    CLOSED_IMPLEMENTATION_SCHEMA,
    CLOSED_KERNEL_SCHEMA,
    CATEGORY_OUTPUT_SCHEMA,
    SOLVER_REQUEST_SCHEMA,
    PROPOSAL_BUNDLE_SCHEMA,
    VERIFICATION_RECEIPT_SCHEMA,
    A1_ROOT_SCHEMA,
    A1_RUNTIME_ROOT_SCHEMA,
    PROPOSAL_ORIGIN_SCHEMA,
    SCALAR_ROOT_SCHEMA,
    SCALAR_RUNTIME_ROOT_SCHEMA,
    SYMMETRY_RULESET_SCHEMA,
    SYMMETRY_PARAMETER_SCHEMA,
))

const _REGISTRY_TAG = "autotqft-closed-artifact-profile-registry@v1"
const _REGISTRY_PREFIX = "closed-artifact-profile-registry-sha256-"
const _MANIFEST_TAG = "autotqft-closed-artifact-closure-manifest@v1"
const _MANIFEST_PREFIX = "closed-artifact-closure-manifest-sha256-"
const _NODE_TAG = "autotqft-complete-envelope-identity-node@v1"
const _NODE_PREFIX = "complete-envelope-node-sha256-"
const _ROOT_TAG = "autotqft-complete-envelope-logical-root@v1"
const _ROOT_PREFIX = "complete-envelope-root-sha256-"
const _ARCHIVE_LAYOUT_TAG = "autotqft-closed-artifact-archive-address@v1"

const _PROFILE_RE = r"\A[a-z0-9][a-z0-9._@/-]*\z"
const _ARTIFACT_ID_RE = r"\A[A-Za-z0-9][A-Za-z0-9._:@/-]*\z"
const _MEDIA_TYPE_RE =
    r"\A[a-z0-9][a-z0-9.+-]*/[a-z0-9][a-z0-9.+-]*\z"
const _ROLE_RE = r"\A[a-z][a-z0-9_.:-]*\z"
const _OCCURRENCE_RE = r"\A[a-z0-9][a-z0-9_.:-]*\z"
const _WIRE_OCCURRENCE_RE = r"\Aidentity-[0-9]{8,}\z"
const _SHA256_RE = r"\A[0-9a-f]{64}\z"
const _POSITIVE_DECIMAL_RE = r"\A[1-9][0-9]*\z"
const _VERSION_RE = r"\A[0-9]+(?:\.[0-9A-Za-z+_-]+)+\z"
const _TOKEN_RE = r"\A[A-Za-z0-9_.+-]+\z"
const _ENV_VALUE_RE = r"\A(?:UNSET|[A-Za-z0-9_,.+-]+)\z"
const _WALL_TIME_RE =
    r"\A(?:DISABLED|[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?)\z"

const _ZZX, _ZZX_GENERATOR = Nemo.polynomial_ring(Nemo.ZZ, "x")

struct ReplayRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::ReplayRejected) = print(io, error.message)

struct ReplayUnresolved <: Exception
    message::String
end
Base.showerror(io::IO, error::ReplayUnresolved) = print(io, error.message)

struct DependencyOccurrence
    dependent_artifact_id::String
    occurrence::String
    role::String
    dependency_artifact_id::String
end

Base.:(==)(left::DependencyOccurrence, right::DependencyOccurrence) =
    left.dependent_artifact_id == right.dependent_artifact_id &&
    left.occurrence == right.occurrence &&
    left.role == right.role &&
    left.dependency_artifact_id == right.dependency_artifact_id
Base.isequal(left::DependencyOccurrence, right::DependencyOccurrence) =
    isequal(left.dependent_artifact_id, right.dependent_artifact_id) &&
    isequal(left.occurrence, right.occurrence) &&
    isequal(left.role, right.role) &&
    isequal(left.dependency_artifact_id, right.dependency_artifact_id)
Base.hash(value::DependencyOccurrence, seed::UInt) = hash(
    (
        value.dependent_artifact_id, value.occurrence, value.role,
        value.dependency_artifact_id,
    ),
    seed)

"""An explicitly supplied, non-authoritative validator for an extension profile.

All 30 profiles in the fixed scalar/A1 registry are built in.  Accepting a
handler remains useful for qualification of a later explicit registry
extension, but never grants scientific or release authority.
"""
struct ProfileHandler
    artifact_schema::String
    byte_validation_profile::String
    identity_validation_profile::String
    dependency_extraction_profile::String
    validate_document::Function
    extract_dependencies::Function
end

struct ResolvedArchive
    archive_directory::String
    manifest_id::String
    manifest::Dict{String,Any}
    registry::Dict{String,Any}
    references::Dict{String,Dict{String,Any}}
    artifact_bytes::Dict{String,Vector{UInt8}}
    documents::Dict{String,Any}
    root_ids::Vector{String}
    external_profile_handlers_used::Bool
end

struct OracleComparison
    byte_count::Int
    sha256::String
    exact_byte_match::Bool
    category_algebra_recomputed::Bool
    scientific_authority::Bool
    admission_authority::Bool
    writer_authority::Bool
    product_authority::Bool
end

function _reject(message)
    throw(ReplayRejected(String(message)))
end

function _unresolved(message)
    throw(ReplayUnresolved(String(message)))
end

function _require_dict(value, label)
    value isa AbstractDict || _reject(label * " is not an exact-JSON object")
    all(key -> key isa AbstractString, keys(value)) ||
        _reject(label * " has a non-string key")
    value
end

function _require_keys(value, expected, label)
    object = _require_dict(value, label)
    Set(String.(keys(object))) == Set(String.(expected)) ||
        _reject(label * " has the wrong field set")
    object
end

function _require_string(value, pattern::Regex, label)
    value isa AbstractString && occursin(pattern, String(value)) ||
        _reject(label * " is invalid")
    String(value)
end

function _require_nonnegative_integer(value, label)
    value isa Integer && !(value isa Bool) && value >= 0 ||
        _reject(label * " is not a nonnegative integer")
    value
end

function _require_false(value, label)
    value === false || _reject(label * " must remain false")
    false
end

function _require_true(value, label)
    value === true || _reject(label * " must remain true")
    true
end

function _require_positive_integer(value, label)
    value isa Integer && !(value isa Bool) && value > 0 ||
        _reject(label * " is not a positive integer")
    value
end

function _emit(io, text::AbstractString)
    write(io, codeunits(String(text)))
end

"""Write exact canonical JSON without materializing the enclosing value.

Only individual strings are escaped into temporary strings.  Arrays and
objects are traversed directly, so a large reconstructed logical tree can be
compared or hashed as a stream.
"""
function write_canonical_json(io, value)
    if value === nothing
        _emit(io, "null")
    elseif value isa Bool
        _emit(io, value ? "true" : "false")
    elseif value isa Integer
        _emit(io, string(value))
    elseif value isa AbstractString
        _emit(io, CanonicalIdentity.canonical_json(String(value)))
    elseif value isa Tuple
        write_canonical_json(io, collect(value))
    elseif value isa AbstractVector
        _emit(io, "[")
        for (index, item) in enumerate(value)
            index == 1 || _emit(io, ",")
            write_canonical_json(io, item)
        end
        _emit(io, "]")
    elseif value isa AbstractDict
        all(key -> key isa AbstractString, keys(value)) ||
            _reject("canonical object has a non-string key")
        pairs = [(String(key), value[key]) for key in keys(value)]
        length(Set(first(pair) for pair in pairs)) == length(pairs) ||
            _reject("canonical object repeats a string key")
        sort!(pairs; by = first)
        _emit(io, "{")
        for (index, (key, item)) in enumerate(pairs)
            index == 1 || _emit(io, ",")
            _emit(io, CanonicalIdentity.canonical_json(key))
            _emit(io, ":")
            write_canonical_json(io, item)
        end
        _emit(io, "}")
    else
        _reject(
            "canonical value contains unsupported type " *
            string(typeof(value)))
    end
    nothing
end

function canonical_stream_bytes(value)
    io = IOBuffer()
    write_canonical_json(io, value)
    take!(io)
end

mutable struct _HashSink <: IO
    context::SHA.SHA2_256_CTX
    count::Int
end
_HashSink() = _HashSink(SHA.SHA2_256_CTX(), 0)

function Base.write(sink::_HashSink, bytes::AbstractVector{UInt8})
    SHA.update!(sink.context, bytes)
    sink.count += length(bytes)
    length(bytes)
end

function Base.write(sink::_HashSink, bytes::Base.CodeUnits)
    SHA.update!(sink.context, bytes)
    sink.count += length(bytes)
    length(bytes)
end

function _finish_hash!(sink::_HashSink)
    sink.count, bytes2hex(SHA.digest!(sink.context))
end

function _measure_emission(emitter::Function)
    sink = _HashSink()
    emitter(sink)
    _finish_hash!(sink)
end

function _canonical_measure(value)
    _measure_emission(io -> write_canonical_json(io, value))
end

function _canonical_sha256(value)
    _count, digest = _canonical_measure(value)
    digest
end

function _sha256(raw::AbstractVector{UInt8})
    bytes2hex(SHA.sha256(raw))
end

"""Parse the exact identity value language and optionally require canonical bytes."""
function parse_exact_json_bytes(raw::AbstractVector{UInt8};
                                require_canonical::Bool = true)
    bytes = Vector{UInt8}(raw)
    text = String(copy(bytes))
    isvalid(text) || _reject("exact JSON is not valid UTF-8")
    value = try
        CanonicalIdentity.loads_exact_json(text)
    catch error
        _reject("exact JSON parser rejected input: " * sprint(showerror, error))
    end
    if require_canonical && canonical_stream_bytes(value) != bytes
        _reject("exact JSON bytes are not canonical")
    end
    value
end

function _document_digest(tag, schema, body)
    _canonical_sha256(Any[String(tag), String(schema), body])
end

function validate_artifact_reference(reference)
    fields = (
        "schema", "artifact_id", "artifact_schema", "media_type",
        "byte_count", "sha256")
    object = _require_keys(reference, fields, "artifact reference")
    object["schema"] == ARTIFACT_REFERENCE_SCHEMA ||
        _reject("artifact reference schema changed")
    _require_string(
        object["artifact_id"], _ARTIFACT_ID_RE, "artifact reference ID")
    _require_string(
        object["artifact_schema"], _PROFILE_RE,
        "artifact reference profile")
    _require_string(
        object["media_type"], _MEDIA_TYPE_RE,
        "artifact reference media type")
    _require_nonnegative_integer(
        object["byte_count"], "artifact reference byte count")
    _require_string(
        object["sha256"], _SHA256_RE, "artifact reference digest")
    object
end

function _reference_matches_bytes(reference, raw, label)
    validate_artifact_reference(reference)
    reference["byte_count"] == length(raw) ||
        _unresolved(label * " byte count differs from its reference")
    reference["sha256"] == _sha256(raw) ||
        _unresolved(label * " digest differs from its reference")
    nothing
end

function validate_profile_registry(document)
    fields = (
        "schema", "canonicalizer", "digest_algorithm", "registry_id",
        "body")
    object = _require_keys(document, fields, "profile registry")
    object["schema"] == PROFILE_REGISTRY_SCHEMA ||
        _reject("profile registry schema changed")
    object["canonicalizer"] == "autotqft-exact-json@v1" ||
        _reject("profile registry canonicalizer changed")
    object["digest_algorithm"] == "sha256" ||
        _reject("profile registry digest algorithm changed")
    expected_id = _REGISTRY_PREFIX * _document_digest(
        _REGISTRY_TAG, PROFILE_REGISTRY_SCHEMA, object["body"])
    object["registry_id"] == expected_id ||
        _reject("profile registry ID does not bind its complete body")

    body_fields = (
        "activation", "authority", "profiles",
        "caller_selected_validator_authority", "scientific_authority",
        "admission_authority", "writer_authority", "product_authority")
    body = _require_keys(object["body"], body_fields, "profile registry body")
    body["activation"] == "proposal-only" ||
        _reject("profile registry activation changed")
    body["authority"] ==
        "compiled_profile_descriptors_no_verdict_no_release_authority" ||
        _reject("profile registry authority changed")
    for flag in (
            "caller_selected_validator_authority", "scientific_authority",
            "admission_authority", "writer_authority", "product_authority")
        _require_false(body[flag], "profile registry " * flag)
    end

    profiles = body["profiles"]
    profiles isa AbstractVector && !isempty(profiles) ||
        _reject("profile registry has no profiles")
    profile_fields = (
        "artifact_schema", "media_type", "byte_validation_profile",
        "identity_validation_profile", "dependency_extraction_profile",
        "dependency_rules")
    rule_fields = ("role", "target_artifact_schemas")
    profile_names = String[]
    for profile in profiles
        row = _require_keys(profile, profile_fields, "profile descriptor")
        push!(profile_names, _require_string(
            row["artifact_schema"], _PROFILE_RE, "artifact profile name"))
        _require_string(
            row["media_type"], _MEDIA_TYPE_RE, "profile media type")
        for field in (
                "byte_validation_profile", "identity_validation_profile",
                "dependency_extraction_profile")
            _require_string(row[field], _PROFILE_RE, field)
        end
        rules = row["dependency_rules"]
        rules isa AbstractVector ||
            _reject("profile dependency rules are not an array")
        roles = String[]
        for rule in rules
            rule_object = _require_keys(
                rule, rule_fields, "profile dependency rule")
            push!(roles, _require_string(
                rule_object["role"], _ROLE_RE, "dependency role"))
            targets = rule_object["target_artifact_schemas"]
            targets isa AbstractVector && !isempty(targets) ||
                _reject("dependency rule has no target profiles")
            target_names = [
                _require_string(target, _PROFILE_RE, "dependency target")
                for target in targets]
            target_names == sort(unique(target_names)) ||
                _reject("dependency target profiles are not a canonical set")
        end
        roles == sort(unique(roles)) ||
            _reject("profile dependency roles are not a canonical set")
    end
    profile_names == sort(unique(profile_names)) ||
        _reject("profile descriptors are not a canonical unique set")
    known = Set(profile_names)
    for profile in profiles, rule in profile["dependency_rules"]
        all(target -> target in known, rule["target_artifact_schemas"]) ||
            _reject("dependency rule targets an unregistered profile")
    end
    object
end

function _edge_key(edge)
    (
        String(edge["dependent_artifact_id"]),
        String(edge["occurrence"]),
        String(edge["role"]),
        String(edge["dependency_artifact_id"]),
    )
end

function _validate_manifest_graph(body, artifact_ids, registry_id)
    roots = body["roots"]
    roots isa AbstractVector && !isempty(roots) ||
        _reject("closure has no roots")
    root_ids = [
        _require_string(root, _ARTIFACT_ID_RE, "closure root")
        for root in roots]
    root_ids == sort(unique(root_ids)) ||
        _reject("closure roots are not a canonical unique set")
    all(root -> root in artifact_ids, root_ids) ||
        _reject("closure root is absent from the artifact index")
    registry_id in root_ids &&
        _reject("profile registry cannot be a logical root")

    edges = body["dependency_occurrences"]
    edges isa AbstractVector ||
        _reject("dependency occurrences are not an array")
    edge_fields = (
        "dependent_artifact_id", "occurrence", "role",
        "dependency_artifact_id")
    occurrence_keys = Tuple{String,String}[]
    for edge in edges
        row = _require_keys(edge, edge_fields, "dependency occurrence")
        dependent = _require_string(
            row["dependent_artifact_id"], _ARTIFACT_ID_RE,
            "dependent artifact ID")
        occurrence = _require_string(
            row["occurrence"], _OCCURRENCE_RE,
            "dependency occurrence key")
        _require_string(row["role"], _ROLE_RE, "dependency role")
        dependency = _require_string(
            row["dependency_artifact_id"], _ARTIFACT_ID_RE,
            "dependency artifact ID")
        dependent in artifact_ids && dependency in artifact_ids ||
            _reject("dependency occurrence has an unindexed endpoint")
        registry_id in (dependent, dependency) &&
            _reject("profile registry cannot be a record dependency")
        push!(occurrence_keys, (dependent, occurrence))
    end
    collect(edges) == sort(collect(edges); by = _edge_key) ||
        _reject("dependency occurrences are not in canonical order")
    length(occurrence_keys) == length(unique(occurrence_keys)) ||
        _reject("dependency occurrence key is repeated")

    graph_ids = setdiff(artifact_ids, Set([registry_id]))
    outgoing = Dict(id => String[] for id in graph_ids)
    indegree = Dict(id => 0 for id in graph_ids)
    for edge in edges
        dependent = String(edge["dependent_artifact_id"])
        dependency = String(edge["dependency_artifact_id"])
        push!(outgoing[dependent], dependency)
        indegree[dependency] += 1
    end
    queue = sort([id for id in graph_ids if indegree[id] == 0])
    queue_index = 1
    visited_count = 0
    while queue_index <= length(queue)
        current = queue[queue_index]
        queue_index += 1
        visited_count += 1
        for dependency in outgoing[current]
            indegree[dependency] -= 1
            indegree[dependency] == 0 && push!(queue, dependency)
        end
    end
    visited_count == length(graph_ids) ||
        _reject("artifact dependency graph contains a cycle")

    reachable = Set{String}()
    stack = copy(root_ids)
    while !isempty(stack)
        current = pop!(stack)
        current in reachable && continue
        push!(reachable, current)
        append!(stack, outgoing[current])
    end
    reachable == graph_ids ||
        _reject("artifact index is not exactly the root dependency closure")
    nothing
end

function validate_closure_manifest(document)
    fields = (
        "schema", "canonicalizer", "digest_algorithm", "manifest_id",
        "body")
    object = _require_keys(document, fields, "closure manifest")
    object["schema"] == CLOSURE_MANIFEST_SCHEMA ||
        _reject("closure manifest schema changed")
    object["canonicalizer"] == "autotqft-exact-json@v1" ||
        _reject("closure manifest canonicalizer changed")
    object["digest_algorithm"] == "sha256" ||
        _reject("closure manifest digest algorithm changed")
    expected_id = _MANIFEST_PREFIX * _document_digest(
        _MANIFEST_TAG, CLOSURE_MANIFEST_SCHEMA, object["body"])
    object["manifest_id"] == expected_id ||
        _reject("closure manifest ID does not bind its complete body")

    body_fields = (
        "activation", "authority", "reference_schema", "profile_registry",
        "roots", "artifact_index", "dependency_occurrences",
        "artifact_count", "dependency_occurrence_count",
        "unresolved_behavior", "collision_policy", "scientific_authority",
        "category_identity_authority", "admission_authority",
        "writer_authority", "product_authority")
    body = _require_keys(object["body"], body_fields, "closure manifest body")
    body["activation"] == "proposal-only" ||
        _reject("closure activation changed")
    body["authority"] ==
        "exact_byte_closure_no_verdict_no_identity_no_admission_no_writer" ||
        _reject("closure authority changed")
    body["reference_schema"] == ARTIFACT_REFERENCE_SCHEMA ||
        _reject("closure reference schema changed")
    body["unresolved_behavior"] ==
        "missing_or_corrupt_bytes_publish_no_root_and_emit_no_scientific_verdict" ||
        _reject("closure unresolved behavior changed")
    body["collision_policy"] ==
        "equal_artifact_id_unequal_exact_bytes_retain_both_quarantine_and_publish_no_root" ||
        _reject("closure collision policy changed")
    for flag in (
            "scientific_authority", "category_identity_authority",
            "admission_authority", "writer_authority", "product_authority")
        _require_false(body[flag], "closure " * flag)
    end

    index = body["artifact_index"]
    index isa AbstractVector && length(index) >= 2 ||
        _reject("closure artifact index is too small")
    references = Dict{String,Dict{String,Any}}()
    index_ids = String[]
    for reference in index
        validate_artifact_reference(reference)
        artifact_id = String(reference["artifact_id"])
        haskey(references, artifact_id) &&
            _reject("closure artifact index repeats an identity")
        references[artifact_id] = Dict{String,Any}(reference)
        push!(index_ids, artifact_id)
    end
    index_ids == sort(index_ids) ||
        _reject("closure artifact index is not in canonical order")

    registry_reference = validate_artifact_reference(body["profile_registry"])
    registry_id = String(registry_reference["artifact_id"])
    registry_reference["artifact_schema"] == PROFILE_REGISTRY_SCHEMA &&
        registry_reference["media_type"] == "application/json" ||
        _reject("closure profile registry has the wrong profile")
    haskey(references, registry_id) &&
        references[registry_id] == registry_reference ||
        _reject("profile registry is not an exact indexed artifact")

    _require_nonnegative_integer(body["artifact_count"], "artifact count")
    _require_nonnegative_integer(
        body["dependency_occurrence_count"],
        "dependency occurrence count")
    body["artifact_count"] == length(index) ||
        _reject("closure artifact count changed")
    body["dependency_occurrence_count"] ==
        length(body["dependency_occurrences"]) ||
        _reject("closure dependency occurrence count changed")
    _validate_manifest_graph(body, Set(index_ids), registry_id)
    object
end

function _expected_wire_occurrence(index::Int)
    "identity-" * lpad(string(index), 8, '0')
end

"""Validate one fully tagged bridge wire tree and return its links in order."""
function validate_wire(value)
    links = Dict{String,Any}[]
    function visit(item)
        object = _require_dict(item, "wire value")
        haskey(object, "wire_type") && object["wire_type"] isa AbstractString ||
            _reject("wire value lacks a string tag")
        wire_type = String(object["wire_type"])
        if wire_type in ("identity", "identity_reference")
            _require_keys(
                object,
                ("wire_type", "occurrence", "original_identity_id", "artifact"),
                "wire identity link")
            _require_string(
                object["occurrence"], _WIRE_OCCURRENCE_RE,
                "wire link occurrence")
            object["original_identity_id"] isa AbstractString &&
                !isempty(object["original_identity_id"]) ||
                _reject("wire link original identity ID is invalid")
            reference = validate_artifact_reference(object["artifact"])
            reference["artifact_schema"] == IDENTITY_NODE_SCHEMA &&
                reference["media_type"] == "application/json" ||
                _reject("wire identity link has a mistyped target")
            push!(links, Dict{String,Any}(object))
        elseif wire_type == "null"
            _require_keys(object, ("wire_type",), "wire null")
        elseif wire_type == "boolean"
            _require_keys(object, ("wire_type", "value"), "wire Boolean")
            object["value"] isa Bool ||
                _reject("wire Boolean has a non-Boolean value")
        elseif wire_type == "integer"
            _require_keys(object, ("wire_type", "value"), "wire integer")
            object["value"] isa Integer && !(object["value"] isa Bool) ||
                _reject("wire integer has a non-integer value")
        elseif wire_type == "string"
            _require_keys(object, ("wire_type", "value"), "wire string")
            object["value"] isa AbstractString ||
                _reject("wire string has a non-string value")
            CanonicalIdentity.canonical_json(object["value"])
        elseif wire_type == "array"
            _require_keys(object, ("wire_type", "items"), "wire array")
            object["items"] isa AbstractVector ||
                _reject("wire array items are not an array")
            for child in object["items"]
                visit(child)
            end
        elseif wire_type == "object"
            _require_keys(object, ("wire_type", "members"), "wire object")
            members = object["members"]
            members isa AbstractVector ||
                _reject("wire object members are not an array")
            prior = nothing
            for member in members
                row = _require_keys(member, ("key", "value"), "wire member")
                row["key"] isa AbstractString ||
                    _reject("wire member key is not a string")
                key = String(row["key"])
                CanonicalIdentity.canonical_json(key)
                prior === nothing || key > prior ||
                    _reject("wire object members are not canonical")
                prior = key
                visit(row["value"])
            end
        else
            _reject("wire value has an unknown tag")
        end
        nothing
    end
    visit(value)
    for (zero_based, link) in enumerate(links)
        link["occurrence"] == _expected_wire_occurrence(zero_based - 1) ||
            _reject("wire identity occurrences are not canonical")
    end
    links
end

function _wire_object_members(wire, label)
    object = _require_dict(wire, label)
    object["wire_type"] == "object" || _reject(label * " is not an object")
    Dict(String(row["key"]) => row["value"] for row in object["members"])
end

function _link_free_wire_value(wire, label)
    object = _require_dict(wire, label)
    wire_type = get(object, "wire_type", nothing)
    wire_type in ("identity", "identity_reference") &&
        _reject(label * " contains an identity link")
    wire_type == "null" && return nothing
    wire_type in ("boolean", "integer", "string") && return object["value"]
    wire_type == "array" && return [
        _link_free_wire_value(item, label) for item in object["items"]]
    wire_type == "object" && return Dict(
        String(row["key"]) => _link_free_wire_value(row["value"], label)
        for row in object["members"])
    _reject(label * " has an invalid wire value")
end

function _validate_node_document(document)
    fields = ("schema", "canonicalizer", "digest_algorithm", "node_id", "body")
    object = _require_keys(document, fields, "identity-node document")
    object["schema"] == IDENTITY_NODE_SCHEMA ||
        _reject("bridge artifact is not an identity node")
    object["canonicalizer"] == "autotqft-exact-json@v1" ||
        _reject("identity-node canonicalizer changed")
    object["digest_algorithm"] == "sha256" ||
        _reject("identity-node digest algorithm changed")
    expected = _NODE_PREFIX * _document_digest(
        _NODE_TAG, IDENTITY_NODE_SCHEMA, object["body"])
    object["node_id"] == expected ||
        _reject("identity-node ID does not bind its complete body")
    body_fields = (
        "activation", "authority", "original_identity_id", "packed_identity",
        "identity_dependency_occurrence_count",
        "complete_envelope_semantics_preserved", "scientific_authority",
        "category_identity_authority", "equivalence_authority",
        "admission_authority", "writer_authority", "product_authority")
    body = _require_keys(object["body"], body_fields, "identity-node body")
    body["activation"] == "differential-only" ||
        _reject("identity-node activation changed")
    body["authority"] ==
        "differential_transport_of_one_complete_identity_no_scientific_authority" ||
        _reject("identity-node authority changed")
    body["original_identity_id"] isa AbstractString &&
        !isempty(body["original_identity_id"]) ||
        _reject("identity-node original identity ID is invalid")
    links = validate_wire(body["packed_identity"])
    _require_nonnegative_integer(
        body["identity_dependency_occurrence_count"],
        "identity-node dependency count")
    body["identity_dependency_occurrence_count"] == length(links) ||
        _reject("identity-node dependency count changed")
    body["complete_envelope_semantics_preserved"] === true ||
        _reject("identity-node exact semantics flag changed")
    for flag in (
            "scientific_authority", "category_identity_authority",
            "equivalence_authority", "admission_authority",
            "writer_authority", "product_authority")
        _require_false(body[flag], "identity-node " * flag)
    end

    members = _wire_object_members(body["packed_identity"], "packed identity")
    identity_fields = Set([
        "schema", "domain", "namespace", "canonicalizer",
        "digest_algorithm", "digest", "id", "payload"])
    Set(keys(members)) == identity_fields ||
        _reject("packed identity has the wrong complete-envelope fields")
    metadata = Dict(
        key => _link_free_wire_value(members[key], "packed identity metadata")
        for key in setdiff(identity_fields, Set(["payload"])))
    metadata["schema"] == "canonical-identity@v1" ||
        _reject("packed identity schema changed")
    metadata["canonicalizer"] == "autotqft-exact-json@v1" ||
        _reject("packed identity canonicalizer changed")
    metadata["digest_algorithm"] == "sha256" ||
        _reject("packed identity digest algorithm changed")
    _require_string(metadata["digest"], _SHA256_RE, "packed identity digest")
    metadata["id"] == body["original_identity_id"] ||
        _reject("packed identity differs from its node address")
    try
        CanonicalIdentity.canonical_envelope(
            metadata["domain"], metadata["namespace"], Dict{String,Any}())
        CanonicalIdentity.identity_id(metadata["namespace"], metadata["digest"]) ==
            metadata["id"] ||
            _reject("packed identity ID does not bind namespace and digest")
    catch error
        error isa ReplayRejected && rethrow()
        _reject("packed identity domain or namespace is invalid")
    end
    object
end

function _validate_root_document(document)
    fields = ("schema", "canonicalizer", "digest_algorithm", "root_id", "body")
    object = _require_keys(document, fields, "logical-root document")
    object["schema"] == LOGICAL_ROOT_SCHEMA ||
        _reject("bridge artifact is not a logical root")
    object["canonicalizer"] == "autotqft-exact-json@v1" ||
        _reject("logical-root canonicalizer changed")
    object["digest_algorithm"] == "sha256" ||
        _reject("logical-root digest algorithm changed")
    expected = _ROOT_PREFIX * _document_digest(
        _ROOT_TAG, LOGICAL_ROOT_SCHEMA, object["body"])
    object["root_id"] == expected ||
        _reject("logical-root ID does not bind its complete body")
    body_fields = (
        "activation", "authority", "root_profile", "expanded_root_schema",
        "expanded_root_byte_count", "expanded_root_sha256", "packed_root",
        "identity_occurrence_count", "exact_expanded_bytes_required",
        "scientific_authority", "category_identity_authority",
        "equivalence_authority", "admission_authority", "writer_authority",
        "product_authority")
    body = _require_keys(object["body"], body_fields, "logical-root body")
    body["activation"] == "differential-only" ||
        _reject("logical-root activation changed")
    body["authority"] ==
        "differential_transport_of_exact_logical_root_no_scientific_authority" ||
        _reject("logical-root authority changed")
    _require_string(body["root_profile"], _PROFILE_RE, "root profile")
    _require_string(
        body["expanded_root_schema"], _PROFILE_RE, "expanded root schema")
    _require_nonnegative_integer(
        body["expanded_root_byte_count"], "expanded root byte count")
    body["expanded_root_byte_count"] > 0 ||
        _reject("expanded root must be nonempty")
    _require_string(
        body["expanded_root_sha256"], _SHA256_RE, "expanded root digest")
    links = validate_wire(body["packed_root"])
    _require_nonnegative_integer(
        body["identity_occurrence_count"], "root identity occurrence count")
    body["identity_occurrence_count"] == length(links) ||
        _reject("logical-root identity occurrence count changed")
    body["exact_expanded_bytes_required"] === true ||
        _reject("logical-root exact-byte requirement changed")
    for flag in (
            "scientific_authority", "category_identity_authority",
            "equivalence_authority", "admission_authority",
            "writer_authority", "product_authority")
        _require_false(body[flag], "logical-root " * flag)
    end
    members = _wire_object_members(body["packed_root"], "packed logical root")
    haskey(members, "schema") ||
        _reject("packed logical root has no schema member")
    _link_free_wire_value(members["schema"], "expanded root schema") ==
        body["expanded_root_schema"] ||
        _reject("packed logical root changed its expanded schema")
    object
end

function _bridge_dependencies(document, artifact_id)
    if document["schema"] == IDENTITY_NODE_SCHEMA
        role = "identity_dependency"
        wire = document["body"]["packed_identity"]
    elseif document["schema"] == LOGICAL_ROOT_SCHEMA
        role = "root_identity"
        wire = document["body"]["packed_root"]
    else
        _reject("bridge dependency extraction received an unknown document")
    end
    [DependencyOccurrence(
        String(artifact_id), String(link["occurrence"]), role,
        String(link["artifact"]["artifact_id"]))
     for link in validate_wire(wire)]
end

function _handler_matches_descriptor(handler::ProfileHandler, descriptor)
    handler.artifact_schema == descriptor["artifact_schema"] &&
        handler.byte_validation_profile == descriptor["byte_validation_profile"] &&
        handler.identity_validation_profile ==
            descriptor["identity_validation_profile"] &&
        handler.dependency_extraction_profile ==
            descriptor["dependency_extraction_profile"]
end

function _profile_rules(descriptor)
    Dict(
        String(rule["role"]) => Set(String.(rule["target_artifact_schemas"]))
        for rule in descriptor["dependency_rules"])
end

function _require_exact_bridge_rules(descriptor, role)
    rules = descriptor["dependency_rules"]
    length(rules) == 1 ||
        _reject("bridge profile must declare exactly one dependency rule")
    rule = rules[1]
    rule["role"] == role &&
        rule["target_artifact_schemas"] == Any[IDENTITY_NODE_SCHEMA] ||
        _reject("bridge profile dependency rule changed")
    nothing
end

function _require_exact_source_descriptor(descriptor, schema, media_type)
    descriptor["artifact_schema"] == schema &&
        descriptor["media_type"] == media_type &&
        descriptor["byte_validation_profile"] == "exact-opaque-bytes@v1" &&
        descriptor["identity_validation_profile"] ==
            "existing-opaque-artifact-identity-" * schema * "@v1" &&
        descriptor["dependency_extraction_profile"] ==
            "no-dependencies@v1" &&
        descriptor["dependency_rules"] isa AbstractVector &&
        isempty(descriptor["dependency_rules"]) ||
        _reject("opaque source profile descriptor changed")
    nothing
end

function _require_exact_runtime_descriptor(descriptor)
    descriptor["artifact_schema"] == RUNTIME_CONTRACT_SCHEMA &&
        descriptor["media_type"] == "application/json" &&
        descriptor["byte_validation_profile"] ==
            "autotqft-exact-json@v1" &&
        descriptor["identity_validation_profile"] ==
            "existing-exact-document-identity-" *
            RUNTIME_CONTRACT_SCHEMA * "@v1" &&
        descriptor["dependency_extraction_profile"] ==
            "exact-compact-reference-occurrences@v1" ||
        _reject("Runtime profile descriptor changed")
    rules = descriptor["dependency_rules"]
    expected = (
        ("runtime_base_contract", ("json-document-source@v1",)),
        ("runtime_component_registry", ("json-document-source@v1",)),
        ("validator_component", (
            "implementation-source@v1",
            "json-document-source@v1",
            "json-schema-source@v1",
            "julia-source@v1",
            "python-source@v1",
        )),
    )
    rules isa AbstractVector && length(rules) == length(expected) ||
        _reject("Runtime profile dependency rules changed")
    for (rule, (role, targets)) in zip(rules, expected)
        _require_keys(
            rule, ("role", "target_artifact_schemas"),
            "Runtime profile dependency rule")
        rule["role"] == role &&
            rule["target_artifact_schemas"] == collect(targets) ||
            _reject("Runtime profile dependency rule changed")
    end
    nothing
end

function _require_exact_json_descriptor(descriptor, schema)
    schema = String(schema)
    descriptor["artifact_schema"] == schema &&
        descriptor["media_type"] == "application/json" &&
        descriptor["byte_validation_profile"] ==
            "autotqft-exact-json@v1" &&
        descriptor["identity_validation_profile"] ==
            "existing-exact-document-identity-" * schema * "@v1" &&
        descriptor["dependency_extraction_profile"] ==
            "exact-compact-reference-occurrences@v1" ||
        _reject("exact-JSON profile descriptor changed for " * schema)
    expected_rules = get(_FIXED_EXACT_JSON_PROFILE_RULES, schema, nothing)
    expected_rules === nothing &&
        _reject("exact-JSON profile is outside the fixed scalar/A1 universe")
    rules = descriptor["dependency_rules"]
    rules isa AbstractVector && length(rules) == length(expected_rules) ||
        _reject("exact-JSON profile dependency rules changed for " * schema)
    for (rule, (role, targets)) in zip(rules, expected_rules)
        _require_keys(
            rule, ("role", "target_artifact_schemas"),
            "exact-JSON profile dependency rule")
        rule["role"] == role &&
            rule["target_artifact_schemas"] == collect(targets) ||
            _reject(
                "exact-JSON profile dependency rule changed for " * schema)
    end
    nothing
end

function _expected_source_profile(logical_name::String)
    if endswith(logical_name, ".jl")
        return "julia-source@v1", "text/plain"
    elseif endswith(logical_name, ".json") &&
            (occursin("/schemas/", logical_name) ||
             endswith(logical_name, ".schema.json"))
        return "json-schema-source@v1", "application/json"
    elseif endswith(logical_name, ".json")
        return "json-document-source@v1", "application/json"
    elseif endswith(logical_name, ".py")
        return "python-source@v1", "text/plain"
    end
    "implementation-source@v1", "text/plain"
end

function _runtime_component_id(logical_name::String, digest::String)
    _RUNTIME_COMPONENT_PREFIX * _canonical_sha256(
        Any[_RUNTIME_COMPONENT_TAG, logical_name, digest])
end

function _validate_profile_component_binding(binding, expected_binding)
    try
        CanonicalIdentity.validate_identity(
            binding;
            expected_domain = _EFFECTIVE_COMPONENT_DOMAIN,
            expected_namespace = _EFFECTIVE_COMPONENT_NAMESPACE)
    catch error
        _reject("Runtime component binding is not a canonical identity: " *
                sprint(showerror, error))
    end
    payload = _require_keys(
        binding["payload"],
        (
            "schema", "effective_registry", "source_registry", "role",
            "scope", "implementation_id", "component",
            "released_authority", "product_authority",
        ),
        "Runtime component-binding payload")
    payload["schema"] == "atlas-effective-validator-component-body@v2" ||
        _reject("Runtime component-binding schema changed")
    payload["role"] == _COMPONENT_ROLE ||
        _reject("Runtime component-binding role changed")
    payload["scope"] == _COMPONENT_SCOPE ||
        _reject("Runtime component-binding scope changed")
    _require_false(
        payload["released_authority"],
        "Runtime component-binding released authority")
    _require_false(
        payload["product_authority"],
        "Runtime component-binding product authority")

    effective = _require_keys(
        payload["effective_registry"],
        ("schema", "registry_version", "semantic_sha256"),
        "effective component-registry binding")
    effective == Dict{String,Any}(
        "schema" => _EFFECTIVE_COMPONENT_SCHEMA,
        "registry_version" => _EFFECTIVE_COMPONENT_VERSION,
        "semantic_sha256" => expected_binding.effective) ||
        _reject("effective component-registry binding changed")
    source = _require_keys(
        payload["source_registry"],
        ("schema", "registry_version", "semantic_sha256"),
        "source component-registry binding")
    source == Dict{String,Any}(
        "schema" => _SOURCE_COMPONENT_SCHEMA,
        "registry_version" => _SOURCE_COMPONENT_VERSION,
        "semantic_sha256" => expected_binding.source) ||
        _reject("source component-registry binding changed")

    component = _require_keys(
        payload["component"],
        (
            "role", "component_profile", "entrypoint",
            "semantic_contract", "call_signature", "supported_scopes",
            "unsupported_scope_semantics", "dependency_paths",
            "dependency_sha256", "implementation_status",
        ),
        "Runtime profile component")
    component["role"] == _COMPONENT_ROLE ||
        _reject("Runtime profile-component role changed")
    component["component_profile"] ==
        "exact-closed-artifact-scalar-a1-profile-compiler@candidate-1" ||
        _reject("Runtime profile-component type changed")
    entrypoint = _require_keys(
        component["entrypoint"], ("module", "callable"),
        "Runtime profile-component entrypoint")
    entrypoint == Dict{String,Any}(
        "module" => "solver_verifier_cr1_adapter",
        "callable" => "compile_scalar_a1_profile_registry_candidate") ||
        _reject("Runtime profile-component entrypoint changed")
    component["semantic_contract"] ==
        "fixed-30-schema-scalar-category-a1-and-complete-envelope-" *
        "differential-profile-role-target-universe-with-exact-byte-" *
        "validation-and-dependency-extraction@v1" ||
        _reject("Runtime profile-component semantic contract changed")
    component["call_signature"] ==
        "no-input-to-immutable-process-local-profile-registry@v1" ||
        _reject("Runtime profile-component call signature changed")
    component["supported_scopes"] == Any[_COMPONENT_SCOPE] ||
        _reject("Runtime profile-component scopes changed")
    component["unsupported_scope_semantics"] == "fail_closed" ||
        _reject("Runtime profile-component unsupported-scope policy changed")
    component["dependency_paths"] == collect(_RUNTIME_DEPENDENCY_PATHS) ||
        _reject("Runtime profile-component dependency set changed")
    _require_string(
        component["dependency_sha256"], _SHA256_RE,
        "Runtime profile-component dependency digest")
    component["implementation_status"] ==
        "fixed_scalar_a1_cr1_profile_component_candidate_not_released" ||
        _reject("Runtime profile-component release status changed")

    expected_implementation_id = _canonical_sha256(Dict{String,Any}(
        "source_registry" => source,
        "component" => component))
    payload["implementation_id"] == expected_implementation_id ||
        _reject("Runtime implementation ID does not bind its component")
    component
end

# `require_fixed_candidate=false` exists only for focused structural mutation
# qualification.  The archive-facing built-in profile never disables the
# frozen Runtime ID check, so a source/runtime/manifest substitution cannot
# acquire independent evidence merely by reminting every attacker-controlled
# content address.
function _validate_runtime_document(
        document; require_fixed_candidate::Bool = true)
    object = _require_keys(
        document,
        ("schema", "canonicalizer", "digest_algorithm", "runtime_id", "body"),
        "Runtime contract")
    object["schema"] == RUNTIME_CONTRACT_SCHEMA ||
        _reject("Runtime contract schema changed")
    object["canonicalizer"] == "autotqft-exact-json@v1" ||
        _reject("Runtime contract canonicalizer changed")
    object["digest_algorithm"] == "sha256" ||
        _reject("Runtime contract digest algorithm changed")
    body = _require_keys(
        object["body"],
        (
            "activation", "authority", "base_runtime_contract",
            "effective_component_registry", "profile_registry",
            "profile_component_binding", "components",
            "exact_source_bytes_required", "caller_selected_callbacks",
            "scientific_authority", "admission_authority",
            "writer_authority", "product_authority",
        ),
        "Runtime contract body")
    body["activation"] == "release-candidate" ||
        _reject("Runtime contract activation changed")
    body["authority"] == _RUNTIME_AUTHORITY ||
        _reject("Runtime contract authority changed")
    body["exact_source_bytes_required"] === true ||
        _reject("Runtime contract no longer requires exact source bytes")
    _require_false(
        body["caller_selected_callbacks"],
        "Runtime caller-selected callback authority")
    for flag in (
            "scientific_authority", "admission_authority",
            "writer_authority", "product_authority")
        _require_false(body[flag], "Runtime contract " * flag)
    end
    expected_id = _RUNTIME_PREFIX * _canonical_sha256(
        Any[_RUNTIME_TAG, body])
    object["runtime_id"] == expected_id ||
        _reject("Runtime ID does not bind its complete body")
    expected_binding = if require_fixed_candidate
        get(_FIXED_RUNTIME_COMPONENT_BINDINGS, object["runtime_id"], nothing)
    else
        # Structural mutation tests retain the historical fixed component
        # proposition but deliberately do not acquire archive authority.
        _FIXED_RUNTIME_COMPONENT_BINDINGS[_FIXED_RUNTIME_ID]
    end
    expected_binding === nothing &&
        _reject("Runtime contract substituted every frozen v2 candidate")
    profile_registry = _require_keys(
        body["profile_registry"], ("schema", "registry_id"),
        "Runtime profile-registry binding")
    profile_registry == Dict{String,Any}(
        "schema" => PROFILE_REGISTRY_SCHEMA,
        "registry_id" => _FIXED_PROFILE_REGISTRY_ID) ||
        _reject("Runtime contract changed its fixed profile registry")

    component = _validate_profile_component_binding(
        body["profile_component_binding"], expected_binding)
    rows = body["components"]
    rows isa AbstractVector ||
        _reject("Runtime source components are not an array")
    expected_names = sort(unique(vcat(
        collect(_RUNTIME_DEPENDENCY_PATHS),
        collect(_RUNTIME_SELECTION_PATHS))))
    length(_RUNTIME_DEPENDENCY_PATHS) == 39 &&
        length(_RUNTIME_SELECTION_PATHS) == 21 &&
        length(expected_names) == 60 ||
        _reject("compiled Runtime source proposition is internally inconsistent")
    length(rows) == length(expected_names) ||
        _reject("Runtime source closure has the wrong cardinality")
    references = Dict{String,Dict{String,Any}}()
    logical_names = String[]
    profile_counts = Dict(schema => 0 for (schema, _media) in _SOURCE_PROFILE_ROWS)
    for row in rows
        item = _require_keys(
            row, ("logical_name", "artifact"), "Runtime source row")
        logical_name = item["logical_name"]
        logical_name isa AbstractString && !isempty(logical_name) ||
            _reject("Runtime source logical name is invalid")
        name = String(logical_name)
        reference = Dict{String,Any}(validate_artifact_reference(item["artifact"]))
        expected_schema, expected_media = _expected_source_profile(name)
        reference["artifact_schema"] == expected_schema &&
            reference["media_type"] == expected_media ||
            _reject("Runtime source path has the wrong profile or media type")
        reference["artifact_id"] ==
            _runtime_component_id(name, String(reference["sha256"])) ||
            _reject("Runtime source reference does not bind path and digest")
        haskey(references, name) &&
            _reject("Runtime source logical name is repeated")
        references[name] = reference
        push!(logical_names, name)
        profile_counts[expected_schema] += 1
    end
    logical_names == expected_names ||
        _reject("Runtime source closure is not the exact canonical union")
    profile_counts == Dict(
        "implementation-source@v1" => 3,
        "json-document-source@v1" => 4,
        "json-schema-source@v1" => 16,
        "julia-source@v1" => 5,
        "python-source@v1" => 32) ||
        _reject("Runtime source profile breakdown changed")

    dependency_rows = Any[
        Dict{String,Any}(
            "path" => name,
            "sha256" => references[name]["sha256"])
        for name in _RUNTIME_DEPENDENCY_PATHS]
    component["dependency_sha256"] ==
        _sha256(canonical_stream_bytes(dependency_rows)) ||
        _reject("Runtime component digest differs from archive-bound source bytes")

    base_reference = Dict{String,Any}(
        validate_artifact_reference(body["base_runtime_contract"]))
    effective_reference = Dict{String,Any}(
        validate_artifact_reference(body["effective_component_registry"]))
    base_reference["artifact_schema"] == "json-document-source@v1" &&
        base_reference["media_type"] == "application/json" ||
        _reject("Runtime base contract has the wrong source profile")
    effective_reference["artifact_schema"] == "json-document-source@v1" &&
        effective_reference["media_type"] == "application/json" ||
        _reject("Runtime effective registry has the wrong source profile")
    base_reference == references[
        "prototype/atlas_runtime_contract_v1_candidate.json"] ||
        _reject("Runtime base contract differs from its source component")
    effective_reference == references[
        "prototype/atlas_validator_component_effective_v14_candidate.json"] ||
        _reject("Runtime effective registry differs from its source component")

    object
end

function _path_occurrence(path)
    tokens = String[]
    for value in path
        if value isa Integer
            push!(tokens, "i" * string(value))
        else
            push!(tokens, "s" * bytes2hex(codeunits(String(value))))
        end
    end
    "p:" * join(tokens, ".")
end

function _is_artifact_reference(value)
    value isa AbstractDict || return false
    all(key -> key isa AbstractString, keys(value)) || return false
    Set(String.(keys(value))) == Set((
        "schema", "artifact_id", "artifact_schema", "media_type",
        "byte_count", "sha256")) || return false
    value["schema"] == ARTIFACT_REFERENCE_SCHEMA
end

function _reference_role(path)
    for value in Iterators.reverse(path)
        value isa AbstractString || continue
        field = String(value)
        if field == "artifact" && any(item -> item == "components", path)
            return "validator_component"
        end
        return get(
            _COMPACT_REFERENCE_FIELD_ROLES, field, "embedded_artifact")
    end
    "embedded_artifact"
end

function _visit_compact_references(visitor, value, path = ())
    if _is_artifact_reference(value)
        visitor(validate_artifact_reference(value), path)
        return
    end
    if value isa AbstractDict
        all(key -> key isa AbstractString, keys(value)) ||
            _reject("exact JSON object has a non-string key")
        for key in sort(String.(collect(keys(value))))
            _visit_compact_references(visitor, value[key], (path..., key))
        end
    elseif value isa AbstractVector
        for (one_based, item) in enumerate(value)
            _visit_compact_references(
                visitor, item, (path..., one_based - 1))
        end
    end
    nothing
end

function _compact_reference_dependencies(document, artifact_id)
    dependent = String(artifact_id)
    occurrences = DependencyOccurrence[]
    _visit_compact_references(document) do reference, path
        push!(occurrences, DependencyOccurrence(
            dependent,
            _path_occurrence(path),
            _reference_role(path),
            String(reference["artifact_id"])))
    end
    occurrences
end

function _validate_embedded_reference_bindings(document, references)
    _visit_compact_references(document) do reference, _path
        artifact_id = String(reference["artifact_id"])
        assigned = get(references, artifact_id, nothing)
        assigned === nothing &&
            _unresolved("embedded artifact reference has no exact assignment")
        reference == assigned ||
            _unresolved(
                "embedded artifact reference differs from its exact assignment")
    end
    nothing
end

function _validate_json_reference_profile(reference, schema, label)
    object = validate_artifact_reference(reference)
    object["artifact_schema"] == schema &&
        object["media_type"] == "application/json" ||
        _reject(String(label) * " changed its typed artifact profile")
    object
end

function _validate_exact_algnum(value, label, irreducibility_cache)
    object = _require_dict(value, String(label) * " exact value")
    fields = Set(String.(keys(object)))
    if fields == Set(("rat",))
        rational = object["rat"]
        rational isa AbstractVector && length(rational) == 2 &&
            all(item -> item isa Integer && !(item isa Bool), rational) ||
            _reject(String(label) * " rational has the wrong shape")
        numerator, denominator = rational
        denominator > 0 &&
            gcd(abs(BigInt(numerator)), BigInt(denominator)) == 1 ||
            _reject(String(label) * " rational is not canonical")
        return object
    end
    fields == Set(("coeffs", "root_order", "root_index")) ||
        _reject(String(label) * " exact value has the wrong field set")
    coeffs = object["coeffs"]
    coeffs isa AbstractVector && length(coeffs) >= 3 &&
        all(item -> item isa Integer && !(item isa Bool), coeffs) ||
        _reject(String(label) * " polynomial coefficients are invalid")
    object["root_order"] == "real_imag_lex_exact@v1" ||
        _reject(String(label) * " exact root order changed")
    root_index = _require_positive_integer(
        object["root_index"], String(label) * " exact root index")
    coeffs[end] > 0 ||
        _reject(String(label) * " polynomial is not positive-leading")
    content = foldl(gcd, (abs(BigInt(item)) for item in coeffs); init = BigInt(0))
    content == 1 || _reject(String(label) * " polynomial is not primitive")
    root_index <= length(coeffs) - 1 ||
        _reject(String(label) * " exact root index is out of range")
    key = Tuple(BigInt.(coeffs))
    irreducible = get!(irreducibility_cache, key) do
        polynomial = sum(
            Nemo.ZZ(coeffs[degree + 1]) * _ZZX_GENERATOR^degree
            for degree in 0:(length(coeffs) - 1))
        Nemo.degree(polynomial) == length(coeffs) - 1 &&
            Nemo.is_irreducible(polynomial)
    end
    irreducible || _reject(String(label) * " polynomial is reducible")
    object
end

function _multiplicity_index(value, key, label)
    value isa AbstractString && occursin(_POSITIVE_DECIMAL_RE, String(value)) ||
        _reject(String(label) * " in " * String(key) *
                " is not a canonical positive decimal integer")
    try
        parse(BigInt, String(value))
    catch
        _reject(String(label) * " in " * String(key) * " is invalid")
    end
end

function _validate_spec_v3(document)
    object = _require_keys(document, (
        "schema", "indexing", "ring", "cat", "labels", "unit", "N",
        "F", "R", "unrecognised", "multiplicity_free"),
        "spec@v3 presentation")
    object["schema"] == "spec@v3" ||
        _reject("exact presentation schema changed")
    indexing = object["indexing"]
    indexing in ("scalar@v1", "multiplicity@v2") ||
        _reject("exact presentation indexing changed")
    object["ring"] isa AbstractString && object["cat"] isa AbstractString ||
        _reject("exact presentation names are not strings")
    labels = object["labels"]
    labels isa AbstractVector && !isempty(labels) &&
        all(label -> label isa AbstractString && !isempty(label) &&
                     !occursin('|', label), labels) ||
        _reject("exact presentation labels are invalid")
    label_strings = String.(labels)
    length(label_strings) == length(unique(label_strings)) ||
        _reject("exact presentation labels are repeated")
    label_set = Set(label_strings)
    object["unit"] isa AbstractString && String(object["unit"]) in label_set ||
        _reject("exact presentation unit is not a label")
    object["multiplicity_free"] isa Bool ||
        _reject("exact presentation multiplicity flag is not Boolean")
    indexing == "scalar@v1" && object["multiplicity_free"] !== true &&
        _reject("scalar exact presentation is not multiplicity-free")

    rows = object["N"]
    rows isa AbstractVector || _reject("fusion coefficients are not an array")
    fusion = Dict{Tuple{String,String,String},Integer}()
    for row in rows
        row isa AbstractVector && length(row) == 4 ||
            _reject("fusion coefficient row has the wrong shape")
        all(index -> row[index] isa AbstractString, 1:3) ||
            _reject("fusion coefficient labels are not strings")
        multiplicity = row[4]
        _require_nonnegative_integer(multiplicity, "fusion multiplicity")
        key = (String(row[1]), String(row[2]), String(row[3]))
        all(label -> label in label_set, key) ||
            _reject("fusion coefficient uses an unknown label")
        haskey(fusion, key) &&
            _reject("fusion coefficient is repeated instead of aggregated")
        fusion[key] = multiplicity
        object["multiplicity_free"] === true && multiplicity > 1 &&
            _reject("multiplicity-free presentation has multiplicity above one")
    end
    unrecognised = object["unrecognised"]
    unrecognised isa AbstractVector &&
        all(value -> value isa AbstractString, unrecognised) ||
        _reject("unrecognised coordinates are not a string array")

    irreducibility_cache = Dict{Tuple,Bool}()
    segments = indexing == "scalar@v1" ? (6, 3) : (10, 5)
    for (table_name, expected_segments) in zip(("F", "R"), segments)
        table = _require_dict(object[table_name], table_name * " table")
        for key_value in keys(table)
            key_value isa AbstractString ||
                _reject(table_name * " table has a non-string key")
            key = String(key_value)
            parts = split(key, "|"; keepempty = true)
            length(parts) == expected_segments ||
                _reject(table_name * " key has the wrong segment count")
            label_count = table_name == "F" ? 6 : 3
            all(label -> label in label_set, parts[1:label_count]) ||
                _reject(table_name * " key uses an unknown label")
            _validate_exact_algnum(
                table[key_value], table_name * " key " * key,
                irreducibility_cache)
            if indexing == "multiplicity@v2"
                if table_name == "F"
                    a, b, c, d, e, f = parts[1:6]
                    indices = [
                        (_multiplicity_index(parts[7], key, "alpha"),
                         (a, b, e), "alpha"),
                        (_multiplicity_index(parts[8], key, "beta"),
                         (e, c, d), "beta"),
                        (_multiplicity_index(parts[9], key, "gamma"),
                         (b, c, f), "gamma"),
                        (_multiplicity_index(parts[10], key, "delta"),
                         (a, f, d), "delta"),
                    ]
                else
                    a, b, c = parts[1:3]
                    indices = [
                        (_multiplicity_index(parts[4], key, "source-row"),
                         (a, b, c), "source-row"),
                        (_multiplicity_index(parts[5], key, "target-column"),
                         (b, a, c), "target-column"),
                    ]
                end
                for (index, fusion_key, index_label) in indices
                    index <= get(fusion, fusion_key, 0) ||
                        _reject(table_name * " " * index_label *
                                " index exceeds its fusion multiplicity")
                end
            end
        end
    end
    object
end

function _validate_presentation(document, schema)
    object = _validate_spec_v3(document)
    object["indexing"] == "scalar@v1" &&
        object["unrecognised"] == Any[] &&
        object["multiplicity_free"] === true ||
        _reject("scalar CR-1 presentation changed its coordinate scope")
    schema == N_PRESENTATION_SCHEMA &&
        (!isempty(object["F"]) || !isempty(object["R"])) &&
        _reject("N-only CR-1 presentation contains F or R coordinates")
    schema == NF_PRESENTATION_SCHEMA && !isempty(object["R"]) &&
        _reject("NF CR-1 presentation contains R coordinates")
    object
end

function _require_bounded_string(value, pattern, label; maximum = 100)
    value isa AbstractString && ncodeunits(value) <= maximum &&
        occursin(pattern, String(value)) ||
        _reject(String(label) * " is invalid")
    String(value)
end

function _validate_runtime_package(row, label, expected)
    object = _require_keys(
        row, ("manifest", "runtime"), String(label) * " package version")
    for field in ("manifest", "runtime")
        _require_bounded_string(
            object[field], _VERSION_RE, String(label) * " " * field)
    end
    object == Dict{String,Any}(
        "manifest" => expected, "runtime" => expected) ||
        _reject(String(label) * " runtime differs from the fixed manifest")
    object
end

function _validate_exact_runtime_attestation(document)
    object = _require_keys(document, (
        "schema", "attestation_id", "observation_context", "body"),
        "exact runtime attestation")
    object["schema"] == EXACT_RUNTIME_ATTESTATION_SCHEMA ||
        _reject("exact runtime attestation schema changed")
    contexts = Set((
        "first_positive_solver_process",
        "first_positive_fresh_replay_process",
        "candidate_equivalence_solver_process",
        "candidate_equivalence_fresh_replay_process",
        "candidate_equivalence_parent_receipt_process",
        "single_closed_presentation_primary_process",
        "braided_child_from_fusion_parent_process",
        "scalar_fusion_solution_family_coverage_replay_process",
        "scalar_braiding_solution_family_coverage_replay_process",
        "scalar_fusion_global_quotient_replay_process",
        "scalar_braiding_global_joint_quotient_replay_process",
        "braiding_domain_accounting_process",
    ))
    context = object["observation_context"]
    context in contexts ||
        _reject("unsupported exact-runtime observation context")
    body = _require_keys(object["body"], (
        "python_runtime", "julia_runtime", "oscar_environment",
        "singular_runtime", "platform", "thread_environment",
        "resource_controls"), "exact runtime body")

    python = _require_keys(
        body["python_runtime"], ("implementation", "version"),
        "recorded Python runtime")
    python["implementation"] == "CPython" ||
        _reject("exact runtime does not record CPython")
    _require_bounded_string(
        python["version"], _VERSION_RE, "recorded Python version")
    julia = _require_keys(
        body["julia_runtime"], ("implementation", "version"),
        "recorded Julia runtime")
    julia["implementation"] == "Julia" ||
        _reject("exact runtime does not record Julia")
    julia_version = _require_bounded_string(
        julia["version"], _VERSION_RE, "recorded Julia version")

    environment = _require_keys(body["oscar_environment"], (
        "project_identity", "project_toml_sha256", "manifest_toml_sha256",
        "manifest_julia_version", "package_versions"),
        "exact algebra environment")
    environment["project_identity"] ==
            "prototype/jl/Project.toml+Manifest.toml" &&
        environment["project_toml_sha256"] == _FIXED_PROJECT_TOML_SHA256 &&
        environment["manifest_toml_sha256"] ==
            _FIXED_MANIFEST_TOML_SHA256 &&
        environment["manifest_julia_version"] == "1.12.6" &&
        julia_version == environment["manifest_julia_version"] ||
        _reject("exact runtime differs from the fixed Julia environment")
    packages = _require_keys(environment["package_versions"], (
        "Hecke", "Nemo", "Singular", "Oscar"),
        "exact algebra package versions")
    _validate_runtime_package(packages["Hecke"], "Hecke", "0.39.21")
    _validate_runtime_package(packages["Nemo"], "Nemo", "0.56.1")
    _validate_runtime_package(packages["Singular"], "Singular", "0.28.15")
    oscar = _require_keys(
        packages["Oscar"], ("manifest", "runtime"), "Oscar package version")
    oscar == Dict{String,Any}(
        "manifest" => "NOT_IN_PINNED_MANIFEST",
        "runtime" => "NOT_IN_PINNED_PROJECT") ||
        _reject("Oscar presence differs from the fixed manifest")

    singular = _require_keys(body["singular_runtime"], (
        "julia_package_version", "singular_jll_manifest_version"),
        "Singular runtime")
    _require_bounded_string(
        singular["julia_package_version"], _VERSION_RE,
        "Singular Julia package version")
    _require_bounded_string(
        singular["singular_jll_manifest_version"], _VERSION_RE,
        "Singular_jll version")
    singular["julia_package_version"] == "0.28.15" &&
        singular["singular_jll_manifest_version"] == "404.101.510+0" ||
        _reject("Singular runtime differs from the fixed manifest")

    platform = _require_keys(
        body["platform"], ("kernel", "architecture", "word_size_bits"),
        "recorded platform")
    _require_bounded_string(platform["kernel"], _TOKEN_RE, "platform kernel")
    _require_bounded_string(
        platform["architecture"], _TOKEN_RE, "platform architecture")
    platform["word_size_bits"] in (32, 64, 128) ||
        _reject("recorded platform word size is invalid")

    threads = _require_keys(
        body["thread_environment"], ("julia_threads", "variables"),
        "thread environment")
    _require_positive_integer(threads["julia_threads"], "Julia thread count")
    variable_names = (
        "JULIA_NUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS",
        "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS",
        "NUMEXPR_NUM_THREADS")
    variables = _require_keys(
        threads["variables"], variable_names, "thread variables")
    for name in variable_names
        _require_bounded_string(
            variables[name], _ENV_VALUE_RE, "thread variable " * name)
    end

    controls = _require_keys(body["resource_controls"], (
        "wall_time_seconds", "memory_limit", "semantics"),
        "runtime resource controls")
    wall_time = _require_bounded_string(
        controls["wall_time_seconds"], _WALL_TIME_RE,
        "operational wall time")
    controls["memory_limit"] == "NOT_INSTALLED" &&
        controls["semantics"] ==
            "operational_only_nonterminal_on_exhaustion" ||
        _reject("runtime resource-control semantics changed")
    if wall_time != "DISABLED"
        parsed = tryparse(BigFloat, wall_time)
        parsed !== nothing && isfinite(parsed) && parsed > 0 ||
            _reject("recorded operational timeout is not positive")
    end

    payload = Dict{String,Any}(
        "observation_context" => context, "body" => body)
    prefix = Vector{UInt8}(codeunits(
        "autoTQFT\0exact-runtime-attestation@v1\0"))
    expected_id = "exact-runtime-attestation-sha256:" *
        _sha256(vcat(prefix, canonical_stream_bytes(payload)))
    object["attestation_id"] == expected_id ||
        _reject("exact-runtime attestation identity is stale")
    object
end

function _validate_a1_primary_output(document)
    object = _require_keys(document, (
        "schema", "level", "standard_zeta", "qfactorial_index_max",
        "spec", "coverage", "producer_checks"),
        "A1 S1 primary output")
    object["schema"] == A1_PRIMARY_SCHEMA ||
        _reject("A1 S1 primary-output schema changed")
    level = _require_positive_integer(object["level"], "A1 primary level")
    object["qfactorial_index_max"] isa Integer &&
        !(object["qfactorial_index_max"] isa Bool) &&
        BigInt(object["qfactorial_index_max"]) == 2 * BigInt(level) + 1 ||
        _reject("A1 q-factorial coverage bound changed")
    expected_checks = Dict{String,Any}(
        "exact_level_fusion_rule" => true,
        "complete_allowed_nonunit_F_key_universe" => true,
        "complete_allowed_nonunit_R_key_universe" => true,
        "positive_qfactorials_fix_square_root_gauge" => true,
        "pentagon_or_hexagon_authority_claimed" => false)
    object["producer_checks"] == expected_checks ||
        _reject("A1 producer checks changed")
    # The source validator checks only outer shape here.  The independent
    # reader additionally enforces the same canonical exact-root contract used
    # by the embedded spec, so a nonprimitive/reducible zeta representation is
    # not accepted as a second exact identity.
    _validate_exact_algnum(
        object["standard_zeta"], "A1 standard zeta", Dict{Tuple,Bool}())
    spec = _validate_spec_v3(object["spec"])
    expected_label_count = BigInt(level) + 1
    labels_match = BigInt(length(spec["labels"])) == expected_label_count &&
        all(String(label) == string(index - 1)
            for (index, label) in enumerate(spec["labels"]))
    spec["indexing"] == "scalar@v1" &&
        spec["ring"] == "A1-level-" * string(level) * "-fusion-ring" &&
        spec["cat"] ==
            "A1-level-" * string(level) * "-positive-q6j-gauge" &&
        labels_match &&
        spec["unit"] == "0" && spec["unrecognised"] == Any[] &&
        spec["multiplicity_free"] === true ||
        _reject("A1 S1 primary spec envelope changed")
    coverage = _require_keys(object["coverage"], (
        "fusion_nonzero_row_count", "required_all_nonunit_F_key_count",
        "emitted_all_nonunit_F_key_count",
        "required_all_nonunit_R_key_count",
        "emitted_all_nonunit_R_key_count"), "A1 primary coverage")
    expected_coverage = Dict{String,Any}(
        "fusion_nonzero_row_count" => length(spec["N"]),
        "required_all_nonunit_F_key_count" => length(spec["F"]),
        "emitted_all_nonunit_F_key_count" => length(spec["F"]),
        "required_all_nonunit_R_key_count" => length(spec["R"]),
        "emitted_all_nonunit_R_key_count" => length(spec["R"]))
    coverage == expected_coverage ||
        _reject("A1 S1 primary coverage statement is inconsistent")
    object
end

const _KERNEL_OUTCOMES = Set((
    "PROVED", "DISPROVED", "INPUT_INVALID", "INPUT_INCOMPLETE",
    "UNRESOLVED", "UNSUPPORTED", "IMPLEMENTATION_FAILURE"))

function _validate_kernel_stage(stage, label)
    object = _require_keys(
        stage, ("outcome", "detail"), String(label) * " kernel stage")
    object["outcome"] in _KERNEL_OUTCOMES ||
        _reject(String(label) * " kernel outcome is unknown")
    object["detail"] isa AbstractString && !isempty(object["detail"]) ||
        _reject(String(label) * " kernel detail is absent")
    object
end

function _validate_closed_object_kernel(document)
    object = _require_keys(document, (
        "schema", "scope", "categorical_profile", "indexing", "contract",
        "fusion", "braided", "outcome", "detail",
        "unknown_coordinates_selected", "solver_invoked",
        "heuristic_pruning_used", "solution_family_exhaustion_computed",
        "equivalence_computed", "global_quotient_computed",
        "category_identity_computed", "writer_invoked"),
        "closed-object kernel")
    object["schema"] == CLOSED_KERNEL_SCHEMA &&
        object["scope"] ==
            "one_frozen_closed_presentation_only_no_solver_no_set_claim" ||
        _reject("closed-object kernel scope changed")
    categorical_profile = object["categorical_profile"]
    categorical_profile in ("fusion_category", "braided_fusion_category") ||
        _reject("closed-object categorical profile is unknown")
    object["indexing"] in ("scalar@v1", "multiplicity@v2", "UNKNOWN") ||
        _reject("closed-object kernel indexing changed")
    object["outcome"] in _KERNEL_OUTCOMES ||
        _reject("closed-object kernel outcome is unknown")
    object["detail"] isa AbstractString && !isempty(object["detail"]) ||
        _reject("closed-object kernel detail is absent")
    _require_no_authority(
        object,
        ("unknown_coordinates_selected", "solver_invoked",
         "heuristic_pruning_used", "solution_family_exhaustion_computed",
         "equivalence_computed", "global_quotient_computed",
         "category_identity_computed", "writer_invoked"),
        "closed-object kernel")
    contract = _validate_kernel_stage(object["contract"], "contract")
    if contract["outcome"] != "PROVED"
        object["fusion"] === nothing && object["braided"] === nothing &&
            object["outcome"] == contract["outcome"] ||
            _reject("closed-object kernel continued after contract failure")
        return object
    end
    object["indexing"] != "UNKNOWN" && object["fusion"] !== nothing ||
        _reject("closed-object kernel omitted its fusion predicate")
    fusion = _validate_kernel_stage(object["fusion"], "fusion")
    if fusion["outcome"] != "PROVED"
        object["braided"] === nothing &&
            object["outcome"] == fusion["outcome"] ||
            _reject("closed-object kernel continued after fusion failure")
        return object
    end
    if categorical_profile == "fusion_category"
        object["braided"] === nothing && object["outcome"] == "PROVED" ||
            _reject("fusion-only object kernel crossed into braiding")
        return object
    end
    object["braided"] !== nothing ||
        _reject("braided object kernel omitted its child predicate")
    braided = _validate_kernel_stage(object["braided"], "braided")
    object["outcome"] == braided["outcome"] ||
        _reject("closed-object outcome differs from its braided predicate")
    object
end

function _validate_braided_child_kernel(document)
    object = _require_keys(document, (
        "schema", "scope", "indexing", "contract", "parent_binding",
        "braided", "outcome", "detail", "parent_fusion_receipt_consumed",
        "fusion_validity_recomputed", "braided_child_predicate_evaluated",
        "unknown_coordinates_selected", "solver_invoked",
        "heuristic_pruning_used", "solution_family_exhaustion_computed",
        "equivalence_computed", "global_quotient_computed",
        "category_identity_computed", "writer_invoked"),
        "braided-child kernel")
    object["schema"] == BRAIDED_KERNEL_SCHEMA &&
        object["scope"] ==
            "one_complete_r_child_bound_to_one_proved_fusion_parent_no_fusion_replay" ||
        _reject("braided-child kernel scope changed")
    object["indexing"] in ("scalar@v1", "multiplicity@v2", "UNKNOWN") ||
        _reject("braided-child kernel indexing changed")
    object["outcome"] in _KERNEL_OUTCOMES ||
        _reject("braided-child kernel outcome is unknown")
    object["detail"] isa AbstractString && !isempty(object["detail"]) ||
        _reject("braided-child kernel detail is absent")
    _require_no_authority(
        object,
        ("fusion_validity_recomputed", "unknown_coordinates_selected",
         "solver_invoked", "heuristic_pruning_used",
         "solution_family_exhaustion_computed", "equivalence_computed",
         "global_quotient_computed", "category_identity_computed",
         "writer_invoked"),
        "braided-child kernel")
    contract = _validate_kernel_stage(object["contract"], "contract")
    if contract["outcome"] != "PROVED"
        object["parent_binding"] === nothing &&
            object["braided"] === nothing &&
            object["outcome"] == contract["outcome"] &&
            object["parent_fusion_receipt_consumed"] === false &&
            object["braided_child_predicate_evaluated"] === false ||
            _reject("braided-child kernel continued after contract failure")
        return object
    end
    object["parent_binding"] !== nothing ||
        _reject("braided-child kernel omitted parent binding")
    parent = _validate_kernel_stage(
        object["parent_binding"], "parent binding")
    _require_true(
        object["parent_fusion_receipt_consumed"],
        "braided-child parent receipt consumption")
    if parent["outcome"] != "PROVED"
        object["braided"] === nothing &&
            object["outcome"] == parent["outcome"] &&
            object["braided_child_predicate_evaluated"] === false ||
            _reject("braided-child kernel continued after parent failure")
        return object
    end
    object["braided"] !== nothing ||
        _reject("braided-child kernel omitted hexagon result")
    braided = _validate_kernel_stage(object["braided"], "braided")
    object["outcome"] == braided["outcome"] &&
        object["braided_child_predicate_evaluated"] === true ||
        _reject("braided-child outcome differs from its predicate")
    object
end

function _validate_verifier_implementation(document, schema)
    braided = schema == BRAIDED_IMPLEMENTATION_SCHEMA
    schema in (BRAIDED_IMPLEMENTATION_SCHEMA, CLOSED_IMPLEMENTATION_SCHEMA) ||
        _reject("unknown verifier implementation profile")
    object = _require_keys(document, (
        "schema", "canonicalizer", "digest_algorithm", "implementation_id",
        "body"), "verifier implementation")
    object["schema"] == schema &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" ||
        _reject("verifier implementation contract changed")
    common_fields = (
        "authority", "implementation_profile", "components",
        "unknown_coordinates_selected", "solver_invoked",
        "solution_family_exhaustion_authority", "equivalence_authority",
        "global_quotient_authority", "category_identity_authority",
        "admission_authority", "writer_authority", "product_authority")
    body_fields = braided ? (
        common_fields..., "positive_fusion_parent_receipt_consumed",
        "fusion_validity_recomputed") : common_fields
    body = _require_keys(object["body"], body_fields, "implementation body")
    if braided
        authority =
            "candidate_parent_dependent_exact_braided_child_no_solver_no_writer"
        profile = "exact-parent-bound-scalar-or-matrix-braided-child@v1"
        tag = "autotqft-braided-child-implementation@v1"
        prefix = "braided-child-implementation-sha256-"
        component_tag = "autotqft-braided-child-component@v1"
        component_prefix = "braided-child-component-sha256-"
        expected_paths = _BRAIDED_CHILD_COMPONENT_PATHS
        _require_true(
            body["positive_fusion_parent_receipt_consumed"],
            "braided implementation parent receipt consumption")
        _require_false(
            body["fusion_validity_recomputed"],
            "braided implementation fusion replay")
    else
        authority = "candidate_primary_closed_object_no_solver_no_set_no_writer"
        profile = "exact-spec-v3-scalar-or-multiplicity-closed-object@v1"
        tag = "autotqft-closed-object-implementation@v1"
        prefix = "closed-object-implementation-sha256-"
        component_tag = "autotqft-closed-object-component@v1"
        component_prefix = "closed-object-component-sha256-"
        expected_paths = _CLOSED_OBJECT_COMPONENT_PATHS
    end
    body["authority"] == authority &&
        body["implementation_profile"] == profile ||
        _reject("verifier implementation crossed its exact authority")
    _require_no_authority(
        body,
        ("unknown_coordinates_selected", "solver_invoked",
         "solution_family_exhaustion_authority", "equivalence_authority",
         "global_quotient_authority", "category_identity_authority",
         "admission_authority", "writer_authority", "product_authority"),
        "verifier implementation")
    rows = body["components"]
    rows isa AbstractVector ||
        _reject("verifier implementation components are not an array")
    logical_names = String[]
    artifact_ids = String[]
    for row in rows
        item = _require_keys(
            row, ("logical_name", "artifact"),
            "verifier implementation component")
        logical_name = item["logical_name"]
        logical_name isa AbstractString && !isempty(logical_name) ||
            _reject("verifier implementation logical name is invalid")
        logical_name = String(logical_name)
        reference = validate_artifact_reference(item["artifact"])
        expected_schema, expected_media = _expected_source_profile(logical_name)
        expected_component_id = component_prefix * _canonical_sha256(
            Any[component_tag, logical_name, reference["sha256"]])
        reference["artifact_schema"] == expected_schema &&
            reference["media_type"] == expected_media &&
            reference["artifact_id"] == expected_component_id ||
            _reject("verifier implementation component binding changed")
        push!(logical_names, logical_name)
        push!(artifact_ids, String(reference["artifact_id"]))
    end
    logical_names == sort(collect(expected_paths)) &&
        length(artifact_ids) == length(unique(artifact_ids)) ||
        _reject("verifier implementation component closure changed")
    object["implementation_id"] == prefix *
        _canonical_sha256(Any[tag, body]) ||
        _reject("verifier implementation identity changed")
    object
end

function _validate_category_output(document)
    object = _require_keys(document, (
        "schema", "authority", "mode", "execution_outcome", "detail",
        "raw_engine_candidates_seen", "complete_presentations",
        "scientific_verdict", "solution_family_exhaustion_authority",
        "empty_locus_authority", "exact_equivalence_authority",
        "category_identity_authority", "admission_authority",
        "writer_authority", "product_authority"),
        "scalar category proposal output")
    object["schema"] == CATEGORY_OUTPUT_SCHEMA &&
        object["authority"] ==
            "untrusted_coordinate_solver_output_no_verdict_no_coverage_no_identity_no_writer" &&
        object["mode"] in ("fusion", "braiding") &&
        object["execution_outcome"] in
            ("COMPLETED", "UNSUPPORTED", "IMPLEMENTATION_FAILURE") &&
        object["detail"] isa AbstractString && !isempty(object["detail"]) &&
        object["scientific_verdict"] == "NONE" ||
        _reject("category producer output crossed its outer contract")
    count = _require_nonnegative_integer(
        object["raw_engine_candidates_seen"], "raw engine candidate count")
    _require_no_authority(
        object,
        ("solution_family_exhaustion_authority", "empty_locus_authority",
         "exact_equivalence_authority", "category_identity_authority",
         "admission_authority", "writer_authority", "product_authority"),
        "category producer output")
    rows = object["complete_presentations"]
    rows isa AbstractVector ||
        _reject("category producer presentations are not an array")
    length(rows) == count ||
        _reject("category producer raw/materialized accounting changed")
    origin_ids = String[]
    for row in rows
        item = _require_keys(
            row, ("origin_id", "spec"), "category producer row")
        item["origin_id"] isa AbstractString && !isempty(item["origin_id"]) ||
            _reject("category producer origin ID is invalid")
        spec = _validate_spec_v3(item["spec"])
        spec["indexing"] == "scalar@v1" &&
            spec["unrecognised"] == Any[] &&
            spec["multiplicity_free"] === true &&
            (object["mode"] != "fusion" || isempty(spec["R"])) ||
            _reject("category producer output left its scalar scope")
        push!(origin_ids, String(item["origin_id"]))
    end
    length(origin_ids) == length(unique(origin_ids)) ||
        _reject("category producer output repeats a materialization origin")
    object["execution_outcome"] != "COMPLETED" && !isempty(rows) &&
        _reject("noncompleted category output retained positive rows")
    object
end

const _QUERY_SCOPE = Dict(
    "find_one_presentation" =>
        "one_presentation_existence_search_no_family_claim",
    "complete_partial_presentation" =>
        "declared_partial_coordinate_completion_no_family_claim",
    "enumerate_declared_finite_solution_domain" =>
        "declared_finite_solution_domain_exhaustion",
    "propose_empty_domain_certificate" =>
        "declared_finite_solution_domain_emptiness",
)
const _SOURCE_MODES = Set((
    "source_blind_discovery", "source_blind_production",
    "external_validation_no_ingest", "synthetic_regression"))
const _EXECUTION_OUTCOMES = Set((
    "COMPLETED", "RESOURCE_STOPPED", "INTERRUPTED", "UNSUPPORTED",
    "IMPLEMENTATION_FAILURE"))
const _RECEIPT_OUTCOMES = Set((
    "PROVED", "DISPROVED", "INPUT_INVALID", "INPUT_INCOMPLETE",
    "UNRESOLVED", "UNSUPPORTED", "RESOURCE_STOPPED", "INTERRUPTED",
    "IMPLEMENTATION_FAILURE"))
const _COST_CLASSES = (
    "C0_contract_bytes", "C1_based_ring", "C2_exact_necessary_invariants",
    "C3_local_blocks", "C4_global_coherence", "C5_child_profile",
    "C6_independent_replay", "C7_identity_equivalence", "C8_set_claims",
    "C9_state_release")
const _COST_INDEX = Dict(
    name => index - 1 for (index, name) in enumerate(_COST_CLASSES))
const _ROLE_SCOPES = Dict(
    "primary_exact" => Set(("one_closed_presentation",)),
    "dependent_exact" => Set(("one_closed_presentation",)),
    "independent_exact_replay" => Set(("one_closed_presentation",)),
    "assurance_composite_exact_replay" =>
        Set(("one_closed_presentation_assurance",)),
    "set_certificate_exact_replay" => Set((
        "declared_solution_family", "declared_empty_locus",
        "family_materialization_accounting")),
    "equivalence_certificate_exact_replay" => Set((
        "exact_presentation_pair", "global_presentation_quotient")),
    "state_accounting_exact_replay" => Set(("state_release_accounting",)),
)
const _SCOPE_REQUIRED_CLASSES = Dict(
    "one_closed_presentation_assurance" => Set(("C6_independent_replay",)),
    "exact_presentation_pair" => Set(("C7_identity_equivalence",)),
    "declared_solution_family" => Set(("C8_set_claims",)),
    "declared_empty_locus" => Set(("C8_set_claims",)),
    "global_presentation_quotient" =>
        Set(("C7_identity_equivalence", "C8_set_claims")),
    "family_materialization_accounting" => Set(("C8_set_claims",)),
    "state_release_accounting" => Set(("C9_state_release",)),
)
const _SCOPE_MAX_CLASS = Dict(
    "one_closed_presentation" => "C5_child_profile",
    "one_closed_presentation_assurance" => "C6_independent_replay",
    "exact_presentation_pair" => "C7_identity_equivalence",
    "declared_solution_family" => "C8_set_claims",
    "declared_empty_locus" => "C8_set_claims",
    "global_presentation_quotient" => "C8_set_claims",
    "family_materialization_accounting" => "C8_set_claims",
    "state_release_accounting" => "C9_state_release",
)
const _PREDICATE_ID_RE = r"\A[a-z][a-z0-9_]*\z"
const _RECEIPT_ID_RE = r"\Averification-receipt-sha256-[0-9a-f]{64}\z"

function _require_profile(value, label)
    _require_string(value, _PROFILE_RE, label)
end

function _execution_contract_id(schema, body)
    prefix = if schema == SOLVER_REQUEST_SCHEMA
        "solver-request-sha256-"
    elseif schema == PROPOSAL_BUNDLE_SCHEMA
        "solver-proposal-bundle-sha256-"
    elseif schema == VERIFICATION_RECEIPT_SCHEMA
        "verification-receipt-sha256-"
    else
        _reject("unknown execution-contract schema")
    end
    prefix * _canonical_sha256(Any[
        "autotqft-scientific-execution-contract@v1", schema, body])
end

function _validate_operational_controls(value)
    controls = _require_keys(value, (
        "diagnostic_wall_time_stop_seconds",
        "diagnostic_process_tree_memory_stop_bytes", "worker_count",
        "on_operational_stop", "scientific_scope_effect",
        "time_for_space_substitution"), "solver operational controls")
    wall_time = controls["diagnostic_wall_time_stop_seconds"]
    if wall_time !== nothing
        if wall_time isa AbstractDict
            duration = _require_keys(wall_time, (
                "schema", "numerator_seconds", "denominator"),
                "exact operational duration")
            duration["schema"] == "exact-rational-duration-seconds@v1" ||
                _reject("operational duration schema changed")
            _require_positive_integer(
                duration["numerator_seconds"], "duration numerator")
            _require_positive_integer(
                duration["denominator"], "duration denominator")
        else
            _require_positive_integer(wall_time, "diagnostic wall-time stop")
        end
    end
    memory = controls["diagnostic_process_tree_memory_stop_bytes"]
    memory === nothing ||
        _require_positive_integer(memory, "diagnostic memory stop")
    _require_positive_integer(controls["worker_count"], "solver worker count")
    controls["on_operational_stop"] ==
            "retain_materialized_proposals_and_report_no_verdict" &&
        controls["scientific_scope_effect"] == "none" ||
        _reject("operational controls changed scientific semantics")
    _require_false(
        controls["time_for_space_substitution"],
        "time-for-space substitution")
    controls
end

function _validate_solver_request(document)
    object = _require_keys(document, (
        "schema", "canonicalizer", "digest_algorithm", "request_id", "body"),
        "scientific solver request")
    object["schema"] == SOLVER_REQUEST_SCHEMA &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" ||
        _reject("scientific solver request contract changed")
    body = _require_keys(object["body"], (
        "authority", "query_kind", "scientific_scope", "target_profile",
        "presentation_profile", "input_artifacts", "exact_coordinate_domain",
        "solver_route_profile", "equivalence_profile", "source_mode",
        "output_retention", "operational_controls", "verdict_authority",
        "category_identity_authority", "admission_authority",
        "writer_authority", "product_authority"), "solver request body")
    body["authority"] ==
            "untrusted_solver_request_no_verdict_no_identity_no_admission_no_writer" ||
        _reject("solver request authority changed")
    query_kind = body["query_kind"]
    expected_scope = get(_QUERY_SCOPE, query_kind, nothing)
    expected_scope !== nothing && body["scientific_scope"] == expected_scope ||
        _reject("solver query kind and scientific scope differ")
    body["source_mode"] in _SOURCE_MODES ||
        _reject("unknown solver source mode")
    for field in (
            "target_profile", "presentation_profile", "solver_route_profile",
            "equivalence_profile")
        _require_profile(body[field], "solver request " * field)
    end
    inputs = body["input_artifacts"]
    inputs isa AbstractVector && !isempty(inputs) ||
        _reject("solver request has no input artifacts")
    input_ids = String[]
    for reference in inputs
        push!(input_ids, String(
            validate_artifact_reference(reference)["artifact_id"]))
    end
    length(input_ids) == length(unique(input_ids)) ||
        _reject("solver input artifacts repeat an identity")
    validate_artifact_reference(body["exact_coordinate_domain"])
    body["output_retention"] ==
            "all_materialized_complete_presentations_accounted" ||
        _reject("solver output-retention policy changed")
    _validate_operational_controls(body["operational_controls"])
    _require_no_authority(
        body,
        ("verdict_authority", "category_identity_authority",
         "admission_authority", "writer_authority", "product_authority"),
        "solver request")
    object["request_id"] ==
        _execution_contract_id(SOLVER_REQUEST_SCHEMA, body) ||
        _reject("solver request content identifier is stale")
    object
end

function _validate_proposal_bundle(document)
    object = _require_keys(document, (
        "schema", "canonicalizer", "digest_algorithm", "bundle_id", "body"),
        "scientific solver proposal bundle")
    object["schema"] == PROPOSAL_BUNDLE_SCHEMA &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" ||
        _reject("scientific proposal-bundle contract changed")
    body = _require_keys(object["body"], (
        "authority", "request_reference", "query_kind", "source_mode",
        "execution_outcome", "proposals", "certificate_candidates",
        "resume_frontiers", "materialization_accounting",
        "scientific_verdict", "search_exhaustion_authority",
        "category_identity_authority", "admission_authority",
        "writer_authority", "product_authority"), "proposal-bundle body")
    body["authority"] ==
            "untrusted_solver_proposals_no_verdict_no_identity_no_admission_no_writer" &&
        body["query_kind"] isa AbstractString &&
        haskey(_QUERY_SCOPE, String(body["query_kind"])) &&
        body["source_mode"] isa AbstractString &&
        String(body["source_mode"]) in _SOURCE_MODES &&
        body["execution_outcome"] isa AbstractString &&
        String(body["execution_outcome"]) in _EXECUTION_OUTCOMES &&
        body["scientific_verdict"] == "NONE" ||
        _reject("proposal bundle crossed its outer contract")
    _validate_json_reference_profile(
        body["request_reference"], SOLVER_REQUEST_SCHEMA,
        "proposal-bundle solver request")
    _require_no_authority(
        body,
        ("search_exhaustion_authority", "category_identity_authority",
         "admission_authority", "writer_authority", "product_authority"),
        "proposal bundle")

    proposals = body["proposals"]
    proposals isa AbstractVector ||
        _reject("solver proposals are not an array")
    proposal_ids = String[]
    origin_ids = String[]
    for proposal in proposals
        item = _require_keys(proposal, (
            "proposal_artifact", "origin_ids", "coordinate_closure",
            "verification_state", "source_mode"), "solver proposal")
        reference = validate_artifact_reference(item["proposal_artifact"])
        item["coordinate_closure"] ==
                "solver_asserted_complete_unverified" &&
            item["verification_state"] == "NOT_YET_VERIFIED" &&
            item["source_mode"] == body["source_mode"] ||
            _reject("solver proposal changed its unverified scope")
        origins = item["origin_ids"]
        origins isa AbstractVector && !isempty(origins) &&
            all(value -> value isa AbstractString &&
                         occursin(_ARTIFACT_ID_RE, String(value)), origins) ||
            _reject("solver proposal origins are invalid")
        origins == sort(unique(String.(origins))) ||
            _reject("proposal origins are not a canonical set")
        append!(origin_ids, String.(origins))
        push!(proposal_ids, String(reference["artifact_id"]))
    end
    proposals == sort(
        collect(proposals);
        by = proposal -> String(
            proposal["proposal_artifact"]["artifact_id"])) ||
        _reject("solver proposals are not in canonical order")
    length(proposal_ids) == length(unique(proposal_ids)) ||
        _reject("solver proposals repeat an artifact identity")
    length(origin_ids) == length(unique(origin_ids)) ||
        _reject("one materialization origin was assigned more than once")

    certificates = body["certificate_candidates"]
    certificates isa AbstractVector ||
        _reject("certificate candidates are not an array")
    certificate_ids = String[]
    certificate_kinds = String[]
    allowed_kinds = Set((
        "solution_family_coverage", "empty_locus", "equivalence_quotient",
        "exact_pruning_disposition"))
    for certificate in certificates
        item = _require_keys(certificate, (
            "certificate_kind", "artifact", "scientific_authority"),
            "certificate candidate")
        item["certificate_kind"] isa AbstractString &&
            String(item["certificate_kind"]) in allowed_kinds ||
            _reject("certificate candidate kind is unknown")
        _require_false(
            item["scientific_authority"],
            "certificate-candidate scientific authority")
        reference = validate_artifact_reference(item["artifact"])
        push!(certificate_kinds, String(item["certificate_kind"]))
        push!(certificate_ids, String(reference["artifact_id"]))
    end
    certificates == sort(
        collect(certificates);
        by = item -> (
            String(item["certificate_kind"]),
            String(item["artifact"]["artifact_id"]))) ||
        _reject("certificate candidates are not in canonical order")
    length(certificate_ids) == length(unique(certificate_ids)) ||
        _reject("certificate candidates repeat an artifact identity")

    frontiers = body["resume_frontiers"]
    frontiers isa AbstractVector ||
        _reject("resume frontiers are not an array")
    frontier_ids = String[]
    for reference in frontiers
        push!(frontier_ids, String(
            validate_artifact_reference(reference)["artifact_id"]))
    end
    frontiers == sort(
        collect(frontiers);
        by = reference -> String(reference["artifact_id"])) &&
        length(frontier_ids) == length(unique(frontier_ids)) ||
        _reject("resume frontiers are not a canonical exact set")

    accounting = _require_keys(body["materialization_accounting"], (
        "raw_engine_candidates_seen", "complete_presentations_materialized",
        "distinct_complete_presentations", "byte_duplicate_materializations",
        "emitted_distinct_proposals",
        "all_materialized_complete_presentations_accounted",
        "all_raw_candidate_dispositions_accounted"),
        "proposal materialization accounting")
    for field in (
            "raw_engine_candidates_seen",
            "complete_presentations_materialized",
            "distinct_complete_presentations", "byte_duplicate_materializations",
            "emitted_distinct_proposals")
        _require_nonnegative_integer(accounting[field], "accounting " * field)
    end
    _require_true(
        accounting["all_materialized_complete_presentations_accounted"],
        "complete-presentation materialization accounting")
    accounting["all_raw_candidate_dispositions_accounted"] isa Bool ||
        _reject("raw-candidate disposition accounting is not Boolean")
    materialized = accounting["complete_presentations_materialized"]
    distinct = accounting["distinct_complete_presentations"]
    duplicates = accounting["byte_duplicate_materializations"]
    emitted = accounting["emitted_distinct_proposals"]
    materialized == length(origin_ids) ||
        _reject("complete presentations are not losslessly accounted")
    distinct == length(proposals) && emitted == length(proposals) ||
        _reject("distinct presentation accounting differs from proposals")
    duplicates == materialized - distinct && duplicates >= 0 ||
        _reject("byte-duplicate accounting is inconsistent")
    accounting["raw_engine_candidates_seen"] >= materialized ||
        _reject("raw candidate count is below complete materializations")

    query_kind = String(body["query_kind"])
    "solution_family_coverage" in certificate_kinds &&
        query_kind != "enumerate_declared_finite_solution_domain" &&
        _reject("coverage candidate belongs to the wrong solver query")
    "empty_locus" in certificate_kinds &&
        (query_kind != "propose_empty_domain_certificate" ||
         !isempty(proposals)) &&
        _reject("empty-locus candidate conflicts with its query")
    "equivalence_quotient" in certificate_kinds &&
        query_kind != "enumerate_declared_finite_solution_domain" &&
        _reject("quotient candidate belongs to the wrong solver query")
    any(kind -> kind in
            ("solution_family_coverage", "empty_locus"), certificate_kinds) &&
        (body["execution_outcome"] != "COMPLETED" ||
         accounting["all_raw_candidate_dispositions_accounted"] !== true) &&
        _reject("set-level certificate lacks completed raw accounting")

    object["bundle_id"] ==
        _execution_contract_id(PROPOSAL_BUNDLE_SCHEMA, body) ||
        _reject("proposal-bundle content identifier is stale")
    object
end

function _validate_predicate_plan(value, scope)
    plan = value
    plan isa AbstractVector && !isempty(plan) ||
        _reject("verification predicate plan is empty")
    predicate_ids = String[]
    seen = Set{String}()
    previous_cost = -1
    for item_value in plan
        item = _require_keys(item_value, (
            "predicate_id", "cost_class", "depends_on", "proposition"),
            "verification predicate-plan item")
        predicate_id = _require_string(
            item["predicate_id"], _PREDICATE_ID_RE, "predicate ID")
        cost_class = item["cost_class"]
        cost_class isa AbstractString && haskey(_COST_INDEX, cost_class) ||
            _reject("predicate cost class is unknown")
        proposition = _require_profile(
            item["proposition"], "predicate proposition profile")
        isempty(proposition) && _reject("predicate proposition is empty")
        dependencies = item["depends_on"]
        dependencies isa AbstractVector &&
            all(value -> value isa AbstractString &&
                         occursin(_PREDICATE_ID_RE, String(value)),
                dependencies) ||
            _reject("predicate dependencies are invalid")
        dependency_ids = String.(dependencies)
        length(dependency_ids) == length(unique(dependency_ids)) ||
            _reject("predicate dependencies are repeated")
        all(dependency -> dependency in seen, dependency_ids) ||
            _reject("predicate dependency is absent or appears later")
        cost = _COST_INDEX[String(cost_class)]
        cost >= previous_cost ||
            _reject("predicate plan violates cheap-exact monotone order")
        previous_cost = cost
        predicate_id in seen && _reject("predicate plan repeats an identity")
        push!(seen, predicate_id)
        push!(predicate_ids, predicate_id)
    end
    plan[1]["cost_class"] == "C0_contract_bytes" ||
        _reject("verification plan does not begin with contract bytes")
    maximum_name = get(_SCOPE_MAX_CLASS, scope, nothing)
    maximum_name === nothing && _reject("verification scope is unknown")
    maximum = _COST_INDEX[maximum_name]
    all(item -> _COST_INDEX[String(item["cost_class"])] <= maximum, plan) ||
        _reject("verification receipt crossed its scoped execution class")
    if scope == "one_closed_presentation_assurance"
        all(item -> item["cost_class"] in
                ("C0_contract_bytes", "C6_independent_replay"), plan) ||
            _reject("assurance composition attempted category algebra")
    elseif scope == "state_release_accounting"
        all(item -> item["cost_class"] in
                ("C0_contract_bytes", "C9_state_release"), plan) ||
            _reject("state accounting attempted category algebra")
    end
    required = get(_SCOPE_REQUIRED_CLASSES, scope, Set{String}())
    present = Set(String(item["cost_class"]) for item in plan)
    issubset(required, present) ||
        _reject("receipt plan omits a cost class required by its scope")
    plan
end

function _validate_execution_trace(value, plan, outcome)
    trace = value
    trace isa AbstractVector && !isempty(trace) ||
        _reject("verification execution trace is empty")
    length(trace) <= length(plan) ||
        _reject("execution trace exceeds predicate plan")
    for (index, item_value) in enumerate(trace)
        item = _require_keys(item_value, (
            "predicate_id", "outcome", "evidence_artifacts"),
            "verification execution-trace item")
        predicate_id = _require_string(
            item["predicate_id"], _PREDICATE_ID_RE,
            "trace predicate ID")
        item["outcome"] isa AbstractString &&
            String(item["outcome"]) in _RECEIPT_OUTCOMES ||
            _reject("trace outcome is unknown")
        evidence = item["evidence_artifacts"]
        evidence isa AbstractVector && !isempty(evidence) ||
            _reject("trace item has no evidence artifacts")
        evidence_ids = String[]
        for reference in evidence
            push!(evidence_ids, String(
                validate_artifact_reference(reference)["artifact_id"]))
        end
        length(evidence_ids) == length(unique(evidence_ids)) ||
            _reject("trace evidence repeats an artifact identity")
        predicate_id == plan[index]["predicate_id"] ||
            _reject("execution trace is not a predicate-plan prefix")
        index < length(trace) && item["outcome"] != "PROVED" &&
            _reject("execution continued after a non-positive predicate")
    end
    if outcome == "PROVED"
        length(trace) == length(plan) &&
            all(item -> item["outcome"] == "PROVED", trace) ||
            _reject("positive receipt does not prove its complete plan")
    else
        trace[end]["outcome"] == outcome ||
            _reject("receipt outcome differs from its terminal trace item")
    end
    trace
end

function _verification_reuse_key(body)
    payload = Dict{String,Any}(
        "subject" => body["subject"],
        "proposition_profile" => body["proposition_profile"],
        "verification_route_profile" => body["verification_route_profile"],
        "runtime_contract" => body["runtime_contract"],
        "implementation" => body["implementation"],
        "component_closure" => body["component_closure"],
        "verifier_role" => body["verifier_role"],
        "verification_scope" => body["verification_scope"],
        "parent_receipt_ids" => body["parent_receipt_ids"],
        "parent_implementation_ids" => body["parent_implementation_ids"],
        "predicate_plan" => body["predicate_plan"],
        "reuse_collision_policy" => body["reuse_collision_policy"],
        "fresh_process" => body["fresh_process"],
        "independent_from_parent" => body["independent_from_parent"])
    "verification-reuse-sha256-" * _canonical_sha256(
        Any["autotqft-verification-reuse-key@v1", payload])
end

function _validate_verification_receipt(document)
    object = _require_keys(document, (
        "schema", "canonicalizer", "digest_algorithm", "receipt_id", "body"),
        "scientific verification receipt")
    object["schema"] == VERIFICATION_RECEIPT_SCHEMA &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" ||
        _reject("scientific verification-receipt contract changed")
    body = _require_keys(object["body"], (
        "authority", "verifier_role", "verification_scope", "subject",
        "proposition_profile", "verification_route_profile",
        "runtime_contract", "implementation", "component_closure",
        "parent_receipt_ids", "parent_implementation_ids", "predicate_plan",
        "execution_trace", "outcome", "reuse_key", "fresh_process",
        "reuse_collision_policy", "independent_from_parent",
        "repeated_same_implementation_counts_as_independent",
        "unknown_coordinates_selected", "solver_invoked",
        "heuristic_pruning_used", "search_authority", "admission_authority",
        "writer_authority", "product_authority"),
        "verification receipt body")
    body["authority"] ==
            "scoped_exact_candidate_receipt_no_admission_no_writer_no_product" ||
        _reject("verification receipt authority changed")
    role = body["verifier_role"]
    scope = body["verification_scope"]
    role isa AbstractString && scope isa AbstractString &&
        haskey(_ROLE_SCOPES, String(role)) &&
        String(scope) in _ROLE_SCOPES[String(role)] ||
        _reject("verifier role and verification scope differ")
    role = String(role)
    scope = String(scope)
    body["outcome"] isa AbstractString &&
        String(body["outcome"]) in _RECEIPT_OUTCOMES ||
        _reject("verification outcome is unknown")
    outcome = String(body["outcome"])
    _require_profile(body["proposition_profile"], "receipt proposition profile")
    _require_profile(
        body["verification_route_profile"], "receipt verification route")
    validate_artifact_reference(body["subject"])
    _validate_json_reference_profile(
        body["runtime_contract"], EXACT_RUNTIME_ATTESTATION_SCHEMA,
        "receipt runtime contract")
    implementation = validate_artifact_reference(body["implementation"])
    implementation["artifact_schema"] in
            (BRAIDED_IMPLEMENTATION_SCHEMA, CLOSED_IMPLEMENTATION_SCHEMA) &&
        implementation["media_type"] == "application/json" ||
        _reject("receipt implementation profile changed")

    components = body["component_closure"]
    components isa AbstractVector && !isempty(components) ||
        _reject("receipt component closure is empty")
    component_ids = String[]
    for reference in components
        push!(component_ids, String(
            validate_artifact_reference(reference)["artifact_id"]))
    end
    components == sort(
        collect(components);
        by = reference -> String(reference["artifact_id"])) &&
        length(component_ids) == length(unique(component_ids)) ||
        _reject("component closure is not a canonical exact set")

    parents = body["parent_receipt_ids"]
    parents isa AbstractVector &&
        all(value -> value isa AbstractString &&
                     occursin(_RECEIPT_ID_RE, String(value)), parents) ||
        _reject("parent receipt identities are invalid")
    parent_ids = String.(parents)
    parent_ids == sort(unique(parent_ids)) ||
        _reject("parent receipt identities are not canonical")
    parent_implementations = body["parent_implementation_ids"]
    parent_implementations isa AbstractVector &&
        all(value -> value isa AbstractString &&
                     occursin(_ARTIFACT_ID_RE, String(value)),
            parent_implementations) ||
        _reject("parent implementation identities are invalid")
    parent_implementation_ids = String.(parent_implementations)
    parent_implementation_ids == sort(unique(parent_implementation_ids)) ||
        _reject("parent implementation identities are not canonical")

    body["fresh_process"] isa Bool &&
        body["independent_from_parent"] isa Bool ||
        _reject("receipt process-independence flags are not Boolean")
    body["reuse_collision_policy"] ==
            "sha256_address_hit_requires_exact_artifact_byte_comparison" ||
        _reject("receipt reuse collision policy changed")
    _require_no_authority(
        body,
        ("repeated_same_implementation_counts_as_independent",
         "unknown_coordinates_selected", "solver_invoked",
         "heuristic_pruning_used", "search_authority",
         "admission_authority", "writer_authority", "product_authority"),
        "verification receipt")

    if role == "independent_exact_replay"
        length(parent_ids) == 1 &&
            length(parent_implementation_ids) == length(parent_ids) &&
            body["independent_from_parent"] === true &&
            body["fresh_process"] === true ||
            _reject("independent replay lacks parent implementation accounting")
        implementation["artifact_id"] in parent_implementation_ids &&
            _reject("repeated implementation was presented as independent")
    else
        body["independent_from_parent"] === false ||
            _reject("non-independent receipt asserted independence")
        role != "assurance_composite_exact_replay" &&
            !isempty(parent_implementation_ids) &&
            _reject("non-independent receipt retained implementation comparison")
    end
    role == "assurance_composite_exact_replay" &&
        (length(parent_ids) < 2 ||
         length(parent_implementation_ids) != length(parent_ids)) &&
        _reject("assurance composite lacks complete evidence paths")
    role == "primary_exact" && !isempty(parent_ids) &&
        _reject("primary one-object receipt acquired parent dependencies")
    role == "dependent_exact" && isempty(parent_ids) &&
        _reject("dependent one-object receipt lacks a parent")
    scope == "exact_presentation_pair" && length(parent_ids) != 2 &&
        _reject("exact presentation-pair receipt does not bind two parents")
    scope in ("declared_solution_family", "global_presentation_quotient") &&
        isempty(parent_ids) &&
        _reject("nonempty family receipt lacks presentation parents")
    scope == "state_release_accounting" && isempty(parent_ids) &&
        _reject("state accounting receipt lacks input receipts")

    plan = _validate_predicate_plan(body["predicate_plan"], scope)
    _validate_execution_trace(body["execution_trace"], plan, outcome)
    body["reuse_key"] == _verification_reuse_key(body) ||
        _reject("verification reuse key omits a complete binding")
    object["receipt_id"] ==
        _execution_contract_id(VERIFICATION_RECEIPT_SCHEMA, body) ||
        _reject("verification-receipt content identifier is stale")
    object
end

function _require_no_authority(body, fields, label)
    for field in fields
        _require_false(body[field], String(label) * " " * String(field))
    end
    nothing
end

function _validate_symmetry_ruleset(document)
    object = _require_keys(document, (
        "schema", "ruleset", "data_profile", "formula_contract",
        "scientific_verdict", "verifier_authority", "coverage_authority",
        "writer_authority"), "symmetry construction ruleset")
    object["schema"] == SYMMETRY_RULESET_SCHEMA &&
        object["ruleset"] == "a1-wzw-q6j-fr@v1" &&
        object["data_profile"] == "COMPLETE_EXACT_N_F_R" &&
        object["scientific_verdict"] == "NONE" ||
        _reject("symmetry construction ruleset changed its exact contract")
    expected_formula = Dict{String,Any}(
        "label_convention" => "doubled_spins_0_through_level",
        "root_convention" =>
            "zeta=exp(2*pi*i/(8*(level+2)));q=zeta^4",
        "q_integer_convention" => "[n]=(q^n-q^(-n))/(q-q^(-1))",
        "F_index_convention" =>
            "F[a|b|c|d|e|f]=[F^{abc}_d]_{e,f}",
        "F_gauge" =>
            "(-1)^((a+b+c+d)/2)*sqrt([e+1][f+1])*" *
            "q6j(a,b,e;c,d,f);positive_triangle_square_roots",
        "R_index_convention" => "R[a|b|c]=R^{ab}_c",
        "R_orientation" =>
            "(-1)^((a+b-c)/2)*zeta^(c(c+2)-a(a+2)-b(b+2))")
    object["formula_contract"] == expected_formula ||
        _reject("symmetry construction formula contract changed")
    _require_no_authority(
        object,
        ("verifier_authority", "coverage_authority", "writer_authority"),
        "symmetry construction ruleset")
    object
end

function _validate_symmetry_parameter(document)
    object = _require_keys(document, (
        "schema", "ruleset", "coordinates", "coordinate_semantics",
        "requested_output", "scientific_verdict",
        "family_exhaustion_authority", "category_identity_authority",
        "writer_authority"), "symmetry constructor parameter")
    object["schema"] == SYMMETRY_PARAMETER_SCHEMA &&
        object["coordinate_semantics"] == "a1-positive-integral-level" &&
        object["requested_output"] == NFR_PRESENTATION_SCHEMA &&
        object["scientific_verdict"] == "NONE" ||
        _reject("symmetry constructor parameter changed its exact contract")
    coordinates = _require_keys(
        object["coordinates"], ("level",), "symmetry coordinates")
    _require_positive_integer(coordinates["level"], "A1 level")
    _validate_json_reference_profile(
        object["ruleset"], SYMMETRY_RULESET_SCHEMA,
        "symmetry parameter ruleset")
    _require_no_authority(
        object,
        ("family_exhaustion_authority", "category_identity_authority",
         "writer_authority"),
        "symmetry constructor parameter")
    object
end

function _validate_proposal_origin(document)
    object = _require_keys(document, (
        "schema", "canonicalizer", "digest_algorithm", "origin_id", "body"),
        "proposal origin")
    object["schema"] == PROPOSAL_ORIGIN_SCHEMA &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" ||
        _reject("proposal origin contract changed")
    body = _require_keys(object["body"], (
        "authority", "lane", "route", "source_mode", "input_artifacts",
        "producer_artifacts", "raw_origin_id", "solver_index",
        "proposal_artifact", "scientific_verdict", "coverage_authority",
        "equivalence_authority", "category_identity_authority",
        "admission_authority", "writer_authority", "product_authority"),
        "proposal origin body")
    source_modes = Set((
        "source_blind_discovery", "source_blind_production",
        "external_validation_no_ingest", "synthetic_regression"))
    body["authority"] ==
            "untrusted_proposal_origin_no_verdict_no_identity_no_writer" &&
        body["lane"] in ("category_coordinates", "symmetry_coordinates") &&
        body["route"] isa AbstractString && !isempty(body["route"]) &&
        body["source_mode"] in source_modes &&
        body["raw_origin_id"] isa AbstractString &&
        !isempty(body["raw_origin_id"]) &&
        body["scientific_verdict"] == "NONE" ||
        _reject("proposal origin crossed its exact contract")
    _require_positive_integer(body["solver_index"], "proposal solver index")
    _require_no_authority(
        body,
        ("coverage_authority", "equivalence_authority",
         "category_identity_authority", "admission_authority",
         "writer_authority", "product_authority"),
        "proposal origin")
    for field in ("input_artifacts", "producer_artifacts")
        references = body[field]
        references isa AbstractVector && !isempty(references) ||
            _reject("proposal origin has no exact " * field)
        artifact_ids = String[]
        for reference in references
            push!(artifact_ids, String(
                validate_artifact_reference(reference)["artifact_id"]))
        end
        length(artifact_ids) == length(unique(artifact_ids)) ||
            _reject("proposal origin repeats an artifact in " * field)
    end
    producer_artifacts = body["producer_artifacts"]
    producer_artifacts == sort(
        collect(producer_artifacts);
        by = reference -> String(reference["artifact_id"])) ||
        _reject("proposal origin producer artifacts are not canonical")
    validate_artifact_reference(body["proposal_artifact"])
    expected = "proposal-origin-sha256-" * _canonical_sha256(
        Any["autotqft-scientific-proposal-origin@v1", body])
    object["origin_id"] == expected ||
        _reject("proposal origin identity does not bind its body")
    object
end

function _validate_legacy_receipt_root(document, symmetry::Bool)
    schema = symmetry ? A1_ROOT_SCHEMA : SCALAR_ROOT_SCHEMA
    id_field = symmetry ? "root_id" : "chain_id"
    object = _require_keys(document, (
        "schema", "canonicalizer", "digest_algorithm", id_field, "body"),
        symmetry ? "symmetry receipt root" : "category receipt-chain root")
    object["schema"] == schema &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" ||
        _reject("legacy receipt root changed shape")
    body_fields = symmetry ? (
        "activation", "authority", "symmetry_bundle", "symmetry_origins",
        "symmetry_proposal", "symmetry_receipt",
        "category_algebra_recomputed", "scientific_authority",
        "category_identity_authority", "admission_authority",
        "writer_authority", "product_authority") : (
        "activation", "authority", "fusion_bundle", "fusion_origins",
        "fusion_proposal", "fusion_receipt", "braiding_bundle",
        "braiding_origins", "braided_proposal", "braided_receipt",
        "category_algebra_recomputed", "scientific_authority",
        "category_identity_authority", "admission_authority",
        "writer_authority", "product_authority")
    body = _require_keys(object["body"], body_fields, "legacy root body")
    expected_authority = symmetry ?
        "resolved_existing_symmetry_receipt_no_algebra_no_verdict_no_writer" :
        "resolved_existing_receipts_no_algebra_no_verdict_no_admission_no_writer"
    body["activation"] == "proposal-only" &&
        body["authority"] == expected_authority ||
        _reject("legacy receipt root crossed its authority")
    _require_no_authority(
        body,
        ("category_algebra_recomputed", "scientific_authority",
         "category_identity_authority", "admission_authority",
         "writer_authority", "product_authority"),
        "legacy receipt root")
    if symmetry
        _validate_json_reference_profile(
            body["symmetry_bundle"], PROPOSAL_BUNDLE_SCHEMA,
            "symmetry receipt-root bundle")
        _validate_json_reference_profile(
            body["symmetry_proposal"], NFR_PRESENTATION_SCHEMA,
            "symmetry receipt-root proposal")
        _validate_json_reference_profile(
            body["symmetry_receipt"], VERIFICATION_RECEIPT_SCHEMA,
            "symmetry receipt-root receipt")
        origin_fields = ("symmetry_origins",)
        prefix = "a1-symmetry-receipt-root-sha256-"
        tag = "autotqft-a1-symmetry-receipt-root@v1"
    else
        for (field, target) in (
                ("fusion_bundle", PROPOSAL_BUNDLE_SCHEMA),
                ("fusion_proposal", NF_PRESENTATION_SCHEMA),
                ("fusion_receipt", VERIFICATION_RECEIPT_SCHEMA),
                ("braiding_bundle", PROPOSAL_BUNDLE_SCHEMA),
                ("braided_proposal", NFR_PRESENTATION_SCHEMA),
                ("braided_receipt", VERIFICATION_RECEIPT_SCHEMA))
            _validate_json_reference_profile(
                body[field], target, "category receipt-chain " * field)
        end
        origin_fields = ("fusion_origins", "braiding_origins")
        prefix = "scalar-category-receipt-chain-sha256-"
        tag = "autotqft-scalar-category-receipt-chain-root@v1"
    end
    for field in origin_fields
        origins = body[field]
        origins isa AbstractVector && !isempty(origins) ||
            _reject("legacy receipt-root origins are empty")
        origins == sort(
            collect(origins);
            by = reference -> String(reference["artifact_id"])) ||
            _reject("legacy receipt-root origins are not canonical")
        for reference in origins
            _validate_json_reference_profile(
                reference, PROPOSAL_ORIGIN_SCHEMA,
                "legacy receipt-root origin")
        end
    end
    object[id_field] == prefix * _canonical_sha256(Any[tag, body]) ||
        _reject("legacy receipt-root identity does not bind its body")
    object
end

function _validate_runtime_bound_root(document, symmetry::Bool)
    schema = symmetry ? A1_RUNTIME_ROOT_SCHEMA : SCALAR_RUNTIME_ROOT_SCHEMA
    legacy_schema = symmetry ? A1_ROOT_SCHEMA : SCALAR_ROOT_SCHEMA
    prefix = symmetry ? "a1-symmetry-receipt-root-v2-sha256-" :
        "scalar-category-receipt-chain-v2-sha256-"
    tag = symmetry ? "autotqft-a1-symmetry-receipt-root@v2" :
        "autotqft-scalar-category-receipt-chain-root@v2"
    object = _require_keys(document, (
        "schema", "canonicalizer", "digest_algorithm", "root_id", "body"),
        "runtime-bound CR-1 root")
    object["schema"] == schema &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" ||
        _reject("runtime-bound CR-1 root changed shape")
    body = _require_keys(object["body"], (
        "activation", "authority", "legacy_root",
        "closure_runtime_contract", "category_algebra_recomputed",
        "scientific_authority", "category_identity_authority",
        "admission_authority", "writer_authority", "product_authority"),
        "runtime-bound root body")
    body["activation"] == "proposal-only" &&
        body["authority"] ==
            "runtime_bound_existing_receipt_closure_no_algebra_no_verdict_no_writer" ||
        _reject("runtime-bound CR-1 root crossed its authority")
    _require_no_authority(
        body,
        ("category_algebra_recomputed", "scientific_authority",
         "category_identity_authority", "admission_authority",
         "writer_authority", "product_authority"),
        "runtime-bound root")
    _validate_json_reference_profile(
        body["legacy_root"], legacy_schema, "runtime-bound legacy root")
    _validate_json_reference_profile(
        body["closure_runtime_contract"], RUNTIME_CONTRACT_SCHEMA,
        "runtime-bound CR-1 RuntimeContract")
    object["root_id"] == prefix * _canonical_sha256(Any[tag, body]) ||
        _reject("runtime-bound CR-1 root identity does not bind its body")
    object
end

function _validate_receipt_state(document)
    object = _require_keys(document, (
        "schema", "canonicalizer", "digest_algorithm", "state_id", "body"),
        "compact receipt state")
    object["schema"] == RECEIPT_STATE_SCHEMA &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" ||
        _reject("compact receipt state changed shape")
    body = _require_keys(object["body"], (
        "activation", "authority", "receipt_root", "receipts",
        "dependency_edges", "conflicts", "category_algebra_recomputed",
        "event_semantics_complete", "current_view_authority",
        "scientific_authority", "admission_authority", "writer_authority",
        "product_authority"), "compact receipt state body")
    body["activation"] == "proposal-only" &&
        body["authority"] ==
            "resolved_receipt_projection_no_algebra_no_current_view" &&
        body["conflicts"] == Any[] ||
        _reject("compact receipt state crossed its authority")
    _require_no_authority(
        body,
        ("category_algebra_recomputed", "event_semantics_complete",
         "current_view_authority", "scientific_authority",
         "admission_authority", "writer_authority", "product_authority"),
        "compact receipt state")
    root = validate_artifact_reference(body["receipt_root"])
    root["artifact_schema"] in
            (SCALAR_RUNTIME_ROOT_SCHEMA, A1_RUNTIME_ROOT_SCHEMA) &&
        root["media_type"] == "application/json" ||
        _reject("compact receipt state changed root profile")
    rows = body["receipts"]
    rows isa AbstractVector && !isempty(rows) ||
        _reject("compact receipt state has no receipts")
    allowed_roles = Set(("fusion_parent", "braided_child", "symmetry_braided"))
    receipt_ids = String[]
    for row in rows
        item = _require_keys(row, (
            "role", "receipt", "outcome", "parent_receipt_ids"),
            "compact receipt-state row")
        item["role"] in allowed_roles && item["outcome"] == "PROVED" ||
            _reject("compact receipt-state row changed")
        parents = item["parent_receipt_ids"]
        parents isa AbstractVector &&
            all(parent -> parent isa AbstractString, parents) &&
            parents == sort(unique(String.(parents))) ||
            _reject("compact receipt-state parent IDs are not canonical")
        receipt = _validate_json_reference_profile(
            item["receipt"], VERIFICATION_RECEIPT_SCHEMA,
            "compact receipt-state receipt")
        push!(receipt_ids, String(receipt["artifact_id"]))
    end
    rows == sort(
        collect(rows);
        by = row -> String(row["receipt"]["artifact_id"])) &&
        length(receipt_ids) == length(unique(receipt_ids)) ||
        _reject("compact receipt-state rows are not a canonical exact set")
    edges = body["dependency_edges"]
    edges isa AbstractVector ||
        _reject("compact receipt-state edges are not an array")
    edge_key(edge) = (
        String(edge["dependent_receipt_id"]), String(edge["role"]),
        String(edge["dependency_receipt_id"]))
    edges == sort(collect(edges); by = edge_key) ||
        _reject("compact receipt-state edges are not canonical")
    edge_keys = Tuple{String,String,String}[]
    for edge in edges
        item = _require_keys(edge, (
            "dependent_receipt_id", "role", "dependency_receipt_id"),
            "compact receipt-state edge")
        item["role"] == "proved_parent" &&
            item["dependent_receipt_id"] in receipt_ids &&
            item["dependency_receipt_id"] in receipt_ids &&
            item["dependent_receipt_id"] != item["dependency_receipt_id"] ||
            _reject("compact receipt-state edge changed")
        push!(edge_keys, edge_key(item))
    end
    length(edge_keys) == length(unique(edge_keys)) ||
        _reject("compact receipt state repeats an edge")
    expected = "closed-artifact-receipt-state-sha256-" *
        _canonical_sha256(Any[
            "autotqft-closed-artifact-receipt-state@v1", body])
    object["state_id"] == expected ||
        _reject("compact receipt-state identity does not bind its body")
    object
end

function _validate_receipt_assembly(document)
    object = _require_keys(document, (
        "schema", "canonicalizer", "digest_algorithm", "assembly_id", "body"),
        "compact receipt assembly")
    object["schema"] == RECEIPT_ASSEMBLY_SCHEMA &&
        object["canonicalizer"] == "autotqft-exact-json@v1" &&
        object["digest_algorithm"] == "sha256" ||
        _reject("compact receipt assembly changed shape")
    body = _require_keys(object["body"], (
        "activation", "authority", "receipt_root", "receipt_state",
        "receipt_count", "dependency_edge_count", "conflict_count",
        "conflict_status", "complete_receipt_projection",
        "category_algebra_recomputed", "event_semantics_complete",
        "current_view_authority", "single_guarded_writer_invoked",
        "scientific_authority", "admission_authority", "writer_authority",
        "product_authority"), "compact receipt assembly body")
    body["activation"] == "proposal-only" &&
        body["authority"] ==
            "resolved_receipt_assembly_no_algebra_no_writer" &&
        body["conflict_count"] == 0 &&
        body["conflict_status"] == "CONFLICT_FREE" ||
        _reject("compact receipt assembly crossed its authority")
    _require_positive_integer(body["receipt_count"], "assembly receipt count")
    _require_nonnegative_integer(
        body["dependency_edge_count"], "assembly dependency-edge count")
    _require_true(
        body["complete_receipt_projection"],
        "assembly complete receipt projection")
    _require_no_authority(
        body,
        ("category_algebra_recomputed", "event_semantics_complete",
         "current_view_authority", "single_guarded_writer_invoked",
         "scientific_authority", "admission_authority", "writer_authority",
         "product_authority"),
        "compact receipt assembly")
    root = validate_artifact_reference(body["receipt_root"])
    root["artifact_schema"] in
            (SCALAR_RUNTIME_ROOT_SCHEMA, A1_RUNTIME_ROOT_SCHEMA) &&
        root["media_type"] == "application/json" ||
        _reject("compact receipt assembly changed root profile")
    _validate_json_reference_profile(
        body["receipt_state"], RECEIPT_STATE_SCHEMA,
        "compact receipt assembly state")
    expected = "closed-artifact-receipt-assembly-sha256-" *
        _canonical_sha256(Any[
            "autotqft-closed-artifact-receipt-assembly@v1", body])
    object["assembly_id"] == expected ||
        _reject("compact receipt-assembly identity does not bind its body")
    object
end

function _runtime_dependencies(document, artifact_id)
    body = document["body"]
    rows = body["components"]
    occurrences = DependencyOccurrence[
        DependencyOccurrence(
            String(artifact_id),
            _path_occurrence(("body", "base_runtime_contract")),
            "runtime_base_contract",
            String(body["base_runtime_contract"]["artifact_id"])),
        DependencyOccurrence(
            String(artifact_id),
            _path_occurrence(("body", "effective_component_registry")),
            "runtime_component_registry",
            String(body["effective_component_registry"]["artifact_id"])),
    ]
    for (one_based, row) in enumerate(rows)
        push!(occurrences, DependencyOccurrence(
            String(artifact_id),
            _path_occurrence(("body", "components", one_based - 1, "artifact")),
            "validator_component",
            String(row["artifact"]["artifact_id"])))
    end
    length(occurrences) == 62 ||
        _reject("Runtime dependency extraction changed cardinality")
    occurrences
end

function _assert_real_directory(path, label)
    ispath(path) || _unresolved(label * " is missing")
    islink(path) && _reject(label * " is a symbolic link")
    isdir(path) || _reject(label * " is not a directory")
    abspath(path)
end

function _read_regular_file(path, label)
    ispath(path) || _unresolved(label * " is missing")
    islink(path) && _reject(label * " is a symbolic link")
    isfile(path) || _reject(label * " is not a regular file")
    io = try
        Base.Filesystem.open(
            path, Base.JL_O_RDONLY | Base.JL_O_CLOEXEC |
                  Base.JL_O_NOFOLLOW)
    catch error
        _reject(label * " could not be opened without following links: " *
                sprint(showerror, error))
    end
    try
        isfile(io) || _reject(label * " opened as a non-regular file")
        read(io)
    finally
        close(io)
    end
end

function archive_address_filename(kind::AbstractString,
                                  address::AbstractString,
                                  suffix::AbstractString)
    kind in ("artifact", "manifest") ||
        _reject("archive layout kind is invalid")
    digest = _canonical_sha256(
        Any[_ARCHIVE_LAYOUT_TAG, String(kind), String(address)])
    digest * String(suffix)
end

function _descriptor_map(registry)
    Dict(String(row["artifact_schema"]) => row
         for row in registry["body"]["profiles"])
end

function _validate_fixed_exact_json_artifact(schema, document)
    if schema in (N_PRESENTATION_SCHEMA, NF_PRESENTATION_SCHEMA,
                  NFR_PRESENTATION_SCHEMA)
        return _validate_presentation(document, schema)
    elseif schema == EXACT_RUNTIME_ATTESTATION_SCHEMA
        return _validate_exact_runtime_attestation(document)
    elseif schema == A1_PRIMARY_SCHEMA
        return _validate_a1_primary_output(document)
    elseif schema in (BRAIDED_IMPLEMENTATION_SCHEMA,
                      CLOSED_IMPLEMENTATION_SCHEMA)
        return _validate_verifier_implementation(document, schema)
    elseif schema == BRAIDED_KERNEL_SCHEMA
        return _validate_braided_child_kernel(document)
    elseif schema == CLOSED_KERNEL_SCHEMA
        return _validate_closed_object_kernel(document)
    elseif schema == CATEGORY_OUTPUT_SCHEMA
        return _validate_category_output(document)
    elseif schema == SOLVER_REQUEST_SCHEMA
        return _validate_solver_request(document)
    elseif schema == PROPOSAL_BUNDLE_SCHEMA
        return _validate_proposal_bundle(document)
    elseif schema == VERIFICATION_RECEIPT_SCHEMA
        return _validate_verification_receipt(document)
    elseif schema == SYMMETRY_RULESET_SCHEMA
        return _validate_symmetry_ruleset(document)
    elseif schema == SYMMETRY_PARAMETER_SCHEMA
        return _validate_symmetry_parameter(document)
    elseif schema == PROPOSAL_ORIGIN_SCHEMA
        return _validate_proposal_origin(document)
    elseif schema == SCALAR_ROOT_SCHEMA
        return _validate_legacy_receipt_root(document, false)
    elseif schema == A1_ROOT_SCHEMA
        return _validate_legacy_receipt_root(document, true)
    elseif schema == SCALAR_RUNTIME_ROOT_SCHEMA
        return _validate_runtime_bound_root(document, false)
    elseif schema == A1_RUNTIME_ROOT_SCHEMA
        return _validate_runtime_bound_root(document, true)
    elseif schema == RECEIPT_STATE_SCHEMA
        return _validate_receipt_state(document)
    elseif schema == RECEIPT_ASSEMBLY_SCHEMA
        return _validate_receipt_assembly(document)
    end
    _unresolved(
        "independent replayer has no bound validator for profile " * schema)
end

function _resolved_document(documents, reference, label)
    artifact_id = String(validate_artifact_reference(reference)["artifact_id"])
    document = get(documents, artifact_id, nothing)
    document isa AbstractDict ||
        _unresolved(String(label) * " has no validated exact document")
    document
end

function _validate_request_profile(request, expected, label)
    body = request["body"]
    for (field, value) in expected
        body[field] == value ||
            _reject(String(label) * " solver request changed " * field)
    end
    body["exact_coordinate_domain"] in body["input_artifacts"] ||
        _reject(String(label) * " coordinate domain is absent from inputs")
    nothing
end

function _validate_origin_ownership(
        documents, bundle, request, origin_references; lane, route)
    expected_owners = Dict{String,Any}()
    for proposal in bundle["body"]["proposals"]
        for origin_id_value in proposal["origin_ids"]
            origin_id = String(origin_id_value)
            haskey(expected_owners, origin_id) &&
                _reject("proposal origin has more than one bundle owner")
            expected_owners[origin_id] = proposal["proposal_artifact"]
        end
    end
    supplied_ids = [
        String(validate_artifact_reference(reference)["artifact_id"])
        for reference in origin_references]
    length(supplied_ids) == length(unique(supplied_ids)) &&
        Set(supplied_ids) == Set(keys(expected_owners)) ||
        _reject("proposal bundle and origin closure differ")
    origins = Any[]
    for reference in origin_references
        _validate_json_reference_profile(
            reference, PROPOSAL_ORIGIN_SCHEMA, "proposal origin")
        origin = _resolved_document(documents, reference, "proposal origin")
        body = origin["body"]
        origin["origin_id"] == reference["artifact_id"] &&
            body["proposal_artifact"] == expected_owners[origin["origin_id"]] &&
            body["lane"] == lane && body["route"] == route &&
            body["source_mode"] == request["body"]["source_mode"] &&
            body["input_artifacts"] == request["body"]["input_artifacts"] ||
            _reject("proposal origin differs from its exact request or owner")
        push!(origins, origin)
    end
    origins
end

function _validate_category_materialization_projection(
        documents, bundle, origins, input_document, mode)
    producer_references = Dict{String,Any}()
    for origin in origins
        for reference in origin["body"]["producer_artifacts"]
            artifact_id = String(reference["artifact_id"])
            prior = get(producer_references, artifact_id, nothing)
            prior !== nothing && prior != reference &&
                _reject("category origins disagree on a producer reference")
            producer_references[artifact_id] = reference
        end
    end
    length(producer_references) == 1 ||
        _reject("category batch does not have one producer output")
    producer_reference = only(values(producer_references))
    producer_reference["artifact_schema"] == CATEGORY_OUTPUT_SCHEMA ||
        _reject("category batch producer has the wrong profile")
    output = _resolved_document(
        documents, producer_reference, "category producer output")
    output["mode"] == mode ||
        _reject("category producer output changed solver mode")
    rows = output["complete_presentations"]
    for row in rows
        spec = row["spec"]
        spec["ring"] == input_document["ring"] &&
            spec["cat"] == input_document["cat"] &&
            spec["labels"] == input_document["labels"] &&
            spec["unit"] == input_document["unit"] &&
            spec["N"] == input_document["N"] ||
            _reject("category proposal changed its exact N parent")
        if mode == "fusion"
            isempty(spec["R"]) ||
                _reject("fusion proposal selected R coordinates")
        else
            spec["F"] == input_document["F"] ||
                _reject("braiding proposal changed its F parent")
        end
    end
    accounting = bundle["body"]["materialization_accounting"]
    bundle["body"]["execution_outcome"] == output["execution_outcome"] &&
        accounting["raw_engine_candidates_seen"] ==
            output["raw_engine_candidates_seen"] &&
        accounting["complete_presentations_materialized"] == length(rows) &&
        accounting["all_raw_candidate_dispositions_accounted"] === true ||
        _reject("producer output and proposal accounting differ")
    seen_indices = Set{Int}()
    for origin in origins
        body = origin["body"]
        body["producer_artifacts"] == collect(values(producer_references)) ||
            _reject("category origin changed its producer closure")
        index_value = body["solver_index"]
        index_value isa Integer && !(index_value isa Bool) &&
            1 <= index_value <= length(rows) ||
            _reject("category origin does not select one materialization")
        index = Int(index_value)
        index in seen_indices &&
            _reject("category origin repeats a materialization")
        push!(seen_indices, index)
        row = rows[index]
        row["origin_id"] == body["raw_origin_id"] ||
            _reject("category origin changed its raw producer identity")
        proposal = _resolved_document(
            documents, body["proposal_artifact"], "category proposal")
        proposal == row["spec"] ||
            _reject("category origin does not bind its produced presentation")
    end
    seen_indices == Set(1:length(rows)) ||
        _reject("category materializations are not exactly accounted")
    nothing
end

function _validate_category_batch_projection(
        documents, bundle_reference, origin_references,
        selected_proposal, mode)
    bundle = _resolved_document(documents, bundle_reference, mode * " bundle")
    request = _resolved_document(
        documents, bundle["body"]["request_reference"], mode * " request")
    expected = mode == "fusion" ? Dict(
        "query_kind" => "find_one_presentation",
        "target_profile" => "fusion-category-validity@v1",
        "presentation_profile" => NF_PRESENTATION_SCHEMA,
        "solver_route_profile" =>
            "scalar-pentagon-normal-return-batch@v1",
        "equivalence_profile" => "no-equivalence-claim@v1") : Dict(
        "query_kind" => "complete_partial_presentation",
        "target_profile" => "braided-fusion-category-validity@v1",
        "presentation_profile" => NFR_PRESENTATION_SCHEMA,
        "solver_route_profile" =>
            "scalar-hexagon-normal-return-batch@v1",
        "equivalence_profile" => "no-equivalence-claim@v1")
    _validate_request_profile(request, expected, mode)
    for proposal in bundle["body"]["proposals"]
        _validate_json_reference_profile(
            proposal["proposal_artifact"], expected["presentation_profile"],
            mode * " proposal")
    end
    count(proposal -> proposal["proposal_artifact"] == selected_proposal,
          bundle["body"]["proposals"]) == 1 ||
        _reject("selected receipt subject is not one exact proposal")
    input_reference = request["body"]["exact_coordinate_domain"]
    _validate_json_reference_profile(
        input_reference,
        mode == "fusion" ? N_PRESENTATION_SCHEMA : NF_PRESENTATION_SCHEMA,
        mode * " coordinate domain")
    input_document = _resolved_document(
        documents, input_reference, mode * " coordinate domain")
    origins = _validate_origin_ownership(
        documents, bundle, request, origin_references;
        lane = "category_coordinates",
        route = expected["solver_route_profile"])
    _validate_category_materialization_projection(
        documents, bundle, origins, input_document, mode)
    request, bundle
end

function _validate_scalar_route(documents, root)
    body = root["body"]
    fusion_receipt = _resolved_document(
        documents, body["fusion_receipt"], "fusion receipt")
    braided_receipt = _resolved_document(
        documents, body["braided_receipt"], "braided receipt")
    fusion_receipt["body"]["subject"] == body["fusion_proposal"] &&
        braided_receipt["body"]["subject"] == body["braided_proposal"] ||
        _reject("receipt subject differs from selected proposal")
    fusion_request, _ = _validate_category_batch_projection(
        documents, body["fusion_bundle"], body["fusion_origins"],
        body["fusion_proposal"], "fusion")
    braiding_request, _ = _validate_category_batch_projection(
        documents, body["braiding_bundle"], body["braiding_origins"],
        body["braided_proposal"], "braiding")
    fusion_request["body"]["input_artifacts"] == Any[
            fusion_request["body"]["exact_coordinate_domain"]] ||
        _reject("fusion request changed its N-only input closure")
    braiding_request["body"]["exact_coordinate_domain"] ==
            body["fusion_proposal"] &&
        braiding_request["body"]["input_artifacts"] == Any[
            body["fusion_proposal"], body["fusion_receipt"]] ||
        _reject("braiding request changed its fusion-parent closure")
    fusion_request["body"]["source_mode"] ==
        braiding_request["body"]["source_mode"] ||
        _reject("scalar receipt chain mixed source modes")
    fusion_body = fusion_receipt["body"]
    braided_body = braided_receipt["body"]
    fusion_costs = [row["cost_class"] for row in fusion_body["predicate_plan"]]
    braided_costs = [row["cost_class"] for row in braided_body["predicate_plan"]]
    fusion_body["verifier_role"] == "primary_exact" &&
        fusion_body["verification_scope"] == "one_closed_presentation" &&
        fusion_body["proposition_profile"] ==
            "fusion-category-validity@v1" &&
        fusion_body["verification_route_profile"] ==
            "exact-scalar-closed-object@v1" &&
        fusion_body["implementation"]["artifact_schema"] ==
            CLOSED_IMPLEMENTATION_SCHEMA &&
        fusion_body["parent_receipt_ids"] == Any[] &&
        fusion_body["outcome"] == "PROVED" &&
        fusion_body["fresh_process"] === false &&
        fusion_costs == Any["C0_contract_bytes", "C4_global_coherence"] ||
        _reject("fusion receipt changed its exact primary profile")
    braided_body["verifier_role"] == "dependent_exact" &&
        braided_body["verification_scope"] == "one_closed_presentation" &&
        braided_body["proposition_profile"] ==
            "braided-fusion-category-validity@v1" &&
        braided_body["verification_route_profile"] ==
            "fresh-exact-parent-dependent-scalar-or-matrix-hexagon@v1" &&
        braided_body["implementation"]["artifact_schema"] ==
            BRAIDED_IMPLEMENTATION_SCHEMA &&
        braided_body["parent_receipt_ids"] == Any[
            fusion_receipt["receipt_id"]] &&
        braided_body["outcome"] == "PROVED" &&
        braided_body["fresh_process"] === true &&
        braided_costs == Any[
            "C0_contract_bytes", "C0_contract_bytes", "C5_child_profile"] ||
        _reject("braided receipt changed its dependent profile")
    nothing
end

function _validate_symmetry_route(documents, root)
    body = root["body"]
    receipt = _resolved_document(
        documents, body["symmetry_receipt"], "symmetry receipt")
    receipt["body"]["subject"] == body["symmetry_proposal"] ||
        _reject("symmetry receipt subject differs from selected proposal")
    bundle = _resolved_document(
        documents, body["symmetry_bundle"], "symmetry bundle")
    request = _resolved_document(
        documents, bundle["body"]["request_reference"], "symmetry request")
    expected = Dict(
        "query_kind" => "complete_partial_presentation",
        "target_profile" => "braided-fusion-category-validity@v1",
        "presentation_profile" => NFR_PRESENTATION_SCHEMA,
        "solver_route_profile" => "a1-wzw-q6j-fr-constructor@v1",
        "equivalence_profile" => "no-equivalence-claim@v1")
    _validate_request_profile(request, expected, "symmetry")
    for proposal in bundle["body"]["proposals"]
        _validate_json_reference_profile(
            proposal["proposal_artifact"], NFR_PRESENTATION_SCHEMA,
            "symmetry proposal")
    end
    count(proposal -> proposal["proposal_artifact"] ==
              body["symmetry_proposal"], bundle["body"]["proposals"]) == 1 ||
        _reject("symmetry receipt subject is not one archived proposal")
    parameter_reference = request["body"]["exact_coordinate_domain"]
    _validate_json_reference_profile(
        parameter_reference, SYMMETRY_PARAMETER_SCHEMA,
        "symmetry coordinate domain")
    parameter = _resolved_document(
        documents, parameter_reference, "symmetry parameter")
    ruleset_reference = parameter["ruleset"]
    request["body"]["input_artifacts"] ==
        Any[parameter_reference, ruleset_reference] ||
        _reject("symmetry request changed its parameter/ruleset closure")
    level = parameter["coordinates"]["level"]
    proposal = _resolved_document(
        documents, body["symmetry_proposal"], "symmetry proposal")
    origins = _validate_origin_ownership(
        documents, bundle, request, body["symmetry_origins"];
        lane = "symmetry_coordinates",
        route = expected["solver_route_profile"])
    length(origins) == 1 ||
        _reject("A1 symmetry batch does not have one origin")
    origin_body = origins[1]["body"]
    origin_body["solver_index"] == 1 &&
        origin_body["raw_origin_id"] ==
            "a1-wzw-q6j-fr/level-" * lpad(string(level), 4, '0') ||
        _reject("A1 symmetry origin changed its coordinate")
    producers = origin_body["producer_artifacts"]
    length(producers) == 1 &&
        producers[1]["artifact_schema"] == A1_PRIMARY_SCHEMA ||
        _reject("symmetry root does not have one primary producer")
    primary = _resolved_document(
        documents, producers[1], "A1 primary producer")
    primary["level"] == level && primary["spec"] == proposal ||
        _reject("symmetry primary output differs from proposal")
    accounting = bundle["body"]["materialization_accounting"]
    bundle["body"]["execution_outcome"] == "COMPLETED" &&
        accounting["raw_engine_candidates_seen"] == 1 &&
        accounting["complete_presentations_materialized"] == 1 &&
        accounting["distinct_complete_presentations"] == 1 &&
        accounting["emitted_distinct_proposals"] == 1 &&
        accounting["all_raw_candidate_dispositions_accounted"] === true ||
        _reject("symmetry producer accounting changed")
    receipt_body = receipt["body"]
    costs = [row["cost_class"] for row in receipt_body["predicate_plan"]]
    receipt_body["verifier_role"] == "primary_exact" &&
        receipt_body["verification_scope"] == "one_closed_presentation" &&
        receipt_body["proposition_profile"] ==
            "braided-fusion-category-validity@v1" &&
        receipt_body["verification_route_profile"] ==
            "exact-scalar-closed-object@v1" &&
        receipt_body["implementation"]["artifact_schema"] ==
            CLOSED_IMPLEMENTATION_SCHEMA &&
        receipt_body["parent_receipt_ids"] == Any[] &&
        receipt_body["outcome"] == "PROVED" &&
        costs == Any[
            "C0_contract_bytes", "C4_global_coherence", "C5_child_profile"] &&
        receipt_body["fresh_process"] === false ||
        _reject("symmetry receipt changed its closed braided profile")
    nothing
end

function _validate_state_assembly_projection(
        documents, state, assembly, runtime_root, legacy_root,
        expected_roles, manifest_root_ids)
    state_body = state["body"]
    assembly_body = assembly["body"]
    runtime_body = runtime_root["body"]
    runtime_root_id = String(runtime_root["root_id"])
    legacy_id_field = legacy_root["schema"] == A1_ROOT_SCHEMA ?
        "root_id" : "chain_id"
    legacy_root_id = String(legacy_root[legacy_id_field])

    String(assembly_body["receipt_state"]["artifact_id"]) ==
            state["state_id"] &&
        assembly_body["receipt_root"] == state_body["receipt_root"] &&
        String(assembly_body["receipt_root"]["artifact_id"]) ==
            runtime_root_id &&
        runtime_body["legacy_root"]["artifact_id"] == legacy_root_id ||
        _reject("compact state/assembly parent binding changed")
    manifest_root_ids == Any[assembly["assembly_id"]] ||
        _reject("compact receipt assembly is not the sole manifest root")

    role_receipt_references = if legacy_root["schema"] == A1_ROOT_SCHEMA
        Dict{String,Any}(
            "symmetry_braided" => legacy_root["body"]["symmetry_receipt"])
    else
        Dict{String,Any}(
            "fusion_parent" => legacy_root["body"]["fusion_receipt"],
            "braided_child" => legacy_root["body"]["braided_receipt"])
    end
    actual_roles = sort([
        String(row["role"]) for row in state_body["receipts"]])
    actual_roles == sort(collect(String.(expected_roles))) &&
        Set(actual_roles) == Set(keys(role_receipt_references)) ||
        _reject("compact state changed its route receipt-role universe")
    expected_route_receipt_ids = Set(
        String(reference["artifact_id"])
        for reference in values(role_receipt_references))

    receipt_ids = Set{String}()
    for row in state_body["receipts"]
        receipt = _resolved_document(
            documents, row["receipt"], "compact state receipt")
        get(receipt, "schema", nothing) == VERIFICATION_RECEIPT_SCHEMA ||
            _reject("compact state row does not resolve to a receipt")
        receipt_id = String(receipt["receipt_id"])
        String(row["receipt"]["artifact_id"]) == receipt_id &&
            receipt_id == String(
                role_receipt_references[String(row["role"])]["artifact_id"]) &&
            row["outcome"] == receipt["body"]["outcome"] &&
            row["parent_receipt_ids"] ==
                receipt["body"]["parent_receipt_ids"] ||
            _reject("compact state differs from its resolved receipt")
        push!(receipt_ids, receipt_id)
    end
    receipt_ids == expected_route_receipt_ids ||
        _reject("compact state receipt set differs from the route root")

    expected_edges = Any[]
    for row in state_body["receipts"]
        for parent_id in row["parent_receipt_ids"]
            if String(parent_id) in receipt_ids
                push!(expected_edges, Dict{String,Any}(
                    "dependent_receipt_id" =>
                        String(row["receipt"]["artifact_id"]),
                    "role" => "proved_parent",
                    "dependency_receipt_id" => String(parent_id)))
            end
        end
    end
    sort!(expected_edges; by = edge -> (
        String(edge["dependent_receipt_id"]), String(edge["role"]),
        String(edge["dependency_receipt_id"])))
    state_body["dependency_edges"] == expected_edges ||
        _reject("compact state changed its typed receipt dependencies")
    assembly_body["receipt_count"] == length(state_body["receipts"]) &&
        assembly_body["dependency_edge_count"] == length(expected_edges) &&
        assembly_body["conflict_count"] == length(state_body["conflicts"]) ||
        _reject("compact assembly changed its complete accounting")
    nothing
end

function _validate_cross_document_bindings(
        documents, references, manifest_root_ids)
    for (artifact_id, document) in documents
        document isa AbstractDict || continue
        schema = get(document, "schema", nothing)
        if schema == PROPOSAL_BUNDLE_SCHEMA
            body = document["body"]
            request_reference = body["request_reference"]
            request_id = String(request_reference["artifact_id"])
            request = get(documents, request_id, nothing)
            request isa AbstractDict &&
                get(request, "schema", nothing) == SOLVER_REQUEST_SCHEMA ||
                _unresolved("proposal bundle has no validated solver request")
            request_body = request["body"]
            body["query_kind"] == request_body["query_kind"] &&
                body["source_mode"] == request_body["source_mode"] ||
                _reject("proposal bundle changed its linked request semantics")
            get(references, request_id, nothing) == request_reference ||
                _unresolved("proposal bundle request binding is not exact")
        elseif schema == VERIFICATION_RECEIPT_SCHEMA
            body = document["body"]
            implementation_id = String(
                body["implementation"]["artifact_id"])
            implementation = get(documents, implementation_id, nothing)
            implementation isa AbstractDict &&
                get(implementation, "schema", nothing) in
                    (BRAIDED_IMPLEMENTATION_SCHEMA,
                     CLOSED_IMPLEMENTATION_SCHEMA) ||
                _unresolved("receipt has no validated implementation document")
            implementation_components = [
                row["artifact"]
                for row in implementation["body"]["components"]]
            sort!(implementation_components;
                  by = reference -> String(reference["artifact_id"]))
            body["component_closure"] == implementation_components ||
                _reject("receipt component closure differs from implementation")
            for parent_id in body["parent_receipt_ids"]
                parent = get(documents, String(parent_id), nothing)
                parent isa AbstractDict &&
                    get(parent, "schema", nothing) ==
                        VERIFICATION_RECEIPT_SCHEMA ||
                    _unresolved("receipt parent is absent from the closure")
            end
            for parent_id in body["parent_implementation_ids"]
                parent = get(documents, String(parent_id), nothing)
                parent isa AbstractDict &&
                    get(parent, "schema", nothing) in
                        (BRAIDED_IMPLEMENTATION_SCHEMA,
                         CLOSED_IMPLEMENTATION_SCHEMA) ||
                    _unresolved(
                        "parent implementation is absent from the closure")
            end
        end
    end
    scalar_roots = [
        document for document in values(documents)
        if document isa AbstractDict &&
           get(document, "schema", nothing) == SCALAR_ROOT_SCHEMA]
    symmetry_roots = [
        document for document in values(documents)
        if document isa AbstractDict &&
           get(document, "schema", nothing) == A1_ROOT_SCHEMA]
    scalar_runtime_roots = [
        document for document in values(documents)
        if document isa AbstractDict &&
           get(document, "schema", nothing) == SCALAR_RUNTIME_ROOT_SCHEMA]
    symmetry_runtime_roots = [
        document for document in values(documents)
        if document isa AbstractDict &&
           get(document, "schema", nothing) == A1_RUNTIME_ROOT_SCHEMA]
    states = [
        document for document in values(documents)
        if document isa AbstractDict &&
           get(document, "schema", nothing) == RECEIPT_STATE_SCHEMA]
    assemblies = [
        document for document in values(documents)
        if document isa AbstractDict &&
           get(document, "schema", nothing) == RECEIPT_ASSEMBLY_SCHEMA]
    length(scalar_roots) <= 1 && length(symmetry_roots) <= 1 ||
        _reject("fixed CR-1 closure repeats a route root")
    length(scalar_runtime_roots) <= 1 &&
        length(symmetry_runtime_roots) <= 1 &&
        length(states) <= 1 && length(assemblies) <= 1 ||
        _reject("fixed CR-1 closure repeats a runtime/state/assembly root")
    !isempty(scalar_roots) && _validate_scalar_route(documents, only(scalar_roots))
    !isempty(symmetry_roots) &&
        _validate_symmetry_route(documents, only(symmetry_roots))
    runtime_root_count = length(scalar_runtime_roots) +
        length(symmetry_runtime_roots)
    if !isempty(states) || !isempty(assemblies)
        length(states) == 1 && length(assemblies) == 1 &&
            runtime_root_count == 1 ||
            _reject("compact state/assembly route closure is incomplete")
        if !isempty(scalar_runtime_roots)
            length(scalar_roots) == 1 && isempty(symmetry_roots) ||
                _reject("scalar runtime root lacks one scalar legacy root")
            runtime_root = only(scalar_runtime_roots)
            legacy_root = only(scalar_roots)
            expected_roles = ("fusion_parent", "braided_child")
        else
            length(symmetry_roots) == 1 && isempty(scalar_roots) ||
                _reject("symmetry runtime root lacks one symmetry legacy root")
            runtime_root = only(symmetry_runtime_roots)
            legacy_root = only(symmetry_roots)
            expected_roles = ("symmetry_braided",)
        end
        _validate_state_assembly_projection(
            documents, only(states), only(assemblies), runtime_root,
            legacy_root, expected_roles, manifest_root_ids)
    end
    nothing
end

function _validate_profile_artifact(descriptor, reference, raw,
                                    handlers, artifact_id)
    reference["media_type"] == descriptor["media_type"] ||
        _reject("artifact media type differs from its registered profile")
    schema = String(reference["artifact_schema"])
    if schema == IDENTITY_NODE_SCHEMA
        descriptor["byte_validation_profile"] == "autotqft-exact-json@v1" &&
            descriptor["identity_validation_profile"] ==
                "complete-envelope-identity-node-content-address@v1" &&
            descriptor["dependency_extraction_profile"] ==
                "complete-envelope-identity-occurrences@v1" ||
            _reject("identity-node profile descriptor changed")
        _require_exact_bridge_rules(descriptor, "identity_dependency")
        document = _validate_node_document(parse_exact_json_bytes(raw))
        document["node_id"] == artifact_id ||
            _reject("identity-node reference differs from its internal ID")
        return document, _bridge_dependencies(document, artifact_id)
    elseif schema == LOGICAL_ROOT_SCHEMA
        descriptor["byte_validation_profile"] == "autotqft-exact-json@v1" &&
            descriptor["identity_validation_profile"] ==
                "complete-envelope-logical-root-content-address@v1" &&
            descriptor["dependency_extraction_profile"] ==
                "complete-envelope-root-identity-occurrences@v1" ||
            _reject("logical-root profile descriptor changed")
        _require_exact_bridge_rules(descriptor, "root_identity")
        document = _validate_root_document(parse_exact_json_bytes(raw))
        document["root_id"] == artifact_id ||
            _reject("logical-root reference differs from its internal ID")
        return document, _bridge_dependencies(document, artifact_id)
    elseif schema == RUNTIME_CONTRACT_SCHEMA
        _require_exact_runtime_descriptor(descriptor)
        document = _validate_runtime_document(parse_exact_json_bytes(raw))
        document["runtime_id"] == artifact_id ||
            _reject("Runtime reference differs from its internal ID")
        return document, _runtime_dependencies(document, artifact_id)
    elseif any(row -> row[1] == schema, _SOURCE_PROFILE_ROWS)
        media_type = only(row[2] for row in _SOURCE_PROFILE_ROWS if row[1] == schema)
        _require_exact_source_descriptor(descriptor, schema, media_type)
        raw isa AbstractVector{UInt8} ||
            _reject("opaque Runtime source is not exact bytes")
        return raw, DependencyOccurrence[]
    elseif schema in _BUILTIN_EXACT_JSON_PROFILES
        _require_exact_json_descriptor(descriptor, schema)
        document = parse_exact_json_bytes(raw)
        validated = _validate_fixed_exact_json_artifact(schema, document)
        return validated,
            _compact_reference_dependencies(validated, artifact_id)
    end

    handler = get(handlers, schema, nothing)
    handler === nothing && _unresolved(
        "independent replayer has no bound validator for profile " * schema)
    handler isa ProfileHandler ||
        _reject("profile handler has the wrong type")
    _handler_matches_descriptor(handler, descriptor) ||
        _reject("profile handler does not bind the registry descriptor")
    parsed = if descriptor["byte_validation_profile"] ==
            "autotqft-exact-json@v1"
        parse_exact_json_bytes(raw)
    elseif descriptor["byte_validation_profile"] == "exact-opaque-bytes@v1"
        raw
    else
        _unresolved("unsupported byte-validation profile")
    end
    validated = try
        handler.validate_document(parsed, reference)
    catch error
        error isa Union{ReplayRejected,ReplayUnresolved} && rethrow()
        _reject("independent profile validation failed: " * sprint(showerror, error))
    end
    occurrences = try
        collect(handler.extract_dependencies(validated, reference))
    catch error
        error isa Union{ReplayRejected,ReplayUnresolved} && rethrow()
        _reject("independent dependency extraction failed: " * sprint(showerror, error))
    end
    validated, occurrences
end

"""Read and independently validate one immutable CR-1 archive closure.

The complete fixed scalar/A1 universe is built in: 22 exact-JSON profiles,
five opaque source profiles, the fixed CR-1 Runtime profile, and two
complete-envelope bridge profiles.  A caller-supplied `ProfileHandler` can
qualify a later explicit registry extension, but its use remains recorded and
cannot produce release or scientific authority.
"""
function verify_archive(archive_directory::AbstractString,
                        manifest_id::AbstractString;
                        profile_handlers = Dict{String,ProfileHandler}(),
                        validate_identities::Bool = true)
    archive = _assert_real_directory(archive_directory, "archive directory")
    objects_directory = _assert_real_directory(
        joinpath(archive, "objects"), "archive objects directory")
    roots_directory = _assert_real_directory(
        joinpath(archive, "roots"), "archive roots directory")
    manifest_name = archive_address_filename("manifest", manifest_id, ".json")
    manifest_raw = _read_regular_file(
        joinpath(roots_directory, manifest_name), "archive manifest root")
    manifest = validate_closure_manifest(parse_exact_json_bytes(manifest_raw))
    manifest["manifest_id"] == manifest_id ||
        _reject("archive root path and manifest ID differ")

    references = Dict(
        String(reference["artifact_id"]) => Dict{String,Any}(reference)
        for reference in manifest["body"]["artifact_index"])
    bytes_by_id = Dict{String,Vector{UInt8}}()
    for artifact_id in sort(collect(keys(references)))
        reference = references[artifact_id]
        object_name = archive_address_filename(
            "artifact", artifact_id, ".bin")
        raw = _read_regular_file(
            joinpath(objects_directory, object_name),
            "archived artifact " * artifact_id)
        _reference_matches_bytes(reference, raw, "archived artifact")
        bytes_by_id[artifact_id] = raw
    end

    registry_reference = manifest["body"]["profile_registry"]
    registry_id = String(registry_reference["artifact_id"])
    registry = validate_profile_registry(
        parse_exact_json_bytes(bytes_by_id[registry_id]))
    registry["registry_id"] == registry_id ||
        _reject("profile registry reference differs from its internal ID")
    descriptors = _descriptor_map(registry)

    documents = Dict{String,Any}()
    extracted = DependencyOccurrence[]
    for artifact_id in sort(collect(keys(references)))
        artifact_id == registry_id && continue
        reference = references[artifact_id]
        schema = String(reference["artifact_schema"])
        descriptor = get(descriptors, schema, nothing)
        descriptor === nothing &&
            _unresolved("artifact profile is absent from the registry")
        document, occurrences = _validate_profile_artifact(
            descriptor, reference, bytes_by_id[artifact_id],
            profile_handlers, artifact_id)
        document isa AbstractDict &&
            _validate_embedded_reference_bindings(document, references)
        if schema == RUNTIME_CONTRACT_SCHEMA
            registry_id == _FIXED_PROFILE_REGISTRY_ID ||
                _reject("Runtime contract was resolved under a substituted registry")
            document["body"]["profile_registry"]["registry_id"] == registry_id ||
                _reject("Runtime contract and archive profile registry differ")
        end
        documents[artifact_id] = document
        rules = _profile_rules(descriptor)
        seen = Set{String}()
        for occurrence in occurrences
            occurrence isa DependencyOccurrence ||
                _reject("profile emitted an untyped dependency occurrence")
            occurrence.dependent_artifact_id == artifact_id ||
                _reject("profile emitted a dependency for another artifact")
            occursin(_OCCURRENCE_RE, occurrence.occurrence) ||
                _reject("profile emitted an invalid occurrence key")
            occurrence.occurrence in seen &&
                _reject("profile repeated a dependency occurrence key")
            push!(seen, occurrence.occurrence)
            targets = get(rules, occurrence.role, nothing)
            targets === nothing &&
                _reject("profile emitted an unregistered dependency role")
            target_reference = get(
                references, occurrence.dependency_artifact_id, nothing)
            target_reference === nothing &&
                _unresolved("profile dependency has no exact artifact bytes")
            target_reference["artifact_schema"] in targets ||
                _reject("profile dependency has a mistyped target")
            push!(extracted, occurrence)
        end
    end
    _validate_cross_document_bindings(
        documents, references, Any[String.(manifest["body"]["roots"])...])
    sort!(extracted; by = occurrence -> (
        occurrence.dependent_artifact_id, occurrence.occurrence,
        occurrence.role, occurrence.dependency_artifact_id))
    declared = [DependencyOccurrence(
        String(edge["dependent_artifact_id"]), String(edge["occurrence"]),
        String(edge["role"]), String(edge["dependency_artifact_id"]))
        for edge in manifest["body"]["dependency_occurrences"]]
    extracted == declared ||
        _reject("manifest graph differs from independently extracted dependencies")

    resolved = ResolvedArchive(
        archive, String(manifest_id), Dict{String,Any}(manifest),
        Dict{String,Any}(registry),
        references, bytes_by_id, documents,
        String.(manifest["body"]["roots"]), !isempty(profile_handlers))
    validate_identities && _validate_bridge_identities_state!(resolved)
    resolved
end

function _resolve_link_reference(resolved::ResolvedArchive, marker)
    reference = validate_artifact_reference(marker["artifact"])
    artifact_id = String(reference["artifact_id"])
    get(resolved.references, artifact_id, nothing) == reference ||
        _unresolved("wire link reference differs from the exact closure")
    node = get(resolved.documents, artifact_id, nothing)
    node isa AbstractDict && get(node, "schema", nothing) == IDENTITY_NODE_SCHEMA ||
        _unresolved("wire link target is not a resolved identity node")
    node["body"]["original_identity_id"] == marker["original_identity_id"] ||
        _reject("wire link original identity ID differs from its node")
    artifact_id, node
end

function _write_expanded_wire(io, resolved::ResolvedArchive, wire,
                              active::Set{String})
    wire_type = String(wire["wire_type"])
    if wire_type in ("identity", "identity_reference")
        artifact_id, node = _resolve_link_reference(resolved, wire)
        artifact_id in active &&
            _reject("bridge expansion encountered an identity cycle")
        if wire_type == "identity_reference"
            _emit(io, "{")
            write_canonical_json(io, "canonical_identity")
            _emit(io, ":")
        end
        push!(active, artifact_id)
        _write_expanded_wire(
            io, resolved, node["body"]["packed_identity"], active)
        delete!(active, artifact_id)
        if wire_type == "identity_reference"
            _emit(io, ",")
            write_canonical_json(io, "id")
            _emit(io, ":")
            write_canonical_json(io, node["body"]["original_identity_id"])
            _emit(io, ",")
            write_canonical_json(io, "schema")
            _emit(io, ":")
            write_canonical_json(io, IDENTITY_REFERENCE_SCHEMA)
            _emit(io, "}")
        end
    elseif wire_type == "null"
        _emit(io, "null")
    elseif wire_type in ("boolean", "integer", "string")
        write_canonical_json(io, wire["value"])
    elseif wire_type == "array"
        _emit(io, "[")
        for (index, child) in enumerate(wire["items"])
            index == 1 || _emit(io, ",")
            _write_expanded_wire(io, resolved, child, active)
        end
        _emit(io, "]")
    elseif wire_type == "object"
        _emit(io, "{")
        for (index, member) in enumerate(wire["members"])
            index == 1 || _emit(io, ",")
            write_canonical_json(io, member["key"])
            _emit(io, ":")
            _write_expanded_wire(io, resolved, member["value"], active)
        end
        _emit(io, "}")
    else
        _reject("cannot expand an unknown wire tag")
    end
    nothing
end

function _identity_members(node)
    _wire_object_members(node["body"]["packed_identity"], "packed identity")
end

function _validate_bridge_identity!(resolved::ResolvedArchive,
                                    artifact_id::String,
                                    active::Set{String},
                                    validated::Set{String})
    artifact_id in validated && return
    artifact_id in active &&
        _reject("identity-node dependency graph contains a cycle")
    push!(active, artifact_id)
    node = resolved.documents[artifact_id]
    _validate_node_document(node)
    node["node_id"] == artifact_id ||
        _reject("identity-node document changed after archive resolution")
    canonical_stream_bytes(node) == resolved.artifact_bytes[artifact_id] ||
        _reject("identity-node parsed value differs from its exact bytes")
    for marker in validate_wire(node["body"]["packed_identity"])
        dependency_id, _dependency = _resolve_link_reference(resolved, marker)
        _validate_bridge_identity!(
            resolved, dependency_id, active, validated)
    end
    members = _identity_members(node)
    domain = _link_free_wire_value(members["domain"], "identity domain")
    namespace = _link_free_wire_value(members["namespace"], "identity namespace")
    digest = _link_free_wire_value(members["digest"], "identity digest")
    identity_id = _link_free_wire_value(members["id"], "identity ID")
    sink = _HashSink()
    _emit(sink, "[")
    write_canonical_json(sink, "autotqft-canonical-identity@v1")
    _emit(sink, ",")
    write_canonical_json(sink, domain)
    _emit(sink, ",")
    write_canonical_json(sink, namespace)
    _emit(sink, ",")
    write_canonical_json(sink, "autotqft-exact-json@v1")
    _emit(sink, ",")
    _write_expanded_wire(sink, resolved, members["payload"], Set([artifact_id]))
    _emit(sink, "]")
    _count, actual_digest = _finish_hash!(sink)
    actual_digest == digest ||
        _reject("reconstructed identity digest does not bind its payload")
    CanonicalIdentity.identity_id(namespace, actual_digest) == identity_id ||
        _reject("reconstructed identity ID does not bind its digest")
    identity_id == node["body"]["original_identity_id"] ||
        _reject("reconstructed identity differs from its declared address")
    delete!(active, artifact_id)
    push!(validated, artifact_id)
    nothing
end

function _validate_bridge_identities_state!(resolved::ResolvedArchive)
    # Validation state is transaction-local.  Nothing cached in the returned
    # read capability may be promoted to a verdict after caller-visible data
    # has changed.
    validated = Set{String}()
    identity_ids = sort([
        artifact_id for (artifact_id, reference) in resolved.references
        if reference["artifact_schema"] == IDENTITY_NODE_SCHEMA])
    for artifact_id in identity_ids
        _validate_bridge_identity!(
            resolved, artifact_id, Set{String}(), validated)
    end
    resolved
end

function _fresh_builtin_state(resolved::ResolvedArchive)
    resolved.external_profile_handlers_used && _unresolved(
        "oracle replay cannot claim no category algebra after executing " *
        "caller-supplied profile handlers")
    # The caller-visible parsed dictionaries are diagnostics, never a cache or
    # replay verdict.  Every public replay operation reopens the explicitly
    # selected physical root and all referenced exact bytes.
    verify_archive(
        resolved.archive_directory, resolved.manifest_id;
        validate_identities = false)
end

function validate_bridge_identities!(resolved::ResolvedArchive)
    fresh = _fresh_builtin_state(resolved)
    _validate_bridge_identities_state!(fresh)
    resolved
end

"""Materialize a small wire value for qualification tests.

The resolver receives the complete link marker and must return one canonical
identity object.  Production-size replay should use `emit_logical_root` so the
expanded tree is never materialized.
"""
function decode_wire(wire, resolver::Function)
    validate_wire(wire)
    function decode(item)
        wire_type = String(item["wire_type"])
        if wire_type in ("identity", "identity_reference")
            identity = resolver(item)
            try
                CanonicalIdentity.validate_identity(identity)
            catch error
                _reject("wire resolver returned an invalid canonical identity: " *
                        sprint(showerror, error))
            end
            identity["id"] == item["original_identity_id"] ||
                _reject("wire resolver returned the wrong identity")
            if wire_type == "identity"
                return identity
            end
            return Dict{String,Any}(
                "schema" => IDENTITY_REFERENCE_SCHEMA,
                "id" => identity["id"],
                "canonical_identity" => identity)
        elseif wire_type == "null"
            return nothing
        elseif wire_type in ("boolean", "integer", "string")
            return item["value"]
        elseif wire_type == "array"
            return [decode(child) for child in item["items"]]
        elseif wire_type == "object"
            return Dict{String,Any}(
                String(member["key"]) => decode(member["value"])
                for member in item["members"])
        end
        _reject("cannot decode an unknown wire tag")
    end
    decode(wire)
end

function _logical_root_document(resolved::ResolvedArchive, root_id::String)
    root_id in resolved.root_ids ||
        _reject("requested logical root is not a manifest root")
    reference = resolved.references[root_id]
    reference["artifact_schema"] == LOGICAL_ROOT_SCHEMA ||
        _reject("requested manifest root is not a complete-envelope root")
    root = get(resolved.documents, root_id, nothing)
    root isa AbstractDict || _unresolved("logical root document is unavailable")
    _validate_root_document(root)
    root["root_id"] == root_id ||
        _reject("logical-root document changed after archive resolution")
    canonical_stream_bytes(root) == resolved.artifact_bytes[root_id] ||
        _reject("logical-root parsed value differs from its exact bytes")
    root
end

function _emit_logical_root_state(io, resolved::ResolvedArchive,
                                  root_id::String)
    _validate_bridge_identities_state!(resolved)
    root = _logical_root_document(resolved, root_id)
    _write_expanded_wire(
        io, resolved, root["body"]["packed_root"], Set{String}())
    nothing
end

function emit_logical_root(io, resolved::ResolvedArchive,
                           root_id::AbstractString)
    fresh = _fresh_builtin_state(resolved)
    _emit_logical_root_state(io, fresh, String(root_id))
end

function measure_logical_root(resolved::ResolvedArchive,
                              root_id::AbstractString)
    fresh = _fresh_builtin_state(resolved)
    selected_root_id = String(root_id)
    root = _logical_root_document(fresh, selected_root_id)
    count, digest = _measure_emission(
        io -> _emit_logical_root_state(io, fresh, selected_root_id))
    body = root["body"]
    count == body["expanded_root_byte_count"] ||
        _reject("expanded root byte count differs from its declaration")
    digest == body["expanded_root_sha256"] ||
        _reject("expanded root digest differs from its declaration")
    count, digest
end

mutable struct _OracleSink <: IO
    expected::IO
    buffer::Vector{UInt8}
    filled::Int
    context::SHA.SHA2_256_CTX
    count::Int
end

function _OracleSink(expected::IO; buffer_size::Int = 1 << 16)
    buffer_size > 0 || _reject("oracle comparison buffer is invalid")
    _OracleSink(
        expected, Vector{UInt8}(undef, buffer_size), 0,
        SHA.SHA2_256_CTX(), 0)
end

function _flush_oracle!(sink::_OracleSink)
    sink.filled == 0 && return
    emitted = @view sink.buffer[1:sink.filled]
    expected = read(sink.expected, sink.filled)
    if length(expected) != sink.filled
        _reject("oracle stream is truncated at byte " *
                string(sink.count + length(expected) + 1))
    end
    mismatch = findfirst(index -> emitted[index] != expected[index],
                         eachindex(emitted))
    mismatch === nothing ||
        _reject("oracle stream differs at byte " *
                string(sink.count + mismatch))
    SHA.update!(sink.context, emitted)
    sink.count += sink.filled
    sink.filled = 0
    nothing
end

function Base.write(sink::_OracleSink, bytes::AbstractVector{UInt8})
    source_index = firstindex(bytes)
    remaining = length(bytes)
    while remaining > 0
        capacity = length(sink.buffer) - sink.filled
        capacity == 0 && (_flush_oracle!(sink); capacity = length(sink.buffer))
        copied = min(capacity, remaining)
        copyto!(sink.buffer, sink.filled + 1, bytes, source_index, copied)
        sink.filled += copied
        source_index += copied
        remaining -= copied
    end
    length(bytes)
end


function Base.write(sink::_OracleSink, bytes::Base.CodeUnits)
    source_index = firstindex(bytes)
    remaining = length(bytes)
    while remaining > 0
        capacity = length(sink.buffer) - sink.filled
        capacity == 0 && (_flush_oracle!(sink); capacity = length(sink.buffer))
        copied = min(capacity, remaining)
        copyto!(sink.buffer, sink.filled + 1, bytes, source_index, copied)
        sink.filled += copied
        source_index += copied
        remaining -= copied
    end
    length(bytes)
end

function _finish_oracle!(sink::_OracleSink)
    _flush_oracle!(sink)
    eof(sink.expected) ||
        _reject("oracle stream has trailing bytes after byte " * string(sink.count))
    sink.count, bytes2hex(SHA.digest!(sink.context))
end

function compare_logical_root_oracle(resolved::ResolvedArchive,
                                     root_id::AbstractString,
                                     oracle_path::AbstractString)
    fresh = _fresh_builtin_state(resolved)
    selected_root_id = String(root_id)
    root = _logical_root_document(fresh, selected_root_id)
    path = String(oracle_path)
    ispath(path) || _unresolved("oracle stream is missing")
    islink(path) && _reject("oracle stream is a symbolic link")
    isfile(path) || _reject("oracle stream is not a regular file")
    expected = try
        Base.Filesystem.open(
            path, Base.JL_O_RDONLY | Base.JL_O_CLOEXEC |
                  Base.JL_O_NOFOLLOW)
    catch error
        _reject("oracle stream could not be opened without following links: " *
                sprint(showerror, error))
    end
    count, digest = try
        isfile(expected) || _reject("opened oracle is not a regular file")
        sink = _OracleSink(expected)
        _emit_logical_root_state(sink, fresh, selected_root_id)
        _finish_oracle!(sink)
    finally
        close(expected)
    end
    body = root["body"]
    count == body["expanded_root_byte_count"] ||
        _reject("oracle-matched root has the wrong declared byte count")
    digest == body["expanded_root_sha256"] ||
        _reject("oracle-matched root has the wrong declared digest")
    OracleComparison(
        count, digest, true, false, false, false, false, false)
end

end
