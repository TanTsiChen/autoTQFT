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
import hashlib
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
_EXPECTED_NATIVE_ITEM_COUNT = {
    "aggregate_category": 6,
    "based_ring": 6,
    "listed_category": 6,
    "modular_data": 2,
}
_REQUIRED_FALSE_PROFILE_BOUNDARIES = {
    "source_occurrence_authentication_authority",
    "source_derivation_authentication_authority",
    "adapter_declaration_authentication_authority",
    "product_blindness_authentication_authority",
    "adapter_inventory_completeness_authority",
    "comparison_authentication_authority",
    "source_assertion_authentication_authority",
    "source_semantic_completeness_authority",
    "native_profile_reproduction_authority",
    "exact_category_mapping_authority",
    "external_error_authority",
    "admission_authority",
    "writer_authority",
    "product_authority",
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

    accounting = body["item_accounting"]
    assert accounting["raw_field_ids"] == sorted(raw_ids)
    assert accounting["raw_field_count"] == len(raw_ids)
    assert accounting[
        "all_adapter_declared_items_accounted_exactly_once"
    ] is True
    assert accounting["all_bound_raw_fields_referenced"] is True


def _assert_authority_boundaries(profile, replay_summary):
    boundaries = profile["body"]["claim_boundaries"]
    assert _REQUIRED_FALSE_PROFILE_BOUNDARIES.issubset(boundaries)
    assert boundaries and all(value is False for value in boundaries.values())
    for key in (
            "category_reference_role_granted",
            "novelty_role_granted",
            "writer_authority_granted",
            "product_authority_granted"):
        assert replay_summary[key] is False


def _empty_census():
    return {
        "semantic_scope": Counter(),
        "item_kind": Counter(),
        "assertion_profile": Counter(),
        "assertion_comparison_mode": Counter(),
        "non_assertion_detail": Counter(),
        "raw_fields_per_profile": Counter(),
    }


def _accumulate_census(census, profile, replay_summary):
    body = profile["body"]
    census["semantic_scope"][replay_summary["semantic_scope"]] += 1
    census["raw_fields_per_profile"][str(len(body["raw_fields"]))] += 1
    for item in body["items"]:
        census["item_kind"][item["item_kind"]] += 1
        if item["item_kind"] == "SCIENTIFIC_ASSERTION":
            assertion = item["assertion"]
            census["assertion_profile"][
                assertion["assertion_profile"]
            ] += 1
            census["assertion_comparison_mode"][
                assertion["comparison_mode"]
            ] += 1
        else:
            census["non_assertion_detail"][
                item["non_assertion"]["detail_profile"]
            ] += 1


def _serializable_census(census):
    return {
        key: dict(sorted(counter.items()))
        for key, counter in sorted(census.items())
    }


def _assert_aggregate_census(census):
    assert census["semantic_scope"] == Counter({
        "aggregate_category_numeric_solution_occurrence": 993,
    })
    assert census["raw_fields_per_profile"] == Counter({
        "6": 755,
        "5": 238,
    })
    assert census["item_kind"] == Counter({
        "SCIENTIFIC_ASSERTION": 4727,
        "SOURCE_METADATA_NONASSERTION": 993,
        "SOURCE_FIELD_ABSENT": 238,
    })
    assert census["assertion_profile"] == Counter({
        "aggregate-fusion-category-numeric-solution-occurrence-assertion@v1-candidate": 993,
        "aggregate-fusion-ring-nonzero-structure-support-assertion@v1-candidate": 993,
        "aggregate-fusion-category-f-symbol-numeric-token-assertion@v1-candidate": 993,
        "aggregate-fusion-category-pivotal-symbol-numeric-token-assertion@v1-candidate": 993,
        "aggregate-fusion-category-r-symbol-numeric-token-assertion@v1-candidate": 755,
    })
    assert census["assertion_comparison_mode"] == Counter({
        "PRECISION_CERTIFIED_AGREEMENT_REQUIRED": 2741,
        "EXACT_EQUALITY_REQUIRED": 1986,
    })
    assert census["non_assertion_detail"] == Counter({
        (
            "anyonwiki-aggregate-individual-zip-packaged-copy-metadata-"
            "not-scientific-assertion@v1-candidate"): 993,
        (
            "anyonwiki-aggregate-optional-r-source-field-absent-not-false-"
            "not-nonexistence@v1-candidate"): 238,
    })


def _framed_update(hasher, raw):
    assert isinstance(raw, bytes)
    hasher.update(len(raw).to_bytes(8, "big"))
    hasher.update(raw)


def _candidate_digest(profile_raw, artifact_closure):
    hasher = hashlib.sha256()
    _framed_update(
        hasher, b"autotqft-anyonwiki-native-candidate-closure@v1")
    _framed_update(hasher, profile_raw)
    for artifact_id in sorted(artifact_closure):
        _framed_update(hasher, artifact_id.encode("utf-8"))
        _framed_update(hasher, artifact_closure[artifact_id])
    return hasher.digest()


def _ordered_accumulator(domain):
    hasher = hashlib.sha256()
    _framed_update(
        hasher, b"autotqft-anyonwiki-native-ordered-aggregate@v1")
    _framed_update(hasher, domain.encode("utf-8"))
    return hasher


def _accumulate_digest(hasher, record_id, candidate_digest):
    _framed_update(hasher, record_id.encode("utf-8"))
    _framed_update(hasher, candidate_digest)


def _consume_candidate(
        *, record_id, lane, profile, profile_raw, artifact_closure,
        replay_summary, lane_census, overall_census, digest_accumulators,
        seen_source_occurrence_ids):
    body = profile["body"]
    occurrence = body["source_occurrence"]
    assert occurrence["source_id"] == "anyonwiki"
    assert occurrence["source_local_occurrence_id"] == record_id
    assert replay_summary["source_id"] == "anyonwiki"
    assert replay_summary["source_local_occurrence_id"] == record_id
    assert replay_summary["semantic_scope"] == (
        _EXPECTED_SEMANTIC_SCOPE[lane])

    source_occurrence_id = occurrence["source_occurrence_id"]
    assert source_occurrence_id not in seen_source_occurrence_ids
    seen_source_occurrence_ids.add(source_occurrence_id)

    _assert_unique_raw_terminal_partition(profile)
    _assert_authority_boundaries(profile, replay_summary)
    accounting = body["item_accounting"]
    assert accounting["expected_item_count"] == (
        _EXPECTED_NATIVE_ITEM_COUNT[lane])
    assert replay_summary["assertion_item_count"] == (
        accounting["assertion_item_count"])
    assert replay_summary["non_assertion_item_count"] == (
        accounting["non_assertion_item_count"])
    assert replay_summary["raw_field_count"] == accounting["raw_field_count"]

    _accumulate_census(lane_census, profile, replay_summary)
    _accumulate_census(overall_census, profile, replay_summary)
    digest = _candidate_digest(profile_raw, artifact_closure)
    for accumulator in digest_accumulators:
        _accumulate_digest(accumulator, record_id, digest)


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
    digests = {
        lane: _ordered_accumulator(lane)
        for lane in (*_LANE_ORDER, "overall")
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
                candidate = primary.build(record_id)
                profile_raw = candidate.profile_raw
                artifact_closure = candidate.artifact_closure()
                replay_summary = independent.replay(
                    profile_raw, artifact_closure)
                profile = candidate.profile
                _consume_candidate(
                    record_id=record_id, lane=lane, profile=profile,
                    profile_raw=profile_raw,
                    artifact_closure=artifact_closure,
                    replay_summary=replay_summary,
                    lane_census=censuses[lane],
                    overall_census=censuses["overall"],
                    digest_accumulators=(digests[lane], digests["overall"]),
                    seen_source_occurrence_ids=seen_source_occurrence_ids)
                del (
                    profile, replay_summary, artifact_closure, profile_raw,
                    candidate)
            wall_time[lane + "_seconds"] = (
                time.perf_counter() - lane_started)

        _assert_aggregate_census(censuses["aggregate_category"])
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
        "ordered_aggregate_sha256": {
            key: value.hexdigest()
            for key, value in sorted(digests.items())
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
            "fixed_expected_aggregate_digest_required": False,
            "profile_lifetime": "STREAM_ONE_BUILD_REPLAY_ACCOUNT_RELEASE",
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
