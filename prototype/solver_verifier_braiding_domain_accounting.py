"""Receipt-only accounting for terminal scalar R domains over a frozen F family.

Every supplied proved F presentation must end in exactly one of two disjoint
states: a proved nonempty per-parent R solution family, or a proved empty R
locus.  Positive pairs additionally require the separately replayed global
joint F/R quotient.  This layer performs exact byte/set accounting only; it
does not solve equations, replay category coherence, infer category identity,
or write database state.
"""

import functools
import hashlib
import os

import jsonschema

import canonical_identity as CI
import discovery_campaign as CAMPAIGN
import exact_runtime_attestation as RUNTIME
import solver_verifier_contract as CONTRACT
import solver_verifier_empty_solution_domain as EMPTY_DOMAIN
import solver_verifier_frozen_family as FAMILY
import solver_verifier_scalar_braiding_coverage as COVERAGE
import solver_verifier_scalar_braiding_quotient as QUOTIENT
import theory_candidate as CANDIDATE


SCHEMA = "scientific-braiding-domain-accounting-input@v1-candidate"
AUTHORITY = (
    "frozen_f_family_terminal_r_domain_accounting_input_no_algebra_no_identity_no_writer")
CANONICALIZER = "autotqft-exact-json@v1"
DIGEST_ALGORITHM = "sha256"
ACCOUNTING_SEMANTICS = (
    "exactly_one_terminal_r_domain_receipt_per_supplied_f_parent_"
    "positive_pairs_quotiented_once")
PROPOSITION_PROFILE = (
    "exact-terminal-braiding-domain-accounting-over-frozen-f-family@v1")
VERIFICATION_ROUTE_PROFILE = (
    "receipt-only-terminal-r-domain-partition-and-positive-quotient-binding@v1")
IMPLEMENTATION_SCHEMA = (
    "scientific-braiding-domain-accounting-implementation@v1-candidate")
IMPLEMENTATION_AUTHORITY = (
    "candidate_exact_receipt_only_braiding_domain_accounting_no_algebra_no_writer")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_braiding_domain_accounting_input_v1_candidate.schema.json")
_COMPONENT_FILES = (
    "prototype/solver_verifier_braiding_domain_accounting.py",
    "prototype/schemas/scientific_braiding_domain_accounting_input_v1_candidate.schema.json",
    "prototype/solver_verifier_scalar_braiding_coverage.py",
    "prototype/schemas/scientific_scalar_braiding_coverage_candidate_v1_candidate.schema.json",
    "prototype/solver_verifier_scalar_braiding_quotient.py",
    "prototype/schemas/scientific_scalar_braiding_quotient_candidate_v1_candidate.schema.json",
    "prototype/solver_verifier_solution_domain.py",
    "prototype/schemas/scientific_solution_domain_family_input_v1_candidate.schema.json",
    "prototype/solver_verifier_empty_solution_domain.py",
    "prototype/schemas/scientific_empty_solution_domain_input_v1_candidate.schema.json",
    "prototype/solver_verifier_frozen_family.py",
    "prototype/schemas/scientific_frozen_parent_family_v1_candidate.schema.json",
    "prototype/solver_verifier_contract.py",
    "prototype/schemas/scientific_solver_request_v1_candidate.schema.json",
    "prototype/schemas/scientific_solver_proposal_bundle_v1_candidate.schema.json",
    "prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json",
    "prototype/canonical_identity.py",
    "prototype/discovery_campaign.py",
    "prototype/theory_candidate.py",
    "prototype/theory_boundary_registry.json",
    "prototype/exact_runtime_attestation.py",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
)


class BraidingDomainAccountingRejected(ValueError):
    """One family member, terminal receipt, or quotient binding is invalid."""


class BraidingDomainAccountingUnavailable(RuntimeError):
    """The pinned exact runtime for the accounting receipt is unavailable."""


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
    return "braiding-domain-accounting-input-sha256-" + _sha256(
        CI.canonical_bytes([
            "autotqft-scientific-braiding-domain-accounting-input@v1",
            SCHEMA,
            body,
        ]))


def _artifact_bytes_match(reference, raw, label):
    if not isinstance(raw, bytes):
        raise BraidingDomainAccountingRejected(label + " bytes are not frozen")
    try:
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (TypeError, ValueError, KeyError) as exc:
        raise BraidingDomainAccountingRejected(
            label + " artifact reference is invalid") from exc
    if expected != reference:
        raise BraidingDomainAccountingRejected(
            label + " bytes differ from their artifact reference")


def _receipt_references(receipt):
    body = receipt["body"]
    references = [
        body["subject"], body["runtime_contract"], body["implementation"],
        *body["component_closure"],
    ]
    for row in body["execution_trace"]:
        references.extend(row["evidence_artifacts"])
    unique = {}
    for reference in references:
        artifact_id = reference["artifact_id"]
        prior = unique.get(artifact_id)
        if prior is not None and prior != reference:
            raise BraidingDomainAccountingRejected(
                "receipt evidence has an unequal artifact collision")
        unique[artifact_id] = reference
    return tuple(unique.values())


def _validated_execution_receipt(execution, expected_type, label):
    if not isinstance(execution, expected_type):
        raise BraidingDomainAccountingRejected(
            label + " lacks its process-local execution capability")
    receipt = execution.receipt
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except (TypeError, ValueError) as exc:
        raise BraidingDomainAccountingRejected(
            label + " receipt is invalid") from exc
    receipt_reference = CONTRACT.document_reference(receipt)
    try:
        receipt_raw = execution.artifact_bytes(receipt["receipt_id"])
    except (TypeError, ValueError, KeyError) as exc:
        raise BraidingDomainAccountingRejected(
            label + " execution omits its receipt bytes") from exc
    _artifact_bytes_match(receipt_reference, receipt_raw, label + " receipt")
    for reference in _receipt_references(receipt):
        try:
            raw = execution.artifact_bytes(reference["artifact_id"])
        except (TypeError, ValueError, KeyError) as exc:
            raise BraidingDomainAccountingRejected(
                label + " execution omits receipt evidence") from exc
        _artifact_bytes_match(reference, raw, label + " receipt evidence")
    return receipt, receipt_reference


def _empty_terminal(execution):
    receipt, receipt_reference = _validated_execution_receipt(
        execution, COVERAGE.ScalarBraidingCoverageExecution,
        "empty R-locus")
    receipt_body = receipt["body"]
    if (
            receipt_body["verification_scope"] != "declared_empty_locus" or
            receipt_body["proposition_profile"] !=
            COVERAGE.EMPTY_PROPOSITION_PROFILE or
            receipt_body["outcome"] != "PROVED" or
            len(receipt_body["parent_receipt_ids"]) != 1):
        raise BraidingDomainAccountingRejected(
            "empty terminal is not a positive exact R-locus receipt")
    bundle_reference = receipt_body["subject"]
    subject_raw = execution.artifact_bytes(bundle_reference["artifact_id"])
    try:
        subject = CI.loads_exact_json(subject_raw.decode("utf-8"))
        if subject.get("schema") == EMPTY_DOMAIN.SCHEMA:
            empty_input = EMPTY_DOMAIN.loads_exact_empty_solution_domain_input(
                subject_raw)
            empty_body = empty_input["body"]
            request_reference = empty_body["solver_request"]
            bundle_reference = empty_body["solver_proposal_bundle"]
            candidate_reference = empty_body[
                "coverage_certificate_candidate"]
            expected_parent_subject = empty_body["fusion_parent_subject"]
            expected_parent_receipt = empty_body["fusion_parent_receipt"]
            post_archive = True
        else:
            empty_input = None
            request_reference = subject["body"]["request_reference"]
            candidate_reference = None
            expected_parent_subject = None
            expected_parent_receipt = None
            post_archive = False
        request_raw = execution.artifact_bytes(request_reference["artifact_id"])
        bundle_raw = execution.artifact_bytes(bundle_reference["artifact_id"])
        request = CONTRACT.loads_exact_document(request_raw)
        bundle = CONTRACT.loads_exact_document(
            bundle_raw, linked_request=request)
    except (UnicodeDecodeError, TypeError, ValueError, KeyError) as exc:
        raise BraidingDomainAccountingRejected(
            "empty terminal request or bundle is not exactly resolved") from exc
    certificates = bundle["body"]["certificate_candidates"]
    if post_archive:
        if (
                certificates or empty_body["coverage_candidate_binding"] !=
                    EMPTY_DOMAIN.POST_ARCHIVE_CANDIDATE):
            raise BraidingDomainAccountingRejected(
                "post-archive empty terminal changed candidate provenance")
    else:
        if len(certificates) != 1 or certificates[0][
                "certificate_kind"] != "empty_locus":
            raise BraidingDomainAccountingRejected(
                "empty terminal bundle does not select exactly one empty claim")
        candidate_reference = certificates[0]["artifact"]
    candidate_raw = execution.artifact_bytes(
        candidate_reference["artifact_id"])
    candidate = COVERAGE.loads_exact_scalar_braiding_coverage_candidate(
        candidate_raw)
    candidate_body = candidate["body"]
    if (
            COVERAGE.candidate_reference(candidate) != candidate_reference or
            candidate_body["solver_request"] != request_reference or
            candidate_body["coverage_route"] !=
            "replayed_hexagon_empty_witness" or
            candidate_body["proposal_bindings"] or
            receipt_body["parent_receipt_ids"] != [
                candidate_body["fusion_parent_receipt"]["artifact_id"]] or
            (post_archive and (
                candidate_body["fusion_parent_subject"] !=
                    expected_parent_subject or
                candidate_body["fusion_parent_receipt"] !=
                    expected_parent_receipt))):
        raise BraidingDomainAccountingRejected(
            "empty terminal is detached from its exact F parent")
    return {
        "fusion_parent_subject": _copy_exact(
            candidate_body["fusion_parent_subject"]),
        "fusion_parent_receipt": _copy_exact(
            candidate_body["fusion_parent_receipt"]),
        "terminal_kind": "empty_locus",
        "terminal_receipt": receipt_reference,
    }, execution


def _positive_terminals(coverage_groups):
    if not isinstance(coverage_groups, (list, tuple)):
        raise BraidingDomainAccountingRejected(
            "positive R-domain groups are not an exact list")
    if not coverage_groups:
        return [], [], [], []
    try:
        portable_groups, pairs, resolved = QUOTIENT._validated_groups(
            coverage_groups)
    except (TypeError, ValueError, KeyError) as exc:
        raise BraidingDomainAccountingRejected(
            "positive R-domain groups failed their exact receipt contract") from exc
    terminals = [{
        "fusion_parent_subject": _copy_exact(
            group["fusion_parent_subject"]),
        "fusion_parent_receipt": _copy_exact(
            group["fusion_parent_receipt"]),
        "terminal_kind": "nonempty_solution_family",
        "terminal_receipt": _copy_exact(group["coverage_receipt"]),
    } for group in portable_groups]
    return terminals, portable_groups, pairs, resolved


def _validated_positive_quotient(joint_quotient_execution, groups, pairs):
    if not groups:
        if joint_quotient_execution is not None:
            raise BraidingDomainAccountingRejected(
                "an all-empty R-domain family cannot carry a positive quotient")
        return None, None, None
    receipt, receipt_reference = _validated_execution_receipt(
        joint_quotient_execution, QUOTIENT.ScalarBraidingQuotientExecution,
        "global joint F/R quotient")
    body = receipt["body"]
    if (
            body["verification_scope"] != "global_presentation_quotient" or
            body["proposition_profile"] != QUOTIENT.PROPOSITION_PROFILE or
            body["outcome"] != "PROVED"):
        raise BraidingDomainAccountingRejected(
            "positive pairs lack a proved global joint F/R quotient")
    family_reference = body["subject"]
    family_raw = joint_quotient_execution.artifact_bytes(
        family_reference["artifact_id"])
    family = FAMILY.loads_exact_frozen_parent_family(family_raw)
    if (
            family_reference != CONTRACT.artifact_reference(
                family["manifest_id"], FAMILY.SCHEMA, family_raw) or
            family["body"]["member_proposition_profile"] !=
            COVERAGE.MEMBER_PROPOSITION_PROFILE or
            {row["subject"]["artifact_id"] for row in
             family["body"]["members"]} != {
                 pair["proposal_artifact"]["artifact_id"] for pair in pairs}):
        raise BraidingDomainAccountingRejected(
            "global quotient subject differs from the positive F/R pair union")
    expected_parent_ids = sorted({
        *[group["fusion_parent_receipt"]["artifact_id"] for group in groups],
        *[group["coverage_receipt"]["artifact_id"] for group in groups],
        *[pair["child_receipt"]["artifact_id"] for pair in pairs],
    })
    if body["parent_receipt_ids"] != expected_parent_ids:
        raise BraidingDomainAccountingRejected(
            "global quotient dependency closure differs from the positive pairs")
    return family_reference, receipt_reference, joint_quotient_execution


def validate_braiding_domain_accounting_input(document):
    try:
        CI.canonical_bytes(document)
        _schema_validator().validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise BraidingDomainAccountingRejected(
            "braiding-domain accounting input structural contract failed") from exc
    if document["input_id"] != _input_id(document["body"]):
        raise BraidingDomainAccountingRejected(
            "braiding-domain accounting input identity is stale")
    body = document["body"]
    if (
            body["authority"] != AUTHORITY or
            body["accounting_semantics"] != ACCOUNTING_SEMANTICS):
        raise BraidingDomainAccountingRejected(
            "braiding-domain accounting authority or semantics changed")
    try:
        CONTRACT._validate_artifact_reference(body["fusion_parent_family"])
        if body["fusion_parent_family"]["artifact_schema"] != FAMILY.SCHEMA:
            raise BraidingDomainAccountingRejected(
                "braiding-domain parent family has another schema")
        for row in body["fusion_parent_members"]:
            CONTRACT._validate_artifact_reference(row["subject"])
            CONTRACT._validate_artifact_reference(row["parent_receipt"])
            if (
                    row["parent_receipt"]["artifact_id"] !=
                    row["parent_receipt_id"] or
                    row["parent_receipt"]["artifact_schema"] !=
                    CONTRACT.RECEIPT_SCHEMA):
                raise BraidingDomainAccountingRejected(
                    "one F parent receipt reference changed")
        for row in body["terminal_domains"]:
            for field in (
                    "fusion_parent_subject", "fusion_parent_receipt",
                    "terminal_receipt"):
                CONTRACT._validate_artifact_reference(row[field])
            if row["terminal_receipt"]["artifact_schema"] != CONTRACT.RECEIPT_SCHEMA:
                raise BraidingDomainAccountingRejected(
                    "one terminal R-domain receipt has another schema")
        for field in (
                "positive_braided_family", "global_joint_quotient_receipt"):
            if body[field] is not None:
                CONTRACT._validate_artifact_reference(body[field])
    except (TypeError, ValueError, KeyError) as exc:
        if isinstance(exc, BraidingDomainAccountingRejected):
            raise
        raise BraidingDomainAccountingRejected(
            "braiding-domain accounting contains an invalid reference") from exc
    members = body["fusion_parent_members"]
    terminals = body["terminal_domains"]
    if members != sorted(
            members, key=lambda row: row["subject"]["artifact_id"]):
        raise BraidingDomainAccountingRejected(
            "F-parent accounting members are not canonically ordered")
    if terminals != sorted(
            terminals,
            key=lambda row: row["fusion_parent_subject"]["artifact_id"]):
        raise BraidingDomainAccountingRejected(
            "terminal R-domain rows are not canonically ordered")
    member_map = {
        row["subject"]["artifact_id"]: row for row in members}
    terminal_map = {
        row["fusion_parent_subject"]["artifact_id"]: row for row in terminals}
    if len(member_map) != len(members) or len(terminal_map) != len(terminals):
        raise BraidingDomainAccountingRejected(
            "braiding-domain accounting repeats an F parent")
    if set(member_map) != set(terminal_map):
        raise BraidingDomainAccountingRejected(
            "not every supplied F parent has exactly one terminal R domain")
    for subject_id, terminal in terminal_map.items():
        member = member_map[subject_id]
        if (
                terminal["fusion_parent_subject"] != member["subject"] or
                terminal["fusion_parent_receipt"] != member["parent_receipt"]):
            raise BraidingDomainAccountingRejected(
                "one terminal R domain names the wrong F-parent receipt")
    positive = any(
        row["terminal_kind"] == "nonempty_solution_family"
        for row in terminals)
    if positive != (
            body["positive_braided_family"] is not None and
            body["global_joint_quotient_receipt"] is not None):
        raise BraidingDomainAccountingRejected(
            "positive R domains and the global quotient are not co-present")
    return document


def _resolved_dependencies(
        resolved_fusion_family, positive_coverage_groups,
        empty_domain_executions, joint_quotient_execution):
    if not isinstance(
            resolved_fusion_family, FAMILY.ResolvedFrozenParentFamily):
        raise BraidingDomainAccountingRejected(
            "braiding-domain accounting requires a resolved F-parent family")
    if resolved_fusion_family.member_proposition_profile != (
            COVERAGE.PARENT_PROPOSITION_PROFILE):
        raise BraidingDomainAccountingRejected(
            "braiding-domain accounting requires fusion-category parents")
    manifest = resolved_fusion_family.manifest_document()
    family_reference = resolved_fusion_family.manifest_reference()
    members = _copy_exact(manifest["body"]["members"])
    member_by_subject = {
        row["subject"]["artifact_id"]: row for row in members}

    positive, groups, pairs, resolved_groups = _positive_terminals(
        positive_coverage_groups)
    if not isinstance(empty_domain_executions, (list, tuple)):
        raise BraidingDomainAccountingRejected(
            "empty R-domain executions are not an exact list")
    empty = []
    resolved_empty = []
    for execution in empty_domain_executions:
        row, capability = _empty_terminal(execution)
        empty.append(row)
        resolved_empty.append(capability)
    terminals = positive + empty
    terminals.sort(key=lambda row: row["fusion_parent_subject"]["artifact_id"])
    if len({row["terminal_receipt"]["artifact_id"] for row in terminals}) != len(
            terminals):
        raise BraidingDomainAccountingRejected(
            "one terminal receipt was assigned to more than one F parent")
    for terminal in terminals:
        subject_id = terminal["fusion_parent_subject"]["artifact_id"]
        member = member_by_subject.get(subject_id)
        if member is None or (
                terminal["fusion_parent_subject"] != member["subject"] or
                terminal["fusion_parent_receipt"] != member["parent_receipt"]):
            raise BraidingDomainAccountingRejected(
                "one terminal receipt is outside the frozen F family")
    if {row["fusion_parent_subject"]["artifact_id"] for row in terminals} != set(
            member_by_subject):
        raise BraidingDomainAccountingRejected(
            "terminal receipts do not partition every frozen F parent")
    positive_family, quotient_receipt, quotient_execution = (
        _validated_positive_quotient(
            joint_quotient_execution, groups, pairs))
    body = {
        "authority": AUTHORITY,
        "fusion_parent_family": family_reference,
        "fusion_parent_members": members,
        "terminal_domains": terminals,
        "positive_braided_family": positive_family,
        "global_joint_quotient_receipt": quotient_receipt,
        "accounting_semantics": ACCOUNTING_SEMANTICS,
        "scientific_verdict": "NONE",
        "solution_family_exhaustion_authority": False,
        "exact_equivalence_authority": False,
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
    validate_braiding_domain_accounting_input(document)
    return (
        document, resolved_groups, resolved_empty, quotient_execution)


def build_braiding_domain_accounting_input(
        resolved_fusion_family, positive_coverage_groups,
        empty_domain_executions, joint_quotient_execution=None):
    """Build a portable no-verdict terminal-domain partition input."""
    document, _groups, _empty, _quotient = _resolved_dependencies(
        resolved_fusion_family, positive_coverage_groups,
        empty_domain_executions, joint_quotient_execution)
    return document


def loads_exact_braiding_domain_accounting_input(raw_bytes):
    if not isinstance(raw_bytes, bytes):
        raise BraidingDomainAccountingRejected(
            "braiding-domain accounting input requires exact bytes")
    try:
        document = CI.loads_exact_json(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise BraidingDomainAccountingRejected(
            "braiding-domain accounting input is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw_bytes:
        raise BraidingDomainAccountingRejected(
            "braiding-domain accounting input bytes are not canonical")
    return validate_braiding_domain_accounting_input(document)


def input_reference(document):
    validate_braiding_domain_accounting_input(document)
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(document["input_id"], SCHEMA, raw)


def _component_reference(relative, raw):
    logical_digest = _sha256(CI.canonical_bytes([
        "autotqft-braiding-domain-accounting-component@v1",
        relative,
        _sha256(raw),
    ]))
    suffix = relative.rsplit(".", 1)[-1]
    artifact_schema = (
        "json-schema-source@v1" if (
            suffix == "json" and (
                "/schemas/" in relative or relative.endswith(".schema.json"))) else
        "json-document-source@v1" if suffix == "json" else
        "python-source@v1" if suffix == "py" else
        "implementation-source@v1")
    media_type = "application/json" if suffix == "json" else "text/plain"
    return CONTRACT.artifact_reference(
        "braiding-domain-accounting-component-sha256-" + logical_digest,
        artifact_schema, raw, media_type=media_type)


def _implementation_snapshot():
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
            "exact-receipt-only-terminal-r-domain-accounting@v1"),
        "components": rows,
        "category_algebra_invoked": False,
        "object_validity_recomputed": False,
        "solution_coverage_recomputed": False,
        "equivalence_recomputed": False,
        "category_identity_computed": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    implementation_id = (
        "braiding-domain-accounting-implementation-sha256-" +
        _sha256(CI.canonical_bytes([
            "autotqft-braiding-domain-accounting-implementation@v1", body])))
    document = {
        "schema": IMPLEMENTATION_SCHEMA,
        "canonicalizer": CANONICALIZER,
        "digest_algorithm": DIGEST_ALGORITHM,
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
    registry = CANDIDATE._load_json_bytes(
        implementation_snapshot["prototype/theory_boundary_registry.json"],
        "theory boundary registry", allow_float=False)
    theory_controls = {
        control for entry in registry["entries"] for control in entry["controls"]}
    for key in set(CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | theory_controls | {
            "KB_DIR"}:
        clean.pop(key, None)
    return clean


def _runtime_reference(runtime):
    raw = CI.canonical_bytes(runtime)
    return CONTRACT.artifact_reference(
        runtime["attestation_id"], RUNTIME.SCHEMA, raw), raw


def _put_artifact(store, artifact_id, raw):
    prior = store.get(artifact_id)
    if prior is not None and prior != raw:
        raise BraidingDomainAccountingRejected(
            "braiding-domain accounting artifact collision has unequal bytes")
    store[artifact_id] = raw


class BraidingDomainAccountingExecution:
    """Process-local accounting receipt and its exact evidence closure."""

    __slots__ = ("_receipt_raw", "_artifact_bytes")

    def __init__(self, receipt_raw, artifact_bytes):
        self._receipt_raw = receipt_raw
        self._artifact_bytes = artifact_bytes

    def __reduce__(self):
        raise TypeError("braiding-domain accounting executions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("braiding-domain accounting executions are process-local")

    def __copy__(self):
        raise TypeError("braiding-domain accounting executions cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("braiding-domain accounting executions cannot be copied")

    @property
    def receipt(self):
        return CONTRACT.loads_exact_document(self._receipt_raw)

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_bytes))

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise BraidingDomainAccountingRejected(
                "artifact is outside this accounting execution") from exc


def execute_braiding_domain_accounting(
        input_document, resolved_fusion_family, positive_coverage_groups,
        empty_domain_executions, joint_quotient_execution=None, *,
        environment=None):
    """Certify the exact terminal partition without rerunning category algebra."""
    expected, resolved_groups, resolved_empty, resolved_quotient = (
        _resolved_dependencies(
            resolved_fusion_family, positive_coverage_groups,
            empty_domain_executions, joint_quotient_execution))
    validate_braiding_domain_accounting_input(input_document)
    if input_document != expected:
        raise BraidingDomainAccountingRejected(
            "braiding-domain accounting input differs from its capabilities")
    input_raw = CI.canonical_bytes(input_document)
    input_ref = input_reference(input_document)
    (implementation, implementation_raw, implementation_reference,
     component_closure, implementation_snapshot) = _implementation_snapshot()
    scientific_environment = _scrubbed_environment(
        environment, implementation_snapshot)
    try:
        runtime = RUNTIME.observe(
            scientific_environment,
            observation_context="braiding_domain_accounting_process",
            operational_timeout_seconds=None,
            repo=_REPO)
    except (OSError, ValueError) as exc:
        raise BraidingDomainAccountingUnavailable(
            "the pinned exact accounting runtime could not be attested") from exc
    runtime_reference, runtime_raw = _runtime_reference(runtime)

    body = input_document["body"]
    binding_references = [
        input_ref, body["fusion_parent_family"],
        *[row["subject"] for row in body["fusion_parent_members"]],
        *[row["parent_receipt"] for row in body["fusion_parent_members"]],
        *[row["terminal_receipt"] for row in body["terminal_domains"]],
    ]
    if body["positive_braided_family"] is not None:
        binding_references.extend([
            body["positive_braided_family"],
            body["global_joint_quotient_receipt"],
        ])
    unique = {}
    for reference in binding_references:
        artifact_id = reference["artifact_id"]
        prior = unique.get(artifact_id)
        if prior is not None and prior != reference:
            raise BraidingDomainAccountingRejected(
                "accounting evidence has an unequal identity collision")
        unique[artifact_id] = reference
    binding_references = sorted(
        unique.values(), key=lambda reference: reference["artifact_id"])
    terminal_evidence = sorted(
        [row["terminal_receipt"] for row in body["terminal_domains"]] +
        ([] if body["global_joint_quotient_receipt"] is None else [
            body["global_joint_quotient_receipt"]]),
        key=lambda reference: reference["artifact_id"])
    predicate_plan = [
        {
            "predicate_id": "terminal_receipt_binding",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": (
                "exact-f-family-terminal-r-receipt-and-quotient-binding@v1"),
        },
        {
            "predicate_id": "terminal_domain_partition",
            "cost_class": "C8_set_claims",
            "depends_on": ["terminal_receipt_binding"],
            "proposition": PROPOSITION_PROFILE,
        },
    ]
    execution_trace = [{
        "predicate_id": "terminal_receipt_binding",
        "outcome": "PROVED",
        "evidence_artifacts": binding_references,
    }, {
        "predicate_id": "terminal_domain_partition",
        "outcome": "PROVED",
        "evidence_artifacts": terminal_evidence,
    }]
    parent_receipt_ids = sorted({
        *[row["parent_receipt_id"] for row in body["fusion_parent_members"]],
        *[row["terminal_receipt"]["artifact_id"]
          for row in body["terminal_domains"]],
        *([] if body["global_joint_quotient_receipt"] is None else [
            body["global_joint_quotient_receipt"]["artifact_id"]]),
    })
    receipt = CONTRACT.build_set_certificate_receipt(
        verification_scope="family_materialization_accounting",
        subject=input_ref,
        proposition_profile=PROPOSITION_PROFILE,
        verification_route_profile=VERIFICATION_ROUTE_PROFILE,
        runtime_contract=runtime_reference,
        implementation=implementation_reference,
        component_closure=component_closure,
        parent_receipt_ids=parent_receipt_ids,
        predicate_plan=predicate_plan,
        execution_trace=execution_trace,
        outcome="PROVED",
        fresh_process=False)

    artifacts = {}
    family_raw = CI.canonical_bytes(
        resolved_fusion_family.manifest_document())
    _put_artifact(
        artifacts, body["fusion_parent_family"]["artifact_id"], family_raw)
    for subject_id in resolved_fusion_family.member_ids:
        _put_artifact(
            artifacts, subject_id,
            resolved_fusion_family.subject_bytes(subject_id))
        parent_receipt = resolved_fusion_family.parent_receipt(subject_id)
        _put_artifact(
            artifacts, parent_receipt["receipt_id"],
            CI.canonical_bytes(parent_receipt))
    for _resolved_input, execution in resolved_groups:
        for artifact_id in execution.artifact_ids:
            _put_artifact(
                artifacts, artifact_id, execution.artifact_bytes(artifact_id))
    for execution in resolved_empty:
        for artifact_id in execution.artifact_ids:
            _put_artifact(
                artifacts, artifact_id, execution.artifact_bytes(artifact_id))
    if resolved_quotient is not None:
        for artifact_id in resolved_quotient.artifact_ids:
            _put_artifact(
                artifacts, artifact_id,
                resolved_quotient.artifact_bytes(artifact_id))
    _put_artifact(artifacts, input_ref["artifact_id"], input_raw)
    _put_artifact(artifacts, runtime_reference["artifact_id"], runtime_raw)
    _put_artifact(
        artifacts, implementation_reference["artifact_id"], implementation_raw)
    for row in implementation["body"]["components"]:
        _put_artifact(
            artifacts, row["artifact"]["artifact_id"],
            implementation_snapshot[row["logical_name"]])
    receipt_raw = CI.canonical_bytes(receipt)
    receipt_reference = CONTRACT.document_reference(receipt)
    _put_artifact(artifacts, receipt_reference["artifact_id"], receipt_raw)
    return BraidingDomainAccountingExecution(receipt_raw, artifacts)
