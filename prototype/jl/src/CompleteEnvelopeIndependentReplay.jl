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

const _SOURCE_PROFILE_ROWS = (
    ("implementation-source@v1", "text/plain"),
    ("json-document-source@v1", "application/json"),
    ("json-schema-source@v1", "application/json"),
    ("julia-source@v1", "text/plain"),
    ("python-source@v1", "text/plain"),
)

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

"""An explicitly supplied, non-authoritative validator for an unimplemented profile.

Released independent evidence must bind reviewed handlers in this component's
own source closure.  Accepting a handler here is useful for qualification and
incremental implementation, but never grants scientific or release authority.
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

function _validate_profile_component_binding(binding)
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
        "semantic_sha256" => _EFFECTIVE_COMPONENT_SEMANTIC_SHA256) ||
        _reject("effective component-registry binding changed")
    source = _require_keys(
        payload["source_registry"],
        ("schema", "registry_version", "semantic_sha256"),
        "source component-registry binding")
    source == Dict{String,Any}(
        "schema" => _SOURCE_COMPONENT_SCHEMA,
        "registry_version" => _SOURCE_COMPONENT_VERSION,
        "semantic_sha256" => _SOURCE_COMPONENT_SEMANTIC_SHA256) ||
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
    profile_registry = _require_keys(
        body["profile_registry"], ("schema", "registry_id"),
        "Runtime profile-registry binding")
    profile_registry == Dict{String,Any}(
        "schema" => PROFILE_REGISTRY_SCHEMA,
        "registry_id" => _FIXED_PROFILE_REGISTRY_ID) ||
        _reject("Runtime contract changed its fixed profile registry")

    component = _validate_profile_component_binding(
        body["profile_component_binding"])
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

    expected_id = _RUNTIME_PREFIX * _canonical_sha256(
        Any[_RUNTIME_TAG, body])
    object["runtime_id"] == expected_id ||
        _reject("Runtime ID does not bind its complete body")
    if require_fixed_candidate
        object["runtime_id"] == _FIXED_RUNTIME_ID ||
            _reject("Runtime contract substituted the frozen v2 candidate")
    end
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

The two complete-envelope bridge profiles, the fixed CR-1 Runtime profile, and
its five opaque source profiles are built in at this checkpoint.  An archive
containing any of the other 22 registered profiles fails unresolved unless an
explicitly matching `ProfileHandler` is supplied.  Such caller-supplied
handlers remain qualification-only and cannot produce release or scientific
authority.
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
