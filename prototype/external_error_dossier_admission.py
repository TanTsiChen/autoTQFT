"""Candidate mechanical replay evidence for one external-error dossier.

The generic wrapper can prove exact byte/address closure for the dossier's
declared evidence set, execute one
content-bound route-specific replayer and validator in a fresh process, and
bind their typed result to every declared evidence occurrence.  Only the
route-specific validator can interpret source, proof, audit, or control bytes;
the generic wrapper deliberately claims no generic scientific completeness.

The resulting receipt remains item-level OPEN evidence.  Source-inventory
closure, execution by two independently released proof implementations,
transitive component/runtime closure, authenticated human identity, external-
error admission, record disposition, release, writer, and product authority
all remain explicitly false.  ``release_admissible()`` is never evidence.
"""

import base64
import hashlib
import importlib.util
import inspect
import os
import platform
import re
import subprocess
import sys

import jsonschema

import canonical_identity as CI
import external_error_dossier as DOSSIER


SCHEMA = "external-error-dossier-admission-receipt@v1-candidate"
ROUTE_RESULT_SCHEMA = (
    "external-error-dossier-registered-route-replay@v1-candidate")
REVIEW_EVENT_SCHEMA = "external-error-human-review-event@v1-candidate"
AUTHORITY = (
    "candidate_route_specific_mechanical_replay_evidence_only_open_item_no_"
    "record_disposition_no_external_error_no_admission_no_release_no_writer_"
    "no_product")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "external_error_dossier_admission_receipt_v1_candidate.schema.json")
_DOSSIER_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "external_error_dossier_v2.schema.json")
_REVIEW_EVENT_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "external_error_human_review_event_v1_candidate.schema.json")
_RECEIPT_PROTOCOL = (
    "autotqft-external-error-dossier-admission-receipt@v1")
_OCCURRENCE_PROTOCOL = (
    "autotqft-external-error-dossier-evidence-occurrence@v1")
_COMPONENT_PROTOCOL = (
    "autotqft-external-error-dossier-admission-component@v1")
_REGISTRY_ENTRY_PROTOCOL = (
    "autotqft-external-error-dossier-admission-registry-entry@v1")
_REGISTRY_PROTOCOL = (
    "autotqft-external-error-dossier-admission-registry@v1")
_REVIEW_EVENT_ID_PROTOCOL = (
    "autotqft-external-error-human-review-event-identity@v1")
_CHILD_FLAG = "--external-error-admission-replay-child"
_CHILD_REJECTED_EXIT = 20
_CHILD_OPERATIONAL_EXIT = 21
_SHA256 = re.compile(r"^[0-9a-f]{64}$")

_SHARED_DEPENDENCIES = (
    ("canonicalizer_source", os.path.join(_HERE, "canonical_identity.py")),
    ("dossier_validator", os.path.join(_HERE, "external_error_dossier.py")),
    ("dossier_schema", _DOSSIER_SCHEMA_PATH),
    ("admission_wrapper", os.path.abspath(__file__)),
    ("admission_schema", _SCHEMA_PATH),
    ("review_event_schema", _REVIEW_EVENT_SCHEMA_PATH),
    ("runtime_requirements", os.path.join(_REPO, "requirements.txt")),
)

_FALSE_AUTHORITIES = {
    "human_review_authentication_authority": False,
    "source_inventory_completeness_authority": False,
    "independent_two_path_execution_authority": False,
    "transitive_component_runtime_closure_authority": False,
    "terminal_item_support_authority": False,
    "record_assembly_authority": False,
    "source_correctness_authority": False,
    "external_error_authority": False,
    "release_authority": False,
    "admission_authority": False,
    "writer_authority": False,
    "product_authority": False,
}
_BLOCKING_REQUIREMENTS = [
    "AUTHENTICATED_HUMAN_REVIEW_IDENTITY",
    "RELEASED_EXTERNAL_ERROR_ADMISSION",
    "RELEASED_PRIMARY_AND_INDEPENDENT_PROOF_IMPLEMENTATION_EXECUTION",
    "RELEASED_ROUTE_SPECIFIC_VALIDATOR_AND_TRANSITIVE_RUNTIME_CLOSURE",
    "RELEASED_SOURCE_INVENTORY_AND_SEMANTIC_PROFILE",
    "RELEASED_FIVE_DISPOSITION_ASSEMBLER",
]
_RECORD_DISPOSITIONS = {
    "native_profile_reproduced",
    "scientific_error_disposition",
    "metadata_only",
    "source_integrity_disposition",
    "unresolved",
}


class ExternalErrorDossierAdmissionRejected(ValueError):
    """The candidate receipt or one of its exact replay bindings is invalid."""


class ExternalErrorDossierAdmissionOperationalUnavailable(RuntimeError):
    """The registered replay could not execute; no evidence verdict follows."""


class _ChildOperationalUnavailable(RuntimeError):
    """Private child marker mapped to a distinct process exit status."""


def _copy(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _digest(protocol, value):
    return hashlib.sha256(
        CI.canonical_bytes([protocol, value])).hexdigest()


def _identifier(prefix, protocol, value):
    return prefix + _digest(protocol, value)


def _load_schema(path, label):
    try:
        raw = open(path, "rb").read()
        value = CI.loads_exact_json(raw.decode("utf-8"))
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        raise ExternalErrorDossierAdmissionRejected(
            label + " is not available as exact JSON") from exc
    return value


def _schema_validate(value, schema, label):
    try:
        CI.canonical_bytes(value)
        jsonschema.Draft202012Validator(schema).validate(value)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise ExternalErrorDossierAdmissionRejected(
            label + " failed its structural contract") from exc


def _portable_repo_path(value, label):
    if (
            not isinstance(value, str) or not value or value.startswith("/") or
            "\\" in value or
            any(part in {"", ".", ".."} for part in value.split("/"))):
        raise ExternalErrorDossierAdmissionRejected(
            label + " is not a portable repo-relative path")
    return value


def _repo_file_reference(path):
    direct = os.path.abspath(path)
    resolved = os.path.realpath(direct)
    repo = os.path.realpath(_REPO)
    if (
            os.path.commonpath([repo, resolved]) != repo or
            direct != resolved or not os.path.isfile(resolved)):
        raise ExternalErrorDossierAdmissionRejected(
            "registered replayer component escapes or is absent from the repo")
    relative = os.path.relpath(resolved, repo).replace(os.sep, "/")
    _portable_repo_path(relative, "registered component path")
    raw = open(resolved, "rb").read()
    return {
        "repo_relative_path": relative,
        "byte_count": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def _resolve_repo_file(reference, label):
    if not isinstance(reference, dict) or set(reference) != {
            "repo_relative_path", "byte_count", "sha256"}:
        raise ExternalErrorDossierAdmissionRejected(
            label + " reference shape changed")
    relative = _portable_repo_path(
        reference["repo_relative_path"], label + " path")
    if (
            isinstance(reference["byte_count"], bool) or
            not isinstance(reference["byte_count"], int) or
            reference["byte_count"] < 1 or
            not isinstance(reference["sha256"], str) or
            _SHA256.fullmatch(reference["sha256"]) is None):
        raise ExternalErrorDossierAdmissionRejected(
            label + " reference metadata is invalid")
    direct = os.path.abspath(os.path.join(_REPO, relative))
    resolved = os.path.realpath(direct)
    if (
            os.path.commonpath([os.path.realpath(_REPO), resolved]) !=
                os.path.realpath(_REPO) or
            direct != resolved or not os.path.isfile(resolved)):
        raise ExternalErrorDossierAdmissionRejected(
            label + " is absent, symlinked, or escapes the repo")
    raw = open(resolved, "rb").read()
    if (
            len(raw) != reference["byte_count"] or
            hashlib.sha256(raw).hexdigest() != reference["sha256"]):
        raise ExternalErrorDossierAdmissionRejected(
            label + " content bytes changed")
    return raw


def _runtime_descriptor():
    return {
        "runtime_profile": "python-exact-json-runtime@v1-candidate",
        "python_implementation": platform.python_implementation(),
        "python_version": [
            sys.version_info.major, sys.version_info.minor,
            sys.version_info.micro,
        ],
        "cache_tag": sys.implementation.cache_tag,
    }


def _route_dependency_references(dependencies):
    if not isinstance(dependencies, (list, tuple)):
        raise ExternalErrorDossierAdmissionRejected(
            "registered declared route dependencies are not an exact array")
    rows = []
    roles = set()
    shared_roles = {role for role, _path in _SHARED_DEPENDENCIES}
    for dependency in dependencies:
        if (
                not isinstance(dependency, (list, tuple)) or
                len(dependency) != 2 or
                not isinstance(dependency[0], str) or
                not dependency[0] or
                not isinstance(dependency[1], str)):
            raise ExternalErrorDossierAdmissionRejected(
                "registered route dependency is invalid")
        role, path = dependency
        if role in roles or role in shared_roles:
            raise ExternalErrorDossierAdmissionRejected(
                "registered route dependency role is duplicated")
        roles.add(role)
        rows.append({"role": role, "content": _repo_file_reference(path)})
    rows.sort(key=lambda row: row["role"])
    return rows


def _top_level_callable(value, label):
    source_path = inspect.getsourcefile(value)
    entrypoint = getattr(value, "__name__", None)
    qualname = getattr(value, "__qualname__", None)
    if (
            not callable(value) or not isinstance(source_path, str) or
            not isinstance(entrypoint, str) or not entrypoint or
            not isinstance(qualname, str) or "<" in qualname or
            qualname != entrypoint):
        raise ExternalErrorDossierAdmissionRejected(
            "registered %s must be a top-level source-bound callable" % label)
    return source_path, entrypoint


def _component_reference(profile, replayer, validator, route_dependencies):
    source_path, replay_entrypoint = _top_level_callable(replayer, "replayer")
    validator_source_path, validator_entrypoint = _top_level_callable(
        validator, "route-specific validator")
    if os.path.realpath(source_path) != os.path.realpath(validator_source_path):
        raise ExternalErrorDossierAdmissionRejected(
            "registered replayer and validator must share one bound component")
    if replay_entrypoint == validator_entrypoint:
        raise ExternalErrorDossierAdmissionRejected(
            "registered replayer and validator entrypoints are not distinct")
    if os.path.realpath(source_path) in {
            os.path.realpath(__file__),
            os.path.realpath(DOSSIER.__file__)}:
        raise ExternalErrorDossierAdmissionRejected(
            "registered replayer reuses the admission wrapper or dossier validator")
    body = {
        "component_profile": profile,
        "replay_entrypoint": replay_entrypoint,
        "validator_entrypoint": validator_entrypoint,
        "content": _repo_file_reference(source_path),
        "shared_dependencies": [
            {"role": role, "content": _repo_file_reference(path)}
            for role, path in _SHARED_DEPENDENCIES
        ],
        "route_dependencies": _route_dependency_references(
            route_dependencies),
        "runtime": _runtime_descriptor(),
        "transitive_dependency_closure_released": False,
        "runtime_closure_released": False,
    }
    return {
        "component_id": _identifier(
            "external-error-admission-component-sha256-",
            _COMPONENT_PROTOCOL, body),
        **body,
    }


def _validate_component(
        reference, profile, replayer, validator, route_dependencies=None):
    if not isinstance(reference, dict) or set(reference) != {
            "component_id", "component_profile", "replay_entrypoint",
            "validator_entrypoint", "content", "shared_dependencies",
            "route_dependencies", "runtime",
            "transitive_dependency_closure_released",
            "runtime_closure_released"}:
        raise ExternalErrorDossierAdmissionRejected(
            "registered replayer component shape changed")
    if route_dependencies is None:
        declared = reference["route_dependencies"]
        if (
                not isinstance(declared, list) or
                declared != sorted(declared, key=lambda row: row.get("role", "")) or
                any(not isinstance(row, dict) or set(row) != {"role", "content"}
                    for row in declared)):
            raise ExternalErrorDossierAdmissionRejected(
                "registered declared route dependencies are malformed")
        route_dependencies = [
            (
                row["role"],
                os.path.abspath(os.path.join(
                    _REPO, row["content"]["repo_relative_path"])),
            )
            for row in declared
        ]
    expected = _component_reference(
        profile, replayer, validator, route_dependencies)
    if reference != expected:
        raise ExternalErrorDossierAdmissionRejected(
            "registered replayer component or runtime binding changed")
    _resolve_repo_file(reference["content"], "registered replayer component")
    for dependency in reference["shared_dependencies"]:
        _resolve_repo_file(
            dependency["content"],
            "registered dependency " + dependency["role"])
    for dependency in reference["route_dependencies"]:
        _resolve_repo_file(
            dependency["content"],
            "registered route dependency " + dependency["role"])
    return reference


class AdmissionReplayRegistry:
    """Process-local callable registry with a content-derived exact manifest."""

    __slots__ = ("_entries", "_registry_id")

    def __init__(self, entries):
        if not isinstance(entries, (list, tuple)) or not entries:
            raise ExternalErrorDossierAdmissionRejected(
                "admission replay registry is not a nonempty exact array")
        by_profile = {}
        descriptors = []
        for row in entries:
            if (
                    not isinstance(row, (list, tuple)) or len(row) != 4 or
                    not isinstance(row[0], str) or not row[0] or
                    not callable(row[1]) or not callable(row[2])):
                raise ExternalErrorDossierAdmissionRejected(
                    "admission replay registry entry is invalid")
            profile, replayer, validator, route_dependencies = row
            if profile in by_profile:
                raise ExternalErrorDossierAdmissionRejected(
                    "admission replay profile is duplicated")
            component = _component_reference(
                profile, replayer, validator, route_dependencies)
            entry_body = {
                "route_profile": profile,
                "component": component,
            }
            descriptor = {
                "registry_entry_id": _identifier(
                    "external-error-admission-registry-entry-sha256-",
                    _REGISTRY_ENTRY_PROTOCOL, entry_body),
                **entry_body,
            }
            by_profile[profile] = (
                replayer, validator, tuple(route_dependencies), descriptor)
            descriptors.append(descriptor)
        descriptors.sort(key=lambda row: row["route_profile"])
        self._entries = by_profile
        self._registry_id = _identifier(
            "external-error-admission-registry-sha256-",
            _REGISTRY_PROTOCOL, descriptors)

    @property
    def registry_id(self):
        return self._registry_id

    def resolve(self, profile):
        try:
            replayer, validator, route_dependencies, descriptor = self._entries[
                profile]
        except KeyError as exc:
            raise ExternalErrorDossierAdmissionRejected(
                "external-error admission route is not registered") from exc
        _validate_component(
            descriptor["component"], profile, replayer, validator,
            route_dependencies)
        return replayer, validator, _copy(descriptor)


def _load_dossier(raw):
    if not isinstance(raw, bytes):
        raise ExternalErrorDossierAdmissionRejected(
            "external-error dossier is not frozen bytes")
    try:
        value = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ExternalErrorDossierAdmissionRejected(
            "external-error dossier is not exact JSON") from exc
    if CI.canonical_bytes(value) != raw:
        raise ExternalErrorDossierAdmissionRejected(
            "external-error dossier is not canonical")
    _reject_dossier_semantic_tunnels(value)
    _schema_validate(
        value, _load_schema(_DOSSIER_SCHEMA_PATH, "dossier schema"),
        "external-error dossier")
    try:
        DOSSIER.validate(value)
    except (KeyError, TypeError, ValueError) as exc:
        raise ExternalErrorDossierAdmissionRejected(
            "external-error dossier contract failed") from exc
    review = value["review"]
    claim = value["claim"]
    audits = claim.get("our_side_audits")
    primary = claim.get("exact_contradiction")
    independent = claim.get("independent_replay")
    if (
            claim["grade"] not in DOSSIER.STRONG_GRADES or
            not isinstance(review, dict) or
            set(review) != {"status", "reviewer_kind", "event_id"} or
            review["status"] != "CONFIRMED" or
            review["reviewer_kind"] != "HUMAN_EXPERT" or
            not isinstance(review["event_id"], str) or
            not review["event_id"]):
        raise ExternalErrorDossierAdmissionRejected(
            "dossier lacks exact confirmed human review for a strong claim")
    if (
            not isinstance(audits, dict) or
            any(not isinstance(row, dict) or row.get("status") not in {
                    "PASSED", "NOT_APPLICABLE"}
                for row in audits.values()) or
            not any(row.get("status") == "PASSED" for row in audits.values())):
        raise ExternalErrorDossierAdmissionRejected(
            "external-error admission requires typed own-side audits and at "
            "least one exact PASSED station")
    if (
            not isinstance(primary, dict) or
            not isinstance(independent, dict) or
            primary.get("implementation_id") ==
                independent.get("implementation_id") or
            primary.get("certificate") == independent.get("certificate") or
            primary.get("certificate", {}).get("path") ==
                independent.get("certificate", {}).get("path") or
            primary.get("certificate", {}).get("sha256") ==
                independent.get("certificate", {}).get("sha256")):
        raise ExternalErrorDossierAdmissionRejected(
            "primary and independent proof evidence are not distinct")
    return value


def _reject_dossier_semantic_tunnels(value):
    """Keep record disposition and release/admission semantics out of input.

    A dossier is evidence input, not an extensible result envelope.  Its
    theorem prose remains free text, but machine-shaped keys and values may
    not smuggle authority, admission, release, or one of the five record
    dispositions around the typed OPEN receipt.
    """
    forbidden_key_tokens = {
        "admission", "admitted", "authority", "authorization", "authorized",
        "disposition", "release", "released",
    }
    forbidden_machine_values = {
        "admitted", "authorized", "released",
        *{row.lower() for row in _RECORD_DISPOSITIONS},
    }

    def machine_parts(text):
        return {
            part for part in re.split(r"[^a-z0-9]+", text.lower()) if part}

    def visit(node):
        if isinstance(node, dict):
            for key, child in node.items():
                if not isinstance(key, str):
                    raise ExternalErrorDossierAdmissionRejected(
                        "external-error dossier contains a non-string key")
                if machine_parts(key) & forbidden_key_tokens:
                    raise ExternalErrorDossierAdmissionRejected(
                        "external-error dossier contains a forbidden semantic key")
                visit(child)
        elif isinstance(node, list):
            for child in node:
                visit(child)
        elif isinstance(node, str):
            lowered = node.lower()
            if (
                    lowered in forbidden_machine_values or
                    any(disposition in lowered
                        for disposition in _RECORD_DISPOSITIONS) or
                    (
                        not any(character.isspace() for character in node) and
                        machine_parts(node) & {
                            "admitted", "authority", "authorized", "released",
                        }
                    )):
                raise ExternalErrorDossierAdmissionRejected(
                    "external-error dossier contains a forbidden semantic value")

    visit(value)


def expected_review_event_id(dossier):
    """Derive the candidate event ID from every dossier byte except that ID."""
    value = _copy(dossier)
    if (
            not isinstance(value, dict) or
            not isinstance(value.get("review"), dict)):
        raise ExternalErrorDossierAdmissionRejected(
            "review-event identity has no dossier review subject")
    value["review"].pop("event_id", None)
    return _identifier(
        "external-error-human-review-event-sha256-",
        _REVIEW_EVENT_ID_PROTOCOL, value)


def build_review_event_artifact(dossier_raw):
    """Build canonical candidate event bytes; this authenticates no person."""
    dossier = _load_dossier(dossier_raw)
    expected_id = expected_review_event_id(dossier)
    if dossier["review"]["event_id"] != expected_id:
        raise ExternalErrorDossierAdmissionRejected(
            "dossier human-review event ID is not bound to this dossier")
    return CI.canonical_bytes({
        "schema": REVIEW_EVENT_SCHEMA,
        "event_id": expected_id,
        "dossier_id": dossier["dossier_id"],
        "dossier_sha256": hashlib.sha256(dossier_raw).hexdigest(),
        "source_scope": _copy(dossier["claim"]["scope"]),
        "decision": "CONFIRMED",
        "reviewer_kind": "HUMAN_EXPERT",
        "human_authentication_authority": False,
    })


def _load_review_event(review_event_raw, dossier, dossier_raw):
    if not isinstance(review_event_raw, bytes):
        raise ExternalErrorDossierAdmissionRejected(
            "human-review event artifact is not frozen bytes")
    try:
        event = CI.loads_exact_json(review_event_raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ExternalErrorDossierAdmissionRejected(
            "human-review event artifact is not exact JSON") from exc
    if CI.canonical_bytes(event) != review_event_raw:
        raise ExternalErrorDossierAdmissionRejected(
            "human-review event artifact is not canonical")
    _schema_validate(
        event,
        _load_schema(_REVIEW_EVENT_SCHEMA_PATH, "human-review event schema"),
        "human-review event artifact")
    expected_id = expected_review_event_id(dossier)
    expected = {
        "schema": REVIEW_EVENT_SCHEMA,
        "event_id": expected_id,
        "dossier_id": dossier["dossier_id"],
        "dossier_sha256": hashlib.sha256(dossier_raw).hexdigest(),
        "source_scope": _copy(dossier["claim"]["scope"]),
        "decision": "CONFIRMED",
        "reviewer_kind": "HUMAN_EXPERT",
        "human_authentication_authority": False,
    }
    if (
            dossier["review"]["event_id"] != expected_id or
            event != expected):
        raise ExternalErrorDossierAdmissionRejected(
            "human-review event is not exactly bound to this dossier and scope")
    return event


def _exact_dossier_artifact(reference, label):
    if not isinstance(reference, dict) or set(reference) != {"path", "sha256"}:
        raise ExternalErrorDossierAdmissionRejected(
            label + " artifact reference shape changed")
    path = _portable_repo_path(reference["path"], label + " artifact path")
    digest = reference["sha256"]
    if not isinstance(digest, str) or _SHA256.fullmatch(digest) is None:
        raise ExternalErrorDossierAdmissionRejected(
            label + " artifact digest is invalid")
    return path, digest


def _evidence_specs(dossier):
    claim = dossier["claim"]
    rows = [
        ("source_assertion/raw_source_artifact",
         claim["source_assertion"]["raw_source_artifact"]),
        ("proof/primary_certificate",
         claim["exact_contradiction"]["certificate"]),
        ("proof/independent_certificate",
         claim["independent_replay"]["certificate"]),
    ]
    for name in sorted(claim["our_side_audits"]):
        audit = claim["our_side_audits"][name]
        if audit["status"] == "PASSED":
            rows.append(("audit/%s" % name, audit["artifact"]))
    rows.extend(
        ("control/%08d" % index, control["artifact"])
        for index, control in enumerate(claim["controls"])
    )
    return rows


def _evidence_occurrences(dossier, artifact_bytes_by_path):
    if (
            not isinstance(artifact_bytes_by_path, dict) or
            any(not isinstance(path, str) or not isinstance(raw, bytes)
                for path, raw in artifact_bytes_by_path.items())):
        raise ExternalErrorDossierAdmissionRejected(
            "dossier evidence closure is not an exact path-to-bytes map")
    rows = []
    expected_paths = set()
    seen_occurrences = set()
    for role, reference in _evidence_specs(dossier):
        path, expected_sha256 = _exact_dossier_artifact(reference, role)
        expected_paths.add(path)
        try:
            raw = artifact_bytes_by_path[path]
        except KeyError as exc:
            raise ExternalErrorDossierAdmissionRejected(
                role + " exact bytes are absent") from exc
        if hashlib.sha256(raw).hexdigest() != expected_sha256:
            raise ExternalErrorDossierAdmissionRejected(
                role + " exact bytes differ from the dossier")
        body = {
            "role": role,
            "path": path,
            "byte_count": len(raw),
            "sha256": expected_sha256,
        }
        row = {
            "occurrence_id": _identifier(
                "external-error-evidence-occurrence-sha256-",
                _OCCURRENCE_PROTOCOL, body),
            **body,
        }
        if row["occurrence_id"] in seen_occurrences:
            raise ExternalErrorDossierAdmissionRejected(
                "dossier evidence occurrence is duplicated")
        seen_occurrences.add(row["occurrence_id"])
        rows.append(row)
    if set(artifact_bytes_by_path) != expected_paths:
        raise ExternalErrorDossierAdmissionRejected(
            "dossier evidence closure omits or adds an exact artifact path")
    rows.sort(key=lambda row: row["role"])
    return rows


def expected_typed_route_result(dossier, evidence_rows):
    """Return the only route-result shape admitted by the generic wrapper."""
    dossier_raw = CI.canonical_bytes(dossier)
    expected_by_role = {row["role"]: row for row in evidence_rows}
    primary = expected_by_role["proof/primary_certificate"]
    independent = expected_by_role["proof/independent_certificate"]
    source = expected_by_role["source_assertion/raw_source_artifact"]
    return {
        "schema": ROUTE_RESULT_SCHEMA,
        "dossier_sha256": hashlib.sha256(dossier_raw).hexdigest(),
        "source_scope": _copy(dossier["claim"]["scope"]),
        "evidence_replays": [
            {
                "occurrence_id": row["occurrence_id"],
                "role": row["role"],
                "sha256": row["sha256"],
                "route_specific_mechanical_check_passed": True,
            }
            for row in evidence_rows
        ],
        "proof_replay": {
            "primary": {
                "implementation_id": dossier["claim"][
                    "exact_contradiction"]["implementation_id"],
                "certificate_occurrence_id": primary["occurrence_id"],
                "certificate_sha256": primary["sha256"],
                "route_specific_mechanical_check_passed": True,
            },
            "independent": {
                "implementation_id": dossier["claim"][
                    "independent_replay"]["implementation_id"],
                "certificate_occurrence_id": independent["occurrence_id"],
                "certificate_sha256": independent["sha256"],
                "route_specific_mechanical_check_passed": True,
            },
            "distinct_implementation_ids": True,
            "distinct_certificate_occurrences": True,
            "independent_two_path_execution_authority": False,
        },
        "source_replay": {
            "raw_source_occurrence_id": source["occurrence_id"],
            "raw_source_sha256": source["sha256"],
            "route_specific_mechanical_check_passed": True,
            "source_inventory_completeness_authority": False,
        },
        "route_specific_validator_executed": True,
        "outcome": "ROUTE_SPECIFIC_MECHANICAL_EVIDENCE_REPLAYED",
        "authority_grants": _copy(_FALSE_AUTHORITIES),
    }


def _validate_route_result(result, dossier, dossier_raw, evidence_rows):
    if CI.canonical_bytes(dossier) != dossier_raw:
        raise ExternalErrorDossierAdmissionRejected(
            "registered replay dossier bytes changed")
    expected = expected_typed_route_result(dossier, evidence_rows)
    if result != expected:
        raise ExternalErrorDossierAdmissionRejected(
            "registered replay differs from the exact typed mechanical result")
    return _copy(result)


def _fresh_replay(
        dossier, dossier_raw, artifact_bytes_by_path, evidence_rows,
        registry, route_profile):
    if not isinstance(registry, AdmissionReplayRegistry):
        raise ExternalErrorDossierAdmissionRejected(
            "external-error admission requires a typed replay registry")
    _replayer, _validator, entry = registry.resolve(route_profile)
    request = {
        "schema": "external-error-dossier-admission-child-request@v1",
        "dossier": _copy(dossier),
        "artifacts": [
            {
                "path": path,
                "base64": base64.b64encode(raw).decode("ascii"),
            }
            for path, raw in sorted(artifact_bytes_by_path.items())
        ],
        "parent_process_id": os.getpid(),
        "registry_entry": _copy(entry),
    }
    try:
        completed = subprocess.run(
            [sys.executable, os.path.abspath(__file__), _CHILD_FLAG],
            input=CI.canonical_bytes(request), stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, check=False)
    except OSError as exc:
        raise ExternalErrorDossierAdmissionOperationalUnavailable(
            "registered external-error fresh process was unavailable") from exc
    if completed.returncode == _CHILD_REJECTED_EXIT:
        raise ExternalErrorDossierAdmissionRejected(
            "registered external-error fresh-process route rejected its input")
    if completed.returncode != 0:
        raise ExternalErrorDossierAdmissionOperationalUnavailable(
            "registered external-error fresh-process replay was unavailable "
            "or failed internally (child exit %d)" % completed.returncode)
    try:
        result = CI.loads_exact_json(completed.stdout.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ExternalErrorDossierAdmissionOperationalUnavailable(
            "registered external-error fresh-process output is not exact JSON") \
            from exc
    if CI.canonical_bytes(result) != completed.stdout:
        raise ExternalErrorDossierAdmissionOperationalUnavailable(
            "registered external-error fresh-process output is not canonical")
    return (
        _validate_route_result(
            result, dossier, dossier_raw, evidence_rows),
        entry,
    )


def _body(
        dossier_raw, artifact_bytes_by_path, review_event_raw, registry,
        route_profile):
    dossier = _load_dossier(dossier_raw)
    review_event = _load_review_event(
        review_event_raw, dossier, dossier_raw)
    evidence_rows = _evidence_occurrences(dossier, artifact_bytes_by_path)
    replay_result, entry = _fresh_replay(
        dossier, dossier_raw, artifact_bytes_by_path, evidence_rows,
        registry, route_profile)
    component = entry["component"]
    return {
        "authority": AUTHORITY,
        "item_evidence_state": "OPEN",
        "dossier": {
            "schema": dossier["schema"],
            "dossier_id": dossier["dossier_id"],
            "byte_count": len(dossier_raw),
            "sha256": hashlib.sha256(dossier_raw).hexdigest(),
        },
        "source_scope": _copy(dossier["claim"]["scope"]),
        "human_review_event": {
            "event": review_event,
            "byte_count": len(review_event_raw),
            "sha256": hashlib.sha256(review_event_raw).hexdigest(),
        },
        "evidence_occurrences": evidence_rows,
        "replay_route": {
            "registry_id": registry.registry_id,
            "registry_entry": entry,
            "runtime_descriptor_sha256": _digest(
                "autotqft-external-error-admission-runtime@v1",
                component["runtime"]),
        },
        "replay_result": replay_result,
        "replay_execution": {
            "process_model": "FRESH_CHILD_PROCESS",
            "timeout_applied": False,
            "memory_cap_applied": False,
        },
        "fresh_replay_performed": True,
        "release_admissible_boolean_used_as_evidence": False,
        "blocking_requirements": list(_BLOCKING_REQUIREMENTS),
        "claim_boundaries": _copy(_FALSE_AUTHORITIES),
    }


def build_admission_receipt(
        dossier_raw, artifact_bytes_by_path, review_event_raw, *, registry,
        route_profile):
    """Freshly execute one typed route into OPEN no-authority evidence."""
    body = _body(
        dossier_raw, artifact_bytes_by_path, review_event_raw, registry,
        route_profile)
    document = {
        "schema": SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "admission_receipt_id": _identifier(
            "external-error-dossier-admission-receipt-sha256-",
            _RECEIPT_PROTOCOL, body),
        "body": body,
    }
    return validate_admission_receipt(
        document, dossier_raw, artifact_bytes_by_path, review_event_raw,
        registry=registry)


def validate_admission_receipt(
        document, dossier_raw, artifact_bytes_by_path, review_event_raw, *,
        registry):
    """Validate all bindings and execute the registered replay again freshly."""
    value = _copy(document)
    _schema_validate(
        value, _load_schema(_SCHEMA_PATH, "admission receipt schema"),
        "external-error dossier admission receipt")
    route_profile = value["body"]["replay_route"]["registry_entry"][
        "route_profile"]
    expected_body = _body(
        dossier_raw, artifact_bytes_by_path, review_event_raw, registry,
        route_profile)
    if value["body"] != expected_body:
        raise ExternalErrorDossierAdmissionRejected(
            "stored admission receipt differs from fresh exact replay")
    expected_id = _identifier(
        "external-error-dossier-admission-receipt-sha256-",
        _RECEIPT_PROTOCOL, expected_body)
    if value["admission_receipt_id"] != expected_id:
        raise ExternalErrorDossierAdmissionRejected(
            "external-error dossier admission receipt identity is stale")
    return value


def loads_exact_admission_receipt(
        raw, dossier_raw, artifact_bytes_by_path, review_event_raw, *, registry):
    if not isinstance(raw, bytes):
        raise ExternalErrorDossierAdmissionRejected(
            "persisted admission receipt is not frozen bytes")
    try:
        value = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ExternalErrorDossierAdmissionRejected(
            "persisted admission receipt is not exact JSON") from exc
    if CI.canonical_bytes(value) != raw:
        raise ExternalErrorDossierAdmissionRejected(
            "persisted admission receipt is not canonical")
    return validate_admission_receipt(
        value, dossier_raw, artifact_bytes_by_path, review_event_raw,
        registry=registry)


def _child_main():
    try:
        raw = sys.stdin.buffer.read()
        request = CI.loads_exact_json(raw.decode("utf-8"))
        if CI.canonical_bytes(request) != raw:
            raise ExternalErrorDossierAdmissionRejected(
                "child request is not canonical")
        if (
                not isinstance(request, dict) or set(request) != {
                    "schema", "dossier", "artifacts", "parent_process_id",
                    "registry_entry"} or
                request["schema"] !=
                    "external-error-dossier-admission-child-request@v1"):
            raise ExternalErrorDossierAdmissionRejected(
                "child request shape changed")
        if (
                isinstance(request["parent_process_id"], bool) or
                not isinstance(request["parent_process_id"], int) or
                request["parent_process_id"] < 1 or
                request["parent_process_id"] == os.getpid()):
            raise ExternalErrorDossierAdmissionRejected(
                "registered replay did not enter a fresh process")
        entry = request["registry_entry"]
        if not isinstance(entry, dict) or set(entry) != {
                "registry_entry_id", "route_profile", "component"}:
            raise ExternalErrorDossierAdmissionRejected(
                "child registry entry shape changed")
        artifacts = {}
        rows = request["artifacts"]
        if not isinstance(rows, list):
            raise ExternalErrorDossierAdmissionRejected(
                "child artifact closure is not an array")
        for row in rows:
            if (
                    not isinstance(row, dict) or
                    set(row) != {"path", "base64"} or
                    not isinstance(row["path"], str) or
                    row["path"] in artifacts or
                    not isinstance(row["base64"], str)):
                raise ExternalErrorDossierAdmissionRejected(
                    "child artifact closure is malformed or duplicated")
            try:
                decoded = base64.b64decode(
                    row["base64"].encode("ascii"), validate=True)
            except (UnicodeEncodeError, ValueError) as exc:
                raise ExternalErrorDossierAdmissionRejected(
                    "child artifact bytes are not canonical base64") from exc
            if base64.b64encode(decoded).decode("ascii") != row["base64"]:
                raise ExternalErrorDossierAdmissionRejected(
                    "child artifact base64 is not canonical")
            artifacts[row["path"]] = decoded

        component = entry["component"]
        relative = component["content"]["repo_relative_path"]
        _resolve_repo_file(component["content"], "child replayer component")
        path = os.path.abspath(os.path.join(_REPO, relative))
        module_name = "_autotqft_external_error_admission_replayer_" + (
            component["component_id"].rsplit("-", 1)[-1])
        spec = importlib.util.spec_from_file_location(module_name, path)
        if spec is None or spec.loader is None:
            raise _ChildOperationalUnavailable(
                "registered child replayer cannot be imported")
        module = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(module)
        except Exception as exc:
            raise _ChildOperationalUnavailable(
                "registered child replayer module failed to import") from exc
        replayer = getattr(module, component["replay_entrypoint"], None)
        validator = getattr(module, component["validator_entrypoint"], None)
        _validate_component(
            component, entry["route_profile"], replayer, validator)
        dossier_raw = CI.canonical_bytes(request["dossier"])
        dossier = _load_dossier(dossier_raw)
        evidence_rows = _evidence_occurrences(dossier, artifacts)
        try:
            result = replayer(
                _copy(dossier),
                {key: bytes(value) for key, value in artifacts.items()},
                _copy(evidence_rows),
                _copy(entry))
        except (OSError, ImportError) as exc:
            raise _ChildOperationalUnavailable(
                "registered route-specific replayer was unavailable") from exc
        except (ExternalErrorDossierAdmissionRejected, ValueError):
            raise
        except Exception as exc:
            raise _ChildOperationalUnavailable(
                "registered route-specific replayer failed internally") from exc
        try:
            validation_passed = validator(
                _copy(dossier),
                {key: bytes(value) for key, value in artifacts.items()},
                _copy(evidence_rows), _copy(result), _copy(entry))
        except (OSError, ImportError) as exc:
            raise _ChildOperationalUnavailable(
                "registered route-specific validator was unavailable") from exc
        except (ExternalErrorDossierAdmissionRejected, ValueError):
            raise
        except Exception as exc:
            raise _ChildOperationalUnavailable(
                "registered route-specific validator failed internally") from exc
        if validation_passed is not True:
            raise ExternalErrorDossierAdmissionRejected(
                "registered route-specific validator did not pass")
        _validate_route_result(result, dossier, dossier_raw, evidence_rows)
        sys.stdout.buffer.write(CI.canonical_bytes(result))
        return 0
    except _ChildOperationalUnavailable:
        return _CHILD_OPERATIONAL_EXIT
    except (ExternalErrorDossierAdmissionRejected, ValueError):
        return _CHILD_REJECTED_EXIT
    except (OSError, ImportError):
        return _CHILD_OPERATIONAL_EXIT
    except Exception:
        return _CHILD_OPERATIONAL_EXIT


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == _CHILD_FLAG:
        raise SystemExit(_child_main())
    raise SystemExit(2)
