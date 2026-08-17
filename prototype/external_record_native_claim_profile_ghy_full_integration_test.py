"""Full streamed scientific integration for GHY native claim profiles.

This intentionally expensive test is a scientific-milestone test, not a
development-push test.  It keeps one primary and one independent session alive
per temporal lane, but never retains a batch of candidates or writes an
intermediate result.
"""

from collections import Counter
import hashlib
import json
import os
import tempfile
import time

import external_record_native_claim_profile_ghy as PRIMARY
import external_record_native_claim_profile_ghy_independent as INDEPENDENT
import source_universe_ghy_online as UNIVERSE


# Exact expectations for the currently pinned captures, never source-capability
# limits or search truncations.  A newly pinned capture must update these facts.
LEGACY_PROFILE_COUNT = 677
CURRENT_GLOBAL_PROFILE_COUNT = 1
CURRENT_MEMBERSHIP_PROFILE_COUNT = 656
TOTAL_PROFILE_COUNT = (
    LEGACY_PROFILE_COUNT
    + CURRENT_GLOBAL_PROFILE_COUNT
    + CURRENT_MEMBERSHIP_PROFILE_COUNT
)

# Mechanically observed scientific/integrity sentinels in the pinned legacy
# capture.  These guard lossless retention of known source states without
# fixing the complete implementation census or any candidate-closure digest.
LEGACY_SENTINEL_DETAIL_COUNTS = {
    "ghy-systematic-source-locator-endpoints-unavailable@v1-candidate": 21,
    "ghy-fusion-bracket-integrity-mismatch@v1-candidate": 8,
    "ghy-numeric-empty-token-integrity-residual@v1-candidate": 1,
    "ghy-mathematica-raw-key-normalization-residual@v1-candidate": 1,
    "ghy-rank-weight-cardinality-mismatch@v1-candidate": 1,
    "ghy-source-locator-primary-filename-id-mismatch@v1-candidate": 1,
}


def _assert_unique_raw_terminal_partition(profile):
    body = profile["body"]
    raw_ids = [row["raw_field_id"] for row in body["raw_fields"]]
    assert len(raw_ids) == len(set(raw_ids))
    references = Counter(
        raw_id
        for item in body["items"]
        for raw_id in item["raw_field_ids"]
    )
    assert references == Counter({raw_id: 1 for raw_id in raw_ids})
    assert body["item_accounting"][
        "all_bound_raw_fields_referenced"
    ] is True


def _assert_current_annex_boundary(candidate, profile):
    reference = profile["body"]["source_occurrence"]["source_record"]
    source_record = json.loads(candidate.artifact_bytes(
        reference["artifact_id"]
    ))
    assert source_record["annex_role"] == "VALIDATION_SUPPORT_ANNEX"
    assert source_record["external_union_membership_authority"] is False
    assert source_record["legacy_denominator_record_count"] == (
        LEGACY_PROFILE_COUNT
    )


def _empty_census():
    return {
        "item_kind": Counter(),
        "nonassertion_detail": Counter(),
    }


def _accumulate_census(census, profile):
    for item in profile["body"]["items"]:
        census["item_kind"][item["item_kind"]] += 1
        if "non_assertion" in item:
            census["nonassertion_detail"][
                item["non_assertion"]["detail_profile"]
            ] += 1


def _serializable_census(census):
    return {
        key: dict(sorted(counter.items()))
        for key, counter in sorted(census.items())
    }


def _framed_update(hasher, raw):
    assert isinstance(raw, bytes)
    hasher.update(len(raw).to_bytes(8, "big"))
    hasher.update(raw)


def _candidate_digest(candidate):
    hasher = hashlib.sha256()
    _framed_update(
        hasher, b"autotqft-ghy-native-candidate-closure@v1"
    )
    _framed_update(hasher, candidate.profile_raw)
    closure = candidate.artifact_closure()
    for artifact_id in sorted(closure):
        _framed_update(hasher, artifact_id.encode("utf-8"))
        _framed_update(hasher, closure[artifact_id])
    return hasher.digest()


def _ordered_accumulator(domain):
    hasher = hashlib.sha256()
    _framed_update(
        hasher, b"autotqft-ghy-native-ordered-aggregate@v1"
    )
    _framed_update(hasher, domain.encode("utf-8"))
    return hasher


def _accumulate_digest(hasher, logical_key, candidate_digest):
    _framed_update(hasher, logical_key.encode("utf-8"))
    _framed_update(hasher, candidate_digest)


def _consume_candidate(
        candidate, replayed_profile, *, logical_key, lane_census,
        overall_census, digest_accumulators, current_annex):
    assert replayed_profile == candidate.profile
    _assert_unique_raw_terminal_partition(replayed_profile)
    if current_annex:
        _assert_current_annex_boundary(candidate, replayed_profile)
    _accumulate_census(lane_census, replayed_profile)
    _accumulate_census(overall_census, replayed_profile)
    digest = _candidate_digest(candidate)
    for accumulator in digest_accumulators:
        _accumulate_digest(accumulator, logical_key, digest)


def _load_roots_and_registry():
    legacy_root = os.path.realpath(os.environ["GANNONHOEHN_DIR"])
    current_root = os.path.realpath(os.environ.get(
        "GANNONHOEHN_CURRENT_SEMANTIC_SUPPORT_DIR",
        os.path.join(
            os.path.dirname(legacy_root),
            "gannon-hoehn-current-semantic-support-v1-20260817",
        ),
    ))
    assert os.path.isdir(legacy_root)
    assert os.path.isdir(current_root)
    with open(
            UNIVERSE.SOURCE.SOURCE_REGISTRY_PATH,
            encoding="utf-8") as stream:
        registry = json.load(stream)
    return legacy_root, current_root, registry


def main():
    total_started = time.perf_counter()
    legacy_root, current_root, registry = _load_roots_and_registry()

    censuses = {
        "legacy": _empty_census(),
        "current_global": _empty_census(),
        "current_membership": _empty_census(),
        "overall": _empty_census(),
    }
    digests = {
        "legacy": _ordered_accumulator("legacy"),
        "current_global": _ordered_accumulator("current/global"),
        "current_membership": _ordered_accumulator("current/membership"),
        "current_combined": _ordered_accumulator("current/combined"),
        "overall": _ordered_accumulator("overall"),
    }
    wall_time = {}

    with tempfile.TemporaryDirectory() as artifact_root:
        universe_started = time.perf_counter()
        universe = UNIVERSE.generate(legacy_root, artifact_root, registry)
        wall_time["source_universe_seconds"] = (
            time.perf_counter() - universe_started
        )

        legacy_started = time.perf_counter()
        legacy_primary = PRIMARY.GHYNativeClaimSession(
            universe,
            legacy_capture_root=legacy_root,
            artifact_root=artifact_root,
            source_registry=registry,
        )
        legacy_independent = INDEPENDENT.GHYIndependentReplaySession(
            universe,
            legacy_capture_root=legacy_root,
            artifact_root=artifact_root,
            source_registry=registry,
        )
        assert legacy_primary.projection == legacy_independent.projection
        legacy_ids = tuple(sorted(legacy_primary.supported_record_ids()))
        assert legacy_ids == legacy_independent.supported_record_ids()
        assert len(legacy_ids) == LEGACY_PROFILE_COUNT

        for record_id in legacy_ids:
            candidate = legacy_primary.build(record_id)
            replayed = legacy_independent.replay(record_id, candidate)
            _consume_candidate(
                candidate,
                replayed,
                logical_key=record_id,
                lane_census=censuses["legacy"],
                overall_census=censuses["overall"],
                digest_accumulators=(
                    digests["legacy"], digests["overall"]
                ),
                current_annex=False,
            )
            del replayed, candidate

        wall_time["legacy_seconds"] = time.perf_counter() - legacy_started
        del legacy_independent, legacy_primary, legacy_ids

        current_setup_started = time.perf_counter()
        current_primary = PRIMARY.GHYCurrentSupportSession(
            universe,
            legacy_capture_root=legacy_root,
            artifact_root=artifact_root,
            source_registry=registry,
            current_semantic_support_root=current_root,
        )
        current_independent = (
            INDEPENDENT.GHYCurrentSupportIndependentReplaySession(
                universe,
                legacy_capture_root=legacy_root,
                artifact_root=artifact_root,
                source_registry=registry,
                current_semantic_support_root=current_root,
            )
        )
        wall_time["current_session_setup_seconds"] = (
            time.perf_counter() - current_setup_started
        )
        assert current_primary.projection == current_independent.projection
        current_projection = current_primary.projection["body"]
        assert current_projection["annex_role"] == (
            "VALIDATION_SUPPORT_ANNEX"
        )
        assert current_projection[
            "external_union_membership_authority"
        ] is False
        assert current_projection["legacy_denominator_record_count"] == (
            LEGACY_PROFILE_COUNT
        )

        locators = tuple(sorted(
            current_primary.current_membership_locators()
        ))
        assert locators == current_independent.current_membership_locators()
        assert len(locators) == CURRENT_MEMBERSHIP_PROFILE_COUNT

        current_global_started = time.perf_counter()
        candidate = current_primary.build_current_global()
        replayed = current_independent.replay_current_global(candidate)
        _consume_candidate(
            candidate,
            replayed,
            logical_key="current/global",
            lane_census=censuses["current_global"],
            overall_census=censuses["overall"],
            digest_accumulators=(
                digests["current_global"],
                digests["current_combined"],
                digests["overall"],
            ),
            current_annex=True,
        )
        del replayed, candidate
        wall_time["current_global_seconds"] = (
            time.perf_counter() - current_global_started
        )

        current_membership_started = time.perf_counter()
        for locator in locators:
            candidate = current_primary.build_current_membership(locator)
            replayed = current_independent.replay_current_membership(
                locator, candidate
            )
            _consume_candidate(
                candidate,
                replayed,
                logical_key="current/membership/" + locator,
                lane_census=censuses["current_membership"],
                overall_census=censuses["overall"],
                digest_accumulators=(
                    digests["current_membership"],
                    digests["current_combined"],
                    digests["overall"],
                ),
                current_annex=True,
            )
            del replayed, candidate

        wall_time["current_membership_seconds"] = (
            time.perf_counter() - current_membership_started
        )
        del current_independent, current_primary, locators

    wall_time["total_seconds"] = time.perf_counter() - total_started
    profile_counts = {
        "legacy": LEGACY_PROFILE_COUNT,
        "current_global": CURRENT_GLOBAL_PROFILE_COUNT,
        "current_membership": CURRENT_MEMBERSHIP_PROFILE_COUNT,
        "current_combined": (
            CURRENT_GLOBAL_PROFILE_COUNT + CURRENT_MEMBERSHIP_PROFILE_COUNT
        ),
        "overall": TOTAL_PROFILE_COUNT,
    }
    assert profile_counts == {
        "legacy": 677,
        "current_global": 1,
        "current_membership": 656,
        "current_combined": 657,
        "overall": 1334,
    }
    legacy_details = censuses["legacy"]["nonassertion_detail"]
    for detail, expected_count in LEGACY_SENTINEL_DETAIL_COUNTS.items():
        assert legacy_details[detail] == expected_count

    summary = {
        "schema": "ghy-full-streamed-scientific-integration-result@v1",
        "profile_counts": profile_counts,
        "census": {
            key: _serializable_census(value)
            for key, value in sorted(censuses.items())
        },
        "ordered_aggregate_sha256": {
            key: value.hexdigest()
            for key, value in sorted(digests.items())
        },
        "wall_time_seconds": wall_time,
        "execution_contract": {
            "build_many_used": False,
            "persistent_candidate_or_summary_intermediate_files_written": False,
            "temporary_source_universe_artifacts_written_and_cleaned": True,
            "operational_time_or_memory_limit_applied": False,
            "profile_lifetime": "STREAM_ONE_REPLAY_VALIDATE_RELEASE",
        },
    }
    print(json.dumps(summary, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
