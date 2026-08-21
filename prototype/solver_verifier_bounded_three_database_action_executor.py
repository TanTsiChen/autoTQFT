#!/usr/bin/env python3
"""Factorized three-database rank/N actions for sealed bounded batches.

This successor currently accepts only the production-registered bounded
rank-three candidate batch.  It reuses the reviewed rank-two reference,
classification, complete-fibre, and receipt primitives without changing the
rank-two executor bytes.  Candidate and reference occurrences remain fully
accounted through factorized groups; no expanded Cartesian product is stored.

Rank mismatch and an empty complete unit-fixing labelled-N fibre are only
necessary exclusions.  A nonempty fibre and every nonterminal reference role
remain unresolved.  No exact positive, category equivalence, three-database
unmatched, novelty, admission, release, writer, or product authority is
granted.  No candidate C4/C5/Julia-SP2 computation occurs here.
"""

from __future__ import annotations

from collections import defaultdict
import hashlib
import os
import tempfile
from typing import Any, Callable

import jsonschema

import canonical_identity as CI
import solver_verifier_bounded_candidate_batch as BATCH
import solver_verifier_complete_based_ring_isomorphism as FIBRE
import solver_verifier_rank2_three_database_action_executor as LEGACY


SCHEMA = "bounded-three-database-action-dossier@v1-candidate"
DOSSIER_FILE = "bounded_three_database_action_dossier.json"
AUTHORITY = LEGACY.AUTHORITY
EXPECTED_CANDIDATE_OCCURRENCE_COUNT = 31
EXPECTED_REFERENCE_OCCURRENCE_COUNT = 3848
EXPECTED_CANDIDATE_GROUP_MULTIPLICITIES = (16, 6, 6, 3)
EXPECTED_UNIQUE_FIBRE_PAIR_COUNT = 16
EXPECTED_CARTESIAN_OCCURRENCE_PAIR_COUNT = 119288

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "bounded_three_database_action_dossier_v1_candidate.schema.json")
_IMPLEMENTATION_FILES = (
    "prototype/solver_verifier_bounded_three_database_action_executor.py",
    "prototype/schemas/"
    "bounded_three_database_action_dossier_v1_candidate.schema.json",
    "prototype/solver_verifier_bounded_candidate_batch.py",
    "prototype/causal_discovery_bounded_rank3_runner.py",
    "prototype/solver_verifier_rank2_three_database_action_executor.py",
    "prototype/solver_verifier_three_database_reference_scope.py",
    "prototype/solver_verifier_complete_based_ring_isomorphism.py",
    "prototype/"
    "solver_verifier_complete_based_ring_isomorphism_independent.py",
    "prototype/source_universe.py",
)
_FIBRE_IMPLEMENTATION_FILES = (
    "prototype/solver_verifier_complete_based_ring_isomorphism.py",
    "prototype/"
    "solver_verifier_complete_based_ring_isomorphism_independent.py",
)
_GUARDED_REPOSITORY_ROOTS = LEGACY._GUARDED_REPOSITORY_ROOTS
_FALSE_AUTHORITIES = LEGACY._FALSE_AUTHORITIES
_ACTION_KEYS = LEGACY._ACTION_KEYS
_UNRESOLVED_STATUS = LEGACY._UNRESOLVED_STATUS
_SOURCE_IDS = LEGACY._SOURCE_IDS
_FIBRE_REJECTIONS = LEGACY._FIBRE_REJECTIONS
_NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN = object()

_PRODUCTION_BATCH_REOPEN = BATCH.reopen_candidate_batch
_PRODUCTION_BATCH_REQUIRE = BATCH.require_candidate_batch
_PRODUCTION_REFERENCE_PREPARE = LEGACY._prepare_reference
_PRODUCTION_RANK_RECEIPT = LEGACY._rank_receipt
_PRODUCTION_UNRESOLVED_GROUP = LEGACY._unresolved_group
_PRODUCTION_EXECUTE_PAIRS = LEGACY._execute_pairs
_PRODUCTION_PAIR_RECEIPT = LEGACY._pair_receipt
_PRODUCTION_COVERAGE = LEGACY._coverage
_PRODUCTION_FIBRE_VALIDATE = FIBRE.validate_result
_PRODUCTION_FIBRE_REPLAY = FIBRE.replay_result
_PRODUCTION_LEGACY_GUARD = LEGACY._require_production_callpoints
_PRODUCTION_BATCH_GUARD = BATCH._require_production_callpoints
_PRODUCTION_EXTERNAL_CALLPOINTS = (
    _PRODUCTION_BATCH_REOPEN,
    _PRODUCTION_BATCH_REQUIRE,
    _PRODUCTION_REFERENCE_PREPARE,
    _PRODUCTION_RANK_RECEIPT,
    _PRODUCTION_UNRESOLVED_GROUP,
    _PRODUCTION_EXECUTE_PAIRS,
    _PRODUCTION_PAIR_RECEIPT,
    _PRODUCTION_COVERAGE,
    _PRODUCTION_FIBRE_VALIDATE,
    _PRODUCTION_FIBRE_REPLAY,
    _PRODUCTION_LEGACY_GUARD,
    _PRODUCTION_BATCH_GUARD,
)


class BoundedThreeDatabaseActionRejected(ValueError):
    """An input, exact join, receipt, or authority is malformed."""


class BoundedThreeDatabaseActionUnavailable(RuntimeError):
    """A required artifact, validator, or output location is unavailable."""


class BoundedThreeDatabaseActionDisagreement(RuntimeError):
    """Completed exact components or content-addressed bytes disagree."""


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise BoundedThreeDatabaseActionRejected(
            "bounded action value is not exact JSON") from exc


def _canonical_bytes(value: Any) -> bytes:
    return CI.canonical_bytes(value)


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _domain_id(prefix: str, domain: bytes, value: Any) -> str:
    return prefix + _sha256(
        b"autoTQFT\0" + domain + b"\0" + _canonical_bytes(value))


def _dossier_id(body: dict[str, Any]) -> str:
    return _domain_id(
        "bounded-three-database-action-dossier-sha256:",
        b"bounded-three-database-action-dossier@v1-candidate", body)


def _group_id(kind: str, body: Any) -> str:
    return _domain_id(
        kind + "-sha256:", (kind + "@v1").encode("ascii"), body)


def _require_repository(repo: str) -> str:
    try:
        caller = os.path.realpath(os.fspath(repo))
        roots = (
            os.path.realpath(REPO), os.path.realpath(BATCH.REPO),
            os.path.realpath(LEGACY.REPO),
            os.path.dirname(os.path.dirname(os.path.realpath(BATCH.__file__))),
            os.path.dirname(os.path.dirname(os.path.realpath(LEGACY.__file__))),
        )
    except (AttributeError, TypeError, ValueError) as exc:
        raise BoundedThreeDatabaseActionRejected(
            "bounded action repository is malformed") from exc
    if caller != roots[0] or any(root != roots[0] for root in roots):
        raise BoundedThreeDatabaseActionRejected(
            "bounded action modules do not share the caller repository")
    return caller


def _file_bindings(repo: str, relatives) -> list[dict[str, Any]]:
    rows = []
    for relative in relatives:
        direct = os.path.abspath(os.path.join(repo, *relative.split("/")))
        resolved = os.path.realpath(direct)
        if (
                direct != resolved or
                os.path.commonpath([repo, resolved]) != repo or
                os.path.islink(direct) or not os.path.isfile(direct)):
            raise BoundedThreeDatabaseActionUnavailable(
                "bounded action implementation bytes are unavailable")
        try:
            with open(direct, "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            raise BoundedThreeDatabaseActionUnavailable(
                "bounded action implementation bytes are unavailable") from exc
        rows.append({
            "relative_path": relative,
            "byte_count": len(raw),
            "sha256": _sha256(raw),
        })
    return rows


def _implementation_binding(repo: str) -> dict[str, Any]:
    root = _require_repository(repo)
    return {
        "profile": "bounded-three-database-action-executor@candidate-v1",
        "files": _file_bindings(root, _IMPLEMENTATION_FILES),
        "complete_transitive_component_closure_claimed": False,
    }


def _fibre_implementation_binding(repo: str) -> dict[str, Any]:
    root = _require_repository(repo)
    return {
        "profile": FIBRE.PROFILE,
        "files": _file_bindings(root, _FIBRE_IMPLEMENTATION_FILES),
        "complete_transitive_component_closure_claimed": False,
    }


def _schema_validator() -> jsonschema.Draft202012Validator:
    try:
        with open(SCHEMA_PATH, "rb") as handle:
            schema = CI.loads_exact_json(handle.read().decode("utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, UnicodeError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise BoundedThreeDatabaseActionUnavailable(
            "bounded action schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _load_exact(path: str, label: str) -> tuple[Any, bytes]:
    if type(path) is not str or not path:
        raise BoundedThreeDatabaseActionRejected(label + " path is absent")
    direct = os.path.abspath(path)
    if os.path.islink(direct) or (
            os.path.lexists(direct) and not os.path.isfile(direct)):
        raise BoundedThreeDatabaseActionRejected(
            label + " is not a real regular file")
    if not os.path.exists(direct):
        raise BoundedThreeDatabaseActionUnavailable(label + " is unavailable")
    try:
        with open(direct, "rb") as handle:
            raw = handle.read()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except OSError as exc:
        raise BoundedThreeDatabaseActionUnavailable(
            label + " is unavailable") from exc
    except (UnicodeError, TypeError, ValueError) as exc:
        raise BoundedThreeDatabaseActionRejected(
            label + " is not strict exact JSON") from exc
    if _canonical_bytes(document) != raw:
        raise BoundedThreeDatabaseActionRejected(
            label + " is not canonical exact JSON")
    return document, raw


def _cache_exact(cache, key, raw, value, label):
    previous = cache.get(key)
    if previous is None:
        cache[key] = (bytes(raw), value)
        return value
    if previous[0] != raw:
        raise BoundedThreeDatabaseActionDisagreement(
            label + " content-address collision has unequal exact bytes")
    return previous[1]


def _translate_legacy(exc: Exception):
    if isinstance(exc, LEGACY.Rank2ThreeDatabaseActionUnavailable):
        return BoundedThreeDatabaseActionUnavailable(str(exc))
    if isinstance(exc, LEGACY.Rank2ThreeDatabaseActionDisagreement):
        return BoundedThreeDatabaseActionDisagreement(str(exc))
    return BoundedThreeDatabaseActionRejected(str(exc))


def _translate_batch(exc: Exception):
    if isinstance(exc, BATCH.BoundedCandidateBatchUnavailable):
        return BoundedThreeDatabaseActionUnavailable(str(exc))
    if isinstance(exc, BATCH.BoundedCandidateBatchDisagreement):
        return BoundedThreeDatabaseActionDisagreement(str(exc))
    return BoundedThreeDatabaseActionRejected(str(exc))


def _public_candidate_groups(candidate: dict[str, Any]):
    return [{
        "candidate_group_id": row["candidate_group_id"],
        "candidate_subject_sha256": row["subject_sha256"],
        "exact_rank": row["exact_rank"],
        "logical_n_ids": sorted(set(row["logical_n_ids"])),
        "candidate_occurrence_ordinals": row[
            "candidate_occurrence_ordinals"],
    } for row in candidate["groups"]]


def _pair_key(candidate_group, reference_group, fibre_implementation):
    body = {
        "profile": FIBRE.PROFILE,
        "candidate_subject_sha256": candidate_group["subject_sha256"],
        "reference_subject_sha256": reference_group[
            "reference_subject_sha256"],
        "fibre_implementation": fibre_implementation,
    }
    return _group_id("complete-labelled-n-fibre-pair", body), body


def _plan(candidate: dict[str, Any], reference: dict[str, Any], repo: str):
    fibre_implementation = _fibre_implementation_binding(repo)
    rank_receipts = []
    unresolved = []
    pair_specs = []
    pair_cache: dict[str, tuple[bytes, Any]] = {}
    for candidate_group in candidate["groups"]:
        actions = reference["actions_by_rank"][candidate_group["exact_rank"]]
        mismatch_by_rank = defaultdict(list)
        for ordinal in actions[
                "exact_rank_mismatch_terminal_eligible_occurrence_ordinals"]:
            row = reference["rows"][ordinal]
            if row["exact_rank"] is None:
                raise BoundedThreeDatabaseActionRejected(
                    "rank mismatch action lacks an exact reference rank")
            mismatch_by_rank[row["exact_rank"]].append(ordinal)
        for rank, ordinals in sorted(mismatch_by_rank.items()):
            try:
                rank_receipts.append(_PRODUCTION_RANK_RECEIPT(
                    candidate, reference, candidate_group, rank, ordinals))
            except LEGACY.Rank2ThreeDatabaseActionRejected as exc:
                raise BoundedThreeDatabaseActionRejected(str(exc)) from exc

        fibre_by_subject = defaultdict(list)
        for ordinal in actions[
                "complete_unit_fixing_n_fibre_required_occurrence_ordinals"]:
            row = reference["rows"][ordinal]
            if row["reference_subject"] is None:
                raise BoundedThreeDatabaseActionRejected(
                    "complete-N action lacks its exact reference subject")
            fibre_by_subject[row["reference_subject_sha256"]].append(ordinal)
        for subject_sha, ordinals in sorted(
                fibre_by_subject.items(), key=lambda item: item[1][0]):
            reference_row = reference["rows"][ordinals[0]]
            reference_group = {
                "reference_subject_sha256": subject_sha,
                "reference_subject": reference_row["reference_subject"],
                "reference_subject_raw": reference_row[
                    "reference_subject_raw"],
                "reference_occurrence_ordinals": list(ordinals),
            }
            pair_key, pair_key_body = _pair_key(
                candidate_group, reference_group, fibre_implementation)
            pair_raw = _canonical_bytes([
                candidate_group["subject"],
                reference_group["reference_subject"], pair_key_body])
            spec = {
                "pair_key": pair_key,
                "pair_key_body": pair_key_body,
                "candidate_group": candidate_group,
                "reference_group": reference_group,
            }
            existing = _cache_exact(
                pair_cache, pair_key, pair_raw, spec,
                "complete labelled-N pair")
            if existing is not spec:
                existing["reference_group"][
                    "reference_occurrence_ordinals"].extend(ordinals)
            else:
                pair_specs.append(spec)

        for action_key, status in _UNRESOLVED_STATUS.items():
            ordinals = list(actions[action_key])
            if ordinals:
                try:
                    unresolved.append(_PRODUCTION_UNRESOLVED_GROUP(
                        candidate, reference, candidate_group, status, ordinals))
                except LEGACY.Rank2ThreeDatabaseActionRejected as exc:
                    raise BoundedThreeDatabaseActionRejected(str(exc)) from exc
    if len(pair_specs) != EXPECTED_UNIQUE_FIBRE_PAIR_COUNT:
        raise BoundedThreeDatabaseActionDisagreement(
            "rank-three action plan differs from sixteen unique N pairs")
    return {
        "fibre_implementation": fibre_implementation,
        "rank_receipts": rank_receipts,
        "pair_specs": pair_specs,
        "unresolved_groups": unresolved,
    }


def _execute_pairs(plan: dict[str, Any], enumerate_fibre: Callable = None):
    try:
        return _PRODUCTION_EXECUTE_PAIRS(
            plan, enumerate_fibre=enumerate_fibre)
    except LEGACY.Rank2ThreeDatabaseActionDisagreement as exc:
        raise BoundedThreeDatabaseActionDisagreement(str(exc)) from exc


def _coverage(candidate, reference, rank_receipts, pair_receipts, unresolved):
    try:
        coverage = _PRODUCTION_COVERAGE(
            candidate, reference, rank_receipts, pair_receipts, unresolved)
    except LEGACY.Rank2ThreeDatabaseActionRejected as exc:
        raise BoundedThreeDatabaseActionRejected(str(exc)) from exc
    if (
            coverage["candidate_occurrence_count"] !=
                EXPECTED_CANDIDATE_OCCURRENCE_COUNT or
            coverage["reference_occurrence_count"] !=
                EXPECTED_REFERENCE_OCCURRENCE_COUNT or
            coverage["cartesian_occurrence_pair_count"] !=
                EXPECTED_CARTESIAN_OCCURRENCE_PAIR_COUNT):
        raise BoundedThreeDatabaseActionDisagreement(
            "rank-three action coverage differs from the frozen denominator")
    return coverage


def _document(candidate, reference, plan, pair_results, repo):
    try:
        pair_receipts = [
            _PRODUCTION_PAIR_RECEIPT(
                candidate, reference, spec, pair_results[spec["pair_key"]])
            for spec in plan["pair_specs"]]
    except LEGACY.Rank2ThreeDatabaseActionRejected as exc:
        raise BoundedThreeDatabaseActionRejected(str(exc)) from exc
    rank_receipts = plan["rank_receipts"]
    unresolved = plan["unresolved_groups"]
    body = {
        "authority": AUTHORITY,
        "implementation": _implementation_binding(repo),
        "candidate_profile": candidate["candidate_profile"],
        "candidate_result": candidate["reference"],
        "candidate_occurrence_index": _copy_exact(
            candidate["occurrence_index"]),
        "reference_scope": reference["reference"],
        "candidate_groups": _public_candidate_groups(candidate),
        "reference_invariant_artifact_bindings": reference["artifact_rows"],
        "rank_mismatch_receipts": rank_receipts,
        "complete_n_fibre_receipts": pair_receipts,
        "typed_unresolved_action_groups": unresolved,
        "coverage": _coverage(
            candidate, reference, rank_receipts, pair_receipts, unresolved),
        "execution_topology": {
            "candidate_result_full_reopen_count":
                candidate["validation_call_count"],
            "reference_scope_reopen_count": reference["scope_reopen_count"],
            "reference_invariant_artifact_reopen_count": reference[
                "artifact_reopen_count"],
            "candidate_exact_n_group_count": len(candidate["groups"]),
            "reference_complete_n_subject_group_count": len({
                spec["reference_group"]["reference_subject_sha256"]
                for spec in plan["pair_specs"]}),
            "complete_n_unique_pair_execution_count": len(pair_receipts),
            "complete_n_pair_execution_per_occurrence": False,
            "candidate_c4_execution_count": 0,
            "candidate_c5_execution_count": 0,
            "candidate_julia_sp2_execution_count": 0,
            "reference_scope_or_index_rebuild_count": 0,
            "all_pair_results_completed_before_dossier_construction": True,
            "telemetry_verdict_authority": False,
        },
        "claim_boundaries": {
            "exact_positive_allowed": False,
            "rank_mismatch_is_necessary_exclusion": True,
            "empty_complete_unit_fixing_n_fibre_is_necessary_exclusion": True,
            "nonempty_complete_unit_fixing_n_fibre_is_exact_positive": False,
            "nonempty_complete_unit_fixing_n_fibre_status": "UNRESOLVED",
            "persisted_validator_replays_each_unique_fibre_once": True,
            "different_source_coordinate_n_key_is_exclusion": False,
            "kac_reference_role_is_blocking": True,
            "all_database_unmatched_verdicts_forbidden": True,
        },
        "scoped_exact_necessary_exclusion_authority": True,
        "standalone_without_bound_inputs_authority": False,
        "persistent_artifact_emitted": True,
        **{field: False for field in _FALSE_AUTHORITIES},
    }
    return {
        "schema": SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "dossier_id": _dossier_id(body),
        "body": body,
    }


def _validate_prepared_dossier(
        document, candidate, reference, *, repo, replay,
        validate_fibre: Callable = None, replay_fibre: Callable = None):
    exact = _copy_exact(document)
    try:
        _schema_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise BoundedThreeDatabaseActionRejected(
            "bounded three-database action schema rejected the document") \
            from exc
    plan = _plan(candidate, reference, repo)
    stored_by_key = {}
    for row in exact["body"]["complete_n_fibre_receipts"]:
        key = row["body"]["pair_key"]
        if key in stored_by_key:
            raise BoundedThreeDatabaseActionRejected(
                "dossier repeats a complete-N pair receipt")
        stored_by_key[key] = row["body"]["complete_fibre_result"]
    expected_keys = [row["pair_key"] for row in plan["pair_specs"]]
    if set(stored_by_key) != set(expected_keys):
        raise BoundedThreeDatabaseActionRejected(
            "dossier complete-N pair set differs from exact routing")
    validated_results = {}
    for spec in plan["pair_specs"]:
        stored = stored_by_key[spec["pair_key"]]
        try:
            if replay:
                operation = (
                    _PRODUCTION_FIBRE_REPLAY if replay_fibre is None else
                    replay_fibre)
                validated = operation(
                    stored, spec["candidate_group"]["subject"],
                    spec["reference_group"]["reference_subject"])
            else:
                operation = (
                    _PRODUCTION_FIBRE_VALIDATE if validate_fibre is None else
                    validate_fibre)
                validated = operation(stored)
        except _FIBRE_REJECTIONS as exc:
            raise BoundedThreeDatabaseActionDisagreement(
                "stored complete-N fibre differs from exact validation") \
                from exc
        validated_results[spec["pair_key"]] = validated
    expected = _document(candidate, reference, plan, validated_results, repo)
    if exact != expected:
        raise BoundedThreeDatabaseActionRejected(
            "bounded dossier differs from its exact candidate actions")
    return exact


def _within(base: str, path: str) -> bool:
    try:
        return os.path.commonpath([base, path]) == base
    except ValueError:
        return False


def _guard_output(path: str, repo: str) -> str:
    if type(path) is not str or not path:
        raise BoundedThreeDatabaseActionRejected(
            "bounded dossier output path is absent")
    direct = os.path.abspath(path)
    parent = os.path.realpath(os.path.dirname(direct))
    resolved = os.path.join(parent, os.path.basename(direct))
    for relative in _GUARDED_REPOSITORY_ROOTS:
        guarded = os.path.realpath(os.path.join(repo, relative))
        if _within(guarded, resolved):
            raise BoundedThreeDatabaseActionRejected(
                "bounded dossier output cannot enter scientific state")
    if (
            not os.path.isdir(parent) or os.path.lexists(direct) or
            os.path.lexists(resolved)):
        raise BoundedThreeDatabaseActionRejected(
            "bounded dossier output must be a new file in a real directory")
    return resolved


def _publish_atomic(path: str, document: dict[str, Any]) -> None:
    parent = os.path.dirname(path)
    raw = _canonical_bytes(document)
    descriptor = None
    temporary = None
    try:
        descriptor, temporary = tempfile.mkstemp(
            prefix=".autotqft-bounded-three-db-action-", dir=parent)
        with os.fdopen(descriptor, "wb") as handle:
            descriptor = None
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        reopened, reopened_raw = _load_exact(
            temporary, "temporary bounded action dossier")
        if reopened != document or reopened_raw != raw:
            raise BoundedThreeDatabaseActionRejected(
                "temporary bounded dossier changed before publication")
        try:
            os.link(temporary, path)
        except FileExistsError as exc:
            raise BoundedThreeDatabaseActionRejected(
                "bounded dossier output appeared during publication") from exc
        except OSError as exc:
            raise BoundedThreeDatabaseActionUnavailable(
                "bounded dossier could not be atomically published") from exc
    except (BoundedThreeDatabaseActionRejected,
            BoundedThreeDatabaseActionUnavailable):
        raise
    except OSError as exc:
        raise BoundedThreeDatabaseActionUnavailable(
            "temporary bounded dossier could not be written") from exc
    finally:
        if descriptor is not None:
            os.close(descriptor)
        if temporary is not None:
            try:
                os.unlink(temporary)
            except OSError:
                pass


def _prepare_inputs(
        *, candidate_profile, candidate_result_path, candidate_result_root,
        reference_scope_path, artifact_roots, repo):
    try:
        capability = _PRODUCTION_BATCH_REOPEN(
            candidate_profile, result_path=candidate_result_path,
            result_root=candidate_result_root, repo=repo)
        candidate = _PRODUCTION_BATCH_REQUIRE(capability)
    except (BATCH.BoundedCandidateBatchRejected,
            BATCH.BoundedCandidateBatchUnavailable,
            BATCH.BoundedCandidateBatchDisagreement) as exc:
        raise _translate_batch(exc) from exc
    try:
        reference = _PRODUCTION_REFERENCE_PREPARE(
            reference_scope_path, artifact_roots,
            [row["exact_rank"] for row in candidate["groups"]], repo)
    except (LEGACY.Rank2ThreeDatabaseActionRejected,
            LEGACY.Rank2ThreeDatabaseActionUnavailable,
            LEGACY.Rank2ThreeDatabaseActionDisagreement) as exc:
        raise _translate_legacy(exc) from exc
    return capability, candidate, reference


_PRODUCTION_REQUIRE_REPOSITORY = _require_repository
_PRODUCTION_LOAD_EXACT = _load_exact
_PRODUCTION_PLAN = _plan
_PRODUCTION_EXECUTE = _execute_pairs
_PRODUCTION_DOCUMENT = _document
_PRODUCTION_VALIDATE_PREPARED = _validate_prepared_dossier
_PRODUCTION_GUARD_OUTPUT = _guard_output
_PRODUCTION_PUBLISH = _publish_atomic
_PRODUCTION_PREPARE_INPUTS = _prepare_inputs
_PRODUCTION_INTERNAL_CALLPOINTS = (
    _PRODUCTION_REQUIRE_REPOSITORY,
    _PRODUCTION_LOAD_EXACT,
    _PRODUCTION_PLAN,
    _PRODUCTION_EXECUTE,
    _PRODUCTION_DOCUMENT,
    _PRODUCTION_VALIDATE_PREPARED,
    _PRODUCTION_GUARD_OUTPUT,
    _PRODUCTION_PUBLISH,
    _PRODUCTION_PREPARE_INPUTS,
)


def _require_production_callpoints(
        _external_expected=_PRODUCTION_EXTERNAL_CALLPOINTS,
        _internal_expected=_PRODUCTION_INTERNAL_CALLPOINTS):
    external_current = (
        BATCH.reopen_candidate_batch,
        BATCH.require_candidate_batch,
        LEGACY._prepare_reference,
        LEGACY._rank_receipt,
        LEGACY._unresolved_group,
        LEGACY._execute_pairs,
        LEGACY._pair_receipt,
        LEGACY._coverage,
        FIBRE.validate_result,
        FIBRE.replay_result,
        LEGACY._require_production_callpoints,
        BATCH._require_production_callpoints,
    )
    external_aliases = (
        _PRODUCTION_BATCH_REOPEN,
        _PRODUCTION_BATCH_REQUIRE,
        _PRODUCTION_REFERENCE_PREPARE,
        _PRODUCTION_RANK_RECEIPT,
        _PRODUCTION_UNRESOLVED_GROUP,
        _PRODUCTION_EXECUTE_PAIRS,
        _PRODUCTION_PAIR_RECEIPT,
        _PRODUCTION_COVERAGE,
        _PRODUCTION_FIBRE_VALIDATE,
        _PRODUCTION_FIBRE_REPLAY,
        _PRODUCTION_LEGACY_GUARD,
        _PRODUCTION_BATCH_GUARD,
    )
    internal_current = (
        _require_repository, _load_exact, _plan, _execute_pairs, _document,
        _validate_prepared_dossier, _guard_output, _publish_atomic,
        _prepare_inputs)
    internal_aliases = (
        _PRODUCTION_REQUIRE_REPOSITORY, _PRODUCTION_LOAD_EXACT,
        _PRODUCTION_PLAN, _PRODUCTION_EXECUTE, _PRODUCTION_DOCUMENT,
        _PRODUCTION_VALIDATE_PREPARED, _PRODUCTION_GUARD_OUTPUT,
        _PRODUCTION_PUBLISH, _PRODUCTION_PREPARE_INPUTS)
    if (
            len(external_current) != len(_external_expected) or
            len(external_aliases) != len(_external_expected) or
            len(internal_current) != len(_internal_expected) or
            len(internal_aliases) != len(_internal_expected) or
            any(actual is not expected for actual, expected in zip(
                external_current, _external_expected)) or
            any(alias is not expected for alias, expected in zip(
                external_aliases, _external_expected)) or
            any(actual is not expected for actual, expected in zip(
                internal_current, _internal_expected)) or
            any(alias is not expected for alias, expected in zip(
                internal_aliases, _internal_expected))):
        raise BoundedThreeDatabaseActionRejected(
            "bounded action production callpoint binding changed")
    try:
        _PRODUCTION_BATCH_GUARD()
    except (BATCH.BoundedCandidateBatchRejected,
            BATCH.BoundedCandidateBatchUnavailable,
            BATCH.BoundedCandidateBatchDisagreement) as exc:
        raise _translate_batch(exc) from exc
    try:
        _PRODUCTION_LEGACY_GUARD()
    except (LEGACY.Rank2ThreeDatabaseActionRejected,
            LEGACY.Rank2ThreeDatabaseActionUnavailable,
            LEGACY.Rank2ThreeDatabaseActionDisagreement) as exc:
        raise _translate_legacy(exc) from exc


def validate_dossier(
        document, *, candidate_profile, candidate_result_path,
        candidate_result_root, reference_scope_path, artifact_roots,
        repo=REPO):
    """Reopen both inputs once and replay each unique N pair once."""
    _require_production_callpoints()
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    _capability, candidate, reference = _PRODUCTION_PREPARE_INPUTS(
        candidate_profile=candidate_profile,
        candidate_result_path=candidate_result_path,
        candidate_result_root=candidate_result_root,
        reference_scope_path=reference_scope_path,
        artifact_roots=artifact_roots, repo=root)
    return _PRODUCTION_VALIDATE_PREPARED(
        document, candidate, reference, repo=root, replay=True)


def run(
        *, candidate_profile, candidate_result_path, candidate_result_root,
        reference_scope_path, artifact_roots, output_path, repo=REPO):
    """Execute sixteen unique rank-three N pairs and publish atomically."""
    _require_production_callpoints()
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    output = _PRODUCTION_GUARD_OUTPUT(output_path, root)
    _capability, candidate, reference = _PRODUCTION_PREPARE_INPUTS(
        candidate_profile=candidate_profile,
        candidate_result_path=candidate_result_path,
        candidate_result_root=candidate_result_root,
        reference_scope_path=reference_scope_path,
        artifact_roots=artifact_roots, repo=root)
    plan = _PRODUCTION_PLAN(candidate, reference, root)
    pair_results = _PRODUCTION_EXECUTE(plan)
    document = _PRODUCTION_DOCUMENT(
        candidate, reference, plan, pair_results, root)
    _PRODUCTION_VALIDATE_PREPARED(
        document, candidate, reference, repo=root, replay=False)
    _PRODUCTION_PUBLISH(output, document)
    reopened, raw = _PRODUCTION_LOAD_EXACT(
        output, "published bounded action dossier")
    if reopened != document or raw != _canonical_bytes(document):
        raise BoundedThreeDatabaseActionRejected(
            "published bounded dossier changed after publication")
    return reopened


def _nonproduction_execute_prepared(
        capability, reference, *, repo=REPO, enumerate_fibre=None,
        validate_fibre=None, replay_fibre=None, _token=None):
    if _token is not _NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN:
        raise BoundedThreeDatabaseActionRejected(
            "injected bounded action lacks its private test capability")
    root = _require_repository(repo)
    try:
        candidate = BATCH.require_candidate_batch(capability)
    except BATCH.BoundedCandidateBatchRejected as exc:
        raise BoundedThreeDatabaseActionRejected(str(exc)) from exc
    plan = _plan(candidate, reference, root)
    results = _execute_pairs(plan, enumerate_fibre=enumerate_fibre)
    document = _document(candidate, reference, plan, results, root)
    _validate_prepared_dossier(
        document, candidate, reference, repo=root, replay=False,
        validate_fibre=validate_fibre)
    _validate_prepared_dossier(
        document, candidate, reference, repo=root, replay=True,
        replay_fibre=replay_fibre)
    return document
