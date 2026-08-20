"""Fresh-process exact-byte replay for runtime-bound CR-1 closures.

The parent sends only canonical manifest bytes and exact artifact bytes.  A new
Python interpreter resolves the fixed profile compiler through the effective
component contract, rebuilds no category data, and returns exact snapshots of
the receipt projection.  This is a no-parent-cache differential, not an
independent mathematical implementation or scientific verdict.
"""

import base64
import binascii
from contextlib import contextmanager
import hashlib
import json
from functools import lru_cache
import os
import subprocess
import sys

import jsonschema

import atlas_cr1_runtime_contract_current_candidate as RUNTIME
import atlas_validator_component_current_candidate as COMPONENTS
import atlas_validator_component_current_runtime as CALLBACKS
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_braided_child_executor as CHILD
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1
import solver_verifier_object_executor as OBJECT
import solver_verifier_proposal_adapters as PROPOSAL


REQUEST_SCHEMA = (
    "closed-artifact-fresh-process-replay-request@v1-candidate")
RECEIPT_SCHEMA = (
    "closed-artifact-fresh-process-replay-receipt@v1-candidate")
REQUEST_AUTHORITY = "transport_only_no_verdict_no_writer"
RECEIPT_AUTHORITY = "fresh_process_resolution_only_no_independent_evidence"
_REQUEST_PREFIX = "closed-artifact-fresh-process-request-sha256-"
_REQUEST_TAG = "autotqft-closed-artifact-fresh-process-request@v1"
_REPLAY_PREFIX = "closed-artifact-fresh-process-replay-sha256-"
_REPLAY_TAG = "autotqft-closed-artifact-fresh-process-replay@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REQUEST_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "closed_artifact_fresh_process_replay_request_v1_candidate.schema.json")
_RECEIPT_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "closed_artifact_fresh_process_replay_receipt_v1_candidate.schema.json")

_ROUTES = {
    "scalar_category": {
        "runtime_root_schema": CR1.RUNTIME_BOUND_CHAIN_SCHEMA,
        "legacy_root_schema": CR1.CHAIN_SCHEMA,
        "receipt_roles": ("braided_child", "fusion_parent"),
    },
    "a1_symmetry": {
        "runtime_root_schema": CR1.RUNTIME_BOUND_SYMMETRY_SCHEMA,
        "legacy_root_schema": CR1.SYMMETRY_ROOT_SCHEMA,
        "receipt_roles": ("symmetry_braided",),
    },
}


class FreshProcessReplayRejected(ValueError):
    """The fresh-process transport or replay binding is inconsistent."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _encode(raw):
    if not isinstance(raw, bytes):
        raise FreshProcessReplayRejected("replay payload is not exact bytes")
    return base64.b64encode(raw).decode("ascii")


def _decode(value, label):
    if not isinstance(value, str):
        raise FreshProcessReplayRejected(label + " is not base64 text")
    try:
        raw = base64.b64decode(value.encode("ascii"), validate=True)
    except (UnicodeEncodeError, binascii.Error) as exc:
        raise FreshProcessReplayRejected(
            label + " is not strict base64") from exc
    if _encode(raw) != value:
        raise FreshProcessReplayRejected(label + " is not canonical base64")
    return raw


@lru_cache(maxsize=2)
def _load_schema(path):
    with open(path, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    return schema


def _request_id(body):
    return _REQUEST_PREFIX + _sha256(CI.canonical_bytes([
        _REQUEST_TAG, body]))


def _replay_id(body):
    return _REPLAY_PREFIX + _sha256(CI.canonical_bytes([
        _REPLAY_TAG, body]))


def _manifest_context(case):
    manifest_raw = _decode(case["manifest_base64"], "manifest")
    manifest = CLOSURE.loads_exact_closure_manifest(manifest_raw)
    if manifest["manifest_id"] != case["case_id"]:
        raise FreshProcessReplayRejected(
            "fresh-process case ID differs from its manifest")
    if len(manifest["body"]["roots"]) != 1:
        raise FreshProcessReplayRejected(
            "fresh-process replay requires one assembly root per case")
    references = {
        row["artifact_id"]: row for row in manifest["body"]["artifact_index"]}
    assignment_rows = case["assignments"]
    assignment_ids = [row["artifact_id"] for row in assignment_rows]
    if assignment_ids != sorted(assignment_ids):
        raise FreshProcessReplayRejected(
            "fresh-process assignments are not in canonical order")
    if len(assignment_ids) != len(set(assignment_ids)):
        raise FreshProcessReplayRejected(
            "fresh-process assignments repeat an artifact")
    if set(assignment_ids) != set(references):
        raise FreshProcessReplayRejected(
            "fresh-process assignments do not close the manifest")
    raw_by_id = {}
    for row in assignment_rows:
        artifact_id = row["artifact_id"]
        reference = references[artifact_id]
        raw = _decode(row["raw_base64"], "artifact " + artifact_id)
        CLOSURE._validate_reference(reference)
        if (
                reference["byte_count"] != len(raw) or
                reference["sha256"] != _sha256(raw)):
            raise FreshProcessReplayRejected(
                "fresh-process assignment differs from its reference")
        raw_by_id[artifact_id] = raw
    root_id = manifest["body"]["roots"][0]
    if references[root_id]["artifact_schema"] != CR1.RECEIPT_ASSEMBLY_SCHEMA:
        raise FreshProcessReplayRejected(
            "fresh-process case root is not receipt assembly")
    return {
        "case": case,
        "manifest": manifest,
        "manifest_raw": manifest_raw,
        "references": references,
        "raw_by_id": raw_by_id,
    }


def validate_request(document):
    jsonschema.validate(document, _load_schema(_REQUEST_SCHEMA_PATH))
    if document["request_id"] != _request_id(document["body"]):
        raise FreshProcessReplayRejected(
            "fresh-process request identity changed")
    cases = document["body"]["cases"]
    case_ids = [case["case_id"] for case in cases]
    if case_ids != sorted(case_ids):
        raise FreshProcessReplayRejected(
            "fresh-process cases are not in canonical order")
    if len(case_ids) != len(set(case_ids)):
        raise FreshProcessReplayRejected(
            "fresh-process request repeats a closure")
    for case in cases:
        _manifest_context(case)
    CI.canonical_bytes(document)
    return document


def loads_request(raw):
    if not isinstance(raw, bytes):
        raise FreshProcessReplayRejected("fresh-process request is not bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise FreshProcessReplayRejected(
            "fresh-process request is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise FreshProcessReplayRejected(
            "fresh-process request bytes are not canonical")
    return validate_request(document)


def case_from_resolved(route, resolved):
    if route not in _ROUTES:
        raise FreshProcessReplayRejected("unknown CR-1 replay route")
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        raise FreshProcessReplayRejected(
            "fresh-process replay requires a resolved closure")
    manifest_raw = CI.canonical_bytes(resolved.manifest)
    assignments = [
        {
            "artifact_id": artifact_id,
            "raw_base64": _encode(resolved.artifact_bytes(artifact_id)),
        }
        for artifact_id in resolved.artifact_ids
    ]
    return {
        "case_id": resolved.manifest_id,
        "route": route,
        "manifest_base64": _encode(manifest_raw),
        "assignments": assignments,
    }


def build_request(cases):
    case_rows = sorted(
        [_copy_exact(case) for case in cases], key=lambda row: row["case_id"])
    body = {
        "authority": REQUEST_AUTHORITY,
        "cases": case_rows,
        "fresh_process_required": True,
        "independent_implementation_claimed": False,
        "scientific_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": REQUEST_SCHEMA,
        "request_id": _request_id(body),
        "body": body,
    }
    validate_request(document)
    return document, CI.canonical_bytes(document)


def _bound_registry():
    runtime_document, _runtime_raw = RUNTIME.load_registry(
        expected_semantic_sha256=RUNTIME.REGISTRY_SHA256)
    components = COMPONENTS.open_default_current_validator_component_registry()
    callbacks = CALLBACKS.open_current_validator_callbacks(components)
    compiler = callbacks.resolve_component(
        CR1.CR1_PROFILE_COMPONENT_ROLE,
        scope=CR1.CR1_PROFILE_COMPONENT_SCOPE)
    if compiler is not (
            CR1.compile_scalar_a1_profile_registry_current_candidate):
        raise FreshProcessReplayRejected(
            "fresh process resolved a different profile compiler")
    binding = components.component_binding(
        CR1.CR1_PROFILE_COMPONENT_ROLE,
        scope=CR1.CR1_PROFILE_COMPONENT_SCOPE)
    components.validate_component_binding(
        binding, CR1.CR1_PROFILE_COMPONENT_ROLE,
        scope=CR1.CR1_PROFILE_COMPONENT_SCOPE)
    if runtime_document["body"]["profile_component_binding"] != binding:
        raise FreshProcessReplayRejected(
            "fresh-process RuntimeContract/component binding changed")
    registry = compiler()
    if registry.document["registry_id"] != (
            runtime_document["body"]["profile_registry"]["registry_id"]):
        raise FreshProcessReplayRejected(
            "fresh-process RuntimeContract/profile registry changed")
    return runtime_document, RUNTIME.runtime_reference(runtime_document), registry


@contextmanager
def _fatal_category_algebra_controls():
    def forbidden(*_args, **_kwargs):
        raise FreshProcessReplayRejected(
            "fresh-process closure attempted category algebra")

    controls = (
        (OBJECT, "execute_closed_presentation"),
        (CHILD, "execute_braided_child_presentation"),
        (PROPOSAL, "propose_scalar_fusion_children"),
        (PROPOSAL, "propose_scalar_braiding_children"),
        (PROPOSAL, "propose_a1_symmetry_category"),
        (PROPOSAL.A1, "generate_primary"),
    )
    originals = [(owner, name, getattr(owner, name)) for owner, name in controls]
    try:
        for owner, name, _original in originals:
            setattr(owner, name, forbidden)
        yield
    finally:
        for owner, name, original in originals:
            setattr(owner, name, original)


def _resolved_document(resolved, reference):
    artifact_id = reference["artifact_id"]
    if resolved.artifact_reference(artifact_id) != reference:
        raise FreshProcessReplayRejected(
            "fresh-process reference differs from resolved manifest")
    raw = resolved.artifact_bytes(artifact_id)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise FreshProcessReplayRejected(
            "fresh-process projected artifact is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise FreshProcessReplayRejected(
            "fresh-process projected artifact is not canonical")
    return document


def _snapshot(resolved, role, reference):
    artifact_id = reference["artifact_id"]
    if resolved.artifact_reference(artifact_id) != reference:
        raise FreshProcessReplayRejected(
            "fresh-process snapshot reference changed")
    return {
        "role": role,
        "reference": _copy_exact(reference),
        "raw_base64": _encode(resolved.artifact_bytes(artifact_id)),
    }


def _replay_case(context, runtime_document, runtime_reference, registry):
    case = context["case"]
    route = case["route"]
    route_contract = _ROUTES[route]
    assignments = tuple(
        (context["references"][artifact_id], context["raw_by_id"][artifact_id])
        for artifact_id in sorted(context["references"]))
    resolved = CLOSURE.resolve_closure(
        context["manifest_raw"], assignments, registry)
    if resolved.manifest_id != case["case_id"]:
        raise FreshProcessReplayRejected(
            "fresh-process resolver changed the manifest identity")

    assembly_id = resolved.root_ids[0]
    assembly_reference = resolved.artifact_reference(assembly_id)
    assembly = _resolved_document(resolved, assembly_reference)
    CR1._validate_receipt_assembly(assembly)
    state_reference = assembly["body"]["receipt_state"]
    state = _resolved_document(resolved, state_reference)
    CR1._validate_receipt_state(state)
    runtime_root_reference = assembly["body"]["receipt_root"]
    if state["body"]["receipt_root"] != runtime_root_reference:
        raise FreshProcessReplayRejected(
            "fresh-process state and assembly disagree on their root")
    runtime_root = _resolved_document(resolved, runtime_root_reference)
    symmetry = route == "a1_symmetry"
    CR1._validate_runtime_bound_root(runtime_root, symmetry=symmetry)
    if runtime_root_reference["artifact_schema"] != (
            route_contract["runtime_root_schema"]):
        raise FreshProcessReplayRejected(
            "fresh-process route uses the wrong runtime root profile")
    legacy_reference = runtime_root["body"]["legacy_root"]
    legacy = _resolved_document(resolved, legacy_reference)
    if legacy_reference["artifact_schema"] != (
            route_contract["legacy_root_schema"]):
        raise FreshProcessReplayRejected(
            "fresh-process route uses the wrong legacy root profile")
    if symmetry:
        CR1._validate_symmetry_root(legacy)
    else:
        CR1._validate_chain_root(legacy)

    replay_runtime_reference = runtime_root["body"][
        "closure_runtime_contract"]
    replay_runtime = _resolved_document(resolved, replay_runtime_reference)
    if (
            replay_runtime_reference != runtime_reference or
            replay_runtime != runtime_document):
        raise FreshProcessReplayRejected(
            "fresh-process closure changed the RuntimeContract")

    receipt_rows = sorted(
        state["body"]["receipts"], key=lambda row: row["role"])
    if tuple(row["role"] for row in receipt_rows) != (
            route_contract["receipt_roles"]):
        raise FreshProcessReplayRejected(
            "fresh-process state changed its receipt-role universe")
    receipts = []
    for row in receipt_rows:
        receipt = _resolved_document(resolved, row["receipt"])
        CONTRACT.validate_verification_receipt(receipt)
        if (
                receipt["receipt_id"] != row["receipt"]["artifact_id"] or
                receipt["body"]["outcome"] != row["outcome"] or
                receipt["body"]["parent_receipt_ids"] !=
                row["parent_receipt_ids"]):
            raise FreshProcessReplayRejected(
                "fresh-process receipt state differs from its receipt")
        receipts.append(_snapshot(
            resolved, row["role"], row["receipt"]))
    if (
            assembly["body"]["receipt_count"] != len(receipts) or
            assembly["body"]["dependency_edge_count"] !=
            len(state["body"]["dependency_edges"])):
        raise FreshProcessReplayRejected(
            "fresh-process assembly accounting changed")

    snapshots = [
        _snapshot(resolved, "assembly", assembly_reference),
        _snapshot(resolved, "legacy_root", legacy_reference),
        _snapshot(resolved, "receipt_state", state_reference),
        _snapshot(resolved, "runtime_bound_root", runtime_root_reference),
    ]
    snapshots.sort(key=lambda row: row["role"])
    return {
        "case_id": case["case_id"],
        "route": route,
        "manifest_id": resolved.manifest_id,
        "root_ids": list(resolved.root_ids),
        "artifact_count": len(resolved.artifact_ids),
        "snapshots": snapshots,
        "receipts": receipts,
    }


def validate_replay_receipt(document):
    jsonschema.validate(document, _load_schema(_RECEIPT_SCHEMA_PATH))
    if document["replay_id"] != _replay_id(document["body"]):
        raise FreshProcessReplayRejected(
            "fresh-process replay identity changed")
    cases = document["body"]["cases"]
    case_ids = [case["case_id"] for case in cases]
    if case_ids != sorted(case_ids) or len(case_ids) != len(set(case_ids)):
        raise FreshProcessReplayRejected(
            "fresh-process replay cases are not a unique canonical list")
    for case in cases:
        if (
                case["manifest_id"] != case["case_id"] or
                len(case["root_ids"]) != 1):
            raise FreshProcessReplayRejected(
                "fresh-process replay changed a manifest root")
        route_contract = _ROUTES[case["route"]]
        snapshots = case["snapshots"]
        snapshot_roles = [row["role"] for row in snapshots]
        if snapshot_roles != sorted((
                "assembly", "legacy_root", "receipt_state",
                "runtime_bound_root")):
            raise FreshProcessReplayRejected(
                "fresh-process replay changed its snapshot roles")
        receipt_roles = tuple(row["role"] for row in case["receipts"])
        if receipt_roles != route_contract["receipt_roles"]:
            raise FreshProcessReplayRejected(
                "fresh-process replay changed its receipt roles")
        expected_schemas = {
            "assembly": CR1.RECEIPT_ASSEMBLY_SCHEMA,
            "legacy_root": route_contract["legacy_root_schema"],
            "receipt_state": CR1.RECEIPT_STATE_SCHEMA,
            "runtime_bound_root": route_contract["runtime_root_schema"],
        }
        for row in snapshots + case["receipts"]:
            reference = row["reference"]
            CLOSURE._validate_reference(reference)
            raw = _decode(row["raw_base64"], "fresh-process snapshot")
            if (
                    reference["byte_count"] != len(raw) or
                    reference["sha256"] != _sha256(raw)):
                raise FreshProcessReplayRejected(
                    "fresh-process snapshot differs from its reference")
            expected_schema = (
                CONTRACT.RECEIPT_SCHEMA if row in case["receipts"] else
                expected_schemas[row["role"]])
            if reference["artifact_schema"] != expected_schema:
                raise FreshProcessReplayRejected(
                    "fresh-process snapshot uses the wrong profile")
    CI.canonical_bytes(document)
    return document


def validate_replay_against_request(replay, request):
    validate_replay_receipt(replay)
    validate_request(request)
    if replay["body"]["request_id"] != request["request_id"]:
        raise FreshProcessReplayRejected(
            "fresh-process replay names a different request")
    request_contexts = {
        row["case"]["case_id"]: row
        for row in (_manifest_context(case) for case in request["body"]["cases"])}
    replay_cases = {case["case_id"]: case for case in replay["body"]["cases"]}
    if set(replay_cases) != set(request_contexts):
        raise FreshProcessReplayRejected(
            "fresh-process replay changed the closure set")
    for case_id, context in request_contexts.items():
        case = replay_cases[case_id]
        if (
                case["route"] != context["case"]["route"] or
                case["root_ids"] != context["manifest"]["body"]["roots"] or
                case["artifact_count"] != len(context["references"])):
            raise FreshProcessReplayRejected(
                "fresh-process replay changed case accounting")
        for row in case["snapshots"] + case["receipts"]:
            reference = row["reference"]
            artifact_id = reference["artifact_id"]
            if (
                    context["references"].get(artifact_id) != reference or
                    context["raw_by_id"].get(artifact_id) !=
                    _decode(row["raw_base64"], "fresh-process result")):
                raise FreshProcessReplayRejected(
                    "fresh-process output differs from exact parent bytes")
    return replay


def snapshot_bytes(snapshot):
    """Decode one already validated replay snapshot without changing it."""
    if not isinstance(snapshot, dict) or "raw_base64" not in snapshot:
        raise FreshProcessReplayRejected("invalid fresh-process snapshot")
    return _decode(snapshot["raw_base64"], "fresh-process snapshot")


def replay_request(request_raw):
    request = loads_request(request_raw)
    runtime_document, runtime_reference, registry = _bound_registry()
    contexts = [_manifest_context(case) for case in request["body"]["cases"]]
    with _fatal_category_algebra_controls():
        cases = [
            _replay_case(context, runtime_document, runtime_reference, registry)
            for context in contexts
        ]
    cases.sort(key=lambda row: row["case_id"])
    body = {
        "request_id": request["request_id"],
        "authority": RECEIPT_AUTHORITY,
        "process_model": "new_interpreter_no_parent_capability_or_cache",
        "cases": cases,
        "category_algebra_evaluations": 0,
        "fresh_process": True,
        "independent_implementation": False,
        "independent_evidence": False,
        "scientific_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": RECEIPT_SCHEMA,
        "replay_id": _replay_id(body),
        "body": body,
    }
    validate_replay_receipt(document)
    validate_replay_against_request(document, request)
    return document


def run_in_fresh_process(request_raw):
    request = loads_request(request_raw)
    environment = dict(os.environ)
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    completed = subprocess.run(
        [sys.executable, "-B", os.path.abspath(__file__), "--child"],
        input=request_raw,
        cwd=_HERE,
        env=environment,
        check=False,
        capture_output=True,
    )
    if completed.returncode != 0:
        detail = completed.stderr.decode("utf-8", errors="replace").strip()
        raise FreshProcessReplayRejected(
            "fresh-process resolver failed" +
            ((": " + detail) if detail else ""))
    if not completed.stdout.endswith(b"\n"):
        raise FreshProcessReplayRejected(
            "fresh-process resolver did not emit one canonical record")
    raw = completed.stdout[:-1]
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise FreshProcessReplayRejected(
            "fresh-process resolver output is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise FreshProcessReplayRejected(
            "fresh-process resolver output is not canonical")
    validate_replay_against_request(document, request)
    return document


def _child_main():
    if sys.argv[1:] != ["--child"]:
        sys.stderr.write("fresh replay requires --child\n")
        return 2
    try:
        document = replay_request(sys.stdin.buffer.read())
    except Exception as exc:
        sys.stderr.write(type(exc).__name__ + ": " + str(exc) + "\n")
        return 1
    sys.stdout.buffer.write(CI.canonical_bytes(document) + b"\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(_child_main())
