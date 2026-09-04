#!/usr/bin/env python3
"""Claim-scoped rank/N comparison for one terminal pointed S2 trial.

The comparison reopens every complete verified S2 member and the frozen
three-database occurrence scope.  Because all eight S2 members have the same
fusion tensor, each distinct reference tensor is compared once by the existing
two-implementation complete based-ring fibre owner.  Empty fibres and rank
mismatches are necessary exclusions only.  A nonempty fibre remains unresolved
and no exact-positive, equivalence, database-exhaustion, novelty, admission, or
release authority is granted.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import os
from pathlib import Path
import sys
from typing import Any

from autotqft.evidence import exact_json as CI
from autotqft.evidence import files as EVIDENCE_FILES
from autotqft.evidence import reference as REFERENCE
from autotqft.search import pointed_quadratic_s2 as S2
from autotqft.verification import scalar_spec as SPEC
import solver_verifier_complete_based_ring_isomorphism as FIBRE
import solver_verifier_three_database_reference_scope as SCOPE
import three_database_reference_inputs as REFERENCE_INPUTS


SCHEMA = "pointed-z2-z4-s2-three-database-comparison@v1-candidate"
RESULT_FILE = "pointed_z2_z4_s2_three_database_comparison.json"
_PREFIX = "pointed-z2-z4-s2-three-database-comparison-sha256:"
AUTHORITY = (
    "claim_scoped_exact_rank_and_complete_labelled_n_necessary_exclusions_"
    "with_nonempty_fibres_unresolved_no_positive_or_novelty_authority")
_HERE = Path(__file__).resolve().parent
REPO = _HERE.parent
_IMPLEMENTATION_FILES = (
    "prototype/pointed_quadratic_s2_three_database_comparison.py",
    "prototype/autotqft/search/pointed_quadratic_s2.py",
    "prototype/autotqft/evidence/finite_symmetry.py",
    "prototype/autotqft/verification/scalar_spec.py",
    "prototype/three_database_reference_inputs.py",
    "prototype/solver_verifier_three_database_reference_scope.py",
    "prototype/source_universe.py",
    "prototype/solver_verifier_complete_based_ring_isomorphism.py",
    "prototype/solver_verifier_complete_based_ring_isomorphism_independent.py",
)
_ACTION_KEYS = (
    "exact_rank_mismatch_terminal_eligible_occurrence_ordinals",
    "complete_unit_fixing_n_fibre_required_occurrence_ordinals",
    "compatible_rank_fibre_unresolved_occurrence_ordinals",
    "reference_exact_rank_unavailable_occurrence_ordinals",
    "no_exact_comparison_unresolved_occurrence_ordinals",
    "kac_reference_role_unresolved_occurrence_ordinals",
    "noncategory_not_applicable_occurrence_ordinals",
)
_DIRECT_DISPOSITIONS = {
    _ACTION_KEYS[0]: "NECESSARY_EXCLUSION_EXACT_RANK_MISMATCH",
    _ACTION_KEYS[2]: "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N",
    _ACTION_KEYS[3]: "UNRESOLVED_REFERENCE_EXACT_DATA_UNAVAILABLE",
    _ACTION_KEYS[4]: "UNRESOLVED_NO_EXACT_COMPARISON",
    _ACTION_KEYS[5]: "UNRESOLVED_KAC_REFERENCE_ROLE",
    _ACTION_KEYS[6]: "NOT_APPLICABLE_NONCATEGORY_RECORD",
}
_CLAIM_BOUNDARIES = {
    "scoped_exact_necessary_exclusion_authority": True,
    "exact_positive_reference_authority": False,
    "category_equivalence_authority": False,
    "three_database_unmatched_verdict_authority": False,
    "source_authentication_authority": False,
    "source_universe_completeness_authority": False,
    "native_profile_reproduction_authority": False,
    "novelty_authority": False,
    "external_error_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
}


class PointedS2ThreeDatabaseComparisonRejected(ValueError):
    """The terminal trial, reference scope, or exact join is malformed."""


class PointedS2ThreeDatabaseComparisonUnavailable(RuntimeError):
    """A required immutable input or output location is unavailable."""


class PointedS2ThreeDatabaseComparisonDisagreement(RuntimeError):
    """Fresh exact reconstruction disagrees with persisted comparison bytes."""


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise PointedS2ThreeDatabaseComparisonRejected(
            "comparison value is not exact JSON") from exc


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _result_id(body: dict[str, Any]) -> str:
    return _PREFIX + _sha256(
        b"autoTQFT\0pointed-z2-z4-s2-three-database-comparison@v1\0" +
        CI.canonical_bytes(body))


def _require_repository(repo) -> Path:
    try:
        root = Path(repo).resolve(strict=True)
    except (OSError, TypeError, ValueError) as exc:
        raise PointedS2ThreeDatabaseComparisonUnavailable(
            "comparison repository is unavailable") from exc
    if root != REPO.resolve() or not (root / ".git").exists():
        raise PointedS2ThreeDatabaseComparisonRejected(
            "comparison repository does not own this implementation")
    return root


def _implementation_binding(repo) -> dict[str, Any]:
    root = _require_repository(repo)
    rows = []
    for relative in _IMPLEMENTATION_FILES:
        path = root.joinpath(*relative.split("/"))
        try:
            if path.is_symlink() or not path.is_file() or path.resolve() != path:
                raise OSError
            raw = path.read_bytes()
        except OSError as exc:
            raise PointedS2ThreeDatabaseComparisonUnavailable(
                "comparison implementation bytes are unavailable") from exc
        rows.append({
            "relative_path": relative,
            "byte_count": len(raw),
            "sha256": _sha256(raw),
        })
    return {
        "profile": "pointed-z2-z4-s2-three-database-comparison@v1",
        "files": rows,
        "complete_transitive_component_closure_claimed": False,
    }


def _candidate(trial_root, repo) -> dict[str, Any]:
    try:
        inspected = S2.inspect_retained_members(trial_root, repo=os.fspath(repo))
    except (OSError, TypeError, ValueError) as exc:
        raise PointedS2ThreeDatabaseComparisonRejected(
            "terminal S2 trial did not deeply reopen") from exc
    trial = inspected["trial"]
    groups = defaultdict(list)
    subjects = {}
    slots = []
    for row in inspected["members"]:
        try:
            spec = CI.loads_exact_json(
                row["retained"]["complete_spec_raw"].decode("utf-8"))
            SPEC.validate_complete(spec)
            subject = _copy_exact({
                "labels": spec["labels"],
                "unit": spec["unit"],
                "N": spec["N"],
                "zero_coefficients_implicit": True,
            })
        except (KeyError, TypeError, UnicodeError, ValueError) as exc:
            raise PointedS2ThreeDatabaseComparisonRejected(
                "one retained S2 member lacks a complete exact spec") from exc
        raw = CI.canonical_bytes(subject)
        digest = _sha256(raw)
        prior = subjects.setdefault(digest, raw)
        if prior != raw:
            raise PointedS2ThreeDatabaseComparisonDisagreement(
                "candidate N digest collision has unequal exact bytes")
        groups[digest].append(row["ordinal"])
        slots.append({
            "ordinal": row["ordinal"],
            "arm": row["arm"],
            "arm_ordinal": row["arm_ordinal"],
            "parameter_code": row["parameter_code"],
            "braided_category_identity_id": row[
                "braided_category_identity_id"],
            "result": _copy_exact(row["retained"]["result_reference"]),
        })
    if len(slots) != 8 or len(groups) != 1:
        raise PointedS2ThreeDatabaseComparisonRejected(
            "terminal S2 denominator does not have one shared exact N")
    digest = next(iter(groups))
    subject = CI.loads_exact_json(subjects[digest].decode("utf-8"))
    identities = sorted({
        row["braided_category_identity_id"] for row in slots})
    trial_reference = REFERENCE.build(
        trial["trial_id"], S2.TRIAL_SCHEMA, inspected["trial_raw"])
    return {
        "reference": trial_reference,
        "trial_id": trial["trial_id"],
        "subject": subject,
        "subject_sha256": digest,
        "exact_rank": len(subject["labels"]),
        "slots": slots,
        "identity_ids": identities,
    }


def _reference(reference_scope_path, artifact_roots, rank, repo):
    try:
        prepared = REFERENCE_INPUTS.prepare(
            reference_scope_path, artifact_roots, [rank], repo=os.fspath(repo))
        plan = prepared["scope"].plan_candidate_exact_rank(rank)
        SCOPE.validate_rank_n_action_plan(plan, prepared["scope"])
    except REFERENCE_INPUTS.ThreeDatabaseReferenceInputsUnavailable as exc:
        raise PointedS2ThreeDatabaseComparisonUnavailable(str(exc)) from exc
    except REFERENCE_INPUTS.ThreeDatabaseReferenceInputsDisagreement as exc:
        raise PointedS2ThreeDatabaseComparisonDisagreement(str(exc)) from exc
    except (REFERENCE_INPUTS.ThreeDatabaseReferenceInputsRejected,
            SCOPE.ThreeDatabaseReferenceScopeRejected) as exc:
        raise PointedS2ThreeDatabaseComparisonRejected(str(exc)) from exc
    plan_raw = CI.canonical_bytes(plan)
    prepared["action_plan"] = plan
    prepared["action_plan_reference"] = REFERENCE.build(
        plan["plan_id"], SCOPE.ACTION_PLAN_SCHEMA, plan_raw)
    return prepared


def _fibre_rows(candidate, reference) -> list[dict[str, Any]]:
    actions = reference["actions_by_rank"][candidate["exact_rank"]]
    grouped = defaultdict(list)
    for ordinal in actions[_ACTION_KEYS[1]]:
        row = reference["rows"][ordinal]
        if row["reference_subject"] is None:
            raise PointedS2ThreeDatabaseComparisonRejected(
                "complete-N action lacks its exact reference subject")
        grouped[row["reference_subject_sha256"]].append(row)
    ordered = sorted(grouped.items(), key=lambda item: item[1][0][
        "occurrence_ordinal"])
    total = len(ordered)
    report_every = max(1, total // 4)
    results = []
    for index, (digest, occurrences) in enumerate(ordered, 1):
        reference_subject = occurrences[0]["reference_subject"]
        try:
            result = FIBRE.enumerate_complete_fibre(
                candidate["subject"], reference_subject)
        except (FIBRE.CompleteBasedRingIsomorphismRejected,
                FIBRE.INDEPENDENT.CompleteBasedRingIndependentRejected) as exc:
            raise PointedS2ThreeDatabaseComparisonDisagreement(
                "the two complete labelled-N fibre implementations disagreed") \
                from exc
        if result["product_subject_sha256"] != digest:
            raise PointedS2ThreeDatabaseComparisonDisagreement(
                "reference subject changed across fibre execution")
        results.append({
            "reference_subject_sha256": digest,
            "reference_occurrences": [{
                "occurrence_ordinal": row["occurrence_ordinal"],
                "source_id": row["source_id"],
                "record_id": row["record_id"],
                "reference_role": row["reference_role"],
            } for row in occurrences],
            "complete_fibre_result": result,
            "mapping_count": result["mapping_count"],
            "disposition": (
                "NECESSARY_EXCLUSION_EMPTY_UNIT_FIXING_N_FIBRE"
                if result["mapping_count"] == 0 else
                "UNRESOLVED_NONEMPTY_UNIT_FIXING_N_FIBRE"),
        })
        if index == 1 or index == total or index % report_every == 0:
            print(
                f"S2_EXTERNAL_FIBRE {index}/{total} "
                f"mapping_count={result['mapping_count']}",
                file=sys.stderr, flush=True)
    return results


def _summary(action_counts, fibres, slot_count, occurrence_count):
    dispositions = Counter()
    for key, disposition in _DIRECT_DISPOSITIONS.items():
        dispositions[disposition] += action_counts[key]
    for row in fibres:
        dispositions[row["disposition"]] += len(row["reference_occurrences"])
    if sum(dispositions.values()) != occurrence_count:
        raise PointedS2ThreeDatabaseComparisonRejected(
            "reference dispositions do not cover the frozen denominator")
    counts = dict(sorted(dispositions.items()))
    return {
        "candidate_slot_count": slot_count,
        "reference_occurrence_count": occurrence_count,
        "candidate_reference_slot_pair_count": slot_count * occurrence_count,
        "unique_candidate_n_subject_count": 1,
        "unique_reference_n_subject_count_compared": len(fibres),
        "complete_n_reference_occurrence_count": action_counts[_ACTION_KEYS[1]],
        "reference_occurrence_disposition_counts": counts,
        "candidate_reference_slot_pair_disposition_counts": {
            key: value * slot_count for key, value in counts.items()},
        "every_reference_occurrence_accounted_exactly_once": True,
        "every_candidate_reference_slot_pair_accounted_exactly_once": True,
    }


def _document(candidate, reference, fibres, repo):
    actions = reference["actions_by_rank"][candidate["exact_rank"]]
    action_counts = {key: len(actions[key]) for key in _ACTION_KEYS}
    body = {
        "authority": AUTHORITY,
        "implementation": _implementation_binding(repo),
        "terminal_trial": candidate["reference"],
        "candidate_set": {
            "slot_count": len(candidate["slots"]),
            "distinct_braided_category_identity_count": len(
                candidate["identity_ids"]),
            "braided_category_identity_ids": candidate["identity_ids"],
            "exact_rank": candidate["exact_rank"],
            "exact_n_subject_sha256": candidate["subject_sha256"],
            "exact_n_group_count": 1,
            "all_slots_share_exact_n": True,
            "slots": candidate["slots"],
        },
        "reference_scope": reference["reference"],
        "rank_n_action_plan": reference["action_plan_reference"],
        "reference_action_counts": action_counts,
        "complete_n_fibres": fibres,
        "summary": _summary(
            action_counts, fibres, len(candidate["slots"]),
            reference["occurrence_count"]),
        "execution_topology": {
            "terminal_trial_deep_reopen_count": 1,
            "retained_member_deep_reopen_count": len(candidate["slots"]),
            "reference_scope_reopen_count": reference["scope_reopen_count"],
            "reference_invariant_artifact_reopen_count": reference[
                "artifact_reopen_count"],
            "complete_n_unique_pair_execution_count": len(fibres),
            "complete_n_pair_execution_per_occurrence": False,
            "all_fibres_completed_before_result_construction": True,
            "telemetry_verdict_authority": False,
        },
        "claim_boundaries": dict(_CLAIM_BOUNDARIES),
    }
    return {
        "schema": SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "result_id": _result_id(body),
        "body": body,
    }


def validate_document(document):
    """Validate exact accounting without claiming to reopen bound inputs."""
    exact = _copy_exact(document)
    body = exact.get("body") if isinstance(exact, dict) else None
    if (
            not isinstance(exact, dict) or set(exact) != {
                "schema", "canonicalizer", "digest_algorithm", "result_id",
                "body"} or
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != "autotqft-exact-json@v1" or
            exact["digest_algorithm"] != "sha256" or
            not isinstance(body, dict) or
            set(body) != {
                "authority", "implementation", "terminal_trial",
                "candidate_set", "reference_scope", "rank_n_action_plan",
                "reference_action_counts", "complete_n_fibres", "summary",
                "execution_topology", "claim_boundaries"} or
            exact["result_id"] != _result_id(body) or
            body["authority"] != AUTHORITY or
            body["implementation"] != _implementation_binding(REPO) or
            body["claim_boundaries"] != _CLAIM_BOUNDARIES):
        raise PointedS2ThreeDatabaseComparisonRejected(
            "comparison envelope, identity, or authority changed")
    try:
        for key in ("terminal_trial", "reference_scope", "rank_n_action_plan"):
            REFERENCE.validate(body[key])
    except (KeyError, REFERENCE.ArtifactReferenceRejected) as exc:
        raise PointedS2ThreeDatabaseComparisonRejected(
            "comparison input reference is malformed") from exc
    candidate = body["candidate_set"]
    candidate_fields = {
        "slot_count", "distinct_braided_category_identity_count",
        "braided_category_identity_ids", "exact_rank",
        "exact_n_subject_sha256", "exact_n_group_count",
        "all_slots_share_exact_n", "slots"}
    if (
            not isinstance(candidate, dict) or set(candidate) != candidate_fields or
            candidate["slot_count"] != 8 or
            candidate["exact_rank"] != 8 or
            candidate["exact_n_group_count"] != 1 or
            candidate["all_slots_share_exact_n"] is not True or
            not isinstance(candidate["exact_n_subject_sha256"], str) or
            len(candidate["exact_n_subject_sha256"]) != 64 or
            not isinstance(candidate["braided_category_identity_ids"], list) or
            candidate["braided_category_identity_ids"] != sorted(set(
                candidate["braided_category_identity_ids"])) or
            candidate["distinct_braided_category_identity_count"] != len(
                candidate["braided_category_identity_ids"]) or
            not isinstance(candidate["slots"], list) or
            len(candidate["slots"]) != candidate["slot_count"]):
        raise PointedS2ThreeDatabaseComparisonRejected(
            "comparison candidate denominator changed")
    slot_fields = {
        "ordinal", "arm", "arm_ordinal", "parameter_code",
        "braided_category_identity_id", "result"}
    for ordinal, row in enumerate(candidate["slots"], 1):
        if not isinstance(row, dict) or set(row) != slot_fields or row[
                "ordinal"] != ordinal or row[
                "braided_category_identity_id"] not in candidate[
                    "braided_category_identity_ids"]:
            raise PointedS2ThreeDatabaseComparisonRejected(
                "comparison candidate slot changed")
        try:
            REFERENCE.validate(row["result"])
        except REFERENCE.ArtifactReferenceRejected as exc:
            raise PointedS2ThreeDatabaseComparisonRejected(
                "comparison candidate result reference changed") from exc
    actions = body["reference_action_counts"]
    if (
            not isinstance(actions, dict) or set(actions) != set(_ACTION_KEYS) or
            any(type(actions[key]) is not int or actions[key] < 0
                for key in _ACTION_KEYS)):
        raise PointedS2ThreeDatabaseComparisonRejected(
            "comparison reference action counts changed")
    fibres = body["complete_n_fibres"]
    if not isinstance(fibres, list):
        raise PointedS2ThreeDatabaseComparisonRejected(
            "comparison complete-N fibre collection changed")
    seen_ordinals = set()
    seen_subjects = set()
    previous = -1
    for row in fibres:
        if not isinstance(row, dict) or set(row) != {
                "reference_subject_sha256", "reference_occurrences",
                "complete_fibre_result", "mapping_count", "disposition"}:
            raise PointedS2ThreeDatabaseComparisonRejected(
                "comparison fibre row changed")
        try:
            result = FIBRE.validate_result(row["complete_fibre_result"])
        except (FIBRE.CompleteBasedRingIsomorphismRejected,
                FIBRE.INDEPENDENT.CompleteBasedRingIndependentRejected) as exc:
            raise PointedS2ThreeDatabaseComparisonRejected(
                "comparison fibre result is invalid") from exc
        occurrences = row["reference_occurrences"]
        if (
                not isinstance(occurrences, list) or not occurrences or
                any(not isinstance(item, dict) or set(item) != {
                    "occurrence_ordinal", "source_id", "record_id",
                    "reference_role"} for item in occurrences)):
            raise PointedS2ThreeDatabaseComparisonRejected(
                "comparison reference occurrence row changed")
        ordinals = [item["occurrence_ordinal"] for item in occurrences]
        expected_disposition = (
            "NECESSARY_EXCLUSION_EMPTY_UNIT_FIXING_N_FIBRE"
            if result["mapping_count"] == 0 else
            "UNRESOLVED_NONEMPTY_UNIT_FIXING_N_FIBRE")
        if (
                ordinals != sorted(ordinals) or
                ordinals[0] <= previous or
                seen_ordinals.intersection(ordinals) or
                row["reference_subject_sha256"] in seen_subjects or
                row["mapping_count"] != result["mapping_count"] or
                row["disposition"] != expected_disposition or
                len(result["source_labels"]) != candidate["exact_rank"] or
                result["source_subject_sha256"] != candidate[
                    "exact_n_subject_sha256"] or
                result["product_subject_sha256"] != row[
                    "reference_subject_sha256"]):
            raise PointedS2ThreeDatabaseComparisonRejected(
                "comparison fibre accounting changed")
        seen_ordinals.update(ordinals)
        seen_subjects.add(row["reference_subject_sha256"])
        previous = ordinals[0]
    if len(seen_ordinals) != actions[_ACTION_KEYS[1]]:
        raise PointedS2ThreeDatabaseComparisonRejected(
            "comparison complete-N occurrence denominator changed")
    expected_summary = _summary(
        actions, fibres, candidate["slot_count"], sum(actions.values()))
    topology = body["execution_topology"]
    if (
            body["summary"] != expected_summary or
            expected_summary["reference_occurrence_count"] != 3848 or
            not isinstance(topology, dict) or set(topology) != {
                "terminal_trial_deep_reopen_count",
                "retained_member_deep_reopen_count",
                "reference_scope_reopen_count",
                "reference_invariant_artifact_reopen_count",
                "complete_n_unique_pair_execution_count",
                "complete_n_pair_execution_per_occurrence",
                "all_fibres_completed_before_result_construction",
                "telemetry_verdict_authority"} or
            topology["terminal_trial_deep_reopen_count"] != 1 or
            topology["retained_member_deep_reopen_count"] != 8 or
            topology["reference_scope_reopen_count"] != 1 or
            type(topology["reference_invariant_artifact_reopen_count"]) is not int or
            topology["reference_invariant_artifact_reopen_count"] < 0 or
            topology["complete_n_unique_pair_execution_count"] != len(fibres) or
            topology["complete_n_pair_execution_per_occurrence"] is not False or
            topology["all_fibres_completed_before_result_construction"] is not True or
            topology["telemetry_verdict_authority"] is not False):
        raise PointedS2ThreeDatabaseComparisonRejected(
            "comparison summary or execution accounting changed")
    return exact


def _compute(trial_root, reference_scope_path, artifact_roots, repo):
    root = _require_repository(repo)
    print("S2_EXTERNAL_TRIAL_REOPEN STARTED", file=sys.stderr, flush=True)
    candidate = _candidate(trial_root, root)
    print("S2_EXTERNAL_TRIAL_REOPEN RETURNED slots=8", file=sys.stderr, flush=True)
    print("S2_EXTERNAL_SCOPE_REOPEN STARTED", file=sys.stderr, flush=True)
    reference = _reference(
        reference_scope_path, artifact_roots, candidate["exact_rank"], root)
    print(
        "S2_EXTERNAL_SCOPE_REOPEN RETURNED occurrences=" +
        str(reference["occurrence_count"]), file=sys.stderr, flush=True)
    fibres = _fibre_rows(candidate, reference)
    return validate_document(_document(candidate, reference, fibres, root))


def validate_result(
        document, *, trial_root, reference_scope_path, artifact_roots,
        repo=REPO):
    """Deeply reopen both inputs and freshly recompute every unique N fibre."""
    exact = validate_document(document)
    expected = _compute(
        trial_root, reference_scope_path, artifact_roots, repo)
    if exact != expected:
        raise PointedS2ThreeDatabaseComparisonDisagreement(
            "persisted comparison differs from fresh exact reconstruction")
    return exact


def _load_exact(path):
    direct = Path(path).absolute()
    try:
        if direct.is_symlink() or not direct.is_file():
            raise OSError
        raw = direct.read_bytes()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except OSError as exc:
        raise PointedS2ThreeDatabaseComparisonUnavailable(
            "comparison result is unavailable") from exc
    except (TypeError, UnicodeError, ValueError) as exc:
        raise PointedS2ThreeDatabaseComparisonRejected(
            "comparison result is not canonical exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise PointedS2ThreeDatabaseComparisonRejected(
            "comparison result bytes are not canonical")
    return document, raw


def _fresh_output(path, repo):
    try:
        direct, resolved = EVIDENCE_FILES.resolve_output_path(
            path, repo, "S2 external comparison output")
        target = Path(direct)
        parent = target.parent
        if (
                Path(resolved) != target or parent.resolve() != parent or
                not parent.is_dir() or os.path.lexists(target)):
            raise ValueError
    except (OSError, TypeError, ValueError) as exc:
        raise PointedS2ThreeDatabaseComparisonRejected(
            "comparison output must be one fresh real file") from exc
    return target


def run(
        *, trial_root, reference_scope_path, artifact_roots, output_path,
        repo=REPO):
    """Compute, freshly retain, and fully replay one scoped comparison."""
    root = _require_repository(repo)
    output = _fresh_output(output_path, root)
    document = _compute(
        trial_root, reference_scope_path, artifact_roots, root)
    EVIDENCE_FILES.write_bytes_new(output, CI.canonical_bytes(document))
    EVIDENCE_FILES.fsync_directory(output.parent)
    reopened, raw = _load_exact(output)
    if reopened != document or raw != CI.canonical_bytes(document):
        raise PointedS2ThreeDatabaseComparisonDisagreement(
            "published comparison bytes changed")
    return validate_result(
        reopened, trial_root=trial_root,
        reference_scope_path=reference_scope_path,
        artifact_roots=artifact_roots, repo=root)


def reopen(
        result_path, *, trial_root, reference_scope_path, artifact_roots,
        repo=REPO):
    document, _raw = _load_exact(result_path)
    return validate_result(
        document, trial_root=trial_root,
        reference_scope_path=reference_scope_path,
        artifact_roots=artifact_roots, repo=repo)


def _artifact_roots(arguments):
    return {
        "anyonwiki": arguments.anyonwiki_root,
        "gannon_hoehn": arguments.gannon_hoehn_root,
        "kac": arguments.kac_root,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--run-real", action="store_true")
    mode.add_argument("--reopen", action="store_true")
    parser.add_argument("--trial-root", required=True)
    parser.add_argument("--reference-scope", required=True)
    parser.add_argument("--anyonwiki-root", required=True)
    parser.add_argument("--gannon-hoehn-root", required=True)
    parser.add_argument("--kac-root", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--repo", default=os.fspath(REPO))
    arguments = parser.parse_args(argv)
    roots = _artifact_roots(arguments)
    if arguments.run_real:
        result = run(
            trial_root=arguments.trial_root,
            reference_scope_path=arguments.reference_scope,
            artifact_roots=roots, output_path=arguments.output,
            repo=arguments.repo)
    else:
        result = reopen(
            arguments.output, trial_root=arguments.trial_root,
            reference_scope_path=arguments.reference_scope,
            artifact_roots=roots, repo=arguments.repo)
    print(CI.canonical_json({
        "result_id": result["result_id"],
        "summary": result["body"]["summary"],
    }))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
