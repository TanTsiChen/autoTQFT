#!/usr/bin/env python3
"""Real 3,848-record selected-native adapter stream integration.

The harness rebuilds the three pinned source universes and their exact ordered
selector, then keeps one primary and one separately implemented source replay
session alive per source while candidates are built, replayed, accounted, and
released one occurrence at a time.  GHY current-support profiles are never
constructed: the 657-profile annex is not union membership.

Passing establishes only this candidate composition path.  It grants no
source correctness, native-profile reproduction, exact mapping, record
disposition, external-error, release, writer, product, or union authority.
"""

import json
import os
import tempfile
import time

import external_record_native_claim_profile_anyonwiki as ANYON_PRIMARY
import external_record_native_claim_profile_anyonwiki_independent as ANYON_INDEPENDENT
import external_record_native_claim_profile_ghy as GHY_PRIMARY
import external_record_native_claim_profile_ghy_independent as GHY_INDEPENDENT
import external_record_native_claim_profile_kac as KAC_PRIMARY
import external_record_native_claim_profile_kac_independent as KAC_INDEPENDENT
import external_record_selected_native_adapter_stream as STREAM
import external_record_union_selector as SELECTOR
import source_universe as SOURCE
import source_universe_anyonwiki as ANYON_UNIVERSE
import source_universe_ghy_online as GHY_UNIVERSE
import source_universe_kac as KAC_UNIVERSE


# Exact facts about the currently pinned snapshots.  These full-harness
# sentinels are not adapter capabilities, rank/multiplicity/search limits, or
# conditions inside the reusable stream coordinator.
PINNED_SOURCE_RECORD_COUNTS = {
    "anyonwiki": 2745,
    "gannon_hoehn": 677,
    "kac": 426,
}
PINNED_TOTAL_RECORD_COUNT = sum(PINNED_SOURCE_RECORD_COUNTS.values())


def _required_path(name, *, directory):
    value = os.environ.get(name)
    if not value:
        raise SystemExit(
            "external_record_selected_native_adapter_stream_full_integration_test="
            "SKIP missing " + name)
    path = os.path.realpath(value)
    predicate = os.path.isdir if directory else os.path.isfile
    if not predicate(path):
        raise SystemExit(
            "external_record_selected_native_adapter_stream_full_integration_test="
            "SKIP unavailable " + name)
    return path


def _forbid_ghy_current_support(*_args, **_kwargs):
    raise AssertionError(
        "GHY current-support annex constructor is unreachable from union stream")


def main():
    started = time.perf_counter()
    # Poison both current-support constructors.  The selected stream must use
    # only the legacy 677-record primary/replay pair.
    GHY_PRIMARY.GHYCurrentSupportSession = _forbid_ghy_current_support
    GHY_INDEPENDENT.GHYCurrentSupportIndependentReplaySession = (
        _forbid_ghy_current_support)
    anyon_root = _required_path("ANYONWIKI_DIR", directory=True)
    ghy_root = _required_path("GANNONHOEHN_DIR", directory=True)
    kac_capture = _required_path("KAC_SOURCE_CAPTURE", directory=False)
    kac_validation = _required_path(
        "KAC_VALIDATION_DERIVED", directory=False)
    with open(SOURCE.SOURCE_REGISTRY_PATH, encoding="utf-8") as stream:
        source_registry = json.load(stream)

    with tempfile.TemporaryDirectory(
            prefix="autotqft-selected-native-adapter-stream-") as temporary:
        artifact_roots = {
            source_id: os.path.join(temporary, source_id)
            for source_id in SELECTOR.MEMBERSHIP_SOURCES
        }
        for path in artifact_roots.values():
            os.makedirs(path)

        universes = [
            ANYON_UNIVERSE.generate(
                anyon_root, artifact_roots["anyonwiki"], source_registry),
            GHY_UNIVERSE.generate(
                ghy_root, artifact_roots["gannon_hoehn"], source_registry),
            KAC_UNIVERSE.generate(
                kac_capture, kac_validation, artifact_roots["kac"],
                source_registry),
        ]
        selection = SELECTOR.select_external_record_union(
            universes, source_registry=source_registry,
            artifact_roots=artifact_roots)

        primary_sessions = {
            "anyonwiki": ANYON_PRIMARY.AnyonWikiNativeClaimSession(
                universes[0], root=anyon_root,
                artifact_root=artifact_roots["anyonwiki"],
                source_registry=source_registry),
            "gannon_hoehn": GHY_PRIMARY.GHYNativeClaimSession(
                universes[1], legacy_capture_root=ghy_root,
                artifact_root=artifact_roots["gannon_hoehn"],
                source_registry=source_registry),
            "kac": KAC_PRIMARY.KacNativeClaimSession(
                universes[2], capture_path=kac_capture,
                artifact_root=artifact_roots["kac"],
                source_registry=source_registry),
        }
        independent_sessions = {
            "anyonwiki": (
                ANYON_INDEPENDENT.AnyonWikiNativeClaimReplaySession(
                    universes[0], root=anyon_root,
                    artifact_root=artifact_roots["anyonwiki"],
                    source_registry=source_registry)),
            "gannon_hoehn": GHY_INDEPENDENT.GHYIndependentReplaySession(
                universes[1], legacy_capture_root=ghy_root,
                artifact_root=artifact_roots["gannon_hoehn"],
                source_registry=source_registry),
            "kac": KAC_INDEPENDENT.KacNativeClaimReplaySession(
                universes[2], capture_path=kac_capture,
                artifact_root=artifact_roots["kac"],
                source_registry=source_registry),
        }
        result = STREAM.stream_selected_native_adapters(
            selection, universes, source_registry=source_registry,
            artifact_roots=artifact_roots,
            primary_sessions=primary_sessions,
            independent_sessions=independent_sessions)

        assert result["source_record_counts"] == (
            PINNED_SOURCE_RECORD_COUNTS)
        assert result["total_record_count"] == (
            PINNED_TOTAL_RECORD_COUNT) == 3848
        assert not any(result["authority_grants"].values())
        contract = result["execution_contract"]
        assert contract["selector_original_order_preserved"] is True
        assert contract["deduplicated_before_or_during_dispatch"] is False
        assert contract["build_many_used"] is False
        assert contract["candidate_batch_retained"] is False
        assert contract["ghy_current_support_annex_included"] is False
        assert contract["whole_run_timeout_applied"] is False
        assert contract["memory_cap_applied"] is False
        assert contract["fixed_expected_stream_digest_required"] is False

    output = dict(result)
    output["wall_time_seconds"] = round(time.perf_counter() - started, 3)
    print(
        "external_record_selected_native_adapter_stream_full_integration_test=PASS "
        + json.dumps(output, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
