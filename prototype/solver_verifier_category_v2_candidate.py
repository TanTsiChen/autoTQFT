"""Exact proved pairs, finite selected partitions and their closed archives.

Standalone historical membership/evidence formats use their producing source.
Recorded classified pair subjects remain readable here. Current scalar identity
uses complete verified objects; matrix pairs and finite selected partitions use the
general exact owners. These are distinct propositions, addressed through the
current identity capability; they grant no released, census, current-view,
writer, or product authority.

A locally valid genuine-multiplicity presentation may be a pair subject without
acquiring a permanent category identity.  A pair-search miss is always
``INDETERMINATE``.  Terminal pair evidence is only assembled here after a fixed
route adapter validates the named assurance; the generic layer cannot turn an
arbitrary artifact reference into a mathematical theorem.
"""

from autotqft.identity import spine as SPINE
import copy
import hashlib
import json
import os
import re
from functools import lru_cache, partial
from itertools import combinations
from pathlib import Path

import jsonschema

from autotqft.evidence import exact_json as CI
import closed_artifact_closure as CLOSURE
import identity_domain_registry as IDENTITIES
from autotqft.verification import receipt as RECEIPT
from autotqft.evidence import reference as REFERENCE
import solver_verifier_equivalence_executor as PAIR
import solver_verifier_solution_domain as DOMAIN
from autotqft.backends import exact_runtime as RUNTIME
from autotqft.verification.receipt import ReceiptEvidence
from autotqft.verification import closed_object as OBJECT
from autotqft.verification import cyclic_near_group as SOURCE_PARENT
from autotqft.identity.cyclic_near_group import canonical_source_orbit


MEMBERSHIP_SCHEMA = "scientific-category-membership@v2-candidate"
PAIR_SCHEMA = "scientific-category-pair-disposition@v2-candidate"
SCOPE_SCHEMA = "scientific-selected-category-scope@v2-candidate"
PARTITION_SCHEMA = (
    "scientific-selected-scope-category-partition@v2-candidate")

PAIR_BODY_SCHEMA = "scientific-category-pair-disposition-body@v2"
SCOPE_BODY_SCHEMA = "scientific-selected-category-scope-body@v2"
PARTITION_BODY_SCHEMA = (
    "scientific-selected-scope-category-partition-body@v2")

COMPARISON_SUBJECT_SCHEMA = "scientific-category-comparison-subject@v2"
PARTITION_CLASS_SCHEMA = "scientific-selected-scope-category-class@v2"
PARTITION_PROOF_SCHEMA = "scientific-selected-scope-pair-proof@v2"

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "scientific_category_v2_candidate.schema.json")

_PROFILES = {
    PAIR_SCHEMA: {
        "object_kind": "scientific_category_pair_disposition",
        "identity_profile": (
            "scientific-category-pair-disposition-body@v2"),
        "equivalence_ruleset": (
            "exact-ordered-pair-profile-terminal-or-indeterminate-"
            "body-equality@v2"),
        "address_field": "pair_disposition_id",
        "body_schema": PAIR_BODY_SCHEMA,
    },
    SCOPE_SCHEMA: {
        "object_kind": "scientific_selected_category_scope",
        "identity_profile": "scientific-selected-category-scope-body@v2",
        "equivalence_ruleset": "exact-finite-member-scope-body-equality@v2",
        "address_field": "selected_scope_id",
        "body_schema": SCOPE_BODY_SCHEMA,
    },
    PARTITION_SCHEMA: {
        "object_kind": "scientific_selected_scope_category_partition",
        "identity_profile": (
            "scientific-selected-scope-category-partition-body@v2"),
        "equivalence_ruleset": (
            "exact-scope-membership-class-witness-accounting-"
            "body-equality@v2"),
        "address_field": "partition_id",
        "body_schema": PARTITION_BODY_SCHEMA,
    },
}
_IDENTITY_SELECTOR_FIELDS = (
    "object_kind", "identity_profile", "equivalence_ruleset")

_FALSE_AUTHORITY_FIELDS = (
    "released_authority",
    "released_category_identity_authority",
    "released_pair_disposition_authority",
    "selected_scope_uniqueness_authority",
    "domain_coverage_authority",
    "census_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
)

_PROFILE_NAME = re.compile(r"^[a-z0-9][a-z0-9._@/:-]*$")
_SUBJECT_PREFIX = "category-comparison-subject-sha256-"
_SUBJECT_TAG = "autotqft-category-comparison-subject@v2"


class CategoryV2CandidateRejected(ValueError):
    """A layered category-v2 release-candidate contract failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    CI.canonical_bytes(value)
    return copy.deepcopy(value)


def _collision_checked_identity_equal(left, right, label):
    """Decide equality without turning an address collision into inequality."""
    if left["id"] != right["id"]:
        return False
    try:
        return CI.compare_identity_for_write(left, right, streaming=True)
    except CI.IdentityCollisionError as exc:
        raise CI.IdentityCollisionError(label + " identities differ") from exc


def _canonical_sorted(values):
    return sorted(values, key=CI.canonical_json)


def _require_canonical_unique(values, label, key=CI.canonical_json):
    if values != sorted(values, key=key):
        raise CategoryV2CandidateRejected(label + " is not canonically ordered")
    keys = [key(value) for value in values]
    if len(keys) != len(set(keys)):
        raise CategoryV2CandidateRejected(label + " repeats an exact value")


@lru_cache(maxsize=1)
def _schema_validator():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _schema_validate(document):
    try:
        CI.canonical_bytes(document)
        _schema_validator().validate(document)
    except (ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise CategoryV2CandidateRejected(
            "category-v2 structural contract rejected the document") from exc


@lru_cache(maxsize=1)
def _profile_entries():
    registry = IDENTITIES.open_default_current_identity_registry()
    profiles = tuple(_PROFILES.values())
    selectors = tuple({
        field: profile[field] for field in _IDENTITY_SELECTOR_FIELDS}
        for profile in profiles)
    return {
        profile["identity_profile"]: entry
        for profile, entry in zip(
            profiles, registry.resolve_profiles(selectors))
    }


def _profile(document_schema):
    descriptor = _PROFILES[document_schema]
    return _profile_entries()[descriptor["identity_profile"]]


def _mint(document_schema, body):
    entry = _profile(document_schema)
    return CI.mint_identity(
        entry["domain"], entry["namespace"], _copy_exact(body), streaming=True)


def _validate_profile_identity(document_schema, identity):
    entry = _profile(document_schema)
    try:
        CI.validate_identity(
            identity, expected_domain=entry["domain"],
            expected_namespace=entry["namespace"], streaming=True)
    except ValueError as exc:
        raise CategoryV2CandidateRejected(
            "category-v2 identity differs from its registered profile") from exc
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"] or
            identity["payload"].get("schema") !=
                _PROFILES[document_schema]["body_schema"]):
        raise CategoryV2CandidateRejected(
            "category-v2 identity profile or body schema changed")
    return identity


def _document(document_schema, identity):
    field = _PROFILES[document_schema]["address_field"]
    return {
        "schema": document_schema,
        field: identity["id"],
        "canonical_identity": identity,
    }


def _document_identity(document, expected_schema):
    _schema_validate(document)
    field = _PROFILES[expected_schema]["address_field"]
    if (
            document.get("schema") != expected_schema or
            set(document) != {"schema", field, "canonical_identity"}):
        raise CategoryV2CandidateRejected(
            "category-v2 document has the wrong typed envelope")
    identity = _validate_profile_identity(
        expected_schema, document["canonical_identity"])
    if document[field] != identity["id"]:
        raise CategoryV2CandidateRejected(
            "category-v2 document address differs from its identity")
    return identity


def _loads(raw, validator):
    if not isinstance(raw, bytes):
        raise CategoryV2CandidateRejected(
            "category-v2 record is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CategoryV2CandidateRejected(
            "category-v2 record bytes are not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CategoryV2CandidateRejected(
            "category-v2 record bytes are not canonical")
    return validator(document)


def _validate_artifact_reference(reference, label, expected_schema=None):
    try:
        REFERENCE.validate(reference)
    except (TypeError, ValueError, KeyError) as exc:
        raise CategoryV2CandidateRejected(
            label + " is not a compact exact-byte reference") from exc
    if (
            expected_schema is not None and
            reference["artifact_schema"] != expected_schema):
        raise CategoryV2CandidateRejected(label + " has the wrong schema")
    return reference


def _document_reference(document, expected_schema):
    validators = {
        PAIR_SCHEMA: validate_pair_disposition,
        SCOPE_SCHEMA: validate_selected_scope,
        PARTITION_SCHEMA: validate_partition,
    }
    validators[expected_schema](document)
    return _document_assignment(document)[0]


def _document_assignment(document):
    """Serialize one already validated record within its owning transaction."""
    schema = document["schema"]
    raw = CI.canonical_bytes(document)
    return REFERENCE.build(
        document[_PROFILES[schema]["address_field"]], schema, raw), raw


def pair_disposition_reference(document):
    return _document_reference(document, PAIR_SCHEMA)


def selected_scope_reference(document):
    return _document_reference(document, SCOPE_SCHEMA)


def partition_reference(document):
    return _document_reference(document, PARTITION_SCHEMA)


def _validate_no_authority(body):
    if any(body.get(field) is not False for field in _FALSE_AUTHORITY_FIELDS):
        raise CategoryV2CandidateRejected(
            "category-v2 candidate crossed a downstream authority boundary")






def _subject_key(subject_without_key):
    return _SUBJECT_PREFIX + _sha256(CI.canonical_bytes([
        _SUBJECT_TAG, subject_without_key]))


def _validate_comparison_subject(subject):
    required = {
        "schema", "subject_kind", "subject_key", "category_level",
        "categorical_profile", "mathematical_ruleset", "presentation",
        "membership", "category_identity", "local_validity_evidence",
        "stable_category_identity_available_candidate",
        "subject_address_has_category_identity_authority",
    }
    if (
            not isinstance(subject, dict) or set(subject) != required or
            subject["schema"] != COMPARISON_SUBJECT_SCHEMA or
            subject["category_level"] not in {"F", "R"} or
            not _PROFILE_NAME.fullmatch(subject["categorical_profile"]) or
            not _PROFILE_NAME.fullmatch(subject["mathematical_ruleset"]) or
            subject["subject_address_has_category_identity_authority"] is not
                False):
        raise CategoryV2CandidateRejected(
            "category comparison subject has an invalid shape")
    _validate_artifact_reference(subject["presentation"], "pair presentation")
    kind = subject["subject_kind"]
    if kind == "stable_category_membership_candidate":
        _validate_artifact_reference(
            subject["membership"], "comparison membership", MEMBERSHIP_SCHEMA)
        try:
            SPINE.validate_spine_identity(
                subject["category_identity"],
                expected_level=subject["category_level"])
        except ValueError as exc:
            raise CategoryV2CandidateRejected(
                "comparison membership category identity is invalid") from exc
        if (
                subject["local_validity_evidence"] is not None or
                subject["stable_category_identity_available_candidate"] is
                    not True):
            raise CategoryV2CandidateRejected(
                "stable membership subject changed its evidence boundary")
    elif kind == "locally_valid_unclassified_presentation":
        if (
                subject["membership"] is not None or
                subject["category_identity"] is not None or
                subject["stable_category_identity_available_candidate"] is
                    not False):
            raise CategoryV2CandidateRejected(
                "unclassified presentation acquired a category identity")
        _validate_artifact_reference(
            subject["local_validity_evidence"],
            "unclassified presentation local-validity evidence")
    else:
        raise CategoryV2CandidateRejected(
            "unknown category comparison subject kind")
    keyless = _copy_exact(subject)
    key = keyless.pop("subject_key")
    if key != _subject_key(keyless):
        raise CategoryV2CandidateRejected(
            "category comparison subject address changed")
    return subject


def unclassified_comparison_subject(
        *, category_level, categorical_profile, mathematical_ruleset,
        presentation, local_validity_evidence):
    keyless = {
        "schema": COMPARISON_SUBJECT_SCHEMA,
        "subject_kind": "locally_valid_unclassified_presentation",
        "category_level": category_level,
        "categorical_profile": categorical_profile,
        "mathematical_ruleset": mathematical_ruleset,
        "presentation": _copy_exact(presentation),
        "membership": None,
        "category_identity": None,
        "local_validity_evidence": _copy_exact(local_validity_evidence),
        "stable_category_identity_available_candidate": False,
        "subject_address_has_category_identity_authority": False,
    }
    subject = {**keyless, "subject_key": _subject_key(keyless)}
    return _validate_comparison_subject(subject)


def _subject_profile(subject):
    return (
        subject["category_level"], subject["categorical_profile"],
        subject["mathematical_ruleset"])


def _same_category_identity(left, right):
    left_identity = left["category_identity"]
    right_identity = right["category_identity"]
    if left_identity is None or right_identity is None:
        return False
    return _collision_checked_identity_equal(
        left_identity, right_identity, "pair category identity")


def validate_pair_disposition(document):
    identity = _document_identity(document, PAIR_SCHEMA)
    body = identity["payload"]
    _validate_no_authority(body)
    subjects = body["subjects"]
    for subject in subjects:
        _validate_comparison_subject(subject)
    _require_canonical_unique(
        subjects, "category pair subjects", key=lambda row: row["subject_key"])
    if (
            len(subjects) != 2 or
            len({_subject_profile(subject) for subject in subjects}) != 1 or
            len({subject["presentation"]["artifact_id"]
                 for subject in subjects}) != 2):
        raise CategoryV2CandidateRejected(
            "category pair does not contain two distinct compatible subjects")
    if (
            body["category_level"] != subjects[0]["category_level"] or
            body["categorical_profile"] !=
                subjects[0]["categorical_profile"] or
            body["mathematical_ruleset"] !=
                subjects[0]["mathematical_ruleset"]):
        raise CategoryV2CandidateRejected(
            "category pair changed its subject profile")
    terminal = body["terminal_evidence"]
    support = body["nonterminal_support"]
    _require_canonical_unique(
        terminal, "terminal pair evidence",
        key=lambda row: row["artifact_id"])
    _require_canonical_unique(
        support, "nonterminal pair support",
        key=lambda row: row["artifact_id"])
    for reference in terminal + support:
        _validate_artifact_reference(reference, "category pair evidence")
    disposition = body["disposition"]
    basis = body["decision_basis"]
    same_identity = _same_category_identity(*subjects)
    if disposition == "EQUIVALENT":
        if (
                basis not in {
                    "complete_candidate_identity_invariant",
                    "exact_equivalence_witness"} or
                not terminal or support or
                body["nonterminal_reason"] is not None or
                body["terminal_disposition_established_candidate"] is not
                    True or
                body["indeterminate_blocks_required_terminal_use"] is not
                    False):
            raise CategoryV2CandidateRejected(
                "equivalent pair lacks exact terminal accounting")
        if (
                basis == "complete_candidate_identity_invariant" and
                (not same_identity or any(
                    subject["membership"] is None for subject in subjects))):
            raise CategoryV2CandidateRejected(
                "identity-invariant equivalence lacks equal memberships")
        if (
                basis == "exact_equivalence_witness" and
                all(subject["category_identity"] is not None
                    for subject in subjects) and not same_identity):
            raise CategoryV2CandidateRejected(
                "equivalence witness contradicts stable membership identities")
    elif disposition == "DISTINCT":
        if (
                basis != "exact_distinctness_obstruction" or
                not terminal or support or
                body["nonterminal_reason"] is not None or
                body["terminal_disposition_established_candidate"] is not
                    True or
                body["indeterminate_blocks_required_terminal_use"] is not
                    False or same_identity):
            raise CategoryV2CandidateRejected(
                "distinct pair lacks a consistent exact obstruction")
    elif disposition == "INDETERMINATE":
        if (
                basis != "incomplete_pair_search" or terminal or not support or
                not isinstance(body["nonterminal_reason"], str) or
                not body["nonterminal_reason"] or
                body["terminal_disposition_established_candidate"] is not
                    False or
                body["indeterminate_blocks_required_terminal_use"] is not
                    True):
            raise CategoryV2CandidateRejected(
                "indeterminate pair was weakened into a terminal outcome")
    else:
        raise CategoryV2CandidateRejected("unknown category pair disposition")
    if (
            body["activation"] != "release-candidate" or
            body["authority"] !=
                "adapter_bound_pair_candidate_no_release_no_merge_no_writer" or
            body["fixed_route_assurance_adapter_required"] is not True or
            body["pair_subject_count"] != 2 or
            body["terminal_evidence_count"] != len(terminal) or
            body["nonterminal_support_count"] != len(support) or
            body["pair_subject_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(subjects)) or
            body["terminal_evidence_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(terminal)) or
            body["nonterminal_support_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(support))):
        raise CategoryV2CandidateRejected(
            "category pair accounting changed")
    return document


def assemble_pair_disposition_candidate(
        left, right, *, disposition, decision_basis, assurance_profile,
        terminal_evidence=(), nonterminal_support=(), nonterminal_reason=None):
    """Mechanically assemble a pair after a fixed route adapter validates it.

    The returned record is still non-authoritative.  Its assurance profile and
    evidence must be replayed by every downstream authority-bearing consumer.
    """
    subjects = [_copy_exact(left), _copy_exact(right)]
    for subject in subjects:
        _validate_comparison_subject(subject)
    subjects.sort(key=lambda row: row["subject_key"])
    if not isinstance(assurance_profile, str) or not _PROFILE_NAME.fullmatch(
            assurance_profile):
        raise CategoryV2CandidateRejected("invalid pair assurance profile")
    terminal = _canonical_sorted([_copy_exact(row) for row in terminal_evidence])
    support = _canonical_sorted([_copy_exact(row) for row in nonterminal_support])
    body = {
        "schema": PAIR_BODY_SCHEMA,
        "activation": "release-candidate",
        "authority": (
            "adapter_bound_pair_candidate_no_release_no_merge_no_writer"),
        "category_level": subjects[0]["category_level"],
        "categorical_profile": subjects[0]["categorical_profile"],
        "mathematical_ruleset": subjects[0]["mathematical_ruleset"],
        "subjects": subjects,
        "disposition": disposition,
        "decision_basis": decision_basis,
        "assurance_profile": assurance_profile,
        "terminal_evidence": terminal,
        "nonterminal_support": support,
        "nonterminal_reason": nonterminal_reason,
        "pair_subject_count": len(subjects),
        "terminal_evidence_count": len(terminal),
        "nonterminal_support_count": len(support),
        "pair_subject_accounting_sha256": _sha256(
            CI.canonical_bytes(subjects)),
        "terminal_evidence_accounting_sha256": _sha256(
            CI.canonical_bytes(terminal)),
        "nonterminal_support_accounting_sha256": _sha256(
            CI.canonical_bytes(support)),
        "terminal_disposition_established_candidate":
            disposition != "INDETERMINATE",
        "indeterminate_blocks_required_terminal_use":
            disposition == "INDETERMINATE",
        "fixed_route_assurance_adapter_required": True,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = _document(PAIR_SCHEMA, _mint(PAIR_SCHEMA, body))
    return validate_pair_disposition(document)


def assemble_indeterminate_pair_candidate(
        left, right, *, assurance_profile, nonterminal_support,
        nonterminal_reason):
    """Record a fail-closed pair miss without granting terminal authority."""
    return assemble_pair_disposition_candidate(
        left, right,
        disposition="INDETERMINATE",
        decision_basis="incomplete_pair_search",
        assurance_profile=assurance_profile,
        nonterminal_support=nonterminal_support,
        nonterminal_reason=nonterminal_reason)


def loads_pair_disposition(raw):
    return _loads(raw, validate_pair_disposition)


def validate_selected_scope(document):
    identity = _document_identity(document, SCOPE_SCHEMA)
    body = identity["payload"]
    _validate_no_authority(body)
    members = body["members"]
    for member in members:
        _validate_comparison_subject(member)
    _require_canonical_unique(
        members, "selected-scope members", key=lambda row: row["subject_key"])
    if (
            not members or
            len({_subject_profile(member) for member in members}) != 1 or
            len({member["presentation"]["artifact_id"] for member in members})
                != len(members) or
            body["category_level"] != members[0]["category_level"] or
            body["categorical_profile"] != members[0]["categorical_profile"] or
            body["mathematical_ruleset"] != members[0]["mathematical_ruleset"] or
            body["member_count"] != len(members) or
            body["member_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(members)) or
            body["activation"] != "release-candidate" or
            body["authority"] !=
                "exact_finite_selected_scope_no_partition_no_census" or
            body["finite_selected_scope_bound"] is not True or
            body["partition_established"] is not False or
            body["domain_cover_established"] is not False or
            body["solution_family_exhaustion_established"] is not False):
        raise CategoryV2CandidateRejected(
            "selected category scope changed its finite quantifier")
    return document


def build_selected_scope(subjects):
    members = [_copy_exact(subject) for subject in subjects]
    for member in members:
        _validate_comparison_subject(member)
    members.sort(key=lambda row: row["subject_key"])
    if not members:
        raise CategoryV2CandidateRejected("selected scope cannot be empty")
    body = {
        "schema": SCOPE_BODY_SCHEMA,
        "activation": "release-candidate",
        "authority": "exact_finite_selected_scope_no_partition_no_census",
        "category_level": members[0]["category_level"],
        "categorical_profile": members[0]["categorical_profile"],
        "mathematical_ruleset": members[0]["mathematical_ruleset"],
        "members": members,
        "member_count": len(members),
        "member_accounting_sha256": _sha256(CI.canonical_bytes(members)),
        "finite_selected_scope_bound": True,
        "partition_established": False,
        "domain_cover_established": False,
        "solution_family_exhaustion_established": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = _document(SCOPE_SCHEMA, _mint(SCOPE_SCHEMA, body))
    return validate_selected_scope(document)


def loads_selected_scope(raw):
    return _loads(raw, validate_selected_scope)


def plan_selected_partition(subjects, pair_dispositions):
    """Request one missing exact pair, or build a finite selected partition.

    Process canonical subject order, joining through the first available
    equivalence edge; otherwise require distinctness from every class anchor.
    The caller owns the complete selected denominator and qualified pair
    evidence. This planner runs no kernel and grants no additional authority.
    """
    scope = build_selected_scope(tuple(subjects))
    members = scope["canonical_identity"]["payload"]["members"]
    by_key = {member["subject_key"]: member for member in members}
    pairs, equivalent, predecessors = {}, set(), {}
    for pair in pair_dispositions:
        validate_pair_disposition(pair)
        key = _pair_endpoints(pair)
        disposition = pair["canonical_identity"]["payload"]["disposition"]
        if disposition not in ("EQUIVALENT", "DISTINCT"):
            raise CategoryV2CandidateRejected("partition plan needs terminal pairs")
        if key in pairs:
            raise CategoryV2CandidateRejected("partition plan repeats a pair")
        pairs[key] = pair
        if disposition == "EQUIVALENT":
            equivalent.add(key)
            predecessors.setdefault(key[1], []).append(key[0])
    _validate_pair_subject_scope_binding(scope, pairs.values())

    # Check the entire supplied graph, including edges beyond the next request.
    parent = {key: key for key in by_key}

    def find(key):
        while parent[key] != key:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    for left, right in equivalent:
        left, right = find(left), find(right)
        parent[max(left, right)] = min(left, right)
    for left, right in pairs.keys() - equivalent:
        if find(left) == find(right):
            raise CategoryV2CandidateRejected(
                "terminal distinctness contradicts the equivalence closure")

    classes, required, class_index = [], [], {}

    def result(processed, next_pair=None):
        class_keys = tuple(tuple(group) for group in classes)
        required_pairs = tuple(pairs[key] for key in required)
        return {
            "status": "COMPLETE" if next_pair is None else "PAIR_REQUIRED",
            "selected_scope": scope,
            "selected_member_count": len(members),
            "processed_member_count": processed,
            "classes": class_keys,
            "required_pair_keys": tuple(required),
            "required_pair_dispositions": required_pairs,
            "terminal_input_pair_count": len(pairs),
            "next_pair": next_pair,
            "partition": (build_partition(scope, class_keys, required_pairs)
                          if next_pair is None else None),
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "category_identity_authority": False,
            "global_quotient_authority": False,
            "census_authority": False,
            "release_authority": False,
            "writer_authority": False,
            "product_authority": False,
        }

    # Classes remain equivalence-connected; distinct anchor edges separate
    # every two classes. The full-graph check above therefore also excludes
    # contradictions within/across assigned classes. Index the supplied sparse
    # edges once instead of scanning all earlier members for every new member.
    # Canonical endpoint order makes every predecessor already assigned here.
    for ordinal, key in enumerate(by_key):
        prior = min(predecessors.get(key, ()), default=None)
        if prior is not None:
            index = class_index[prior]
            classes[index].append(key)
            class_index[key] = index
            required.append((prior, key))
            continue
        anchor_edges = [(group[0], key) for group in classes]
        for edge in anchor_edges:
            if edge not in pairs:
                # Do not retain tentative distinct edges for an unassigned member.
                return result(ordinal, tuple(by_key[value] for value in edge))
        required.extend(anchor_edges)
        class_index[key] = len(classes)
        classes.append([key])
    return result(len(members))


def _pair_endpoints(pair):
    subjects = pair["canonical_identity"]["payload"]["subjects"]
    return tuple(subject["subject_key"] for subject in subjects)


def _proof_row(pair):
    body = pair["canonical_identity"]["payload"]
    left, right = _pair_endpoints(pair)
    return {
        "schema": PARTITION_PROOF_SCHEMA,
        "left_subject_key": left,
        "right_subject_key": right,
        "disposition": body["disposition"],
        "decision_basis": body["decision_basis"],
        "pair_disposition": _document_assignment(pair)[0],
    }


def _validate_partition_semantics(scope, classes, proofs):
    scope_body = scope["canonical_identity"]["payload"]
    scope_members = {
        member["subject_key"]: member for member in scope_body["members"]}
    stable_identities = {}
    for member in scope_members.values():
        category_identity = member["category_identity"]
        if category_identity is None:
            continue
        prior = stable_identities.get(category_identity["id"])
        if prior is not None:
            _collision_checked_identity_equal(
                prior, category_identity,
                "partition stable category identity")
        else:
            stable_identities[category_identity["id"]] = category_identity
    flattened = [key for row in classes for key in row["member_subject_keys"]]
    if (
            len(flattened) != len(set(flattened)) or
            set(flattened) != set(scope_members)):
        raise CategoryV2CandidateRejected(
            "partition does not cover each selected-scope member exactly once")
    class_by_member = {}
    for index, row in enumerate(classes):
        members = row["member_subject_keys"]
        if not members or row["anchor_subject_key"] != members[0]:
            raise CategoryV2CandidateRejected(
                "partition class lacks its canonical member anchor")
        for key in members:
            class_by_member[key] = index

    adjacency = {key: set() for key in scope_members}
    distinct_edges = set()
    for proof in proofs:
        left = proof["left_subject_key"]
        right = proof["right_subject_key"]
        if left not in scope_members or right not in scope_members:
            raise CategoryV2CandidateRejected(
                "partition proof names a subject outside the selected scope")
        if proof["disposition"] == "INDETERMINATE":
            raise CategoryV2CandidateRejected(
                "partition retained an indeterminate pair")
        if proof["disposition"] == "EQUIVALENT":
            if class_by_member[left] != class_by_member[right]:
                raise CategoryV2CandidateRejected(
                    "equivalence proof crosses partition classes")
            adjacency[left].add(right)
            adjacency[right].add(left)
        elif proof["disposition"] == "DISTINCT":
            if class_by_member[left] == class_by_member[right]:
                raise CategoryV2CandidateRejected(
                    "distinctness proof lies inside one partition class")
            distinct_edges.add(tuple(sorted((left, right))))

    for row in classes:
        members = set(row["member_subject_keys"])
        seen, stack = set(), [row["anchor_subject_key"]]
        while stack:
            key = stack.pop()
            if key not in seen:
                seen.add(key)
                stack.extend(adjacency[key] - seen)
        if seen != members:
            raise CategoryV2CandidateRejected(
                "partition class lacks a spanning equivalence proof")
        stable_ids = {
            scope_members[key]["category_identity"]["id"]
            for key in members
            if scope_members[key]["category_identity"] is not None}
        if len(stable_ids) > 1:
            raise CategoryV2CandidateRejected(
                "partition class contradicts stable candidate identities")

    for left_index, left_class in enumerate(classes):
        for right_class in classes[left_index + 1:]:
            anchors = tuple(sorted((
                left_class["anchor_subject_key"],
                right_class["anchor_subject_key"])))
            if anchors not in distinct_edges:
                raise CategoryV2CandidateRejected(
                    "partition lacks exact distinctness between class anchors")
    stable_class = {}
    for index, row in enumerate(classes):
        for key in row["member_subject_keys"]:
            category_identity = scope_members[key]["category_identity"]
            if category_identity is None:
                continue
            prior = stable_class.setdefault(category_identity["id"], index)
            if prior != index:
                raise CategoryV2CandidateRejected(
                    "equal stable candidate identities were split across classes")


def _validate_pair_subject_scope_binding(scope, pairs):
    """Bind pair endpoints to the complete selected-scope subject bytes."""
    scope_members = {
        member["subject_key"]: member
        for member in scope["canonical_identity"]["payload"]["members"]}
    for pair in pairs:
        subjects = pair["canonical_identity"]["payload"]["subjects"]
        for subject in subjects:
            key = subject["subject_key"]
            scoped = scope_members.get(key)
            if scoped is None:
                raise CategoryV2CandidateRejected(
                    "partition pair names a subject outside its scope")
            CI.check_equal_id_content(
                key, CI.canonical_bytes(scoped),
                key, CI.canonical_bytes(subject))


def validate_partition(document):
    identity = _document_identity(document, PARTITION_SCHEMA)
    body = identity["payload"]
    _validate_no_authority(body)
    _validate_artifact_reference(
        body["selected_scope"], "partition selected scope", SCOPE_SCHEMA)
    classes = body["classes"]
    proofs = body["pair_proofs"]
    _require_canonical_unique(
        classes, "partition classes",
        key=lambda row: row["anchor_subject_key"])
    _require_canonical_unique(
        proofs, "partition pair proofs",
        key=lambda row: (
            row["left_subject_key"], row["right_subject_key"]))
    flattened = [key for row in classes for key in row["member_subject_keys"]]
    for row in classes:
        if (
                row["schema"] != PARTITION_CLASS_SCHEMA or
                not row["member_subject_keys"] or
                row["member_subject_keys"] !=
                    sorted(set(row["member_subject_keys"])) or
                row["anchor_subject_key"] != row["member_subject_keys"][0]):
            raise CategoryV2CandidateRejected(
                "partition class accounting changed")
    for row in proofs:
        _validate_artifact_reference(
            row["pair_disposition"], "partition pair proof", PAIR_SCHEMA)
        if (
                row["schema"] != PARTITION_PROOF_SCHEMA or
                row["left_subject_key"] >= row["right_subject_key"] or
                row["disposition"] == "INDETERMINATE"):
            raise CategoryV2CandidateRejected(
                "partition contains a nonterminal or noncanonical proof")
    if (
            not classes or not flattened or
            len(flattened) != len(set(flattened)) or
            body["scope_member_keys"] != sorted(flattened) or
            body["scope_member_count"] != len(flattened) or
            body["class_count"] != len(classes) or
            body["pair_proof_count"] != len(proofs) or
            body["class_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(classes)) or
            body["pair_proof_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(proofs)) or
            body["activation"] != "release-candidate" or
            body["authority"] !=
                "selected_scope_partition_candidate_no_census_no_writer" or
            body["selected_scope_partition_supported_candidate"] is not True or
            body["all_scope_members_exactly_once"] is not True or
            body["intra_class_equivalence_connected"] is not True or
            body["inter_class_anchor_distinct"] is not True or
            body["indeterminate_residual_count"] != 0 or
            body["domain_cover_established"] is not False or
            body["census_established"] is not False):
        raise CategoryV2CandidateRejected(
            "selected-scope partition accounting changed")
    return document


def validate_partition_with_dependencies(document, scope, pair_dispositions):
    validate_partition(document)
    validate_selected_scope(scope)
    pairs = list(pair_dispositions)
    for pair in pairs:
        validate_pair_disposition(pair)
    _validate_pair_subject_scope_binding(scope, pairs)
    body = document["canonical_identity"]["payload"]
    if body["selected_scope"] != _document_assignment(scope)[0]:
        raise CategoryV2CandidateRejected(
            "partition names another selected scope")
    expected = [_proof_row(pair) for pair in pairs]
    expected.sort(key=lambda row: (
        row["left_subject_key"], row["right_subject_key"],
        row["pair_disposition"]["artifact_id"]))
    if body["pair_proofs"] != expected:
        raise CategoryV2CandidateRejected(
            "partition pair-proof projection differs from exact dependencies")
    _validate_partition_semantics(scope, body["classes"], expected)
    return document


def build_partition(scope, classes, pair_dispositions):
    validate_selected_scope(scope)
    scope_body = scope["canonical_identity"]["payload"]
    canonical_classes = []
    for members in classes:
        values = sorted(set(members))
        if not values:
            raise CategoryV2CandidateRejected("partition class cannot be empty")
        canonical_classes.append({
            "schema": PARTITION_CLASS_SCHEMA,
            "anchor_subject_key": values[0],
            "member_subject_keys": values,
        })
    canonical_classes.sort(key=lambda row: row["anchor_subject_key"])
    pairs = list(pair_dispositions)
    for pair in pairs:
        validate_pair_disposition(pair)
    _validate_pair_subject_scope_binding(scope, pairs)
    proofs = [_proof_row(pair) for pair in pairs]
    proofs.sort(key=lambda row: (
        row["left_subject_key"], row["right_subject_key"],
        row["pair_disposition"]["artifact_id"]))
    _validate_partition_semantics(scope, canonical_classes, proofs)
    member_keys = sorted(
        key for row in canonical_classes for key in row["member_subject_keys"])
    body = {
        "schema": PARTITION_BODY_SCHEMA,
        "activation": "release-candidate",
        "authority": (
            "selected_scope_partition_candidate_no_census_no_writer"),
        "selected_scope": _document_assignment(scope)[0],
        "category_level": scope_body["category_level"],
        "categorical_profile": scope_body["categorical_profile"],
        "mathematical_ruleset": scope_body["mathematical_ruleset"],
        "scope_member_keys": member_keys,
        "classes": canonical_classes,
        "pair_proofs": proofs,
        "scope_member_count": len(member_keys),
        "class_count": len(canonical_classes),
        "pair_proof_count": len(proofs),
        "class_accounting_sha256": _sha256(
            CI.canonical_bytes(canonical_classes)),
        "pair_proof_accounting_sha256": _sha256(
            CI.canonical_bytes(proofs)),
        "selected_scope_partition_supported_candidate": True,
        "all_scope_members_exactly_once": True,
        "intra_class_equivalence_connected": True,
        "inter_class_anchor_distinct": True,
        "indeterminate_residual_count": 0,
        "domain_cover_established": False,
        "census_established": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = _document(PARTITION_SCHEMA, _mint(PARTITION_SCHEMA, body))
    # Scope, pair bindings and the full partition semantics were checked above.
    # Only the newly assembled envelope/accounting remains to be validated.
    return validate_partition(document)


def loads_partition(raw):
    return _loads(raw, validate_partition)


def artifact_occurrences(document):
    """Return compact dependencies for a future fixed closure profile."""
    schema = document.get("schema") if isinstance(document, dict) else None
    if schema == PAIR_SCHEMA:
        validate_pair_disposition(document)
        body = document["canonical_identity"]["payload"]
        rows = []
        for index, subject in enumerate(body["subjects"]):
            rows.append((
                "pair_subject_presentation", "subject-%08d-presentation" % index,
                subject["presentation"]))
            if subject["membership"] is not None:
                rows.append((
                    "pair_subject_membership", "subject-%08d-membership" % index,
                    subject["membership"]))
            if subject["local_validity_evidence"] is not None:
                rows.append((
                    "pair_subject_local_validity",
                    "subject-%08d-local-validity" % index,
                    subject["local_validity_evidence"]))
        rows.extend(
            ("pair_terminal_evidence", "terminal-%08d" % index, reference)
            for index, reference in enumerate(body["terminal_evidence"]))
        rows.extend(
            ("pair_nonterminal_support", "nonterminal-%08d" % index, reference)
            for index, reference in enumerate(body["nonterminal_support"]))
    elif schema == SCOPE_SCHEMA:
        validate_selected_scope(document)
        body = document["canonical_identity"]["payload"]
        rows = []
        for index, subject in enumerate(body["members"]):
            rows.append((
                "scope_member_presentation", "member-%08d-presentation" % index,
                subject["presentation"]))
            if subject["membership"] is not None:
                rows.append((
                    "scope_member_membership", "member-%08d-membership" % index,
                    subject["membership"]))
            if subject["local_validity_evidence"] is not None:
                rows.append((
                    "scope_member_local_validity",
                    "member-%08d-local-validity" % index,
                    subject["local_validity_evidence"]))
    elif schema == PARTITION_SCHEMA:
        validate_partition(document)
        body = document["canonical_identity"]["payload"]
        rows = [
            ("selected_scope", "selected-scope", body["selected_scope"]),
        ]
        rows.extend(
            ("pair_disposition", "pair-%08d" % index,
             row["pair_disposition"])
            for index, row in enumerate(body["pair_proofs"]))
    else:
        raise CategoryV2CandidateRejected(
            "unknown category-v2 artifact occurrence profile")
    return tuple(
        CLOSURE.DependencyOccurrence(
            role=role, occurrence=occurrence, reference=reference)
        for role, occurrence, reference in rows)


# A theorem application, not the matrix-gauge algorithm or a braided identity.
# scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1#corollary-5
CYCLIC_THEOREM_ASSURANCE = "evans-gannon-corollary5-complete-unitary-parents@v1"
CYCLIC_THEOREM_RULESET = "complex-linear-fusion-equivalence@v1"
COMPLETE_NF_SUBJECT_SCHEMA = "complete-exact-nf-presentation@v1"


def _reject(message):
    raise CategoryV2CandidateRejected(message)


def _occurrence(role, occurrence, reference):
    return CLOSURE.DependencyOccurrence(
        role=role, occurrence=occurrence, reference=reference)


def _proved_parent_family_occurrences(document):
    rows = []
    for index, member in enumerate(document["body"]["members"]):
        rows.extend((
            _occurrence(
                "proved_parent_subject", "subject-%08d" % index,
                member["subject"]),
            _occurrence(
                "proved_parent_receipt", "receipt-%08d" % index,
                member["parent_receipt"]),
        ))
    return tuple(rows)


def _proved_parent_pair_occurrences(document):
    rows = [
        _occurrence(
            "proved_parent_family", "family",
            document["body"]["frozen_parent_family"]),
    ]
    rows.extend(_proved_parent_family_occurrences(document))
    return tuple(rows)


Z5_CATEGORY_V2_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "0427fdc42808b0e8a120bd5edb77be9e63068787f3c0f51ecfb9dfbd8f6a995d")

_SOURCE_MEDIA = {
    "implementation-source@v1": "text/plain",
    "json-document-source@v1": "application/json",
    "json-schema-source@v1": "application/json",
    "julia-source@v1": "text/plain",
    "python-source@v1": "text/plain",
}


def _archive_profile(
        schema, rules, validator, extractor, identity_profile, *,
        media_type="application/json", canonical_json=True):
    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type=media_type,
        byte_validation_profile=(
            "autotqft-exact-json@v1" if canonical_json else
            "duplicate-key-rejecting-json-bytes@v1"),
        identity_validation_profile=identity_profile,
        dependency_extraction_profile=(
            "fixed-z5-survivor-occurrences@candidate-v1" if rules else
            "no-dependencies@v1"),
        dependency_rules=rules,
        validator=validator,
        dependency_extractor=extractor)


def _source_profile(schema, media_type):
    def validate(raw):
        if not isinstance(raw, bytes):
            _reject("Z5 closure source is not exact bytes")
        return raw

    return _archive_profile(
        schema, (), validate, lambda _raw: (),
        "z5-existing-opaque-artifact-identity-" + schema + "@v1",
        media_type=media_type, canonical_json=False)


def _loads_recorded_runtime(raw):
    document = CLOSURE.parse_canonical_exact_json(raw)
    RUNTIME.validate_recorded(document)
    return document


def _loads_closed_object_kernel(raw):
    document = CLOSURE.parse_canonical_exact_json(raw)
    OBJECT.validate_closed_object_kernel(
        document, document.get("categorical_profile"))
    return document


def _implementation_occurrences(document):
    return tuple(
        _occurrence(
            "validator_component", "component-%08d" % index,
            row["artifact"])
        for index, row in enumerate(document["body"]["components"]))


def _loads_positive_parent_receipt(raw, *, subject_schemas):
    document = RECEIPT.loads_exact_document(raw, primary_only=False)
    body = document["body"]
    if (
            body["verifier_role"] != "primary_exact" or
            body["verification_scope"] != "one_closed_presentation" or
            body["subject"]["artifact_schema"] not in subject_schemas or
            body["proposition_profile"] != "fusion-category-validity@v1" or
            body["verification_route_profile"] !=
                "exact-matrix-closed-object@v1" or
            body["runtime_contract"]["artifact_schema"] != RUNTIME.SCHEMA or
            body["implementation"]["artifact_schema"] !=
                OBJECT.IMPLEMENTATION_SCHEMA or
            any(reference["artifact_schema"] not in _SOURCE_MEDIA
                for reference in body["component_closure"]) or
            any(reference["artifact_schema"] != OBJECT.KERNEL_SCHEMA
                for trace in body["execution_trace"]
                for reference in trace["evidence_artifacts"]) or
            body["outcome"] != "PROVED" or
            body["parent_receipt_ids"] or
            body["parent_implementation_ids"] or
            body["fresh_process"] is not False or
            body["independent_from_parent"] is not False):
        _reject("Z5 local-validity receipt is not a proved primary parent")
    return document


def _receipt_occurrences(document):
    body = document["body"]
    rows = [
        _occurrence("verified_subject", "subject", body["subject"]),
        _occurrence("runtime_contract", "runtime", body["runtime_contract"]),
        _occurrence(
            "verifier_implementation", "implementation",
            body["implementation"]),
    ]
    rows.extend(
        _occurrence(
            "validator_component", "component-%08d" % index, reference)
        for index, reference in enumerate(body["component_closure"]))
    rows.extend(
        _occurrence(
            "predicate_evidence", "trace-%08d-evidence-%08d" % (
                trace_index, evidence_index), reference)
        for trace_index, trace in enumerate(body["execution_trace"])
        for evidence_index, reference in enumerate(trace["evidence_artifacts"]))
    return tuple(rows)


@lru_cache(maxsize=3)
def _category_v2_profile_registry(*, subject_schemas=(COMPLETE_NF_SUBJECT_SCHEMA,),
        theorem_pairs=False):
    """Keep the historical registry exact; select modern spec profiles explicitly."""
    if (not isinstance(subject_schemas, tuple) or not subject_schemas or
            subject_schemas != tuple(sorted(set(subject_schemas))) or
            not set(subject_schemas) <= {COMPLETE_NF_SUBJECT_SCHEMA, "spec@v3"}):
        _reject("partition requires an explicit supported complete-subject profile set")
    if type(theorem_pairs) is not bool:
        _reject("partition requires an explicit theorem-route selection")
    no_dependencies = lambda _document: ()
    profiles = (
        *(_archive_profile(
            schema, (),
            lambda raw: PAIR.loads_matrix_presentation_artifact(
                raw, "spec@v3"),
            no_dependencies,
            ("z5-" if schema == COMPLETE_NF_SUBJECT_SCHEMA else "") +
            "matrix-complete-nf-exact-byte-content-address@candidate-v1",
            canonical_json=False) for schema in subject_schemas),
        _archive_profile(
            RUNTIME.SCHEMA, (), _loads_recorded_runtime, no_dependencies,
            "z5-recorded-exact-runtime-content-address@candidate-v1"),
        *tuple(_source_profile(schema, media_type)
               for schema, media_type in sorted(_SOURCE_MEDIA.items())),
        _archive_profile(
            PAIR.MATRIX_KERNEL_SCHEMA, (),
            PAIR.loads_pair_result_artifact, no_dependencies,
            "matrix-pair-result-exact-byte-content-address@candidate-v1",
            canonical_json=False),
        _archive_profile(
            PAIR.PROVED_PARENT_REPLAY_SCHEMA, (),
            PAIR.loads_proved_parent_replay_receipt_artifact,
            no_dependencies,
            "matrix-proved-parent-pair-replay-exact-byte-content-address@"
            "candidate-v1",
            canonical_json=False),
        _archive_profile(
            PAIR_SCHEMA, (
                ("pair_subject_local_validity", (RECEIPT.SCHEMA,)),
                ("pair_subject_presentation", subject_schemas),
                ("pair_terminal_evidence", tuple(sorted((
                    PAIR.MATRIX_KERNEL_SCHEMA,
                    PAIR.PROVED_PARENT_REPLAY_SCHEMA,
                    PAIR.PAIR_SCHEMA,
                ) + ((SOURCE_PARENT.PROFILE,) if theorem_pairs else ())))),
            ), loads_pair_disposition,
            artifact_occurrences,
            "z5-proved-parent-category-v2-pair-content-address@candidate-v1"),
        _archive_profile(
            OBJECT.IMPLEMENTATION_SCHEMA, (
                ("validator_component", tuple(sorted(_SOURCE_MEDIA))),
            ), partial(OBJECT.loads_recorded_implementation, scalar_only=False),
            _implementation_occurrences,
            "z5-closed-object-implementation-content-address@candidate-v1"),
        _archive_profile(
            OBJECT.KERNEL_SCHEMA, (), _loads_closed_object_kernel,
            no_dependencies,
            "z5-closed-object-kernel-content-address@candidate-v1"),
        _archive_profile(
            PAIR.PAIR_SCHEMA, (
                ("proved_parent_family", (DOMAIN.FAMILY_SCHEMA,)),
                ("proved_parent_receipt", (RECEIPT.SCHEMA,)),
                ("proved_parent_subject", subject_schemas),
            ), PAIR.loads_exact_presentation_pair,
            _proved_parent_pair_occurrences,
            "z5-exact-proved-parent-pair-content-address@candidate-v1"),
        _archive_profile(
            DOMAIN.FAMILY_SCHEMA, (
                ("proved_parent_receipt", (RECEIPT.SCHEMA,)),
                ("proved_parent_subject", subject_schemas),
            ), DOMAIN.loads_exact_frozen_parent_family,
            _proved_parent_family_occurrences,
            "z5-frozen-proved-parent-family-content-address@candidate-v1"),
        _archive_profile(
            SCOPE_SCHEMA, (
                ("scope_member_local_validity", (RECEIPT.SCHEMA,)),
                ("scope_member_presentation", subject_schemas),
            ), loads_selected_scope,
            artifact_occurrences,
            "category-v2-selected-scope-content-address@v1"),
        _archive_profile(
            PARTITION_SCHEMA, (
                ("pair_disposition", (PAIR_SCHEMA,)),
                ("selected_scope", (SCOPE_SCHEMA,)),
            ), loads_partition, artifact_occurrences,
            "category-v2-selected-partition-content-address@v1"),
        _archive_profile(
            RECEIPT.SCHEMA, (
                ("predicate_evidence", (OBJECT.KERNEL_SCHEMA,)),
                ("runtime_contract", (RUNTIME.SCHEMA,)),
                ("validator_component", tuple(sorted(_SOURCE_MEDIA))),
                ("verified_subject", subject_schemas),
                ("verifier_implementation", (
                    OBJECT.IMPLEMENTATION_SCHEMA,)),
            ), partial(_loads_positive_parent_receipt, subject_schemas=subject_schemas),
            _receipt_occurrences,
            "z5-positive-primary-receipt-content-address@candidate-v1"),
    )
    if theorem_pairs:
        profiles += (
            _archive_profile(SOURCE_PARENT.SOURCE_SCHEMA, (), _loads_cyclic_source,
                no_dependencies, "canonical-cyclic-source-recorded-bytes@v1"),
            _archive_profile(SOURCE_PARENT.PROFILE, (
                ("theorem_source", (SOURCE_PARENT.SOURCE_SCHEMA,)),
                ("theorem_subject", subject_schemas),
                ("theorem_parent", (RECEIPT.SCHEMA,)),
            ), _loads_source_parent_report, _source_parent_occurrences,
                "complete-cyclic-source-parent-recorded-bindings@v1"),
        )
    registry = CLOSURE.compile_candidate_profile_registry(profiles)
    if (not theorem_pairs and subject_schemas == (COMPLETE_NF_SUBJECT_SCHEMA,) and
            registry.document["registry_id"] != Z5_CATEGORY_V2_PROFILE_REGISTRY_ID):
        _reject("Z5 matrix handoff profile registry differs from its binding")
    return registry


def _loads_cyclic_source(raw):
    source = CLOSURE.parse_canonical_exact_json(raw)
    canonical_source_orbit(source)  # Complete tuple/domain check, not source algebra.
    return source


def _loads_source_parent_report(raw):
    report = CLOSURE.parse_canonical_exact_json(raw)
    if (set(report) != {"source", "subject", "positive_parent_receipt", "check"}
            or not isinstance(report["check"], dict)
            or report["check"].get("profile") != SOURCE_PARENT.PROFILE):
        _reject("theorem premise report changed its complete source-parent profile")
    return report


def _source_parent_occurrences(report):
    return tuple(_occurrence(role, field, report[field]) for role, field in (
        ("theorem_source", "source"), ("theorem_subject", "subject"),
        ("theorem_parent", "positive_parent_receipt")))


def _theorem_pair(subjects, reports, sources):
    """Apply the finite criterion after the complete parent premises are joined.

    Reopening repeats this discrete comparison, not Cuntz or metric execution.
    The exact canonical tuple is compared, never its digest alone. The theorem
    concerns C-linear tensor equivalence of these C*-categories; it provides
    neither an explicit matrix gauge nor a braided/anti-linear equivalence.
    """
    if (len(subjects) != 2 or len({s["presentation"]["artifact_id"] for s in subjects}) != 2
            or any(s["category_level"] != "F" or s["categorical_profile"] != "fusion_category"
                or s["mathematical_ruleset"] != CYCLIC_THEOREM_RULESET for s in subjects)):
        _reject("theorem pair requires two complete compatible fusion subjects")
    selected = [reports[s["presentation"]["artifact_id"]] for s in subjects]
    if any(report["subject"] != subject["presentation"] or
            report["positive_parent_receipt"] != subject["local_validity_evidence"]
            for subject, (_, report) in zip(subjects, selected)):
        _reject("theorem pair changed its positive source/parent correspondence")
    tuples = [canonical_source_orbit(sources[r[1]["source"]["artifact_id"]])[
        "canonical_tuple"] for r in selected]
    if tuples[0]["order"] != tuples[1]["order"]:
        _reject("theorem pair requires one cyclic group order")
    equivalent = CI.canonical_bytes(tuples[0]) == CI.canonical_bytes(tuples[1])
    return assemble_pair_disposition_candidate(*subjects,
        disposition="EQUIVALENT" if equivalent else "DISTINCT",
        decision_basis="exact_equivalence_witness" if equivalent else "exact_distinctness_obstruction",
        assurance_profile=CYCLIC_THEOREM_ASSURANCE,
        terminal_evidence=tuple(r[0] for r in selected))


def _put_assignment(store, reference, raw, label):
    prior = store.get(reference["artifact_id"])
    if prior is not None:
        if prior != (reference, raw):
            _reject(label + " collides with unequal exact bytes")
        return
    try:
        expected = REFERENCE.build(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CategoryV2CandidateRejected(
            label + " is not one exact artifact assignment") from exc
    if expected != reference:
        _reject(label + " bytes differ from their compact reference")
    store[reference["artifact_id"]] = (_copy_exact(reference), raw)


def adapt_matrix_pair_execution(
        execution, parent_artifact_bytes, *, julia_bin, julia_project):
    """Consume an exact matrix pair directly, without a legacy Z5 bundle.

    Parent bytes must close the recorded positive proofs. The existing C7
    replayer checks the pair before the existing partition/archive consumer;
    neither partial solver state nor a new persistence envelope is introduced.
    """
    if not isinstance(execution, ReceiptEvidence):
        _reject("matrix pair requires its exact execution artifacts")
    receipt = execution.receipt
    RECEIPT.validate_scoped(receipt)
    pair_reference = receipt["body"]["subject"]
    pair_raw = execution.artifact_bytes(pair_reference["artifact_id"])
    pair = PAIR.loads_exact_presentation_pair(pair_raw)
    if (pair["body"]["categorical_profile"] != "fusion_category" or
            pair_reference != REFERENCE.build(pair["pair_id"], PAIR.PAIR_SCHEMA, pair_raw) or
            receipt["body"]["verification_scope"] != "exact_presentation_pair" or
            receipt["body"]["verifier_role"] != "equivalence_certificate_exact_replay" or
            receipt["body"]["proposition_profile"] !=
                "exact-fusion-category-presentation-equivalence@v2-matrix-candidate" or
            receipt["body"]["verification_route_profile"] !=
                "exact-proved-parent-matrix-full-gauge-pair@v1"):
        _reject("partition handoff left the complete fusion-pair scope")
    raw_by_id = dict(parent_artifact_bytes)
    for artifact_id in execution.artifact_ids:
        raw = execution.artifact_bytes(artifact_id)
        if raw_by_id.setdefault(artifact_id, raw) != raw:
            _reject("pair and parent closures disagree on an artifact")
    assignments = {}

    def retain(reference):
        try:
            raw = raw_by_id[reference["artifact_id"]]
        except KeyError as exc:
            raise CategoryV2CandidateRejected("matrix pair lacks a parent dependency") from exc
        _put_assignment(assignments, reference, raw, "matrix pair dependency")
        return raw

    retain(pair_reference)
    family_reference = pair["body"]["frozen_parent_family"]
    family_raw = retain(family_reference)
    family = DOMAIN.loads_exact_frozen_parent_family(family_raw)
    if (family_reference != REFERENCE.build(
            family["manifest_id"], DOMAIN.FAMILY_SCHEMA, family_raw) or
            family["body"]["member_proposition_profile"] !=
                pair["body"]["member_proposition_profile"] or
            any(member not in family["body"]["members"]
                for member in pair["body"]["members"])):
        _reject("matrix pair differs from its frozen family membership")
    kernels = [ref for row in receipt["body"]["execution_trace"]
               if row["predicate_id"] == "exact_matrix_pair_equivalence"
               for ref in row["evidence_artifacts"]
               if ref["artifact_schema"] == PAIR.MATRIX_KERNEL_SCHEMA]
    if len(kernels) != 1:
        _reject("matrix pair has no unique exact kernel")
    kernel_reference = kernels[0]
    kernel_raw = raw_by_id[kernel_reference["artifact_id"]]
    _put_assignment({}, kernel_reference, kernel_raw, "matrix pair kernel")
    kernel = CI.loads_exact_json(kernel_raw.decode("utf-8"))
    endpoints = []
    for member in pair["body"]["members"]:
        subject_raw = retain(member["subject"])
        parent_raw = retain(member["parent_receipt"])
        parent = RECEIPT.loads_exact_document(parent_raw, primary_only=False)
        if (parent["body"]["subject"] != member["subject"] or
                parent["body"]["outcome"] != "PROVED" or
                parent["body"]["proposition_profile"] != "fusion-category-validity@v1"):
            _reject("positive parent proves a different pair subject")
        for occurrence in _receipt_occurrences(parent):
            retain(occurrence.reference)
        OBJECT.resolve_recorded_execution(parent_raw,
            lambda reference: raw_by_id[reference["artifact_id"]])
        endpoints.append(dict(presentation_raw=subject_raw,
            presentation_reference=member["subject"],
            parent_receipt_reference=member["parent_receipt"],
            parent_receipt_raw=parent_raw))
    PAIR.validate_matrix_kernel(kernel, pair,
        endpoints[0]["presentation_raw"], endpoints[1]["presentation_raw"])
    if (kernel["outcome"] not in {"EQUIVALENT", "DISTINCT"} or
            receipt["body"]["outcome"] != PAIR.matrix_receipt_outcome(kernel)):
        _reject("matrix pair has no consistent terminal proof")
    # The terminal kernel above already binds both proved parents. Only strip
    # that checked provenance for the existing fresh persisted-result replay.
    projected = _copy_exact(kernel)
    for key in PAIR.matrix_parent_evidence(pair):
        projected["evidence"].pop(key)
    projection_raw = CI.canonical_bytes(projected)
    projection_reference = REFERENCE.build(
        "matrix-pair-result-sha256-" + _sha256(projection_raw),
        PAIR.MATRIX_KERNEL_SCHEMA, projection_raw)
    replay = PAIR.replay_proved_pair(
        pair_raw, tuple(e["presentation_raw"] for e in endpoints),
        projection_raw, tuple(e["parent_receipt_raw"] for e in endpoints),
        julia_bin=julia_bin, julia_project=julia_project)
    outcome = replay["receipt"]["replayed_pair_outcome"]
    if outcome != kernel["outcome"]:
        _reject("category-v2 pair disposition differs from its source kernel")
    subjects = [unclassified_comparison_subject(
        category_level="F", categorical_profile="fusion_category", mathematical_ruleset="equivalence@v2",
        presentation=e["presentation_reference"], local_validity_evidence=e["parent_receipt_reference"])
        for e in endpoints]
    disposition = assemble_pair_disposition_candidate(*subjects,
        disposition=outcome,
        decision_basis="exact_equivalence_witness" if outcome == "EQUIVALENT" else "exact_distinctness_obstruction",
        assurance_profile="matrix-equivalence-v2-fresh-proved-parent-persisted-terminal-replay@candidate-v1",
        terminal_evidence=(projection_reference, replay["replay_receipt_assignment"][0], pair_reference))
    return dict(pair_disposition=disposition,
        replay_receipt_assignment=replay["replay_receipt_assignment"],
        positive_parent_receipt_assignments=replay["positive_parent_receipt_assignments"],
        source_matrix_pair_kernel=kernel_reference,
        source_artifact_assignments=tuple(assignments[key] for key in sorted(assignments)),
        matrix_result_projection_assignment=(projection_reference, projection_raw),
        stable_category_identity_established=False, released_authority=False,
        current_view_authority=False, writer_authority=False, product_authority=False,
        projection_grants_additional_authority=False)


def build_terminal_partition_closure(
        adapted_pairs, classes, *, subject_schemas=(COMPLETE_NF_SUBJECT_SCHEMA,),
        theorem_pairs=False, selected_scope=None):
    """Close terminal pair handoffs as one existing category-v2 partition."""
    try:
        adapted_values = list(adapted_pairs)
    except TypeError as exc:
        raise CategoryV2CandidateRejected(
            "terminal pair handoffs are not iterable") from exc
    if not adapted_values:
        _reject("terminal partition requires at least one pair handoff")

    assignments = {}
    pair_documents = []
    subjects = {}
    for index, adapted in enumerate(adapted_values):
        if not isinstance(adapted, dict):
            _reject("terminal pair handoff changed its result envelope")
        try:
            pair = adapted["pair_disposition"]
            source_assignments = adapted["source_artifact_assignments"]
            terminal_assignments = (adapted["theorem_premise_assignments"]
                if theorem_pairs else (adapted["replay_receipt_assignment"],
                    adapted["matrix_result_projection_assignment"]))
        except KeyError as exc:
            raise CategoryV2CandidateRejected(
                "terminal pair handoff lacks its exact closure assignments"
            ) from exc
        validate_pair_disposition(pair)
        body = pair["canonical_identity"]["payload"]
        if body["disposition"] not in {"EQUIVALENT", "DISTINCT"}:
            _reject("terminal partition received a nonterminal pair")
        pair_documents.append(pair)
        for subject in body["subjects"]:
            key = subject["subject_key"]
            prior = subjects.get(key)
            if prior is not None and prior != subject:
                _reject(
                    "one partition subject changed across terminal pairs")
            subjects[key] = subject
        for reference, raw in (
                *source_assignments, *terminal_assignments):
            _put_assignment(
                assignments, reference, raw,
                "terminal pair closure artifact %d" % index)
        pair_reference, pair_raw = _document_assignment(pair)
        _put_assignment(
            assignments, pair_reference, pair_raw,
            "terminal category-v2 pair disposition")

    pair_documents.sort(key=lambda row: row["pair_disposition_id"])
    scope = build_selected_scope(tuple(subjects.values()))
    if selected_scope is not None and scope != selected_scope:
        _reject("terminal pairs do not cover the entire supplied selected scope")
    partition = build_partition(
        scope, classes, tuple(pair_documents))
    scope_reference, scope_raw = _document_assignment(scope)
    partition_reference, partition_raw = _document_assignment(partition)
    _put_assignment(
        assignments, scope_reference, scope_raw,
        "terminal category-v2 selected scope")
    _put_assignment(
        assignments, partition_reference, partition_raw,
        "terminal category-v2 partition")

    registry = _category_v2_profile_registry(subject_schemas=subject_schemas,
        theorem_pairs=theorem_pairs)
    try:
        resolved, _ = CLOSURE.build_and_resolve_closure(
            (partition_reference,), tuple(assignments.values()), registry)
    except (CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            TypeError, ValueError) as exc:
        raise CategoryV2CandidateRejected(
            "terminal category-v2 partition closure did not resolve") from exc
    # The builder already validated these immutable assignments completely.
    # Physical archive loading below is the separate read boundary.
    reopened = _reopen_partition_closure(resolved, subject_schemas=subject_schemas,
        theorem_pairs=theorem_pairs)
    reopened["profile_registry"] = registry
    return reopened


def _reopen_partition_closure(resolved, *, subject_schemas=(COMPLETE_NF_SUBJECT_SCHEMA,),
        theorem_pairs=False):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        _reject("terminal partition archive did not reopen as one closure")
    if len(resolved.root_ids) != 1:
        _reject("terminal partition archive changed its root count")
    partition = loads_partition(
        resolved.artifact_bytes(resolved.root_ids[0]))
    partition_body = partition["canonical_identity"]["payload"]
    scope_reference = partition_body["selected_scope"]
    if resolved.artifact_reference(
            scope_reference["artifact_id"]) != scope_reference:
        _reject("terminal partition archive changed its selected scope")
    scope = loads_selected_scope(
        resolved.artifact_bytes(scope_reference["artifact_id"]))
    # Typed/hash-complete artifacts alone do not join a positive receipt to
    # its actual mathematical result. This is a read-only semantic check;
    # neither current implementation hashes nor a new native run are required.
    parents = {}
    for member in scope["canonical_identity"]["payload"]["members"]:
        reference = member["local_validity_evidence"]
        if not isinstance(reference, dict) or resolved.artifact_reference(
                reference["artifact_id"]) != reference:
            _reject("partition member lost its positive parent reference")
        receipt_raw = resolved.artifact_bytes(reference["artifact_id"])
        receipt = _loads_positive_parent_receipt(receipt_raw, subject_schemas=subject_schemas)
        if receipt["body"]["subject"] != member["presentation"]:
            _reject("partition member differs from its proved subject")
        parents[member["presentation"]["artifact_id"]] = OBJECT.resolve_recorded_execution(receipt_raw,
            lambda ref: resolved.artifact_bytes(ref["artifact_id"]))
    pairs = []
    for proof in partition_body["pair_proofs"]:
        reference = proof["pair_disposition"]
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            _reject("terminal partition archive changed one pair proof")
        pairs.append(loads_pair_disposition(
            resolved.artifact_bytes(reference["artifact_id"])))
    if theorem_pairs:
        reports, sources = {}, {}
        for pair in pairs:
            body = pair["canonical_identity"]["payload"]
            if body["assurance_profile"] != CYCLIC_THEOREM_ASSURANCE:
                _reject("theorem partition mixed an unqualified pair route")
            for reference in body["terminal_evidence"]:
                if (reference["artifact_schema"] != SOURCE_PARENT.PROFILE or
                        resolved.artifact_reference(reference["artifact_id"]) != reference):
                    _reject("theorem pair lost its complete premise reference")
                report = _loads_source_parent_report(resolved.artifact_bytes(reference["artifact_id"]))
                key = report["subject"]["artifact_id"]
                if key in reports:
                    if reports[key] != (reference, report):
                        _reject("theorem partition changed a parent's premise report")
                    continue
                if key not in parents:
                    _reject("theorem premise refers outside the selected parents")
                source_ref = report["source"]
                if resolved.artifact_reference(source_ref["artifact_id"]) != source_ref:
                    _reject("theorem premise changed its source reference")
                source_raw = resolved.artifact_bytes(source_ref["artifact_id"])
                SOURCE_PARENT.validate_recorded_source_parent(source_raw, parents[key], report)
                sources[source_ref["artifact_id"]] = _loads_cyclic_source(source_raw)
                reports[key] = (reference, report)
        if set(reports) != set(parents):
            _reject("theorem partition omitted a complete parent premise")
        for pair in pairs:
            expected = _theorem_pair(pair["canonical_identity"]["payload"]["subjects"], reports, sources)
            if pair != expected:
                _reject("theorem pair contradicts its complete source criterion")
    else:
        for pair in pairs:
            body = pair["canonical_identity"]["payload"]
            if (body["assurance_profile"] !=
                    "matrix-equivalence-v2-fresh-proved-parent-persisted-terminal-replay@candidate-v1" or
                    body["category_level"] != "F" or
                    body["categorical_profile"] != "fusion_category" or
                    body["mathematical_ruleset"] != "equivalence@v2"):
                _reject("matrix partition requires its qualified complete fusion-pair route")
            terminal = {r["artifact_schema"]: r for r in body["terminal_evidence"]}
            if len(body["terminal_evidence"]) != 3 or set(terminal) != {
                    PAIR.PAIR_SCHEMA, PAIR.MATRIX_KERNEL_SCHEMA, PAIR.PROVED_PARENT_REPLAY_SCHEMA}:
                _reject("matrix partition lost its exact pair, result or replay receipt")
            for reference in terminal.values():
                if resolved.artifact_reference(reference["artifact_id"]) != reference:
                    _reject("matrix partition changed a terminal proof reference")
            pair_ref, result_ref, replay_ref = (terminal[schema] for schema in (
                PAIR.PAIR_SCHEMA, PAIR.MATRIX_KERNEL_SCHEMA, PAIR.PROVED_PARENT_REPLAY_SCHEMA))
            proved_pair = PAIR.loads_exact_presentation_pair(resolved.artifact_bytes(pair_ref["artifact_id"]))
            result = PAIR.loads_pair_result_artifact(resolved.artifact_bytes(result_ref["artifact_id"]))
            replay = PAIR.loads_proved_parent_replay_receipt_artifact(resolved.artifact_bytes(replay_ref["artifact_id"]))
            proved_body = proved_pair["body"]
            expected = {m["subject"]["artifact_id"]: m for m in proved_body["members"]}
            if (proved_body["categorical_profile"] != body["categorical_profile"] or
                    set(expected) != {s["presentation"]["artifact_id"] for s in body["subjects"]} or
                    any(s["presentation"] != expected[s["presentation"]["artifact_id"]]["subject"] or
                        s["local_validity_evidence"] != expected[s["presentation"]["artifact_id"]]["parent_receipt"]
                        for s in body["subjects"])):
                _reject("matrix partition compares different proved subjects or parents")
            family_ref = proved_body["frozen_parent_family"]
            family = DOMAIN.loads_exact_frozen_parent_family(resolved.artifact_bytes(family_ref["artifact_id"]))
            if (family_ref["artifact_id"] != family["manifest_id"] or
                    family["body"]["member_proposition_profile"] != proved_body["member_proposition_profile"] or
                    any(member not in family["body"]["members"] for member in proved_body["members"])):
                _reject("matrix partition pair differs from its frozen proved family")
            PAIR.validate_recorded_replay_join(proved_pair, result, replay,
                pair_reference=pair_ref, result_reference=result_ref)
            if body["disposition"] != replay["replayed_pair_outcome"]:
                _reject("matrix partition contradicts its recorded exact pair proof")
    validate_partition_with_dependencies(
        partition, scope, tuple(pairs))
    return {
        "selected_scope": scope,
        "partition": partition,
        "pair_dispositions": tuple(pairs),
        "resolved_closure": resolved,
        "scientific_authority": False,
        "category_identity_authority": False,
        "census_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def archive_terminal_partition_closure(
        adapted_pairs, classes, output_directory, *, subject_schemas=(COMPLETE_NF_SUBJECT_SCHEMA,),
        theorem_pairs=False, selected_scope=None):
    """Persist a terminal finite partition through the common archive."""
    built = build_terminal_partition_closure(adapted_pairs, classes, subject_schemas=subject_schemas,
        theorem_pairs=theorem_pairs, selected_scope=selected_scope)
    output = Path(output_directory).absolute()
    if (
            output.exists() or output.is_symlink() or
            not output.parent.is_dir() or output.parent.is_symlink()):
        _reject("terminal partition output must be one fresh local directory")
    registry = built["profile_registry"]
    resolved = built["resolved_closure"]
    try:
        # The partition's pre-publication scientific joins above remain
        # separate from the archive's exact-byte/dependency checks.
        result, reopened = CLOSURE.publish_archive(
            tuple(resolved.artifact_reference(key) for key in resolved.root_ids),
            tuple((resolved.artifact_reference(key), resolved.artifact_bytes(key))
                for key in resolved.artifact_ids
                if key != registry.reference["artifact_id"]),
            registry, str(output))
    except (CLOSURE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise CategoryV2CandidateRejected(
            "terminal category-v2 partition archive failed") from exc
    # Publication has compared every physical byte with the checked inputs.
    # Reuse this operation's semantic joins; later reads check them afresh.
    built.pop("profile_registry")
    built["resolved_closure"] = reopened
    built["archive_result"] = result
    return built


def reopen_terminal_partition_archive(
        output_directory, manifest_id, *, subject_schemas=(COMPLETE_NF_SUBJECT_SCHEMA,),
        theorem_pairs=False):
    """Publicly reopen one persisted terminal partition without category algebra."""
    registry = _category_v2_profile_registry(subject_schemas=subject_schemas, theorem_pairs=theorem_pairs)
    try:
        resolved = CLOSURE.load_archive(
            str(Path(output_directory).absolute()), manifest_id, registry)
    except (CLOSURE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise CategoryV2CandidateRejected(
            "terminal category-v2 partition archive did not reopen") from exc
    return _reopen_partition_closure(resolved, subject_schemas=subject_schemas, theorem_pairs=theorem_pairs)


def archive_cyclic_theorem_partition(selected_scope, source_parents, output_directory, *, environment=None):
    """Check all supplied parents once, then archive their theorem partition.

    ``source_parents`` contains exact source bytes and complete ClosedObjectExecution
    values. The separate frozen scope fixes the entire denominator before checks;
    missing/duplicate parents reject. No saved premise report is accepted. The
    finite planner and archive are unchanged owners, and original parents are
    immutable. Failure produces no pair or category-nonexistence conclusion.
    """
    validate_selected_scope(selected_scope)
    members = selected_scope["canonical_identity"]["payload"]["members"]
    by_id = {m["presentation"]["artifact_id"]: m for m in members}
    inputs, sources = {}, {}
    for source_raw, execution in source_parents:
        if not isinstance(execution, OBJECT.ClosedObjectExecution):
            _reject("theorem partition requires resolved complete positive parents")
        receipt = execution.receipt
        subject_id = receipt["body"]["subject"]["artifact_id"]
        if subject_id in inputs or subject_id not in by_id:
            _reject("theorem partition repeated a parent or left its frozen scope")
        member = by_id[subject_id]
        if (member["presentation"] != receipt["body"]["subject"] or
                member["local_validity_evidence"] != RECEIPT.document_reference(receipt, primary_only=False) or
                member["category_level"] != "F" or member["categorical_profile"] != "fusion_category" or
                member["mathematical_ruleset"] != CYCLIC_THEOREM_RULESET):
            _reject("theorem partition changed a complete parent or equivalence scope")
        source = _loads_cyclic_source(source_raw)
        sources[source["artifact_id"]] = source
        inputs[subject_id] = (source_raw, execution)
    if len(inputs) < 2 or set(inputs) != set(by_id):
        _reject("theorem partition requires every member of its frozen multi-parent scope")
    if len({s["body"]["order"] for s in sources.values()}) != 1:
        _reject("theorem partition requires one cyclic group order")
    output = Path(output_directory)
    if output.exists() or output.is_symlink() or not output.parent.is_dir():
        _reject("theorem partition output must be fresh before any computation")

    assignments, reports, groups = {}, {}, {}
    for subject_id, (source_raw, execution) in sorted(inputs.items()):
        report = SOURCE_PARENT.replay_source_parent(source_raw, execution, environment=environment)
        raw = CI.canonical_bytes(report)
        ref = REFERENCE.build("cyclic-source-parent-sha256-" + hashlib.sha256(raw).hexdigest(),
            SOURCE_PARENT.PROFILE, raw)
        reports[subject_id] = (ref, report)
        _put_assignment(assignments, ref, raw, "complete theorem premise")
        _put_assignment(assignments, report["source"], source_raw, "complete theorem source")
        receipt = execution.receipt
        receipt_ref = RECEIPT.document_reference(receipt, primary_only=False)
        references = [receipt_ref] + [row.reference for row in _receipt_occurrences(receipt)]
        for reference in references:
            _put_assignment(assignments, reference, execution.artifact_bytes(reference["artifact_id"]),
                "positive theorem parent")
        orbit = canonical_source_orbit(sources[report["source"]["artifact_id"]])
        groups.setdefault(CI.canonical_json(orbit["canonical_tuple"]), []).append(by_id[subject_id])

    classes = sorted((sorted(group, key=lambda m: m["subject_key"]) for group in groups.values()),
        key=lambda group: group[0]["subject_key"])
    edges = [(group[0], member) for group in classes for member in group[1:]]
    edges.extend(combinations([group[0] for group in classes], 2))
    pairs = [_theorem_pair(edge, reports, sources) for edge in edges]
    planned = plan_selected_partition(members, pairs)
    if planned["next_pair"] is not None or planned["processed_member_count"] != len(members):
        _reject("theorem edges failed complete selected-partition accounting")
    adapted = [dict(pair_disposition=pair,
        source_artifact_assignments=tuple(assignments.values()) if index == 0 else (),
        theorem_premise_assignments=())
        for index, pair in enumerate(planned["required_pair_dispositions"])]
    profiles = tuple(sorted({m["presentation"]["artifact_schema"] for m in members}))
    return archive_terminal_partition_closure(adapted, planned["classes"], output_directory,
        subject_schemas=profiles, theorem_pairs=True, selected_scope=selected_scope)
