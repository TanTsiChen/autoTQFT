"""No-verdict supplied-parent families and declared C7/C8 solution-domain inputs.

A supplied frozen positive family binds complete members and positive parent
receipts for C7, but is never evidence that it is exhaustive. A declared domain
additionally binds the exact enumeration request, lossless proposal bundle,
every proposal's scoped object receipt and an untrusted coverage candidate.
Those bytes are inputs for a later profile-specific C8 checker, not a coverage,
quotient, identity, admission or writer verdict. Empty-domain inputs retain
their separate schema, exact zero-proposal accounting, F-parent join and
independent emptiness requirement.
"""

from autotqft.completion import contract as COMPLETION
import functools
import hashlib
import os

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.verification import local_batch as CHILD
import solver_verifier_contract as CONTRACT


FAMILY_SCHEMA = "scientific-frozen-parent-family@v1-candidate"
FAMILY_AUTHORITY = (
    "frozen_supplied_parent_receipts_no_set_verdict_no_identity_no_writer")
SCHEMA = "scientific-solution-domain-family-input@v1-candidate"
AUTHORITY = (
    "declared_domain_c8_input_only_no_coverage_verdict_no_identity_no_writer")
EMPTY_SCHEMA = "scientific-empty-solution-domain-input@v1-candidate"
EMPTY_AUTHORITY = (
    "declared_empty_domain_c8_input_only_no_emptiness_verdict_no_identity_no_writer")
EMPTY_READY = "READY_FOR_EMPTY_C8_CERTIFICATE_REPLAY"
EMPTY_CANDIDATE_SCHEMA = "scientific-scalar-braiding-coverage-candidate@v1-candidate"
EMPTY_MEMBER_PROPOSITION_PROFILE = "braided-fusion-category-validity@v1"
CANONICALIZER = "autotqft-exact-json@v1"
DIGEST_ALGORITHM = "sha256"
READY = "READY_FOR_C8_CERTIFICATE_REPLAY"
NONTERMINAL = "NONTERMINAL_PROPOSAL_DISPOSITIONS"
EMBEDDED_CANDIDATE = "embedded_in_solver_normal_return_bundle"
POST_ARCHIVE_CANDIDATE = "post_archive_independent_candidate"
TERMINAL_OBJECT_OUTCOMES = {"PROVED", "DISPROVED", "INPUT_INVALID"}

_HERE = os.path.dirname(os.path.abspath(__file__))


class SolutionDomainInputRejected(ValueError):
    """The declared-domain input or one of its exact links is inconsistent."""


class FrozenParentFamilyRejected(ValueError):
    """The supplied family or one of its exact bindings is invalid."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


@functools.lru_cache(maxsize=3)
def _schema_validator(schema=SCHEMA):
    name = {
        FAMILY_SCHEMA: "frozen_parent_family",
        SCHEMA: "solution_domain_family_input",
        EMPTY_SCHEMA: "empty_solution_domain_input",
    }[schema]
    path = os.path.join(
        _HERE, "schemas", "scientific_" + name + "_v1_candidate.schema.json")
    with open(path, encoding="utf-8") as handle:
        document = CI.loads_exact_json(handle.read())
    jsonschema.Draft202012Validator.check_schema(document)
    return jsonschema.Draft202012Validator(document)


def _input_id(body, *, empty=False):
    profile = "empty-solution-domain-input" if empty else "solution-domain-family-input"
    return profile + "-sha256-" + _sha256(CI.canonical_bytes([
        "autotqft-scientific-" + profile + "@v1",
        EMPTY_SCHEMA if empty else SCHEMA, body]))


def _document_reference(document, id_field):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document[id_field], document["schema"], raw)


def _artifact_bytes_match(
        reference, raw, label, *, error=SolutionDomainInputRejected):
    if not isinstance(raw, bytes):
        raise error(label + " bytes are not frozen")
    try:
        CONTRACT.validate_artifact_reference(reference)
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (TypeError, ValueError, KeyError) as exc:
        raise error(
            label + " artifact reference is invalid") from exc
    if reference != expected:
        raise error(
            label + " bytes differ from their artifact reference")


def _put_artifact(store, artifact_id, raw):
    prior = store.get(artifact_id)
    if prior is not None and prior != raw:
        raise SolutionDomainInputRejected(
            "artifact identity collision has unequal exact bytes")
    store[artifact_id] = raw


def _family_id(body):
    return "frozen-parent-family-sha256-" + _sha256(CI.canonical_bytes([
        "autotqft-scientific-frozen-parent-family@v1",
        FAMILY_SCHEMA,
        body,
    ]))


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
        _schema_validator(FAMILY_SCHEMA).validate(document)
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
        receipt_reference = CONTRACT.document_reference(receipt)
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
    if not isinstance(raw, bytes):
        raise error(label + " requires exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise error(label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise error(label + " bytes are not canonical")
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
        return _copy_exact(self._manifest)

    def manifest_reference(self):
        """Bind the exact portable manifest bytes without granting authority."""
        return CONTRACT.artifact_reference(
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


def validate_solution_domain_family_input(document):
    """Validate portable structure without resolving artifact locators."""
    try:
        CI.canonical_bytes(document)
        _schema_validator().validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise SolutionDomainInputRejected(
            "solution-domain family input structural contract failed") from exc
    if document["input_id"] != _input_id(document["body"]):
        raise SolutionDomainInputRejected(
            "solution-domain family input identity is stale")
    body = document["body"]
    if body["authority"] != AUTHORITY:
        raise SolutionDomainInputRejected(
            "solution-domain family input authority changed")
    typed = (
        ("solver_request", CONTRACT.REQUEST_SCHEMA),
        ("solver_proposal_bundle", CONTRACT.BUNDLE_SCHEMA),
        ("frozen_positive_family", FAMILY_SCHEMA),
    )
    try:
        for field, schema in typed:
            reference = body[field]
            CONTRACT.validate_artifact_reference(reference)
            if reference["artifact_schema"] != schema:
                raise SolutionDomainInputRejected(
                    field + " artifact schema changed")
        CONTRACT.validate_artifact_reference(
            body["coverage_certificate_candidate"])
    except (TypeError, ValueError, KeyError) as exc:
        if isinstance(exc, SolutionDomainInputRejected):
            raise
        raise SolutionDomainInputRejected(
            "solution-domain family input has an invalid reference") from exc
    if body["coverage_candidate_binding"] not in {
            EMBEDDED_CANDIDATE, POST_ARCHIVE_CANDIDATE}:
        raise SolutionDomainInputRejected(
            "coverage candidate binding has unknown provenance")
    dispositions = body["proposal_dispositions"]
    expected = sorted(
        dispositions,
        key=lambda row: row["proposal_artifact"]["artifact_id"])
    if dispositions != expected:
        raise SolutionDomainInputRejected(
            "proposal dispositions are not in canonical order")
    proposal_ids = [
        row["proposal_artifact"]["artifact_id"] for row in dispositions]
    receipt_ids = [row["object_receipt_id"] for row in dispositions]
    if len(proposal_ids) != len(set(proposal_ids)):
        raise SolutionDomainInputRejected(
            "one proposal received more than one disposition")
    if len(receipt_ids) != len(set(receipt_ids)):
        raise SolutionDomainInputRejected(
            "one object receipt was assigned to more than one proposal")
    for row in dispositions:
        try:
            CONTRACT.validate_artifact_reference(row["proposal_artifact"])
            CONTRACT.validate_artifact_reference(row["object_receipt"])
        except (TypeError, ValueError, KeyError) as exc:
            raise SolutionDomainInputRejected(
                "proposal disposition reference is invalid") from exc
        if (
                row["object_receipt"]["artifact_id"] !=
                row["object_receipt_id"] or
                row["object_receipt"]["artifact_schema"] !=
                CONTRACT.RECEIPT_SCHEMA):
            raise SolutionDomainInputRejected(
                "proposal disposition receipt identity changed")
    positive = sorted(
        row["proposal_artifact"]["artifact_id"]
        for row in dispositions if row["outcome"] == "PROVED")
    if body["positive_subject_ids"] != positive:
        raise SolutionDomainInputRejected(
            "positive-family identities differ from proved dispositions")
    readiness = (
        READY if all(row["outcome"] in TERMINAL_OBJECT_OUTCOMES
                     for row in dispositions) else NONTERMINAL)
    if body["c8_replay_readiness"] != readiness:
        raise SolutionDomainInputRejected(
            "C8 replay readiness differs from proposal dispositions")
    return document


def build_solution_domain_family_input(
        request, bundle, resolved_positive_family, *,
        coverage_candidate_bytes, disposition_receipts_by_proposal_id,
        coverage_candidate_binding=EMBEDDED_CANDIDATE,
        coverage_candidate_reference=None):
    """Build one C8 input manifest without checking its coverage candidate."""
    try:
        COMPLETION.validate_request(request)
        COMPLETION.validate_bundle(bundle, request)
    except (TypeError, ValueError) as exc:
        raise SolutionDomainInputRejected(
            "solver request or proposal bundle is invalid") from exc
    if request["body"]["query_kind"] != (
            "enumerate_declared_finite_solution_domain"):
        raise SolutionDomainInputRejected(
            "solution-family C8 input requires an enumeration request")
    bundle_body = bundle["body"]
    if (
            bundle_body["execution_outcome"] != "COMPLETED" or
            bundle_body["materialization_accounting"][
                "all_raw_candidate_dispositions_accounted"] is not True):
        raise SolutionDomainInputRejected(
            "coverage replay requires completed raw-candidate accounting")
    if not isinstance(
            resolved_positive_family, ResolvedFrozenParentFamily):
        raise SolutionDomainInputRejected(
            "solution-family input requires a resolved positive family")

    bundled_coverage = [
        row for row in bundle_body["certificate_candidates"]
        if row["certificate_kind"] == "solution_family_coverage"]
    if coverage_candidate_binding == EMBEDDED_CANDIDATE:
        coverage_matches = [
            row for row in bundled_coverage
            if isinstance(coverage_candidate_bytes, bytes) and
            row["artifact"]["byte_count"] == len(coverage_candidate_bytes) and
            row["artifact"]["sha256"] == _sha256(coverage_candidate_bytes)]
        if len(coverage_matches) != 1 or coverage_candidate_reference is not None:
            raise SolutionDomainInputRejected(
                "one exact bundled coverage candidate was not selected")
        coverage_reference = coverage_matches[0]["artifact"]
    elif coverage_candidate_binding == POST_ARCHIVE_CANDIDATE:
        if bundled_coverage:
            raise SolutionDomainInputRejected(
                "post-archive coverage candidate conflicts with a bundled one")
        try:
            CONTRACT.validate_artifact_reference(
                coverage_candidate_reference)
        except (TypeError, ValueError, KeyError) as exc:
            raise SolutionDomainInputRejected(
                "post-archive coverage candidate lacks its exact reference") \
                from exc
        coverage_reference = _copy_exact(coverage_candidate_reference)
    else:
        raise SolutionDomainInputRejected(
            "coverage candidate binding has unknown provenance")
    _artifact_bytes_match(
        coverage_reference, coverage_candidate_bytes,
        "coverage certificate candidate")

    proposals = bundle_body["proposals"]
    if any(
            row["proposal_artifact"]["artifact_schema"] !=
            request["body"]["presentation_profile"]
            for row in proposals):
        raise SolutionDomainInputRejected(
            "proposal artifact profile differs from the solver request")
    proposal_by_id = {
        row["proposal_artifact"]["artifact_id"]: row
        for row in proposals}
    if not proposal_by_id:
        raise SolutionDomainInputRejected(
            "a positive solution-family input requires proposals")
    if set(disposition_receipts_by_proposal_id) != set(proposal_by_id):
        raise SolutionDomainInputRejected(
            "object receipt map differs from the proposal bundle")
    family = resolved_positive_family.manifest_document()
    member_profile = family["body"]["member_proposition_profile"]
    family_rows = {
        row["subject"]["artifact_id"]: row
        for row in family["body"]["members"]}

    dispositions = []
    proved = {}
    for proposal_id, proposal in proposal_by_id.items():
        receipt = disposition_receipts_by_proposal_id[proposal_id]
        try:
            CONTRACT.validate_verification_receipt(receipt)
        except (TypeError, ValueError) as exc:
            raise SolutionDomainInputRejected(
                "proposal object receipt is invalid") from exc
        receipt_body = receipt["body"]
        if (
                receipt_body["verification_scope"] !=
                "one_closed_presentation" or
                receipt_body["subject"] != proposal["proposal_artifact"] or
                receipt_body["proposition_profile"] != member_profile):
            raise SolutionDomainInputRejected(
                "proposal receipt proves another subject or proposition")
        receipt_reference = CONTRACT.document_reference(receipt)
        outcome = receipt_body["outcome"]
        dispositions.append({
            "proposal_artifact": _copy_exact(
                proposal["proposal_artifact"]),
            "object_receipt": receipt_reference,
            "object_receipt_id": receipt["receipt_id"],
            "outcome": outcome,
        })
        if outcome == "PROVED":
            proved[proposal_id] = receipt
    if set(proved) != set(family_rows):
        raise SolutionDomainInputRejected(
            "frozen positive family differs from proved proposals")
    for proposal_id, receipt in proved.items():
        row = family_rows[proposal_id]
        if (
                row["subject"] != proposal_by_id[proposal_id][
                    "proposal_artifact"] or
                row["parent_receipt_id"] != receipt["receipt_id"] or
                row["parent_receipt"] != CONTRACT.document_reference(
                    receipt)):
            raise SolutionDomainInputRejected(
                "positive family parent differs from its proposal receipt")

    dispositions.sort(
        key=lambda row: row["proposal_artifact"]["artifact_id"])
    positive_ids = sorted(proved)
    readiness = (
        READY if all(row["outcome"] in TERMINAL_OBJECT_OUTCOMES
                     for row in dispositions) else NONTERMINAL)
    body = {
        "authority": AUTHORITY,
        "solver_request": _document_reference(request, "request_id"),
        "solver_proposal_bundle": _document_reference(bundle, "bundle_id"),
        "frozen_positive_family": (
            resolved_positive_family.manifest_reference()),
        "coverage_certificate_candidate": _copy_exact(coverage_reference),
        "coverage_candidate_binding": coverage_candidate_binding,
        "member_proposition_profile": member_profile,
        "proposal_dispositions": dispositions,
        "positive_subject_ids": positive_ids,
        "query_kind": "enumerate_declared_finite_solution_domain",
        "domain_semantics": (
            "exact_solver_request_coordinate_domain_not_resource_window"),
        "terminal_disposition_semantics": (
            "every_distinct_materialized_proposal_has_one_scoped_object_receipt"),
        "positive_family_semantics": (
            "exactly_proved_proposals_only_not_yet_a_coverage_verdict"),
        "c8_replay_readiness": readiness,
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
        "input_id": _input_id(body),
        "body": body,
    }
    return validate_solution_domain_family_input(document)


def loads_exact_solution_domain_family_input(raw_bytes):
    return _load_exact_input(raw_bytes, validate_solution_domain_family_input,
                             SolutionDomainInputRejected, "solution-domain input")


class ResolvedSolutionDomainInput:
    """Frozen family or empty-domain bytes; the profile is not a verdict."""

    __slots__ = ("_document", "_artifact_bytes")

    def __init__(self, document_bytes, artifact_bytes):
        self._document = CI.loads_exact_json(document_bytes.decode("utf-8"))
        self._artifact_bytes = dict(artifact_bytes)

    @property
    def document(self):
        return _copy_exact(self._document)

    @property
    def c8_replay_readiness(self):
        return self._document["body"]["c8_replay_readiness"]

    @property
    def artifact_ids(self):
        """Return the complete closed artifact universe of this capability."""
        return tuple(sorted(self._artifact_bytes))

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise SolutionDomainInputRejected(
                "artifact is outside the resolved solution-domain input") from exc


def resolve_solution_domain_family_input(
        document, *, request_bytes, bundle_bytes, resolved_positive_family,
        coverage_candidate_bytes, proposal_bytes_by_id,
        receipt_bytes_by_id, request_domain_bytes_by_id):
    """Resolve exactly every artifact required before a profile-specific C8 replay."""
    validate_solution_domain_family_input(document)
    if not isinstance(
            resolved_positive_family, ResolvedFrozenParentFamily):
        raise SolutionDomainInputRejected(
            "C8 resolver requires the exact frozen positive family capability")
    if not isinstance(request_domain_bytes_by_id, dict):
        raise SolutionDomainInputRejected(
            "C8 resolver requires the exact request-domain artifact map")
    try:
        request = CONTRACT.loads_exact_document(request_bytes)
        bundle = CONTRACT.loads_exact_document(
            bundle_bytes, linked_request=request)
    except (TypeError, ValueError) as exc:
        raise SolutionDomainInputRejected(
            "resolved solver request or bundle bytes are invalid") from exc
    body = document["body"]
    if _document_reference(request, "request_id") != body["solver_request"]:
        raise SolutionDomainInputRejected(
            "resolved solver request differs from the C8 input")
    if _document_reference(bundle, "bundle_id") != body[
            "solver_proposal_bundle"]:
        raise SolutionDomainInputRejected(
            "resolved solver bundle differs from the C8 input")
    if resolved_positive_family.manifest_reference() != body[
            "frozen_positive_family"]:
        raise SolutionDomainInputRejected(
            "resolved positive family differs from the C8 input")
    _artifact_bytes_match(
        body["coverage_certificate_candidate"], coverage_candidate_bytes,
        "resolved coverage candidate")

    dispositions = body["proposal_dispositions"]
    bundle_proposals = {
        row["proposal_artifact"]["artifact_id"]:
            row["proposal_artifact"]
        for row in bundle["body"]["proposals"]}
    disposition_proposals = {
        row["proposal_artifact"]["artifact_id"]:
            row["proposal_artifact"]
        for row in dispositions}
    if bundle_proposals != disposition_proposals:
        raise SolutionDomainInputRejected(
            "resolved proposal bundle differs from the C8 dispositions")
    bundled_coverage = [
        row["artifact"] for row in bundle["body"]["certificate_candidates"]
        if row["certificate_kind"] == "solution_family_coverage" and
        row["artifact"] == body["coverage_certificate_candidate"]]
    if body["coverage_candidate_binding"] == EMBEDDED_CANDIDATE:
        if len(bundled_coverage) != 1:
            raise SolutionDomainInputRejected(
                "resolved bundle lacks the selected coverage candidate")
    elif body["coverage_candidate_binding"] == POST_ARCHIVE_CANDIDATE:
        if bundled_coverage or any(
                row["certificate_kind"] == "solution_family_coverage"
                for row in bundle["body"]["certificate_candidates"]):
            raise SolutionDomainInputRejected(
                "resolved post-archive candidate was also embedded in bundle")
    else:
        raise SolutionDomainInputRejected(
            "resolved coverage candidate binding is unknown")
    proposal_ids = {
        row["proposal_artifact"]["artifact_id"] for row in dispositions}
    receipt_ids = {row["object_receipt_id"] for row in dispositions}
    if set(proposal_bytes_by_id) != proposal_ids:
        raise SolutionDomainInputRejected(
            "resolved proposal byte map differs from the C8 input")
    if set(receipt_bytes_by_id) != receipt_ids:
        raise SolutionDomainInputRejected(
            "resolved receipt byte map differs from the C8 input")
    artifacts = {}
    _put_artifact(
        artifacts, body["solver_request"]["artifact_id"], request_bytes)
    _put_artifact(
        artifacts, body["solver_proposal_bundle"]["artifact_id"],
        bundle_bytes)
    _put_artifact(
        artifacts, body["frozen_positive_family"]["artifact_id"],
        CI.canonical_bytes(resolved_positive_family.manifest_document()))
    _put_artifact(
        artifacts, body["coverage_certificate_candidate"]["artifact_id"],
        coverage_candidate_bytes)

    request_domain_references = {}
    for reference in [
            *request["body"]["input_artifacts"],
            request["body"]["exact_coordinate_domain"]]:
        artifact_id = reference["artifact_id"]
        prior = request_domain_references.get(artifact_id)
        if prior is not None and prior != reference:
            raise SolutionDomainInputRejected(
                "one request-domain identity has unequal artifact references")
        request_domain_references[artifact_id] = reference
    if set(request_domain_bytes_by_id) != set(request_domain_references):
        raise SolutionDomainInputRejected(
            "resolved request-domain byte map differs from the solver request")
    for artifact_id, reference in request_domain_references.items():
        raw = request_domain_bytes_by_id[artifact_id]
        _artifact_bytes_match(
            reference, raw, "resolved request-domain artifact")
        _put_artifact(artifacts, artifact_id, raw)
    for row in dispositions:
        proposal_id = row["proposal_artifact"]["artifact_id"]
        proposal_raw = proposal_bytes_by_id[proposal_id]
        _artifact_bytes_match(
            row["proposal_artifact"], proposal_raw,
            "resolved proposal")
        receipt_raw = receipt_bytes_by_id[row["object_receipt_id"]]
        try:
            receipt = CONTRACT.loads_exact_document(receipt_raw)
        except (TypeError, ValueError) as exc:
            raise SolutionDomainInputRejected(
                "resolved object receipt bytes are invalid") from exc
        if (
                CONTRACT.document_reference(receipt) !=
                row["object_receipt"] or
                receipt["body"]["subject"] != row["proposal_artifact"] or
                receipt["body"]["outcome"] != row["outcome"] or
                receipt["body"]["proposition_profile"] !=
                body["member_proposition_profile"]):
            raise SolutionDomainInputRejected(
                "resolved object receipt differs from its disposition")
        _put_artifact(artifacts, proposal_id, proposal_raw)
        _put_artifact(
            artifacts, row["object_receipt_id"], receipt_raw)

    family = resolved_positive_family.manifest_document()
    family_ids = {
        row["subject"]["artifact_id"] for row in family["body"]["members"]}
    if family_ids != set(body["positive_subject_ids"]):
        raise SolutionDomainInputRejected(
            "resolved positive family differs from proved dispositions")
    for subject_id in family_ids:
        if resolved_positive_family.subject_bytes(subject_id) != (
                proposal_bytes_by_id[subject_id]):
            raise SolutionDomainInputRejected(
                "positive-family bytes differ from proposal bytes")

    for reference, raw in (
            (body["solver_request"], request_bytes),
            (body["solver_proposal_bundle"], bundle_bytes),
            (body["frozen_positive_family"], artifacts[
                body["frozen_positive_family"]["artifact_id"]])):
        _artifact_bytes_match(reference, raw, "resolved C8 input")
    return ResolvedSolutionDomainInput(
        CI.canonical_bytes(document), artifacts)


def validate_empty_solution_domain_input(document):
    try:
        CI.canonical_bytes(document)
        _schema_validator(EMPTY_SCHEMA).validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise SolutionDomainInputRejected(
            "empty solution-domain input structural contract failed") from exc
    if document["input_id"] != _input_id(document["body"], empty=True):
        raise SolutionDomainInputRejected(
            "empty solution-domain input identity is stale")
    body = document["body"]
    if body["authority"] != EMPTY_AUTHORITY:
        raise SolutionDomainInputRejected(
            "empty solution-domain input authority changed")
    try:
        for field in (
                "solver_request", "solver_proposal_bundle",
                "coverage_certificate_candidate", "fusion_parent_subject",
                "fusion_parent_receipt"):
            CONTRACT.validate_artifact_reference(body[field])
    except (KeyError, TypeError, ValueError) as exc:
        raise SolutionDomainInputRejected(
            "empty solution-domain input has an invalid reference") from exc
    if (
            body["solver_request"]["artifact_schema"] !=
                CONTRACT.REQUEST_SCHEMA or
            body["solver_proposal_bundle"]["artifact_schema"] !=
                CONTRACT.BUNDLE_SCHEMA or
            body["coverage_certificate_candidate"]["artifact_schema"] !=
                EMPTY_CANDIDATE_SCHEMA or
            body["fusion_parent_receipt"]["artifact_schema"] !=
                CONTRACT.RECEIPT_SCHEMA or
            body["member_proposition_profile"] !=
                EMPTY_MEMBER_PROPOSITION_PROFILE or
            body["c8_replay_readiness"] != EMPTY_READY):
        raise SolutionDomainInputRejected(
            "empty solution-domain input binds another proposition")
    expected_query = (
        "propose_empty_domain_certificate"
        if body["coverage_candidate_binding"] == EMBEDDED_CANDIDATE else
        "enumerate_declared_finite_solution_domain")
    if body["query_kind"] != expected_query:
        raise SolutionDomainInputRejected(
            "empty candidate provenance differs from its query quantifier")
    return document


def _validated_empty_parent(parent_execution):
    try:
        (
            receipt, receipt_reference, receipt_raw,
            subject_reference, subject_raw,
        ) = CHILD.validate_fusion_parent(parent_execution)
    except (KeyError, TypeError, ValueError) as exc:
        raise SolutionDomainInputRejected(
            "empty domain requires one exact positive F-parent execution") from exc
    return (
        receipt, receipt_reference, receipt_raw,
        subject_reference, subject_raw)


def _validate_empty_request_bundle(
        request, bundle, parent_reference, parent_receipt_reference, binding,
        coverage_reference):
    try:
        COMPLETION.validate_request(request)
        COMPLETION.validate_bundle(bundle, request)
    except (TypeError, ValueError) as exc:
        raise SolutionDomainInputRejected(
            "empty domain request or bundle is invalid") from exc
    body = request["body"]
    expected_query = (
        "propose_empty_domain_certificate"
        if binding == EMBEDDED_CANDIDATE else
        "enumerate_declared_finite_solution_domain")
    expected_route = (
        "exact-scalar-hexagon-emptiness@v1"
        if binding == EMBEDDED_CANDIDATE else
        "scalar-hexagon-enumeration-normal-return-batch@v1")
    if (
            binding not in {EMBEDDED_CANDIDATE, POST_ARCHIVE_CANDIDATE} or
            body["query_kind"] != expected_query or
            body["solver_route_profile"] != expected_route or
            body["target_profile"] != EMPTY_MEMBER_PROPOSITION_PROFILE or
            body["equivalence_profile"] != "joint-fr-equivalence@v1" or
            body["exact_coordinate_domain"] != parent_reference or
            body["input_artifacts"] != [
                parent_reference, parent_receipt_reference]):
        raise SolutionDomainInputRejected(
            "empty domain request changed its parent, route, or quantifier")
    bundle_body = bundle["body"]
    accounting = bundle_body["materialization_accounting"]
    if (
            bundle_body["execution_outcome"] != "COMPLETED" or
            bundle_body["proposals"] or
            accounting["raw_engine_candidates_seen"] != 0 or
            accounting["complete_presentations_materialized"] != 0 or
            accounting["distinct_complete_presentations"] != 0 or
            accounting["emitted_distinct_proposals"] != 0 or
            accounting["all_raw_candidate_dispositions_accounted"] is not True):
        raise SolutionDomainInputRejected(
            "empty domain requires exact completed zero-proposal accounting")
    certificates = bundle_body["certificate_candidates"]
    if binding == EMBEDDED_CANDIDATE:
        expected = [{
            "certificate_kind": "empty_locus",
            "artifact": coverage_reference,
            "scientific_authority": False,
        }]
        if certificates != expected:
            raise SolutionDomainInputRejected(
                "embedded empty candidate differs from the solver bundle")
    elif certificates:
        raise SolutionDomainInputRejected(
            "post-archive empty candidate was also embedded in solver history")


def build_empty_solution_domain_input(
        request, bundle, parent_execution, *, coverage_candidate_bytes,
        coverage_candidate_binding, coverage_candidate_reference):
    """Build a no-verdict exact empty-domain C8 input manifest."""
    (
        _receipt, parent_receipt_reference, _parent_receipt_raw,
        parent_reference, _parent_raw,
    ) = _validated_empty_parent(parent_execution)
    try:
        CONTRACT.validate_artifact_reference(coverage_candidate_reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise SolutionDomainInputRejected(
            "empty coverage candidate reference is invalid") from exc
    if coverage_candidate_reference["artifact_schema"] != EMPTY_CANDIDATE_SCHEMA:
        raise SolutionDomainInputRejected(
            "empty coverage candidate has another profile")
    _artifact_bytes_match(
        coverage_candidate_reference, coverage_candidate_bytes,
        "empty coverage candidate")
    _validate_empty_request_bundle(
        request, bundle, parent_reference, parent_receipt_reference,
        coverage_candidate_binding, coverage_candidate_reference)
    request_body = request["body"]
    body = {
        "authority": EMPTY_AUTHORITY,
        "solver_request": _document_reference(request, "request_id"),
        "solver_proposal_bundle": _document_reference(bundle, "bundle_id"),
        "coverage_certificate_candidate": _copy_exact(
            coverage_candidate_reference),
        "coverage_candidate_binding": coverage_candidate_binding,
        "fusion_parent_subject": _copy_exact(parent_reference),
        "fusion_parent_receipt": _copy_exact(parent_receipt_reference),
        "member_proposition_profile": EMPTY_MEMBER_PROPOSITION_PROFILE,
        "presentation_profile": request_body["presentation_profile"],
        "query_kind": request_body["query_kind"],
        "domain_semantics": (
            "complete_exact_hexagon_coordinate_domain_over_one_exact_f_parent"),
        "zero_proposal_semantics": (
            "archived_zero_presentation_batch_requires_independent_exact_"
            "emptiness_replay"),
        "c8_replay_readiness": EMPTY_READY,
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
        "schema": EMPTY_SCHEMA,
        "canonicalizer": CANONICALIZER,
        "digest_algorithm": DIGEST_ALGORITHM,
        "input_id": _input_id(body, empty=True),
        "body": body,
    }
    return validate_empty_solution_domain_input(document)


def loads_exact_empty_solution_domain_input(raw_bytes):
    return _load_exact_input(raw_bytes, validate_empty_solution_domain_input,
                             SolutionDomainInputRejected, "empty solution-domain input")


def resolve_empty_solution_domain_input(
        document, *, request_bytes, bundle_bytes, parent_execution,
        coverage_candidate_bytes):
    """Resolve every exact artifact before the profile-specific C8 replay."""
    validate_empty_solution_domain_input(document)
    (
        _receipt, parent_receipt_reference, parent_receipt_raw,
        parent_reference, parent_raw,
    ) = _validated_empty_parent(parent_execution)
    try:
        request = CONTRACT.loads_exact_document(request_bytes)
        bundle = CONTRACT.loads_exact_document(
            bundle_bytes, linked_request=request)
    except (TypeError, ValueError) as exc:
        raise SolutionDomainInputRejected(
            "resolved empty request or bundle bytes are invalid") from exc
    body = document["body"]
    if (
            _document_reference(request, "request_id") !=
                body["solver_request"] or
            _document_reference(bundle, "bundle_id") !=
                body["solver_proposal_bundle"] or
            parent_reference != body["fusion_parent_subject"] or
            parent_receipt_reference != body["fusion_parent_receipt"]):
        raise SolutionDomainInputRejected(
            "resolved empty-domain dependencies differ from the manifest")
    _artifact_bytes_match(
        body["coverage_certificate_candidate"], coverage_candidate_bytes,
        "resolved empty coverage candidate")
    _validate_empty_request_bundle(
        request, bundle, parent_reference, parent_receipt_reference,
        body["coverage_candidate_binding"],
        body["coverage_certificate_candidate"])
    artifacts = {}
    for reference, raw in (
            (body["solver_request"], request_bytes),
            (body["solver_proposal_bundle"], bundle_bytes),
            (body["coverage_certificate_candidate"],
             coverage_candidate_bytes),
            (parent_reference, parent_raw),
            (parent_receipt_reference, parent_receipt_raw)):
        _artifact_bytes_match(reference, raw, "resolved empty-domain artifact")
        _put_artifact(artifacts, reference["artifact_id"], raw)
    return ResolvedSolutionDomainInput(
        CI.canonical_bytes(document), artifacts)
