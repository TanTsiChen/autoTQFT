"""Conservative repository-byte envelope for the ADR-0043 scalar/A1 unit.

This candidate takes the mechanical union of every file in the registered
dependency projection and every existing repository path referenced by the
119-module registered compiler universe.  It binds all such bytes instead of
using incomplete positive reachability to delete or declare paths dormant.

The envelope is deliberately broader than a selected execution trace.  Byte
co-presence is not an execution allowlist and grants no authority.  Dynamic
paths, external Python/runtime packages, Julia packages, native binaries,
artifact occurrences, and independent inventory reconstruction remain open.
"""

import hashlib
import json
import os

import jsonschema

import canonical_identity as CI
import scalar_a1_release_callback_reachability_audit as CALLBACK
import scalar_a1_release_dependency_gap_audit as GAP
import scalar_a1_release_python_import_context_audit as IMPORT_CONTEXT


SCHEMA = "scalar-a1-release-repository-byte-envelope@v1-candidate"
ENVELOPE_VERSION = (
    "autotqft-scalar-a1-release-repository-byte-envelope@candidate-1")
ENVELOPE_PREFIX = "scalar-a1-release-repository-byte-envelope-sha256-"
AUTHORITY = (
    "conservative_repository_byte_envelope_no_execution_or_release_authority")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_ENVELOPE = os.path.join(
    _HERE, "scalar_a1_release_repository_byte_envelope_v1_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scalar_a1_release_repository_byte_envelope_v1_candidate.schema.json")

_FALSE_AUTHORITY_FIELDS = GAP._FALSE_AUTHORITY_FIELDS


class ScalarA1ReleaseRepositoryByteEnvelopeRejected(ValueError):
    """The repository-byte envelope failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _canonical_bytes(value):
    return json.dumps(
        value, ensure_ascii=True, sort_keys=True,
        separators=(",", ":")).encode("utf-8")


def _repo_file(repo, relative):
    try:
        return GAP._repo_file(repo, relative)
    except (TypeError, ValueError) as exc:
        raise ScalarA1ReleaseRepositoryByteEnvelopeRejected(
            "repository-byte envelope names an invalid file") from exc


def _row_index(rows):
    result = {}
    for row in rows:
        path = row["logical_path"]
        if path in result:
            raise ScalarA1ReleaseRepositoryByteEnvelopeRejected(
                "repository-byte input repeats a logical path")
        result[path] = row
    return result


def expected_document(*, repo=REPO):
    gap = GAP.expected_document(repo=repo)
    context = IMPORT_CONTEXT.expected_document(repo=repo)
    callback = CALLBACK.expected_document(repo=repo)

    registered = _row_index(gap["body"][
        "registered_dependency_projection"]["files"])
    referenced = _row_index(gap["body"][
        "mechanical_source_path_projection"]["existing_file_references"])
    paths = sorted(set(registered) | set(referenced))

    selected_fixed = set(context["body"][
        "combined_positive_fixed_file_reads"]["paths"])
    callback_path_data = callback["body"][
        "reachable_fixed_path_name_vocabulary"]
    callback_vocabulary = set(callback_path_data["paths"])
    callback_names_without_read = set(callback_path_data[
        "paths_without_fixed_file_read_evidence"])
    old_path_name_omissions = set(callback_path_data[
        "previously_unclassified_paths_without_fixed_file_read_evidence"])
    context_reads = context["body"]["combined_positive_fixed_file_reads"]
    script_fixed = set(context_reads[
        "separate_script_entrypoint_fixed_read_paths"])
    outside_selected = set(context_reads[
        "residual_after_fixed_reads_and_reached_path_vocabulary"])
    script_only = set(context_reads[
        "residual_read_only_by_separate_script_entrypoint_graph"])
    neither_selected_nor_script = set(context_reads[
        "residual_without_selected_or_script_fixed_read"])
    evidence_paths = (
        selected_fixed | callback_vocabulary | callback_names_without_read |
        old_path_name_omissions | script_fixed |
        outside_selected | script_only | neither_selected_nor_script)
    if not evidence_paths.issubset(paths):
        raise ScalarA1ReleaseRepositoryByteEnvelopeRejected(
            "execution evidence escaped the repository-byte envelope")

    files = []
    for path in paths:
        registered_row = registered.get(path)
        referenced_row = referenced.get(path)
        source_row = registered_row or referenced_row
        raw = open(_repo_file(repo, path), "rb").read()
        if (
                _sha256(raw) != source_row["sha256"] or
                len(raw) != source_row["byte_count"] or
                registered_row is not None and (
                    registered_row["sha256"] != source_row["sha256"] or
                    registered_row["byte_count"] != source_row["byte_count"]
                ) or
                referenced_row is not None and (
                    referenced_row["sha256"] != source_row["sha256"] or
                    referenced_row["byte_count"] != source_row["byte_count"]
                )):
            raise ScalarA1ReleaseRepositoryByteEnvelopeRejected(
                "repository-byte projections disagree on exact bytes")
        evidence = []
        if path in selected_fixed:
            evidence.append("selected_callback_or_import_fixed_read")
        if path in callback_vocabulary:
            evidence.append(
                "selected_callback_fixed_path_name_vocabulary")
        if path in callback_names_without_read:
            evidence.append(
                "selected_callback_path_name_without_fixed_read_evidence")
        if path in old_path_name_omissions:
            evidence.append(
                "old_projection_omission_path_name_target_bytes_unestablished")
        if path in script_fixed:
            evidence.append(
                "separate_script_entrypoint_fixed_read_not_selected_import")
        if path in outside_selected:
            evidence.append("outside_selected_fixed_read_and_path_vocabulary")
        if path in script_only:
            evidence.append("separate_script_only_residual_read")
        if path in neither_selected_nor_script:
            evidence.append("neither_selected_nor_script_fixed_read_proved")
        if not evidence:
            evidence.append(
                "registered_or_path_reference_only_execution_role_unclassified")
        files.append({
            "logical_path": path,
            "sha256": source_row["sha256"],
            "byte_count": source_row["byte_count"],
            "registered_dependency_projection": registered_row is not None,
            "mechanical_source_path_reference": referenced_row is not None,
            "registered_reasons": (
                [] if registered_row is None else
                registered_row["reasons"]),
            "source_reference_reasons": (
                [] if referenced_row is None else
                referenced_row["reasons"]),
            "execution_evidence": sorted(evidence),
        })

    registered_only = sorted(set(registered) - set(referenced))
    reference_only = sorted(set(referenced) - set(registered))
    both = sorted(set(registered) & set(referenced))
    body = {
        "activation": "preimplementation-audit-candidate",
        "authority": AUTHORITY,
        "accepted_architecture": (
            "adr-0043-exact-authority-projection-four-closure"),
        "derivation_rule": (
            "exact_union_of_registered_dependency_projection_and_all_"
            "mechanically_resolved_existing_repository_path_references"),
        "dependency_gap_audit_id": gap["audit_id"],
        "python_import_context_audit_id": context["audit_id"],
        "callback_reachability_audit_id": callback["audit_id"],
        "files": files,
        "file_count": len(files),
        "total_byte_count": sum(row["byte_count"] for row in files),
        "file_set_sha256": _sha256(_canonical_bytes(files)),
        "projection_partitions": {
            "registered_only": registered_only,
            "registered_only_count": len(registered_only),
            "mechanical_reference_only": reference_only,
            "mechanical_reference_only_count": len(reference_only),
            "registered_and_mechanical_reference": both,
            "registered_and_mechanical_reference_count": len(both),
        },
        "execution_evidence_partitions": {
            "selected_fixed_read_paths": sorted(selected_fixed),
            "selected_fixed_read_path_count": len(selected_fixed),
            "callback_fixed_path_name_vocabulary": sorted(
                callback_vocabulary),
            "callback_fixed_path_name_vocabulary_count": len(
                callback_vocabulary),
            "callback_path_names_without_fixed_read_evidence": sorted(
                callback_names_without_read),
            "callback_path_names_without_fixed_read_evidence_count": len(
                callback_names_without_read),
            "old_projection_path_name_only_omissions": sorted(
                old_path_name_omissions),
            "old_projection_path_name_only_omission_count": len(
                old_path_name_omissions),
            "separate_script_fixed_read_paths": sorted(script_fixed),
            "separate_script_fixed_read_path_count": len(script_fixed),
            "outside_selected_fixed_read_and_path_vocabulary": sorted(
                outside_selected),
            "outside_selected_fixed_read_and_path_vocabulary_count": len(
                outside_selected),
            "separate_script_only_residual_paths": sorted(script_only),
            "separate_script_only_residual_path_count": len(script_only),
            "neither_selected_nor_script_fixed_read_paths": sorted(
                neither_selected_nor_script),
            "neither_selected_nor_script_fixed_read_path_count": len(
                neither_selected_nor_script),
        },
        "every_current_registered_or_mechanical_path_exact_byte_bound": True,
        "all_old_unclassified_reference_bytes_retained": True,
        "repository_byte_envelope_is_execution_allowlist": False,
        "co_present_bytes_grant_authority": False,
        "execution_influence_classification_complete": False,
        "dynamic_runtime_path_universe_complete": False,
        "external_python_runtime_and_package_bytes_complete": False,
        "julia_runtime_package_and_native_bytes_complete": False,
        "artifact_typed_occurrence_closure_complete": False,
        "independent_inventory_reconstruction_scope": (
            "fixed_registered_dependency_plus_mechanical_existing_path_"
            "repository_universe_only"),
        "independent_inventory_reconstruction_complete": True,
        "exact_source_byte_closure_complete": False,
        "activation_blockers": [
            "close_or_fail_closed_all_dynamic_runtime_paths",
            "bind_exact_external_python_runtime_and_package_bytes",
            "bind_exact_julia_runtime_package_and_native_bytes",
            "derive_artifact_and_typed_occurrence_closure",
            "bind_direct_runtime_package_and_fresh_released_replay",
        ],
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return {
        "schema": SCHEMA,
        "envelope_version": ENVELOPE_VERSION,
        "envelope_id": ENVELOPE_PREFIX + _sha256(_canonical_bytes(body)),
        "body": body,
    }


def _load_schema(repo=REPO):
    relative = os.path.relpath(SCHEMA_PATH, REPO).replace(os.sep, "/")
    return json.loads(open(
        _repo_file(repo, relative), encoding="utf-8").read())


def validate_document(document, *, repo=REPO, require_released=False):
    validate_frozen_document(
        document, repo=repo, require_released=require_released)
    if document != expected_document(repo=repo):
        raise ScalarA1ReleaseRepositoryByteEnvelopeRejected(
            "repository-byte envelope differs from current exact sources")
    return document


def validate_frozen_document(document, *, repo=REPO, require_released=False):
    """Validate the frozen artifact without reprojecting the live repository.

    This is the binding operation used by downstream component metadata.  It
    never substitutes for ``validate_document`` or the independent inventory
    replay when current-source equality is the proposition under test.
    """
    if require_released:
        raise ScalarA1ReleaseRepositoryByteEnvelopeRejected(
            "repository-byte envelope has no released authority")
    try:
        jsonschema.Draft202012Validator.check_schema(_load_schema(repo))
        jsonschema.validate(document, _load_schema(repo))
    except (jsonschema.SchemaError, jsonschema.ValidationError) as exc:
        raise ScalarA1ReleaseRepositoryByteEnvelopeRejected(
            "repository-byte envelope failed its exact schema") from exc
    body = document.get("body")
    if (
            not isinstance(body, dict) or
            document.get("envelope_id") !=
            ENVELOPE_PREFIX + _sha256(_canonical_bytes(body))):
        raise ScalarA1ReleaseRepositoryByteEnvelopeRejected(
            "repository-byte envelope content identity is invalid")
    return document


def validate_binding_document(document, *, require_released=False):
    """Check the content identity and no-authority boundary for exact binding.

    The complete schema/current-source checks remain mandatory at envelope
    generation and envelope replay. This bounded operation prevents every
    downstream metadata validation from repeatedly traversing 348 schema rows.
    """
    if require_released:
        raise ScalarA1ReleaseRepositoryByteEnvelopeRejected(
            "repository-byte envelope has no released authority")
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", "envelope_version", "envelope_id", "body"} or
            document.get("schema") != SCHEMA or
            document.get("envelope_version") != ENVELOPE_VERSION or
            not isinstance(document.get("body"), dict)):
        raise ScalarA1ReleaseRepositoryByteEnvelopeRejected(
            "repository-byte envelope binding shape changed")
    body = document["body"]
    if (
            document["envelope_id"] !=
                ENVELOPE_PREFIX + _sha256(_canonical_bytes(body)) or
            body.get("authority") != AUTHORITY or
            body.get("independent_inventory_reconstruction_complete") is not
                True or
            body.get("exact_source_byte_closure_complete") is not False or
            any(body.get(field) is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        raise ScalarA1ReleaseRepositoryByteEnvelopeRejected(
            "repository-byte envelope binding changed authority or identity")
    return document


def load_envelope(
        path=DEFAULT_ENVELOPE, *, expected_envelope_id=None,
        repo=REPO, require_released=False, verify_current_sources=True):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseRepositoryByteEnvelopeRejected(
            "repository-byte envelope is not exact JSON") from exc
    canonical = CI.canonical_bytes(document)
    if raw not in {canonical, canonical + b"\n"}:
        raise ScalarA1ReleaseRepositoryByteEnvelopeRejected(
            "repository-byte envelope bytes are not canonical")
    validator = (
        validate_document if verify_current_sources else
        validate_frozen_document)
    validator(document, repo=repo, require_released=require_released)
    if (
            expected_envelope_id is not None and
            document["envelope_id"] != expected_envelope_id):
        raise ScalarA1ReleaseRepositoryByteEnvelopeRejected(
            "repository-byte envelope differs from its binding")
    return document, raw


def load_envelope_binding(
        path=DEFAULT_ENVELOPE, *, expected_envelope_id=None,
        require_released=False):
    """Load exact frozen bytes for a downstream content-addressed binding."""
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseRepositoryByteEnvelopeRejected(
            "repository-byte envelope binding is not exact JSON") from exc
    canonical = CI.canonical_bytes(document)
    if raw not in {canonical, canonical + b"\n"}:
        raise ScalarA1ReleaseRepositoryByteEnvelopeRejected(
            "repository-byte envelope binding bytes are not canonical")
    validate_binding_document(
        document, require_released=require_released)
    if (
            expected_envelope_id is not None and
            document["envelope_id"] != expected_envelope_id):
        raise ScalarA1ReleaseRepositoryByteEnvelopeRejected(
            "repository-byte envelope differs from its binding")
    return document, raw


if __name__ == "__main__":
    print(_canonical_bytes(expected_document()).decode("utf-8"))
