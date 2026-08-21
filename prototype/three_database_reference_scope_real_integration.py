#!/usr/bin/env python3
"""Explicit real freeze of the finite three-database reference scope.

This non-routine harness calls the public AnyonWiki, Gannon--Hoehn--Yamauchi,
and Kac source-universe generators once each, constructs one initial no-dedup
union selection, and calls the public reference-scope freeze once.  The freeze
performs its own live union replay and source-native selector rederivation.
After all generated universe and invariant artifacts leave scratch storage,
the harness reopens the persistent 3,848-occurrence scope once more.

It does not run an independent source replay, full native-profile composition,
candidate comparison, C4, C5, or Julia SP2.  Runtime observations are printed
only after success and have no scientific-verdict authority.
"""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import resource
import subprocess
import sys
import tempfile
import time
from typing import Any, Mapping

import canonical_identity as CI
import external_record_union_selector as UNION
import solver_verifier_three_database_reference_scope as SCOPE
import source_universe as SOURCE
import source_universe_anyonwiki as ANYONWIKI
import source_universe_ghy_online as GHY
import source_universe_kac as KAC


HERE = Path(__file__).resolve().parent
IMPORTED_REPO = HERE.parent
SOURCE_REGISTRY_PATH = IMPORTED_REPO.joinpath("sources", "manifest.json")
RUNTIME_ENVIRONMENT_KEY = "AUTOTQFT_PYTHON"
SOURCE_ENVIRONMENT_KEYS = (
    "ANYONWIKI_DIR", "GANNONHOEHN_DIR", "KAC_SOURCE_CAPTURE",
    "KAC_VALIDATION_DERIVED",
)
EXPECTED_SOURCE_RECORD_COUNTS = {
    "anyonwiki": 2745,
    "gannon_hoehn": 677,
    "kac": 426,
}
EXPECTED_SOURCE_ITEM_COUNTS = {
    "anyonwiki": 5393,
    "gannon_hoehn": 2038,
    "kac": 1,
}
EXPECTED_REFERENCE_ROLE_COUNTS = {
    "CATEGORY_REFERENCE_OCCURRENCE": 2659,
    "EXISTENTIAL_CATEGORY_REFERENCE_FIBRE": 110,
    "NONCATEGORY_ASSOCIATED_RECORD": 653,
    "UNRESOLVED_REFERENCE_ROLE": 426,
}
EXPECTED_NOVELTY_APPLICABILITY_COUNTS = {
    "NOT_APPLICABLE": 653,
    "REQUIRED": 2769,
    "UNRESOLVED_BLOCKING": 426,
}
EXPECTED_COMPARISON_CAPABILITY_COUNTS = {
    "EXACT_RANK_AND_N_NECESSARY_ONLY": 2875,
    "EXACT_RANK_NECESSARY_ONLY": 951,
    "NO_EXACT_COMPARISON": 22,
}
EXPECTED_REFERENCE_ACTION_COUNTS = {
    "AWAIT_CANDIDATE_RANK": 655,
    "AWAIT_CANDIDATE_RANK_THEN_COMPLETE_UNIT_FIXING_N_FIBRE": 2092,
    "NOT_APPLICABLE_NONCATEGORY_RECORD": 653,
    "UNRESOLVED_KAC_REFERENCE_ROLE": 426,
    "UNRESOLVED_NO_EXACT_COMPARISON": 22,
}
EXPECTED_SELECTOR_EVIDENCE = [
    {
        "selector_name": "anyonwiki_fc_positive_record_ids",
        "derivation": (
            "live_anyonwiki_native_profile_fc_positive_assertion@v1"),
        "record_count": 110,
        "record_ids_sha256": (
            "1f10973403afd6cd51cb5d22cb3cd89593a5b9826d6f9b79e3b75203c78b3b88"),
    },
    {
        "selector_name": "ghy_no_exact_comparison_record_ids",
        "derivation": (
            "live_source_universe_exact_invariant_mapping_unavailable@v1"),
        "record_count": 22,
        "record_ids_sha256": (
            "f643fe78a70187864aa8973f5262bbb1e199519969f68e54e253c6c30c4d40c0"),
    },
    {
        "selector_name": "kac_full_n_record_ids",
        "derivation": (
            "live_bound_exact_invariant_profile_contains_fusion_tensor@v1"),
        "record_count": 130,
        "record_ids_sha256": (
            "9beaece4e290f30f2e95681f74d94f0c72e83bac93036918c78a1b0f059c9d33"),
    },
]
OBSERVATION_AUTHORITY = (
    "verdict_inert_operational_observation_only_no_source_authentication_"
    "native_reproduction_comparison_equivalence_unmatched_novelty_admission_"
    "release_writer_or_product_authority")

_LOCAL_MODULE_PATHS = (
    (CI, "prototype/canonical_identity.py"),
    (SOURCE, "prototype/source_universe.py"),
    (ANYONWIKI, "prototype/source_universe_anyonwiki.py"),
    (GHY, "prototype/source_universe_ghy_online.py"),
    (KAC, "prototype/source_universe_kac.py"),
    (UNION, "prototype/external_record_union_selector.py"),
    (SCOPE, "prototype/solver_verifier_three_database_reference_scope.py"),
)

_PRODUCTION_ANYONWIKI_GENERATE = ANYONWIKI.generate
_PRODUCTION_GHY_GENERATE = GHY.generate
_PRODUCTION_KAC_GENERATE = KAC.generate
_PRODUCTION_UNION_SELECT = UNION.select_external_record_union
_PRODUCTION_SCOPE_FREEZE = SCOPE.freeze_reference_scope
_PRODUCTION_SCOPE_REOPEN = SCOPE.reopen_reference_scope
_PRODUCTION_EXTERNAL_CALLPOINTS = (
    _PRODUCTION_ANYONWIKI_GENERATE,
    _PRODUCTION_GHY_GENERATE,
    _PRODUCTION_KAC_GENERATE,
    _PRODUCTION_UNION_SELECT,
    _PRODUCTION_SCOPE_FREEZE,
    _PRODUCTION_SCOPE_REOPEN,
)
_PRODUCTION_DIRECT_SCIENTIFIC_CHAIN = (
    ANYONWIKI.CANDIDATE._load_json_bytes,
    ANYONWIKI.SOURCE_MANIFEST.portable_tree_identity,
    ANYONWIKI.SOURCE.source_snapshot_from_registry,
    ANYONWIKI.ANYONWIKI.iter_corpus,
    ANYONWIKI.SOURCE.seal_exact_reference_invariants,
    ANYONWIKI.SOURCE.seal_source_universe,
    ANYONWIKI.SOURCE.validate_source_universe,
    GHY.CAPTURE.validate_capture,
    GHY.SOURCE_MANIFEST.portable_tree_identity,
    GHY.SOURCE.source_snapshot_from_registry,
    GHY.SOURCE.seal_exact_reference_invariants,
    GHY.SOURCE.seal_source_universe,
    GHY.SOURCE.validate_source_universe,
    KAC.CANDIDATE._load_json_bytes,
    KAC.KAC_REFERENCE._validate_source_capture,
    KAC.KAC_REFERENCE._validate_validation_derived,
    KAC.SOURCE.source_snapshot_from_registry,
    KAC.SOURCE.seal_exact_reference_invariants,
    KAC.SOURCE.seal_source_universe,
    KAC.SOURCE.validate_source_universe,
    UNION.SOURCE.source_snapshot_from_registry,
    UNION.SOURCE.validate_source_universe,
    UNION.validate_selection_envelope,
    SCOPE._require_production_callpoints,
    SCOPE.validate_reference_scope,
)
_PRODUCTION_SCOPE_GUARD = SCOPE._require_production_callpoints


class ThreeDatabaseReferenceScopeRealIntegrationRejected(RuntimeError):
    """The real freeze harness crossed its finite claim boundary."""


def _reject(message: str) -> None:
    raise ThreeDatabaseReferenceScopeRealIntegrationRejected(message)


def _within(base: str, candidate: str) -> bool:
    try:
        return os.path.commonpath([base, candidate]) == base
    except ValueError:
        return False


def _same_file(left: str, right: str) -> bool:
    try:
        return os.path.samefile(left, right)
    except (OSError, TypeError, ValueError):
        return False


def _exact_external_path(
        path: str, *, environment: Mapping[str, str], key: str,
        repo: str, directory: bool) -> str:
    if type(path) is not str or not path:
        _reject("three-database external input is absent for " + key)
    direct = os.path.abspath(path)
    resolved = os.path.realpath(path)
    configured = environment.get(key, "")
    present = os.path.isdir(resolved) if directory else os.path.isfile(resolved)
    if (
            not present or type(configured) is not str or not configured or
            not _same_file(direct, resolved) or
            not _same_file(resolved, configured) or
            _within(repo, direct) or _within(repo, resolved)):
        _reject("three-database external input is not exact for " + key)
    return resolved


def _runtime_fingerprint(executable: str) -> str:
    try:
        raw = Path(executable).read_bytes()
    except OSError as exc:
        raise ThreeDatabaseReferenceScopeRealIntegrationRejected(
            "configured Python runtime bytes are unavailable") from exc
    body = {
        "implementation": sys.implementation.name,
        "cache_tag": sys.implementation.cache_tag,
        "version": list(sys.version_info[:5]),
        "executable_sha256": hashlib.sha256(raw).hexdigest(),
    }
    return hashlib.sha256(CI.canonical_bytes(body)).hexdigest()


def _require_execution_binding(
        *, repo: str, anyonwiki_root: str, ghy_capture_root: str,
        kac_source_capture: str, kac_validation_derived: str,
        environment: Mapping[str, str]) -> dict[str, str]:
    requested_repo = os.path.realpath(repo)
    imported_repo = os.path.realpath(IMPORTED_REPO)
    if (
            type(repo) is not str or not repo or
            requested_repo != imported_repo or
            os.path.realpath(os.getcwd()) != imported_repo):
        _reject("requested and imported repository roots disagree")
    for module, relative in _LOCAL_MODULE_PATHS:
        observed = os.path.realpath(module.__file__)
        expected = os.path.realpath(os.path.join(imported_repo, relative))
        if observed != expected:
            _reject("a reference-scope module escaped the exact repository")
    if (
            not _same_file(SOURCE_REGISTRY_PATH, SOURCE.SOURCE_REGISTRY_PATH) or
            not _same_file(
                ANYONWIKI.CONTRACT_PATH,
                os.path.join(
                    imported_repo, "sources",
                    "anyonwiki_universe_manifest_v1.json"))):
        _reject("a committed source binding escaped the exact repository")

    configured_python = environment.get(RUNTIME_ENVIRONMENT_KEY, "")
    if (
            sys.implementation.name != "cpython" or
            sys.version_info[:2] != (3, 12) or sys.flags.optimize != 0 or
            type(configured_python) is not str or not configured_python or
            not _same_file(configured_python, sys.executable)):
        _reject("configured CPython runtime is not exact")
    anyonwiki = _exact_external_path(
        anyonwiki_root, environment=environment,
        key=SOURCE_ENVIRONMENT_KEYS[0], repo=imported_repo, directory=True)
    ghy = _exact_external_path(
        ghy_capture_root, environment=environment,
        key=SOURCE_ENVIRONMENT_KEYS[1], repo=imported_repo, directory=True)
    capture = _exact_external_path(
        kac_source_capture, environment=environment,
        key=SOURCE_ENVIRONMENT_KEYS[2], repo=imported_repo, directory=False)
    derived = _exact_external_path(
        kac_validation_derived, environment=environment,
        key=SOURCE_ENVIRONMENT_KEYS[3], repo=imported_repo, directory=False)
    if _same_file(capture, derived):
        _reject("Kac source and validation-derived inputs are not distinct")
    return {
        "repo": imported_repo,
        "anyonwiki_root": anyonwiki,
        "ghy_capture_root": ghy,
        "kac_source_capture": capture,
        "kac_validation_derived": derived,
        "runtime_fingerprint_sha256": _runtime_fingerprint(
            os.path.realpath(sys.executable)),
    }


def _git(arguments: list[str], repo: str) -> str:
    completed = subprocess.run(
        ["git", *arguments], cwd=repo, check=False,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if completed.returncode:
        _reject("reference-scope harness could not inspect exact Git state")
    return completed.stdout.strip()


def _require_clean_exact_commit(repo: str) -> str:
    porcelain = _git([
        "status", "--porcelain=v2", "--branch", "--untracked-files=all",
    ], repo)
    rows = porcelain.splitlines()
    oid_rows = [
        row.removeprefix("# branch.oid ")
        for row in rows if row.startswith("# branch.oid ")]
    dirty_rows = [row for row in rows if not row.startswith("# ")]
    if (
            len(oid_rows) != 1 or len(oid_rows[0]) != 40 or dirty_rows or
            _git(["rev-parse", "HEAD"], repo) != oid_rows[0]):
        _reject("reference-scope harness requires a clean exact commit")
    return oid_rows[0]


def _require_same_clean_commit(repo: str, expected_commit: str) -> str:
    observed = _require_clean_exact_commit(repo)
    if observed != expected_commit:
        _reject("reference-scope checkout changed during the real freeze")
    return observed


def _protected_roots(binding: Mapping[str, str]) -> tuple[str, ...]:
    roots = (
        os.path.realpath(binding["repo"]),
        os.path.realpath(binding["anyonwiki_root"]),
        os.path.realpath(binding["ghy_capture_root"]),
        os.path.dirname(os.path.realpath(binding["kac_source_capture"])),
        os.path.dirname(os.path.realpath(binding["kac_validation_derived"])),
    )
    return tuple(dict.fromkeys(roots))


def _separated(left: str, right: str) -> bool:
    left = os.path.realpath(left)
    right = os.path.realpath(right)
    return (
        not _PRODUCTION_WITHIN(left, right) and
        not _PRODUCTION_WITHIN(right, left))


def _require_isolated(path: str, protected: tuple[str, ...], label: str):
    if any(not _PRODUCTION_SEPARATED(path, root) for root in protected):
        _reject(label + " overlaps a protected code or external-source root")


def _fresh_output_root(
        path: str, binding: Mapping[str, str],
        environment: Mapping[str, str]) -> str:
    if type(path) is not str or not path:
        _reject("reference-scope output root is absent")
    direct = os.path.abspath(path)
    resolved = os.path.realpath(path)
    parent = os.path.realpath(os.path.dirname(direct))
    protected = _PRODUCTION_PROTECTED_ROOTS(binding)
    _PRODUCTION_REQUIRE_ISOLATED(
        direct, protected, "reference-scope output")
    _PRODUCTION_REQUIRE_ISOLATED(
        resolved, protected, "resolved reference-scope output")
    configured_tmp = environment.get("TMPDIR", "")
    if configured_tmp:
        if type(configured_tmp) is not str or not os.path.isdir(
                os.path.realpath(configured_tmp)):
            _reject("configured TMPDIR is unavailable")
        _PRODUCTION_REQUIRE_ISOLATED(
            configured_tmp, protected, "configured TMPDIR")
    if (
            not os.path.isdir(parent) or os.path.lexists(direct) or
            os.path.lexists(resolved)):
        _reject("reference-scope output must be fresh and isolated")
    os.mkdir(direct)
    created = os.path.realpath(direct)
    if not os.path.isdir(created):
        _reject("reference-scope output root was not created exactly")
    _PRODUCTION_REQUIRE_ISOLATED(
        created, protected, "created reference-scope output")
    return created


def _load_source_registry() -> dict[str, Any]:
    try:
        raw = SOURCE_REGISTRY_PATH.read_text(encoding="utf-8")
        document = CI.loads_exact_json(raw)
    except (OSError, UnicodeError, TypeError, ValueError) as exc:
        raise ThreeDatabaseReferenceScopeRealIntegrationRejected(
            "source registry is unavailable or not exact JSON") from exc
    if not isinstance(document, dict):
        _reject("source registry is not an exact object")
    return document


def _strict_universe(
        universe: Any, source_id: str, source_registry: Mapping[str, Any]) -> None:
    try:
        body = universe["body"]
        replay = source_registry["sources"][source_id][
            "source_universe_replay"]
        enumeration = body["enumeration"]
        record_ids = [row["record_id"] for row in body["records"]]
    except (KeyError, TypeError) as exc:
        raise ThreeDatabaseReferenceScopeRealIntegrationRejected(
            "generated source universe is malformed") from exc
    if (
            universe["schema"] != SOURCE.UNIVERSE_SCHEMA or
            universe["universe_id"] != replay["universe_id"] or
            replay["source_item_count"] !=
                EXPECTED_SOURCE_ITEM_COUNTS[source_id] or
            replay["source_record_count"] !=
                EXPECTED_SOURCE_RECORD_COUNTS[source_id] or
            body["authority"] != SOURCE.UNIVERSE_AUTHORITY or
            body["source_id"] != source_id or
            body["universe_role"] != "external_source" or
            body["universe_definition_id"] !=
                replay["universe_definition_id"] or
            enumeration["entire_pinned_snapshot"] is not True or
            enumeration["source_item_accounting_complete"] is not True or
            enumeration["source_local_record_identity_preserved"] is not True or
            enumeration["deduplicated_before_accounting"] is not False or
            enumeration["source_item_count"] !=
                EXPECTED_SOURCE_ITEM_COUNTS[source_id] or
            enumeration["source_record_count"] !=
                EXPECTED_SOURCE_RECORD_COUNTS[source_id] or
            len(body["source_items"]) !=
                EXPECTED_SOURCE_ITEM_COUNTS[source_id] or
            len(record_ids) != EXPECTED_SOURCE_RECORD_COUNTS[source_id] or
            len(record_ids) != len(set(record_ids))):
        _reject("generated source universe crossed its pinned exact boundary")


def _strict_selection(selection: Any) -> None:
    try:
        body = selection["body"]
        core = body["selection_core"]
        enumeration = core["enumeration"]
        identities = core["record_identities"]
        projections = core["membership_projections"]
    except (KeyError, TypeError) as exc:
        raise ThreeDatabaseReferenceScopeRealIntegrationRejected(
            "initial union selection is malformed") from exc
    expected_total = sum(EXPECTED_SOURCE_RECORD_COUNTS.values())
    keys = [
        (row["source_id"], row["membership_projection_id"], row["record_id"])
        for row in identities]
    if (
            selection["schema"] != UNION.SCHEMA or
            body["authority"] != UNION.AUTHORITY or
            core["selection_role"] != UNION.SELECTION_ROLE or
            core["membership_sources"] != list(UNION.MEMBERSHIP_SOURCES) or
            [row["body"]["source_id"] for row in projections] !=
                list(UNION.MEMBERSHIP_SOURCES) or
            enumeration != {
                "source_count": 3,
                "source_record_counts": EXPECTED_SOURCE_RECORD_COUNTS,
                "total_record_count": expected_total,
                "deduplicated_before_accounting": False,
                "every_selected_record_identity_accounted_exactly_once": True,
            } or
            len(keys) != expected_total or len(keys) != len(set(keys)) or
            any(body["claim_boundaries"].values())):
        _reject("initial union selection crossed its no-dedup authority boundary")


def _strict_scope(document: Any) -> None:
    try:
        body = document["body"]
        summary = body["summary"]
        occurrences = body["reference_occurrences"]
        routing = body["rank_n_routing_index"]
    except (KeyError, TypeError) as exc:
        raise ThreeDatabaseReferenceScopeRealIntegrationRejected(
            "reopened reference scope is malformed") from exc
    expected_ordinals = list(range(sum(EXPECTED_SOURCE_RECORD_COUNTS.values())))
    occurrence_keys = [
        (row["source_id"], row["membership_projection_id"], row["record_id"])
        for row in occurrences]
    available_ranks = sum(
        len(row["occurrence_ordinals"]) for row in routing["rank_buckets"])
    complete_n = sum(
        len(row["occurrence_ordinals"])
        for row in routing["source_coordinate_n_routing_buckets"])
    if (
            document["schema"] != SCOPE.SCHEMA or
            body["authority"] != SCOPE.AUTHORITY or
            [row["occurrence_ordinal"] for row in occurrences] !=
                expected_ordinals or
            len(occurrence_keys) != len(set(occurrence_keys)) or
            body["native_selector_evidence"] != EXPECTED_SELECTOR_EVIDENCE or
            body["live_union_replay_binding"][
                "live_replay_completed_before_persistence"] is not True or
            summary["source_record_counts"] != EXPECTED_SOURCE_RECORD_COUNTS or
            summary["reference_role_counts"] !=
                EXPECTED_REFERENCE_ROLE_COUNTS or
            summary["novelty_applicability_counts"] !=
                EXPECTED_NOVELTY_APPLICABILITY_COUNTS or
            summary["comparison_capability_counts"] !=
                EXPECTED_COMPARISON_CAPABILITY_COUNTS or
            summary["reference_action_counts"] !=
                EXPECTED_REFERENCE_ACTION_COUNTS or
            summary["external_union_record_count"] != len(expected_ordinals) or
            summary["deduplicated_before_accounting"] is not False or
            summary["every_external_record_occurrence_retained"] is not True or
            available_ranks != 3826 or complete_n != 2875 or
            len(routing["exact_rank_unavailable_occurrence_ordinals"]) != 22 or
            routing["different_source_coordinate_n_key_is_exclusion"] is not
                False or routing["n_key_is_category_identity"] is not False or
            body["scope_built_once"] is not True or
            body["occurrence_multiplicity_preserved"] is not True or
            body["per_candidate_scope_rebuild"] is not False or
            body["candidate_c4_rerun"] is not False or
            body["candidate_c5_rerun"] is not False or
            body["candidate_julia_sp2_rerun"] is not False or
            body["persistent_artifact_emitted"] is not True or
            any(body[field] for field in SCOPE._FALSE_AUTHORITIES)):
        _reject("reopened reference scope crossed its exact authority boundary")


def _observe(label: str, calls: dict[str, int], operation, *args, **kwargs):
    calls[label] += 1
    wall_started = time.perf_counter_ns()
    cpu_started = time.process_time_ns()
    result = operation(*args, **kwargs)
    return result, {
        "stage": label,
        "call_count": 1,
        "wall_nanoseconds_observed": time.perf_counter_ns() - wall_started,
        "cpu_nanoseconds_observed": time.process_time_ns() - cpu_started,
        "telemetry_verdict_authority": False,
    }


def _pipeline_core(
        binding: Mapping[str, str], output_root: str,
        source_registry: Mapping[str, Any], operations) -> tuple[
            dict[str, Any], list[dict[str, Any]], dict[str, int]]:
    (
        generate_anyonwiki, generate_ghy, generate_kac, select_union,
        freeze_scope, reopen_scope,
    ) = operations
    calls = {
        "anyonwiki_generate": 0,
        "ghy_generate": 0,
        "kac_generate": 0,
        "initial_union_select": 0,
        "scope_freeze": 0,
        "post_scratch_scope_reopen": 0,
    }
    telemetry = []
    scratch_path = None
    frozen_raw = None
    scope_path = os.path.join(output_root, SCOPE.SCOPE_FILE)
    with tempfile.TemporaryDirectory(
            prefix="autotqft-three-database-reference-scope-",
            dir=output_root) as temporary:
        scratch_path = os.path.realpath(temporary)
        _PRODUCTION_REQUIRE_ISOLATED(
            scratch_path, _PRODUCTION_PROTECTED_ROOTS(binding),
            "reference-scope scratch storage")
        if not _PRODUCTION_WITHIN(
                os.path.realpath(output_root), scratch_path):
            _reject("reference-scope scratch escaped the verified output root")
        artifact_roots = {
            source_id: os.path.join(scratch_path, source_id)
            for source_id in UNION.MEMBERSHIP_SOURCES}
        for root in artifact_roots.values():
            os.mkdir(root)

        anyonwiki, row = _PRODUCTION_OBSERVE(
            "anyonwiki_generate", calls, generate_anyonwiki,
            binding["anyonwiki_root"], artifact_roots["anyonwiki"],
            source_registry)
        telemetry.append(row)
        _PRODUCTION_STRICT_UNIVERSE(
            anyonwiki, "anyonwiki", source_registry)
        ghy, row = _PRODUCTION_OBSERVE(
            "ghy_generate", calls, generate_ghy,
            binding["ghy_capture_root"], artifact_roots["gannon_hoehn"],
            source_registry)
        telemetry.append(row)
        _PRODUCTION_STRICT_UNIVERSE(
            ghy, "gannon_hoehn", source_registry)
        kac, row = _PRODUCTION_OBSERVE(
            "kac_generate", calls, generate_kac,
            binding["kac_source_capture"], binding["kac_validation_derived"],
            artifact_roots["kac"], source_registry)
        telemetry.append(row)
        _PRODUCTION_STRICT_UNIVERSE(kac, "kac", source_registry)
        universes = [anyonwiki, ghy, kac]

        selection, row = _PRODUCTION_OBSERVE(
            "initial_union_select", calls, select_union, universes,
            source_registry=source_registry, artifact_roots=artifact_roots)
        telemetry.append(row)
        _PRODUCTION_STRICT_SELECTION(selection)
        frozen, row = _PRODUCTION_OBSERVE(
            "scope_freeze", calls, freeze_scope, selection, universes,
            source_registry=source_registry, artifact_roots=artifact_roots,
            anyonwiki_root=binding["anyonwiki_root"],
            output_path=scope_path, repo=binding["repo"])
        telemetry.append(row)
        _PRODUCTION_STRICT_SCOPE(frozen.document)
        frozen_raw = frozen.raw_bytes

    if scratch_path is None or os.path.lexists(scratch_path):
        _reject("reference-scope scratch storage survived its exact lifetime")
    reopened, row = _PRODUCTION_OBSERVE(
        "post_scratch_scope_reopen", calls, reopen_scope, scope_path,
        repo=binding["repo"])
    telemetry.append(row)
    _PRODUCTION_STRICT_SCOPE(reopened.document)
    if reopened.raw_bytes != frozen_raw:
        _reject("post-scratch scope reopen changed persistent exact bytes")
    expected_calls = {key: 1 for key in calls}
    if calls != expected_calls:
        _reject("reference-scope pipeline changed its once-only topology")
    return reopened.document, telemetry, calls


_PRODUCTION_OPERATIONS = (
    _PRODUCTION_ANYONWIKI_GENERATE,
    _PRODUCTION_GHY_GENERATE,
    _PRODUCTION_KAC_GENERATE,
    _PRODUCTION_UNION_SELECT,
    _PRODUCTION_SCOPE_FREEZE,
    _PRODUCTION_SCOPE_REOPEN,
)
_PRODUCTION_STRICT_UNIVERSE = _strict_universe
_PRODUCTION_STRICT_SELECTION = _strict_selection
_PRODUCTION_STRICT_SCOPE = _strict_scope
_PRODUCTION_OBSERVE = _observe
_PRODUCTION_PIPELINE_CORE = _pipeline_core


def _execute_pipeline(
        binding: Mapping[str, str], output_root: str,
        source_registry: Mapping[str, Any]):
    _require_production_callpoints()
    return _PRODUCTION_PIPELINE_CORE(
        binding, output_root, source_registry, _PRODUCTION_OPERATIONS)


_PRODUCTION_REQUIRE_BINDING = _require_execution_binding
_PRODUCTION_REQUIRE_CLEAN = _require_clean_exact_commit
_PRODUCTION_REQUIRE_SAME = _require_same_clean_commit
_PRODUCTION_WITHIN = _within
_PRODUCTION_PROTECTED_ROOTS = _protected_roots
_PRODUCTION_SEPARATED = _separated
_PRODUCTION_REQUIRE_ISOLATED = _require_isolated
_PRODUCTION_FRESH_OUTPUT = _fresh_output_root
_PRODUCTION_LOAD_REGISTRY = _load_source_registry
_PRODUCTION_EXECUTE_PIPELINE = _execute_pipeline
_PRODUCTION_INTERNAL_CALLPOINTS = (
    _PRODUCTION_REQUIRE_BINDING,
    _PRODUCTION_REQUIRE_CLEAN,
    _PRODUCTION_REQUIRE_SAME,
    _PRODUCTION_WITHIN,
    _PRODUCTION_PROTECTED_ROOTS,
    _PRODUCTION_SEPARATED,
    _PRODUCTION_REQUIRE_ISOLATED,
    _PRODUCTION_FRESH_OUTPUT,
    _PRODUCTION_LOAD_REGISTRY,
    _PRODUCTION_STRICT_UNIVERSE,
    _PRODUCTION_STRICT_SELECTION,
    _PRODUCTION_STRICT_SCOPE,
    _PRODUCTION_OBSERVE,
    _PRODUCTION_PIPELINE_CORE,
    _PRODUCTION_EXECUTE_PIPELINE,
)


def _require_production_callpoints(
        _external_expected=_PRODUCTION_EXTERNAL_CALLPOINTS,
        _internal_expected=_PRODUCTION_INTERNAL_CALLPOINTS,
        _operations_expected=_PRODUCTION_OPERATIONS,
        _direct_expected=_PRODUCTION_DIRECT_SCIENTIFIC_CHAIN,
        _scope_guard_expected=_PRODUCTION_SCOPE_GUARD) -> None:
    external_current = (
        ANYONWIKI.generate,
        GHY.generate,
        KAC.generate,
        UNION.select_external_record_union,
        SCOPE.freeze_reference_scope,
        SCOPE.reopen_reference_scope,
    )
    external_aliases = (
        _PRODUCTION_ANYONWIKI_GENERATE,
        _PRODUCTION_GHY_GENERATE,
        _PRODUCTION_KAC_GENERATE,
        _PRODUCTION_UNION_SELECT,
        _PRODUCTION_SCOPE_FREEZE,
        _PRODUCTION_SCOPE_REOPEN,
    )
    internal_current = (
        _require_execution_binding,
        _require_clean_exact_commit,
        _require_same_clean_commit,
        _within,
        _protected_roots,
        _separated,
        _require_isolated,
        _fresh_output_root,
        _load_source_registry,
        _strict_universe,
        _strict_selection,
        _strict_scope,
        _observe,
        _pipeline_core,
        _execute_pipeline,
    )
    internal_aliases = (
        _PRODUCTION_REQUIRE_BINDING,
        _PRODUCTION_REQUIRE_CLEAN,
        _PRODUCTION_REQUIRE_SAME,
        _PRODUCTION_WITHIN,
        _PRODUCTION_PROTECTED_ROOTS,
        _PRODUCTION_SEPARATED,
        _PRODUCTION_REQUIRE_ISOLATED,
        _PRODUCTION_FRESH_OUTPUT,
        _PRODUCTION_LOAD_REGISTRY,
        _PRODUCTION_STRICT_UNIVERSE,
        _PRODUCTION_STRICT_SELECTION,
        _PRODUCTION_STRICT_SCOPE,
        _PRODUCTION_OBSERVE,
        _PRODUCTION_PIPELINE_CORE,
        _PRODUCTION_EXECUTE_PIPELINE,
    )
    direct_current = (
        ANYONWIKI.CANDIDATE._load_json_bytes,
        ANYONWIKI.SOURCE_MANIFEST.portable_tree_identity,
        ANYONWIKI.SOURCE.source_snapshot_from_registry,
        ANYONWIKI.ANYONWIKI.iter_corpus,
        ANYONWIKI.SOURCE.seal_exact_reference_invariants,
        ANYONWIKI.SOURCE.seal_source_universe,
        ANYONWIKI.SOURCE.validate_source_universe,
        GHY.CAPTURE.validate_capture,
        GHY.SOURCE_MANIFEST.portable_tree_identity,
        GHY.SOURCE.source_snapshot_from_registry,
        GHY.SOURCE.seal_exact_reference_invariants,
        GHY.SOURCE.seal_source_universe,
        GHY.SOURCE.validate_source_universe,
        KAC.CANDIDATE._load_json_bytes,
        KAC.KAC_REFERENCE._validate_source_capture,
        KAC.KAC_REFERENCE._validate_validation_derived,
        KAC.SOURCE.source_snapshot_from_registry,
        KAC.SOURCE.seal_exact_reference_invariants,
        KAC.SOURCE.seal_source_universe,
        KAC.SOURCE.validate_source_universe,
        UNION.SOURCE.source_snapshot_from_registry,
        UNION.SOURCE.validate_source_universe,
        UNION.validate_selection_envelope,
        SCOPE._require_production_callpoints,
        SCOPE.validate_reference_scope,
    )
    if (
            len(external_current) != len(_external_expected) or
            len(external_aliases) != len(_external_expected) or
            len(internal_current) != len(_internal_expected) or
            len(internal_aliases) != len(_internal_expected) or
            any(current is not expected for current, expected in zip(
                external_current, _external_expected)) or
            any(alias is not expected for alias, expected in zip(
                external_aliases, _external_expected)) or
            any(current is not expected for current, expected in zip(
                internal_current, _internal_expected)) or
            any(alias is not expected for alias, expected in zip(
                internal_aliases, _internal_expected))):
        _reject("reference-scope production callpoint binding changed")
    if len(_PRODUCTION_OPERATIONS) != len(_operations_expected) or any(
            observed is not expected for observed, expected in zip(
                _PRODUCTION_OPERATIONS, _operations_expected)):
        _reject("reference-scope production operation binding changed")
    if (
            len(direct_current) != len(_direct_expected) or
            any(current is not expected for current, expected in zip(
                direct_current, _direct_expected)) or
            _PRODUCTION_SCOPE_GUARD is not _scope_guard_expected):
        _reject("reference-scope direct scientific callpoint binding changed")
    try:
        _PRODUCTION_SCOPE_GUARD()
    except (SCOPE.ThreeDatabaseReferenceScopeRejected,
            SCOPE.ThreeDatabaseReferenceScopeUnavailable,
            SCOPE.ThreeDatabaseReferenceScopeDisagreement) as exc:
        raise ThreeDatabaseReferenceScopeRealIntegrationRejected(
            "reference-scope nested production guard rejected") from exc


def _argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=(
        "freeze the real finite 3,848-occurrence three-database scope"))
    parser.add_argument("--repo", required=True)
    parser.add_argument("--anyonwiki-root", required=True)
    parser.add_argument("--ghy-capture-root", required=True)
    parser.add_argument("--kac-source-capture", required=True)
    parser.add_argument("--kac-validation-derived", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument(
        "--run-real-freeze", action="store_true",
        help="explicitly authorize this non-routine 3,848-record real freeze")
    return parser


def main(argv=None) -> None:
    parser = _argument_parser()
    arguments = parser.parse_args(argv)
    if not arguments.run_real_freeze:
        parser.error("--run-real-freeze is required; default is no run")
    _require_production_callpoints()
    binding = _PRODUCTION_REQUIRE_BINDING(
        repo=arguments.repo, anyonwiki_root=arguments.anyonwiki_root,
        ghy_capture_root=arguments.ghy_capture_root,
        kac_source_capture=arguments.kac_source_capture,
        kac_validation_derived=arguments.kac_validation_derived,
        environment=os.environ)
    commit = _PRODUCTION_REQUIRE_CLEAN(binding["repo"])
    output_root = _PRODUCTION_FRESH_OUTPUT(
        arguments.output_dir, binding, os.environ)
    source_registry = _PRODUCTION_LOAD_REGISTRY()
    usage_before = resource.getrusage(resource.RUSAGE_SELF)
    wall_started = time.perf_counter_ns()
    cpu_started = time.process_time_ns()
    document, telemetry, calls = _PRODUCTION_EXECUTE_PIPELINE(
        binding, output_root, source_registry)
    _PRODUCTION_REQUIRE_SAME(binding["repo"], commit)
    wall_elapsed = time.perf_counter_ns() - wall_started
    cpu_elapsed = time.process_time_ns() - cpu_started
    usage_after = resource.getrusage(resource.RUSAGE_SELF)
    if calls != {key: 1 for key in calls}:
        _reject("reference-scope reported a non-once execution topology")

    print(
        "three_database_reference_scope_real_integration=PASS commit=%s "
        "scope_id=%s records=3848 sources=2745/677/426 "
        "roles=2659/110/653/426 selectors=110/22/130 "
        "generators=1/1/1 initial_union_select=1 scope_freeze=1 "
        "post_scratch_reopen=1 stage_count=%d "
        "wall_nanoseconds_observed=%d cpu_nanoseconds_observed=%d "
        "process_peak_rss_native_units_before=%d "
        "process_peak_rss_native_units_after=%d rss_native_unit=%s "
        "runtime_fingerprint_sha256=%s telemetry_verdict_authority=false "
        "independent_source_replay=false full_native_composition=false "
        "candidate_comparison=false c4=0 c5=0 julia_sp2=0 "
        "source_authentication_authority=false "
        "native_profile_reproduction_authority=false "
        "category_equivalence_authority=false "
        "three_database_unmatched_verdict_authority=false "
        "novelty_authority=false admission_authority=false "
        "release_authority=false writer_authority=false "
        "product_authority=false authority=%s" % (
            commit, document["scope_id"], len(telemetry), wall_elapsed,
            cpu_elapsed, int(usage_before.ru_maxrss),
            int(usage_after.ru_maxrss),
            "bytes_on_darwin_kibibytes_on_linux_platform_defined_elsewhere",
            binding["runtime_fingerprint_sha256"], OBSERVATION_AUTHORITY))


if __name__ == "__main__":
    main()
