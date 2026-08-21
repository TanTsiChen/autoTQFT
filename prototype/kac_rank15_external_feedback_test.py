#!/usr/bin/env python3
"""Cheap structural and adversarial checks for the Kac rank-15 scaffold."""

from __future__ import annotations

import copy
import inspect
import json
from pathlib import Path
import tempfile

import kac_rank15_external_feedback as FEEDBACK


class _Probe:
    def __init__(self, offset=0):
        self.tick = offset

    def snapshot(self):
        self.tick += 1
        return self.tick * 100, self.tick * 10, 1000 + self.tick


def _tiny_subject():
    return {
        "labels": ["1", "x"],
        "unit": "1",
        "N": [
            ["1", "1", "1", 1],
            ["1", "x", "x", 1],
            ["x", "1", "x", 1],
            ["x", "x", "1", 1],
            ["x", "x", "x", 1],
        ],
        "zero_coefficients_implicit": True,
    }


def _source_worker(record, telemetry):
    telemetry.observe("PRIMARY_SOURCE_PROFILE_BUILD", lambda: None)
    telemetry.observe("INDEPENDENT_SOURCE_PROFILE_REPLAY", lambda: None)
    subject = telemetry.observe("EXACT_N_DERIVATION", _tiny_subject)
    return {
        "subject": subject,
        "summary": {
            "source_record_sha256": record["source_record_sha256"],
            "source_fusion_field_sha256":
                record["source_fusion_field_sha256"],
            "exact_subject_sha256": record["exact_subject_sha256"],
        },
    }


def _validity(subject):
    assert subject == _tiny_subject()
    return {
        "n_validity_outcome": "PROVED_VALID",
        "logical_n_id": "test-only-logical-n-id",
    }


def _canonical(subject):
    assert subject == _tiny_subject()
    return {
        "canonicalization_route": FEEDBACK.CANONICAL_ROUTE,
        "canonical_payload_sha256": "c" * 64,
        "canonical_automorphism_order": 1,
        "canonicalization_proposal_only": True,
        "category_equivalence_authority": False,
    }


def _fibre(left, right):
    diagonal = left["record_id"] == right["record_id"]
    return {
        "mapping_count": 1 if diagonal else 0,
        "primary_enumerated_candidate_bijection_count": 1,
        "independent_enumerated_candidate_bijection_count": 1,
        "primary_independent_exact_fibre_equal": True,
    }


def _run(offset=0):
    return FEEDBACK._run_full_cohort_for_test(
        source_worker=_source_worker,
        validity_worker=_validity,
        canonical_worker=_canonical,
        fibre_worker=_fibre,
        telemetry_probe=_Probe(offset))


def _must_fail(action, label):
    try:
        action()
    except (ValueError, RuntimeError, TypeError):
        return
    raise AssertionError("Kac rank-15 scaffold accepted " + label)


def _assert_public_route_swap_rejected(owner, attribute, sessions=None):
    original = getattr(owner, attribute)
    entered = []
    if sessions is None:
        sessions = (object(), object())

    def forged(*args, **kwargs):
        entered.append((args, kwargs))
        return {}

    setattr(owner, attribute, forged)
    try:
        _must_fail(
            lambda: FEEDBACK.run_full_cohort(
                primary_session=sessions[0], independent_session=sessions[1],
                telemetry_probe=_Probe()),
            "a one-point production-route swap of " + attribute)
        assert entered == [], attribute
    finally:
        setattr(owner, attribute, original)


def _selection_valid_session_shells(manifest):
    source = FEEDBACK._source_registry_binding(manifest)
    records = {}
    for row in manifest["body"]["cohort"]["records"]:
        records[row["record_id"]] = {
            "n_primaries": 15,
            "capture_depth": "FULL_S_AND_FUSION_REQUESTED",
            "canonical_observation": "full_capture",
            "observations": {
                "full_capture": {
                    "fields": {
                        "fusion": {"state": "SOURCE_PRESENT_PARSED"},
                    },
                },
            },
        }
    binding = manifest["body"]["source_binding"]
    primary = object.__new__(
        FEEDBACK.SOURCE_PRIMARY.KacNativeClaimSession)
    primary._capture_records = records
    primary._source_pin = source
    primary._universe = {
        "universe_id": binding["source_universe_id"],
        "body": {
            "universe_definition_id": binding[
                "source_universe_definition_id"],
        },
    }
    independent = object.__new__(
        FEEDBACK.SOURCE_INDEPENDENT.KacNativeClaimReplaySession)
    independent._records = {record_id: {} for record_id in records}
    independent._source = source
    FEEDBACK._validate_live_selection(primary, independent, manifest)
    return primary, independent


def _write_reminted(document):
    document["manifest_id"] = FEEDBACK.manifest_identity(document["body"])
    temporary = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", suffix=".json", delete=False)
    try:
        json.dump(document, temporary, sort_keys=True, separators=(",", ":"))
        temporary.close()
        return Path(temporary.name)
    except BaseException:
        temporary.close()
        Path(temporary.name).unlink(missing_ok=True)
        raise


def _remint_run(result):
    result["run_id"] = FEEDBACK._run_identity(result["body"])
    return result


def main():
    signature = inspect.signature(FEEDBACK.run_full_cohort)
    assert set(signature.parameters) == {
        "primary_session", "independent_session", "telemetry_probe"}
    assert all(name not in signature.parameters for name in (
        "source_worker", "validity_worker", "canonical_worker",
        "fibre_worker", "record_ids", "timeout", "ram_cap", "rank_cap",
        "mapping_cap"))

    for owner, attribute in (
            (FEEDBACK, "_run_impl"),
            (FEEDBACK, "load_manifest"),
            (FEEDBACK, "_Telemetry"),
            (FEEDBACK._Telemetry, "observe"),
            (FEEDBACK, "_assemble_run"),
            (FEEDBACK, "validate_run_result"),
            (FEEDBACK, "_validate_live_selection"),
            (FEEDBACK, "_source_registry_binding"),
            (FEEDBACK, "_selection_predicate"),
            (FEEDBACK, "_record_ids"),
            (FEEDBACK, "_ProductionSourceWorker"),
            (FEEDBACK._ProductionSourceWorker, "__init__"),
            (FEEDBACK._ProductionSourceWorker, "__call__"),
            (FEEDBACK, "_source_subject"),
            (FEEDBACK.SOURCE_PRIMARY, "KacNativeClaimSession"),
            (FEEDBACK.SOURCE_INDEPENDENT,
             "KacNativeClaimReplaySession"),
            (FEEDBACK.SOURCE_PRIMARY.KacNativeClaimSession,
             "supported_record_ids"),
            (FEEDBACK.SOURCE_PRIMARY.KacNativeClaimSession, "build"),
            (FEEDBACK.SOURCE_INDEPENDENT.KacNativeClaimReplaySession,
             "replay"),
            (FEEDBACK, "_run_n_validity"),
            (FEEDBACK, "_logical_n"),
            (FEEDBACK.N_ARTIFACT, "decode_n_blob"),
            (FEEDBACK.CANONICAL_INTEGRATION,
             "build_n_validity_admission"),
            (FEEDBACK.CANONICAL_INTEGRATION,
             "replay_n_validity_admission"),
            (FEEDBACK, "_run_canonicalization"),
            (FEEDBACK.CANONICAL, "build_certificate_bundle"),
            (FEEDBACK.CANONICAL, "validate_certificate_bundle"),
            (FEEDBACK, "_run_fibre"),
            (FEEDBACK.FIBRE, "enumerate_complete_fibre"),
            (FEEDBACK, "_PRODUCTION_RUN_IMPL"),
            (FEEDBACK, "_PRODUCTION_EXECUTE_CORE"),
            (FEEDBACK, "_PRODUCTION_ASSEMBLE_RUN"),
            (FEEDBACK, "_PRODUCTION_VALIDATE_RUN_RESULT"),
            (FEEDBACK, "_PRODUCTION_N_VALIDITY"),
            (FEEDBACK, "_PRODUCTION_CANONICALIZATION"),
            (FEEDBACK, "_PRODUCTION_FIBRE")):
        _assert_public_route_swap_rejected(owner, attribute)

    manifest = FEEDBACK.load_manifest()
    selection_valid_sessions = _selection_valid_session_shells(manifest)
    _assert_public_route_swap_rejected(
        FEEDBACK, "_execute_core", selection_valid_sessions)
    cohort = manifest["body"]["cohort"]
    records = cohort["records"]
    totals = cohort["totals"]
    assert len(records) == 11
    assert totals == {
        "record_count": 11,
        "triangular_pair_row_count": 1320,
        "triangular_nonzero_term_count": 4340,
        "triangular_multiplicity_sum": 5548,
        "ordered_nonzero_n_row_count": 7948,
        "ordered_n_multiplicity_sum": 10137,
        "canonicalization_count": 11,
        "ordered_pair_comparison_count": 121,
    }
    a1 = next(row for row in records
              if row["stress_roles"] == ["A1_LEVEL14_SOURCE_BRIDGE"])
    e8 = next(row for row in records
              if row["stress_roles"] == ["DENSE_MULTIPLICITY_EIGHT"])
    assert (a1["algebra_type"], a1["lie_rank"], a1["level"]) == (
        "A", 1, 14)
    assert (e8["algebra_type"], e8["lie_rank"], e8["level"]) == (
        "E", 8, 5)
    assert e8["maximum_fusion_multiplicity"] == 8
    assert cohort["selection_scope"][
        "finite_query_projection_is_kac_capability_boundary"] is False
    assert cohort["selection_scope"][
        "source_universe_completeness_authority"] is False
    contract = manifest["body"]["execution_contract"]
    assert contract["arbitrary_subset_allowed"] is False
    assert contract[
        "all_ordered_record_pairs_including_diagonal_required"] is True
    assert contract["n_or_profile_match_is_category_equivalence"] is False
    assert contract[
        "timeout_rank_map_count_or_ram_scientific_cap_applied"] is False

    result = _run()
    body = result["body"]
    assert body["execution_provenance"] == (
        "process_local_live_route_not_independently_replayable")
    assert body["source_pin_join_evidence_persisted"] is False
    assert body["durable_replay_authority"] is False
    assert body["execution_provenance_authority"] is False
    assert "source_universe_id" not in body
    assert "execution_route" not in body
    assert len(body["record_results"]) == 11
    assert len(body["ordered_pair_results"]) == 121
    assert [row["pair_ordinal"] for row in body[
        "ordered_pair_results"]] == list(range(1, 122))
    expected_pairs = [
        (left["record_id"], right["record_id"])
        for left in records for right in records]
    assert [
        (row["source_record_id"], row["target_record_id"])
        for row in body["ordered_pair_results"]] == expected_pairs
    assert body["counters"]["based_ring_isomorphic_pair_count"] == 11
    assert body["counters"]["based_ring_nonisomorphic_pair_count"] == 110
    assert all(
        row["category_equivalence_authority"] is False and
        row["n_or_profile_match_is_category_equivalence"] is False
        for row in body["ordered_pair_results"])
    assert all(value is False
               for value in body["authority_boundaries"].values())
    assert {
        row["stage"]: row["call_count"]
        for row in body["telemetry"]["stages"]
    } == FEEDBACK._expected_stage_calls(11)

    second = _run(offset=1000)
    assert result["run_id"] != second["run_id"]
    assert FEEDBACK.verdict_inert_projection(result) == (
        FEEDBACK.verdict_inert_projection(second))

    telemetry_changed = copy.deepcopy(result)
    telemetry_changed["body"]["telemetry"]["stages"][0][
        "wall_nanoseconds_observed"] += 1
    _remint_run(telemetry_changed)
    FEEDBACK.validate_run_result(telemetry_changed)
    assert telemetry_changed["run_id"] != result["run_id"]
    assert FEEDBACK.verdict_inert_projection(telemetry_changed) == (
        FEEDBACK.verdict_inert_projection(result))

    operational_counter_changed = copy.deepcopy(result)
    operational_counter_changed["body"]["counters"][
        "primary_candidate_bijection_count"] += 10
    _remint_run(operational_counter_changed)
    FEEDBACK.validate_run_result(operational_counter_changed)
    assert FEEDBACK.verdict_inert_projection(
        operational_counter_changed) == FEEDBACK.verdict_inert_projection(
            result)

    _must_fail(
        lambda: FEEDBACK.run_full_cohort(
            primary_session=object(), independent_session=object(),
            telemetry_probe=_Probe()),
        "fake production sessions")

    missing = copy.deepcopy(manifest)
    missing["body"]["cohort"]["records"].pop()
    missing_path = _write_reminted(missing)
    try:
        _must_fail(
            lambda: FEEDBACK.load_manifest(missing_path),
            "a reminted ten-record denominator")
    finally:
        missing_path.unlink(missing_ok=True)

    no_a1 = copy.deepcopy(manifest)
    no_a1["body"]["cohort"]["records"][0]["stress_roles"] = []
    no_a1_path = _write_reminted(no_a1)
    try:
        _must_fail(
            lambda: FEEDBACK.load_manifest(no_a1_path),
            "a reminted cohort without the A1_14 bridge")
    finally:
        no_a1_path.unlink(missing_ok=True)

    weakened_e8 = copy.deepcopy(manifest)
    weakened_e8["body"]["cohort"]["records"][-1][
        "maximum_fusion_multiplicity"] = 7
    weakened_e8_path = _write_reminted(weakened_e8)
    try:
        _must_fail(
            lambda: FEEDBACK.load_manifest(weakened_e8_path),
            "a reminted cohort that drops multiplicity eight")
    finally:
        weakened_e8_path.unlink(missing_ok=True)

    capped = copy.deepcopy(manifest)
    capped["body"]["execution_contract"][
        "timeout_rank_map_count_or_ram_scientific_cap_applied"] = True
    capped_path = _write_reminted(capped)
    try:
        _must_fail(
            lambda: FEEDBACK.load_manifest(capped_path),
            "a reminted scientifically capped workload")
    finally:
        capped_path.unlink(missing_ok=True)

    dropped_pair = copy.deepcopy(result)
    dropped_pair["body"]["ordered_pair_results"].pop()
    _remint_run(dropped_pair)
    _must_fail(
        lambda: FEEDBACK.validate_run_result(dropped_pair),
        "a truncated all-pairs denominator")

    forged_equivalence = copy.deepcopy(result)
    forged_equivalence["body"]["ordered_pair_results"][0][
        "category_equivalence_authority"] = True
    _remint_run(forged_equivalence)
    _must_fail(
        lambda: FEEDBACK.validate_run_result(forged_equivalence),
        "a based-ring match promoted to category equivalence")

    forged_outcome = copy.deepcopy(result)
    forged_outcome["body"]["ordered_pair_results"][0]["outcome"] = (
        "BASED_RING_NONISOMORPHIC")
    _remint_run(forged_outcome)
    _must_fail(
        lambda: FEEDBACK.validate_run_result(forged_outcome),
        "an outcome inconsistent with its exact mapping count")

    forged_counter = copy.deepcopy(result)
    forged_counter["body"]["counters"][
        "ordered_pair_comparison_count"] = 120
    _remint_run(forged_counter)
    _must_fail(
        lambda: FEEDBACK.validate_run_result(forged_counter),
        "a shrunk all-pairs counter")

    upgraded_route = copy.deepcopy(result)
    upgraded_route["body"]["execution_provenance"] = (
        "PRODUCTION_DURABLE_EXACT_ROUTE")
    _remint_run(upgraded_route)
    _must_fail(
        lambda: FEEDBACK.validate_run_result(upgraded_route),
        "a reminted test result upgraded to production provenance")

    forged_universe = copy.deepcopy(result)
    forged_universe["body"]["source_universe_id"] = "FORGED"
    _remint_run(forged_universe)
    _must_fail(
        lambda: FEEDBACK.validate_run_result(forged_universe),
        "an arbitrary persisted source-universe self-claim")

    print("Kac rank-15 external feedback scaffold: PASS")


if __name__ == "__main__":
    main()
