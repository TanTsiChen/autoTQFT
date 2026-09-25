"""Full streamed integration for all current AnyonWiki native-claim records.

This intentionally expensive harness is a scientific-milestone test, not a
development-push test.  It reconstructs the complete pinned source universe,
then streams all 2,745 records through one primary build
and one independently implemented replay per source-local occurrence.  It
never builds or retains a candidate batch.

Passing this harness checks only the adapter-defined projection (including the
exact integer fusion tensor but not yet every ring-detail scientific field)
and its raw-occurrence accounting.  It grants no source-correctness, native-profile
reproduction, exact-category-mapping, external-union, writer, or product
authority.  Aggregate categorification occurrences remain distinct from the
listed channel, and their finite-decimal data remain source tokens rather
than source-exact algebraic values or source-correctness evidence.
"""

from collections import Counter
import json
import os
import tempfile
import time

from autotqft.evidence import exact_json as CI
import external_record_native_claim_profile_anyonwiki as PRIMARY
import external_record_native_claim_profile_anyonwiki_independent as INDEPENDENT
import source_universe_anyonwiki as UNIVERSE
import source_universe_anyonwiki_independent as UNIVERSE_INDEPENDENT


# Exact facts about the currently pinned snapshot.  They are regression
# expectations for this source version, never source-capability bounds,
# category-search truncations, or permanent scientific limits.
PINNED_SOURCE_ITEM_COUNT = 5393
PINNED_SOURCE_RECORD_COUNTS = {
    "based_ring": 353,
    "listed_category": 989,
    "modular_data": 410,
    "aggregate_category": 993,
}
ADAPTER_PROFILE_COUNTS = {
    "aggregate_category": 993,
    "based_ring": 353,
    "listed_category": 989,
    "modular_data": 410,
}
TOTAL_SOURCE_RECORD_COUNT = sum(PINNED_SOURCE_RECORD_COUNTS.values())
TOTAL_ADAPTER_PROFILE_COUNT = sum(ADAPTER_PROFILE_COUNTS.values())
PINNED_INDEPENDENT_UNIVERSE_SUMMARY = {
    "source_item_count": 5393,
    "source_record_count": 2745,
    "based_ring_record_count": 353,
    "modular_data_record_count": 410,
    "listed_categorification_record_count": 989,
    "aggregate_categorification_record_count": 993,
    "shared_categorification_locator_count": 723,
    "listed_only_categorification_locator_count": 266,
    "aggregate_only_categorification_locator_count": 270,
}

_LANE_ORDER = (
    "aggregate_category", "based_ring", "listed_category", "modular_data")
_EXPECTED_SEMANTIC_SCOPE = {
    "aggregate_category": (
        "aggregate_category_numeric_solution_occurrence"),
    "based_ring": (
        "ring_status_and_exact_fusion_tensor_detail_science_pending"),
    "listed_category": (
        "listed_category_existence_and_positive_properties_only"),
    "modular_data": "fusion_ring_associated_s_t_row_only",
}


def _source_record_channel(record):
    record_id = record["record_id"]
    kind = record["record_kind"]
    if record_id.startswith("anyonwiki:based-ring:"):
        assert kind == "based_ring_record"
        return "based_ring"
    if record_id.startswith("anyonwiki:listed-categorification:"):
        assert kind == "categorification_record"
        return "listed_category"
    if record_id.startswith("anyonwiki:modular-data:"):
        assert kind == "modular_data_record"
        return "modular_data"
    if record_id.startswith("anyonwiki:aggregate-categorification:"):
        assert kind == "categorification_record"
        return "aggregate_category"
    raise AssertionError("pinned AnyonWiki universe has an unknown record channel")


def _assert_pinned_universe_scope(universe):
    body = universe["body"]
    enumeration = body["enumeration"]
    records = body["records"]
    source_items = body["source_items"]
    assert body["source_id"] == "anyonwiki"
    assert body["universe_definition_id"] == (
        UNIVERSE.UNIVERSE_DEFINITION_ID)
    assert enumeration["entire_pinned_snapshot"] is True
    assert enumeration["source_item_accounting_complete"] is True
    assert enumeration["source_local_record_identity_preserved"] is True
    assert enumeration["deduplicated_before_accounting"] is False
    assert enumeration["source_item_count"] == PINNED_SOURCE_ITEM_COUNT
    assert enumeration["source_record_count"] == TOTAL_SOURCE_RECORD_COUNT
    assert len(source_items) == PINNED_SOURCE_ITEM_COUNT
    assert len(records) == TOTAL_SOURCE_RECORD_COUNT

    channel_by_record_id = {}
    counts = Counter()
    for record in records:
        record_id = record["record_id"]
        assert record_id not in channel_by_record_id
        channel = _source_record_channel(record)
        channel_by_record_id[record_id] = channel
        counts[channel] += 1
    assert counts == Counter(PINNED_SOURCE_RECORD_COUNTS)
    return channel_by_record_id, counts


def _assert_adapter_scope(supported_ids, channel_by_record_id):
    assert supported_ids == tuple(sorted(supported_ids))
    assert len(supported_ids) == len(set(supported_ids))
    assert set(supported_ids).issubset(channel_by_record_id)
    counts = Counter(channel_by_record_id[value] for value in supported_ids)
    assert counts == Counter(ADAPTER_PROFILE_COUNTS)

    supported = set(supported_ids)
    unsupported_counts = Counter(
        channel for record_id, channel in channel_by_record_id.items()
        if record_id not in supported)
    assert unsupported_counts == Counter()
    return counts, unsupported_counts


def _empty_census():
    return {key: Counter() for key in (
        "semantic_scope", "ring_status", "listed_property", "numeric_payload",
        "assertion", "absence", "metadata")}


def _accumulate_census(census, profile, lane):
    p = profile["projection"]
    census["semantic_scope"][p["semantic_scope"]] += 1
    if lane == "based_ring":
        census["assertion"]["exact_integer_N"] += 1
        for field in p["fields"]:
            token, column = field["token"], field["column"]
            assert field["source_assertion"] is {"T": True, "F": False, "": None}[token]
            census["ring_status"][column + "=" + token] += 1
            if token:
                census["assertion"]["existence" if token == "T" else "nonexistence"] += 1
            else:
                census["absence"]["ring_status"] += 1
    elif lane == "listed_category":
        census["assertion"]["listed_occurrence"] += 1
        for field in p["fields"]:
            assert field["source_assertion"] is (True if field["present"] else None)
            census["listed_property"][field["property"] + ("=present" if field["present"] else "=absent")] += 1
            census["assertion" if field["present"] else "absence"]["listed_property"] += 1
    elif lane == "aggregate_category":
        census["assertion"]["aggregate_occurrence"] += 1
        census["assertion"]["multiplicity_free_integer_support"] += 1
        for name, key in (("F", "pentsol_raw"), ("pivotal", "pivsol_raw"), ("R", "hexsol_raw")):
            if p[key] is None:
                assert name == "R" and p["r_summary"] is None
                census["absence"]["R"] += 1
            else:
                assert type(p[key]) is bytes
                census["numeric_payload"][name] += 1
                census["assertion"]["finite_decimal_symbols"] += 1
        assert type(p["individual_zip_raw"]) is bytes
        census["metadata"]["packaged_copy"] += 1
    else:
        assert lane == "modular_data"
        assert type(p["s_raw"]) is bytes and type(p["twist_row_raw"]) is bytes
        census["assertion"]["ring_associated_S_T"] += 2


def _serializable_census(census):
    return {key: dict(sorted(counter.items())) for key, counter in sorted(census.items())}


def _assert_source_census(censuses):
    aggregate = censuses["aggregate_category"]
    assert aggregate["numeric_payload"] == Counter({"F": 993, "pivotal": 993, "R": 755})
    assert aggregate["absence"] == Counter({"R": 238})
    assert aggregate["metadata"] == Counter({"packaged_copy": 993})
    ring = censuses["based_ring"]
    assert ring["ring_status"] == Counter({
        "FC=T": 110, "FC=F": 161, "FC=": 82,
        "PFC=T": 107, "PFC=F": 162, "PFC=": 84,
        "UFC=T": 107, "UFC=F": 161, "UFC=": 85,
        "BFC=T": 84, "BFC=F": 184, "BFC=": 85,
        "MFC=T": 49, "MFC=F": 304})
    listed = censuses["listed_category"]
    assert listed["listed_property"] == Counter({
        "braided=present": 755, "braided=absent": 234,
        "unitary=present": 381, "unitary=absent": 608,
        "spherical=present": 887, "spherical=absent": 102,
        "ribbon=present": 688, "ribbon=absent": 301,
        "modular=present": 338, "modular=absent": 651})
    assert sum(censuses["overall"]["assertion"].values()) == 11367
    assert sum(censuses["overall"]["absence"].values()) == 2470


def _consume_candidate(
        *, record_id, lane, profile,
        replay_summary, lane_census, overall_census,
        seen_source_occurrence_ids):
    assert set(profile) == {"source_id", "record", "snapshot", "authority", "projection"}
    assert profile["source_id"] == "anyonwiki"
    assert profile["record"]["record_id"] == replay_summary == record_id
    assert profile["authority"] == PRIMARY.AUTHORITY
    assert profile["projection"]["semantic_scope"] == _EXPECTED_SEMANTIC_SCOPE[lane]
    assert record_id not in seen_source_occurrence_ids
    seen_source_occurrence_ids.add(record_id)
    _accumulate_census(lane_census, profile, lane)
    _accumulate_census(overall_census, profile, lane)


def _load_root_and_registry():
    configured_root = os.environ["ANYONWIKI_DIR"]
    with open(UNIVERSE.SOURCE.SOURCE_REGISTRY_PATH, encoding="utf-8") as stream:
        registry = json.load(stream)
    return configured_root, registry


def _write_universe(artifact_root, universe):
    path = os.path.join(artifact_root, "source_universe.json")
    with open(path, "xb") as stream:
        stream.write(CI.canonical_bytes(universe))
    return path


def main():
    total_started = time.perf_counter()
    configured_root, registry = _load_root_and_registry()
    wall_time = {}
    censuses = {
        lane: _empty_census() for lane in (*_LANE_ORDER, "overall")
    }

    with tempfile.TemporaryDirectory() as artifact_root:
        universe_started = time.perf_counter()
        universe = UNIVERSE.generate(
            configured_root, artifact_root, registry)
        wall_time["source_universe_seconds"] = (
            time.perf_counter() - universe_started)
        channel_by_record_id, source_counts = (
            _assert_pinned_universe_scope(universe))
        assert universe["universe_id"] == registry["sources"]["anyonwiki"][
            "source_universe_replay"]["universe_id"]

        independent_universe_started = time.perf_counter()
        independent_universe_summary = UNIVERSE_INDEPENDENT.replay(
            _write_universe(artifact_root, universe), root=configured_root,
            artifact_root=artifact_root, source_registry=registry)
        assert independent_universe_summary == (
            PINNED_INDEPENDENT_UNIVERSE_SUMMARY)
        wall_time["independent_source_universe_seconds"] = (
            time.perf_counter() - independent_universe_started)

        primary_setup_started = time.perf_counter()
        primary = PRIMARY.AnyonWikiNativeClaimSession(
            universe, root=configured_root, artifact_root=artifact_root,
            source_registry=registry)
        wall_time["primary_session_setup_seconds"] = (
            time.perf_counter() - primary_setup_started)

        independent_setup_started = time.perf_counter()
        independent = INDEPENDENT.AnyonWikiNativeClaimReplaySession(
            universe, root=configured_root, artifact_root=artifact_root,
            source_registry=registry)
        wall_time["independent_session_setup_seconds"] = (
            time.perf_counter() - independent_setup_started)

        supported_ids = primary.supported_record_ids()
        adapter_counts, unsupported_counts = _assert_adapter_scope(
            supported_ids, channel_by_record_id)
        ids_by_lane = {
            lane: tuple(
                record_id for record_id in supported_ids
                if channel_by_record_id[record_id] == lane)
            for lane in _LANE_ORDER
        }
        assert tuple(
            record_id
            for lane in _LANE_ORDER
            for record_id in ids_by_lane[lane]
        ) == supported_ids

        seen_source_occurrence_ids = set()
        for lane in _LANE_ORDER:
            lane_started = time.perf_counter()
            for record_id in ids_by_lane[lane]:
                profile = primary.build(record_id)
                replay_summary = independent.replay(profile)
                _consume_candidate(
                    record_id=record_id, lane=lane, profile=profile,
                    replay_summary=replay_summary,
                    lane_census=censuses[lane],
                    overall_census=censuses["overall"],
                    seen_source_occurrence_ids=seen_source_occurrence_ids)
                del profile, replay_summary
                completed = len(seen_source_occurrence_ids)
                if completed % 50 == 0 or completed == TOTAL_ADAPTER_PROFILE_COUNT:
                    print("source records: %d/%d" % (
                        completed, TOTAL_ADAPTER_PROFILE_COUNT), flush=True)
            wall_time[lane + "_seconds"] = (
                time.perf_counter() - lane_started)

        _assert_source_census(censuses)
        assert len(seen_source_occurrence_ids) == TOTAL_ADAPTER_PROFILE_COUNT
        del independent, primary, universe

    wall_time["total_seconds"] = time.perf_counter() - total_started
    profile_counts = {
        **dict(sorted(adapter_counts.items())),
        "overall": TOTAL_ADAPTER_PROFILE_COUNT,
    }
    assert profile_counts == {
        "aggregate_category": 993,
        "based_ring": 353,
        "listed_category": 989,
        "modular_data": 410,
        "overall": 2745,
    }

    summary = {
        "schema": (
            "anyonwiki-native-all-records-full-streamed-integration-"
            "result@v1"),
        "pinned_source_universe": {
            "universe_id": registry["sources"]["anyonwiki"][
                "source_universe_replay"]["universe_id"],
            "source_item_count": PINNED_SOURCE_ITEM_COUNT,
            "source_record_count": TOTAL_SOURCE_RECORD_COUNT,
            "record_channel_counts": dict(sorted(source_counts.items())),
            "independent_replay_summary": independent_universe_summary,
        },
        "adapter_profile_counts": profile_counts,
        "records_outside_adapter_version": {
            "record_count": sum(unsupported_counts.values()),
            "record_channel_counts": dict(sorted(unsupported_counts.items())),
        },
        "census": {
            key: _serializable_census(value)
            for key, value in sorted(censuses.items())
        },
        "wall_time_seconds": wall_time,
        "execution_contract": {
            "build_many_used": False,
            "candidate_batch_retained": False,
            "persistent_candidate_or_summary_intermediate_files_written": False,
            "temporary_source_universe_artifacts_written_and_cleaned": True,
            "independent_complete_source_universe_replay": True,
            "whole_run_timeout_applied": False,
            "memory_cap_applied": False,
            "record_lifetime": "STREAM_ONE_INTERPRET_CHECK_ACCOUNT_RELEASE",
            "candidate_artifact_graph": False,
        },
        "authority_grants": {
            "source_correctness": False,
            "native_profile_reproduction": False,
            "exact_category_mapping": False,
            "external_union_membership_or_closure": False,
            "writer": False,
            "product": False,
        },
    }
    print(json.dumps(summary, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
