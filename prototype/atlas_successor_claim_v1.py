"""Content-bound successor N/F/R predicate claims for ADR 0038.

The three claim levels are deliberately distinct:

* N records the exact resolved based-ring identity supplied by a positive
  N-validity plus canonicalization support record;
* F records that one exact scalar associator orbit is a fusion category; and
* R records that one exact joint scalar F/R orbit is a braided fusion
  category.

F requires the exact N claim for its based-ring parent.  R requires the exact
F claim for its fusion parent.  Every claim also retains the complete typed
support-record closure needed by that level.  This module proves neither
solution-family exhaustion nor a category census and grants no admission,
state, writer, release, or product authority.
"""

import copy
import hashlib
import json
import os
from functools import cmp_to_key, lru_cache

import jsonschema

import atlas_profile_registry as ATLAS
import atlas_record_engine as RECORD_ENGINE
import atlas_runtime_contract_v1 as RUNTIME
import atlas_support_record_v1 as SUPPORT_V1
import atlas_support_record_v2 as SUPPORT_V2
import canonical_identity as CI
import identity_domain_registry_artifact_v12 as IDENTITIES
import kb_identity_v2 as K2


DOCUMENT_SCHEMA = "scientific-successor-claim-record@v1-candidate"
BODY_SCHEMA = "scientific-successor-claim-record-body@v1"
KEY_BODY_SCHEMA = "scientific-successor-claim-key-body@v1"
ASSERTION_SCHEMA = "scientific-successor-claim-assertion@v1"
VALUE_SCHEMA = "scientific-successor-claim-exact-value@v1"
PROPOSITION_REFERENCE_SCHEMA = "atlas-proposition-entry-reference@v2"
SEMANTIC_CONTEXT_SCHEMA = "scientific-claim-semantic-context@v2"
QUANTIFIER_SCHEMA = "single-exact-subject-quantifier@v1"
EQUIVALENCE_SCOPE_SCHEMA = "scientific-claim-equivalence-scope@v2"
PRIMARY_ARTIFACT_SCHEMA = "scientific-successor-claim-primary-artifact@v1"
REQUIRED_CLAIM_SCHEMA = "scientific-successor-required-claim@v1"
SCOPE_SCHEMA = "scientific-successor-claim-scope-boundary@v1"
CLAIM_CONTRACT = "successor-nfr-predicate-claims@candidate-v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_successor_claim_v1_candidate.schema.json")

_KEY_PROFILE = {
    "object_kind": "scientific_claim_key",
    "identity_profile": "scientific-successor-claim-key-body@v1",
    "equivalence_ruleset": (
        "exact-versioned-subject-proposition-context-"
        "body-equality@v1"),
}
_CLAIM_PROFILE = {
    "object_kind": "scientific_claim_record",
    "identity_profile": "scientific-successor-claim-record-body@v1",
    "equivalence_ruleset": (
        "exact-key-value-artifact-proposition-support-dependency-"
        "body-equality@v1"),
}

_LEVEL = {
    "N": {
        "subject_kind": "based_ring",
        "section": "core_data",
        "proposition_id": "based_ring_identity",
        "value_profile": "canonical-based-ring-reference@v1",
        "equivalence_profile": "unit-duality-layout-lexmin@v1",
        "artifact_profile": "n_coordinates",
        "required_claim_level": None,
        "required_claim_role": None,
    },
    "F": {
        "subject_kind": "fusion_parent",
        "support_subject_kind": "fusion_parent",
        "support_profile": SUPPORT_V2.F_SUPPORT_PROFILE,
        "support_parent_kind": "based_ring",
        "support_proposition_role": "fusion_category_validity",
        "section": "categorical_profiles",
        "proposition_id": "fusion_category",
        "value_profile": "proved-boolean@v1",
        "equivalence_profile": "equivalence@v1",
        "artifact_profile": "f_coordinates",
        "required_claim_level": "N",
        "required_claim_role": "based_ring_identity_premise",
    },
    "R": {
        "subject_kind": "braided_parent",
        "support_subject_kind": "braided_parent",
        "support_profile": SUPPORT_V2.R_SUPPORT_PROFILE,
        "support_parent_kind": "fusion_parent",
        "support_proposition_role": "braided_fusion_category_validity",
        "section": "categorical_profiles",
        "proposition_id": "braided_fusion_category",
        "value_profile": "proved-boolean@v1",
        "equivalence_profile": "equivalence@v1-joint-fr-gauge@2",
        "artifact_profile": "r_coordinates",
        "required_claim_level": "F",
        "required_claim_role": "fusion_category_parent",
    },
}


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


@lru_cache(maxsize=1)
def _profile_entries():
    registry, _raw = IDENTITIES.load_registry(
        expected_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    return IDENTITIES.resolve_profiles(
        registry, (_KEY_PROFILE, _CLAIM_PROFILE),
        expected_registry_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)


def _profile(profile):
    return _profile_entries()[profile["identity_profile"]]


def _mint(profile, payload):
    entry = _profile(profile)
    return RECORD_ENGINE.mint_identity_streaming(
        entry["domain"], entry["namespace"], copy.deepcopy(payload))


def _validate_profile_identity(profile, identity):
    entry = _profile(profile)
    RECORD_ENGINE.validate_identity_streaming(
        identity, expected_domain=entry["domain"],
        expected_namespace=entry["namespace"])
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"]):
        raise ValueError("successor claim identity profile changed")
    return identity


def _reference(identity):
    return RECORD_ENGINE.identity_reference(
        identity, streaming=True, copy_identity=False)


def _reference_identity(reference, label):
    if (
            not isinstance(reference, dict) or
            set(reference) != {"schema", "id", "canonical_identity"} or
            reference.get("schema") != K2.IDENTITY_REFERENCE_SCHEMA or
            not isinstance(reference.get("id"), str)):
        raise ValueError(label + " is not an exact identity reference")
    identity = reference["canonical_identity"]
    RECORD_ENGINE.validate_identity_streaming(identity)
    if reference["id"] != identity["id"]:
        raise ValueError(label + " address changed")
    return identity


def _same(left, right, label):
    return RECORD_ENGINE.same_identity(
        left, right, label, streaming=True)


def _document(identity):
    return {
        "schema": DOCUMENT_SCHEMA,
        "claim_id": identity["id"],
        "canonical_identity": identity,
    }


def _document_identity(document):
    if (
            not isinstance(document, dict) or
            set(document) != {"schema", "claim_id", "canonical_identity"} or
            document.get("schema") != DOCUMENT_SCHEMA):
        raise ValueError("invalid successor claim document")
    identity = _validate_profile_identity(
        _CLAIM_PROFILE, document["canonical_identity"])
    if document["claim_id"] != identity["id"]:
        raise ValueError("successor claim address changed")
    return identity


def claim_identity(value):
    if isinstance(value, dict) and value.get("schema") == DOCUMENT_SCHEMA:
        return _document_identity(value)
    return _validate_profile_identity(_CLAIM_PROFILE, value)


def claim_key_identity(value):
    if isinstance(value, dict) and value.get("schema") == DOCUMENT_SCHEMA:
        value = _document_identity(value)
    if (
            isinstance(value, dict) and
            value.get("payload", {}).get("schema") == BODY_SCHEMA):
        value = _reference_identity(
            value["payload"]["assertion"]["claim_key"], "claim key")
    return _validate_profile_identity(_KEY_PROFILE, value)


@lru_cache(maxsize=1)
def _atlas_contract():
    document, _raw = ATLAS.load_registry()
    ATLAS.validate_registry(document)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    rows = {}
    for section in ("categorical_profiles", "core_data"):
        for row in document[section]:
            rows[(section, row["id"])] = copy.deepcopy(row)
    return document, digest, rows


def _runtime_binding(runtime_identity, runtime_cache=None):
    """Freshly validate one runtime, with exact outer-transaction reuse.

    A cache entry is usable only after comparing the complete canonical
    envelope with the previously validated value.  The cache is created by a
    public build/validate operation and is never persisted across operations.
    """
    if runtime_cache is not None:
        if not isinstance(runtime_cache, dict):
            raise ValueError("successor claim runtime cache is not exact")
        prior = runtime_cache.get(runtime_identity.get("id")) if isinstance(
            runtime_identity, dict) else None
        if prior is not None:
            _same(
                prior["identity"], runtime_identity,
                "successor claim cached runtime")
            return prior["document"]
    document = RUNTIME.validate_runtime_contract_identity(runtime_identity)
    if runtime_cache is not None:
        runtime_cache[runtime_identity["id"]] = {
            "identity": copy.deepcopy(runtime_identity),
            "document": document,
        }
    return document


def _proposition_reference(level):
    profile = _LEVEL[level]
    registry, digest, rows = _atlas_contract()
    key = (profile["section"], profile["proposition_id"])
    if key not in rows:
        raise ValueError("successor claim proposition is absent from Atlas")
    return {
        "schema": PROPOSITION_REFERENCE_SCHEMA,
        "atlas_profile_registry": {
            "schema": registry["schema"],
            "registry_version": registry["registry_version"],
            "semantic_sha256": digest,
        },
        "section": key[0],
        "entry": rows[key],
    }


def _semantic_context(level, subject):
    return {
        "schema": SEMANTIC_CONTEXT_SCHEMA,
        "hypotheses": [],
        "quantifier": {"schema": QUANTIFIER_SCHEMA},
        "conventions": [],
        "equivalence_scope": {
            "schema": EQUIVALENCE_SCOPE_SCHEMA,
            "subject_identity_domain": subject["domain"],
            "equivalence_profile": _LEVEL[level]["equivalence_profile"],
        },
    }


def _claim_key(level, subject):
    RECORD_ENGINE.validate_identity_streaming(subject)
    payload = {
        "schema": KEY_BODY_SCHEMA,
        "claim_contract": CLAIM_CONTRACT,
        "subject_kind": _LEVEL[level]["subject_kind"],
        "subject": _reference(subject),
        "proposition": _proposition_reference(level),
        "semantic_context": _semantic_context(level, subject),
    }
    return _mint(_KEY_PROFILE, payload)


def _v1_support_identity(value, expected_schema):
    if isinstance(value, dict) and value.get("schema") == expected_schema:
        if set(value) != {"schema", "support_record_id", "canonical_identity"}:
            raise ValueError("invalid support-v1 document")
        identity = value["canonical_identity"]
        if value["support_record_id"] != identity.get("id"):
            raise ValueError("support-v1 address changed")
    else:
        identity = value
    profile = (
        SUPPORT_V1._SUBJECT_PROFILE
        if expected_schema == SUPPORT_V1.SUBJECT_DOCUMENT_SCHEMA
        else SUPPORT_V1._RELATION_PROFILE)
    SUPPORT_V1._validate_profile_identity(profile, identity)
    jsonschema.validate({
        "schema": expected_schema,
        "support_record_id": identity["id"],
        "canonical_identity": identity,
    }, SUPPORT_V1._load_schema())
    return identity


def _v2_support_identity(value):
    if isinstance(value, dict) and value.get("schema") == SUPPORT_V2.DOCUMENT_SCHEMA:
        if set(value) != {"schema", "support_record_id", "canonical_identity"}:
            raise ValueError("invalid support-v2 document")
        identity = value["canonical_identity"]
        if value["support_record_id"] != identity.get("id"):
            raise ValueError("support-v2 address changed")
    else:
        identity = value
    SUPPORT_V2._validate_profile_identity(identity)
    jsonschema.validate({
        "schema": SUPPORT_V2.DOCUMENT_SCHEMA,
        "support_record_id": identity["id"],
        "canonical_identity": identity,
    }, SUPPORT_V2._load_schema())
    return identity


def _record_runtime(identity, label):
    body = identity.get("payload")
    if not isinstance(body, dict) or "runtime_contract" not in body:
        raise ValueError(label + " has no runtime binding")
    return _reference_identity(body["runtime_contract"], label + " runtime")


def _v1_subject_projection(subject_record):
    identity = _v1_support_identity(
        subject_record, SUPPORT_V1.SUBJECT_DOCUMENT_SCHEMA)
    body = identity["payload"]
    if (
            body.get("schema") != SUPPORT_V1.SUBJECT_BODY_SCHEMA or
            body.get("support_profile") != SUPPORT_V1.SUBJECT_SUPPORT_PROFILE or
            body.get("outcome") != "PROVED_RESOLVED" or
            body.get("equivalence_context_consumed") is not False or
            body.get("complete_support_accounting") is not True or
            body.get("released_authority") is not False or
            body.get("product_authority") is not False):
        raise ValueError("N claim support crossed its scientific boundary")
    subjects = _reference_identity(body["subject"], "N support subject")
    if len(body.get("primary_artifacts", ())) != 1:
        raise ValueError("N claim support lacks its exact primary artifact")
    artifact_row = body["primary_artifacts"][0]
    if (
            artifact_row.get("role") != "subject_coordinates" or
            artifact_row.get("artifact_profile") != "n_coordinates"):
        raise ValueError("N claim support primary artifact changed role")
    artifact = _reference_identity(artifact_row["artifact"], "N artifact")
    propositions = {
        row.get("role"): _reference_identity(
            row.get("proposition"), "N support proposition")
        for row in body.get("propositions", ())}
    if set(propositions) != {
            "based_ring_canonical_identity", "n_based_ring_validity_v2"}:
        raise ValueError("N claim support proposition set changed")
    return {
        "record": identity,
        "runtime": _record_runtime(identity, "N support"),
        "subject": subjects,
        "artifact": artifact,
        "validity": propositions["n_based_ring_validity_v2"],
        "support_closure": [identity],
    }


def _v1_relation_projection(relation_record, subject_projection):
    """Validate and join one typed equivalence-context support record.

    The relation is an admitted support artifact for F/R consumers, not a
    category identity.  Schema validation alone cannot establish that its
    subject, N presentation, and sole support dependency are the same exact
    objects carried by the resolved based-ring support record, so those joins
    remain explicit here.
    """
    identity = _v1_support_identity(
        relation_record, SUPPORT_V1.RELATION_DOCUMENT_SCHEMA)
    body = identity["payload"]
    if (
            body.get("schema") != SUPPORT_V1.RELATION_BODY_SCHEMA or
            body.get("relation_profile") !=
                SUPPORT_V1.RELATION_SUPPORT_PROFILE or
            body.get("artifact_class") != "equivalence_context" or
            body.get("subject_kind") != "based_ring" or
            body.get("allowed_consumer_scopes") != [
                SUPPORT_V1.RELATION_CONSUMER_SCOPE] or
            body.get("outcome") != "PROVED_RELATED" or
            body.get("required_for_n_subject") is not False or
            body.get("context_is_category_identity") is not False or
            body.get("complete_support_accounting") is not True or
            body.get("released_authority") is not False or
            body.get("product_authority") is not False):
        raise ValueError("F/R relation support crossed its boundary")

    subject = _reference_identity(
        body["subject"], "F/R relation support subject")
    primary = _reference_identity(
        body["primary_artifact"], "F/R relation primary artifact")
    context = _reference_identity(
        body["artifact"], "F/R relation equivalence context")
    endpoint_subject = _reference_identity(
        body["endpoints"]["based_ring_subject"],
        "F/R relation subject endpoint")
    endpoint_presentation = _reference_identity(
        body["endpoints"]["logical_presentation"],
        "F/R relation presentation endpoint")
    dependencies = [
        _reference_identity(row, "F/R relation support dependency")
        for row in body["support_dependencies"]]
    propositions = {
        row.get("role"): _reference_identity(
            row.get("proposition"), "F/R relation proposition")
        for row in body["propositions"]}
    if set(propositions) != {"based_ring_canonical_identity"}:
        raise ValueError("F/R relation proposition set changed")
    if len(dependencies) != 1:
        raise ValueError("F/R relation lacks its exact N support")

    _same(subject, subject_projection["subject"], "F/R relation subject")
    _same(primary, subject_projection["artifact"], "F/R relation N artifact")
    _same(endpoint_subject, subject, "F/R relation subject endpoint")
    _same(endpoint_presentation, primary, "F/R relation N endpoint")
    _same(
        dependencies[0], subject_projection["record"],
        "F/R relation N support")
    _same(
        _record_runtime(identity, "F/R relation support"),
        subject_projection["runtime"], "F/R relation runtime")
    return {
        "record": identity,
        "runtime": _record_runtime(identity, "F/R relation support"),
        "subject": subject,
        "artifact": context,
    }


def _v2_direct_dependencies(identity):
    rows = [
        _reference_identity(reference, "F/R support dependency")
        for reference in identity["payload"].get("support_dependencies", ())]
    if len({row["id"] for row in rows}) != len(rows):
        raise ValueError("F/R support repeats a dependency")
    return rows


def _fr_projection(level, support_record):
    identity = _v2_support_identity(support_record)
    body = identity["payload"]
    expected = _LEVEL[level]
    if (
            body.get("schema") != SUPPORT_V2.BODY_SCHEMA or
            body.get("resolution_level") != level or
            body.get("support_profile") != expected["support_profile"] or
            body.get("subject_kind") != expected["support_subject_kind"] or
            body.get("semantic_parent_kind") !=
                expected["support_parent_kind"] or
            body.get("outcome") != "PROVED_RESOLVED" or
            body.get("complete_primary_artifact") is not True or
            body.get("complete_direct_validation_result") is not True or
            body.get("context_consumed") is not True or
            body.get("complete_support_accounting") is not True or
            body.get("solution_family_exhaustion_computed") is not False or
            body.get("solution_set_orbit_partition_computed") is not False or
            body.get("global_braiding_enumeration_computed") is not False or
            body.get("released_authority") is not False or
            body.get("product_authority") is not False):
        raise ValueError(level + " claim support crossed its boundary")
    subject = _reference_identity(body["subject"], level + " support subject")
    parent = _reference_identity(
        body["semantic_parent"], level + " support parent")
    artifact_row = body.get("primary_artifact")
    if (
            not isinstance(artifact_row, dict) or
            artifact_row.get("role") != "subject_coordinates" or
            artifact_row.get("artifact_profile") !=
                expected["artifact_profile"]):
        raise ValueError(level + " claim primary artifact changed role")
    artifact = _reference_identity(
        artifact_row["artifact"], level + " support artifact")
    proposition_row = body.get("validity_proposition")
    if (
            not isinstance(proposition_row, dict) or
            proposition_row.get("role") !=
                expected["support_proposition_role"]):
        raise ValueError(level + " claim support has no validity proposition")
    proposition = _reference_identity(
        proposition_row["proposition"], level + " validity proposition")
    direct = _v2_direct_dependencies(identity)

    if level == "F":
        by_schema = {row["payload"].get("schema"): row for row in direct}
        subject_support = by_schema.get(SUPPORT_V1.SUBJECT_BODY_SCHEMA)
        relation = by_schema.get(SUPPORT_V1.RELATION_BODY_SCHEMA)
        if len(by_schema) != 2 or subject_support is None or relation is None:
            raise ValueError("F claim lacks exact based-ring support/context")
        base_subject = _v1_subject_projection(subject_support)
        relation_projection = _v1_relation_projection(
            relation, base_subject)
        _same(parent, base_subject["subject"], "F claim based-ring parent")
        closure = [
            identity, base_subject["record"], relation_projection["record"]]
    else:
        by_schema = {row["payload"].get("schema"): row for row in direct}
        fusion_support = by_schema.get(SUPPORT_V2.BODY_SCHEMA)
        relation = by_schema.get(SUPPORT_V1.RELATION_BODY_SCHEMA)
        if len(by_schema) != 2 or fusion_support is None or relation is None:
            raise ValueError("R claim lacks exact F support/context")
        fusion = _fr_projection("F", fusion_support)
        relation = _v1_support_identity(
            relation, SUPPORT_V1.RELATION_DOCUMENT_SCHEMA)
        _same(
            relation, fusion["relation"],
            "R claim equivalence context relation")
        _same(parent, fusion["subject"], "R claim fusion parent")
        closure = [identity] + fusion["support_closure"]

    unique = {}
    for row in closure:
        prior = unique.setdefault(row["id"], row)
        _same(prior, row, level + " support closure")
    closure = list(unique.values())
    RECORD_ENGINE.canonical_sort(closure, streaming=True)
    for dependency in closure:
        _same(
            _record_runtime(dependency, level + " support closure"),
            _record_runtime(identity, level + " support"),
            level + " support runtime")
    return {
        "record": identity,
        "runtime": _record_runtime(identity, level + " support"),
        "subject": subject,
        "parent": parent,
        "artifact": artifact,
        "validity": proposition,
        "relation": (
            relation_projection["record"] if level == "F" else relation),
        "support_closure": closure,
    }


def _claim_level(identity):
    body = identity.get("payload")
    if not isinstance(body, dict) or body.get("schema") != BODY_SCHEMA:
        raise ValueError("successor claim has an invalid body")
    level = body.get("claim_level")
    if level not in _LEVEL:
        raise ValueError("successor claim has an unsupported level")
    return level


def _canonical_references(identities, label):
    references = [_reference(row) for row in identities]
    references.sort(key=cmp_to_key(RECORD_ENGINE.iterative_canonical_compare))
    if len({row["id"] for row in references}) != len(references):
        raise ValueError(label + " repeats an identity")
    return references


def _scope_boundary():
    return {
        "schema": SCOPE_SCHEMA,
        "single_valid_presentation_orbit_only": True,
        "solution_family_exhaustion_computed": False,
        "solution_set_orbit_partition_computed": False,
        "global_braiding_enumeration_computed": False,
        "category_census_completeness_computed": False,
    }


def _required_claim(
        level, value, parent, *, runtime_cache=None, seen=None,
        validated=None):
    required_level = _LEVEL[level]["required_claim_level"]
    if required_level is None:
        if value is not None:
            raise ValueError("N claim cannot acquire a claim premise")
        return []
    if value is None:
        raise ValueError(level + " claim lacks its exact parent claim")
    identity = claim_identity(value)
    validate_claim_identity(
        identity, seen=seen, validated=validated,
        runtime_cache=runtime_cache)
    if _claim_level(identity) != required_level:
        raise ValueError(level + " claim has the wrong parent claim level")
    assertion = identity["payload"]["assertion"]
    key = _reference_identity(assertion["claim_key"], "required claim key")
    required_subject = _reference_identity(
        key["payload"]["subject"], "required claim subject")
    _same(parent, required_subject, level + " required claim parent")
    return [{
        "schema": REQUIRED_CLAIM_SCHEMA,
        "role": _LEVEL[level]["required_claim_role"],
        "claim": _reference(identity),
    }]


def _value(level, subject):
    profile = _LEVEL[level]
    exact = _reference(subject) if level == "N" else True
    return {
        "schema": VALUE_SCHEMA,
        "value_profile": profile["value_profile"],
        "exact_value": exact,
    }


def _build(
        level, runtime_identity, support_record, required_claim=None, *,
        runtime_cache=None, seen=None, validated=None):
    runtime_cache = {} if runtime_cache is None else runtime_cache
    seen = set() if seen is None else seen
    validated = {} if validated is None else validated
    _runtime_binding(runtime_identity, runtime_cache)
    projection = (
        _v1_subject_projection(support_record)
        if level == "N" else _fr_projection(level, support_record))
    _same(projection["runtime"], runtime_identity, level + " claim runtime")
    key = _claim_key(level, projection["subject"])
    required = _required_claim(
        level, required_claim, projection.get("parent"),
        runtime_cache=runtime_cache, seen=seen, validated=validated)
    assertion = {
        "schema": ASSERTION_SCHEMA,
        "claim_key": _reference(key),
        "value": _value(level, projection["subject"]),
        "primary_artifacts": [{
            "schema": PRIMARY_ARTIFACT_SCHEMA,
            "role": "subject_coordinates",
            "artifact_profile": _LEVEL[level]["artifact_profile"],
            "artifact": _reference(projection["artifact"]),
        }],
        "validity_proposition": _reference(projection["validity"]),
        "subject_support": _reference(projection["record"]),
        "support_dependencies": _canonical_references(
            projection["support_closure"], level + " support closure"),
        "required_claims": required,
        "claim_scope": _scope_boundary(),
    }
    payload = {
        "schema": BODY_SCHEMA,
        "activation": "release-candidate",
        "runtime_contract": _reference(runtime_identity),
        "claim_contract": CLAIM_CONTRACT,
        "claim_level": level,
        "assertion": assertion,
        "augments": [],
        "supersedes": [],
        "complete_support_accounting": True,
        "released_authority": False,
        "product_authority": False,
    }
    identity = _mint(_CLAIM_PROFILE, payload)
    document = _document(identity)
    jsonschema.validate(document, _load_schema())
    return document


def build_n_claim(runtime_identity, subject_record):
    return _build("N", runtime_identity, subject_record)


def build_f_claim(runtime_identity, support_record, n_claim):
    return _build("F", runtime_identity, support_record, n_claim)


def build_r_claim(runtime_identity, support_record, f_claim):
    return _build("R", runtime_identity, support_record, f_claim)


def validate_claim_identity(
        identity, *, seen=None, validated=None, runtime_cache=None):
    identity = _validate_profile_identity(_CLAIM_PROFILE, identity)
    if seen is None:
        seen = set()
    if validated is None:
        validated = {}
    if runtime_cache is None:
        runtime_cache = {}
    if identity["id"] in seen:
        raise RECORD_ENGINE.RecordGraphConflict(
            "successor claim dependency graph has a cycle")
    prior = validated.get(identity["id"])
    if prior is not None:
        RECORD_ENGINE.same_identity(
            prior, identity, "successor claim", streaming=True)
        return identity
    seen.add(identity["id"])
    body = identity["payload"]
    level = _claim_level(identity)
    if (
            set(body) != {
                "schema", "activation", "runtime_contract",
                "claim_contract", "claim_level", "assertion", "augments",
                "supersedes", "complete_support_accounting",
                "released_authority", "product_authority"} or
            body.get("activation") != "release-candidate" or
            body.get("claim_contract") != CLAIM_CONTRACT or
            body.get("augments") != [] or body.get("supersedes") != [] or
            body.get("complete_support_accounting") is not True or
            body.get("released_authority") is not False or
            body.get("product_authority") is not False):
        raise ValueError("successor claim body crossed its authority boundary")
    runtime = _reference_identity(
        body["runtime_contract"], "successor claim runtime")
    _runtime_binding(runtime, runtime_cache)
    assertion = body["assertion"]
    if not isinstance(assertion, dict) or assertion.get("schema") != ASSERTION_SCHEMA:
        raise ValueError("successor claim assertion changed schema")
    subject_support = _reference_identity(
        assertion["subject_support"], "claim subject support")
    required_rows = assertion.get("required_claims")
    if not isinstance(required_rows, list):
        raise ValueError("successor required claims are not an array")
    required_value = None
    if required_rows:
        if len(required_rows) != 1:
            raise ValueError("successor claim has noncanonical parent claims")
        row = required_rows[0]
        if (
                not isinstance(row, dict) or
                set(row) != {"schema", "role", "claim"} or
                row.get("schema") != REQUIRED_CLAIM_SCHEMA or
                row.get("role") != _LEVEL[level]["required_claim_role"]):
            raise ValueError("successor required claim changed role")
        required_value = _reference_identity(
            row["claim"], "successor required claim")
        validate_claim_identity(
            required_value, seen=seen, validated=validated,
            runtime_cache=runtime_cache)
    expected = _build(
        level, runtime, subject_support, required_value,
        runtime_cache=runtime_cache, seen=seen, validated=validated)
    _same(identity, expected["canonical_identity"], "successor claim")
    seen.remove(identity["id"])
    validated[identity["id"]] = identity
    return identity


def validate_claim_record(document):
    jsonschema.validate(document, _load_schema())
    validate_claim_identity(_document_identity(document))
    return document


def record_dependencies(value):
    identity = claim_identity(value)
    assertion = identity["payload"]["assertion"]
    rows = [
        ("support_dependency", _reference_identity(
            reference, "claim support dependency"))
        for reference in assertion["support_dependencies"]]
    rows.extend(
        ("required_claim", _reference_identity(
            row["claim"], "claim prerequisite"))
        for row in assertion["required_claims"])
    return rows


def conflict_projection(value):
    identity = claim_identity(value)
    validate_claim_identity(identity)
    assertion = identity["payload"]["assertion"]
    return {
        "claim": identity,
        "claim_key": _reference_identity(assertion["claim_key"], "claim key"),
        "value": assertion["value"],
    }
