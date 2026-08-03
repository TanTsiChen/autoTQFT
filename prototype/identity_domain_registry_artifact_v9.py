"""ADR 0038 release-candidate support/runtime identity overlay.

The based-ring canonical evidence identity registry remains immutable. This
overlay adds only the explicit runtime-contract, subject-resolution-record,
and additional-artifact-relation-record identity profiles. It does not add a
claim, admission, state, writer, migration, or product identity and grants no
scientific verdict or authority.
"""

import hashlib
import json
import os
from functools import lru_cache

import jsonschema

import canonical_identity as CI
import identity_domain_registry as ROOT
import identity_domain_registry_artifact_v8 as BASE


SCHEMA = "identity-domain-artifact-successor-registry@v8"
REGISTRY_VERSION = (
    "autotqft-identity-domains@atlas-artifact-candidate-8-"
    "successor-runtime-support")
AUTHORITY = "identity_resolution_only_no_verdict_no_writer"
PROFILE_SET = (
    "autotqft-stage-i-atlas-artifact-layer-identities@v9-candidate")
BASE_SEMANTIC_SHA256 = BASE.PROPOSAL_REGISTRY_SEMANTIC_SHA256
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "7ee0173599c2eb18c3ffb7a1e19118b1c513e6582fa1044f1fe880466dbd8c1a")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "identity_domain_registry_artifact_v9_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "identity_domain_registry_artifact_v9_candidate.schema.json")

_OPEN_REQUIREMENTS = tuple(sorted(set(BASE._OPEN_REQUIREMENTS) | {
    "human_immutable_rule_release_review",
    "legacy_byte_exact_runtime_differential",
    "released_successor_claim_runtime_adapter",
    "released_support_record_admission",
}))

_ADDITIONAL_ENTRIES = (
    {
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": "sha256",
        "domain": "autotqft.atlas.support.artifact-relation@candidate-v1",
        "equivalence_ruleset": (
            "exact-artifact-subject-endpoint-scope-support-body-equality@v1"),
        "identity_profile": "scientific-artifact-relation-record-body@v1",
        "namespace": "AR",
        "object_kind": "scientific_artifact_relation_record",
        "value_language": "autotqft-exact-json-values@v1",
    },
    {
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": "sha256",
        "domain": "autotqft.atlas.runtime-contract@candidate-v1",
        "equivalence_ruleset": (
            "exact-content-bound-runtime-contract-body-equality@v1"),
        "identity_profile": "scientific-runtime-contract-body@v1",
        "namespace": "RC",
        "object_kind": "scientific_runtime_contract",
        "value_language": "autotqft-exact-json-values@v1",
    },
    {
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": "sha256",
        "domain": "autotqft.atlas.support.subject-resolution@candidate-v1",
        "equivalence_ruleset": (
            "exact-subject-artifact-proposition-evidence-component-"
            "support-body-equality@v1"),
        "identity_profile": "scientific-subject-resolution-record-body@v1",
        "namespace": "SR",
        "object_kind": "scientific_subject_resolution_record",
        "value_language": "autotqft-exact-json-values@v1",
    },
)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _read_bound_base():
    raw = open(BASE.DEFAULT_REGISTRY, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("identity base is not UTF-8") from exc
    if hashlib.sha256(CI.canonical_bytes(document)).hexdigest() != (
            BASE_SEMANTIC_SHA256):
        raise ValueError("identity base differs from immutable binding")
    if (
            document.get("schema") != BASE.SCHEMA or
            document.get("registry_version") != BASE.REGISTRY_VERSION):
        raise ValueError("identity base binding changed")
    return document


@lru_cache(maxsize=1)
def _validated_default_base():
    # The predecessor's complete recursive validator is theorem-sized static
    # work.  Complete it once per process; later calls still reread, decode,
    # canonicalize, and rehash its exact source bytes before reuse.
    document, _raw = BASE.load_registry(
        expected_semantic_sha256=BASE_SEMANTIC_SHA256)
    return _copy_exact(document)


def _load_base(validated_document=None):
    if validated_document is not None:
        digest = hashlib.sha256(
            CI.canonical_bytes(validated_document)).hexdigest()
        if digest != BASE_SEMANTIC_SHA256:
            raise ValueError("validated identity base changed")
        return validated_document
    validated = _validated_default_base()
    document = _read_bound_base()
    if document != validated:
        raise ValueError("identity base changed after validation")
    return document


def base_registry_binding(validated_document=None):
    document = _load_base(validated_document)
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": BASE_SEMANTIC_SHA256,
    }


def _profile_sort_key(entry):
    return ROOT.profile_key(
        entry["object_kind"], entry["identity_profile"],
        entry["equivalence_ruleset"], entry["canonicalizer"])


def _effective_entries_without_validation(document, *, base_document=None):
    base = _load_base(base_document)
    rows = [
        _copy_exact(row)
        for row in BASE._effective_entries_without_validation(base) +
        document["additional_entries"]
    ]
    rows.sort(key=_profile_sort_key)
    return rows


def expected_document(*, base_document=None):
    return {
        "schema": SCHEMA,
        "registry_version": REGISTRY_VERSION,
        "activation": "release-candidate",
        "authority": AUTHORITY,
        "product_authority": False,
        "profile_set": PROFILE_SET,
        "base_registry": base_registry_binding(base_document),
        "additional_entries": list(_ADDITIONAL_ENTRIES),
        "open_requirements": list(_OPEN_REQUIREMENTS),
    }


def validate_registry(
        document, *, require_released=False, base_document=None):
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if require_released:
        raise ValueError("runtime-support identities have no released authority")
    base = _load_base(base_document)
    if document != expected_document(base_document=base):
        raise ValueError(
            "runtime-support identity overlay differs from fixed semantics")
    if document["additional_entries"] != sorted(
            document["additional_entries"], key=_profile_sort_key):
        raise ValueError("runtime-support identity entries are not ordered")
    ROOT.validate_registry({
        "schema": ROOT.SCHEMA,
        "registry_version": (
            "autotqft-identity-domains@atlas-artifact-effective-8-"
            "successor-runtime-support"),
        "activation": "proposal-only",
        "file_encoding": ROOT.FILE_ENCODING,
        "profile_set": ROOT.PROFILE_SET,
        "entries": _effective_entries_without_validation(
            document, base_document=base),
    })
    CI.canonical_bytes(document)
    return document


def effective_entries(document):
    base = _load_base()
    validate_registry(document, base_document=base)
    return _effective_entries_without_validation(
        document, base_document=base)


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False, base_document=None):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("runtime-support identity registry is not UTF-8") from exc
    validate_registry(
        document, require_released=require_released,
        base_document=base_document)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError("runtime-support identity registry differs from binding")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return hashlib.sha256(CI.canonical_bytes(document)).hexdigest()


def resolve_profiles(
        registry, profiles, *, expected_registry_semantic_sha256=None):
    rows = effective_entries(registry)
    digest = hashlib.sha256(CI.canonical_bytes(registry)).hexdigest()
    if (
            expected_registry_semantic_sha256 is not None and
            digest != expected_registry_semantic_sha256):
        raise ValueError("in-memory runtime-support registry changed")
    by_key = {_profile_sort_key(row): row for row in rows}
    resolved = {}
    for profile in profiles:
        key = ROOT.profile_key(
            profile["object_kind"], profile["identity_profile"],
            profile["equivalence_ruleset"],
            profile.get("canonicalizer", CI.CANONICALIZER))
        if key not in by_key:
            raise ValueError("runtime-support profile does not resolve once")
        resolved[profile["identity_profile"]] = _copy_exact(by_key[key])
    if len(resolved) != len(profiles):
        raise ValueError("runtime-support profile request repeats")
    return resolved
