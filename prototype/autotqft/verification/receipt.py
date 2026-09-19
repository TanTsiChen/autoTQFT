"""Scoped exact receipt contracts with a primary-only closed-object boundary."""

from __future__ import annotations

import functools
import hashlib
import json
import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE


SCHEMA = "scientific-verification-receipt@v1-candidate"
_AUTHORITY = "scoped_exact_candidate_receipt_no_admission_no_writer_no_product"
_CANONICALIZER = "autotqft-exact-json@v1"
_DIGEST_ALGORITHM = "sha256"
OUTCOMES = {
    "PROVED", "DISPROVED", "INPUT_INVALID", "INPUT_INCOMPLETE",
    "UNRESOLVED", "UNSUPPORTED", "RESOURCE_STOPPED", "INTERRUPTED",
    "IMPLEMENTATION_FAILURE",
}
_COST_CLASSES = (
    "C0_contract_bytes", "C1_based_ring", "C2_exact_necessary_invariants",
    "C3_local_blocks", "C4_global_coherence", "C5_child_profile",
    "C6_independent_replay", "C7_identity_equivalence",
    "C8_set_claims", "C9_state_release",
)
_COST_INDEX = {name: index for index, name in enumerate(_COST_CLASSES)}
ROLE_SCOPES = {
    "primary_exact": {"one_closed_presentation"},
    # A child proposition may consume an exact positive receipt for an
    # immutable lower-rung parent.  This is neither a new primary proof nor an
    # independent replay: the child receipt must name its parent dependency
    # and may check only the additional closed coordinates/proposition.
    "dependent_exact": {"one_closed_presentation"},
    "independent_exact_replay": {"one_closed_presentation"},
    "assurance_composite_exact_replay": {
        "one_closed_presentation_assurance"},
    "set_certificate_exact_replay": {
        "declared_solution_family",
        "declared_empty_locus",
        "family_materialization_accounting",
    },
    "equivalence_certificate_exact_replay": {
        "exact_presentation_pair",
        "global_presentation_quotient",
    },
    "state_accounting_exact_replay": {"state_release_accounting"},
}

SCOPE_REQUIRED_CLASSES = {
    "one_closed_presentation_assurance": {"C6_independent_replay"},
    "exact_presentation_pair": {"C7_identity_equivalence"},
    "declared_solution_family": {"C8_set_claims"},
    "declared_empty_locus": {"C8_set_claims"},
    # A global quotient is not merely family accounting.  It must replay the
    # declared exact equivalence relation before it can close the set-level
    # quotient proposition.
    "global_presentation_quotient": {
        "C7_identity_equivalence", "C8_set_claims"},
    "family_materialization_accounting": {"C8_set_claims"},
    "state_release_accounting": {"C9_state_release"},
}

SET_CERTIFICATE_SCOPES = {
    "declared_solution_family",
    "declared_empty_locus",
    "family_materialization_accounting",
}

EQUIVALENCE_CERTIFICATE_SCOPES = {
    "exact_presentation_pair",
    "global_presentation_quotient",
}

SCOPE_MAX_CLASS = {
    "one_closed_presentation": "C5_child_profile",
    "one_closed_presentation_assurance": "C6_independent_replay",
    "exact_presentation_pair": "C7_identity_equivalence",
    "declared_solution_family": "C8_set_claims",
    "declared_empty_locus": "C8_set_claims",
    "global_presentation_quotient": "C8_set_claims",
    "family_materialization_accounting": "C8_set_claims",
    "state_release_accounting": "C9_state_release",
}

_PROTOTYPE = Path(__file__).resolve().parents[2]
_SCHEMA_PATH = (
    _PROTOTYPE / "schemas" /
    "scientific_verification_receipt_v1_candidate.schema.json")


class ReceiptRejected(ValueError):
    """An exact verification receipt crossed its declared contract."""


@dataclass(frozen=True, slots=True, init=False, eq=False)
class ReceiptEvidence:
    """One checked receipt with frozen bytes, not verification authority.

    Primary consumers require the stricter existing receipt scope. Other
    consumers still check their subject, parents and complete kernel. Reads
    return detached JSON values; they do not repeat validation of these bytes.
    """

    _receipt_raw: bytes
    _artifact_bytes: Mapping[str, bytes]

    def __init__(self, receipt, *artifact_sources, primary_only=False):
        if type(primary_only) is not bool:
            raise ReceiptRejected("receipt evidence scope selector must be boolean")
        if isinstance(receipt, bytes):
            receipt = CI.loads_canonical_document(receipt, "receipt evidence")
        (validate if primary_only else validate_scoped)(receipt)
        raw_receipt = CI.canonical_bytes(receipt)
        artifacts = {receipt["receipt_id"]: raw_receipt}
        for source in artifact_sources:
            for artifact_id, raw in source:
                if (not isinstance(artifact_id, str) or
                        not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:@/-]*", artifact_id) or
                        not isinstance(raw, bytes)):
                    raise ReceiptRejected("receipt evidence requires artifact IDs and frozen bytes")
                if artifact_id in artifacts and artifacts[artifact_id] != raw:
                    raise ReceiptRejected("receipt evidence artifact collision has unequal bytes")
                artifacts[artifact_id] = raw
        object.__setattr__(self, "_receipt_raw", raw_receipt)
        object.__setattr__(self, "_artifact_bytes", MappingProxyType(artifacts))

    def __reduce__(self):
        raise TypeError("receipt evidence is process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("receipt evidence is process-local")

    def __copy__(self):
        raise TypeError("receipt evidence cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("receipt evidence cannot be copied")

    @property
    def receipt(self):
        # Exact/canonical/schema/scope checks ran on construction. No mutable
        # dictionary or file survives here; ordinary JSON decoding is sufficient.
        return json.loads(self._receipt_raw)

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_bytes))

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise ReceiptRejected("artifact is outside this receipt evidence") from exc


FAMILY_SCHEMA = "scientific-frozen-parent-family@v1-candidate"
_FAMILY_AUTHORITY = "frozen_supplied_parent_receipts_no_set_verdict_no_identity_no_writer"


def _family_id(body):
    return "frozen-parent-family-sha256-" + hashlib.sha256(CI.canonical_bytes([
        "autotqft-scientific-frozen-parent-family@v1", FAMILY_SCHEMA, body])).hexdigest()


@functools.lru_cache(maxsize=1)
def _family_validator():
    path = _PROTOTYPE / "schemas/scientific_frozen_parent_family_v1_candidate.schema.json"
    return jsonschema.Draft202012Validator(CI.loads_exact_json(path.read_text(encoding="utf-8")))


def loads_supplied_parent_manifest(raw):
    """Read the original finite-member declaration; it proves no set claim.

    Persisted consumers must still resolve the members' actual positive proofs.
    This reader does not recreate an in-process parent set from a locator graph.
    """
    document = CI.loads_canonical_document(raw, "supplied positive parents")
    try:
        _family_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise ReceiptRejected("supplied parent manifest violates its finite-member contract") from exc
    body = document["body"]
    members = body["members"]
    if (document["manifest_id"] != _family_id(body) or
            members != sorted(members, key=lambda row: (
                row["subject"]["artifact_id"], row["parent_receipt_id"])) or
            len({row["subject"]["artifact_id"] for row in members}) != len(members) or
            len({row["parent_receipt_id"] for row in members}) != len(members)):
        raise ReceiptRejected("supplied parent manifest changed its exact membership")
    for row in members:
        reference = row["parent_receipt"]
        if (reference["artifact_id"] != row["parent_receipt_id"] or
                reference["artifact_schema"] != SCHEMA or
                reference["media_type"] != "application/json"):
            raise ReceiptRejected("supplied parent reference differs from its receipt identity")
    return document


@dataclass(frozen=True, slots=True, init=False, eq=False)
class SuppliedParents:
    """Check exact supplied positive parents once, without build/resolve staging.

    A positive closed-object receipt is a dependency, not proof that these
    objects exhaust any solution domain. C7 and C8 consumers retain their own
    mathematical checks. The manifest preserves the existing finite-member
    evidence format; it is not a second execution or a category identity.
    """

    _manifest_raw: bytes
    _members: Mapping[str, tuple[bytes, bytes]]
    member_proposition_profile: str

    def __init__(self, member_proposition_profile, members):
        if not isinstance(members, (list, tuple)) or not members:
            raise ReceiptRejected("supplied positive parents require a nonempty exact list")
        rows, checked, subjects, receipt_ids = [], {}, set(), set()
        for member in members:
            if type(member) is not dict or set(member) != {
                    "subject_reference", "subject_bytes", "receipt"}:
                raise ReceiptRejected("invalid supplied positive parent")
            subject, raw = member["subject_reference"], member["subject_bytes"]
            REFERENCE.validate(subject)
            if not isinstance(raw, bytes) or subject != REFERENCE.build(
                    subject["artifact_id"], subject["artifact_schema"], raw,
                    media_type=subject["media_type"]):
                raise ReceiptRejected("supplied subject differs from its exact bytes")
            receipt = member["receipt"]
            validate_scoped(receipt)
            body = receipt["body"]
            if (body["verification_scope"] != "one_closed_presentation" or
                    body["verifier_role"] not in {
                        "primary_exact", "dependent_exact", "independent_exact_replay"} or
                    body["outcome"] != "PROVED" or
                    body["proposition_profile"] != member_proposition_profile or
                    body["subject"] != subject):
                raise ReceiptRejected("supplied member lacks its exact positive closed-object proof")
            key, receipt_id = subject["artifact_id"], receipt["receipt_id"]
            if key in checked or receipt_id in receipt_ids or raw in subjects:
                raise ReceiptRejected("supplied parents repeat an identity, receipt or exact subject")
            receipt_raw = CI.canonical_bytes(receipt)
            checked[key] = (raw, receipt_raw)
            receipt_ids.add(receipt_id)
            subjects.add(raw)
            rows.append(dict(subject=subject, parent_receipt_id=receipt_id,
                parent_receipt=REFERENCE.build(receipt_id, SCHEMA, receipt_raw)))
        rows.sort(key=lambda row: (row["subject"]["artifact_id"], row["parent_receipt_id"]))
        body = {
            "authority": _FAMILY_AUTHORITY,
            "member_proposition_profile": member_proposition_profile,
            "members": rows,
            "member_set_semantics": "exactly_the_supplied_frozen_members_no_solution_domain_claim",
            "receipt_selection_semantics": "one_proved_closed_object_receipt_per_member",
            "scientific_verdict": "NONE",
            "solution_family_exhaustion_authority": False,
            "exact_equivalence_authority": False,
            "global_quotient_authority": False,
            "category_identity_authority": False,
            "admission_authority": False,
            "writer_authority": False,
            "product_authority": False,
        }
        document = dict(schema=FAMILY_SCHEMA, canonicalizer=_CANONICALIZER,
                        digest_algorithm=_DIGEST_ALGORITHM,
                        manifest_id=_family_id(body), body=body)
        object.__setattr__(self, "_manifest_raw", CI.canonical_bytes(document))
        object.__setattr__(self, "_members", MappingProxyType(dict(sorted(checked.items()))))
        object.__setattr__(self, "member_proposition_profile", member_proposition_profile)

    @property
    def member_ids(self):
        return tuple(self._members)

    def manifest_document(self):
        return json.loads(self._manifest_raw)

    def manifest_reference(self):
        return REFERENCE.build(self.manifest_document()["manifest_id"],
                               FAMILY_SCHEMA, self._manifest_raw)

    def subject_bytes(self, artifact_id):
        return self._members[artifact_id][0]

    def parent_receipt(self, artifact_id):
        return json.loads(self._members[artifact_id][1])


@functools.lru_cache(maxsize=1)
def _validator():
    schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
    return jsonschema.Draft202012Validator(schema)


def _document_digest(body):
    return hashlib.sha256(CI.canonical_bytes([
        "autotqft-scientific-execution-contract@v1", SCHEMA, body,
    ])).hexdigest()


def reuse_key(body):
    payload = {
        key: body[key]
        for key in (
            "subject", "proposition_profile", "verification_route_profile",
            "runtime_contract", "implementation", "component_closure",
            "verifier_role", "verification_scope", "parent_receipt_ids",
            "parent_implementation_ids", "predicate_plan",
            "reuse_collision_policy", "fresh_process",
            "independent_from_parent")
    }
    return "verification-reuse-sha256-" + hashlib.sha256(
        CI.canonical_bytes([
            "autotqft-verification-reuse-key@v1", payload])).hexdigest()


def _artifact_ids(references, label):
    ids = [reference["artifact_id"] for reference in references]
    if len(set(ids)) != len(ids):
        raise ReceiptRejected(label + " repeats an artifact identity")
    return ids


def _require_sorted(values, key, label):
    if values != sorted(values, key=key):
        raise ReceiptRejected(label + " is not in canonical order")


def _validate_plan(plan, scope):
    ids = [item["predicate_id"] for item in plan]
    if len(set(ids)) != len(ids):
        raise ReceiptRejected("predicate plan repeats an identity")
    seen = set()
    previous_cost = -1
    for item in plan:
        cost = _COST_INDEX[item["cost_class"]]
        if cost < previous_cost:
            raise ReceiptRejected(
                "predicate plan violates cheap-exact monotone order")
        if any(dependency not in seen for dependency in item["depends_on"]):
            raise ReceiptRejected(
                "predicate dependency is absent or appears after its consumer")
        previous_cost = cost
        seen.add(item["predicate_id"])
    if plan[0]["cost_class"] != "C0_contract_bytes":
        raise ReceiptRejected(
            "every receipt must begin with exact contract-byte validation")
    maximum = _COST_INDEX[SCOPE_MAX_CLASS[scope]]
    if any(_COST_INDEX[item["cost_class"]] > maximum for item in plan):
        raise ReceiptRejected(
            "verification receipt crossed beyond its scoped execution class")
    if scope == "one_closed_presentation_assurance" and any(
            item["cost_class"] not in {
                "C0_contract_bytes", "C6_independent_replay"}
            for item in plan):
        raise ReceiptRejected(
            "assurance composition attempted to rerun category algebra")
    if scope == "state_release_accounting" and any(
            item["cost_class"] not in {
                "C0_contract_bytes", "C9_state_release"}
            for item in plan):
        raise ReceiptRejected(
            "state or release accounting attempted category algebra")
    required = SCOPE_REQUIRED_CLASSES.get(scope, set())
    present = {item["cost_class"] for item in plan}
    if not required.issubset(present):
        raise ReceiptRejected(
            "receipt plan omits a cost class required by its scope")


def _validate_trace(plan, trace, outcome):
    if len(trace) > len(plan):
        raise ReceiptRejected("execution trace exceeds predicate plan")
    for index, trace_item in enumerate(trace):
        if trace_item["predicate_id"] != plan[index]["predicate_id"]:
            raise ReceiptRejected(
                "execution trace is not a cheap-exact plan prefix")
        if index < len(trace) - 1 and trace_item["outcome"] != "PROVED":
            raise ReceiptRejected(
                "execution continued after a non-positive exact predicate")
    if outcome == "PROVED":
        if len(trace) != len(plan) or any(
                item["outcome"] != "PROVED" for item in trace):
            raise ReceiptRejected(
                "positive receipt does not prove its complete predicate plan")
    else:
        if trace[-1]["outcome"] != outcome:
            raise ReceiptRejected(
                "receipt outcome differs from its terminal trace item")


def validate_scoped(document):
    """Validate the existing role/scope contract without executing a proof."""
    try:
        CI.canonical_bytes(document)
        _validator().validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise ReceiptRejected("receipt structural contract failed") from exc
    if document["receipt_id"] != "verification-receipt-sha256-" + _document_digest(document["body"]):
        raise ReceiptRejected("receipt identifier does not bind its complete body")
    body = document["body"]
    role = body["verifier_role"]
    scope = body["verification_scope"]
    if scope not in ROLE_SCOPES[role]:
        raise ReceiptRejected(
            "verifier role and verification scope differ")
    if body["outcome"] not in OUTCOMES:
        raise ReceiptRejected("unknown verification outcome")

    _require_sorted(body["component_closure"],
                    lambda ref: ref["artifact_id"], "component closure")
    _artifact_ids(body["component_closure"], "component closure")
    _require_sorted(body["parent_receipt_ids"], lambda value: value,
                    "parent receipt identities")
    _require_sorted(body["parent_implementation_ids"], lambda value: value,
                    "parent implementation identities")
    if role == "independent_exact_replay":
        if (len(body["parent_receipt_ids"]) != 1 or
                len(body["parent_implementation_ids"]) !=
                len(body["parent_receipt_ids"]) or
                body["independent_from_parent"] is not True or
                body["fresh_process"] is not True):
            raise ReceiptRejected(
                "independent replay lacks fresh parent implementation accounting")
        if body["implementation"]["artifact_id"] in body[
                "parent_implementation_ids"]:
            raise ReceiptRejected(
                "repeated implementation was presented as independent replay")
    elif body["independent_from_parent"] is not False:
        raise ReceiptRejected(
            "non-independent receipt asserted implementation independence")
    elif role != "assurance_composite_exact_replay" and body[
            "parent_implementation_ids"]:
        raise ReceiptRejected(
            "non-independent receipt retained an independence comparison")
    if role == "assurance_composite_exact_replay" and len(body[
            "parent_receipt_ids"]) < 2:
        raise ReceiptRejected(
            "assurance composite lacks two evidence paths")
    if role == "assurance_composite_exact_replay" and len(
            body["parent_implementation_ids"]) != len(
                body["parent_receipt_ids"]):
        raise ReceiptRejected(
            "assurance composite omitted parent implementation accounting")
    if role == "primary_exact" and body["parent_receipt_ids"]:
        raise ReceiptRejected(
            "primary one-object receipt acquired parent receipt dependencies")
    if role == "dependent_exact" and not body["parent_receipt_ids"]:
        raise ReceiptRejected(
            "dependent one-object receipt lacks a parent receipt dependency")
    if scope == "exact_presentation_pair" and len(
            body["parent_receipt_ids"]) != 2:
        raise ReceiptRejected(
            "exact presentation-pair receipt does not bind exactly two parents")
    if scope in {"declared_solution_family", "global_presentation_quotient"} and not body[
            "parent_receipt_ids"]:
        raise ReceiptRejected(
            "nonempty family receipt lacks validated presentation parents")
    if scope == "state_release_accounting" and not body[
            "parent_receipt_ids"]:
        raise ReceiptRejected(
            "state accounting receipt lacks input receipt dependencies")

    _validate_plan(body["predicate_plan"], scope)
    _validate_trace(
        body["predicate_plan"], body["execution_trace"], body["outcome"])
    if body["reuse_key"] != reuse_key(body):
        raise ReceiptRejected(
            "verification reuse key omits or changes a complete binding")
    return document


def validate(document):
    """Receive only a primary, nondependent, nonindependent closed object."""
    validate_scoped(document)
    body = document["body"]
    # The shared contract enforces parent, authority, plan and trace rules.
    # This receiver additionally excludes all other roles and fresh-process
    # historical primary receipts; it never becomes a generic receipt reader.
    if (body["verifier_role"] != "primary_exact" or
            body["verification_scope"] != "one_closed_presentation" or
            body["fresh_process"] is not False):
        raise ReceiptRejected("primary receipt crossed its one-object scope")
    for reference in (body["subject"], body["runtime_contract"],
                      body["implementation"], *body["component_closure"]):
        REFERENCE.validate(reference)
    return document


def _build(
        verifier_role, verification_scope, subject, proposition_profile,
        verification_route_profile, runtime_contract, implementation,
        component_closure, parent_receipt_ids, predicate_plan,
        execution_trace, outcome, fresh_process=False,
        independent_from_parent=False, parent_implementation_ids=None):
    """Build an explicitly selected role/scope; validate all its obligations."""
    if parent_implementation_ids is None:
        parent_implementation_ids = []
    body = {
        "authority": _AUTHORITY,
        "verifier_role": verifier_role,
        "verification_scope": verification_scope,
        "subject": CI.copy_exact(subject),
        "proposition_profile": proposition_profile,
        "verification_route_profile": verification_route_profile,
        "runtime_contract": CI.copy_exact(runtime_contract),
        "implementation": CI.copy_exact(implementation),
        "component_closure": CI.copy_exact(component_closure),
        "parent_receipt_ids": CI.copy_exact(parent_receipt_ids),
        "parent_implementation_ids": CI.copy_exact(parent_implementation_ids),
        "predicate_plan": CI.copy_exact(predicate_plan),
        "execution_trace": CI.copy_exact(execution_trace),
        "outcome": outcome,
        "reuse_key": "",
        "reuse_collision_policy": (
            "sha256_address_hit_requires_exact_artifact_byte_comparison"),
        "fresh_process": fresh_process,
        "independent_from_parent": independent_from_parent,
        "repeated_same_implementation_counts_as_independent": False,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "heuristic_pruning_used": False,
        "search_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    body["reuse_key"] = reuse_key(body)
    document = {
        "schema": SCHEMA, "canonicalizer": _CANONICALIZER,
        "digest_algorithm": _DIGEST_ALGORITHM,
        "receipt_id": "verification-receipt-sha256-" + _document_digest(body),
        "body": body,
    }
    return validate(document) if verifier_role == "primary_exact" else validate_scoped(document)


def build_primary(
        subject, proposition_profile, verification_route_profile,
        runtime_contract, implementation, component_closure, predicate_plan,
        execution_trace, outcome):
    """Build a receipt for one frozen closed presentation only."""
    return _build(
        verifier_role="primary_exact",
        verification_scope="one_closed_presentation",
        subject=subject,
        proposition_profile=proposition_profile,
        verification_route_profile=verification_route_profile,
        runtime_contract=runtime_contract,
        implementation=implementation,
        component_closure=component_closure,
        parent_receipt_ids=[],
        predicate_plan=predicate_plan,
        execution_trace=execution_trace,
        outcome=outcome,
    )


def build_dependent_object_receipt(
        subject, proposition_profile, verification_route_profile,
        runtime_contract, implementation, component_closure,
        parent_receipt_ids, predicate_plan, execution_trace, outcome,
        fresh_process=False):
    """Build one closed child receipt over exact positive parent receipts.

    The child executor must bind the supplied complete child coordinates to
    the parent subjects before checking only the new proposition.  Parent
    receipt reuse is dependency accounting, not implementation independence.
    """
    return _build(
        verifier_role="dependent_exact",
        verification_scope="one_closed_presentation",
        subject=subject,
        proposition_profile=proposition_profile,
        verification_route_profile=verification_route_profile,
        runtime_contract=runtime_contract,
        implementation=implementation,
        component_closure=component_closure,
        parent_receipt_ids=parent_receipt_ids,
        predicate_plan=predicate_plan,
        execution_trace=execution_trace,
        outcome=outcome,
        fresh_process=fresh_process,
    )


def build_independent_object_receipt(
        subject, proposition_profile, verification_route_profile,
        runtime_contract, implementation, component_closure,
        primary_receipt_id, primary_implementation_id, predicate_plan,
        execution_trace, outcome):
    """Build one fresh-process replay by a distinct exact implementation."""
    return _build(
        verifier_role="independent_exact_replay",
        verification_scope="one_closed_presentation",
        subject=subject,
        proposition_profile=proposition_profile,
        verification_route_profile=verification_route_profile,
        runtime_contract=runtime_contract,
        implementation=implementation,
        component_closure=component_closure,
        parent_receipt_ids=[primary_receipt_id],
        parent_implementation_ids=[primary_implementation_id],
        predicate_plan=predicate_plan,
        execution_trace=execution_trace,
        outcome=outcome,
        fresh_process=True,
        independent_from_parent=True,
    )


def build_assurance_composite_receipt(
        subject, proposition_profile, verification_route_profile,
        runtime_contract, implementation, component_closure,
        parent_receipt_ids, parent_implementation_ids, predicate_plan,
        execution_trace, outcome):
    """Compose independent receipts without rerunning category algebra."""
    return _build(
        verifier_role="assurance_composite_exact_replay",
        verification_scope="one_closed_presentation_assurance",
        subject=subject,
        proposition_profile=proposition_profile,
        verification_route_profile=verification_route_profile,
        runtime_contract=runtime_contract,
        implementation=implementation,
        component_closure=component_closure,
        parent_receipt_ids=parent_receipt_ids,
        parent_implementation_ids=parent_implementation_ids,
        predicate_plan=predicate_plan,
        execution_trace=execution_trace,
        outcome=outcome,
    )


def build_set_certificate_receipt(
        verification_scope, subject, proposition_profile,
        verification_route_profile, runtime_contract, implementation,
        component_closure, parent_receipt_ids, predicate_plan,
        execution_trace, outcome, fresh_process=False):
    """Replay one explicitly frozen family, emptiness, or accounting claim."""
    if verification_scope not in SET_CERTIFICATE_SCOPES:
        raise ReceiptRejected(
            "set-certificate entrypoint received a non-set scope")
    return _build(
        verifier_role="set_certificate_exact_replay",
        verification_scope=verification_scope,
        subject=subject,
        proposition_profile=proposition_profile,
        verification_route_profile=verification_route_profile,
        runtime_contract=runtime_contract,
        implementation=implementation,
        component_closure=component_closure,
        parent_receipt_ids=parent_receipt_ids,
        predicate_plan=predicate_plan,
        execution_trace=execution_trace,
        outcome=outcome,
        fresh_process=fresh_process,
    )


def build_equivalence_certificate_receipt(
        verification_scope, subject, proposition_profile,
        verification_route_profile, runtime_contract, implementation,
        component_closure, parent_receipt_ids, predicate_plan,
        execution_trace, outcome, fresh_process=False):
    """Replay one exact pair or one frozen global quotient proposition."""
    if verification_scope not in EQUIVALENCE_CERTIFICATE_SCOPES:
        raise ReceiptRejected(
            "equivalence-certificate entrypoint received a non-equivalence scope")
    return _build(
        verifier_role="equivalence_certificate_exact_replay",
        verification_scope=verification_scope,
        subject=subject,
        proposition_profile=proposition_profile,
        verification_route_profile=verification_route_profile,
        runtime_contract=runtime_contract,
        implementation=implementation,
        component_closure=component_closure,
        parent_receipt_ids=parent_receipt_ids,
        predicate_plan=predicate_plan,
        execution_trace=execution_trace,
        outcome=outcome,
        fresh_process=fresh_process,
    )


def build_state_accounting_receipt(
        subject, proposition_profile, verification_route_profile,
        runtime_contract, implementation, component_closure,
        parent_receipt_ids, predicate_plan, execution_trace, outcome,
        fresh_process=False):
    """Fold already-issued receipts without invoking category algebra."""
    return _build(
        verifier_role="state_accounting_exact_replay",
        verification_scope="state_release_accounting",
        subject=subject,
        proposition_profile=proposition_profile,
        verification_route_profile=verification_route_profile,
        runtime_contract=runtime_contract,
        implementation=implementation,
        component_closure=component_closure,
        parent_receipt_ids=parent_receipt_ids,
        predicate_plan=predicate_plan,
        execution_trace=execution_trace,
        outcome=outcome,
        fresh_process=fresh_process,
    )


def document_reference(document, *, primary_only=True):
    """Bind a receipt; the default retains the strict primary-only boundary."""
    if type(primary_only) is not bool:
        raise ReceiptRejected("receipt scope selector must be boolean")
    (validate if primary_only else validate_scoped)(document)
    raw = CI.canonical_bytes(document)
    return REFERENCE.build(document["receipt_id"], SCHEMA, raw)


def loads_exact_document(raw, *, primary_only=True):
    """Read exact bytes without silently widening the ordinary primary scope."""
    if type(primary_only) is not bool:
        raise ReceiptRejected("receipt scope selector must be boolean")
    try:
        document = CI.loads_canonical_document(raw, "primary receipt")
    except (UnicodeError, ValueError) as exc:
        raise ReceiptRejected("primary receipt is not a canonical exact JSON object") from exc
    return (validate if primary_only else validate_scoped)(document)


def recorded_kernel(receipt, read_artifact, *, schema):
    """Join a recorded kernel to its scoped receipt, without current-source checks.

    The consumer still checks the selected mathematical profile and accounting.
    """
    validate_scoped(receipt)
    references = {}
    for row in receipt["body"]["execution_trace"]:
        for ref in row["evidence_artifacts"]:
            if ref["artifact_schema"] != schema:
                continue
            key = ref["artifact_id"]
            if key in references and references[key] != ref:
                raise ReceiptRejected("recorded kernel has conflicting references")
            references[key] = ref
    if len(references) != 1:
        raise ReceiptRejected("receipt must name exactly one selected kernel")
    ref = next(iter(references.values()))
    raw = read_artifact(ref["artifact_id"])
    if REFERENCE.build(ref["artifact_id"], schema, raw,
            media_type=ref["media_type"]) != ref:
        raise ReceiptRejected("recorded kernel bytes differ from their reference")
    kernel = CI.loads_canonical_document(raw, "recorded kernel")
    if (not isinstance(kernel, dict) or kernel.get("schema") != schema or
            kernel.get("outcome") != receipt["body"]["outcome"]):
        raise ReceiptRejected("recorded kernel contradicts its receipt")
    return kernel


def artifact_references(receipt):
    """Collect all references from a checked receipt, rejecting unequal aliases."""
    body = receipt["body"]
    references = {}
    for reference in (
            [body["subject"], body["runtime_contract"], body["implementation"]] +
            body["component_closure"] +
            [reference for row in body["execution_trace"]
             for reference in row["evidence_artifacts"]]):
        identity = reference["artifact_id"]
        if identity in references and references[identity] != reference:
            raise ReceiptRejected("receipt assigns unequal references to one identity")
        references[identity] = reference
    return references
