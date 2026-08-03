"""ADR 0038 context-bound F/R support identity overlay.

The v10 runtime/admission identity registry remains immutable.  This overlay
adds only a context-bound subject-resolution component result, a v2 typed
subject-support record, and a v2 generic successor assurance bundle.  It
grants no scientific verdict, admission, state, writer, migration, or product
authority.
"""

import hashlib
import json
import os
from functools import lru_cache

import jsonschema

import canonical_identity as CI
import identity_domain_registry as ROOT
import identity_domain_registry_artifact_v10 as BASE


SCHEMA = "identity-domain-artifact-successor-registry@v10"
REGISTRY_VERSION = (
    "autotqft-identity-domains@atlas-artifact-candidate-10-"
    "context-bound-fr-support")
AUTHORITY = "identity_resolution_only_no_verdict_no_writer"
PROFILE_SET = (
    "autotqft-stage-i-atlas-artifact-layer-identities@v11-candidate")
BASE_SEMANTIC_SHA256 = BASE.PROPOSAL_REGISTRY_SEMANTIC_SHA256
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "a41059fa49327bfdcdb9450a1f3276a7ff0df056f713e4ded24cf20ebd1ae2f3")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "identity_domain_registry_artifact_v11_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "identity_domain_registry_artifact_v11_candidate.schema.json")

_OPEN_REQUIREMENTS = tuple(sorted(set(BASE._OPEN_REQUIREMENTS) | {
    "content_bound_context_consuming_fr_subject_components",
    "successor_subject_support_v2_and_assurance_v2",
}))

_ADDITIONAL_ENTRIES = (
    {
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": "sha256",
        "domain": (
            "autotqft.atlas.support.context-bound-subject-result@"
            "candidate-v1"),
        "equivalence_ruleset": (
            "exact-admitted-context-proposition-parent-component-result-"
            "body-equality@v1"),
        "identity_profile": (
            "scientific-context-bound-subject-resolution-result-body@v1"),
        "namespace": "XR",
        "object_kind": (
            "scientific_context_bound_subject_resolution_result"),
        "value_language": "autotqft-exact-json-values@v1",
    },
    {
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": "sha256",
        "domain": (
            "autotqft.atlas.support.subject-resolution@candidate-v2"),
        "equivalence_ruleset": (
            "exact-subject-parent-artifact-proposition-direct-result-"
            "dependency-body-equality@v2"),
        "identity_profile": "scientific-subject-resolution-record-body@v2",
        "namespace": "SR",
        "object_kind": "scientific_subject_resolution_record",
        "value_language": "autotqft-exact-json-values@v1",
    },
    {
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": "sha256",
        "domain": "autotqft.atlas.assurance.successor@candidate-v2",
        "equivalence_ruleset": (
            "exact-target-direct-validation-dependency-support-accounting-"
            "body-equality@v2"),
        "identity_profile": "scientific-successor-assurance-bundle-body@v2",
        "namespace": "AB",
        "object_kind": "scientific_successor_assurance_bundle",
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
        raise ValueError("admission identity base is not UTF-8") from exc
    if hashlib.sha256(CI.canonical_bytes(document)).hexdigest() != (
            BASE_SEMANTIC_SHA256):
        raise ValueError(
            "admission identity base differs from immutable binding")
    if (
            document.get("schema") != BASE.SCHEMA or
            document.get("registry_version") != BASE.REGISTRY_VERSION):
        raise ValueError("admission identity base binding changed")
    return document


@lru_cache(maxsize=1)
def _validated_default_base():
    document, _raw = BASE.load_registry(
        expected_semantic_sha256=BASE_SEMANTIC_SHA256)
    return _copy_exact(document)


def _load_base(validated_document=None):
    if validated_document is not None:
        digest = hashlib.sha256(
            CI.canonical_bytes(validated_document)).hexdigest()
        if digest != BASE_SEMANTIC_SHA256:
            raise ValueError("validated admission identity base changed")
        return validated_document
    validated = _validated_default_base()
    document = _read_bound_base()
    if document != validated:
        raise ValueError("admission identity base changed after validation")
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
        document["additional_entries"]]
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
        raise ValueError("context-bound support identities have no authority")
    base = _load_base(base_document)
    if document != expected_document(base_document=base):
        raise ValueError(
            "context-bound support identity overlay differs from fixed "
            "semantics")
    if document["additional_entries"] != sorted(
            document["additional_entries"], key=_profile_sort_key):
        raise ValueError("context-bound support identity entries are not ordered")
    ROOT.validate_registry({
        "schema": ROOT.SCHEMA,
        "registry_version": (
            "autotqft-identity-domains@atlas-artifact-effective-10-"
            "context-bound-fr-support"),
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
        raise ValueError(
            "context-bound support identity registry is not UTF-8") from exc
    validate_registry(
        document, require_released=require_released,
        base_document=base_document)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError(
            "context-bound support identity registry differs from binding")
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
        raise ValueError("in-memory context-bound identity registry changed")
    by_key = {_profile_sort_key(row): row for row in rows}
    resolved = {}
    for profile in profiles:
        key = ROOT.profile_key(
            profile["object_kind"], profile["identity_profile"],
            profile["equivalence_ruleset"],
            profile.get("canonicalizer", CI.CANONICALIZER))
        if key not in by_key:
            raise ValueError(
                "context-bound identity profile does not resolve once")
        resolved[profile["identity_profile"]] = _copy_exact(by_key[key])
    if len(resolved) != len(profiles):
        raise ValueError("context-bound identity profile request repeats")
    return resolved
