"""Proposal-only CR-1 receipt to successor presentation-evidence adapter.

The adapter binds one exact positive presentation receipt to deterministic
complete logical N/F/R coordinates.  It consumes a fully resolved runtime-
bound CR-1 closure and performs no category algebra, semantic-subject
resolution, equivalence, admission, state, assembly, or writer operation.

The resulting records are presentation-level validity evidence.  They are not
N/F/R successor claims and carry no released or product authority.
"""

import copy
import json
import os
from functools import lru_cache

import jsonschema

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_n_primary_artifact as N_ARTIFACT
import atlas_r_primary_artifact as R_ARTIFACT
import atlas_record_engine as RECORD_ENGINE
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import db_schema
import identity_domain_registry_artifact_v14 as IDENTITIES
import kb_identity_v2 as K2
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1
import solver_verifier_cr1_archive as CR1_ARCHIVE


DOCUMENT_SCHEMA = (
    "scientific-verification-receipt-adapter-record@v1-candidate")
BODY_SCHEMA = (
    "scientific-verification-receipt-adapter-record-body@v1")
PREDICATE_PROJECTION_SCHEMA = (
    "scientific-verification-receipt-predicate-projection@v1")
LOGICAL_COORDINATES_SCHEMA = (
    "scientific-verification-logical-coordinate-closure@v1")
SCOPE_SCHEMA = "scientific-receipt-adapter-scope-boundary@v1"

ADAPTER_AUTHORITY = (
    "receipt_bound_presentation_evidence_no_subject_no_admission_no_writer")
TRANSPORT_PROFILE = (
    "exact-spec-v3-to-complete-atlas-logical-coordinates@v1")

SCALAR_ROUTE = "scalar_category"
A1_ROUTE = "a1_symmetry"

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_verification_receipt_adapter_record_v1_candidate.schema.json")

_RECORD_PROFILE = {
    "object_kind": "scientific_verification_receipt_adapter_record",
    "identity_profile": (
        "scientific-verification-receipt-adapter-record-body@v1"),
    "equivalence_ruleset": (
        "exact-cr1-route-receipt-predicate-coordinate-dependency-"
        "body-equality@v1"),
}

_LEVEL = {
    "F": {
        "adapter_profile": (
            "cr1-fusion-presentation-validity-evidence@candidate-v1"),
        "proposition_profile": "fusion-category-validity@v1",
        "predicate_id": "fusion_coherence",
        "cost_class": "C4_global_coherence",
        "primary_artifact_profile": "f_coordinates",
    },
    "R": {
        "adapter_profile": (
            "cr1-braided-presentation-validity-evidence@candidate-v1"),
        "proposition_profile": "braided-fusion-category-validity@v1",
        "predicate_id": "braided_coherence",
        "cost_class": "C5_child_profile",
        "primary_artifact_profile": "r_coordinates",
    },
}


class CR1SuccessorAdapterRejected(ValueError):
    """The resolved route cannot support the requested exact projection."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


@lru_cache(maxsize=1)
def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    return schema


@lru_cache(maxsize=1)
def _profile_entry():
    registry, _raw = IDENTITIES.load_registry(
        expected_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    return IDENTITIES.resolve_profiles(
        registry, (_RECORD_PROFILE,),
        expected_registry_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)[
                _RECORD_PROFILE["identity_profile"]]


def _mint(payload):
    entry = _profile_entry()
    return RECORD_ENGINE.mint_identity_streaming(
        entry["domain"], entry["namespace"], copy.deepcopy(payload))


def _validate_profile_identity(identity):
    entry = _profile_entry()
    RECORD_ENGINE.validate_identity_streaming(
        identity, expected_domain=entry["domain"],
        expected_namespace=entry["namespace"])
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"]):
        raise CR1SuccessorAdapterRejected(
            "receipt-adapter identity differs from its registered profile")
    return identity


def _identity_reference(identity):
    RECORD_ENGINE.validate_identity_streaming(identity)
    return RECORD_ENGINE.identity_reference(
        identity, streaming=True, copy_identity=False)


def _reference_identity(reference, label):
    if (
            not isinstance(reference, dict) or
            set(reference) != {"schema", "id", "canonical_identity"} or
            reference.get("schema") != K2.IDENTITY_REFERENCE_SCHEMA or
            not isinstance(reference.get("id"), str)):
        raise CR1SuccessorAdapterRejected(
            label + " is not an exact identity reference")
    identity = reference["canonical_identity"]
    RECORD_ENGINE.validate_identity_streaming(identity)
    if reference["id"] != identity["id"]:
        raise CR1SuccessorAdapterRejected(label + " address changed")
    return identity


def _same_identity(left, right, label):
    try:
        RECORD_ENGINE.same_identity(
            left, right, label, streaming=True)
    except (TypeError, ValueError) as exc:
        raise CR1SuccessorAdapterRejected(label + " changed") from exc


def _document(identity):
    return {
        "schema": DOCUMENT_SCHEMA,
        "adapter_record_id": identity["id"],
        "canonical_identity": identity,
    }


def _document_identity(document):
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", "adapter_record_id", "canonical_identity"} or
            document.get("schema") != DOCUMENT_SCHEMA):
        raise CR1SuccessorAdapterRejected(
            "invalid receipt-adapter record document")
    jsonschema.validate(document, _load_schema())
    identity = _validate_profile_identity(document["canonical_identity"])
    if document["adapter_record_id"] != identity["id"]:
        raise CR1SuccessorAdapterRejected(
            "receipt-adapter record address changed")
    return identity


def adapter_record_identity(value):
    if isinstance(value, dict) and value.get("schema") == DOCUMENT_SCHEMA:
        return _document_identity(value)
    return _validate_profile_identity(value)


def _resolved_document(resolved, reference, label):
    try:
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise CR1SuccessorAdapterRejected(
                label + " reference differs from the closure")
        raw = resolved.artifact_bytes(reference["artifact_id"])
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (KeyError, TypeError, ValueError, UnicodeDecodeError) as exc:
        if isinstance(exc, CR1SuccessorAdapterRejected):
            raise
        raise CR1SuccessorAdapterRejected(
            label + " does not resolve to canonical exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CR1SuccessorAdapterRejected(
            label + " bytes are not canonical exact JSON")
    try:
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CR1SuccessorAdapterRejected(
            label + " has an invalid artifact reference") from exc
    if expected != reference:
        raise CR1SuccessorAdapterRejected(
            label + " bytes differ from their artifact reference")
    return document, raw


def _dual_labels(spec):
    """Derive the unique simple dual map from exact supplied N coordinates."""
    labels = spec["labels"]
    unit = spec["unit"]
    coefficients = {}
    for row in spec["N"]:
        key = tuple(row[:3])
        if key in coefficients:
            raise CR1SuccessorAdapterRejected(
                "spec@v3 fusion tensor repeats one coordinate")
        coefficients[key] = row[3]
    duals = []
    for left in labels:
        candidates = [
            right for right in labels
            if coefficients.get((left, right, unit), 0) == 1]
        if len(candidates) != 1:
            raise CR1SuccessorAdapterRejected(
                "receipt subject lacks a unique exact unit pairing")
        duals.append(candidates[0])
    return duals


def _n_blob_from_spec(spec):
    positions = {label: index for index, label in enumerate(spec["labels"])}
    rows = [
        {"a": a, "b": b, "c": c, "n": value}
        for a, b, c, value in spec["N"] if value > 0
    ]
    rows.sort(key=lambda row: (
        positions[row["a"]], positions[row["b"]], positions[row["c"]]))
    return {
        "schema": N_ARTIFACT.BLOB_SCHEMA,
        "encoding_profile": N_ARTIFACT.SPARSE_ENCODING,
        "basis_labels": list(spec["labels"]),
        "unit_label": spec["unit"],
        "dual_labels": _dual_labels(spec),
        "coordinate_order": N_ARTIFACT.COORDINATE_ORDER,
        "fusion_convention": N_ARTIFACT.FUSION_CONVENTION,
        "value_language": N_ARTIFACT.VALUE_LANGUAGE,
        "omitted_coordinate_semantics": (
            N_ARTIFACT.SPARSE_OMISSION_SEMANTICS),
        "fusion_coefficients": rows,
    }


def _logical_coordinates(spec, *, include_r):
    """Perform transport-only exact coordinate reconstruction."""
    try:
        db_schema.validate_spec_v3(spec)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise CR1SuccessorAdapterRejected(
            "receipt subject is not an exact spec@v3") from exc
    if (
            spec["indexing"] != "scalar@v1" or
            spec["multiplicity_free"] is not True or
            spec["unrecognised"] != []):
        raise CR1SuccessorAdapterRejected(
            "fixed CR-1 adapter received a non-scalar or incomplete subject")
    try:
        n_decoding = N_ARTIFACT.decode_n_blob(
            CI.canonical_bytes(_n_blob_from_spec(spec)))
        logical_n = n_decoding["logical_presentation"]
        f_blob = F_ARTIFACT.blob_document_from_spec_v3(spec, logical_n)
        logical_f = F_ARTIFACT.decode_f_blob(
            CI.canonical_bytes(f_blob))["logical_presentation"]
        logical_r = None
        if include_r:
            r_blob = R_ARTIFACT.blob_document_from_spec_v3(spec, logical_f)
            logical_r = R_ARTIFACT.decode_r_blob(
                CI.canonical_bytes(r_blob))["logical_presentation"]
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise CR1SuccessorAdapterRejected(
            "receipt subject does not transport to complete logical "
            "coordinates") from exc
    return {"N": logical_n, "F": logical_f, "R": logical_r}


def _predicate_projection(receipt, level):
    body = receipt["body"]
    expected = _LEVEL[level]
    plan = [
        row for row in body["predicate_plan"]
        if row["predicate_id"] == expected["predicate_id"]]
    trace = [
        row for row in body["execution_trace"]
        if row["predicate_id"] == expected["predicate_id"]]
    if (
            len(plan) != 1 or len(trace) != 1 or
            plan[0]["cost_class"] != expected["cost_class"] or
            trace[0]["outcome"] != "PROVED"):
        raise CR1SuccessorAdapterRejected(
            level + " adapter projection lacks its exact proved predicate")
    return {
        "schema": PREDICATE_PROJECTION_SCHEMA,
        "proposition_profile": expected["proposition_profile"],
        "predicate_plan_rows": _copy_exact(plan),
        "execution_trace_rows": _copy_exact(trace),
        "projection_outcome": "PROVED",
    }


def _validate_receipt_pattern(route, role, receipt):
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise CR1SuccessorAdapterRejected(
            "CR-1 source receipt failed its exact contract") from exc
    body = receipt["body"]
    if (
            body["outcome"] != "PROVED" or
            body["verification_scope"] != "one_closed_presentation" or
            body["unknown_coordinates_selected"] is not False or
            body["solver_invoked"] is not False or
            body["heuristic_pruning_used"] is not False or
            any(body[field] is not False for field in (
                "search_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise CR1SuccessorAdapterRejected(
            "CR-1 source receipt crossed the one-presentation boundary")

    if route == SCALAR_ROUTE and role == "fusion_parent":
        expected = {
            "verifier_role": "primary_exact",
            "proposition_profile": "fusion-category-validity@v1",
            "verification_route_profile": "exact-scalar-closed-object@v1",
            "subject_schema": "complete-exact-nf-presentation@v1",
            "parents": 0,
            "plan": [
                ("contract", "C0_contract_bytes"),
                ("fusion_coherence", "C4_global_coherence"),
            ],
        }
    elif route == SCALAR_ROUTE and role == "braided_child":
        expected = {
            "verifier_role": "dependent_exact",
            "proposition_profile": "braided-fusion-category-validity@v1",
            "verification_route_profile": (
                "fresh-exact-parent-dependent-scalar-or-matrix-hexagon@v1"),
            "subject_schema": "complete-exact-nfr-presentation@v1",
            "parents": 1,
            "plan": [
                ("parent_receipt_contract", "C0_contract_bytes"),
                ("parent_nf_binding", "C0_contract_bytes"),
                ("braided_coherence", "C5_child_profile"),
            ],
        }
    elif route == A1_ROUTE and role == "symmetry_braided":
        expected = {
            "verifier_role": "primary_exact",
            "proposition_profile": "braided-fusion-category-validity@v1",
            "verification_route_profile": "exact-scalar-closed-object@v1",
            "subject_schema": "complete-exact-nfr-presentation@v1",
            "parents": 0,
            "plan": [
                ("contract", "C0_contract_bytes"),
                ("fusion_coherence", "C4_global_coherence"),
                ("braided_coherence", "C5_child_profile"),
            ],
        }
    else:
        raise CR1SuccessorAdapterRejected(
            "CR-1 receipt state contains an unsupported route role")

    actual_plan = [
        (row["predicate_id"], row["cost_class"])
        for row in body["predicate_plan"]]
    if (
            body["verifier_role"] != expected["verifier_role"] or
            body["proposition_profile"] !=
                expected["proposition_profile"] or
            body["verification_route_profile"] !=
                expected["verification_route_profile"] or
            body["subject"]["artifact_schema"] !=
                expected["subject_schema"] or
            len(body["parent_receipt_ids"]) != expected["parents"] or
            actual_plan != expected["plan"]):
        raise CR1SuccessorAdapterRejected(
            "CR-1 source receipt differs from its fixed route profile")
    return receipt


def _route(resolved, context):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        raise CR1SuccessorAdapterRejected(
            "receipt adaptation requires a resolved CR-1 closure")
    try:
        CR1_ARCHIVE._validate_runtime_closure(resolved, context)
    except (TypeError, ValueError, RuntimeError) as exc:
        raise CR1SuccessorAdapterRejected(
            "receipt adaptation requires the bound CR-1 runtime closure") from exc

    assembly_reference = resolved.artifact_reference(resolved.root_ids[0])
    assembly, _assembly_raw = _resolved_document(
        resolved, assembly_reference, "CR-1 receipt assembly")
    state_reference = assembly["body"]["receipt_state"]
    state, _state_raw = _resolved_document(
        resolved, state_reference, "CR-1 receipt state")
    receipt_root_reference = assembly["body"]["receipt_root"]
    receipt_root, _root_raw = _resolved_document(
        resolved, receipt_root_reference, "CR-1 runtime receipt root")
    if receipt_root_reference["artifact_schema"] == CR1.RUNTIME_BOUND_CHAIN_SCHEMA:
        route = SCALAR_ROUTE
        expected_roles = {"fusion_parent", "braided_child"}
    elif receipt_root_reference["artifact_schema"] == (
            CR1.RUNTIME_BOUND_SYMMETRY_SCHEMA):
        route = A1_ROUTE
        expected_roles = {"symmetry_braided"}
    else:
        raise CR1SuccessorAdapterRejected(
            "CR-1 runtime receipt root has an unsupported route")
    rows = state["body"]["receipts"]
    if {row["role"] for row in rows} != expected_roles:
        raise CR1SuccessorAdapterRejected(
            "CR-1 receipt state changed its complete role universe")
    receipts = {}
    references = {}
    for row in rows:
        role = row["role"]
        if role in receipts:
            raise CR1SuccessorAdapterRejected(
                "CR-1 receipt state repeats one route role")
        receipt, _raw = _resolved_document(
            resolved, row["receipt"], "CR-1 " + role + " receipt")
        _validate_receipt_pattern(route, role, receipt)
        if (
                row["outcome"] != receipt["body"]["outcome"] or
                row["parent_receipt_ids"] !=
                    receipt["body"]["parent_receipt_ids"]):
            raise CR1SuccessorAdapterRejected(
                "CR-1 receipt state changed a source receipt")
        receipts[role] = receipt
        references[role] = row["receipt"]
    return {
        "route": route,
        "assembly_reference": assembly_reference,
        "state_reference": state_reference,
        "receipt_root_reference": receipt_root_reference,
        "runtime_contract_reference": receipt_root["body"][
            "closure_runtime_contract"],
        "receipts": receipts,
        "receipt_references": references,
    }


def _scope_boundary():
    return {
        "schema": SCOPE_SCHEMA,
        "one_closed_presentation_validity_only": True,
        "based_ring_canonicalization_computed": False,
        "semantic_subject_computed": False,
        "equivalence_computed": False,
        "solution_family_exhaustion_computed": False,
        "solution_set_orbit_partition_computed": False,
        "global_braiding_enumeration_computed": False,
        "category_census_completeness_computed": False,
    }


def _record_payload(
        resolved, route_data, level, role, receipt, receipt_reference,
        coordinates, parent_records):
    source_reference = receipt["body"]["subject"]
    logical = {
        "schema": LOGICAL_COORDINATES_SCHEMA,
        "n_logical_presentation": _identity_reference(coordinates["N"]),
        "f_logical_presentation": _identity_reference(coordinates["F"]),
        "r_logical_presentation": (
            None if coordinates["R"] is None else
            _identity_reference(coordinates["R"])),
    }
    primary = coordinates[level]
    if primary is None:
        raise CR1SuccessorAdapterRejected(
            level + " adapter lacks its complete logical coordinates")
    parent_references = [
        _identity_reference(adapter_record_identity(row))
        for row in parent_records]
    parent_references.sort(key=lambda row: row["id"])
    return {
        "schema": BODY_SCHEMA,
        "activation": "release-candidate",
        "authority": ADAPTER_AUTHORITY,
        "adapter_profile": _LEVEL[level]["adapter_profile"],
        "route": route_data["route"],
        "record_level": level,
        "closure_manifest_id": resolved.manifest["manifest_id"],
        "closure_root": _copy_exact(route_data["assembly_reference"]),
        "receipt_state": _copy_exact(route_data["state_reference"]),
        "receipt_root": _copy_exact(route_data["receipt_root_reference"]),
        "runtime_contract": _copy_exact(
            route_data["runtime_contract_reference"]),
        "source_role": role,
        "source_receipt_reference": _copy_exact(receipt_reference),
        "source_receipt": _copy_exact(receipt),
        "source_parent_receipt_ids": _copy_exact(
            receipt["body"]["parent_receipt_ids"]),
        "source_presentation": _copy_exact(source_reference),
        "predicate_projection": _predicate_projection(receipt, level),
        "transport_profile": TRANSPORT_PROFILE,
        "logical_coordinates": logical,
        "primary_artifact": {
            "role": "subject_coordinates",
            "artifact_profile": _LEVEL[level]["primary_artifact_profile"],
            "artifact": _identity_reference(primary),
        },
        "parent_adapter_records": parent_references,
        "outcome": "PROVED_PRESENTATION_VALIDITY",
        "complete_source_receipt_binding": True,
        "complete_coordinate_projection": True,
        "complete_parent_accounting": True,
        "category_algebra_recomputed": False,
        "claim_scope": _scope_boundary(),
        "record_is_scientific_claim": False,
        "independent_evidence_claimed": False,
        "scientific_authority": False,
        "category_identity_authority": False,
        "equivalence_authority": False,
        "admission_authority": False,
        "current_view_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def _build_record(
        resolved, route_data, level, role, receipt, receipt_reference,
        coordinates, parent_records):
    payload = _record_payload(
        resolved, route_data, level, role, receipt, receipt_reference,
        coordinates, parent_records)
    identity = _mint(payload)
    document = _document(identity)
    jsonschema.validate(document, _load_schema())
    return document


def _build_adapter_records_from_route(resolved, route_data):
    if route_data["route"] == SCALAR_ROUTE:
        f_role = "fusion_parent"
        r_role = "braided_child"
    else:
        f_role = r_role = "symmetry_braided"

    f_receipt = route_data["receipts"][f_role]
    f_reference = route_data["receipt_references"][f_role]
    f_spec, _f_raw = _resolved_document(
        resolved, f_receipt["body"]["subject"],
        "CR-1 F source presentation")
    f_coordinates = _logical_coordinates(f_spec, include_r=False)
    f_record = _build_record(
        resolved, route_data, "F", f_role, f_receipt, f_reference,
        f_coordinates, ())

    r_receipt = route_data["receipts"][r_role]
    r_reference = route_data["receipt_references"][r_role]
    r_spec, _r_raw = _resolved_document(
        resolved, r_receipt["body"]["subject"],
        "CR-1 R source presentation")
    r_coordinates = _logical_coordinates(r_spec, include_r=True)
    _same_identity(
        f_coordinates["N"], r_coordinates["N"],
        "CR-1 F-to-R logical N parent")
    _same_identity(
        f_coordinates["F"], r_coordinates["F"],
        "CR-1 F-to-R logical F parent")
    if route_data["route"] == SCALAR_ROUTE and (
            r_receipt["body"]["parent_receipt_ids"] !=
            [f_receipt["receipt_id"]]):
        raise CR1SuccessorAdapterRejected(
            "scalar R receipt lost its exact F receipt parent")
    r_record = _build_record(
        resolved, route_data, "R", r_role, r_receipt, r_reference,
        r_coordinates, (f_record,))
    return (f_record, r_record)


class CR1SuccessorAdapterSession:
    """Reuse one runtime trust root inside one non-authoritative process."""

    __slots__ = (
        "_context", "_expected_by_manifest", "_manifest_by_id",
        "_resolved_by_manifest", "_sealed")

    def __init__(self):
        context = CR1_ARCHIVE._bound_context()
        object.__setattr__(self, "_context", context)
        object.__setattr__(self, "_expected_by_manifest", {})
        object.__setattr__(self, "_manifest_by_id", {})
        object.__setattr__(self, "_resolved_by_manifest", {})
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        if getattr(self, "_sealed", False):
            raise AttributeError("CR-1 successor-adapter sessions are immutable")
        object.__setattr__(self, _name, _value)

    def __reduce__(self):
        raise TypeError("CR-1 successor-adapter sessions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("CR-1 successor-adapter sessions are process-local")

    def __copy__(self):
        raise TypeError("CR-1 successor-adapter sessions cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("CR-1 successor-adapter sessions cannot be copied")

    @property
    def scientific_authority(self):
        return False

    @property
    def admission_authority(self):
        return False

    @property
    def product_writer_authority(self):
        return False

    def _expected(self, resolved):
        if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
            raise CR1SuccessorAdapterRejected(
                "receipt adaptation requires a resolved CR-1 closure")
        manifest = resolved.manifest
        manifest_id = manifest["manifest_id"]
        cached = self._expected_by_manifest.get(manifest_id)
        if cached is not None:
            if self._manifest_by_id[manifest_id] != manifest:
                raise CR1SuccessorAdapterRejected(
                    "equal closure-manifest address has unequal exact body")
            if self._resolved_by_manifest[manifest_id] is resolved:
                return cached
            # A second resolved instance is a new transaction, even when its
            # content address agrees.  Replay every adapter-relevant byte and
            # transport join before allowing the prior deterministic result.
            route_data = _route(resolved, self._context)
            repeated = _build_adapter_records_from_route(
                resolved, route_data)
            for level, supplied, wanted in zip(
                    ("F", "R"), repeated, cached):
                _same_identity(
                    supplied["canonical_identity"],
                    wanted["canonical_identity"],
                    "CR-1 repeated " + level + " adapter record")
            return cached
        route_data = _route(resolved, self._context)
        records = _build_adapter_records_from_route(resolved, route_data)
        self._manifest_by_id[manifest_id] = _copy_exact(manifest)
        self._resolved_by_manifest[manifest_id] = resolved
        self._expected_by_manifest[manifest_id] = tuple(
            _copy_exact(row) for row in records)
        return self._expected_by_manifest[manifest_id]

    def build_adapter_records(self, resolved):
        """Return exact F then R records for one session-validated closure."""
        return tuple(_copy_exact(row) for row in self._expected(resolved))

    def validate_adapter_records(self, records, resolved):
        """Compare one exact F/R pair with the session-bound expectation."""
        if not isinstance(records, (tuple, list)) or len(records) != 2:
            raise CR1SuccessorAdapterRejected(
                "CR-1 adapter requires exactly one F and one R record")
        identities = [_document_identity(row) for row in records]
        if [row["payload"].get("record_level") for row in identities] != [
                "F", "R"]:
            raise CR1SuccessorAdapterRejected(
                "CR-1 adapter records are not in exact F-to-R order")
        expected = self._expected(resolved)
        for level, supplied, wanted in zip(
                ("F", "R"), identities, expected):
            _same_identity(
                supplied, wanted["canonical_identity"],
                "CR-1 " + level + " adapter record")
        r_parent = _reference_identity(
            identities[1]["payload"]["parent_adapter_records"][0],
            "CR-1 R adapter F parent")
        _same_identity(r_parent, identities[0], "CR-1 R adapter F parent")
        return records

    def validate_adapter_record(self, document, resolved):
        """Validate one record as a member of its exact two-record route."""
        identity = _document_identity(document)
        level = identity["payload"].get("record_level")
        if level not in {"F", "R"}:
            raise CR1SuccessorAdapterRejected(
                "receipt-adapter record has an unsupported level")
        expected = self._expected(resolved)[0 if level == "F" else 1]
        _same_identity(
            identity, expected["canonical_identity"],
            "CR-1 " + level + " adapter record")
        return document


def open_adapter_session():
    """Bind one process-local runtime root for a receipt-adapter batch."""
    return CR1SuccessorAdapterSession()


def build_adapter_records(resolved):
    """Fresh-session oracle for one exact presentation-evidence route."""
    return open_adapter_session().build_adapter_records(resolved)


def validate_adapter_records(records, resolved):
    """Fresh-session replay of one exact F/R presentation-evidence pair."""
    return open_adapter_session().validate_adapter_records(records, resolved)


def validate_adapter_record(document, resolved):
    """Fresh-session replay of one exact presentation-evidence record."""
    return open_adapter_session().validate_adapter_record(document, resolved)
