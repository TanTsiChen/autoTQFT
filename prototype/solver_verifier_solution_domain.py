"""No-verdict C8 input boundary for one declared finite solution domain.

A supplied frozen positive family is never evidence that it is exhaustive.
This module binds it to the exact enumeration request, lossless proposal
bundle, every proposal's scoped object receipt, and one untrusted coverage
certificate candidate.  It resolves all bytes for a later profile-specific
C8 checker but issues no coverage, quotient, identity, admission, or writer
verdict itself.
"""

import functools
import hashlib
import os

import jsonschema

import canonical_identity as CI
import solver_verifier_contract as CONTRACT
import solver_verifier_frozen_family as FAMILY


SCHEMA = "scientific-solution-domain-family-input@v1-candidate"
AUTHORITY = (
    "declared_domain_c8_input_only_no_coverage_verdict_no_identity_no_writer")
CANONICALIZER = "autotqft-exact-json@v1"
DIGEST_ALGORITHM = "sha256"
READY = "READY_FOR_C8_CERTIFICATE_REPLAY"
NONTERMINAL = "NONTERMINAL_PROPOSAL_DISPOSITIONS"
EMBEDDED_CANDIDATE = "embedded_in_solver_normal_return_bundle"
POST_ARCHIVE_CANDIDATE = "post_archive_independent_candidate"
TERMINAL_OBJECT_OUTCOMES = {"PROVED", "DISPROVED", "INPUT_INVALID"}

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_solution_domain_family_input_v1_candidate.schema.json")


class SolutionDomainInputRejected(ValueError):
    """The declared-domain input or one of its exact links is inconsistent."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


@functools.lru_cache(maxsize=1)
def _schema_validator():
    with open(_SCHEMA_PATH, encoding="utf-8") as handle:
        schema = CI.loads_exact_json(handle.read())
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _input_id(body):
    return "solution-domain-family-input-sha256-" + _sha256(
        CI.canonical_bytes([
            "autotqft-scientific-solution-domain-family-input@v1",
            SCHEMA,
            body,
        ]))


def _document_reference(document, id_field):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document[id_field], document["schema"], raw)


def _artifact_bytes_match(reference, raw, label):
    if not isinstance(raw, bytes):
        raise SolutionDomainInputRejected(label + " bytes are not frozen")
    try:
        CONTRACT._validate_artifact_reference(reference)
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (TypeError, ValueError, KeyError) as exc:
        raise SolutionDomainInputRejected(
            label + " artifact reference is invalid") from exc
    if reference != expected:
        raise SolutionDomainInputRejected(
            label + " bytes differ from their artifact reference")


def _put_artifact(store, artifact_id, raw):
    prior = store.get(artifact_id)
    if prior is not None and prior != raw:
        raise SolutionDomainInputRejected(
            "artifact identity collision has unequal exact bytes")
    store[artifact_id] = raw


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
        ("frozen_positive_family", FAMILY.SCHEMA),
    )
    try:
        for field, schema in typed:
            reference = body[field]
            CONTRACT._validate_artifact_reference(reference)
            if reference["artifact_schema"] != schema:
                raise SolutionDomainInputRejected(
                    field + " artifact schema changed")
        CONTRACT._validate_artifact_reference(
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
            CONTRACT._validate_artifact_reference(row["proposal_artifact"])
            CONTRACT._validate_artifact_reference(row["object_receipt"])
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
        CONTRACT.validate_solver_request(request)
        CONTRACT.validate_solver_proposal_bundle(bundle, request)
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
            resolved_positive_family, FAMILY.ResolvedFrozenParentFamily):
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
            CONTRACT._validate_artifact_reference(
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
    if not isinstance(raw_bytes, bytes):
        raise SolutionDomainInputRejected(
            "solution-domain input requires frozen exact bytes")
    try:
        document = CI.loads_exact_json(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise SolutionDomainInputRejected(
            "solution-domain input bytes are invalid") from exc
    if CI.canonical_bytes(document) != raw_bytes:
        raise SolutionDomainInputRejected(
            "persisted solution-domain input bytes are not canonical")
    return validate_solution_domain_family_input(document)


class ResolvedSolutionDomainFamilyInput:
    """Process-local byte capability with no C8 scientific authority."""

    __slots__ = ("_document_bytes", "_artifact_bytes")

    def __init__(self, document_bytes, artifact_bytes):
        self._document_bytes = document_bytes
        self._artifact_bytes = artifact_bytes

    def __reduce__(self):
        raise TypeError("resolved solution-domain inputs are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("resolved solution-domain inputs are process-local")

    def __copy__(self):
        raise TypeError("resolved solution-domain inputs cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("resolved solution-domain inputs cannot be copied")

    @property
    def document(self):
        return loads_exact_solution_domain_family_input(self._document_bytes)

    @property
    def c8_replay_readiness(self):
        return self.document["body"]["c8_replay_readiness"]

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
            resolved_positive_family, FAMILY.ResolvedFrozenParentFamily):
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
    return ResolvedSolutionDomainFamilyInput(
        CI.canonical_bytes(document), artifacts)
