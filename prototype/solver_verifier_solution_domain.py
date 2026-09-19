"""Exact supplied positive families for C7, with no solution-domain authority.

C8 consumes original completion returns directly in verification.scalar_coverage.
A supplied family is not evidence that its members exhaust any domain.
"""

import functools
import hashlib
import os

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.verification import receipt as RECEIPT
from autotqft.evidence import reference as REFERENCE


FAMILY_SCHEMA = "scientific-frozen-parent-family@v1-candidate"
FAMILY_AUTHORITY = (
    "frozen_supplied_parent_receipts_no_set_verdict_no_identity_no_writer")
CANONICALIZER = "autotqft-exact-json@v1"
DIGEST_ALGORITHM = "sha256"
_HERE = os.path.dirname(os.path.abspath(__file__))


class FrozenParentFamilyRejected(ValueError):
    """The supplied family or one of its exact bindings is invalid."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


@functools.lru_cache(maxsize=1)
def _schema_validator():
    path = os.path.join(
        _HERE, "schemas", "scientific_frozen_parent_family_v1_candidate.schema.json")
    with open(path, encoding="utf-8") as handle:
        document = CI.loads_exact_json(handle.read())
    jsonschema.Draft202012Validator.check_schema(document)
    return jsonschema.Draft202012Validator(document)


def _artifact_bytes_match(
        reference, raw, label, *, error=FrozenParentFamilyRejected):
    if not isinstance(raw, bytes):
        raise error(label + " bytes are not frozen")
    try:
        REFERENCE.validate(reference)
        expected = REFERENCE.build(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (TypeError, ValueError, KeyError) as exc:
        raise error(
            label + " artifact reference is invalid") from exc
    if reference != expected:
        raise error(
            label + " bytes differ from their artifact reference")


def _family_id(body):
    return "frozen-parent-family-sha256-" + _sha256(CI.canonical_bytes([
        "autotqft-scientific-frozen-parent-family@v1",
        FAMILY_SCHEMA,
        body,
    ]))


def _validate_positive_parent(receipt, subject, proposition_profile):
    try:
        RECEIPT.validate_scoped(receipt)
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
    if document["manifest_id"] != _family_id(document["body"]):
        raise FrozenParentFamilyRejected(
            "frozen parent-family identity does not bind its complete body")
    body = document["body"]
    if body["authority"] != FAMILY_AUTHORITY:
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
                receipt["artifact_schema"] != RECEIPT.SCHEMA or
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
        subject = CI.copy_exact(supplied["subject_reference"])
        raw = supplied["subject_bytes"]
        _artifact_bytes_match(
            subject, raw, "family subject", error=FrozenParentFamilyRejected)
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
        receipt_reference = RECEIPT.document_reference(receipt, primary_only=False)
        rows.append({
            "subject": subject,
            "parent_receipt": receipt_reference,
            "parent_receipt_id": receipt["receipt_id"],
        })
    rows.sort(key=lambda row: (
        row["subject"]["artifact_id"], row["parent_receipt_id"]))
    body = {
        "authority": FAMILY_AUTHORITY,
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
        "schema": FAMILY_SCHEMA,
        "canonicalizer": CANONICALIZER,
        "digest_algorithm": DIGEST_ALGORITHM,
        "manifest_id": _family_id(body),
        "body": body,
    }
    return validate_frozen_parent_family(document)


def _load_exact_input(raw, validator, error, label):
    try:
        document = CI.loads_canonical_document(raw, label)
    except (UnicodeDecodeError, ValueError) as exc:
        raise error(label + " is not a canonical exact JSON object") from exc
    return validator(document)


def loads_exact_frozen_parent_family(raw_bytes):
    return _load_exact_input(raw_bytes, validate_frozen_parent_family,
                             FrozenParentFamilyRejected, "frozen parent-family input")


class ResolvedFrozenParentFamily:
    """Checked supplied-member bytes; neither the value nor its copies prove a set claim."""

    __slots__ = ("_manifest_bytes", "_manifest", "_member_ids", "_member_bytes")

    def __init__(self, manifest_bytes, member_ids, member_bytes):
        self._manifest_bytes = manifest_bytes
        self._manifest = CI.loads_exact_json(manifest_bytes.decode("utf-8"))
        self._member_ids = member_ids
        self._member_bytes = dict(member_bytes)

    @property
    def member_ids(self):
        return self._member_ids

    @property
    def manifest_id(self):
        return self._manifest["manifest_id"]

    @property
    def member_proposition_profile(self):
        return self._manifest["body"]["member_proposition_profile"]

    def manifest_document(self):
        """Return a detached view of the manifest checked by the owning resolver."""
        return CI.copy_exact(self._manifest)

    def manifest_reference(self):
        """Bind the exact portable manifest bytes without granting authority."""
        return REFERENCE.build(
            self.manifest_id, FAMILY_SCHEMA, self._manifest_bytes,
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
        return CI.loads_exact_json(raw.decode("utf-8"))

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
        _artifact_bytes_match(
            subject, subject_raw, "resolved family subject",
            error=FrozenParentFamilyRejected)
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
            receipt = RECEIPT.loads_exact_document(receipt_raw, primary_only=False)
        except (TypeError, ValueError) as exc:
            raise FrozenParentFamilyRejected(
                "resolved parent receipt bytes are invalid") from exc
        receipt_reference = RECEIPT.document_reference(receipt, primary_only=False)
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
