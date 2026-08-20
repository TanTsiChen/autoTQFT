"""Focused adversarial checks for the pinned Kac native-profile candidate."""

import copy
import hashlib
import json
import os
import tempfile

import canonical_identity as CI
import external_record_native_claim_profile_kac as PRIMARY
import external_record_native_claim_profile_kac_independent as INDEPENDENT
import kac_backend as KAC_BACKEND
import source_universe_kac as UNIVERSE


def _must_fail(action):
    try:
        action()
    except (KeyError, OSError, TypeError, ValueError):
        return
    raise AssertionError("invalid Kac native candidate/replay was accepted")


def _required_path(name):
    value = os.environ.get(name)
    if not value or not os.path.isfile(value):
        raise SystemExit(
            "external_record_native_claim_profile_kac_test=SKIP missing " +
            name)
    return value


def _reseal(body, artifact_root, registry):
    return UNIVERSE.SOURCE.seal_source_universe(
        body, artifact_root=artifact_root, source_registry=registry)


def _temporary_capture_context(
        capture_path, universe, artifact_root, registry, replacements):
    """Reseal one temporary source-only context around replacement records."""
    capture = CI.loads_exact_json(open(
        capture_path, encoding="utf-8").read())
    by_id = {
        record["source_record_id"]: copy.deepcopy(record)
        for record in replacements
    }
    capture["records"] = [
        by_id.get(record["source_record_id"], record)
        for record in capture["records"]
    ]
    statuses = sorted({
        record["record_status"] for record in capture["records"]})
    capture["capture_summary"]["record_status_counts"] = {
        status: sum(
            record["record_status"] == status
            for record in capture["records"])
        for status in statuses
    }
    capture["capture_summary"]["capture_terminal"] = all(
        record["record_status"] == "SOURCE_CAPTURE_COMPLETE"
        for record in capture["records"])
    capture_raw = CI.canonical_bytes(capture)
    temporary_path = os.path.join(
        artifact_root, "kac_whole_call_failure_capture.json")
    with open(temporary_path, "wb") as handle:
        handle.write(capture_raw)

    changed_registry = copy.deepcopy(registry)
    snapshot = changed_registry["sources"]["kac"][
        "source_capture_snapshot"]
    snapshot["sha256"] = hashlib.sha256(capture_raw).hexdigest()
    snapshot["document_sha256"] = hashlib.sha256(
        CI.canonical_bytes(capture)).hexdigest()
    snapshot["capture_terminal"] = capture[
        "capture_summary"]["capture_terminal"]

    changed_body = copy.deepcopy(universe["body"])
    changed_body["snapshot"] = UNIVERSE.SOURCE.source_snapshot_from_registry(
        "kac", changed_registry)
    changed_body["source_items"][0]["byte_length"] = len(capture_raw)
    changed_body["source_items"][0]["sha256"] = hashlib.sha256(
        capture_raw).hexdigest()
    changed_universe = _reseal(
        changed_body, artifact_root, changed_registry)
    return temporary_path, changed_universe, changed_registry


def main():
    capture_path = _required_path("KAC_SOURCE_CAPTURE")
    validation_path = _required_path("KAC_VALIDATION_DERIVED")
    registry = json.load(open("sources/manifest.json", encoding="utf-8"))
    with tempfile.TemporaryDirectory() as artifact_root:
        universe = UNIVERSE.generate(
            capture_path, validation_path, artifact_root, registry)
        primary = PRIMARY.KacNativeClaimSession(
            universe, capture_path=capture_path, artifact_root=artifact_root,
            source_registry=registry)
        replay = INDEPENDENT.KacNativeClaimReplaySession(
            universe, capture_path=capture_path, artifact_root=artifact_root,
            source_registry=registry)
        supported = primary.supported_record_ids()
        assert supported == tuple(sorted(supported))
        assert len(supported) == len(set(supported)) == 426

        candidates = {}
        summaries = {}
        for wanted_depth in (
                "FULL_S_AND_FUSION_REQUESTED",
                "METADATA_ONLY_OUTSIDE_FULL_DATA_WINDOW"):
            record_id = next(
                row["record_id"] for row in universe["body"]["records"]
                if next(
                    source for source in replay._records.values()
                    if source["source_record_id"] == row["record_id"]
                )["capture_depth"] == wanted_depth)
            candidate = primary.build(record_id)
            summary = replay.replay(
                candidate.profile_raw, candidate.artifact_closure())
            candidates[wanted_depth] = candidate
            summaries[wanted_depth] = summary

        full = candidates["FULL_S_AND_FUSION_REQUESTED"]
        meta = candidates["METADATA_ONLY_OUTSIDE_FULL_DATA_WINDOW"]
        assert len(full.profile["body"]["items"]) == 11
        assert len(full.profile["body"]["raw_fields"]) == 9
        assert len(meta.profile["body"]["items"]) == 6
        assert len(meta.profile["body"]["raw_fields"]) == 4
        assert summaries["FULL_S_AND_FUSION_REQUESTED"][
            "all_source_field_occurrences_accounted_once"] is True
        assert summaries["METADATA_ONLY_OUTSIDE_FULL_DATA_WINDOW"][
            "all_present_raw_occurrences_assigned_once"] is True
        for summary in summaries.values():
            assert summary["finite_projection_is_capability_boundary"] is False
            assert all(
                value is False for key, value in summary.items()
                if key.endswith("authority_granted"))

        changed_profile = copy.deepcopy(full.profile)
        changed_profile["body"]["claim_boundaries"][
            "exact_category_mapping_authority"] = True
        _must_fail(lambda: replay.replay(
            CI.canonical_bytes(changed_profile), full.artifact_closure()))

        changed_artifacts = full.artifact_closure()
        raw_ref = full.profile["body"]["raw_fields"][0][
            "raw_field_artifact"]
        changed_artifacts[raw_ref["artifact_id"]] += b"\n"
        _must_fail(lambda: replay.replay(full.profile_raw, changed_artifacts))

        stale_registry = copy.deepcopy(registry)
        stale_registry["sources"]["kac"]["query_manifest"]["sha256"] = (
            "0" * 64)
        _must_fail(lambda: PRIMARY.KacNativeClaimSession(
            universe, capture_path=capture_path, artifact_root=artifact_root,
            source_registry=stale_registry))

        changed_body = copy.deepcopy(universe["body"])
        changed_item = changed_body["source_items"][0]
        changed_item["relative_path"] = "forged_capture.json"
        changed_item["byte_length"] += 17
        changed_item["sha256"] = "0" * 64
        changed_universe = _reseal(changed_body, artifact_root, registry)
        _must_fail(lambda: PRIMARY.KacNativeClaimSession(
            changed_universe, capture_path=capture_path,
            artifact_root=artifact_root, source_registry=registry))
        _must_fail(lambda: INDEPENDENT.KacNativeClaimReplaySession(
            changed_universe, capture_path=capture_path,
            artifact_root=artifact_root, source_registry=registry))

        changed_body = copy.deepcopy(universe["body"])
        changed_record = changed_body["records"][0]
        changed_record["source_locator"] = "forged999_999"
        level_assertion = next(
            row for row in changed_record["source_identity_assertions"]
            if row["field"] == "query.level")
        level_assertion["value"] = "999"
        changed_universe = _reseal(changed_body, artifact_root, registry)
        _must_fail(lambda: PRIMARY.KacNativeClaimSession(
            changed_universe, capture_path=capture_path,
            artifact_root=artifact_root, source_registry=registry))
        _must_fail(lambda: INDEPENDENT.KacNativeClaimReplaySession(
            changed_universe, capture_path=capture_path,
            artifact_root=artifact_root, source_registry=registry))

        binary_sha = registry["sources"]["kac"][
            "pristine_binary_sha256"]
        source_record = next(iter(replay._records.values()))
        for observation_key, include_full in (
                ("metadata_capture", False), ("full_capture", True)):
            failed = KAC_BACKEND.parse_source_output(
                None, include_full_data=include_full)
            failed["query"] = source_record["query"]
            failed["source_binary_sha256"] = binary_sha
            PRIMARY._validate_observation(
                source_record, observation_key, failed, binary_sha)
            INDEPENDENT._replay_observation(
                observation_key, failed, source_record["query"], binary_sha)

        full_source_record = next(
            row for row in replay._records.values()
            if row["capture_depth"] == "FULL_S_AND_FUSION_REQUESTED")
        full_query = full_source_record["query"]
        full_data_depth = full_source_record[
            "data_depth_window"]["max_primaries"]
        metadata = copy.deepcopy(
            full_source_record["observations"]["metadata_probe"])

        def full_call_fails(_kind, _rank, _level, include_full):
            if not include_full:
                return copy.deepcopy(metadata)
            observation = KAC_BACKEND.parse_source_output(
                None, include_full_data=True)
            observation["query"] = copy.deepcopy(full_query)
            observation["source_binary_sha256"] = binary_sha
            return observation

        failed_full_record = PRIMARY.KAC_CAPTURE._capture_record(
            full_call_fails, full_query["algebra_type"],
            full_query["lie_rank"], full_query["level"], full_data_depth)
        assert failed_full_record["canonical_observation"] == "full_capture"
        assert failed_full_record["repeat_query_consistency"] == (
            "REPEATED_QUERY_MISMATCH_UNRESOLVED")
        PRIMARY._validate_capture_record(failed_full_record, binary_sha)
        for observation_key, observation in failed_full_record[
                "observations"].items():
            INDEPENDENT._replay_observation(
                observation_key, observation, full_query, binary_sha)

        metadata_source_record = next(
            row for row in replay._records.values()
            if row["capture_depth"].startswith("METADATA_ONLY_"))
        metadata_query = metadata_source_record["query"]
        metadata_data_depth = metadata_source_record[
            "data_depth_window"]["max_primaries"]

        def metadata_call_fails(_kind, _rank, _level, include_full):
            assert include_full is False
            observation = KAC_BACKEND.parse_source_output(
                None, include_full_data=False)
            observation["query"] = copy.deepcopy(metadata_query)
            observation["source_binary_sha256"] = binary_sha
            return observation

        failed_metadata_record = PRIMARY.KAC_CAPTURE._capture_record(
            metadata_call_fails, metadata_query["algebra_type"],
            metadata_query["lie_rank"], metadata_query["level"],
            metadata_data_depth)
        assert failed_metadata_record["canonical_observation"] == (
            "metadata_capture")
        assert failed_metadata_record["n_primaries"] is None
        PRIMARY._validate_capture_record(failed_metadata_record, binary_sha)
        INDEPENDENT._replay_observation(
            "metadata_capture",
            failed_metadata_record["observations"]["metadata_capture"],
            metadata_query, binary_sha)

        (failed_capture_path, failed_universe,
         failed_registry) = _temporary_capture_context(
            capture_path, universe, artifact_root, registry,
            [failed_metadata_record, failed_full_record])
        failed_primary = PRIMARY.KacNativeClaimSession(
            failed_universe, capture_path=failed_capture_path,
            artifact_root=artifact_root, source_registry=failed_registry)
        failed_replay = INDEPENDENT.KacNativeClaimReplaySession(
            failed_universe, capture_path=failed_capture_path,
            artifact_root=artifact_root, source_registry=failed_registry)
        for failed_record, expected in (
                (failed_metadata_record, {
                    "observation_field_occurrence_count": 5,
                    "construction_metadata_occurrence_count": 1,
                    "native_item_count": 6,
                    "raw_field_count": 1,
                    "assertion_count": 0,
                }),
                (failed_full_record, {
                    "observation_field_occurrence_count": 10,
                    "construction_metadata_occurrence_count": 1,
                    "native_item_count": 11,
                    "raw_field_count": 4,
                    "assertion_count": 3,
                })):
            failed_candidate = failed_primary.build(
                failed_record["source_record_id"])
            failed_summary = failed_replay.replay(
                failed_candidate.profile_raw,
                failed_candidate.artifact_closure())
            assert all(
                failed_summary[key] == value
                for key, value in expected.items())
            assert failed_summary[
                "all_source_field_occurrences_accounted_once"] is True
            assert failed_summary[
                "all_present_raw_occurrences_assigned_once"] is True
            assert all(
                value is False for key, value in failed_summary.items()
                if key.endswith("authority_granted"))

        mixed_failure = copy.deepcopy(failed)
        mixed_failure["fields"]["header"] = {
            "state": "SOURCE_FIELD_ABSENT"}
        _must_fail(lambda: PRIMARY._validate_observation(
            source_record, "full_capture", mixed_failure, binary_sha))
        _must_fail(lambda: INDEPENDENT._replay_observation(
            "full_capture", mixed_failure, source_record["query"],
            binary_sha))
        _must_fail(lambda: primary.build("KAC:not-a-record"))

        mapping_record_id = summaries[
            "FULL_S_AND_FUSION_REQUESTED"]["source_record_id"]
        mapping_record = next(
            row for row in universe["body"]["records"]
            if row["record_id"] == mapping_record_id)
        mapping = next(
            row for row in mapping_record["comparison_mappings"]
            if row["mapping_kind"] == "exact_necessary_invariants")
        assert mapping["state"] == "AVAILABLE"
        mapping_path = os.path.join(
            artifact_root, *mapping["artifact"]["file"].split("/"))
        mapping_document = CI.loads_exact_json(open(
            mapping_path, encoding="utf-8").read())
        changed_mapping_body = copy.deepcopy(mapping_document["body"])
        old_central_charge = changed_mapping_body["invariants"][
            "central_charge_mod_8"]
        changed_mapping_body["invariants"]["central_charge_mod_8"] = (
            "1/1" if old_central_charge == "0/1" else "0/1")
        changed_mapping = UNIVERSE.SOURCE.seal_exact_reference_invariants(
            changed_mapping_body)
        changed_mapping_raw = CI.canonical_bytes(changed_mapping)
        with open(mapping_path, "wb") as handle:
            handle.write(changed_mapping_raw)

        changed_mapping_universe_body = copy.deepcopy(universe["body"])
        changed_mapping_record = next(
            row for row in changed_mapping_universe_body["records"]
            if row["record_id"] == mapping_record_id)
        changed_mapping_binding = next(
            row["artifact"]
            for row in changed_mapping_record["comparison_mappings"]
            if row["mapping_kind"] == "exact_necessary_invariants")
        changed_mapping_binding["byte_length"] = len(changed_mapping_raw)
        changed_mapping_binding["sha256"] = hashlib.sha256(
            changed_mapping_raw).hexdigest()
        changed_mapping_universe = _reseal(
            changed_mapping_universe_body, artifact_root, registry)
        changed_mapping_primary = PRIMARY.KacNativeClaimSession(
            changed_mapping_universe, capture_path=capture_path,
            artifact_root=artifact_root, source_registry=registry)
        changed_mapping_replay = INDEPENDENT.KacNativeClaimReplaySession(
            changed_mapping_universe, capture_path=capture_path,
            artifact_root=artifact_root, source_registry=registry)
        baseline_mapping_candidate = candidates[
            "FULL_S_AND_FUSION_REQUESTED"]
        changed_mapping_candidate = changed_mapping_primary.build(
            mapping_record_id)
        assert (
            changed_mapping_candidate.profile_raw ==
            baseline_mapping_candidate.profile_raw)
        assert (
            changed_mapping_candidate.artifact_closure() ==
            baseline_mapping_candidate.artifact_closure())
        changed_mapping_summary = changed_mapping_replay.replay(
            changed_mapping_candidate.profile_raw,
            changed_mapping_candidate.artifact_closure())
        assert all(
            value is False
            for key, value in changed_mapping_summary.items()
            if key.endswith("authority_granted"))

    print(
        "external_record_native_claim_profile_kac_test=PASS full/metadata "
        "field partition, independent transcript oracle, construction/query "
        "pins, universe/capture binding, end-to-end typed call-failure "
        "semantics, validation-derived non-authority, authority boundaries, "
        "and adversarial rejection controls")


if __name__ == "__main__":
    main()
