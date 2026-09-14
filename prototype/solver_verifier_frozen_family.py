"""Frozen proved-parent input family for ADR 0039 C7/C8 executors.

This candidate contract binds an explicitly supplied collection of complete
presentation bytes to one positive closed-object receipt per member.  It is an
input manifest, not a solution-family, coverage, quotient, category-identity,
admission, writer, or product verdict.  A later pair-equivalence or set-claim
executor must request and prove its own proposition over these exact members.
"""

import functools
import hashlib
import os

import jsonschema

from autotqft.evidence import exact_json as CI
import solver_verifier_contract as CONTRACT


SCHEMA = "scientific-frozen-parent-family@v1-candidate"
AUTHORITY = (
    "frozen_supplied_parent_receipts_no_set_verdict_no_identity_no_writer")
CANONICALIZER = "autotqft-exact-json@v1"
DIGEST_ALGORITHM = "sha256"

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_frozen_parent_family_v1_candidate.schema.json")


class FrozenParentFamilyRejected(ValueError):
    """The supplied family or one of its exact bindings is invalid."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


@functools.lru_cache(maxsize=1)
def _schema_validator():
    with open(_SCHEMA_PATH, encoding="utf-8") as handle:
        schema = CI.loads_exact_json(handle.read())
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _manifest_id(body):
    return "frozen-parent-family-sha256-" + _sha256(CI.canonical_bytes([
        "autotqft-scientific-frozen-parent-family@v1",
        SCHEMA,
        body,
    ]))


def _artifact_bytes_match(reference, raw, label):
    if not isinstance(raw, bytes):
        raise FrozenParentFamilyRejected(label + " bytes are not frozen")
    try:
        CONTRACT.validate_artifact_reference(reference)
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise FrozenParentFamilyRejected(
            label + " reference is invalid") from exc
    if expected != reference:
        raise FrozenParentFamilyRejected(
            label + " bytes differ from their complete artifact reference")


def _validate_positive_parent(receipt, subject, proposition_profile):
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise FrozenParentFamilyRejected(
            "parent verification receipt is invalid") from exc
    body = receipt["body"]
    if (
            body["verification_scope"] != "one_closed_presentation" or
            body["verifier_role"] not in {
                "primary_exact", "dependent_exact",
                "independent_exact_replay"} or
            body["outcome"] != "PROVED" or
            body["proposition_profile"] != proposition_profile or
            body["subject"] != subject):
        raise FrozenParentFamilyRejected(
            "family member lacks its exact proved closed-object parent")
    return receipt


def validate_frozen_parent_family(document):
    """Validate portable structure without resolving any artifact locator."""
    try:
        CI.canonical_bytes(document)
        _schema_validator().validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise FrozenParentFamilyRejected(
            "frozen parent-family structural contract failed") from exc
    if document["manifest_id"] != _manifest_id(document["body"]):
        raise FrozenParentFamilyRejected(
            "frozen parent-family identity does not bind its complete body")
    body = document["body"]
    if body["authority"] != AUTHORITY:
        raise FrozenParentFamilyRejected(
            "frozen parent-family authority changed")
    members = body["members"]
    expected = sorted(
        members,
        key=lambda row: (
            row["subject"]["artifact_id"], row["parent_receipt_id"]))
    if members != expected:
        raise FrozenParentFamilyRejected(
            "frozen parent-family members are not in canonical order")
    subject_ids = [row["subject"]["artifact_id"] for row in members]
    receipt_ids = [row["parent_receipt_id"] for row in members]
    if len(subject_ids) != len(set(subject_ids)):
        raise FrozenParentFamilyRejected(
            "frozen parent-family repeats a subject identity")
    if len(receipt_ids) != len(set(receipt_ids)):
        raise FrozenParentFamilyRejected(
            "one parent receipt was assigned to more than one subject")
    for row in members:
        receipt = row["parent_receipt"]
        if (
                receipt["artifact_id"] != row["parent_receipt_id"] or
                receipt["artifact_schema"] != CONTRACT.RECEIPT_SCHEMA or
                receipt["media_type"] != "application/json"):
            raise FrozenParentFamilyRejected(
                "parent receipt reference differs from its typed identity")
    return document


def build_frozen_parent_family(member_proposition_profile, members):
    """Build a no-verdict manifest from exact subject bytes and receipts.

    Each input row has exactly ``subject_reference``, ``subject_bytes``, and
    ``receipt``.  Byte-identical subjects are rejected rather than counted as
    two members; proposal-origin coalescence belongs before this boundary.
    """
    if not isinstance(members, (list, tuple)) or not members:
        raise FrozenParentFamilyRejected(
            "a frozen parent family requires at least one member")
    rows = []
    exact_subjects = {}
    for supplied in members:
        if not isinstance(supplied, dict) or set(supplied) != {
                "subject_reference", "subject_bytes", "receipt"}:
            raise FrozenParentFamilyRejected(
                "invalid frozen parent-family build row")
        subject = _copy_exact(supplied["subject_reference"])
        raw = supplied["subject_bytes"]
        _artifact_bytes_match(subject, raw, "family subject")
        receipt = _validate_positive_parent(
            supplied["receipt"], subject, member_proposition_profile)
        byte_key = (len(raw), _sha256(raw))
        prior = exact_subjects.get(byte_key)
        if prior is not None:
            if prior != raw:
                raise FrozenParentFamilyRejected(
                    "subject digest collision has unequal exact bytes")
            raise FrozenParentFamilyRejected(
                "byte-identical subjects reached the frozen family twice")
        exact_subjects[byte_key] = raw
        receipt_reference = CONTRACT.document_reference(receipt)
        rows.append({
            "subject": subject,
            "parent_receipt": receipt_reference,
            "parent_receipt_id": receipt["receipt_id"],
        })
    rows.sort(key=lambda row: (
        row["subject"]["artifact_id"], row["parent_receipt_id"]))
    body = {
        "authority": AUTHORITY,
        "member_proposition_profile": member_proposition_profile,
        "members": rows,
        "member_set_semantics": (
            "exactly_the_supplied_frozen_members_no_solution_domain_claim"),
        "receipt_selection_semantics": (
            "one_proved_closed_object_receipt_per_member"),
        "scientific_verdict": "NONE",
        "solution_family_exhaustion_authority": False,
        "exact_equivalence_authority": False,
        "global_quotient_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": SCHEMA,
        "canonicalizer": CANONICALIZER,
        "digest_algorithm": DIGEST_ALGORITHM,
        "manifest_id": _manifest_id(body),
        "body": body,
    }
    return validate_frozen_parent_family(document)


def loads_exact_frozen_parent_family(raw_bytes):
    """Load canonical persisted bytes without accepting parser-policy drift."""
    if not isinstance(raw_bytes, bytes):
        raise FrozenParentFamilyRejected(
            "frozen parent-family input requires exact bytes")
    try:
        document = CI.loads_exact_json(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise FrozenParentFamilyRejected(
            "frozen parent-family bytes are invalid") from exc
    if CI.canonical_bytes(document) != raw_bytes:
        raise FrozenParentFamilyRejected(
            "persisted frozen parent-family bytes are not canonical")
    return validate_frozen_parent_family(document)


class ResolvedFrozenParentFamily:
    """Process-local exact-byte capability; it has no receipt authority."""

    __slots__ = ("_manifest_bytes", "_member_ids", "_member_bytes")

    def __init__(self, manifest_bytes, member_ids, member_bytes):
        self._manifest_bytes = manifest_bytes
        self._member_ids = member_ids
        self._member_bytes = member_bytes

    def __reduce__(self):
        raise TypeError("resolved frozen parent families are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("resolved frozen parent families are process-local")

    def __copy__(self):
        raise TypeError("resolved frozen parent families cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("resolved frozen parent families cannot be copied")

    @property
    def member_ids(self):
        return self._member_ids

    @property
    def manifest_id(self):
        return self.manifest_document()["manifest_id"]

    @property
    def member_proposition_profile(self):
        return self.manifest_document()["body"][
            "member_proposition_profile"]

    def manifest_document(self):
        """Return a newly parsed portable manifest, never this capability."""
        return loads_exact_frozen_parent_family(self._manifest_bytes)

    def manifest_reference(self):
        """Bind the exact portable manifest bytes without granting authority."""
        return CONTRACT.artifact_reference(
            self.manifest_id, SCHEMA, self._manifest_bytes,
            media_type="application/json")

    def subject_bytes(self, artifact_id):
        try:
            return self._member_bytes[artifact_id][0]
        except KeyError as exc:
            raise FrozenParentFamilyRejected(
                "subject is outside the frozen parent family") from exc

    def parent_receipt(self, artifact_id):
        try:
            raw = self._member_bytes[artifact_id][1]
        except KeyError as exc:
            raise FrozenParentFamilyRejected(
                "subject is outside the frozen parent family") from exc
        return CONTRACT.loads_exact_document(raw)

    def pair(self, left_artifact_id, right_artifact_id):
        if left_artifact_id == right_artifact_id:
            raise FrozenParentFamilyRejected(
                "an exact equivalence pair requires two supplied members")
        return (
            (left_artifact_id, self.subject_bytes(left_artifact_id),
             self.parent_receipt(left_artifact_id)),
            (right_artifact_id, self.subject_bytes(right_artifact_id),
             self.parent_receipt(right_artifact_id)),
        )


def resolve_frozen_parent_family(
        document, *, subject_bytes_by_id, receipt_bytes_by_id):
    """Resolve exactly the manifest members and their positive parent bytes."""
    validate_frozen_parent_family(document)
    if not isinstance(subject_bytes_by_id, dict) or not isinstance(
            receipt_bytes_by_id, dict):
        raise FrozenParentFamilyRejected(
            "frozen parent-family resolver requires two exact byte maps")
    members = document["body"]["members"]
    expected_subjects = {
        row["subject"]["artifact_id"] for row in members}
    expected_receipts = {row["parent_receipt_id"] for row in members}
    if set(subject_bytes_by_id) != expected_subjects:
        raise FrozenParentFamilyRejected(
            "subject resolver scope differs from the frozen family")
    if set(receipt_bytes_by_id) != expected_receipts:
        raise FrozenParentFamilyRejected(
            "receipt resolver scope differs from the frozen family")

    profile = document["body"]["member_proposition_profile"]
    resolved = {}
    exact_subjects = {}
    for row in members:
        subject = row["subject"]
        subject_id = subject["artifact_id"]
        subject_raw = subject_bytes_by_id[subject_id]
        _artifact_bytes_match(subject, subject_raw, "resolved family subject")
        byte_key = (len(subject_raw), _sha256(subject_raw))
        prior = exact_subjects.get(byte_key)
        if prior is not None:
            if prior != subject_raw:
                raise FrozenParentFamilyRejected(
                    "resolved subject digest collision has unequal exact bytes")
            raise FrozenParentFamilyRejected(
                "resolved family contains byte-identical subjects")
        exact_subjects[byte_key] = subject_raw

        receipt_raw = receipt_bytes_by_id[row["parent_receipt_id"]]
        try:
            receipt = CONTRACT.loads_exact_document(receipt_raw)
        except (TypeError, ValueError) as exc:
            raise FrozenParentFamilyRejected(
                "resolved parent receipt bytes are invalid") from exc
        receipt_reference = CONTRACT.document_reference(receipt)
        if receipt_reference != row["parent_receipt"]:
            raise FrozenParentFamilyRejected(
                "resolved parent receipt differs from its frozen reference")
        _validate_positive_parent(receipt, subject, profile)
        resolved[subject_id] = (subject_raw, receipt_raw)

    manifest_bytes = CI.canonical_bytes(document)
    return ResolvedFrozenParentFamily(
        manifest_bytes,
        tuple(row["subject"]["artifact_id"] for row in members),
        resolved)
