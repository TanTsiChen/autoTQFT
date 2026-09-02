"""Fresh independent mathematics for receipt-backed CR-1 F/R candidates.

This candidate executor consumes one freshly resolved CR-1 route and its
exact F/R presentation-evidence adapters.  It reconstructs complete
matrix-indexed transports, runs the separately implemented Atlas F/R checker
in a new Julia process, and emits independent one-presentation receipts.

It performs no search, equivalence, family exhaustion, admission, release,
state transition, writer action, or product mutation.  The returned execution
capability is process-local and carries only candidate evidence.
"""

import copy
import hashlib
import os
import subprocess
import tempfile

import canonical_identity as CI
import discovery_campaign as CAMPAIGN
import exact_runtime_attestation_v2 as RUNTIME
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_successor_adapter as ADAPTER
import theory_candidate as CANDIDATE


MATH_SCHEMA = (
    "scientific-cr1-independent-c6-math-result@v1-candidate")
MATH_SCOPE = (
    "one_complete_adapter_bound_presentation_independent_replay_no_solver")
KERNEL_SCHEMA = "scientific-cr1-independent-c6-kernel@v1-candidate"
KERNEL_SCOPE = (
    "exact_cr1_receipt_adapter_to_fresh_independent_mathematical_receipt")
IMPLEMENTATION_SCHEMA = (
    "scientific-cr1-independent-c6-implementation@v1-candidate")
IMPLEMENTATION_AUTHORITY = (
    "candidate_independent_c6_no_search_no_admission_no_writer")
RUNTIME_CONTEXT = "cr1_successor_independent_c6_process"

F_TRANSPORT_SCHEMA = (
    "scientific-cr1-independent-c6-nf-transport@v1-candidate")
R_TRANSPORT_SCHEMA = (
    "scientific-cr1-independent-c6-nfr-transport@v1-candidate")
F_LOGICAL_SCHEMA = "atlas-f-logical-coordinate-presentation@v1"
R_LOGICAL_SCHEMA = "atlas-r-logical-coordinate-presentation@v1"
N_LOGICAL_SCHEMA = "atlas-n-logical-coordinate-presentation@v2"
IDENTITY_REFERENCE_SCHEMA = "canonical-identity-reference@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_DRIVER = os.path.join(
    _HERE, "jl", "scientific_cr1_independent_c6_driver.jl")

_COMPONENT_FILES = (
    "prototype/jl/scientific_cr1_independent_c6_driver.jl",
    "prototype/jl/scientific_exact_verifier_progress.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/AtlasFIndependent.jl",
    "prototype/jl/src/AtlasRIndependent.jl",
)
_JULIA_SNAPSHOT_FILES = tuple(
    relative for relative in _COMPONENT_FILES
    if relative.startswith("prototype/jl/") and
    relative not in {
        "prototype/jl/Project.toml", "prototype/jl/Manifest.toml"})

_PROPOSITION_PROFILE = {
    "F": "fusion-category-validity@v1",
    "R": "braided-fusion-category-validity@v1",
}
_ROUTE_PROFILE = {
    "F": "cr1-adapter-bound-independent-matrix-fusion@v1",
    "R": "cr1-adapter-bound-independent-matrix-braided@v1",
}


class IndependentC6Rejected(ValueError):
    """The exact route, adapter, transport, or receipt join failed."""


class IndependentC6Unavailable(RuntimeError):
    """The pinned independent mathematical runtime could not be observed."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _same_identity(left, right, label):
    try:
        same = (
            left["id"] == right["id"] and
            CI.compare_identity_for_write(left, right))
    except (KeyError, TypeError, ValueError) as exc:
        raise IndependentC6Rejected(label + " is malformed") from exc
    if not same:
        raise IndependentC6Rejected(label + " changed")


def _identity(reference, label):
    if (
            not isinstance(reference, dict) or
            set(reference) != {"schema", "id", "canonical_identity"} or
            reference.get("schema") != IDENTITY_REFERENCE_SCHEMA or
            reference.get("id") != reference.get(
                "canonical_identity", {}).get("id")):
        raise IndependentC6Rejected(
            label + " is not an exact identity reference")
    identity = reference["canonical_identity"]
    try:
        CI.validate_identity(identity)
    except (TypeError, ValueError) as exc:
        raise IndependentC6Rejected(label + " identity is invalid") from exc
    return identity


def _component_reference(relative, raw):
    logical_digest = _sha256(CI.canonical_bytes([
        "autotqft-cr1-independent-c6-component@v1",
        relative,
        _sha256(raw),
    ]))
    suffix = relative.rsplit(".", 1)[-1]
    artifact_schema = (
        "julia-source@v1" if suffix == "jl" else
        "json-schema-source@v1" if (
            suffix == "json" and (
                "/schemas/" in relative or
                relative.endswith(".schema.json"))) else
        "json-document-source@v1" if suffix == "json" else
        "python-source@v1" if suffix == "py" else
        "implementation-source@v1")
    media_type = "application/json" if suffix == "json" else "text/plain"
    return CONTRACT.artifact_reference(
        "cr1-independent-c6-component-sha256-" + logical_digest,
        artifact_schema, raw, media_type=media_type)


def _implementation_snapshot():
    if any(relative.endswith("/Verify.jl") for relative in _COMPONENT_FILES):
        raise IndependentC6Rejected(
            "independent C6 component closure imported the primary verifier")
    raw_by_file = {}
    rows = []
    for relative in _COMPONENT_FILES:
        raw = open(os.path.join(_REPO, relative), "rb").read()
        raw_by_file[relative] = raw
        rows.append({
            "logical_name": relative,
            "artifact": _component_reference(relative, raw),
        })
    rows.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": IMPLEMENTATION_AUTHORITY,
        "implementation_profile": (
            "exact-adapter-bound-matrix-f-or-full-fr-independent@v1"),
        "components": rows,
        "primary_verify_jl_imported": False,
        "shared_exact_number_substrate_only": True,
        "route_binder_is_a_separate_component": True,
        "complete_f_coordinate_universe_checked": True,
        "complete_r_coordinate_universe_checked_when_requested": True,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "solution_family_exhaustion_authority": False,
        "equivalence_authority": False,
        "global_quotient_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    implementation_id = (
        "cr1-independent-c6-implementation-sha256-" +
        _sha256(CI.canonical_bytes([
            "autotqft-cr1-independent-c6-implementation@v1", body])))
    document = {
        "schema": IMPLEMENTATION_SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "implementation_id": implementation_id,
        "body": body,
    }
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        implementation_id, IMPLEMENTATION_SCHEMA, raw)
    closure = sorted(
        [row["artifact"] for row in rows],
        key=lambda reference: reference["artifact_id"])
    return document, raw, reference, closure, raw_by_file


def _scrubbed_environment(environment, implementation_snapshot):
    clean = dict(os.environ if environment is None else environment)
    # Environment scrubbing belongs to the route binder rather than the
    # independent mathematical implementation identity.  The later Runtime
    # overlay binds that binder separately; the implementation receipt binds
    # only the Julia mathematics listed in ``_COMPONENT_FILES``.
    del implementation_snapshot
    registry_raw = open(
        os.path.join(_HERE, "theory_boundary_registry.json"), "rb").read()
    registry = CANDIDATE._load_json_bytes(
        registry_raw, "theory boundary registry", allow_float=False)
    theory_controls = {
        control
        for entry in registry["entries"]
        for control in entry["controls"]
    }
    for key in set(CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | theory_controls:
        clean.pop(key, None)
    return clean


def _artifact_bytes_match(reference, raw, label):
    if not isinstance(raw, bytes):
        raise IndependentC6Rejected(label + " bytes are not frozen")
    try:
        CONTRACT._validate_artifact_reference(reference)
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise IndependentC6Rejected(label + " reference is invalid") from exc
    if reference != expected:
        raise IndependentC6Rejected(
            label + " bytes differ from their exact reference")


def _resolved_bytes(resolved, reference, label):
    try:
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise IndependentC6Rejected(
                label + " reference differs from the resolved closure")
        raw = resolved.artifact_bytes(reference["artifact_id"])
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, IndependentC6Rejected):
            raise
        raise IndependentC6Rejected(
            label + " is absent from the resolved closure") from exc
    _artifact_bytes_match(reference, raw, label)
    return raw


def _resolved_document(resolved, reference, label):
    raw = _resolved_bytes(resolved, reference, label)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise IndependentC6Rejected(
            label + " is not canonical exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise IndependentC6Rejected(
            label + " bytes are not canonical exact JSON")
    return document, raw


def _logical_reference(identity, expected_schema, label):
    try:
        CI.validate_identity(identity)
        if identity["payload"].get("schema") != expected_schema:
            raise IndependentC6Rejected(label + " has the wrong profile")
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, IndependentC6Rejected):
            raise
        raise IndependentC6Rejected(label + " is invalid") from exc
    raw = CI.canonical_bytes(identity)
    return CONTRACT.artifact_reference(identity["id"], expected_schema, raw)


def _positive_n_rows(n_payload, token):
    labels = n_payload["basis_labels"]
    rank = len(labels)
    coefficients = n_payload["coefficients"]
    if len(coefficients) != rank ** 3:
        raise IndependentC6Rejected(
            "C6 logical N tensor has the wrong complete size")
    rows = []
    for a in range(rank):
        for b in range(rank):
            for c in range(rank):
                value = coefficients[(a * rank + b) * rank + c]
                if (
                        not isinstance(value, int) or
                        isinstance(value, bool) or value < 0):
                    raise IndependentC6Rejected(
                        "C6 logical N tensor has a nonnegative-integer defect")
                if value:
                    rows.append([
                        token[labels[a]], token[labels[b]], token[labels[c]],
                        value,
                    ])
    return rows


def _f_transport(logical_f):
    _logical_reference(logical_f, F_LOGICAL_SCHEMA, "C6 logical F")
    payload = logical_f["payload"]
    logical_n = payload["n_logical_presentation"]
    _logical_reference(logical_n, N_LOGICAL_SCHEMA, "C6 logical N")
    n_payload = logical_n["payload"]
    labels = payload["basis_labels"]
    if (
            labels != n_payload["basis_labels"] or
            payload["unit_label"] != n_payload["unit_label"] or
            len(set(labels)) != len(labels) or not labels):
        raise IndependentC6Rejected(
            "C6 logical F and N label universes differ")
    tokens = ["o%d" % index for index in range(len(labels))]
    token = dict(zip(labels, tokens))
    unit = payload["unit_label"]
    table = {}
    for entry in payload["coordinates"]:
        if unit in (entry["a"], entry["b"], entry["c"]):
            continue
        try:
            key = "|".join([
                token[entry[field]]
                for field in ("a", "b", "c", "d", "e", "f")
            ] + [
                str(entry[field])
                for field in ("alpha", "beta", "gamma", "delta")
            ])
        except (KeyError, TypeError) as exc:
            raise IndependentC6Rejected(
                "C6 logical F coordinate is malformed") from exc
        if key in table:
            raise IndependentC6Rejected(
                "C6 logical F transport repeats a coordinate")
        table[key] = _copy_exact(entry["value"])
    rows = _positive_n_rows(n_payload, token)
    return {
        "schema": "spec@v3",
        "indexing": "multiplicity@v2",
        "ring": "cr1-independent-c6-parent-bound-f",
        "cat": "candidate-independent-presentation",
        "labels": tokens,
        "unit": token[unit],
        "N": rows,
        "F": table,
        "R": {},
        "unrecognised": [],
        "multiplicity_free": all(row[3] <= 1 for row in rows),
    }


def _r_transport(logical_r, logical_f):
    _logical_reference(logical_r, R_LOGICAL_SCHEMA, "C6 logical R")
    payload = logical_r["payload"]
    _same_identity(
        payload["f_logical_presentation"], logical_f,
        "C6 logical R-to-F parent")
    document = _f_transport(logical_f)
    labels = payload["basis_labels"]
    f_labels = logical_f["payload"]["basis_labels"]
    if labels != f_labels or payload["unit_label"] != logical_f[
            "payload"]["unit_label"]:
        raise IndependentC6Rejected(
            "C6 logical R and F label universes differ")
    token = dict(zip(labels, document["labels"]))
    unit = payload["unit_label"]
    table = {}
    for entry in payload["coordinates"]:
        if entry["a"] == unit or entry["b"] == unit:
            continue
        try:
            key = "|".join([
                token[entry["a"]], token[entry["b"]], token[entry["c"]],
                str(entry["source_row"]), str(entry["target_column"]),
            ])
        except (KeyError, TypeError) as exc:
            raise IndependentC6Rejected(
                "C6 logical R coordinate is malformed") from exc
        if key in table:
            raise IndependentC6Rejected(
                "C6 logical R transport repeats a coordinate")
        table[key] = _copy_exact(entry["value"])
    document["ring"] = "cr1-independent-c6-parent-bound-r"
    document["cat"] = "candidate-independent-braiding-presentation"
    document["R"] = table
    return document


def _transport_reference(level, document):
    raw = CI.canonical_bytes(document)
    schema = F_TRANSPORT_SCHEMA if level == "F" else R_TRANSPORT_SCHEMA
    artifact_id = (
        "cr1-independent-c6-" + level.lower() + "-transport-sha256-" +
        _sha256(raw))
    return CONTRACT.artifact_reference(artifact_id, schema, raw), raw


def _runtime_reference(runtime):
    raw = CI.canonical_bytes(runtime)
    return CONTRACT.artifact_reference(
        runtime["attestation_id"], RUNTIME.SCHEMA, raw), raw


def _implementation_failure(profile, detail):
    return {
        "schema": MATH_SCHEMA,
        "scope": MATH_SCOPE,
        "categorical_profile": profile,
        "indexing": "UNKNOWN",
        "contract": {"outcome": "IMPLEMENTATION_FAILURE", "detail": detail},
        "fusion": None,
        "braided": None,
        "outcome": "IMPLEMENTATION_FAILURE",
        "detail": detail,
        "primary_verifier_imported": False,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "heuristic_pruning_used": False,
        "solution_family_exhaustion_computed": False,
        "equivalence_computed": False,
        "global_quotient_computed": False,
        "category_identity_computed": False,
        "admission_computed": False,
        "writer_invoked": False,
    }


def _run_math(
        transport_raw, profile, runtime, *, implementation_snapshot,
        environment):
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        return _implementation_failure(
            profile, "the pinned independent C6 runtime is unavailable")
    if (
            not isinstance(implementation_snapshot, dict) or
            set(_JULIA_SNAPSHOT_FILES) - set(implementation_snapshot)):
        return _implementation_failure(
            profile, "the independent C6 source snapshot is incomplete")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-cr1-independent-c6-") as temporary:
        transport_path = os.path.join(temporary, "transport.spec.json")
        runtime_path = os.path.join(temporary, "runtime-attestation.json")
        output_path = os.path.join(temporary, "independent-c6-result.json")
        with open(transport_path, "xb") as handle:
            handle.write(transport_raw)
        with open(runtime_path, "xb") as handle:
            handle.write(CI.canonical_bytes(runtime))
        snapshot_root = os.path.join(temporary, "jl")
        for relative in _JULIA_SNAPSHOT_FILES:
            suffix = relative.removeprefix("prototype/jl/")
            target = os.path.join(snapshot_root, *suffix.split("/"))
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "xb") as handle:
                handle.write(implementation_snapshot[relative])
        driver = os.path.join(
            snapshot_root, "scientific_cr1_independent_c6_driver.jl")
        try:
            completed = subprocess.run(
                [
                    julia,
                    "--startup-file=no",
                    "--history-file=no",
                    "--project=" + project,
                    driver,
                    transport_path,
                    profile,
                    runtime_path,
                    output_path,
                ],
                cwd=_REPO,
                env=environment,
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=None,
            )
        except OSError:
            return _implementation_failure(
                profile, "the independent C6 process could not start")
        if completed.returncode != 0 or not os.path.isfile(output_path):
            return _implementation_failure(
                profile, "the independent C6 process emitted no result")
        raw = open(output_path, "rb").read()
        try:
            return CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            return _implementation_failure(
                profile, "the independent C6 result was not exact JSON")


def _validate_stage(stage, label):
    if (
            not isinstance(stage, dict) or
            set(stage) != {"outcome", "detail"} or
            stage["outcome"] not in CONTRACT.RECEIPT_OUTCOMES or
            not isinstance(stage["detail"], str) or not stage["detail"]):
        raise IndependentC6Rejected(label + " stage is malformed")


def validate_math_result(result, profile):
    required = {
        "schema", "scope", "categorical_profile", "indexing", "contract",
        "fusion", "braided", "outcome", "detail",
        "primary_verifier_imported", "unknown_coordinates_selected",
        "solver_invoked", "heuristic_pruning_used",
        "solution_family_exhaustion_computed", "equivalence_computed",
        "global_quotient_computed", "category_identity_computed",
        "admission_computed", "writer_invoked",
    }
    if not isinstance(result, dict) or set(result) != required:
        raise IndependentC6Rejected(
            "independent C6 math-result fields changed")
    if (
            result["schema"] != MATH_SCHEMA or
            result["scope"] != MATH_SCOPE or
            result["categorical_profile"] != profile or
            result["indexing"] not in {"multiplicity@v2", "UNKNOWN"} or
            result["outcome"] not in CONTRACT.RECEIPT_OUTCOMES or
            not isinstance(result["detail"], str) or not result["detail"]):
        raise IndependentC6Rejected(
            "independent C6 math-result contract changed")
    for key in (
            "primary_verifier_imported", "unknown_coordinates_selected",
            "solver_invoked", "heuristic_pruning_used",
            "solution_family_exhaustion_computed", "equivalence_computed",
            "global_quotient_computed", "category_identity_computed",
            "admission_computed", "writer_invoked"):
        if result[key] is not False:
            raise IndependentC6Rejected(
                "independent C6 crossed its authority at " + key)
    _validate_stage(result["contract"], "independent C6 contract")
    contract_outcome = result["contract"]["outcome"]
    if contract_outcome != "PROVED":
        if (
                result["fusion"] is not None or
                result["braided"] is not None or
                result["outcome"] != contract_outcome):
            raise IndependentC6Rejected(
                "independent C6 continued after contract failure")
        return result
    if result["indexing"] != "multiplicity@v2" or result["fusion"] is None:
        raise IndependentC6Rejected(
            "independent C6 omitted its fusion stage")
    _validate_stage(result["fusion"], "independent C6 fusion")
    fusion_outcome = result["fusion"]["outcome"]
    if fusion_outcome != "PROVED":
        if (
                result["braided"] is not None or
                result["outcome"] != fusion_outcome):
            raise IndependentC6Rejected(
                "independent C6 continued after fusion failure")
        return result
    if profile == "fusion_category":
        if result["braided"] is not None or result["outcome"] != "PROVED":
            raise IndependentC6Rejected(
                "independent fusion C6 crossed into braiding")
        return result
    if result["braided"] is None:
        raise IndependentC6Rejected(
            "independent braided C6 omitted its braided stage")
    _validate_stage(result["braided"], "independent C6 braided")
    if result["outcome"] != result["braided"]["outcome"]:
        raise IndependentC6Rejected(
            "independent C6 outcome differs from its braided stage")
    return result


def _adapter_reference(document):
    identity = ADAPTER.adapter_record_identity(document)
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        identity["id"], ADAPTER.DOCUMENT_SCHEMA, raw), raw


def _kernel_document(
        *, route, requested_level, adapter_rows, primary_rows,
        logical_rows, transport_rows, runtime_reference,
        implementation_reference, math_result, shared_route_execution):
    validate_math_result(
        math_result,
        "fusion_category" if requested_level == "F" else
        "braided_fusion_category")
    body = {
        "scope": KERNEL_SCOPE,
        "route": route,
        "requested_level": requested_level,
        "adapter_records": _copy_exact(adapter_rows),
        "primary_evidence": _copy_exact(primary_rows),
        "logical_coordinates": _copy_exact(logical_rows),
        "transports": _copy_exact(transport_rows),
        "runtime_contract": _copy_exact(runtime_reference),
        "implementation": _copy_exact(implementation_reference),
        "math_result": _copy_exact(math_result),
        "shared_route_execution": shared_route_execution,
        "fresh_process": True,
        "primary_receipts_consumed": True,
        "complete_coordinate_projection_consumed": True,
        "primary_verifier_imported": False,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "solution_family_exhaustion_computed": False,
        "equivalence_computed": False,
        "category_identity_computed": False,
        "admission_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    kernel_id = (
        "cr1-independent-c6-kernel-sha256-" +
        _sha256(CI.canonical_bytes([
            "autotqft-cr1-independent-c6-kernel@v1", body])))
    document = {
        "schema": KERNEL_SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "kernel_id": kernel_id,
        "body": body,
    }
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        kernel_id, KERNEL_SCHEMA, raw)
    return document, reference, raw


def _plan_and_trace(math_result, level, kernel_reference):
    plan = [{
        "predicate_id": "contract",
        "cost_class": "C0_contract_bytes",
        "depends_on": [],
        "proposition": "exact-cr1-adapter-logical-transport-binding@v1",
    }, {
        "predicate_id": "fusion_coherence",
        "cost_class": "C4_global_coherence",
        "depends_on": ["contract"],
        "proposition": "independent-exact-fusion-category-validity@v1",
    }]
    if level == "R":
        plan.append({
            "predicate_id": "braided_coherence",
            "cost_class": "C5_child_profile",
            "depends_on": ["fusion_coherence"],
            "proposition": "independent-exact-braided-category-validity@v1",
        })
    trace = [{
        "predicate_id": "contract",
        "outcome": math_result["contract"]["outcome"],
        "evidence_artifacts": [kernel_reference],
    }]
    if trace[-1]["outcome"] != "PROVED":
        return plan, trace, trace[-1]["outcome"]
    trace.append({
        "predicate_id": "fusion_coherence",
        "outcome": math_result["fusion"]["outcome"],
        "evidence_artifacts": [kernel_reference],
    })
    if trace[-1]["outcome"] != "PROVED" or level == "F":
        return plan, trace, trace[-1]["outcome"]
    trace.append({
        "predicate_id": "braided_coherence",
        "outcome": math_result["braided"]["outcome"],
        "evidence_artifacts": [kernel_reference],
    })
    return plan, trace, trace[-1]["outcome"]


def _add_artifact(store, reference, raw):
    _artifact_bytes_match(reference, raw, "independent C6 artifact")
    artifact_id = reference["artifact_id"]
    prior = store.get(artifact_id)
    if prior is not None:
        if prior["reference"] != reference or prior["raw"] != raw:
            raise IndependentC6Rejected(
                "independent C6 artifact address has unequal exact binding")
        return
    store[artifact_id] = {
        "reference": _copy_exact(reference),
        "raw": raw,
    }


class IndependentC6Execution:
    """Process-local F/R independent receipts and their exact artifacts."""

    __slots__ = (
        "_route", "_receipt_raw_by_level", "_artifact_references",
        "_artifact_bytes", "_kernel_ids")

    def __init__(
            self, route, receipt_raw_by_level, artifact_assignments,
            kernel_ids):
        self._route = route
        self._receipt_raw_by_level = dict(receipt_raw_by_level)
        self._artifact_references = {
            artifact_id: _copy_exact(row["reference"])
            for artifact_id, row in artifact_assignments.items()}
        self._artifact_bytes = {
            artifact_id: row["raw"]
            for artifact_id, row in artifact_assignments.items()}
        self._kernel_ids = tuple(kernel_ids)

    def __reduce__(self):
        raise TypeError("independent C6 executions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("independent C6 executions are process-local")

    def __copy__(self):
        raise TypeError("independent C6 executions cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("independent C6 executions cannot be copied")

    @property
    def route(self):
        return self._route

    @property
    def kernel_ids(self):
        return self._kernel_ids

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_bytes))

    @property
    def scientific_authority(self):
        return False

    @property
    def admission_authority(self):
        return False

    @property
    def writer_authority(self):
        return False

    def receipt(self, level):
        try:
            return CONTRACT.loads_exact_document(
                self._receipt_raw_by_level[level])
        except KeyError as exc:
            raise IndependentC6Rejected(
                "independent C6 receipt level is absent") from exc

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise IndependentC6Rejected(
                "artifact is outside this independent C6 execution") from exc

    def artifact_reference(self, artifact_id):
        try:
            return _copy_exact(self._artifact_references[artifact_id])
        except KeyError as exc:
            raise IndependentC6Rejected(
                "artifact is outside this independent C6 execution") from exc

    @property
    def artifact_assignments(self):
        return tuple(
            (self.artifact_reference(artifact_id),
             self.artifact_bytes(artifact_id))
            for artifact_id in self.artifact_ids)


def _source_row(resolved, adapter_identity, level):
    body = adapter_identity["payload"]
    adapter_dependency_references = (
        body["closure_root"],
        body["receipt_state"],
        body["receipt_root"],
        body["runtime_contract"],
    )
    adapter_dependency_artifacts = tuple(
        (
            reference,
            _resolved_bytes(
                resolved, reference,
                level + " adapter source-closure dependency"),
        )
        for reference in adapter_dependency_references
    )
    receipt = body["source_receipt"]
    receipt_reference = body["source_receipt_reference"]
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except (TypeError, ValueError) as exc:
        raise IndependentC6Rejected(
            level + " primary receipt is invalid") from exc
    if CONTRACT.document_reference(receipt) != receipt_reference:
        raise IndependentC6Rejected(
            level + " primary receipt reference changed")
    receipt_document, receipt_raw = _resolved_document(
        resolved, receipt_reference, level + " primary receipt")
    if receipt_document != receipt:
        raise IndependentC6Rejected(
            level + " embedded and resolved primary receipts differ")
    presentation_reference = body["source_presentation"]
    presentation_document, presentation_raw = _resolved_document(
        resolved, presentation_reference,
        level + " primary source presentation")
    if receipt["body"]["subject"] != presentation_reference:
        raise IndependentC6Rejected(
            level + " primary receipt changed its source presentation")
    receipt_references = [
        receipt["body"]["subject"],
        receipt["body"]["runtime_contract"],
        receipt["body"]["implementation"],
        *receipt["body"]["component_closure"],
    ]
    for trace_row in receipt["body"]["execution_trace"]:
        receipt_references.extend(trace_row["evidence_artifacts"])
    exact_references = {}
    for reference in receipt_references:
        artifact_id = reference["artifact_id"]
        prior = exact_references.get(artifact_id)
        if prior is not None and prior != reference:
            raise IndependentC6Rejected(
                level + " primary receipt has an unequal reference collision")
        exact_references[artifact_id] = reference
    dependency_artifacts = tuple(
        (
            exact_references[artifact_id],
            _resolved_bytes(
                resolved, exact_references[artifact_id],
                level + " primary receipt dependency"),
        )
        for artifact_id in sorted(exact_references)
    )
    return {
        "level": level,
        "receipt": receipt,
        "receipt_reference": receipt_reference,
        "receipt_raw": receipt_raw,
        "presentation": presentation_document,
        "presentation_reference": presentation_reference,
        "presentation_raw": presentation_raw,
        "implementation": receipt["body"]["implementation"],
        "adapter_dependency_artifacts": adapter_dependency_artifacts,
        "dependency_artifacts": dependency_artifacts,
    }


def execute_route(adapter_records, resolved, *, environment=None):
    """Freshly replay one exact scalar or A1 F-to-R route at C6."""
    if not isinstance(adapter_records, (tuple, list)) or len(
            adapter_records) != 2:
        raise IndependentC6Rejected(
            "independent C6 requires exactly one F and one R adapter")
    try:
        session = ADAPTER.open_adapter_session()
        session.validate_adapter_records(adapter_records, resolved)
        identities = tuple(
            ADAPTER.adapter_record_identity(row) for row in adapter_records)
    except (TypeError, ValueError, RuntimeError) as exc:
        raise IndependentC6Rejected(
            "independent C6 adapter replay failed") from exc
    if [identity["payload"]["record_level"] for identity in identities] != [
            "F", "R"]:
        raise IndependentC6Rejected(
            "independent C6 adapters are not in F-to-R order")
    f_body, r_body = (identity["payload"] for identity in identities)
    route = f_body["route"]
    if route != r_body["route"] or route not in {
            ADAPTER.SCALAR_ROUTE, ADAPTER.A1_ROUTE}:
        raise IndependentC6Rejected(
            "independent C6 route provenance changed")

    logical_f = _identity(
        f_body["logical_coordinates"]["f_logical_presentation"],
        "independent C6 F logical presentation")
    r_logical_f = _identity(
        r_body["logical_coordinates"]["f_logical_presentation"],
        "independent C6 R-side F logical presentation")
    logical_r = _identity(
        r_body["logical_coordinates"]["r_logical_presentation"],
        "independent C6 R logical presentation")
    logical_n = _identity(
        f_body["logical_coordinates"]["n_logical_presentation"],
        "independent C6 N logical presentation")
    r_logical_n = _identity(
        r_body["logical_coordinates"]["n_logical_presentation"],
        "independent C6 R-side N logical presentation")
    _same_identity(logical_f, r_logical_f, "independent C6 shared F parent")
    _same_identity(logical_n, r_logical_n, "independent C6 shared N parent")

    f_transport = _f_transport(logical_f)
    r_transport = _r_transport(logical_r, logical_f)
    r_f_projection = copy.deepcopy(r_transport)
    r_f_projection["ring"] = f_transport["ring"]
    r_f_projection["cat"] = f_transport["cat"]
    r_f_projection["R"] = {}
    if r_f_projection != f_transport:
        raise IndependentC6Rejected(
            "independent C6 R transport changed its exact F projection")
    f_transport_reference, f_transport_raw = _transport_reference(
        "F", f_transport)
    r_transport_reference, r_transport_raw = _transport_reference(
        "R", r_transport)

    source = {
        "F": _source_row(resolved, identities[0], "F"),
        "R": _source_row(resolved, identities[1], "R"),
    }
    if route == ADAPTER.A1_ROUTE:
        if (
                source["F"]["receipt_reference"] !=
                    source["R"]["receipt_reference"] or
                source["F"]["presentation_reference"] !=
                    source["R"]["presentation_reference"]):
            raise IndependentC6Rejected(
                "A1 independent C6 lost its shared primary receipt")
    elif source["F"]["receipt_reference"] == source["R"][
            "receipt_reference"]:
        raise IndependentC6Rejected(
            "scalar independent C6 collapsed its two primary receipts")

    (implementation, implementation_raw, implementation_reference,
     component_closure, implementation_snapshot) = _implementation_snapshot()
    for level in ("F", "R"):
        if source[level]["implementation"]["artifact_id"] == (
                implementation_reference["artifact_id"]):
            raise IndependentC6Rejected(
                "primary implementation was presented as independent C6")
    scientific_environment = _scrubbed_environment(
        environment, implementation_snapshot)
    try:
        runtime = RUNTIME.observe(
            scientific_environment,
            observation_context=RUNTIME_CONTEXT,
            operational_timeout_seconds=None,
            repo=_REPO)
    except (OSError, ValueError) as exc:
        raise IndependentC6Unavailable(
            "the pinned independent C6 runtime could not be attested") from exc
    runtime_reference, runtime_raw = _runtime_reference(runtime)

    math_by_level = {}
    if route == ADAPTER.SCALAR_ROUTE:
        math_by_level["F"] = _run_math(
            f_transport_raw, "fusion_category", runtime,
            implementation_snapshot=implementation_snapshot,
            environment=scientific_environment)
        math_by_level["R"] = _run_math(
            r_transport_raw, "braided_fusion_category", runtime,
            implementation_snapshot=implementation_snapshot,
            environment=scientific_environment)
    else:
        shared = _run_math(
            r_transport_raw, "braided_fusion_category", runtime,
            implementation_snapshot=implementation_snapshot,
            environment=scientific_environment)
        validate_math_result(shared, "braided_fusion_category")
        fusion_projection = copy.deepcopy(shared)
        fusion_projection["categorical_profile"] = "fusion_category"
        fusion_projection["braided"] = None
        projection_stage = (
            shared["contract"] if shared["contract"]["outcome"] != "PROVED"
            else shared["fusion"])
        fusion_projection["outcome"] = projection_stage["outcome"]
        fusion_projection["detail"] = projection_stage["detail"]
        math_by_level["F"] = fusion_projection
        math_by_level["R"] = shared

    adapter_references = {}
    adapter_raw = {}
    for level, document in zip(("F", "R"), adapter_records):
        adapter_references[level], adapter_raw[level] = _adapter_reference(
            document)
    logical_references = {
        "N": _logical_reference(logical_n, N_LOGICAL_SCHEMA, "C6 logical N"),
        "F": _logical_reference(logical_f, F_LOGICAL_SCHEMA, "C6 logical F"),
        "R": _logical_reference(logical_r, R_LOGICAL_SCHEMA, "C6 logical R"),
    }
    logical_raw = {
        "N": CI.canonical_bytes(logical_n),
        "F": CI.canonical_bytes(logical_f),
        "R": CI.canonical_bytes(logical_r),
    }
    transport_references = {
        "F": f_transport_reference,
        "R": r_transport_reference,
    }
    transport_raw = {"F": f_transport_raw, "R": r_transport_raw}

    artifacts = {}
    _add_artifact(
        artifacts, implementation_reference, implementation_raw)
    for row in implementation["body"]["components"]:
        _add_artifact(
            artifacts, row["artifact"],
            implementation_snapshot[row["logical_name"]])
    _add_artifact(artifacts, runtime_reference, runtime_raw)
    for level in ("F", "R"):
        _add_artifact(
            artifacts, adapter_references[level], adapter_raw[level])
        _add_artifact(
            artifacts, source[level]["receipt_reference"],
            source[level]["receipt_raw"])
        _add_artifact(
            artifacts, source[level]["presentation_reference"],
            source[level]["presentation_raw"])
        for reference, raw in source[level]["adapter_dependency_artifacts"]:
            _add_artifact(artifacts, reference, raw)
        for reference, raw in source[level]["dependency_artifacts"]:
            _add_artifact(artifacts, reference, raw)
        _add_artifact(
            artifacts, transport_references[level], transport_raw[level])
    for level in ("N", "F", "R"):
        _add_artifact(
            artifacts, logical_references[level], logical_raw[level])

    receipt_raw_by_level = {}
    kernel_ids = []
    for level in ("F", "R"):
        validate_math_result(
            math_by_level[level],
            "fusion_category" if level == "F" else
            "braided_fusion_category")
        included_levels = ("F", "R") if (
            route == ADAPTER.A1_ROUTE or level == "R") else ("F",)
        adapter_rows = [
            {"level": row_level, "record": adapter_references[row_level]}
            for row_level in included_levels]
        primary_rows = [
            {
                "level": row_level,
                "receipt": source[row_level]["receipt_reference"],
                "source_presentation": source[row_level][
                    "presentation_reference"],
                "implementation": source[row_level]["implementation"],
            }
            for row_level in included_levels]
        shared_or_braided = route == ADAPTER.A1_ROUTE or level == "R"
        logical_rows = [
            {"level": row_level, "presentation": logical_references[row_level]}
            for row_level in (
                ("N", "F", "R") if shared_or_braided else ("N", "F"))]
        transport_rows = [
            {"level": row_level, "transport": transport_references[row_level]}
            for row_level in (
                ("F", "R") if shared_or_braided else ("F",))]
        _kernel, kernel_reference, kernel_raw = _kernel_document(
            route=route,
            requested_level=level,
            adapter_rows=adapter_rows,
            primary_rows=primary_rows,
            logical_rows=logical_rows,
            transport_rows=transport_rows,
            runtime_reference=runtime_reference,
            implementation_reference=implementation_reference,
            math_result=math_by_level[level],
            shared_route_execution=(route == ADAPTER.A1_ROUTE),
        )
        _add_artifact(artifacts, kernel_reference, kernel_raw)
        kernel_ids.append(kernel_reference["artifact_id"])
        plan, trace, outcome = _plan_and_trace(
            math_by_level[level], level, kernel_reference)
        receipt = CONTRACT.build_independent_object_receipt(
            # The independent receipt retains the exact same source subject
            # as its primary parent.  The kernel separately binds that source
            # through the adapter to the matrix transport actually executed.
            subject=source[level]["presentation_reference"],
            proposition_profile=_PROPOSITION_PROFILE[level],
            verification_route_profile=_ROUTE_PROFILE[level],
            runtime_contract=runtime_reference,
            implementation=implementation_reference,
            component_closure=component_closure,
            primary_receipt_id=source[level]["receipt"]["receipt_id"],
            primary_implementation_id=source[level]["implementation"][
                "artifact_id"],
            predicate_plan=plan,
            execution_trace=trace,
            outcome=outcome,
        )
        receipt_raw = CI.canonical_bytes(receipt)
        receipt_reference = CONTRACT.document_reference(receipt)
        _add_artifact(artifacts, receipt_reference, receipt_raw)
        receipt_raw_by_level[level] = receipt_raw

    return IndependentC6Execution(
        route, receipt_raw_by_level, artifacts, kernel_ids)
