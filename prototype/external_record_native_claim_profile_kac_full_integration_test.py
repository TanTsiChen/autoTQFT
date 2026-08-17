"""Stream the complete pinned 426-record Kac native-profile candidate.

This scientific-milestone harness reconstructs the Kac source universe, then
streams one primary profile and one independent transcript/source replay for
each query occurrence.  Candidates are not retained as a batch.  The pinned
130/296 depth split is a regression fact for this query manifest, never a Kac
capability bound or a product/category-search limit.
"""

from collections import Counter
import hashlib
import json
import os
import tempfile
import time

import external_record_native_claim_profile_kac as PRIMARY
import external_record_native_claim_profile_kac_independent as INDEPENDENT
import source_universe_kac as UNIVERSE


PINNED_RECORD_COUNT = 426
PINNED_DEPTH_COUNTS = {
    "FULL_S_AND_FUSION_REQUESTED": 130,
    "METADATA_ONLY_OUTSIDE_FULL_DATA_WINDOW": 296,
}


def _required_path(name):
    value = os.environ.get(name)
    if not value or not os.path.isfile(value):
        raise SystemExit(
            "external_record_native_claim_profile_kac_full_integration_test="
            "SKIP missing " + name)
    return value


def _framed(hasher, raw):
    hasher.update(len(raw).to_bytes(8, "big"))
    hasher.update(raw)


def main():
    started = time.monotonic()
    capture_path = _required_path("KAC_SOURCE_CAPTURE")
    validation_path = _required_path("KAC_VALIDATION_DERIVED")
    registry = json.load(open("sources/manifest.json", encoding="utf-8"))
    with tempfile.TemporaryDirectory() as artifact_root:
        universe = UNIVERSE.generate(
            capture_path, validation_path, artifact_root, registry)
        primary = PRIMARY.KacNativeClaimSession(
            universe, capture_path=capture_path, artifact_root=artifact_root,
            source_registry=registry)
        oracle = INDEPENDENT.KacNativeClaimReplaySession(
            universe, capture_path=capture_path, artifact_root=artifact_root,
            source_registry=registry)
        record_ids = primary.supported_record_ids()
        assert record_ids == tuple(sorted(record_ids))
        assert len(record_ids) == len(set(record_ids)) == PINNED_RECORD_COUNT
        assert set(record_ids) == {
            row["record_id"] for row in universe["body"]["records"]}

        depths = Counter()
        item_counts = Counter()
        raw_counts = Counter()
        occurrence_ids = set()
        profile_ids = set()
        aggregate = hashlib.sha256()
        _framed(aggregate, b"autotqft-kac-native-426-stream@v1")
        for record_id in record_ids:
            candidate = primary.build(record_id)
            profile = candidate.profile
            closure = candidate.artifact_closure()
            summary = oracle.replay(candidate.profile_raw, closure)
            assert summary["source_record_id"] == record_id
            assert summary["all_source_field_occurrences_accounted_once"] is True
            assert summary["all_present_raw_occurrences_assigned_once"] is True
            assert summary["finite_projection_is_capability_boundary"] is False
            assert all(
                value is False for key, value in summary.items()
                if key.endswith("authority_granted"))
            assert profile["body"]["claim_boundaries"]
            assert all(
                value is False
                for value in profile["body"]["claim_boundaries"].values())

            depths[summary["capture_depth"]] += 1
            item_counts[summary["capture_depth"]] += len(
                profile["body"]["items"])
            raw_counts[summary["capture_depth"]] += len(
                profile["body"]["raw_fields"])
            occurrence_id = profile["body"]["source_occurrence"][
                "source_occurrence_id"]
            assert occurrence_id not in occurrence_ids
            assert profile["profile_id"] not in profile_ids
            occurrence_ids.add(occurrence_id)
            profile_ids.add(profile["profile_id"])
            _framed(aggregate, record_id.encode("utf-8"))
            _framed(aggregate, candidate.profile_raw)
            for artifact_id in sorted(closure):
                _framed(aggregate, artifact_id.encode("utf-8"))
                _framed(aggregate, closure[artifact_id])

        assert depths == Counter(PINNED_DEPTH_COUNTS)
        assert item_counts == Counter({
            "FULL_S_AND_FUSION_REQUESTED": 130 * 11,
            "METADATA_ONLY_OUTSIDE_FULL_DATA_WINDOW": 296 * 6,
        })
        assert raw_counts == Counter({
            "FULL_S_AND_FUSION_REQUESTED": 130 * 9,
            "METADATA_ONLY_OUTSIDE_FULL_DATA_WINDOW": 296 * 4,
        })

    print(
        "external_record_native_claim_profile_kac_full_integration_test=PASS "
        "records=426 full=130 metadata=296 streamed=true aggregate_sha256=%s "
        "elapsed_seconds=%.3f capability_boundary=false authorities=false" % (
            aggregate.hexdigest(), time.monotonic() - started))


if __name__ == "__main__":
    main()
