"""Persist and reopen one exact own-canon reference-index snapshot.

The scalar reference index is built once by its existing production builder.
This module freezes that already-built occurrence-preserving index and its
complete current-v2 plan into canonical JSON.  Reopening validates the frozen
bytes against the current exact source and implementation before recreating a
process-local lookup capability.  Reopen never builds the index and never
runs C4, C5, or Julia SP2; the existing deep index validator does replay the
Python exact identity checks for exact-supported rows.

The artifact is durable evidence, but not a standalone reference universe:
reopen deliberately requires the exact current repository sources.  Positive
equalities returned by the lookup are exact known matches.  An empty lookup
has no novelty or completeness authority.
"""

import hashlib
import os

import jsonschema

import canonical_identity as CI
import solver_verifier_own_canon_scalar_reference_index as INDEX


SCOPE_SCHEMA = "own-canon-reference-scope@v1-candidate"
SCOPE_FILE = "own_canon_reference_scope.json"
AUTHORITY = (
    "frozen_current_v2_own_canon_exact_positive_match_reference_scope_"
    "no_universe_no_novelty_no_external_no_admission")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "own_canon_reference_scope_v1_candidate.schema.json")
_IMPLEMENTATION_FILES = (
    "prototype/solver_verifier_own_canon_reference_scope.py",
    "prototype/schemas/own_canon_reference_scope_v1_candidate.schema.json",
)
_GUARDED_REPOSITORY_ROOTS = (
    "kb", "rings", "symmetry", "prototype/fixtures", "tasks")
_FALSE_AUTHORITIES = (
    "standalone_durable_reference_scope_authority",
    "own_canon_universe_completeness_authority",
    "global_equivalence_quotient_authority",
    "three_database_comparison_authority",
    "novelty_authority", "admission_authority", "release_authority",
    "current_view_authority", "writer_authority", "product_authority",
    "census_authority", "genesis_authority",
)

_PRODUCTION_PLAN_CURRENT = INDEX.plan_current_reference_index
_PRODUCTION_VALIDATE_LIVE_PLAN = INDEX._validate_live_plan
_PRODUCTION_VALIDATE_INDEX = INDEX._validate_index_document
_PRODUCTION_INDEX_TYPE = INDEX.OwnCanonReferenceIndex
_PRODUCTION_PLAN_TYPE = INDEX.OwnCanonReferenceIndexPlan
_PRODUCTION_INDEX_FACTORY = INDEX._INDEX_FACTORY
_SCOPE_FACTORY = object()
_NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN = object()


class OwnCanonReferenceScopeRejected(ValueError):
    """The frozen scope, source join, or authority is malformed."""


class OwnCanonReferenceScopeUnavailable(RuntimeError):
    """The schema, exact sources, or persisted bytes are unavailable."""


class OwnCanonReferenceScopeDisagreement(RuntimeError):
    """Completed exact reference components disagree."""


def _canonical_bytes(value):
    return CI.canonical_bytes(value)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _scope_id(body):
    return "own-canon-reference-scope-sha256:" + _sha256(
        b"autoTQFT\0own-canon-reference-scope@v1\0" +
        _canonical_bytes(body))


def _schema_validator():
    try:
        with open(SCHEMA_PATH, "rb") as handle:
            raw = handle.read()
        schema = CI.loads_exact_json(raw.decode("utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeDecodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise OwnCanonReferenceScopeUnavailable(
            "own-canon reference-scope schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _require_repository(repo):
    if (
            not isinstance(repo, str) or not repo or
            os.path.realpath(repo) != os.path.realpath(REPO) or
            os.path.realpath(repo) != os.path.realpath(INDEX._REPO)):
        raise OwnCanonReferenceScopeRejected(
            "reference scope repository differs from its imported exact tree")
    return os.path.realpath(repo)


def _implementation_binding(repo):
    root = _require_repository(repo)
    rows = []
    for relative in _IMPLEMENTATION_FILES:
        path = os.path.abspath(os.path.join(root, *relative.split("/")))
        if (
                os.path.commonpath([root, path]) != root or
                os.path.islink(path) or os.path.realpath(path) != path or
                not os.path.isfile(path)):
            raise OwnCanonReferenceScopeUnavailable(
                "reference-scope implementation bytes are unavailable")
        try:
            with open(path, "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            raise OwnCanonReferenceScopeUnavailable(
                "reference-scope implementation bytes are unavailable") \
                from exc
        rows.append({
            "relative_path": relative,
            "byte_count": len(raw),
            "sha256": _sha256(raw),
        })
    return {
        "profile": "own-canon-reference-scope@candidate-v1",
        "files": rows,
        "complete_transitive_component_closure_claimed": False,
    }


def _body(plan_document, index_document, repo):
    index_body = index_document["body"]
    return {
        "authority": AUTHORITY,
        "implementation": _implementation_binding(repo),
        "reference_index_plan": _copy_exact(plan_document),
        "reference_index": _copy_exact(index_document),
        "plan_id": plan_document["plan_id"],
        "index_id": index_document["index_id"],
        "complete_occurrence_membership_sha256": index_body[
            "complete_occurrence_membership_sha256"],
        "object_tree_membership_sha256": index_body[
            "object_tree_membership_sha256"],
        "source_record_counts": _copy_exact(
            index_body["source_record_counts"]),
        "parent_disposition_counts": _copy_exact(
            index_body["parent_disposition_counts"]),
        "child_disposition_counts": _copy_exact(
            index_body["child_disposition_counts"]),
        "fusion_identity_bucket_count": len(
            index_body["fusion_identity_buckets"]),
        "braided_identity_bucket_count": len(
            index_body["braided_identity_buckets"]),
        "source_scope_temporality": (
            "frozen_as_of_the_embedded_immutable_current_v2_plan_snapshot"),
        "already_built_reference_index_consumed": True,
        "identity_buckets_retain_all_occurrences": True,
        "per_lookup_reference_index_build": False,
        "reopen_reruns_c4": False,
        "reopen_reruns_c5": False,
        "reopen_reruns_julia_sp2": False,
        "reopen_replays_python_exact_identity_validation": True,
        "positive_exact_known_match_authority": True,
        "empty_lookup_interpreted_as_new_identity": False,
        "persistent_artifact_emitted": True,
        **{field: False for field in _FALSE_AUTHORITIES},
    }


def _document(plan_document, index_document, repo):
    body = _body(plan_document, index_document, repo)
    return {
        "schema": SCOPE_SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "scope_id": _scope_id(body),
        "body": body,
    }


def _validate_outer(document, repo):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise OwnCanonReferenceScopeRejected(
            "own-canon reference-scope schema rejected the document") from exc
    body = document["body"]
    if (
            document["scope_id"] != _scope_id(body) or
            body["authority"] != AUTHORITY or
            body["implementation"] != _implementation_binding(repo) or
            body["reference_index_plan"].get("schema") !=
                INDEX.PLAN_SCHEMA or
            body["reference_index"].get("schema") != INDEX.INDEX_SCHEMA or
            body["plan_id"] != body["reference_index_plan"].get("plan_id") or
            body["index_id"] != body["reference_index"].get("index_id") or
            body["reference_index"].get("body", {}).get("plan_id") !=
                body["plan_id"] or
            body["already_built_reference_index_consumed"] is not True or
            body["identity_buckets_retain_all_occurrences"] is not True or
            body["per_lookup_reference_index_build"] is not False or
            any(body[field] is not False for field in (
                "reopen_reruns_c4", "reopen_reruns_c5",
                "reopen_reruns_julia_sp2")) or
            body["reopen_replays_python_exact_identity_validation"] is not
                True or
            body["positive_exact_known_match_authority"] is not True or
            body["empty_lookup_interpreted_as_new_identity"] is not False or
            body["persistent_artifact_emitted"] is not True or
            any(body[field] is not False for field in _FALSE_AUTHORITIES)):
        raise OwnCanonReferenceScopeRejected(
            "own-canon reference scope crossed its authority boundary")
    index_body = body["reference_index"]["body"]
    expected = {
        "complete_occurrence_membership_sha256": index_body.get(
            "complete_occurrence_membership_sha256"),
        "object_tree_membership_sha256": index_body.get(
            "object_tree_membership_sha256"),
        "source_record_counts": index_body.get("source_record_counts"),
        "parent_disposition_counts": index_body.get(
            "parent_disposition_counts"),
        "child_disposition_counts": index_body.get(
            "child_disposition_counts"),
        "fusion_identity_bucket_count": len(index_body.get(
            "fusion_identity_buckets", [])),
        "braided_identity_bucket_count": len(index_body.get(
            "braided_identity_buckets", [])),
    }
    if any(body[field] != value for field, value in expected.items()):
        raise OwnCanonReferenceScopeRejected(
            "reference-scope summary changed its frozen index binding")
    return body


def _translate_index_error(action):
    try:
        return action()
    except INDEX.OwnCanonReferenceIndexUnavailable as exc:
        raise OwnCanonReferenceScopeUnavailable(str(exc)) from exc
    except INDEX.OwnCanonReferenceIndexDisagreement as exc:
        raise OwnCanonReferenceScopeDisagreement(str(exc)) from exc
    except INDEX.OwnCanonReferenceIndexRejected as exc:
        raise OwnCanonReferenceScopeRejected(str(exc)) from exc


class FrozenOwnCanonReferenceScope:
    """Immutable reopened lookup capability for one frozen index artifact."""

    __slots__ = ("_raw", "_index")

    def __init__(self, document, index, *, _factory_token=None):
        if (
                _factory_token is not _SCOPE_FACTORY or
                type(index) is not _PRODUCTION_INDEX_TYPE):
            raise OwnCanonReferenceScopeRejected(
                "reference scope lacks its exact reopen factory")
        object.__setattr__(self, "_raw", _canonical_bytes(document))
        object.__setattr__(self, "_index", index)

    def __setattr__(self, _name, _value):
        raise AttributeError("reference scopes are immutable")

    def __reduce__(self):
        raise TypeError("reopened reference scopes are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("reopened reference scopes are process-local")

    @property
    def document(self):
        return CI.loads_exact_json(self._raw.decode("utf-8"))

    @property
    def raw_bytes(self):
        return bytes(self._raw)

    def lookup_exact_identity(self, identity, *, level="R"):
        return self._index.lookup_exact_identity(identity, level=level)


def _reopen_with_live_plan(document, plan, sources, repo):
    body = _validate_outer(document, repo)
    if (
            type(plan) is not _PRODUCTION_PLAN_TYPE or
            plan.document != body["reference_index_plan"]):
        raise OwnCanonReferenceScopeRejected(
            "frozen reference plan differs from current exact source bytes")
    _translate_index_error(lambda: _PRODUCTION_VALIDATE_INDEX(
        body["reference_index"], plan,
        _already_validated_sources=sources))
    index = _PRODUCTION_INDEX_TYPE(
        body["reference_index"], _factory_token=_PRODUCTION_INDEX_FACTORY)
    return FrozenOwnCanonReferenceScope(
        document, index, _factory_token=_SCOPE_FACTORY)


def _reopen_with_prevalidated_capabilities(document, plan, index, repo):
    body = _validate_outer(document, repo)
    if (
            type(plan) is not _PRODUCTION_PLAN_TYPE or
            type(index) is not _PRODUCTION_INDEX_TYPE or
            plan.document != body["reference_index_plan"] or
            index.document != body["reference_index"]):
        raise OwnCanonReferenceScopeRejected(
            "persisted scope differs from its prevalidated capabilities")
    reopened_index = _PRODUCTION_INDEX_TYPE(
        body["reference_index"], _factory_token=_PRODUCTION_INDEX_FACTORY)
    return FrozenOwnCanonReferenceScope(
        document, reopened_index, _factory_token=_SCOPE_FACTORY)


def _load_exact(path):
    if os.path.islink(path) or not os.path.isfile(path):
        raise OwnCanonReferenceScopeRejected(
            "reference-scope artifact is not a regular file")
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (OSError, TypeError, UnicodeDecodeError, ValueError) as exc:
        raise OwnCanonReferenceScopeRejected(
            "reference-scope artifact could not be reopened") from exc
    if _canonical_bytes(document) != raw:
        raise OwnCanonReferenceScopeRejected(
            "reference-scope artifact is not canonical exact JSON")
    return document, raw


def reopen_reference_scope(path, *, repo=REPO):
    """Reopen one frozen scope without building or executing its index."""
    _require_repository(repo)
    if os.path.islink(path):
        raise OwnCanonReferenceScopeRejected(
            "reference-scope artifact is not a regular file")
    document, raw = _load_exact(os.path.realpath(path))
    plan = _translate_index_error(_PRODUCTION_PLAN_CURRENT)
    sources = _translate_index_error(
        lambda: _PRODUCTION_VALIDATE_LIVE_PLAN(plan))
    scope = _reopen_with_live_plan(document, plan, sources, repo)
    if scope.raw_bytes != raw:
        raise OwnCanonReferenceScopeRejected(
            "reopened reference-scope bytes changed")
    return scope


def _within(base, path):
    try:
        return os.path.commonpath([base, path]) == base
    except ValueError:
        return False


def _guard_new_file(path, repo):
    if not isinstance(path, str) or not path:
        raise OwnCanonReferenceScopeRejected(
            "reference-scope output path is absent")
    direct = os.path.abspath(path)
    parent = os.path.dirname(direct)
    resolved_parent = os.path.realpath(parent)
    resolved = os.path.join(resolved_parent, os.path.basename(direct))
    repo_direct = os.path.abspath(repo)
    repo_resolved = _require_repository(repo)
    for relative in _GUARDED_REPOSITORY_ROOTS:
        guarded_direct = os.path.abspath(os.path.join(repo_direct, relative))
        guarded_resolved = os.path.realpath(os.path.join(
            repo_resolved, relative))
        if (
                _within(guarded_direct, direct) or
                _within(guarded_resolved, resolved)):
            raise OwnCanonReferenceScopeRejected(
                "reference-scope output cannot enter scientific state")
    if (
            not os.path.isdir(resolved_parent) or
            os.path.lexists(direct) or os.path.lexists(resolved)):
        raise OwnCanonReferenceScopeRejected(
            "reference-scope output must be a new file in a real directory")
    return resolved


def freeze_reference_scope(plan, index, *, output_path, repo=REPO):
    """Freeze one already-built exact index, then reopen its persisted bytes."""
    _require_repository(repo)
    if (
            type(plan) is not _PRODUCTION_PLAN_TYPE or
            type(index) is not _PRODUCTION_INDEX_TYPE):
        raise OwnCanonReferenceScopeRejected(
            "reference-scope freeze requires the production plan and index")
    path = _guard_new_file(output_path, repo)
    sources = _translate_index_error(
        lambda: _PRODUCTION_VALIDATE_LIVE_PLAN(plan))
    _translate_index_error(lambda: _PRODUCTION_VALIDATE_INDEX(
        index.document, plan, _already_validated_sources=sources))
    document = _document(plan.document, index.document, repo)
    _validate_outer(document, repo)
    try:
        with open(path, "xb") as handle:
            handle.write(_canonical_bytes(document))
    except OSError as exc:
        raise OwnCanonReferenceScopeUnavailable(
            "reference-scope artifact could not be written") from exc
    reopened, raw = _load_exact(path)
    if reopened != document or raw != _canonical_bytes(document):
        raise OwnCanonReferenceScopeRejected(
            "reference-scope artifact changed at persistence")
    return _reopen_with_prevalidated_capabilities(
        reopened, plan, index, repo)


def _nonproduction_injected_scope(index, document, *, _token=None):
    """Private focused-test seam; it cannot enter public freeze or reopen."""
    if _token is not _NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN:
        raise OwnCanonReferenceScopeRejected(
            "injected reference scope lacks its private test capability")
    return FrozenOwnCanonReferenceScope(
        document, index, _factory_token=_SCOPE_FACTORY)
