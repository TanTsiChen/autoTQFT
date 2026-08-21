#!/usr/bin/env python3
"""Sealed adapters from released bounded-runner results to action batches.

The only production registration in this increment is the frozen rank-three
runner.  Reopening validates the complete persisted runner result once, keeps
every identity occurrence in original order, and groups only byte-identical
complete logical-N presentations.  The returned capability is process-local
and cannot itself be serialized as scientific evidence.
"""

from __future__ import annotations

import os
from typing import Any

import canonical_identity as CI
import causal_discovery_bounded_rank3_runner as RANK3
import solver_verifier_contract as CONTRACT
import solver_verifier_rank2_three_database_action_executor as LEGACY


PROFILE = "bounded-rank3-result-action-batch@v1-candidate"
EXPECTED_OCCURRENCE_COUNT = 31
EXPECTED_GROUP_MULTIPLICITIES = (16, 6, 6, 3)
EXPECTED_EXACT_RANK = 3
EXPECTED_RESULT_ID = (
    "causal-discovery-bounded-rank3-result-sha256-"
    "9a35801f85f331859fe3f24d2c4ce38926b911fac3e4d9ef71685d3878c35d4f")
EXPECTED_RESULT_SHA256 = (
    "e126b08103a7c6730cff1e4309a8594849474cde664f378415efb8ba2bfee2fb")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
_FROZEN_REPOSITORY_ROOT = os.path.realpath(REPO)
_SEAL_TOKEN = object()
_NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN = object()

_PRODUCTION_VALIDATE_RESULT = RANK3.validate_result
_PRODUCTION_ARTIFACT_REFERENCE = CONTRACT.artifact_reference
_PRODUCTION_CANDIDATE_SUBJECT = LEGACY._candidate_subject
_PRODUCTION_CACHE_EXACT = LEGACY._cache_exact
_PRODUCTION_GROUP_ID = LEGACY._group_id
_PRODUCTION_EXTERNAL_CALLPOINTS = (
    _PRODUCTION_VALIDATE_RESULT,
    _PRODUCTION_ARTIFACT_REFERENCE,
    _PRODUCTION_CANDIDATE_SUBJECT,
    _PRODUCTION_CACHE_EXACT,
    _PRODUCTION_GROUP_ID,
)


class BoundedCandidateBatchRejected(ValueError):
    """A profile, result, occurrence, or exact join is malformed."""


class BoundedCandidateBatchUnavailable(RuntimeError):
    """A required result or production validator is unavailable."""


class BoundedCandidateBatchDisagreement(RuntimeError):
    """Validated components or content-addressed bytes disagree."""


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise BoundedCandidateBatchRejected(
            "candidate batch value is not exact JSON") from exc


def _canonical_bytes(value: Any) -> bytes:
    return CI.canonical_bytes(value)


def _sha256(raw: bytes) -> str:
    return LEGACY._sha256(raw)


def _require_repository(repo: str) -> str:
    try:
        caller = os.path.realpath(os.fspath(repo))
        roots = (
            os.path.realpath(REPO), os.path.realpath(RANK3.REPO),
            os.path.realpath(LEGACY.REPO),
            os.path.dirname(os.path.dirname(os.path.realpath(RANK3.__file__))),
            os.path.dirname(os.path.dirname(os.path.realpath(LEGACY.__file__))),
        )
    except (AttributeError, TypeError, ValueError) as exc:
        raise BoundedCandidateBatchRejected(
            "candidate batch repository is malformed") from exc
    if caller != _FROZEN_REPOSITORY_ROOT or any(
            root != _FROZEN_REPOSITORY_ROOT for root in roots):
        raise BoundedCandidateBatchRejected(
            "candidate batch modules do not share the caller repository")
    return caller


def _load_exact(path: str, label: str) -> tuple[Any, bytes]:
    if type(path) is not str or not path:
        raise BoundedCandidateBatchRejected(label + " path is absent")
    direct = os.path.abspath(path)
    if os.path.islink(direct) or (
            os.path.lexists(direct) and not os.path.isfile(direct)):
        raise BoundedCandidateBatchRejected(
            label + " is not a real regular file")
    if not os.path.exists(direct):
        raise BoundedCandidateBatchUnavailable(label + " is unavailable")
    try:
        with open(direct, "rb") as handle:
            raw = handle.read()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except OSError as exc:
        raise BoundedCandidateBatchUnavailable(
            label + " is unavailable") from exc
    except (UnicodeError, TypeError, ValueError) as exc:
        raise BoundedCandidateBatchRejected(
            label + " is not strict exact JSON") from exc
    if _canonical_bytes(document) != raw:
        raise BoundedCandidateBatchRejected(
            label + " is not canonical exact JSON")
    return document, raw


def _translate_error(exc: Exception):
    if isinstance(exc, RANK3.BoundedRank3RunnerUnavailable):
        return BoundedCandidateBatchUnavailable(str(exc))
    if isinstance(exc, RANK3.BoundedRank3RunnerDisagreement):
        return BoundedCandidateBatchDisagreement(str(exc))
    return BoundedCandidateBatchRejected(str(exc))


def _derive_prepared(document: dict[str, Any], raw: bytes) -> dict[str, Any]:
    if document.get("schema") != RANK3.RESULT_SCHEMA:
        raise BoundedCandidateBatchRejected(
            "registered rank-three adapter received another result schema")
    occurrences = document["body"]["identity_occurrences"]
    logical_cache: dict[str, tuple[bytes, Any]] = {}
    subject_cache: dict[str, tuple[bytes, Any]] = {}
    groups_by_subject: dict[str, dict[str, Any]] = {}
    occurrence_index = []
    try:
        for ordinal, row in enumerate(occurrences, 1):
            identity = row["survivor_identity_result"]
            logical_n = identity["body"]["logical_n"]
            logical_raw = _canonical_bytes(logical_n)
            try:
                _PRODUCTION_CACHE_EXACT(
                    logical_cache, logical_n["id"], logical_raw, logical_n,
                    "rank-three candidate logical-N identity")
                subject = _PRODUCTION_CANDIDATE_SUBJECT(logical_n)
            except LEGACY.Rank2ThreeDatabaseActionDisagreement as exc:
                raise BoundedCandidateBatchDisagreement(str(exc)) from exc
            except LEGACY.Rank2ThreeDatabaseActionRejected as exc:
                raise BoundedCandidateBatchRejected(str(exc)) from exc
            subject_raw = _canonical_bytes(subject)
            subject_sha = _sha256(subject_raw)
            try:
                _PRODUCTION_CACHE_EXACT(
                    subject_cache, subject_sha, subject_raw, subject,
                    "rank-three normalized-N subject")
            except LEGACY.Rank2ThreeDatabaseActionDisagreement as exc:
                raise BoundedCandidateBatchDisagreement(str(exc)) from exc
            group = groups_by_subject.setdefault(subject_sha, {
                "subject": subject,
                "subject_raw": subject_raw,
                "subject_sha256": subject_sha,
                "exact_rank": len(subject["labels"]),
                "logical_n_ids": [],
                "candidate_occurrence_ordinals": [],
            })
            group["logical_n_ids"].append(logical_n["id"])
            group["candidate_occurrence_ordinals"].append(ordinal)
            occurrence_index.append({
                "candidate_occurrence_ordinal": ordinal,
                "survivor_locator": _copy_exact(row["survivor_locator"]),
                "survivor_identity_result_id": identity["result_id"],
                "logical_n_id": logical_n["id"],
                "candidate_subject_sha256": subject_sha,
            })
    except BoundedCandidateBatchRejected:
        raise
    except (KeyError, TypeError, ValueError) as exc:
        raise BoundedCandidateBatchRejected(
            "rank-three candidate occurrence is malformed") from exc

    groups = []
    ordinal_to_group = {}
    for group in sorted(
            groups_by_subject.values(),
            key=lambda item: item["candidate_occurrence_ordinals"][0]):
        public = {
            "candidate_subject_sha256": group["subject_sha256"],
            "exact_rank": group["exact_rank"],
            "logical_n_ids": sorted(set(group["logical_n_ids"])),
            "candidate_occurrence_ordinals": group[
                "candidate_occurrence_ordinals"],
        }
        group["logical_n_ids"] = public["logical_n_ids"]
        group["candidate_group_id"] = _PRODUCTION_GROUP_ID(
            "candidate-labelled-n-group", {
                "candidate_profile": PROFILE,
                "candidate_result_id": document["result_id"], **public,
            })
        groups.append(group)
        for ordinal in group["candidate_occurrence_ordinals"]:
            ordinal_to_group[ordinal] = group["candidate_group_id"]
    for row in occurrence_index:
        row["candidate_group_id"] = ordinal_to_group[
            row["candidate_occurrence_ordinal"]]

    multiplicities = tuple(
        len(group["candidate_occurrence_ordinals"]) for group in groups)
    ordinals = [
        ordinal for group in groups
        for ordinal in group["candidate_occurrence_ordinals"]]
    if (
            len(occurrences) != EXPECTED_OCCURRENCE_COUNT or
            len(groups) != len(EXPECTED_GROUP_MULTIPLICITIES) or
            multiplicities != EXPECTED_GROUP_MULTIPLICITIES or
            {group["exact_rank"] for group in groups} !=
                {EXPECTED_EXACT_RANK} or
            sorted(ordinals) != list(range(1, EXPECTED_OCCURRENCE_COUNT + 1))):
        raise BoundedCandidateBatchDisagreement(
            "validated rank-three result differs from its frozen action batch")
    try:
        reference = _PRODUCTION_ARTIFACT_REFERENCE(
            document["result_id"], RANK3.RESULT_SCHEMA, raw)
    except (KeyError, TypeError, ValueError) as exc:
        raise BoundedCandidateBatchRejected(
            "rank-three result artifact reference is malformed") from exc
    return {
        "candidate_profile": PROFILE,
        "document": document,
        "raw": raw,
        "reference": reference,
        "result_id": document["result_id"],
        "occurrence_count": len(occurrences),
        "occurrence_index": occurrence_index,
        "groups": groups,
        "validation_call_count": 1,
    }


class BoundedCandidateBatch:
    """Process-local evidence that one registered candidate batch reopened."""

    __slots__ = ("_prepared", "_seal")

    def __init__(self, prepared, _token=None):
        if _token is not _SEAL_TOKEN:
            raise BoundedCandidateBatchRejected(
                "candidate batch capability cannot be minted directly")
        self._prepared = prepared
        self._seal = _SEAL_TOKEN

    def __reduce__(self):
        raise TypeError("candidate batch capability is process-local")

    @property
    def profile(self):
        return self._prepared["candidate_profile"]

    @property
    def result_id(self):
        return self._prepared["result_id"]

    @property
    def occurrence_count(self):
        return self._prepared["occurrence_count"]


def require_candidate_batch(capability: BoundedCandidateBatch) -> dict[str, Any]:
    if (
            type(capability) is not BoundedCandidateBatch or
            capability._seal is not _SEAL_TOKEN or
            capability._prepared.get("candidate_profile") != PROFILE):
        raise BoundedCandidateBatchRejected(
            "candidate batch capability is absent or unregistered")
    return capability._prepared


_PRODUCTION_REQUIRE_REPOSITORY = _require_repository
_PRODUCTION_LOAD_EXACT = _load_exact
_PRODUCTION_DERIVE_PREPARED = _derive_prepared
_PRODUCTION_INTERNAL_CALLPOINTS = (
    _PRODUCTION_REQUIRE_REPOSITORY,
    _PRODUCTION_LOAD_EXACT,
    _PRODUCTION_DERIVE_PREPARED,
)


def _require_production_callpoints(
        _external_expected=_PRODUCTION_EXTERNAL_CALLPOINTS,
        _internal_expected=_PRODUCTION_INTERNAL_CALLPOINTS):
    current = (
        RANK3.validate_result,
        CONTRACT.artifact_reference,
        LEGACY._candidate_subject,
        LEGACY._cache_exact,
        LEGACY._group_id,
    )
    aliases = (
        _PRODUCTION_VALIDATE_RESULT,
        _PRODUCTION_ARTIFACT_REFERENCE,
        _PRODUCTION_CANDIDATE_SUBJECT,
        _PRODUCTION_CACHE_EXACT,
        _PRODUCTION_GROUP_ID,
    )
    internal_current = (
        _require_repository,
        _load_exact,
        _derive_prepared,
    )
    internal_aliases = (
        _PRODUCTION_REQUIRE_REPOSITORY,
        _PRODUCTION_LOAD_EXACT,
        _PRODUCTION_DERIVE_PREPARED,
    )
    if (
            len(current) != len(_external_expected) or
            len(aliases) != len(_external_expected) or
            len(internal_current) != len(_internal_expected) or
            len(internal_aliases) != len(_internal_expected) or
            any(actual is not expected for actual, expected in zip(
                current, _external_expected)) or
            any(alias is not expected for alias, expected in zip(
                aliases, _external_expected)) or
            any(actual is not expected for actual, expected in zip(
                internal_current, _internal_expected)) or
            any(alias is not expected for alias, expected in zip(
                internal_aliases, _internal_expected))):
        raise BoundedCandidateBatchRejected(
            "candidate batch production callpoint binding changed")


def reopen_candidate_batch(
        profile: str, *, result_path: str, result_root: str,
        repo: str = REPO) -> BoundedCandidateBatch:
    """Reopen exactly one production-registered bounded result once."""
    _require_production_callpoints()
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    if profile != PROFILE:
        raise BoundedCandidateBatchRejected(
            "candidate batch profile is not production-registered")
    if type(result_root) is not str or not result_root:
        raise BoundedCandidateBatchRejected(
            "candidate result root is absent")
    expected = os.path.realpath(os.path.join(
        os.path.realpath(result_root), RANK3.RESULT_FILE))
    if type(result_path) is not str or os.path.realpath(result_path) != expected:
        raise BoundedCandidateBatchRejected(
            "candidate result path differs from its registered result root")
    document, raw = _PRODUCTION_LOAD_EXACT(
        result_path, "bounded rank-three result")
    try:
        _PRODUCTION_VALIDATE_RESULT(
            document, result_root=result_root, repo=root)
    except (RANK3.BoundedRank3RunnerRejected,
            RANK3.BoundedRank3RunnerUnavailable,
            RANK3.BoundedRank3RunnerDisagreement) as exc:
        raise _translate_error(exc) from exc
    if (
            document.get("result_id") != EXPECTED_RESULT_ID or
            _sha256(raw) != EXPECTED_RESULT_SHA256):
        raise BoundedCandidateBatchDisagreement(
            "validated rank-three result differs from the registered exact "
            "candidate artifact")
    prepared = _PRODUCTION_DERIVE_PREPARED(document, raw)
    return BoundedCandidateBatch(prepared, _token=_SEAL_TOKEN)


def _nonproduction_seal_prevalidated(
        document, raw, *, _token=None) -> BoundedCandidateBatch:
    if _token is not _NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN:
        raise BoundedCandidateBatchRejected(
            "synthetic candidate batch lacks its private test capability")
    exact = _copy_exact(document)
    if bytes(raw) != _canonical_bytes(exact):
        raise BoundedCandidateBatchRejected(
            "synthetic candidate batch bytes do not bind its document")
    prepared = _derive_prepared(exact, bytes(raw))
    return BoundedCandidateBatch(prepared, _token=_SEAL_TOKEN)
