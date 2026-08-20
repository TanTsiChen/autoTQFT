"""Complete F/R reference actions for a current-v2 plan snapshot.

The source plan binds every file occurrence in ``kb/objects``.  Current
``kb-entry@v2`` records are partitioned into F parents, R children, and
source-negative NOCAT assertions; every v1 occurrence is explicitly outside
this lane, while each separate positive validity-witness occurrence remains
explicitly accounted outside the F/R entry lane.  Source
authentication, executable state, and reference/pair disposition remain
separate.  In particular, an F parent with no R child records source absence
only and never a negative braiding claim.

Exact-rational scalar work uses one existing canonical verifier session: all
supported F parents enter one C4 batch and each supported proved parent's R
children enter one C5 batch.  One subsequent Julia identity batch groups by
exact N, computes F-SP2 once per F occurrence and joint F/R-SP2 once per R
occurrence through ``ScalarOrbitIdentity``, and does not rerun C4/C5.  All
identity buckets retain occurrence lists; equal identities never overwrite or
deduplicate source records.

The plan captures the complete current v2 object tree at construction and is
revalidated once at build start.  The result is explicitly as-of that
immutable snapshot; it is not a continuously current view.  It is also not a
complete own-canon universe, novelty result, admission, release, writer input,
or product state.  Its selected-file snapshot binds the repository bytes fed
to the private Julia identity process.  It does not claim that already-loaded
Python code equals selected Python files or that the files form one coherent
commit; C4/C5 worker receipts retain their own runtime bindings.
"""

import hashlib
import os
import subprocess
import tempfile
import types

import jsonschema

import canonical_identity as CI
import db_schema as DBS
import kb_ingest
import kb_identity_v2 as K2
import kb_validity as VALIDITY
import solver_verifier_braided_child_executor as CHILD
import solver_verifier_causal_survivor_identity as SURVIVOR
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_successor_adapter as COORDINATES
import solver_verifier_local_verification_campaign as CAMPAIGN
import solver_verifier_object_executor as OBJECT
import solver_verifier_own_canon_scalar_reference as REFERENCE
import theory_candidate as CANDIDATE


PLAN_SCHEMA = "own-canon-scalar-reference-index-plan@v2-candidate"
INDEX_SCHEMA = "own-canon-scalar-reference-index@v2-candidate"
IDENTITY_BATCH_REQUEST_SCHEMA = (
    "own-canon-scalar-reference-identity-batch-request@v2-candidate")
IDENTITY_BATCH_SCHEMA = (
    "own-canon-scalar-reference-identity-batch-kernel@v2-candidate")
F_KERNEL_SCHEMA = (
    "own-canon-scalar-f-reference-identity-kernel@v1-candidate")
AUTHORITY = (
    "process_local_complete_plan_snapshot_v2_f_r_record_action_index_"
    "no_complete_own_canon_no_novelty_no_admission_no_release_no_writer")

EXACT_SUPPORTED = "EXACT_SUPPORTED"
TYPED_UNRESOLVED = "TYPED_UNRESOLVED"
REJECTED = "REJECTED"
OPERATIONAL = "OPERATIONAL"
DISPOSITIONS = (
    EXACT_SUPPORTED, TYPED_UNRESOLVED, REJECTED, OPERATIONAL)

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_OBJECTS = os.path.join(_REPO, "kb", "objects")
_IDENTITY_DRIVER_RELATIVE = (
    "prototype/jl/own_canon_scalar_reference_identity_batch_driver.jl")
_IMPLEMENTATION_FILES = (
    "prototype/solver_verifier_own_canon_scalar_reference_index.py",
    "prototype/solver_verifier_own_canon_scalar_reference.py",
    "prototype/solver_verifier_causal_survivor_identity.py",
    "prototype/solver_verifier_local_verification_campaign.py",
    "prototype/solver_verifier_local_verification_batch.py",
    "prototype/solver_verifier_object_executor.py",
    "prototype/solver_verifier_braided_child_executor.py",
    "prototype/solver_verifier_cr1_successor_adapter.py",
    "prototype/kb_ingest.py",
    "prototype/theory_candidate.py",
    "prototype/schemas/kb_entry.schema.json",
    "prototype/schemas/kb_entry_v2.schema.json",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/jl/own_canon_scalar_reference_identity_batch_driver.jl",
    "prototype/jl/src/ScalarOrbitIdentity.jl",
    "prototype/jl/src/Spine.jl",
    "prototype/jl/src/GaugeClasses.jl",
    "prototype/jl/src/CanonicalGaugeLattice.jl",
)
_JULIA_RUNTIME_FIXED_FILES = (
    _IDENTITY_DRIVER_RELATIVE,
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/identity_domain_registry_proposal.json",
)
_FALSE_FIELDS = (
    "own_canon_universe_completeness_authority",
    "catalogue_equivalence_quotient_authority",
    "novelty_authority", "admission_authority", "release_authority",
    "writer_authority", "product_authority",
)


def _compiled_schema_validator(schema):
    validator_type = jsonschema.validators.validator_for(schema)
    validator_type.check_schema(schema)
    return validator_type(schema)


_KB_V1_VALIDATOR = _compiled_schema_validator(kb_ingest.KB_SCHEMA)
_KB_V2_VALIDATOR = _compiled_schema_validator(kb_ingest.KB_SCHEMA_V2)


class OwnCanonReferenceIndexRejected(ValueError):
    """A source, request, receipt, or result binding is malformed."""


class OwnCanonReferenceIndexUnavailable(RuntimeError):
    """The object tree or configured exact runtime is unavailable."""


class OwnCanonReferenceIndexDisagreement(RuntimeError):
    """Completed exact identity components disagree."""


def _canonical_bytes(value):
    return CI.canonical_bytes(value)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _julia_runtime_relative_files():
    source_directory = os.path.join(_REPO, "prototype", "jl", "src")
    try:
        names = sorted(os.listdir(source_directory))
    except OSError as exc:
        raise OwnCanonReferenceIndexUnavailable(
            "Julia identity source directory is unavailable") from exc
    relatives = list(_JULIA_RUNTIME_FIXED_FILES)
    for name in names:
        path = os.path.join(source_directory, name)
        if name.endswith(".jl") and os.path.isfile(path):
            if os.path.islink(path) or os.path.realpath(path) != path:
                raise OwnCanonReferenceIndexRejected(
                    "Julia identity source snapshot contains a symlink")
            relatives.append("prototype/jl/src/" + name)
    return tuple(relatives)


def _read_implementation_file(relative):
    if (
            not isinstance(relative, str) or not relative or
            os.path.isabs(relative) or "\\" in relative or
            any(part in {"", ".", ".."} for part in relative.split("/"))):
        raise OwnCanonReferenceIndexRejected(
            "implementation snapshot path is nonportable")
    path = os.path.abspath(os.path.join(_REPO, *relative.split("/")))
    if (
            os.path.commonpath([_REPO, path]) != _REPO or
            os.path.islink(path) or os.path.realpath(path) != path or
            not os.path.isfile(path)):
        raise OwnCanonReferenceIndexUnavailable(
            "reference-index implementation bytes are unavailable")
    try:
        with open(path, "rb") as handle:
            return handle.read()
    except OSError as exc:
        raise OwnCanonReferenceIndexUnavailable(
            "reference-index implementation bytes are unavailable") from exc


def _capture_selected_file_snapshot():
    julia_relatives = _julia_runtime_relative_files()
    relatives = []
    for relative in _IMPLEMENTATION_FILES + julia_relatives:
        if relative not in relatives:
            relatives.append(relative)
    raw_by_relative = {
        relative: _read_implementation_file(relative)
        for relative in relatives}
    rows = []
    for relative in relatives:
        raw = raw_by_relative[relative]
        rows.append({
            "file": relative,
            "byte_length": len(raw),
            "sha256": _sha256(raw),
        })
    return {
        "selected_file_binding": {
            "profile": (
                "selected-reference-file-snapshot@candidate-v3"),
            "files": rows,
            "complete_transitive_component_closure_claimed": False,
        },
        "julia_runtime_files": tuple(
            (relative, raw_by_relative[relative])
            for relative in julia_relatives),
    }


def _validate_selected_file_snapshot(binding):
    if (
            not isinstance(binding, dict) or set(binding) != {
                "profile", "files",
                "complete_transitive_component_closure_claimed"} or
            binding["profile"] !=
                "selected-reference-file-snapshot@candidate-v3" or
            binding["complete_transitive_component_closure_claimed"] is not
                False or
            not isinstance(binding["files"], list) or
            not binding["files"]):
        raise OwnCanonReferenceIndexRejected(
            "selected-file snapshot binding is malformed")
    paths = []
    for row in binding["files"]:
        if (
                not isinstance(row, dict) or set(row) != {
                    "file", "byte_length", "sha256"} or
                not isinstance(row["file"], str) or not row["file"] or
                os.path.isabs(row["file"]) or "\\" in row["file"] or
                any(part in {"", ".", ".."}
                    for part in row["file"].split("/")) or
                type(row["byte_length"]) is not int or
                row["byte_length"] < 0 or
                not isinstance(row["sha256"], str) or
                len(row["sha256"]) != 64 or
                any(character not in "0123456789abcdef"
                    for character in row["sha256"])):
            raise OwnCanonReferenceIndexRejected(
                "selected-file snapshot row is malformed")
        paths.append(row["file"])
    if len(set(paths)) != len(paths):
        raise OwnCanonReferenceIndexRejected(
            "selected-file snapshot repeats a file")
    if not set(_IMPLEMENTATION_FILES + _JULIA_RUNTIME_FIXED_FILES).issubset(
            paths):
        raise OwnCanonReferenceIndexRejected(
            "selected-file snapshot omits a required component")


def _source_files(objects_directory):
    root = os.path.abspath(objects_directory)
    if os.path.realpath(root) != root or not os.path.isdir(root):
        raise OwnCanonReferenceIndexUnavailable(
            "current own-canon object tree is absent or symlinked")
    rows = []
    try:
        for directory, directory_names, filenames in os.walk(root):
            directory_names.sort()
            filenames.sort()
            for name in tuple(directory_names):
                if os.path.islink(os.path.join(directory, name)):
                    raise OwnCanonReferenceIndexRejected(
                        "current own-canon object tree contains a symlink")
            for name in filenames:
                path = os.path.abspath(os.path.join(directory, name))
                if os.path.islink(path) or not os.path.isfile(path):
                    raise OwnCanonReferenceIndexRejected(
                        "current own-canon object tree contains a nonregular item")
                if not name.endswith(".json"):
                    raise OwnCanonReferenceIndexRejected(
                        "current own-canon object tree contains a non-JSON item")
                relative = os.path.relpath(path, root).replace(os.sep, "/")
                with open(path, "rb") as handle:
                    rows.append((relative, handle.read()))
    except OSError as exc:
        raise OwnCanonReferenceIndexUnavailable(
            "current own-canon object tree could not be enumerated") from exc
    if not rows:
        raise OwnCanonReferenceIndexRejected(
            "current own-canon object tree is empty")
    return rows


def _binding(relative, raw, entry):
    payload_sha256 = entry.get("payload_sha256")
    return {
        "entry_id": entry["id"],
        "repo_file": "kb/objects/" + relative,
        "byte_length": len(raw),
        "sha256": _sha256(raw),
        "payload_sha256": payload_sha256,
        "schema": entry["schema"],
    }


def _validate_entry_envelope(entry):
    """Validate KB envelopes only; v1 scientific semantics remain outside."""
    if not isinstance(entry, dict):
        raise OwnCanonReferenceIndexRejected(
            "object-tree KB-entry envelope is not an object")
    schema = entry.get("schema")
    try:
        if schema == "kb-entry@v1":
            _KB_V1_VALIDATOR.validate(entry)
        elif schema == "kb-entry@v2":
            _KB_V2_VALIDATOR.validate(entry)
            kb_ingest._validate_v2_payload_digest(entry)
        else:
            raise OwnCanonReferenceIndexRejected(
                "object-tree occurrence has an unsupported schema")
    except jsonschema.ValidationError as exc:
        raise OwnCanonReferenceIndexRejected(
            "an object-tree KB-entry envelope is malformed") from exc
    except (TypeError, ValueError) as exc:
        raise OwnCanonReferenceIndexRejected(
            "a current kb-entry@v2 occurrence is malformed") from exc


def _load_tree(objects_directory):
    rows = []
    for ordinal, (relative, raw) in enumerate(_source_files(objects_directory)):
        try:
            entry = CANDIDATE._load_json_bytes(
                raw, "current own-canon object", allow_float=True)
        except (TypeError, ValueError) as exc:
            raise OwnCanonReferenceIndexRejected(
                "object-tree bytes cannot be classified by schema") from exc
        _validate_entry_envelope(entry)
        rows.append({
            "tree_ordinal": ordinal,
            "relative": relative,
            "raw": raw,
            "entry": entry,
            "binding": _binding(relative, raw, entry),
        })
    return rows


def _positive_witness_occurrences():
    try:
        events = VALIDITY.load_events(
            kb=os.path.join(_REPO, "kb"), repo=_REPO)
    except (OSError, TypeError, ValueError) as exc:
        raise OwnCanonReferenceIndexRejected(
            "current validity-event stream is malformed") from exc
    rows = []
    for event in events:
        if not (
                event["evidence_validity"] == "INVALIDATED" and
                event["subject_id"].startswith("NOCAT:")):
            continue
        for evidence_index, evidence in enumerate(event["evidence"], 1):
            if evidence["outcome"] != "PROVED":
                continue
            relative = evidence["path"]
            if (
                    not isinstance(relative, str) or not relative or
                    os.path.isabs(relative) or "\\" in relative or
                    any(part in {"", ".", ".."}
                        for part in relative.split("/"))):
                raise OwnCanonReferenceIndexRejected(
                    "positive witness path is nonportable")
            path = os.path.abspath(os.path.join(_REPO, *relative.split("/")))
            if (
                    os.path.realpath(path) != path or
                    os.path.commonpath([_REPO, path]) != _REPO or
                    not os.path.isfile(path)):
                raise OwnCanonReferenceIndexUnavailable(
                    "positive witness bytes are unavailable")
            try:
                with open(path, "rb") as handle:
                    raw = handle.read()
            except OSError as exc:
                raise OwnCanonReferenceIndexUnavailable(
                    "positive witness bytes are unavailable") from exc
            if _sha256(raw) != evidence["sha256"]:
                raise OwnCanonReferenceIndexRejected(
                    "positive witness event has a stale byte binding")
            occurrence_id = (
                "own-canon-v2-positive-witness-occurrence-sha256:" +
                _sha256(
                    b"autoTQFT\0own-canon-v2-positive-witness@v1\0" +
                    event["event_id"].encode("utf-8") + b"\0" +
                    str(evidence_index).encode("ascii")))
            rows.append({
                "witness_ordinal": len(rows),
                "witness_occurrence_id": occurrence_id,
                "event_id": event["event_id"],
                "subject_id": event["subject_id"],
                "subject_payload_sha256": event["subject_payload_sha256"],
                "evidence_index": evidence_index,
                "evidence": _copy_exact(evidence),
                "source": {
                    "repo_file": relative,
                    "byte_length": len(raw),
                    "sha256": _sha256(raw),
                },
                "lane_action":
                    "POSITIVE_VALIDITY_WITNESS_OUTSIDE_V2_F_R_ENTRY_LANE",
                "identity_authority": False,
                "novelty_authority": False,
                "product_authority": False,
            })
    occurrence_ids = [row["witness_occurrence_id"] for row in rows]
    if (
            len(set(occurrence_ids)) != len(occurrence_ids) or
            any(not value.startswith(
                "own-canon-v2-positive-witness-occurrence-sha256:")
                for value in occurrence_ids)):
        raise OwnCanonReferenceIndexRejected(
            "positive witness occurrence identities are ambiguous")
    return rows


def _action_id(kind, binding):
    return "own-canon-v2-%s-action-sha256:" % kind.lower() + _sha256(
        b"autoTQFT\0own-canon-v2-record-action@v2\0" +
        _canonical_bytes({"kind": kind, "source": binding}))


def _fusion_spec(parent):
    obj = parent["payload"]["object"]
    required = {"labels", "unit", "N", "F", "R", "rank"}
    if not required.issubset(obj):
        raise REFERENCE.OwnCanonReferenceRejected(
            "own-canon F parent lacks complete scalar N/F fields")
    if obj["R"] != {}:
        raise REFERENCE.OwnCanonReferenceRejected(
            "own-canon F parent unexpectedly contains R coordinates")
    labels = obj["labels"]
    if (
            isinstance(obj["rank"], bool) or obj["rank"] != len(labels) or
            any(row[3] > 1 for row in obj["N"])):
        raise REFERENCE.OwnCanonReferenceUnresolved(
            "own-canon F parent is outside scalar multiplicity-free reference")
    spec = {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": parent["id"],
        "cat": parent["payload_sha256"],
        "labels": _copy_exact(labels),
        "unit": obj["unit"],
        "N": _copy_exact(obj["N"]),
        "F": REFERENCE._normalized_table(obj["F"], 6, "own-canon F"),
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }
    try:
        DBS.validate_spec_v3(spec)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise REFERENCE.OwnCanonReferenceRejected(
            "own-canon F promotion is not exact spec@v3") from exc
    return spec


def _reason(exc):
    detail = str(exc)
    if "legacy finite root selector" in detail:
        return "LEGACY_FINITE_ROOT_SELECTOR"
    if "outside scalar multiplicity-free" in detail:
        return "UNSUPPORTED_SCALAR_MULTIPLICITY_FREE_PROFILE"
    return "SOURCE_SEMANTICS_UNRESOLVED"


def _artifact_reference(prefix, schema, raw):
    return CONTRACT.artifact_reference(
        prefix + _sha256(raw), schema, raw)


def _plan_data(objects_directory):
    tree = _load_tree(objects_directory)
    positive_witnesses = _positive_witness_occurrences()
    v2 = [row for row in tree if row["entry"]["schema"] == "kb-entry@v2"]
    v1 = [row for row in tree if row["entry"]["schema"] == "kb-entry@v1"]
    parents = []
    children = []
    nocat = []
    by_id = {}
    for row in v2:
        by_id.setdefault(row["entry"]["id"], []).append(row)
        entry = row["entry"]
        if "parent_id" in entry:
            children.append(row)
        elif entry["id"].startswith("SOLVED:"):
            parents.append(row)
        elif entry["id"].startswith("NOCAT:"):
            nocat.append(row)
        else:
            raise OwnCanonReferenceIndexRejected(
                "current v2 root is neither F parent nor NOCAT assertion")

    child_counts = {}
    for row in children:
        parent_id = row["entry"]["parent_id"]
        child_counts[parent_id] = child_counts.get(parent_id, 0) + 1

    parent_private = []
    parent_actions_by_entry = {}
    for ordinal, source in enumerate(parents):
        entry = source["entry"]
        action_id = _action_id("F", source["binding"])
        source_state = "EXACT_RATIONAL_SCALAR_PRESENTATION"
        planned_action = "CURRENT_C4_THEN_F_SP2"
        reason_code = "EXACT_RATIONAL_SCALAR_ROUTE"
        spec = raw = reference = logical = None
        try:
            if source["relative"] != REFERENCE._entry_filename(entry["id"]):
                raise REFERENCE.OwnCanonReferenceRejected(
                    "F source path and identity disagree")
            spec = _fusion_spec(entry)
            raw = _canonical_bytes(spec)
            reference = _artifact_reference(
                "own-canon-fusion-spec-sha256:",
                "complete-exact-nf-presentation@v1", raw)
            logical = COORDINATES._logical_coordinates(spec, include_r=False)
        except REFERENCE.OwnCanonReferenceUnresolved as exc:
            source_state = "TYPED_SOURCE_SEMANTICS_UNRESOLVED"
            planned_action = TYPED_UNRESOLVED
            reason_code = _reason(exc)
        except REFERENCE.OwnCanonReferenceRejected:
            source_state = "SOURCE_BINDING_REJECTED"
            planned_action = REJECTED
            reason_code = "SOURCE_F_BINDING_REJECTED"
        count = child_counts.get(entry["id"], 0)
        public = {
            "parent_ordinal": ordinal,
            "parent_action_id": action_id,
            "source_f_entry": _copy_exact(source["binding"]),
            "source_authentication_state":
                "CURRENT_V2_BYTES_SCHEMA_PAYLOAD_AUTHENTICATED",
            "source_semantics_state": source_state,
            "declared_r_child_occurrence_count": count,
            "r_child_source_state": (
                "PRESENT_OCCURRENCES" if count else
                "SOURCE_ABSENT_NO_NEGATIVE_INFERENCE"),
            "planned_action": planned_action,
            "reason_code": reason_code,
        }
        private = {
            **public, "source": source, "spec": spec, "raw": raw,
            "reference": reference, "logical": logical,
        }
        parent_private.append(private)
        parent_actions_by_entry.setdefault(entry["id"], []).append(private)

    child_private = []
    for ordinal, source in enumerate(children):
        child = source["entry"]
        action_id = _action_id("R", source["binding"])
        candidates = by_id.get(child["parent_id"], [])
        parent_candidates = parent_actions_by_entry.get(
            child["parent_id"], [])
        parent = (
            parent_candidates[0] if len(parent_candidates) == 1 else None)
        source_state = "EXACT_RATIONAL_SCALAR_PRESENTATION"
        planned_action = "CURRENT_C5_THEN_R_SP2"
        reason_code = "EXACT_RATIONAL_SCALAR_ROUTE"
        braided_spec = braided_raw = braided_reference = logical = None
        if len(candidates) != 1 or parent is None:
            source_state = "SOURCE_BINDING_REJECTED"
            planned_action = REJECTED
            reason_code = (
                "DECLARED_PARENT_ABSENT" if not candidates else
                "DECLARED_PARENT_AMBIGUOUS_OR_NOT_F")
        else:
            try:
                if source["relative"] != REFERENCE._entry_filename(child["id"]):
                    raise REFERENCE.OwnCanonReferenceRejected(
                        "R source path and identity disagree")
                fusion_spec, braided_spec = REFERENCE._specs_from_entries(
                    parent["source"]["entry"], child)
                if (
                        parent["spec"] is None or fusion_spec != parent["spec"]):
                    raise REFERENCE.OwnCanonReferenceRejected(
                        "R child did not reproduce its planned F parent")
                braided_raw = _canonical_bytes(braided_spec)
                braided_reference = _artifact_reference(
                    "own-canon-braided-spec-sha256:",
                    "complete-exact-nfr-presentation@v1", braided_raw)
                logical = COORDINATES._logical_coordinates(
                    braided_spec, include_r=True)
            except REFERENCE.OwnCanonReferenceUnresolved as exc:
                source_state = "TYPED_SOURCE_SEMANTICS_UNRESOLVED"
                planned_action = TYPED_UNRESOLVED
                reason_code = _reason(exc)
            except REFERENCE.OwnCanonReferenceRejected:
                source_state = "SOURCE_BINDING_REJECTED"
                planned_action = REJECTED
                reason_code = "SOURCE_F_TO_R_BINDING_REJECTED"
        public = {
            "child_ordinal": ordinal,
            "child_action_id": action_id,
            "pair_occurrence_id": action_id.replace(
                "-r-action-", "-fr-pair-occurrence-"),
            "parent_action_id": (
                parent["parent_action_id"] if parent is not None else None),
            "source_f_entry": (
                _copy_exact(parent["source_f_entry"])
                if parent is not None else None),
            "source_r_entry": _copy_exact(source["binding"]),
            "source_authentication_state":
                "CURRENT_V2_BYTES_SCHEMA_PAYLOAD_AUTHENTICATED",
            "source_semantics_state": source_state,
            "planned_action": planned_action,
            "reason_code": reason_code,
        }
        child_private.append({
            **public, "source": source, "parent": parent,
            "spec": braided_spec, "raw": braided_raw,
            "reference": braided_reference, "logical": logical,
        })

    object_membership = []
    parent_ids = {row["source"]["entry"]["id"] for row in parent_private}
    child_ids = {row["source"]["entry"]["id"] for row in child_private}
    nocat_ids = {row["entry"]["id"] for row in nocat}
    nocat_by_id = {row["entry"]["id"]: row for row in nocat}
    if len(nocat_by_id) != len(nocat):
        raise OwnCanonReferenceIndexRejected(
            "current v2 NOCAT assertion identities are ambiguous")
    for witness in positive_witnesses:
        subject = nocat_by_id.get(witness["subject_id"])
        if (
                subject is None or
                subject["entry"]["payload_sha256"] !=
                    witness["subject_payload_sha256"]):
            raise OwnCanonReferenceIndexRejected(
                "positive witness occurrence crossed its v2 NOCAT subject")
    for row in tree:
        entry = row["entry"]
        kind = (
            "V1_OUTSIDE_CURRENT_LANE" if entry["schema"] == "kb-entry@v1" else
            "CURRENT_V2_F_PARENT" if entry["id"] in parent_ids else
            "CURRENT_V2_R_CHILD" if entry["id"] in child_ids else
            "CURRENT_V2_SOURCE_NEGATIVE_ASSERTION"
            if entry["id"] in nocat_ids else
            None)
        if kind is None:
            raise OwnCanonReferenceIndexRejected(
                "object-tree membership is not completely partitioned")
        object_membership.append({
            "tree_ordinal": row["tree_ordinal"],
            "source": _copy_exact(row["binding"]),
            "lane_action": kind,
        })
    invalidations_by_subject = {}
    for witness in positive_witnesses:
        invalidations_by_subject.setdefault(
            witness["subject_id"], []).append(witness)
    nocat_public = [{
        "assertion_ordinal": ordinal,
        "source": _copy_exact(row["binding"]),
        "source_authentication_state":
            "CURRENT_V2_BYTES_SCHEMA_PAYLOAD_AUTHENTICATED",
        "source_assertion_kind": "SOURCE_NEGATIVE_ASSERTION",
        "source_assertion_state":
            "SOURCE_NEGATIVE_ASSERTION_UNADJUDICATED_IN_THIS_INDEX",
        "source_assertion_review_state": (
            "INVALIDATED_WITH_SEPARATE_POSITIVE_WITNESS"
            if row["entry"]["id"] in invalidations_by_subject else
            "UNDER_REVIEW_NO_CURRENT_INVALIDATION_EVENT"),
        "positive_witness_occurrence_ids": [
            witness["witness_occurrence_id"]
            for witness in invalidations_by_subject.get(
                row["entry"]["id"], [])],
        "mathematical_negative_established": False,
        "record_disposition_authority": False,
    } for ordinal, row in enumerate(nocat)]

    occurrence_membership = [{
        "occurrence_ordinal": ordinal,
        "occurrence_kind": row["lane_action"],
        "source_identity": row["source"],
    } for ordinal, row in enumerate(object_membership)]
    for witness in positive_witnesses:
        occurrence_membership.append({
            "occurrence_ordinal": len(occurrence_membership),
            "occurrence_kind": witness["lane_action"],
            "source_identity": {
                "witness_occurrence_id": witness["witness_occurrence_id"],
                "event_id": witness["event_id"],
                "subject_id": witness["subject_id"],
                "repo_file": witness["source"]["repo_file"],
                "byte_length": witness["source"]["byte_length"],
                "sha256": witness["source"]["sha256"],
            },
        })

    exact_parents = [
        row for row in parent_private
        if row["planned_action"] == "CURRENT_C4_THEN_F_SP2"]
    exact_children = [
        row for row in child_private
        if row["planned_action"] == "CURRENT_C5_THEN_R_SP2"]
    n_ids = []
    for row in exact_parents:
        n_id = row["logical"]["N"]["id"]
        if n_id not in n_ids:
            n_ids.append(n_id)
    body = {
        "authority": AUTHORITY,
        "scope": "complete_current_kb_entry_v2_f_r_record_actions",
        "objects_tree_repo_path": "kb/objects",
        "complete_occurrence_membership_sha256": _sha256(
            _canonical_bytes(occurrence_membership)),
        "complete_occurrence_membership": occurrence_membership,
        "object_tree_membership_sha256": _sha256(
            _canonical_bytes(object_membership)),
        "object_tree_membership": object_membership,
        "record_counts": {
            "complete_occurrence_count": len(occurrence_membership),
            "object_tree_occurrence_count": len(tree),
            "positive_witness_occurrence_count": len(positive_witnesses),
            "v1_outside_lane_count": len(v1),
            "current_v2_count": len(v2),
            "current_v2_f_parent_count": len(parents),
            "current_v2_r_child_count": len(children),
            "current_v2_source_negative_assertion_count": len(nocat),
        },
        "parent_route_counts": {
            "EXACT_ROUTE_PENDING": len(exact_parents),
            TYPED_UNRESOLVED: sum(
                row["planned_action"] == TYPED_UNRESOLVED
                for row in parent_private),
            REJECTED: sum(
                row["planned_action"] == REJECTED
                for row in parent_private),
        },
        "child_route_counts": {
            "EXACT_ROUTE_PENDING": len(exact_children),
            TYPED_UNRESOLVED: sum(
                row["planned_action"] == TYPED_UNRESOLVED
                for row in child_private),
            REJECTED: sum(
                row["planned_action"] == REJECTED
                for row in child_private),
        },
        "exact_route_n_domain_count": len(n_ids),
        "parent_actions": [{
            key: value for key, value in row.items()
            if key not in {"source", "spec", "raw", "reference", "logical"}
        } for row in parent_private],
        "child_actions": [{
            key: value for key, value in row.items()
            if key not in {
                "source", "parent", "spec", "raw", "reference", "logical"}
        } for row in child_private],
        "source_negative_assertions": nocat_public,
        "positive_witness_occurrences": positive_witnesses,
        "current_v2_record_membership_completely_partitioned": True,
        "missing_r_child_implies_no_braiding": False,
        "historical_classification_trusted": False,
        **{field: False for field in _FALSE_FIELDS},
    }
    return body, tuple(parent_private), tuple(child_private)


def _plan_id(body):
    return "own-canon-reference-index-plan-sha256:" + _sha256(
        b"autoTQFT\0own-canon-scalar-reference-index-plan@v2\0" +
        _canonical_bytes(body))


class OwnCanonReferenceIndexPlan:
    """Immutable process-local complete current-v2 source/action plan."""

    __slots__ = ("_raw", "_parents", "_children")

    def __init__(self, document, parents, children, *, _factory_token=None):
        if _factory_token is not _PLAN_FACTORY:
            raise OwnCanonReferenceIndexRejected(
                "reference-index plan lacks its exact factory")
        object.__setattr__(self, "_raw", _canonical_bytes(document))
        object.__setattr__(self, "_parents", parents)
        object.__setattr__(self, "_children", children)

    def __setattr__(self, _name, _value):
        raise AttributeError("reference-index plans are immutable")

    def __reduce__(self):
        raise TypeError("reference-index plans are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("reference-index plans are process-local")

    @property
    def document(self):
        return CI.loads_exact_json(self._raw.decode("utf-8"))


_PLAN_FACTORY = object()


def plan_current_reference_index():
    """Bind and route the complete current v2 F/R action scope without Julia."""
    body, parents, children = _plan_data(_OBJECTS)
    document = {"schema": PLAN_SCHEMA, "plan_id": _plan_id(body), "body": body}
    return OwnCanonReferenceIndexPlan(
        document, parents, children, _factory_token=_PLAN_FACTORY)


def _validate_live_plan(plan):
    if type(plan) is not OwnCanonReferenceIndexPlan:
        raise OwnCanonReferenceIndexRejected(
            "reference-index build requires its live plan")
    body, parents, children = _plan_data(_OBJECTS)
    expected = {"schema": PLAN_SCHEMA, "plan_id": _plan_id(body), "body": body}
    if plan.document != expected:
        raise OwnCanonReferenceIndexRejected(
            "reference-index plan is stale against current source bytes")
    return parents, children


def _outcome_disposition(outcome):
    if outcome == "DISPROVED":
        return REJECTED, True
    if outcome == "INPUT_INVALID":
        return REJECTED, False
    if outcome in {"INPUT_INCOMPLETE", "UNRESOLVED", "UNSUPPORTED"}:
        return TYPED_UNRESOLVED, False
    if outcome in {
            "RESOURCE_STOPPED", "INTERRUPTED", "IMPLEMENTATION_FAILURE"}:
        return OPERATIONAL, False
    raise OwnCanonReferenceIndexRejected(
        "current verifier emitted an unknown nonpositive outcome")


def _validate_receipt(execution, source, level, parent_receipt=None):
    expected_type = (
        OBJECT.ClosedObjectExecution if level == "F" else
        CHILD.BraidedChildExecution)
    if not isinstance(execution, expected_type):
        raise OwnCanonReferenceIndexRejected(
            "current verifier returned the wrong execution type")
    receipt = execution.receipt
    _validate_bound_receipt(
        receipt, source["reference"], level, parent_receipt)
    return receipt


def _validate_bound_receipt(receipt, reference, level, parent_receipt=None):
    """Validate one persisted receipt without granting it new authority."""
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except (KeyError, TypeError, ValueError) as exc:
        raise OwnCanonReferenceIndexRejected(
            "current verifier returned a malformed receipt") from exc
    body = receipt["body"]
    expected = {
        "F": (
            "primary_exact", "fusion-category-validity@v1",
            "shared-process-local-batch-exact-scalar-closed-object@v1",
            [
                {
                    "predicate_id": "contract",
                    "cost_class": "C0_contract_bytes",
                    "depends_on": [],
                    "proposition":
                        "exact-spec-v3-contract-and-indexing@v1",
                },
                {
                    "predicate_id": "fusion_coherence",
                    "cost_class": "C4_global_coherence",
                    "depends_on": ["contract"],
                    "proposition": "exact-fusion-category-validity@v1",
                },
            ]),
        "R": (
            "dependent_exact", "braided-fusion-category-validity@v1",
            "shared-process-local-batch-parent-dependent-scalar-or-matrix-"
            "hexagon@v1",
            [
                {
                    "predicate_id": "parent_receipt_contract",
                    "cost_class": "C0_contract_bytes",
                    "depends_on": [],
                    "proposition": (
                        "exact-positive-fusion-parent-receipt-and-child-"
                        "bytes@v1"),
                },
                {
                    "predicate_id": "parent_nf_binding",
                    "cost_class": "C0_contract_bytes",
                    "depends_on": ["parent_receipt_contract"],
                    "proposition":
                        "exact-child-to-parent-nf-coordinate-binding@v1",
                },
                {
                    "predicate_id": "braided_coherence",
                    "cost_class": "C5_child_profile",
                    "depends_on": ["parent_nf_binding"],
                    "proposition": (
                        "exact-braided-fusion-category-child-validity@v1"),
                },
            ]),
    }[level]
    expected_parents = [] if level == "F" else [parent_receipt["receipt_id"]]
    if (
            body["subject"] != reference or
            body["verifier_role"] != expected[0] or
            body["proposition_profile"] != expected[1] or
            body["verification_route_profile"] != expected[2] or
            body["predicate_plan"] != expected[3] or
            body["verification_scope"] != "one_closed_presentation" or
            body["parent_receipt_ids"] != expected_parents or
            body["unknown_coordinates_selected"] is not False or
            body["solver_invoked"] is not False or
            body["heuristic_pruning_used"] is not False or
            any(body[field] is not False for field in (
                "search_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise OwnCanonReferenceIndexRejected(
            "current verifier receipt crossed its record-action scope")
    if body["outcome"] == "PROVED":
        SURVIVOR._validate_receipt(receipt, level)
    return body["outcome"]


def _base_parent(row):
    return {
        "parent_ordinal": row["parent_ordinal"],
        "parent_action_id": row["parent_action_id"],
        "source_f_entry": _copy_exact(row["source_f_entry"]),
        "source_authentication_state": row["source_authentication_state"],
        "source_semantics_state": row["source_semantics_state"],
        "declared_r_child_occurrence_count":
            row["declared_r_child_occurrence_count"],
        "r_child_source_state": row["r_child_source_state"],
        "execution_state": "NOT_RUN_SOURCE_ROUTE_TERMINAL",
        "reference_disposition": row["planned_action"],
        "reason_code": row["reason_code"],
        "fusion_spec_reference": _copy_exact(row["reference"]),
        "fusion_receipt": None,
        "identity_kernel": None,
        "semantic_subject": None,
        "scientific_refutation_established": False,
        "missing_r_child_negative_inference": False,
    }


def _base_child(row):
    return {
        "child_ordinal": row["child_ordinal"],
        "child_action_id": row["child_action_id"],
        "pair_occurrence_id": row["pair_occurrence_id"],
        "parent_action_id": row["parent_action_id"],
        "source_f_entry": _copy_exact(row["source_f_entry"]),
        "source_r_entry": _copy_exact(row["source_r_entry"]),
        "source_authentication_state": row["source_authentication_state"],
        "source_semantics_state": row["source_semantics_state"],
        "execution_state": "NOT_RUN_SOURCE_ROUTE_TERMINAL",
        "pair_disposition": row["planned_action"],
        "reason_code": row["reason_code"],
        "braided_spec_reference": _copy_exact(row["reference"]),
        "fusion_receipt": None,
        "braided_receipt": None,
        "identity_kernel": None,
        "fusion_semantic_parent": None,
        "semantic_subject": None,
        "scientific_pair_refutation_established": False,
    }


def _validate_f_kernel(kernel, logical_f):
    fields = {
        "schema", "profile_outcome", "gauge_signature_schema",
        "equivalence_ruleset", "canonicalization",
        "complete_coordinate_universe", "scalar_coordinate_count",
        "based_ring_automorphism_order", "semantic_subject",
        "semantic_orbit_identity_computed",
        "solution_family_exhaustion_computed",
        "solution_set_orbit_partition_computed",
        "global_braiding_enumeration_computed",
        "upstream_validity_receipt_consumed_by_python",
        "local_category_algebra_recomputed", "unknown_coordinates_selected",
        "solver_invoked", "reference_catalogue_loaded",
        "pairwise_reference_comparison_computed", "admission_authority",
        "released_authority", "writer_authority", "product_authority",
    }
    if (
            not isinstance(kernel, dict) or set(kernel) != fields or
            kernel["schema"] != F_KERNEL_SCHEMA or
            kernel["profile_outcome"] != "PROVED" or
            kernel["gauge_signature_schema"] !=
                "scalar-gauge-orbit-signature@v2" or
            kernel["equivalence_ruleset"] != "equivalence@v1" or
            kernel["canonicalization"] !=
                "canonical-based-ring-aut-n-saturated-character-lattice@v1" or
            kernel["complete_coordinate_universe"] is not True or
            kernel["semantic_orbit_identity_computed"] is not True or
            kernel["upstream_validity_receipt_consumed_by_python"] is not True or
            any(kernel[field] is not False for field in (
                "solution_family_exhaustion_computed",
                "solution_set_orbit_partition_computed",
                "global_braiding_enumeration_computed",
                "local_category_algebra_recomputed",
                "unknown_coordinates_selected", "solver_invoked",
                "reference_catalogue_loaded",
                "pairwise_reference_comparison_computed",
                "admission_authority", "released_authority",
                "writer_authority", "product_authority"))):
        raise OwnCanonReferenceIndexDisagreement(
            "F-SP2 kernel crossed its exact scope")
    payload = logical_f["payload"]
    n_payload = payload["n_logical_presentation"]["payload"]
    if (
            isinstance(kernel["scalar_coordinate_count"], bool) or
            not isinstance(kernel["scalar_coordinate_count"], int) or
            kernel["scalar_coordinate_count"] < 0 or
            kernel["scalar_coordinate_count"] !=
                payload["independent_nonunit_coordinate_count"] or
            isinstance(kernel["based_ring_automorphism_order"], bool) or
            not isinstance(kernel["based_ring_automorphism_order"], int) or
            kernel["based_ring_automorphism_order"] < 1):
        raise OwnCanonReferenceIndexDisagreement(
            "F-SP2 kernel changed its exact coordinate domain")
    subject = kernel["semantic_subject"]
    try:
        K2.validate_spine_identity(subject, expected_level="F")
        expected = K2.mint_spine_identity(
            "F", n_payload["basis_labels"], n_payload["unit_label"],
            SURVIVOR._sparse_n(n_payload),
            canonical_f_orbit_signature=subject["payload"][
                "canonical_f_orbit_signature"])
    except (KeyError, TypeError, ValueError) as exc:
        raise OwnCanonReferenceIndexDisagreement(
            "F-SP2 kernel emitted an invalid identity") from exc
    if not (
            expected["id"] == subject["id"] and
            CI.compare_identity_for_write(expected, subject)):
        raise OwnCanonReferenceIndexDisagreement(
            "Python and Julia F-SP2 identities disagree")
    if kernel["based_ring_automorphism_order"] != subject[
            "payload"]["based_ring_identity"]["payload"][
                "automorphism_order"]:
        raise OwnCanonReferenceIndexDisagreement(
            "F-SP2 automorphism census changed")
    return kernel


def _identity_groups(parent_work, child_work):
    groups = []
    by_n = {}
    for level, rows in (("F", parent_work), ("R", child_work)):
        for row in rows:
            n_id = row["logical"]["N"]["id"]
            group = by_n.get(n_id)
            if group is None:
                group = {"n_identity_id": n_id, "items": []}
                by_n[n_id] = group
                groups.append(group)
            group["items"].append({"level": level, "row": row})
    return groups


def _identity_request(groups, root):
    request_groups = []
    item_index = {}
    file_ordinal = 0
    for group in groups:
        items = []
        for item in group["items"]:
            row = item["row"]
            item_id = (
                row["parent_action_id"] if item["level"] == "F" else
                row["child_action_id"])
            path = os.path.join(root, "item-%06d.spec.json" % file_ordinal)
            file_ordinal += 1
            if item_id in item_index:
                raise OwnCanonReferenceIndexRejected(
                    "identity batch action identity is ambiguous")
            with open(path, "xb") as handle:
                handle.write(row["raw"])
            items.append({
                "item_id": item_id, "level": item["level"],
                "spec_path": path})
            item_index[item_id] = item
        request_groups.append({
            "n_identity_id": group["n_identity_id"], "items": items})
    request = {
        "schema": IDENTITY_BATCH_REQUEST_SCHEMA,
        "n_groups": request_groups,
    }
    path = os.path.join(root, "identity-batch-request.json")
    with open(path, "xb") as handle:
        handle.write(_canonical_bytes(request))
    return path, request, item_index


def _validate_identity_batch_envelope(
        document, expected, expected_diagnostics):
    integer_diagnostics = (
        "n_domain_count", "orbit_context_construction_count",
        "fusion_identity_evaluation_count",
        "braided_identity_evaluation_count",
    )
    boolean_diagnostics = (
        "one_process_for_complete_batch", "n_context_reused_within_group",
        "local_category_algebra_recomputed",
        "pairwise_comparison_computed", "catalogue_loaded",
    )
    if (
            not isinstance(document, dict) or set(document) != {
                "schema", "item_ids", "item_count", "result_count",
                "results", "diagnostics"} or
            document["schema"] != IDENTITY_BATCH_SCHEMA or
            type(document["item_count"]) is not int or
            document["item_count"] < 0 or
            type(document["result_count"]) is not int or
            document["result_count"] < 0 or
            not isinstance(document["diagnostics"], dict) or
            any(type(document["diagnostics"].get(field)) is not int or
                document["diagnostics"][field] < 0
                for field in integer_diagnostics) or
            any(document["diagnostics"].get(field) is not
                expected_diagnostics[field] for field in boolean_diagnostics) or
            document["item_ids"] != [
                item_id for item_id, _level in expected] or
            document["item_count"] != len(expected) or
            document["result_count"] != len(expected) or
            not isinstance(document["results"], list) or
            len(document["results"]) != len(expected) or
            document["diagnostics"] != expected_diagnostics):
        raise OwnCanonReferenceIndexUnavailable(
            "the exact identity batch lost order, multiplicity, or topology")


def _materialize_julia_snapshot(snapshot, private_root):
    if (
            not isinstance(snapshot, dict) or
            set(snapshot) != {
                "selected_file_binding", "julia_runtime_files"}):
        raise OwnCanonReferenceIndexRejected(
            "identity execution lacks its selected-file snapshot")
    _validate_selected_file_snapshot(snapshot["selected_file_binding"])
    snapshot_root = os.path.join(private_root, "selected-file-snapshot")
    binding_by_file = {
        row["file"]: row
        for row in snapshot["selected_file_binding"]["files"]}
    seen = set()
    for relative, raw in snapshot["julia_runtime_files"]:
        binding = binding_by_file.get(relative)
        if (
                relative in seen or not isinstance(raw, bytes) or
                binding is None or binding["byte_length"] != len(raw) or
                binding["sha256"] != _sha256(raw)):
            raise OwnCanonReferenceIndexRejected(
                "captured Julia runtime file crossed its byte binding")
        seen.add(relative)
        path = os.path.abspath(os.path.join(
            snapshot_root, *relative.split("/")))
        if os.path.commonpath([snapshot_root, path]) != snapshot_root:
            raise OwnCanonReferenceIndexRejected(
                "captured Julia runtime file escaped its private root")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "xb") as handle:
            handle.write(raw)
    expected_runtime_files = {
        row["file"] for row in snapshot["selected_file_binding"]["files"]
        if row["file"].startswith("prototype/jl/")}
    expected_runtime_files.add(
        "prototype/identity_domain_registry_proposal.json")
    if seen != expected_runtime_files:
        raise OwnCanonReferenceIndexRejected(
            "captured Julia runtime file manifest changed")
    return (
        os.path.join(snapshot_root, *_IDENTITY_DRIVER_RELATIVE.split("/")),
        os.path.join(snapshot_root, "prototype", "jl"),
    )


def _run_identity_batch(groups, environment, selected_file_snapshot):
    clean = dict(os.environ if environment is None else environment)
    julia = clean.get("JULIA_BIN", "").strip()
    project = clean.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise OwnCanonReferenceIndexUnavailable(
            "the pinned Julia identity runtime is unavailable")
    configured_project = os.path.realpath(project)
    expected_project = os.path.realpath(os.path.join(_HERE, "jl"))
    if configured_project != expected_project:
        raise OwnCanonReferenceIndexUnavailable(
            "the configured Julia project is not the indexed repo project")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-own-canon-reference-index-") as temporary:
        private_root = os.path.realpath(temporary)
        snapshot_driver, snapshot_project = _materialize_julia_snapshot(
            selected_file_snapshot, private_root)
        request_path, request, item_index = _identity_request(
            groups, private_root)
        try:
            completed = subprocess.run(
                [
                    julia, "--startup-file=no", "--history-file=no",
                    "--project=" + snapshot_project, snapshot_driver,
                    request_path, private_root,
                ], cwd=private_root, env=clean, text=True, capture_output=True,
                check=False)
        except OSError as exc:
            raise OwnCanonReferenceIndexUnavailable(
                "the exact identity batch process could not start") from exc
    if completed.returncode != 0:
        detail = completed.stderr.strip().splitlines()
        suffix = ": " + detail[-1] if detail else ""
        raise OwnCanonReferenceIndexUnavailable(
            "the exact identity batch process did not close" + suffix)
    try:
        document = CI.loads_exact_json(completed.stdout)
    except (TypeError, ValueError) as exc:
        raise OwnCanonReferenceIndexUnavailable(
            "the exact identity batch emitted invalid JSON") from exc
    expected = [
        (item["item_id"], item["level"])
        for group in request["n_groups"] for item in group["items"]]
    f_count = sum(level == "F" for _item_id, level in expected)
    r_count = sum(level == "R" for _item_id, level in expected)
    expected_diagnostics = {
        "n_domain_count": len(groups),
        "orbit_context_construction_count": len(groups),
        "fusion_identity_evaluation_count": f_count,
        "braided_identity_evaluation_count": r_count,
        "one_process_for_complete_batch": True,
        "n_context_reused_within_group": True,
        "local_category_algebra_recomputed": False,
        "pairwise_comparison_computed": False,
        "catalogue_loaded": False,
    }
    _validate_identity_batch_envelope(
        document, expected, expected_diagnostics)
    kernels = {}
    for (item_id, level), result in zip(expected, document["results"]):
        if (
                not isinstance(result, dict) or
                set(result) != {"item_id", "level", "kernel"} or
                result["item_id"] != item_id or result["level"] != level):
            raise OwnCanonReferenceIndexUnavailable(
                "the exact identity batch result binding changed")
        source = item_index[item_id]["row"]
        if level == "F":
            _validate_f_kernel(result["kernel"], source["logical"]["F"])
        else:
            SURVIVOR._validate_kernel(
                result["kernel"], source["logical"]["R"])
        kernels[item_id] = _copy_exact(result["kernel"])
    return kernels, expected_diagnostics


def _execute(
        parents, children, verifier_session, environment,
        selected_file_snapshot):
    if type(verifier_session) is not CAMPAIGN.LocalVerificationCampaignSession:
        raise OwnCanonReferenceIndexRejected(
            "reference index requires one canonical verifier session")
    if (
            len({row["parent_action_id"] for row in parents}) !=
                len(parents) or
            len({row["child_action_id"] for row in children}) !=
                len(children)):
        raise OwnCanonReferenceIndexRejected(
            "reference action identity is ambiguous")
    parent_evidence = {
        row["parent_action_id"]: _base_parent(row) for row in parents}
    child_evidence = {
        row["child_action_id"]: _base_child(row) for row in children}
    exact_parents = [
        row for row in parents
        if row["planned_action"] == "CURRENT_C4_THEN_F_SP2"]
    exact_children = [
        row for row in children
        if row["planned_action"] == "CURRENT_C5_THEN_R_SP2"]
    parent_by_action = {row["parent_action_id"]: row for row in parents}
    children_by_parent = {}
    for row in exact_children:
        children_by_parent.setdefault(row["parent_action_id"], []).append(row)
    telemetry = {
        "verifier_session_count": 1,
        "c4_batch_request_count": 0,
        "c4_parent_item_count": len(exact_parents),
        "c5_batch_request_count": 0,
        "c5_child_item_count": 0,
        "c5_parent_load_count": 0,
        "parent_c4_rerun_per_child_count": 0,
        "identity_batch_request_count": 0,
        "identity_process_launch_attempt_count": 0,
        "identity_process_completed_count": 0,
        "identity_n_domain_count": 0,
        "identity_f_item_count": 0,
        "identity_r_item_count": 0,
    }
    if not exact_parents:
        return parent_evidence, child_evidence, telemetry
    telemetry["c4_batch_request_count"] = 1
    try:
        primary = verifier_session.execute_primary_batch([
            (row["reference"], row["raw"]) for row in exact_parents])
    except (
            CAMPAIGN.LocalVerificationCampaignUnavailable,
            OBJECT.ClosedObjectUnavailable, OSError):
        for row in exact_parents:
            item = parent_evidence[row["parent_action_id"]]
            item["execution_state"] = "C4_OPERATIONALLY_UNAVAILABLE"
            item["reference_disposition"] = OPERATIONAL
            item["reason_code"] = "CURRENT_C4_OPERATIONALLY_UNAVAILABLE"
        for row in exact_children:
            item = child_evidence[row["child_action_id"]]
            item["execution_state"] = "PARENT_C4_OPERATIONALLY_UNAVAILABLE"
            item["pair_disposition"] = OPERATIONAL
            item["reason_code"] = "PARENT_C4_OPERATIONALLY_UNAVAILABLE"
        return parent_evidence, child_evidence, telemetry
    except (
            CAMPAIGN.LocalVerificationCampaignRejected,
            OBJECT.ClosedObjectRejected):
        for row in exact_parents:
            item = parent_evidence[row["parent_action_id"]]
            item["execution_state"] = (
                "C4_REQUEST_OR_WORKER_PROTOCOL_UNAVAILABLE")
            item["reference_disposition"] = OPERATIONAL
            item["reason_code"] = (
                "CURRENT_C4_REQUEST_OR_WORKER_PROTOCOL_UNAVAILABLE")
        for row in exact_children:
            item = child_evidence[row["child_action_id"]]
            item["execution_state"] = (
                "PARENT_C4_REQUEST_OR_WORKER_PROTOCOL_UNAVAILABLE")
            item["pair_disposition"] = OPERATIONAL
            item["reason_code"] = (
                "PARENT_C4_REQUEST_OR_WORKER_PROTOCOL_UNAVAILABLE")
        return parent_evidence, child_evidence, telemetry
    if len(primary) != len(exact_parents):
        raise OwnCanonReferenceIndexRejected(
            "C4 batch lost an exact F-parent occurrence")

    proved_parents = []
    proved_children = []
    for source, execution in zip(exact_parents, primary):
        action_id = source["parent_action_id"]
        item = parent_evidence[action_id]
        receipt = _validate_receipt(execution, source, "F")
        item["fusion_receipt"] = _copy_exact(receipt)
        outcome = receipt["body"]["outcome"]
        if outcome != "PROVED":
            disposition, refutation = _outcome_disposition(outcome)
            item["execution_state"] = "C4_" + outcome
            item["reference_disposition"] = disposition
            item["reason_code"] = "CURRENT_C4_" + outcome
            item["scientific_refutation_established"] = refutation
            for child_source in children_by_parent.get(action_id, []):
                child_item = child_evidence[child_source["child_action_id"]]
                child_item["fusion_receipt"] = _copy_exact(receipt)
                child_item["execution_state"] = "PARENT_C4_" + outcome
                child_item["pair_disposition"] = disposition
                child_item["reason_code"] = "PARENT_C4_" + outcome
                child_item[
                    "scientific_pair_refutation_established"] = refutation
            continue
        item["execution_state"] = "C4_PROVED_F_SP2_PENDING"
        item["reference_disposition"] = TYPED_UNRESOLVED
        item["reason_code"] = "F_SP2_PENDING"
        proved_parents.append(source)
        child_sources = children_by_parent.get(action_id, [])
        if not child_sources:
            continue
        telemetry["c5_batch_request_count"] += 1
        telemetry["c5_parent_load_count"] += 1
        telemetry["c5_child_item_count"] += len(child_sources)
        for child_source in child_sources:
            child_evidence[child_source["child_action_id"]][
                "fusion_receipt"] = _copy_exact(receipt)
        try:
            child_executions = verifier_session.execute_braided_child_batch(
                execution,
                [(row["reference"], row["raw"]) for row in child_sources])
        except (
                CAMPAIGN.LocalVerificationCampaignUnavailable,
                OBJECT.ClosedObjectUnavailable,
                CHILD.BraidedChildUnavailable, OSError):
            for child_source in child_sources:
                child_item = child_evidence[child_source["child_action_id"]]
                child_item["execution_state"] = "C5_OPERATIONALLY_UNAVAILABLE"
                child_item["pair_disposition"] = OPERATIONAL
                child_item["reason_code"] = "CURRENT_C5_OPERATIONALLY_UNAVAILABLE"
            continue
        except (
                CAMPAIGN.LocalVerificationCampaignRejected,
                OBJECT.ClosedObjectRejected,
                CHILD.BraidedChildRejected):
            for child_source in child_sources:
                child_item = child_evidence[child_source["child_action_id"]]
                child_item["execution_state"] = (
                    "C5_REQUEST_OR_WORKER_PROTOCOL_UNAVAILABLE")
                child_item["pair_disposition"] = OPERATIONAL
                child_item["reason_code"] = (
                    "CURRENT_C5_REQUEST_OR_WORKER_PROTOCOL_UNAVAILABLE")
            continue
        if len(child_executions) != len(child_sources):
            raise OwnCanonReferenceIndexRejected(
                "C5 batch lost an R-child occurrence")
        for child_source, child_execution in zip(
                child_sources, child_executions):
            child_item = child_evidence[child_source["child_action_id"]]
            child_receipt = _validate_receipt(
                child_execution, child_source, "R", receipt)
            child_item["braided_receipt"] = _copy_exact(child_receipt)
            child_outcome = child_receipt["body"]["outcome"]
            if child_outcome != "PROVED":
                disposition, refutation = _outcome_disposition(child_outcome)
                child_item["execution_state"] = "C5_" + child_outcome
                child_item["pair_disposition"] = disposition
                child_item["reason_code"] = "CURRENT_C5_" + child_outcome
                child_item[
                    "scientific_pair_refutation_established"] = refutation
                continue
            child_item["execution_state"] = "C4_C5_PROVED_R_SP2_PENDING"
            child_item["pair_disposition"] = TYPED_UNRESOLVED
            child_item["reason_code"] = "R_SP2_PENDING"
            proved_children.append(child_source)

    identity_groups = _identity_groups(proved_parents, proved_children)
    if not identity_groups:
        return parent_evidence, child_evidence, telemetry
    telemetry["identity_batch_request_count"] = 1
    telemetry["identity_process_launch_attempt_count"] = 1
    telemetry["identity_n_domain_count"] = len(identity_groups)
    telemetry["identity_f_item_count"] = len(proved_parents)
    telemetry["identity_r_item_count"] = len(proved_children)
    try:
        kernels, _diagnostics = _run_identity_batch(
            identity_groups, environment, selected_file_snapshot)
    except OwnCanonReferenceIndexUnavailable:
        for source in proved_parents:
            item = parent_evidence[source["parent_action_id"]]
            item["execution_state"] = "C4_PROVED_F_SP2_OPERATIONAL"
            item["reference_disposition"] = OPERATIONAL
            item["reason_code"] = "F_SP2_OPERATIONALLY_UNAVAILABLE"
        for source in proved_children:
            item = child_evidence[source["child_action_id"]]
            item["execution_state"] = "C4_C5_PROVED_R_SP2_OPERATIONAL"
            item["pair_disposition"] = OPERATIONAL
            item["reason_code"] = "R_SP2_OPERATIONALLY_UNAVAILABLE"
        return parent_evidence, child_evidence, telemetry
    except OwnCanonReferenceIndexDisagreement:
        for source in proved_parents:
            item = parent_evidence[source["parent_action_id"]]
            item["execution_state"] = "F_SP2_COMPONENT_DISAGREEMENT"
            item["reference_disposition"] = OPERATIONAL
            item["reason_code"] = "F_SP2_COMPONENT_DISAGREEMENT"
        for source in proved_children:
            item = child_evidence[source["child_action_id"]]
            item["execution_state"] = "R_SP2_COMPONENT_DISAGREEMENT"
            item["pair_disposition"] = OPERATIONAL
            item["reason_code"] = "R_SP2_COMPONENT_DISAGREEMENT"
        return parent_evidence, child_evidence, telemetry
    telemetry["identity_process_completed_count"] = 1
    for source in proved_parents:
        item = parent_evidence[source["parent_action_id"]]
        kernel = kernels[source["parent_action_id"]]
        item["identity_kernel"] = kernel
        item["semantic_subject"] = _copy_exact(kernel["semantic_subject"])
        item["execution_state"] = "C4_AND_F_SP2_PROVED"
        item["reference_disposition"] = EXACT_SUPPORTED
        item["reason_code"] = "CURRENT_C4_AND_F_SP2_PROVED"
    for source in proved_children:
        item = child_evidence[source["child_action_id"]]
        kernel = kernels[source["child_action_id"]]
        item["identity_kernel"] = kernel
        item["fusion_semantic_parent"] = _copy_exact(
            kernel["fusion_semantic_parent"])
        item["semantic_subject"] = _copy_exact(kernel["semantic_subject"])
        item["execution_state"] = "C4_C5_AND_R_SP2_PROVED"
        item["pair_disposition"] = EXACT_SUPPORTED
        item["reason_code"] = "CURRENT_C4_C5_AND_R_SP2_PROVED"
    return parent_evidence, child_evidence, telemetry


def _identity_buckets(rows, disposition_field, action_id_field):
    buckets = []
    for row in rows:
        if row[disposition_field] != EXACT_SUPPORTED:
            continue
        subject = row["semantic_subject"]
        bucket = None
        for candidate in buckets:
            if (
                    candidate["semantic_subject"]["id"] == subject["id"] and
                    CI.compare_identity_for_write(
                        candidate["semantic_subject"], subject)):
                bucket = candidate
                break
        if bucket is None:
            bucket = {
                "identity_id": subject["id"],
                "semantic_subject": _copy_exact(subject),
                "occurrence_action_ids": [],
            }
            buckets.append(bucket)
        bucket["occurrence_action_ids"].append(row[action_id_field])
    return buckets


def _index_id(body):
    return "own-canon-reference-index-sha256:" + _sha256(
        b"autoTQFT\0own-canon-scalar-reference-index@v2\0" +
        _canonical_bytes(body))


def _build_document(
        plan, parents, children, parent_evidence, child_evidence, telemetry,
        selected_file_binding, *, live_source_revalidated_at_build_start):
    if live_source_revalidated_at_build_start is not True:
        raise OwnCanonReferenceIndexRejected(
            "reference-index result lacks build-start source revalidation")
    _validate_selected_file_snapshot(selected_file_binding)
    parent_rows = [
        parent_evidence[row["parent_action_id"]] for row in parents]
    child_rows = [
        child_evidence[row["child_action_id"]] for row in children]
    parent_counts = {
        disposition: sum(
            row["reference_disposition"] == disposition
            for row in parent_rows)
        for disposition in DISPOSITIONS}
    child_counts = {
        disposition: sum(
            row["pair_disposition"] == disposition for row in child_rows)
        for disposition in DISPOSITIONS}
    body = {
        "authority": AUTHORITY,
        "scope": (
            "complete_kb_entry_v2_f_r_record_actions_as_of_immutable_"
            "plan_snapshot"),
        "source_scope_temporality": (
            "immutable_plan_snapshot_revalidated_live_at_build_start"),
        "live_source_revalidated_at_build_start": True,
        "live_source_continuously_monitored_during_execution": False,
        "live_source_revalidated_at_build_end": False,
        "plan_id": plan.document["plan_id"],
        "complete_occurrence_membership_sha256": plan.document["body"][
            "complete_occurrence_membership_sha256"],
        "object_tree_membership_sha256": plan.document["body"][
            "object_tree_membership_sha256"],
        "selected_file_snapshot": _copy_exact(selected_file_binding),
        "selected_file_snapshot_captured_before_execution": True,
        "python_loaded_code_equals_selected_file_snapshot_claimed": False,
        "single_commit_or_coherent_repository_snapshot_claimed": False,
        "julia_identity_repo_sources_read_from_captured_snapshot": True,
        "c4_c5_worker_receipts_retain_own_runtime_bindings": True,
        "source_record_counts": _copy_exact(
            plan.document["body"]["record_counts"]),
        "parent_disposition_counts": parent_counts,
        "child_disposition_counts": child_counts,
        "parent_actions": parent_rows,
        "child_actions": child_rows,
        "source_negative_assertions": _copy_exact(
            plan.document["body"]["source_negative_assertions"]),
        "positive_witness_occurrences": _copy_exact(
            plan.document["body"]["positive_witness_occurrences"]),
        "fusion_identity_buckets": _identity_buckets(
            parent_rows, "reference_disposition", "parent_action_id"),
        "braided_identity_buckets": _identity_buckets(
            child_rows, "pair_disposition", "child_action_id"),
        "execution_topology": telemetry,
        "source_authentication_execution_and_disposition_separated": True,
        "identity_buckets_retain_all_occurrences": True,
        "missing_r_child_implies_no_braiding": False,
        "current_v2_record_membership_completely_partitioned": True,
        "all_current_v2_f_r_actions_terminally_typed": True,
        "persistent_artifact_emitted": False,
        **{field: False for field in _FALSE_FIELDS},
    }
    return {"schema": INDEX_SCHEMA, "index_id": _index_id(body), "body": body}


def _validate_exact_r_parent_join(row, parent_row):
    if (
            parent_row is None or
            parent_row["reference_disposition"] != EXACT_SUPPORTED or
            row["fusion_semantic_parent"] != parent_row["semantic_subject"] or
            not CI.compare_identity_for_write(
                row["fusion_semantic_parent"],
                parent_row["semantic_subject"])):
        raise OwnCanonReferenceIndexRejected(
            "exact-supported R child changed its F-SP2 parent join")


def _validate_index_document(
        document, plan=None, *, _already_validated_sources=None,
        _already_validated_selected_file_binding=None):
    if (
            not isinstance(document, dict) or
            set(document) != {"schema", "index_id", "body"} or
            document.get("schema") != INDEX_SCHEMA or
            document.get("index_id") != _index_id(document.get("body"))):
        raise OwnCanonReferenceIndexRejected(
            "reference-index result envelope changed")
    body = document["body"]
    expected_fields = {
        "authority", "scope", "source_scope_temporality",
        "live_source_revalidated_at_build_start",
        "live_source_continuously_monitored_during_execution",
        "live_source_revalidated_at_build_end", "plan_id",
        "complete_occurrence_membership_sha256",
        "object_tree_membership_sha256",
        "selected_file_snapshot",
        "selected_file_snapshot_captured_before_execution",
        "python_loaded_code_equals_selected_file_snapshot_claimed",
        "single_commit_or_coherent_repository_snapshot_claimed",
        "julia_identity_repo_sources_read_from_captured_snapshot",
        "c4_c5_worker_receipts_retain_own_runtime_bindings",
        "source_record_counts",
        "parent_disposition_counts", "child_disposition_counts",
        "parent_actions", "child_actions", "source_negative_assertions",
        "positive_witness_occurrences",
        "fusion_identity_buckets", "braided_identity_buckets",
        "execution_topology",
        "source_authentication_execution_and_disposition_separated",
        "identity_buckets_retain_all_occurrences",
        "missing_r_child_implies_no_braiding",
        "current_v2_record_membership_completely_partitioned",
        "all_current_v2_f_r_actions_terminally_typed",
        "persistent_artifact_emitted", *_FALSE_FIELDS,
    }
    if (
            not isinstance(body, dict) or set(body) != expected_fields or
            body["authority"] != AUTHORITY or
            body["scope"] != (
                "complete_kb_entry_v2_f_r_record_actions_as_of_immutable_"
                "plan_snapshot") or
            body["source_scope_temporality"] !=
                "immutable_plan_snapshot_revalidated_live_at_build_start" or
            body["live_source_revalidated_at_build_start"] is not True or
            body["live_source_continuously_monitored_during_execution"] is not
                False or
            body["live_source_revalidated_at_build_end"] is not False or
            body["selected_file_snapshot_captured_before_execution"] is not
                True or
            body[
                "python_loaded_code_equals_selected_file_snapshot_claimed"] is
                not False or
            body["single_commit_or_coherent_repository_snapshot_claimed"] is
                not False or
            body[
                "julia_identity_repo_sources_read_from_captured_snapshot"] is
                not True or
            body["c4_c5_worker_receipts_retain_own_runtime_bindings"] is not
                True or
            any(body[field] is not True for field in (
                "source_authentication_execution_and_disposition_separated",
                "identity_buckets_retain_all_occurrences",
                "current_v2_record_membership_completely_partitioned",
                "all_current_v2_f_r_actions_terminally_typed")) or
            body["missing_r_child_implies_no_braiding"] is not False or
            body["persistent_artifact_emitted"] is not False or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise OwnCanonReferenceIndexRejected(
            "reference-index result crossed its candidate authority")
    _validate_selected_file_snapshot(body["selected_file_snapshot"])
    if (
            _already_validated_selected_file_binding is not None and
            body["selected_file_snapshot"] !=
                _already_validated_selected_file_binding):
        raise OwnCanonReferenceIndexRejected(
            "reference-index result changed its selected-file snapshot")
    if plan is None:
        plan = plan_current_reference_index()
    if _already_validated_sources is None:
        parents, children = _validate_live_plan(plan)
    else:
        if (
                type(plan) is not OwnCanonReferenceIndexPlan or
                not isinstance(_already_validated_sources, tuple) or
                len(_already_validated_sources) != 2):
            raise OwnCanonReferenceIndexRejected(
                "prevalidated index sources crossed their live-plan scope")
        parents, children = _already_validated_sources
    plan_body = plan.document["body"]
    if (
            body["plan_id"] != plan.document["plan_id"] or
            body["complete_occurrence_membership_sha256"] !=
                plan_body["complete_occurrence_membership_sha256"] or
            body["object_tree_membership_sha256"] !=
                plan_body["object_tree_membership_sha256"] or
            body["source_record_counts"] != plan_body["record_counts"] or
            body["source_negative_assertions"] !=
                plan_body["source_negative_assertions"] or
            body["positive_witness_occurrences"] !=
                plan_body["positive_witness_occurrences"] or
            len(body["parent_actions"]) != len(parents) or
            len(body["child_actions"]) != len(children)):
        raise OwnCanonReferenceIndexRejected(
            "reference-index result lost complete current-v2 membership")
    parent_by_id = {}
    for source, row in zip(parents, body["parent_actions"]):
        expected_base = _base_parent(source)
        if not isinstance(row, dict) or set(row) != set(expected_base):
            raise OwnCanonReferenceIndexRejected(
                "parent action evidence fields changed")
        for field in (
                "parent_ordinal", "parent_action_id", "source_f_entry",
                "source_authentication_state", "source_semantics_state",
                "declared_r_child_occurrence_count", "r_child_source_state",
                "fusion_spec_reference", "missing_r_child_negative_inference"):
            if row.get(field) != expected_base[field]:
                raise OwnCanonReferenceIndexRejected(
                    "parent action lost source/authentication state")
        if row.get("reference_disposition") not in DISPOSITIONS:
            raise OwnCanonReferenceIndexRejected(
                "parent reference disposition is unknown")
        if (
                row["reference_disposition"] != EXACT_SUPPORTED and
                any(row[field] is not None for field in (
                    "identity_kernel", "semantic_subject"))):
            raise OwnCanonReferenceIndexRejected(
                "non-supported F action retained impossible SP2 evidence")
        if not isinstance(row.get("execution_state"), str):
            raise OwnCanonReferenceIndexRejected(
                "parent execution state is absent")
        if not isinstance(row["scientific_refutation_established"], bool):
            raise OwnCanonReferenceIndexRejected(
                "parent scientific-refutation state is untyped")
        fusion_outcome = None
        if row["fusion_receipt"] is not None:
            fusion_outcome = _validate_bound_receipt(
                row["fusion_receipt"], source["reference"], "F")
        if source["planned_action"] != "CURRENT_C4_THEN_F_SP2":
            if row != expected_base:
                raise OwnCanonReferenceIndexRejected(
                    "source-terminal parent acquired execution evidence")
        elif fusion_outcome is None:
            allowed = {
                "C4_OPERATIONALLY_UNAVAILABLE": (
                    OPERATIONAL, "CURRENT_C4_OPERATIONALLY_UNAVAILABLE"),
                "C4_REQUEST_OR_WORKER_PROTOCOL_UNAVAILABLE": (
                    OPERATIONAL,
                    "CURRENT_C4_REQUEST_OR_WORKER_PROTOCOL_UNAVAILABLE"),
            }
            expected = allowed.get(row["execution_state"])
            if (
                    expected is None or
                    (row["reference_disposition"], row["reason_code"]) !=
                        expected or
                    row["scientific_refutation_established"] is not False):
                raise OwnCanonReferenceIndexRejected(
                    "receipt-free F execution state changed")
        elif fusion_outcome != "PROVED":
            disposition, refutation = _outcome_disposition(fusion_outcome)
            if (
                    row["execution_state"] != "C4_" + fusion_outcome or
                    row["reference_disposition"] != disposition or
                    row["reason_code"] != "CURRENT_C4_" + fusion_outcome or
                    row["scientific_refutation_established"] is not
                        refutation):
                raise OwnCanonReferenceIndexRejected(
                    "nonpositive C4 outcome changed disposition")
        elif row["reference_disposition"] == EXACT_SUPPORTED:
            if (
                    row["execution_state"] != "C4_AND_F_SP2_PROVED" or
                    row["reason_code"] !=
                        "CURRENT_C4_AND_F_SP2_PROVED" or
                    row["scientific_refutation_established"] is not False):
                raise OwnCanonReferenceIndexRejected(
                    "exact-supported F parent changed terminal state")
            _validate_f_kernel(row["identity_kernel"], source["logical"]["F"])
            if row["semantic_subject"] != row["identity_kernel"][
                    "semantic_subject"]:
                raise OwnCanonReferenceIndexRejected(
                    "exact-supported F parent changed its SP2")
        else:
            allowed = {
                "C4_PROVED_F_SP2_OPERATIONAL": (
                    OPERATIONAL, "F_SP2_OPERATIONALLY_UNAVAILABLE"),
                "F_SP2_COMPONENT_DISAGREEMENT": (
                    OPERATIONAL, "F_SP2_COMPONENT_DISAGREEMENT"),
            }
            expected = allowed.get(row["execution_state"])
            if (
                    expected is None or
                    (row["reference_disposition"], row["reason_code"]) !=
                        expected or
                    row["scientific_refutation_established"] is not False or
                    any(row[field] is not None for field in (
                        "identity_kernel", "semantic_subject"))):
                raise OwnCanonReferenceIndexRejected(
                    "non-supported proved F parent changed terminal state")
        if row["parent_action_id"] in parent_by_id:
            raise OwnCanonReferenceIndexRejected(
                "parent action identity is ambiguous")
        parent_by_id[row["parent_action_id"]] = row
    for source, row in zip(children, body["child_actions"]):
        expected_base = _base_child(source)
        if not isinstance(row, dict) or set(row) != set(expected_base):
            raise OwnCanonReferenceIndexRejected(
                "child action evidence fields changed")
        for field in (
                "child_ordinal", "child_action_id", "pair_occurrence_id",
                "parent_action_id", "source_f_entry", "source_r_entry",
                "source_authentication_state", "source_semantics_state",
                "braided_spec_reference"):
            if row.get(field) != expected_base[field]:
                raise OwnCanonReferenceIndexRejected(
                    "child action lost source/authentication/parent state")
        if row.get("pair_disposition") not in DISPOSITIONS:
            raise OwnCanonReferenceIndexRejected(
                "child pair disposition is unknown")
        if (
                row["pair_disposition"] != EXACT_SUPPORTED and
                any(row[field] is not None for field in (
                    "identity_kernel", "fusion_semantic_parent",
                    "semantic_subject"))):
            raise OwnCanonReferenceIndexRejected(
                "non-supported R action retained impossible SP2 evidence")
        if not isinstance(row.get("execution_state"), str):
            raise OwnCanonReferenceIndexRejected(
                "child execution state is absent")
        if not isinstance(
                row["scientific_pair_refutation_established"], bool):
            raise OwnCanonReferenceIndexRejected(
                "pair scientific-refutation state is untyped")
        parent_row = parent_by_id.get(row["parent_action_id"])
        fusion_outcome = braided_outcome = None
        if row["fusion_receipt"] is not None:
            if source["parent"] is None:
                raise OwnCanonReferenceIndexRejected(
                    "child receipt lacks one unambiguous F parent")
            fusion_outcome = _validate_bound_receipt(
                row["fusion_receipt"], source["parent"]["reference"], "F")
            if (
                    parent_row is None or
                    row["fusion_receipt"] != parent_row["fusion_receipt"]):
                raise OwnCanonReferenceIndexRejected(
                    "child C4 evidence crossed its parent action")
        if row["braided_receipt"] is not None:
            if row["fusion_receipt"] is None:
                raise OwnCanonReferenceIndexRejected(
                    "child C5 evidence lacks C4 lineage")
            braided_outcome = _validate_bound_receipt(
                row["braided_receipt"], source["reference"], "R",
                row["fusion_receipt"])
        if source["planned_action"] != "CURRENT_C5_THEN_R_SP2":
            if row != expected_base:
                raise OwnCanonReferenceIndexRejected(
                    "source-terminal child acquired execution evidence")
        elif fusion_outcome is None:
            allowed = {
                "PARENT_C4_OPERATIONALLY_UNAVAILABLE": (
                    OPERATIONAL, "PARENT_C4_OPERATIONALLY_UNAVAILABLE"),
                "PARENT_C4_REQUEST_OR_WORKER_PROTOCOL_UNAVAILABLE": (
                    OPERATIONAL,
                    "PARENT_C4_REQUEST_OR_WORKER_PROTOCOL_UNAVAILABLE"),
            }
            expected = allowed.get(row["execution_state"])
            if (
                    expected is None or
                    (row["pair_disposition"], row["reason_code"]) !=
                        expected or
                    row["scientific_pair_refutation_established"] is not
                        False):
                raise OwnCanonReferenceIndexRejected(
                    "receipt-free child execution state changed")
        elif fusion_outcome != "PROVED":
            disposition, refutation = _outcome_disposition(fusion_outcome)
            if (
                    braided_outcome is not None or
                    row["execution_state"] !=
                        "PARENT_C4_" + fusion_outcome or
                    row["pair_disposition"] != disposition or
                    row["reason_code"] != "PARENT_C4_" + fusion_outcome or
                    row["scientific_pair_refutation_established"] is not
                        refutation):
                raise OwnCanonReferenceIndexRejected(
                    "nonpositive parent C4 changed pair disposition")
        elif braided_outcome is None:
            allowed = {
                "C5_OPERATIONALLY_UNAVAILABLE": (
                    OPERATIONAL, "CURRENT_C5_OPERATIONALLY_UNAVAILABLE"),
                "C5_REQUEST_OR_WORKER_PROTOCOL_UNAVAILABLE": (
                    OPERATIONAL,
                    "CURRENT_C5_REQUEST_OR_WORKER_PROTOCOL_UNAVAILABLE"),
            }
            expected = allowed.get(row["execution_state"])
            if (
                    expected is None or
                    (row["pair_disposition"], row["reason_code"]) !=
                        expected or
                    row["scientific_pair_refutation_established"] is not
                        False):
                raise OwnCanonReferenceIndexRejected(
                    "receipt-free C5 execution state changed")
        elif braided_outcome != "PROVED":
            disposition, refutation = _outcome_disposition(braided_outcome)
            if (
                    row["execution_state"] != "C5_" + braided_outcome or
                    row["pair_disposition"] != disposition or
                    row["reason_code"] != "CURRENT_C5_" + braided_outcome or
                    row["scientific_pair_refutation_established"] is not
                        refutation):
                raise OwnCanonReferenceIndexRejected(
                    "nonpositive C5 outcome changed pair disposition")
        elif row["pair_disposition"] == EXACT_SUPPORTED:
            if (
                    row["execution_state"] !=
                        "C4_C5_AND_R_SP2_PROVED" or
                    row["reason_code"] !=
                        "CURRENT_C4_C5_AND_R_SP2_PROVED" or
                    row["scientific_pair_refutation_established"] is not
                        False):
                raise OwnCanonReferenceIndexRejected(
                    "exact-supported R child changed terminal state")
            SURVIVOR._validate_kernel(
                row["identity_kernel"], source["logical"]["R"])
            if (
                    row["fusion_semantic_parent"] != row[
                        "identity_kernel"]["fusion_semantic_parent"] or
                    row["semantic_subject"] != row[
                        "identity_kernel"]["semantic_subject"]):
                raise OwnCanonReferenceIndexRejected(
                    "exact-supported R child changed its SP2")
            _validate_exact_r_parent_join(row, parent_row)
        else:
            allowed = {
                "C4_C5_PROVED_R_SP2_OPERATIONAL": (
                    OPERATIONAL, "R_SP2_OPERATIONALLY_UNAVAILABLE"),
                "R_SP2_COMPONENT_DISAGREEMENT": (
                    OPERATIONAL, "R_SP2_COMPONENT_DISAGREEMENT"),
            }
            expected = allowed.get(row["execution_state"])
            if (
                    expected is None or
                    (row["pair_disposition"], row["reason_code"]) !=
                        expected or
                    row["scientific_pair_refutation_established"] is not
                        False or
                    any(row[field] is not None for field in (
                        "identity_kernel", "fusion_semantic_parent",
                        "semantic_subject"))):
                raise OwnCanonReferenceIndexRejected(
                    "non-supported proved R child changed terminal state")
    expected_parent_counts = {
        disposition: sum(
            row["reference_disposition"] == disposition
            for row in body["parent_actions"])
        for disposition in DISPOSITIONS}
    expected_child_counts = {
        disposition: sum(
            row["pair_disposition"] == disposition
            for row in body["child_actions"])
        for disposition in DISPOSITIONS}
    if (
            not isinstance(body["parent_disposition_counts"], dict) or
            set(body["parent_disposition_counts"]) != set(DISPOSITIONS) or
            any(type(value) is not int or value < 0
                for value in body["parent_disposition_counts"].values()) or
            not isinstance(body["child_disposition_counts"], dict) or
            set(body["child_disposition_counts"]) != set(DISPOSITIONS) or
            any(type(value) is not int or value < 0
                for value in body["child_disposition_counts"].values()) or
            body["parent_disposition_counts"] != expected_parent_counts or
            body["child_disposition_counts"] != expected_child_counts or
            body["fusion_identity_buckets"] != _identity_buckets(
                body["parent_actions"], "reference_disposition",
                "parent_action_id") or
            body["braided_identity_buckets"] != _identity_buckets(
                body["child_actions"], "pair_disposition",
                "child_action_id")):
        raise OwnCanonReferenceIndexRejected(
            "reference-index counts or occurrence buckets changed")
    topology = body["execution_topology"]
    expected_topology_fields = {
        "verifier_session_count", "c4_batch_request_count",
        "c4_parent_item_count", "c5_batch_request_count",
        "c5_child_item_count", "c5_parent_load_count",
        "parent_c4_rerun_per_child_count", "identity_batch_request_count",
        "identity_process_launch_attempt_count",
        "identity_process_completed_count", "identity_n_domain_count",
        "identity_f_item_count", "identity_r_item_count",
    }
    exact_parent_count = plan_body["parent_route_counts"][
        "EXACT_ROUTE_PENDING"]
    c5_attempted_rows = [
        row for row in body["child_actions"]
        if row["fusion_receipt"] is not None and
        row["fusion_receipt"]["body"]["outcome"] == "PROVED"]
    c5_parent_ids = {
        row["parent_action_id"] for row in c5_attempted_rows}
    identity_parent_ids = {
        row["parent_action_id"] for row in body["parent_actions"]
        if row["fusion_receipt"] is not None and
        row["fusion_receipt"]["body"]["outcome"] == "PROVED"}
    identity_child_count = sum(
        row["braided_receipt"] is not None and
        row["braided_receipt"]["body"]["outcome"] == "PROVED"
        for row in body["child_actions"])
    source_parent_by_action = {
        row["parent_action_id"]: row for row in parents}
    identity_n_ids = {
        source_parent_by_action[action_id]["logical"]["N"]["id"]
        for action_id in identity_parent_ids}
    identity_requested = 1 if identity_parent_ids else 0
    identity_completed = 1 if any(
        row["reference_disposition"] == EXACT_SUPPORTED
        for row in body["parent_actions"]) else 0
    if (
            not isinstance(topology, dict) or
            set(topology) != expected_topology_fields or
            topology["verifier_session_count"] != 1 or
            topology["c4_batch_request_count"] != (1 if exact_parent_count else 0) or
            topology["c4_parent_item_count"] != exact_parent_count or
            topology["parent_c4_rerun_per_child_count"] != 0 or
            topology["c5_batch_request_count"] != len(c5_parent_ids) or
            topology["c5_parent_load_count"] != len(c5_parent_ids) or
            topology["c5_child_item_count"] != len(c5_attempted_rows) or
            topology["identity_batch_request_count"] !=
                identity_requested or
            topology["identity_process_launch_attempt_count"] !=
                identity_requested or
            topology["identity_process_completed_count"] !=
                identity_completed or
            topology["identity_n_domain_count"] != len(identity_n_ids) or
            topology["identity_f_item_count"] != len(identity_parent_ids) or
            topology["identity_r_item_count"] != identity_child_count or
            any(
                isinstance(value, bool) or not isinstance(value, int) or value < 0
                for value in topology.values())):
        raise OwnCanonReferenceIndexRejected(
            "reference-index execution topology changed")
    return document


class OwnCanonReferenceIndex:
    """Immutable process-local F/R index for one current-v2 plan snapshot."""

    __slots__ = ("_raw", "_fusion_lookup", "_braided_lookup")

    def __init__(self, document, *, _factory_token=None):
        if _factory_token is not _INDEX_FACTORY:
            raise OwnCanonReferenceIndexRejected(
                "reference index lacks its exact factory")
        object.__setattr__(self, "_raw", _canonical_bytes(document))
        body = document["body"]
        object.__setattr__(self, "_fusion_lookup", _exact_lookup_cache(
            body["parent_actions"], "reference_disposition"))
        object.__setattr__(self, "_braided_lookup", _exact_lookup_cache(
            body["child_actions"], "pair_disposition"))

    def __setattr__(self, _name, _value):
        raise AttributeError("reference indexes are immutable")

    def __reduce__(self):
        raise TypeError("reference indexes are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("reference indexes are process-local")

    @property
    def document(self):
        return CI.loads_exact_json(self._raw.decode("utf-8"))

    def lookup_exact_identity(self, identity, *, level="R"):
        """Return every equal occurrence; an empty result is not novelty."""
        if level not in {"F", "R"}:
            raise OwnCanonReferenceIndexRejected(
                "reference lookup level is unsupported")
        try:
            K2.validate_spine_identity(identity, expected_level=level)
        except (KeyError, TypeError, ValueError) as exc:
            raise OwnCanonReferenceIndexRejected(
                "reference lookup requires one exact SP2 identity") from exc
        cache = self._fusion_lookup if level == "F" else self._braided_lookup
        matches = []
        for raw in cache.get(identity["id"], ()):
            row = CI.loads_exact_json(raw.decode("utf-8"))
            subject = row["semantic_subject"]
            if (
                    CI.compare_identity_for_write(subject, identity)):
                matches.append(_copy_exact(row))
        return tuple(matches)


_INDEX_FACTORY = object()


def _exact_lookup_cache(rows, disposition_field):
    """Build an immutable identity-id index with ordered occurrence values."""
    buckets = {}
    for row in rows:
        if row[disposition_field] != EXACT_SUPPORTED:
            continue
        subject = row["semantic_subject"]
        buckets.setdefault(subject["id"], []).append(_canonical_bytes(row))
    return types.MappingProxyType({
        identity_id: tuple(occurrences)
        for identity_id, occurrences in buckets.items()
    })


def build_current_reference_index(plan, verifier_session, *, environment=None):
    """Execute every supported action through one already-open session."""
    parents, children = _validate_live_plan(plan)
    selected_file_snapshot = _capture_selected_file_snapshot()
    parent_evidence, child_evidence, telemetry = _execute(
        parents, children, verifier_session, environment,
        selected_file_snapshot)
    document = _build_document(
        plan, parents, children, parent_evidence, child_evidence, telemetry,
        selected_file_snapshot["selected_file_binding"],
        live_source_revalidated_at_build_start=True)
    _validate_index_document(
        document, plan, _already_validated_sources=(parents, children),
        _already_validated_selected_file_binding=
            selected_file_snapshot["selected_file_binding"])
    return OwnCanonReferenceIndex(document, _factory_token=_INDEX_FACTORY)


def differential_braided_batch_against_singletons(
        index, plan, *, environment=None):
    """One-time requalification: compare every supported R batch result to
    the pre-existing singleton SP2 kernel without rerunning C4/C5.
    """
    if type(index) is not OwnCanonReferenceIndex:
        raise OwnCanonReferenceIndexRejected(
            "batch differential requires one live reference index")
    document = index.document
    parents, children = _validate_live_plan(plan)
    _validate_index_document(
        document, plan, _already_validated_sources=(parents, children))
    source_by_action = {row["child_action_id"]: row for row in children}
    checked = []
    for row in document["body"]["child_actions"]:
        if row["pair_disposition"] != EXACT_SUPPORTED:
            continue
        source = source_by_action[row["child_action_id"]]
        singleton = SURVIVOR._run_kernel(source["raw"], environment)
        SURVIVOR._validate_kernel(singleton, source["logical"]["R"])
        if singleton != row["identity_kernel"]:
            raise OwnCanonReferenceIndexDisagreement(
                "batched R-SP2 differs from singleton semantics")
        checked.append(row["child_action_id"])
    return {
        "schema": "own-canon-r-sp2-batch-singleton-differential@v1-candidate",
        "checked_child_action_ids": checked,
        "checked_occurrence_count": len(checked),
        "all_supported_braided_occurrences_checked": (
            len(checked) == document["body"]["child_disposition_counts"][
                EXACT_SUPPORTED]),
        "c4_rerun_count": 0,
        "c5_rerun_count": 0,
        "production_hot_path_authority": False,
        "novelty_authority": False,
        "release_authority": False,
        "product_authority": False,
    }
