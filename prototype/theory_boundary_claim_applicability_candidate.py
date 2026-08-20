"""Candidate structural declarations for a future claim-scoped phase gate.

The historical v1 gate projects the complete boundary registry.  This
candidate successor currently consumes two *untrusted structural
declarations*: one intended for a clean product subject and one intended for
post-freeze external validation.  Each declaration records caller-supplied
roots and the registry-relative transitive closure of those roots.  The
descriptor is content-shaped, but subject bytes are not replayed and no
deterministic role-specific scope compiler has been frozen.  Consequently a
structurally clear declaration is never phase-launch-ready.

The next human decision is to freeze two typed subject schemas and one
versioned deterministic compiler per role.  Only that future compiler may
derive roots, source-blindness, and phase applicability from replayed subject
bytes.  Until then, relevance is neither inferred from a file path,
semantic-class name, learned selector, nor granted by caller declarations.

The artifact is a structural diagnostic only.  This version can never be
launch-ready and grants no scientific, release, genesis, writer, or product
authority.
"""

import hashlib
import json
import os
import re

import jsonschema

import theory_boundary_gate as LEGACY


SCHEMA = "theory-boundary-claim-applicability@v1-candidate"
MANIFEST_SCHEMA = "theory-boundary-claim-manifest@v1-candidate"
PROPOSITION_SCHEMA = "theory-boundary-manifest-proposition@v1-candidate"

CLEAN_ROLE = "clean_product_manifest"
EXTERNAL_ROLE = "external_validation"
ROLES = (CLEAN_ROLE, EXTERNAL_ROLE)

CLEAN_PROFILE = "caller-declared-clean-product-structural-roots@v1-candidate"
EXTERNAL_PROFILE = (
    "caller-declared-external-validation-structural-roots@v1-candidate")

AUTHORITY = (
    "candidate_structural_boundary_declaration_scope_policy_unresolved_"
    "no_scientific_release_genesis_writer_or_product_authority")
SCOPE_POLICY_STATUS = "CLAIM_SCOPE_POLICY_UNRESOLVED"
NEXT_HUMAN_DECISION = (
    "FREEZE_TWO_TYPED_SUBJECT_SCHEMAS_AND_DETERMINISTIC_ROLE_SPECIFIC_"
    "SCOPE_COMPILERS")

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "theory_boundary_claim_applicability_v1_candidate.schema.json")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_BOUNDARY_ID = re.compile(r"^[a-z][a-z0-9_]*$")
_ARTIFACT_SCHEMA = re.compile(r"^[a-z][a-z0-9-]*@v[0-9]+(?:-candidate)?$")

_PROPOSITION_PROTOCOL = "autotqft-theory-boundary-proposition@v1-candidate"
_MANIFEST_PROTOCOL = "autotqft-theory-boundary-claim-manifest@v1-candidate"
_APPLICABILITY_PROTOCOL = (
    "autotqft-theory-boundary-claim-applicability@v1-candidate")

_CLAIM_BOUNDARIES = {
    "selection_method": (
        "CALLER_DECLARED_STRUCTURAL_ROOTS_NO_SCOPE_OR_LAUNCH_AUTHORITY"),
    "subject_bytes_replayed": False,
    "deterministic_scope_compiler_used": False,
    "scope_policy_resolved": False,
    "caller_declarations_have_launch_authority": False,
    "learned_selector_used": False,
    "path_identity_used": False,
    "registry_global_open_gap_blocking_used": False,
    "scientific_authority": False,
    "release_authority": False,
    "genesis_authority": False,
    "writer_authority": False,
    "product_authority": False,
}


class ClaimApplicabilityRejected(ValueError):
    """The candidate changed scope, closure, phase, or authority semantics."""


def _copy(value):
    return json.loads(_canonical_bytes(value).decode("utf-8"))


def _reject_floats(value):
    if isinstance(value, float):
        raise ClaimApplicabilityRejected(
            "theory-boundary claim artifact contains a floating-point value")
    if isinstance(value, list):
        for item in value:
            _reject_floats(item)
    elif isinstance(value, dict):
        for item in value.values():
            _reject_floats(item)


def _canonical_bytes(value):
    _reject_floats(value)
    try:
        return json.dumps(
            value, sort_keys=True, separators=(",", ":"),
            ensure_ascii=True, allow_nan=False).encode("ascii")
    except (TypeError, ValueError) as exc:
        raise ClaimApplicabilityRejected(
            "theory-boundary claim artifact is not exact JSON") from exc


def _identifier(prefix, protocol, body):
    digest = hashlib.sha256(
        _canonical_bytes([protocol, body])).hexdigest()
    return prefix + digest


def _schema_validate(document):
    try:
        schema = json.load(open(_SCHEMA_PATH, encoding="utf-8"))
        jsonschema.Draft202012Validator(schema).validate(document)
    except (OSError, jsonschema.SchemaError, jsonschema.ValidationError) as exc:
        raise ClaimApplicabilityRejected(
            "theory-boundary claim applicability failed its schema") from exc


def _registry_state(registry_path):
    try:
        registry, raw = LEGACY.load_registry(registry_path)
    except (OSError, TypeError, ValueError) as exc:
        raise ClaimApplicabilityRejected(
            "theory-boundary registry did not replay") from exc
    digest = hashlib.sha256(raw).hexdigest()
    binding = {
        "schema": registry["schema"],
        "file_sha256": digest,
    }
    entries = {entry["id"]: entry for entry in registry["entries"]}
    adjacency = {entry_id: [] for entry_id in entries}
    dependency_edges = registry.get("claim_dependency_edges")
    if not isinstance(dependency_edges, list):
        raise ClaimApplicabilityRejected(
            "claim candidate registry has no dependency graph")
    edge_keys = []
    for edge in dependency_edges:
        if not isinstance(edge, dict) or set(edge) != {
                "parent_boundary_id", "dependency_boundary_id"}:
            raise ClaimApplicabilityRejected(
                "claim candidate registry dependency edge is malformed")
        parent = edge["parent_boundary_id"]
        dependency = edge["dependency_boundary_id"]
        if parent not in entries or dependency not in entries:
            raise ClaimApplicabilityRejected(
                "claim candidate registry dependency edge has an unknown endpoint")
        if parent == dependency:
            raise ClaimApplicabilityRejected(
                "claim candidate registry dependency edge is self-referential")
        if (
                entries[parent]["status"] == "retired" or
                entries[dependency]["status"] == "retired"):
            raise ClaimApplicabilityRejected(
                "claim candidate registry dependency edge uses a retired endpoint")
        edge_keys.append((parent, dependency))
        adjacency[parent].append(dependency)
    if edge_keys != sorted(edge_keys) or len(edge_keys) != len(set(edge_keys)):
        raise ClaimApplicabilityRejected(
            "claim candidate registry dependency edges are duplicate or noncanonical")
    for dependencies in adjacency.values():
        dependencies.sort()

    visiting = set()
    visited = set()

    def visit(entry_id):
        if entry_id in visiting:
            raise ClaimApplicabilityRejected(
                "claim candidate registry dependency graph contains a cycle")
        if entry_id in visited:
            return
        visiting.add(entry_id)
        for dependency in adjacency[entry_id]:
            visit(dependency)
        visiting.remove(entry_id)
        visited.add(entry_id)

    for entry_id in sorted(entries):
        visit(entry_id)
    return registry, binding, entries, adjacency


def registry_binding(registry_path=LEGACY.DEFAULT_REGISTRY):
    """Return the exact portable registry binding used by a manifest."""
    _registry, binding, _entries, _adjacency = _registry_state(registry_path)
    return _copy(binding)


def _validate_subject_manifest(value, expected_role):
    if not isinstance(value, dict) or set(value) != {
            "artifact_schema", "byte_count", "content_sha256"}:
        raise ClaimApplicabilityRejected(
            expected_role + " subject manifest binding is malformed")
    if (
            not isinstance(value["artifact_schema"], str) or
            _ARTIFACT_SCHEMA.fullmatch(value["artifact_schema"]) is None or
            isinstance(value["byte_count"], bool) or
            not isinstance(value["byte_count"], int) or
            value["byte_count"] < 1 or
            not isinstance(value["content_sha256"], str) or
            _SHA256.fullmatch(value["content_sha256"]) is None):
        raise ClaimApplicabilityRejected(
            expected_role + " subject manifest binding is invalid")
    return _copy(value)


def _validate_boundary_ids(values, label):
    if (
            not isinstance(values, list) or not values or
            any(not isinstance(value, str) or
                _BOUNDARY_ID.fullmatch(value) is None for value in values) or
            values != sorted(values) or len(values) != len(set(values))):
        raise ClaimApplicabilityRejected(
            label + " must be a sorted unique nonempty boundary-ID list")
    return list(values)


def _edge_key(edge):
    return edge["parent_boundary_id"], edge["dependency_boundary_id"]


def _expected_closure(root_ids, entries, adjacency, registry_digest):
    selected = set()
    edges = set()

    def visit(boundary_id):
        if boundary_id not in entries:
            raise ClaimApplicabilityRejected(
                "selected theory boundary is unknown")
        if entries[boundary_id]["status"] == "retired":
            raise ClaimApplicabilityRejected(
                "a retired theory boundary cannot enter a current claim")
        if boundary_id in selected:
            return
        selected.add(boundary_id)
        for dependency in adjacency[boundary_id]:
            edges.add((boundary_id, dependency))
            visit(dependency)

    for root_id in root_ids:
        visit(root_id)
    declared_edges = [
        {
            "parent_boundary_id": parent,
            "dependency_boundary_id": dependency,
            "registry_file_sha256": registry_digest,
        }
        for parent, dependency in sorted(edges)
    ]
    return sorted(selected), declared_edges


def declared_closure(root_boundary_ids, registry_path=LEGACY.DEFAULT_REGISTRY):
    """Project the registry-relative closure for caller-declared roots.

    This helper performs deterministic graph traversal only.  It neither
    derives nor validates a claim root and has no scope or launch authority;
    callers still persist both the declared IDs and all traversed edges.
    """
    roots = _validate_boundary_ids(root_boundary_ids, "claim roots")
    _registry, binding, entries, adjacency = _registry_state(registry_path)
    selected, edges = _expected_closure(
        roots, entries, adjacency, binding["file_sha256"])
    return {
        "selected_boundary_ids": selected,
        "declared_dependency_edges": edges,
    }


def _proposition_body(
        role, subject_manifest, registry, root_boundary_ids,
        selected_boundary_ids, declared_dependency_edges):
    if role == CLEAN_ROLE:
        profile = CLEAN_PROFILE
        phases = list(LEGACY.PHASES)
        declared_source_blind_role = True
    elif role == EXTERNAL_ROLE:
        profile = EXTERNAL_PROFILE
        phases = ["genesis_release"]
        declared_source_blind_role = False
    else:
        raise ClaimApplicabilityRejected("unknown boundary proposition role")
    return {
        "role": role,
        "proposition_profile": profile,
        "subject_manifest": _copy(subject_manifest),
        "registry": _copy(registry),
        "root_boundary_ids": list(root_boundary_ids),
        "selected_boundary_ids": list(selected_boundary_ids),
        "declared_dependency_edges": _copy(declared_dependency_edges),
        "intended_phase_review": phases,
        "declared_source_blind_role": declared_source_blind_role,
        "subject_bytes_replayed": False,
        "deterministic_scope_compiler_used": False,
        "blind_product_authority": False,
    }


def _build_proposition(
        role, subject_manifest, registry_binding_value, root_boundary_ids,
        selected_boundary_ids, declared_dependency_edges, entries, adjacency):
    subject = _validate_subject_manifest(subject_manifest, role)
    roots = _validate_boundary_ids(root_boundary_ids, role + " roots")
    selected = _validate_boundary_ids(
        selected_boundary_ids, role + " selected closure")
    if not set(roots) <= set(selected):
        raise ClaimApplicabilityRejected(
            role + " roots are missing from the selected closure")
    if not isinstance(declared_dependency_edges, list):
        raise ClaimApplicabilityRejected(
            role + " dependency edges are not a list")
    edges = _copy(declared_dependency_edges)
    for edge in edges:
        if not isinstance(edge, dict) or set(edge) != {
                "parent_boundary_id", "dependency_boundary_id",
                "registry_file_sha256"}:
            raise ClaimApplicabilityRejected(
                role + " dependency edge is malformed")
        if (
                edge["registry_file_sha256"] !=
                    registry_binding_value["file_sha256"] or
                edge["parent_boundary_id"] not in selected or
                edge["dependency_boundary_id"] not in selected):
            raise ClaimApplicabilityRejected(
                role + " dependency edge crosses registry or claim scope")
    keys = [_edge_key(edge) for edge in edges]
    if keys != sorted(keys) or len(keys) != len(set(keys)):
        raise ClaimApplicabilityRejected(
            role + " dependency edges are duplicate or noncanonical")
    expected_selected, expected_edges = _expected_closure(
        roots, entries, adjacency, registry_binding_value["file_sha256"])
    if selected != expected_selected or edges != expected_edges:
        raise ClaimApplicabilityRejected(
            role + " selected transitive dependency closure is incomplete")
    body = _proposition_body(
        role, subject, registry_binding_value, roots, selected, edges)
    return {
        "schema": PROPOSITION_SCHEMA,
        "proposition_id": _identifier(
            "theory-boundary-proposition-sha256-",
            _PROPOSITION_PROTOCOL, body),
        "body": body,
    }


def build_claim_manifest(
        *, clean_product_subject_manifest,
        clean_product_root_boundary_ids,
        clean_product_selected_boundary_ids,
        clean_product_declared_dependency_edges,
        external_validation_subject_manifest,
        external_validation_root_boundary_ids,
        external_validation_selected_boundary_ids,
        external_validation_declared_dependency_edges,
        registry_path=LEGACY.DEFAULT_REGISTRY):
    """Bind two caller declarations without granting claim-scope authority."""
    _registry, binding, entries, adjacency = _registry_state(registry_path)
    clean = _build_proposition(
        CLEAN_ROLE, clean_product_subject_manifest, binding,
        clean_product_root_boundary_ids, clean_product_selected_boundary_ids,
        clean_product_declared_dependency_edges, entries, adjacency)
    external = _build_proposition(
        EXTERNAL_ROLE, external_validation_subject_manifest, binding,
        external_validation_root_boundary_ids,
        external_validation_selected_boundary_ids,
        external_validation_declared_dependency_edges, entries, adjacency)
    body = {
        "registry": binding,
        "clean_product_manifest_proposition": clean,
        "external_validation_proposition": external,
        "claim_boundaries": _copy(_CLAIM_BOUNDARIES),
    }
    document = {
        "schema": MANIFEST_SCHEMA,
        "manifest_id": _identifier(
            "theory-boundary-claim-manifest-sha256-",
            _MANIFEST_PROTOCOL, body),
        "body": body,
    }
    return validate_claim_manifest(document, registry_path)


def _validate_proposition(
        document, expected_role, binding, entries, adjacency):
    if not isinstance(document, dict) or set(document) != {
            "schema", "proposition_id", "body"}:
        raise ClaimApplicabilityRejected(
            expected_role + " proposition shape changed")
    body = document["body"]
    required = {
        "role", "proposition_profile", "subject_manifest", "registry",
        "root_boundary_ids", "selected_boundary_ids",
        "declared_dependency_edges", "intended_phase_review",
        "declared_source_blind_role", "subject_bytes_replayed",
        "deterministic_scope_compiler_used", "blind_product_authority",
    }
    if not isinstance(body, dict) or set(body) != required:
        raise ClaimApplicabilityRejected(
            expected_role + " proposition body changed")
    rebuilt = _build_proposition(
        expected_role, body["subject_manifest"], binding,
        body["root_boundary_ids"], body["selected_boundary_ids"],
        body["declared_dependency_edges"], entries, adjacency)
    if document != rebuilt:
        raise ClaimApplicabilityRejected(
            expected_role + " proposition is stale or changed semantics")
    return document


def validate_claim_manifest(document, registry_path=LEGACY.DEFAULT_REGISTRY):
    value = _copy(document)
    if not isinstance(value, dict) or set(value) != {
            "schema", "manifest_id", "body"}:
        raise ClaimApplicabilityRejected("claim manifest shape changed")
    body = value["body"]
    if not isinstance(body, dict) or set(body) != {
            "registry", "clean_product_manifest_proposition",
            "external_validation_proposition", "claim_boundaries"}:
        raise ClaimApplicabilityRejected("claim manifest body changed")
    _registry, binding, entries, adjacency = _registry_state(registry_path)
    if (
            value["schema"] != MANIFEST_SCHEMA or
            body["registry"] != binding or
            body["claim_boundaries"] != _CLAIM_BOUNDARIES):
        raise ClaimApplicabilityRejected(
            "claim manifest registry or authority boundary changed")
    clean = _validate_proposition(
        body["clean_product_manifest_proposition"], CLEAN_ROLE,
        binding, entries, adjacency)
    external = _validate_proposition(
        body["external_validation_proposition"], EXTERNAL_ROLE,
        binding, entries, adjacency)
    if clean["body"]["registry"] != external["body"]["registry"]:
        raise ClaimApplicabilityRejected(
            "claim propositions bind different boundary registries")
    expected_id = _identifier(
        "theory-boundary-claim-manifest-sha256-",
        _MANIFEST_PROTOCOL, body)
    if value["manifest_id"] != expected_id:
        raise ClaimApplicabilityRejected("claim manifest identity is stale")
    return value


def _active_disposition(entry, phase):
    if entry["status"] == "open_gap":
        return "BLOCKS_PHASE_UNRESOLVED_GAP", True
    if entry["semantic_class"] == "diagnostic_scope":
        if phase == "blind_product_generation":
            return "EXCLUDED_FROM_BLIND_PRODUCT_AUTHORITY", False
        return "DIAGNOSTIC_SCOPE_BOUND_NO_PRODUCT_AUTHORITY", False
    return LEGACY._ACTIVE_DISPOSITIONS[entry["semantic_class"]], False


def _phase_body(phase, manifest, registry, binding, entries):
    proposition_by_role = {
        CLEAN_ROLE: manifest["body"]["clean_product_manifest_proposition"],
        EXTERNAL_ROLE: manifest["body"]["external_validation_proposition"],
    }
    applied_roles = [CLEAN_ROLE]
    deferred_roles = []
    if phase == "genesis_release":
        applied_roles.append(EXTERNAL_ROLE)
    else:
        deferred_roles.append(EXTERNAL_ROLE)

    selection = {}
    for role in applied_roles:
        body = proposition_by_role[role]["body"]
        roots = set(body["root_boundary_ids"])
        for boundary_id in body["selected_boundary_ids"]:
            selection.setdefault(boundary_id, []).append({
                "proposition_role": role,
                "selection_kind": (
                    "DIRECT_ROOT" if boundary_id in roots else
                    "TRANSITIVE_DEPENDENCY"),
            })

    rows = []
    for boundary_id in sorted(selection):
        entry = entries[boundary_id]
        disposition, blocks = _active_disposition(entry, phase)
        rows.append({
            "id": boundary_id,
            "semantic_class": entry["semantic_class"],
            "registry_status": entry["status"],
            "selection": sorted(
                selection[boundary_id],
                key=lambda row: row["proposition_role"]),
            "disposition": disposition,
            "blocks_phase": blocks,
            "gate_grants_product_authority": False,
        })
    blockers = sorted(row["id"] for row in rows if row["blocks_phase"])
    structural_selected_closure_clear = not blockers
    unselected_count = len(registry["entries"]) - len(rows)
    return {
        "authority": AUTHORITY,
        "phase": phase,
        "scope_policy_status": SCOPE_POLICY_STATUS,
        "scope_policy_resolved": False,
        "phase_launch_ready": False,
        "structural_selected_closure_clear":
            structural_selected_closure_clear,
        "next_human_decision": NEXT_HUMAN_DECISION,
        "claim_manifest": manifest,
        "registry": {
            **binding,
            "entry_count": len(registry["entries"]),
            "selected_entry_count": len(rows),
            "unselected_entry_count": unselected_count,
        },
        "applied_proposition_roles": applied_roles,
        "deferred_proposition_roles": deferred_roles,
        "selected_boundary_ids": [row["id"] for row in rows],
        "entries": rows,
        "blockers": blockers,
        "ready": False,
        "phase_boundaries": {
            "caller_declared_roots_have_launch_authority": False,
            "subject_bytes_replayed": False,
            "deterministic_scope_compiler_used": False,
            "every_phase_selected_open_gap_blocks": True,
            "external_validation_has_blind_product_authority": False,
            "diagnostic_scope_has_product_authority": False,
            "unselected_registry_entries_enter_claim": False,
            "unselected_registry_entries_have_claim_authority": False,
            "learned_selector_used": False,
            "path_identity_used": False,
            "scientific_authority": False,
            "release_authority": False,
            "genesis_authority": False,
            "writer_authority": False,
            "product_authority": False,
        },
    }


def build_phase_applicability(
        phase, claim_manifest, registry_path=LEGACY.DEFAULT_REGISTRY):
    if phase not in LEGACY.PHASES:
        raise ClaimApplicabilityRejected(
            "unsupported claim-scoped theory-boundary phase")
    manifest = validate_claim_manifest(claim_manifest, registry_path)
    registry, binding, entries, _adjacency = _registry_state(registry_path)
    body = _phase_body(phase, manifest, registry, binding, entries)
    document = {
        "schema": SCHEMA,
        "applicability_id": _identifier(
            "theory-boundary-claim-applicability-sha256-",
            _APPLICABILITY_PROTOCOL, body),
        "body": body,
    }
    _schema_validate(document)
    return document


def validate_phase_applicability(
        document, registry_path=LEGACY.DEFAULT_REGISTRY, *,
        require_ready=False):
    value = _copy(document)
    _schema_validate(value)
    if value["schema"] != SCHEMA:
        raise ClaimApplicabilityRejected(
            "unexpected claim applicability schema")
    body = value["body"]
    manifest = validate_claim_manifest(body["claim_manifest"], registry_path)
    expected = build_phase_applicability(
        body["phase"], manifest, registry_path)
    if value != expected:
        raise ClaimApplicabilityRejected(
            "claim applicability is stale, incomplete, or mutated")
    if require_ready:
        if not value["body"]["scope_policy_resolved"]:
            raise ClaimApplicabilityRejected(
                SCOPE_POLICY_STATUS +
                ": typed subject schemas and deterministic role-specific "
                "scope compilers are not frozen")
        if not value["body"]["phase_launch_ready"]:
            raise ClaimApplicabilityRejected(
                "claim-scoped theory-boundary phase is not launch-ready")
    return value
