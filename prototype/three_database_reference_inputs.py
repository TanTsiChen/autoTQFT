#!/usr/bin/env python3
"""Process-local exact reference inputs for three-database rank/N actions.

This module reopens one frozen occurrence scope and every exact invariant file
bound by it.  It supplies checked rank-routing rows and normalized complete-N
subjects to a selected comparison consumer.  It emits no persistent result and
has no comparison, record-disposition, novelty, or release authority.
"""

from __future__ import annotations

import hashlib
import os
from typing import Any

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
import solver_verifier_three_database_reference_scope as SCOPE
import source_universe as SOURCE


_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SOURCE_IDS = ("anyonwiki", "gannon_hoehn", "kac")
ACTION_KEYS = (
    "exact_rank_mismatch_terminal_eligible_occurrence_ordinals",
    "complete_unit_fixing_n_fibre_required_occurrence_ordinals",
    "compatible_rank_fibre_unresolved_occurrence_ordinals",
    "reference_exact_rank_unavailable_occurrence_ordinals",
    "no_exact_comparison_unresolved_occurrence_ordinals",
    "kac_reference_role_unresolved_occurrence_ordinals",
    "noncategory_not_applicable_occurrence_ordinals",
)


class ThreeDatabaseReferenceInputsRejected(ValueError):
    """The scope, invariant binding, or requested rank is malformed."""


class ThreeDatabaseReferenceInputsUnavailable(RuntimeError):
    """A required immutable scope or invariant file is unavailable."""


class ThreeDatabaseReferenceInputsDisagreement(RuntimeError):
    """Bound exact bytes or independently reconstructed routing disagree."""


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise ThreeDatabaseReferenceInputsRejected(
            "reference input value is not exact JSON") from exc


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _require_repository(repo) -> str:
    try:
        caller = os.path.realpath(os.fspath(repo))
    except (TypeError, ValueError) as exc:
        raise ThreeDatabaseReferenceInputsRejected(
            "reference input repository is malformed") from exc
    if caller != os.path.realpath(REPO) or any(
            caller != os.path.realpath(root)
            for root in (SCOPE.REPO, SOURCE.REPO)):
        raise ThreeDatabaseReferenceInputsRejected(
            "reference input modules do not share the caller repository")
    return caller


def _cache_exact(cache, key, raw, value, label):
    previous = cache.get(key)
    if previous is None:
        cache[key] = (bytes(raw), value)
        return value
    if previous[0] != raw:
        raise ThreeDatabaseReferenceInputsDisagreement(
            label + " digest collision has unequal exact bytes")
    return previous[1]


def _artifact_path(root, binding) -> str:
    if not isinstance(root, str) or not root:
        raise ThreeDatabaseReferenceInputsRejected(
            "reference invariant artifact root is absent")
    try:
        relative = binding["file"]
    except (KeyError, TypeError) as exc:
        raise ThreeDatabaseReferenceInputsRejected(
            "reference invariant binding is malformed") from exc
    if (
            not isinstance(relative, str) or not relative or
            os.path.isabs(relative) or "\\" in relative or
            any(part in ("", ".", "..") for part in relative.split("/"))):
        raise ThreeDatabaseReferenceInputsRejected(
            "reference invariant path is not portable")
    resolved_root = os.path.realpath(root)
    direct = os.path.abspath(os.path.join(
        resolved_root, *relative.split("/")))
    resolved = os.path.realpath(direct)
    if (
            not os.path.isdir(resolved_root) or direct != resolved or
            os.path.commonpath([resolved_root, resolved]) != resolved_root or
            os.path.islink(direct) or not os.path.isfile(direct)):
        raise ThreeDatabaseReferenceInputsUnavailable(
            "reference invariant artifact is unavailable")
    return direct


def _read_invariant(source_id, scope_row, artifact_root, cache):
    evidence = scope_row["exact_invariant_evidence"]
    if evidence["state"] == "UNAVAILABLE":
        return None, None
    binding = evidence["artifact_binding"]
    key = (source_id, binding["file"])
    cached = cache.get(key)
    if cached is None:
        path = _artifact_path(artifact_root, binding)
        try:
            with open(path, "rb") as handle:
                raw = handle.read()
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except OSError as exc:
            raise ThreeDatabaseReferenceInputsUnavailable(
                "reference invariant artifact became unavailable") from exc
        except (TypeError, UnicodeError, ValueError) as exc:
            raise ThreeDatabaseReferenceInputsRejected(
                "reference invariant artifact is not exact JSON") from exc
        if (
                len(raw) != binding["byte_length"] or
                _sha256(raw) != binding["sha256"] or
                binding["schema"] != SOURCE.INVARIANT_SCHEMA or
                binding["artifact_layer"] != "validation_derived" or
                binding["source_assertion"] is not False):
            raise ThreeDatabaseReferenceInputsDisagreement(
                "reference invariant bytes differ from the frozen scope")
        try:
            SOURCE.validate_exact_reference_invariants(document)
        except (TypeError, ValueError, jsonschema.ValidationError) as exc:
            raise ThreeDatabaseReferenceInputsRejected(
                "reference invariant failed exact validation") from exc
        cached = (raw, {"binding": _copy_exact(binding), "document": document})
        cache[key] = cached
    elif cached[1]["binding"] != binding:
        raise ThreeDatabaseReferenceInputsDisagreement(
            "one reference artifact path has unequal frozen bindings")
    body = cached[1]["document"]["body"]
    fusion = body["invariants"].get("fusion_tensor")
    expected_key = (
        SCOPE._source_coordinate_n_key(fusion) if fusion is not None else None)
    if (
            body["source_id"] != source_id or
            body["source_record_id"] != scope_row["record_id"] or
            body["mapping_id"] != evidence["mapping_id"] or
            cached[1]["document"]["profile_id"] != evidence["profile_id"] or
            body["invariants"]["rank"] != evidence["rank"] or
            (fusion is not None) != (
                evidence["fusion_tensor_state"] ==
                "COMPLETE_SOURCE_COORDINATE_N") or
            expected_key != evidence["source_coordinate_n_key"]):
        raise ThreeDatabaseReferenceInputsDisagreement(
            "reference invariant content differs from its scope occurrence")
    return cached[1]["document"], fusion


def _subject(fusion):
    try:
        return _copy_exact({
            "labels": fusion["labels"],
            "unit": fusion["unit"],
            "N": fusion["coefficients"],
            "zero_coefficients_implicit": fusion[
                "zero_coefficients_implicit"],
        })
    except (KeyError, TypeError, ValueError) as exc:
        raise ThreeDatabaseReferenceInputsRejected(
            "reference fusion tensor is malformed") from exc


def _action(row, candidate_rank):
    if row["reference_role"] == "UNRESOLVED_REFERENCE_ROLE":
        return ACTION_KEYS[5]
    if row["novelty_applicability"] == "NOT_APPLICABLE":
        return ACTION_KEYS[6]
    if row["comparison_capability"] == "NO_EXACT_COMPARISON":
        return ACTION_KEYS[4]
    if row["exact_rank"] is None:
        return ACTION_KEYS[3]
    if row["exact_rank"] != candidate_rank:
        return ACTION_KEYS[0]
    if row["fusion_tensor_state"] == "COMPLETE_SOURCE_COORDINATE_N":
        return ACTION_KEYS[1]
    return ACTION_KEYS[2]


def prepare(scope_path, artifact_roots, candidate_ranks, *, repo=REPO):
    """Return one process-local, fully reopened reference-action view."""
    root = _require_repository(repo)
    if not isinstance(artifact_roots, dict) or set(artifact_roots) != set(
            SOURCE_IDS):
        raise ThreeDatabaseReferenceInputsRejected(
            "reference artifact roots must name exactly three sources")
    try:
        scope = SCOPE.reopen_reference_scope(scope_path, repo=root)
    except SCOPE.ThreeDatabaseReferenceScopeUnavailable as exc:
        raise ThreeDatabaseReferenceInputsUnavailable(str(exc)) from exc
    except SCOPE.ThreeDatabaseReferenceScopeDisagreement as exc:
        raise ThreeDatabaseReferenceInputsDisagreement(str(exc)) from exc
    except SCOPE.ThreeDatabaseReferenceScopeRejected as exc:
        raise ThreeDatabaseReferenceInputsRejected(str(exc)) from exc
    document = scope.document
    artifact_cache = {}
    subject_cache = {}
    rows = []
    for source_row in document["body"]["reference_occurrences"]:
        invariant, fusion = _read_invariant(
            source_row["source_id"], source_row,
            artifact_roots[source_row["source_id"]], artifact_cache)
        subject = _subject(fusion) if fusion is not None else None
        subject_raw = CI.canonical_bytes(subject) if subject is not None else None
        subject_sha = _sha256(subject_raw) if subject_raw is not None else None
        if subject is not None:
            _cache_exact(
                subject_cache, subject_sha, subject_raw, subject,
                "reference normalized-N subject")
        rows.append({
            "occurrence_ordinal": source_row["occurrence_ordinal"],
            "source_id": source_row["source_id"],
            "record_id": source_row["record_id"],
            "reference_role": source_row["reference_role"],
            "novelty_applicability": source_row["novelty_applicability"],
            "comparison_capability": source_row["comparison_capability"],
            "exact_rank": source_row["exact_invariant_evidence"]["rank"],
            "fusion_tensor_state": source_row[
                "exact_invariant_evidence"]["fusion_tensor_state"],
            "invariant_profile_id": (
                invariant["profile_id"] if invariant is not None else None),
            "reference_subject": subject,
            "reference_subject_sha256": subject_sha,
        })
    if [row["occurrence_ordinal"] for row in rows] != list(range(len(rows))):
        raise ThreeDatabaseReferenceInputsRejected(
            "reference occurrence order changed during reopening")
    actions_by_rank = {}
    for rank in sorted(set(candidate_ranks)):
        plan = scope.plan_candidate_exact_rank(rank)
        SCOPE.validate_rank_n_action_plan(plan, scope)
        buckets = plan["body"]["occurrence_actions"]
        expected = {key: [] for key in ACTION_KEYS}
        for row in rows:
            expected[_action(row, rank)].append(row["occurrence_ordinal"])
        if buckets != expected:
            raise ThreeDatabaseReferenceInputsDisagreement(
                "scope action plan differs from reopened invariant evidence")
        actions_by_rank[rank] = {
            key: tuple(buckets[key]) for key in ACTION_KEYS}
    return {
        "scope": scope,
        "reference": REFERENCE.build(
            document["scope_id"], SCOPE.SCHEMA, scope.raw_bytes),
        "scope_id": document["scope_id"],
        "occurrence_count": len(rows),
        "rows": rows,
        "artifact_reopen_count": len(artifact_cache),
        "actions_by_rank": actions_by_rank,
        "scope_reopen_count": 1,
    }
