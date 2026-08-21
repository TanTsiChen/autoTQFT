"""Consume bounded-rank2 pilot identities against one frozen own-canon scope.

The persisted pilot is fully reopened before the reference scope is touched.
The frozen scope is then reopened once, and each unique exact R-SP2 identity is
looked up once in the already-built occurrence-preserving index.  Every
matching reference occurrence is retained.  A positive equality is an exact
known match in this frozen scope; an empty lookup remains pending because the
scope has no complete-own-canon-universe authority.

This successor never builds the reference index and never executes C4, C5, or
Julia SP2.  Its persisted validator replays the existing Python exact pilot
and reference-index validators.  The three external databases are not read.
"""

import hashlib
import os

import jsonschema

import canonical_identity as CI
import causal_discovery_bounded_rank2_pilot as PILOT
import solver_verifier_contract as CONTRACT
import solver_verifier_own_canon_reference_scope as SCOPE
import solver_verifier_own_canon_scalar_reference_index as INDEX


RESULT_SCHEMA = (
    "causal-discovery-bounded-rank2-own-canon-consumer@v1-candidate")
RESULT_FILE = (
    "causal_discovery_bounded_rank2_own_canon_consumer_result.json")
AUTHORITY = (
    "bounded_rank2_exact_identity_occurrence_positive_own_canon_reference_"
    "disposition_no_universe_no_external_no_novelty_no_admission")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "causal_discovery_bounded_rank2_own_canon_consumer_v1_candidate.schema.json")
_IMPLEMENTATION_FILES = (
    "prototype/causal_discovery_bounded_rank2_own_canon_consumer.py",
    "prototype/schemas/causal_discovery_bounded_rank2_own_canon_consumer_v1_candidate.schema.json",
)
_FALSE_AUTHORITIES = (
    "own_canon_universe_completeness_authority",
    "reference_scope_empty_lookup_authority",
    "solution_family_exhaustion_authority",
    "candidate_search_completeness_authority",
    "global_equivalence_quotient_authority",
    "three_database_comparison_authority",
    "novelty_authority", "admission_authority", "release_authority",
    "current_view_authority", "writer_authority", "product_authority",
    "census_authority", "genesis_authority",
)

_PRODUCTION_LOAD_PILOT = PILOT._load_exact
_PRODUCTION_VALIDATE_PILOT = PILOT.validate_result
_PRODUCTION_REOPEN_SCOPE = SCOPE.reopen_reference_scope
_PRODUCTION_GUARD_OUTPUT_DIRECTORY = PILOT._PRODUCTION_GUARD_OUTPUT_DIRECTORY
_IMMEDIATE_VALIDATION_TOKEN = object()


class BoundedRank2OwnCanonConsumerRejected(ValueError):
    """An input join, exact disposition, or authority is malformed."""


class BoundedRank2OwnCanonConsumerUnavailable(RuntimeError):
    """A persisted input, schema, or exact validator is unavailable."""


class BoundedRank2OwnCanonConsumerDisagreement(RuntimeError):
    """Completed exact pilot and own-canon components disagree."""


def _canonical_bytes(value):
    return CI.canonical_bytes(value)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _result_id(body):
    return "bounded-rank2-own-canon-consumer-sha256:" + _sha256(
        b"autoTQFT\0bounded-rank2-own-canon-consumer@v1\0" +
        _canonical_bytes(body))


def _schema_validator():
    try:
        with open(SCHEMA_PATH, "rb") as handle:
            raw = handle.read()
        schema = CI.loads_exact_json(raw.decode("utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeDecodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise BoundedRank2OwnCanonConsumerUnavailable(
            "bounded-rank2 own-canon consumer schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _require_repository(repo):
    roots = {
        os.path.realpath(REPO), os.path.realpath(PILOT.REPO),
        os.path.realpath(SCOPE.REPO), os.path.realpath(INDEX._REPO),
    }
    if (
            not isinstance(repo, str) or not repo or
            os.path.realpath(repo) not in roots or len(roots) != 1):
        raise BoundedRank2OwnCanonConsumerRejected(
            "own-canon consumer repository differs from its imported exact tree")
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
            raise BoundedRank2OwnCanonConsumerUnavailable(
                "own-canon consumer implementation bytes are unavailable")
        try:
            with open(path, "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            raise BoundedRank2OwnCanonConsumerUnavailable(
                "own-canon consumer implementation bytes are unavailable") \
                from exc
        rows.append({
            "relative_path": relative,
            "byte_count": len(raw),
            "sha256": _sha256(raw),
        })
    return {
        "profile": "bounded-rank2-own-canon-consumer@candidate-v1",
        "files": rows,
        "complete_transitive_component_closure_claimed": False,
    }


def _artifact_reference(artifact_id, artifact_schema, raw):
    try:
        return CONTRACT.artifact_reference(
            artifact_id, artifact_schema, raw)
    except CONTRACT.ExecutionContractRejected as exc:
        raise BoundedRank2OwnCanonConsumerRejected(
            "consumer input artifact reference is malformed") from exc


def _reference_matches(reference, raw, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except CONTRACT.ExecutionContractRejected as exc:
        raise BoundedRank2OwnCanonConsumerRejected(
            label + " reference is malformed") from exc
    if (
            reference["byte_count"] != len(raw) or
            reference["sha256"] != _sha256(raw)):
        raise BoundedRank2OwnCanonConsumerRejected(
            label + " reference is stale")


def _translate_pilot_error(action):
    try:
        return action()
    except PILOT.BoundedRank2PilotUnavailable as exc:
        raise BoundedRank2OwnCanonConsumerUnavailable(str(exc)) from exc
    except PILOT.BoundedRank2PilotDisagreement as exc:
        raise BoundedRank2OwnCanonConsumerDisagreement(str(exc)) from exc
    except PILOT.BoundedRank2PilotRejected as exc:
        raise BoundedRank2OwnCanonConsumerRejected(str(exc)) from exc


def _translate_scope_error(action):
    try:
        return action()
    except SCOPE.OwnCanonReferenceScopeUnavailable as exc:
        raise BoundedRank2OwnCanonConsumerUnavailable(str(exc)) from exc
    except SCOPE.OwnCanonReferenceScopeDisagreement as exc:
        raise BoundedRank2OwnCanonConsumerDisagreement(str(exc)) from exc
    except SCOPE.OwnCanonReferenceScopeRejected as exc:
        raise BoundedRank2OwnCanonConsumerRejected(str(exc)) from exc


def _match_projection(row, ordinal):
    required = (
        "child_ordinal", "child_action_id", "pair_occurrence_id",
        "parent_action_id", "source_f_entry", "source_r_entry",
        "semantic_subject")
    if not isinstance(row, dict) or any(field not in row for field in required):
        raise BoundedRank2OwnCanonConsumerRejected(
            "reference lookup returned a malformed occurrence")
    return {
        "reference_occurrence_ordinal": ordinal,
        **{field: _copy_exact(row[field]) for field in required},
    }


def _identity_dispositions(pilot_document, scope):
    cache = {}
    rows = []
    lookup_calls = 0
    for ordinal, occurrence in enumerate(
            pilot_document["body"]["identity_occurrences"], start=1):
        identity_result = occurrence["survivor_identity_result"]
        try:
            subject = identity_result["body"]["semantic_subject"]
        except (KeyError, TypeError) as exc:
            raise BoundedRank2OwnCanonConsumerRejected(
                "pilot identity lacks its exact R-SP2 subject") from exc
        key = _canonical_bytes(subject)
        if key not in cache:
            try:
                cache[key] = scope.lookup_exact_identity(subject, level="R")
            except INDEX.OwnCanonReferenceIndexUnavailable as exc:
                raise BoundedRank2OwnCanonConsumerUnavailable(str(exc)) \
                    from exc
            except INDEX.OwnCanonReferenceIndexDisagreement as exc:
                raise BoundedRank2OwnCanonConsumerDisagreement(str(exc)) \
                    from exc
            except INDEX.OwnCanonReferenceIndexRejected as exc:
                raise BoundedRank2OwnCanonConsumerRejected(str(exc)) from exc
            lookup_calls += 1
        matches = cache[key]
        projections = [
            _match_projection(match, match_ordinal)
            for match_ordinal, match in enumerate(matches, start=1)]
        status = (
            "EXACT_KNOWN_MATCH" if projections else
            "PENDING_REFERENCE_SCOPE_UNRESOLVED")
        rows.append({
            "candidate_occurrence_ordinal": ordinal,
            "survivor_locator": _copy_exact(
                occurrence["survivor_locator"]),
            "semantic_subject": _copy_exact(subject),
            "status": status,
            "lookup_performed": True,
            "match_occurrence_count": len(projections),
            "reference_occurrences": projections,
            "all_exact_reference_occurrences_retained": True,
            "positive_exact_known_match_authority": bool(projections),
            "empty_lookup_interpreted_as_new_identity": False,
            "novelty_authority": False,
        })
    return rows, len(cache), lookup_calls


def _outcome(rows):
    known = sum(row["status"] == "EXACT_KNOWN_MATCH" for row in rows)
    if not rows:
        return "NO_IDENTITY_OCCURRENCES"
    if known == len(rows):
        return "ALL_IDENTITY_OCCURRENCES_EXACT_KNOWN_MATCH"
    if known:
        return "EXACT_KNOWN_MATCHES_WITH_PENDING_OCCURRENCES"
    return "ALL_IDENTITY_OCCURRENCES_PENDING_REFERENCE_SCOPE_UNRESOLVED"


def _result_document(pilot_document, pilot_raw, scope, repo):
    rows, unique_count, lookup_calls = _identity_dispositions(
        pilot_document, scope)
    known_count = sum(
        row["status"] == "EXACT_KNOWN_MATCH" for row in rows)
    pending_count = len(rows) - known_count
    matched_occurrence_count = sum(
        row["match_occurrence_count"] for row in rows)
    scope_document = scope.document
    body = {
        "authority": AUTHORITY,
        "implementation": _implementation_binding(repo),
        "pilot_result": _artifact_reference(
            pilot_document["result_id"], PILOT.RESULT_SCHEMA, pilot_raw),
        "reference_scope": _artifact_reference(
            scope_document["scope_id"], SCOPE.SCOPE_SCHEMA,
            scope.raw_bytes),
        "reference_scope_plan_id": scope_document["body"]["plan_id"],
        "reference_scope_index_id": scope_document["body"]["index_id"],
        "outcome": _outcome(rows),
        "identity_occurrence_dispositions": rows,
        "candidate_identity_occurrence_count": len(rows),
        "unique_candidate_identity_count": unique_count,
        "exact_lookup_call_count": lookup_calls,
        "lookup_cache_reused_candidate_occurrence_count": (
            len(rows) - unique_count),
        "exact_known_match_candidate_occurrence_count": known_count,
        "pending_candidate_occurrence_count": pending_count,
        "matched_reference_occurrence_count": matched_occurrence_count,
        "reference_scope_reopen_count": 1,
        "reference_index_build_count": 0,
        "c4_execution_count": 0,
        "c5_execution_count": 0,
        "julia_sp2_execution_count": 0,
        "all_pilot_identity_occurrences_dispositioned": True,
        "all_exact_reference_occurrences_retained": True,
        "first_positive_short_circuit_used": False,
        "occurrence_preserving_reference_index_reused": True,
        "persisted_validator_reopens_full_pilot": True,
        "persisted_validator_reopens_reference_scope": True,
        "persisted_validator_replays_python_exact_identity_validation": True,
        "persisted_validator_rebuilds_reference_index": False,
        "persisted_validator_reruns_c4": False,
        "persisted_validator_reruns_c5": False,
        "persisted_validator_reruns_julia_sp2": False,
        "positive_exact_known_match_claims_are_authoritative": True,
        "empty_lookup_interpreted_as_new_identity": False,
        "external_databases": [
            {"database_id": database_id, "status": "NOT_EVALUATED"}
            for database_id in PILOT.EXTERNAL_DATABASE_IDS
        ],
        "persistent_artifact_emitted": True,
        **{field: False for field in _FALSE_AUTHORITIES},
    }
    return {
        "schema": RESULT_SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "result_id": _result_id(body),
        "body": body,
    }


def _expected_summary(rows):
    unique_count = len({_canonical_bytes(row["semantic_subject"])
                        for row in rows})
    known_count = sum(
        row["status"] == "EXACT_KNOWN_MATCH" for row in rows)
    return {
        "candidate_identity_occurrence_count": len(rows),
        "unique_candidate_identity_count": unique_count,
        "exact_lookup_call_count": unique_count,
        "lookup_cache_reused_candidate_occurrence_count": (
            len(rows) - unique_count),
        "exact_known_match_candidate_occurrence_count": known_count,
        "pending_candidate_occurrence_count": len(rows) - known_count,
        "matched_reference_occurrence_count": sum(
            row["match_occurrence_count"] for row in rows),
    }


def _validate_with_inputs(document, pilot_document, pilot_raw, scope, repo):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise BoundedRank2OwnCanonConsumerRejected(
            "bounded-rank2 own-canon schema rejected the document") from exc
    body = document["body"]
    scope_document = scope.document
    _reference_matches(body["pilot_result"], pilot_raw, "pilot result")
    _reference_matches(
        body["reference_scope"], scope.raw_bytes, "reference scope")
    expected_rows, _unique_count, _lookup_calls = _identity_dispositions(
        pilot_document, scope)
    expected_summary = _expected_summary(expected_rows)
    if (
            document["result_id"] != _result_id(body) or
            body["authority"] != AUTHORITY or
            body["implementation"] != _implementation_binding(repo) or
            body["pilot_result"]["artifact_id"] !=
                pilot_document["result_id"] or
            body["pilot_result"]["artifact_schema"] != PILOT.RESULT_SCHEMA or
            body["reference_scope"]["artifact_id"] !=
                scope_document["scope_id"] or
            body["reference_scope"]["artifact_schema"] !=
                SCOPE.SCOPE_SCHEMA or
            body["reference_scope_plan_id"] !=
                scope_document["body"]["plan_id"] or
            body["reference_scope_index_id"] !=
                scope_document["body"]["index_id"] or
            body["identity_occurrence_dispositions"] != expected_rows or
            body["outcome"] != _outcome(expected_rows) or
            any(body[field] != value
                for field, value in expected_summary.items()) or
            body["reference_scope_reopen_count"] != 1 or
            any(body[field] != 0 for field in (
                "reference_index_build_count", "c4_execution_count",
                "c5_execution_count", "julia_sp2_execution_count")) or
            any(body[field] is not True for field in (
                "all_pilot_identity_occurrences_dispositioned",
                "all_exact_reference_occurrences_retained",
                "occurrence_preserving_reference_index_reused",
                "persisted_validator_reopens_full_pilot",
                "persisted_validator_reopens_reference_scope",
                "persisted_validator_replays_python_exact_identity_validation",
                "positive_exact_known_match_claims_are_authoritative",
                "persistent_artifact_emitted")) or
            any(body[field] is not False for field in (
                "first_positive_short_circuit_used",
                "persisted_validator_rebuilds_reference_index",
                "persisted_validator_reruns_c4",
                "persisted_validator_reruns_c5",
                "persisted_validator_reruns_julia_sp2",
                "empty_lookup_interpreted_as_new_identity")) or
            any(body[field] is not False for field in _FALSE_AUTHORITIES) or
            body["external_databases"] != [
                {"database_id": database_id, "status": "NOT_EVALUATED"}
                for database_id in PILOT.EXTERNAL_DATABASE_IDS]):
        raise BoundedRank2OwnCanonConsumerRejected(
            "bounded-rank2 own-canon result crossed its authority boundary")
    return document


def _load_pilot(pilot_result_root, repo):
    path = os.path.join(
        os.path.realpath(pilot_result_root), PILOT.RESULT_FILE)
    document, raw = _translate_pilot_error(
        lambda: _PRODUCTION_LOAD_PILOT(path, "bounded-rank2 pilot result"))
    _translate_pilot_error(lambda: _PRODUCTION_VALIDATE_PILOT(
        document, result_root=pilot_result_root, repo=repo))
    return document, raw


def _guard_output(output_dir, repo):
    try:
        resolved = _PRODUCTION_GUARD_OUTPUT_DIRECTORY(output_dir, repo)
    except PILOT.BRAIDED.CausalDiscoveryBraidedPositiveRejected as exc:
        raise BoundedRank2OwnCanonConsumerRejected(str(exc)) from exc
    path = os.path.join(resolved, RESULT_FILE)
    if os.path.lexists(path):
        raise BoundedRank2OwnCanonConsumerRejected(
            "own-canon consumer output already exists")
    return resolved, path


def _write_new(path, document):
    try:
        with open(path, "xb") as handle:
            handle.write(_canonical_bytes(document))
    except OSError as exc:
        raise BoundedRank2OwnCanonConsumerUnavailable(
            "own-canon consumer result could not be written") from exc


def _load_exact_result(path):
    if os.path.islink(path) or not os.path.isfile(path):
        raise BoundedRank2OwnCanonConsumerRejected(
            "own-canon consumer result is not a regular file")
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (OSError, TypeError, UnicodeDecodeError, ValueError) as exc:
        raise BoundedRank2OwnCanonConsumerRejected(
            "own-canon consumer result could not be reopened") from exc
    if _canonical_bytes(document) != raw:
        raise BoundedRank2OwnCanonConsumerRejected(
            "own-canon consumer result is not canonical exact JSON")
    return document, raw


def _validate_immediate_result(
        document, expected, pilot_raw, scope, repo, *, _token=None):
    """Validate persisted equality without repeating exact reference lookup."""
    if _token is not _IMMEDIATE_VALIDATION_TOKEN:
        raise BoundedRank2OwnCanonConsumerRejected(
            "immediate consumer validation lacks its live-run capability")
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise BoundedRank2OwnCanonConsumerRejected(
            "bounded-rank2 own-canon schema rejected the document") from exc
    if document != expected:
        raise BoundedRank2OwnCanonConsumerRejected(
            "own-canon consumer result changed from its live exact lookup")
    body = document["body"]
    _reference_matches(body["pilot_result"], pilot_raw, "pilot result")
    _reference_matches(
        body["reference_scope"], scope.raw_bytes, "reference scope")
    if body["implementation"] != _implementation_binding(repo):
        raise BoundedRank2OwnCanonConsumerRejected(
            "own-canon consumer implementation binding changed")
    return document


def run(*, pilot_result_root, reference_scope_path, output_dir, repo=REPO):
    """Disposition all pilot identities through one reopened frozen scope."""
    _require_repository(repo)
    pilot_document, pilot_raw = _load_pilot(pilot_result_root, repo)
    scope = _translate_scope_error(lambda: _PRODUCTION_REOPEN_SCOPE(
        reference_scope_path, repo=repo))
    document = _result_document(pilot_document, pilot_raw, scope, repo)
    _resolved, path = _guard_output(output_dir, repo)
    _write_new(path, document)
    reopened, raw = _load_exact_result(path)
    if reopened != document or raw != _canonical_bytes(document):
        raise BoundedRank2OwnCanonConsumerRejected(
            "own-canon consumer result changed at persistence")
    return _validate_immediate_result(
        reopened, document, pilot_raw, scope, repo,
        _token=_IMMEDIATE_VALIDATION_TOKEN)


def validate_result(
        document, *, pilot_result_root, reference_scope_path, repo=REPO):
    """Persisted replay: full pilot and scope validation, no index rebuild."""
    _require_repository(repo)
    pilot_document, pilot_raw = _load_pilot(pilot_result_root, repo)
    scope = _translate_scope_error(lambda: _PRODUCTION_REOPEN_SCOPE(
        reference_scope_path, repo=repo))
    return _validate_with_inputs(
        document, pilot_document, pilot_raw, scope, repo)
