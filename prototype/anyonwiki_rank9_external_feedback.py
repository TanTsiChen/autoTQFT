#!/usr/bin/env python3
"""Run frozen AnyonWiki rank-nine feedback scopes through the existing lane.

This module does not open AnyonWiki, construct a product candidate, or create a
new mathematical comparison route.  A caller must first freeze its source-
blind product denominator and only then provide the already-live primary and
independent exact-parser sessions used by the existing causal modular coverage
campaign.  The returned stage timings and process peak-RSS observations are
diagnostic only and are excluded from :func:`scientific_projection`.
"""

from __future__ import annotations

from contextlib import contextmanager
import copy
import hashlib
import platform
from pathlib import Path
import resource
import time
from typing import Any, Callable

import jsonschema

import anyonwiki_sl2_exact_source_parse_independent_profile as SOURCE_I
import anyonwiki_sl2_exact_source_parse_primary_profile as SOURCE_P
import canonical_identity as CI
import solver_verifier_causal_external_modular_coverage_campaign as CAMPAIGN


MANIFEST_PATH = Path(__file__).with_name("campaigns").joinpath(
    "anyonwiki_rank9_external_feedback_v1.json")
SCHEMA_PATH = Path(__file__).with_name("schemas").joinpath(
    "anyonwiki_rank9_external_feedback_manifest_v1_candidate.schema.json")
SOURCE_REGISTRY_PATH = Path(__file__).resolve().parent.parent.joinpath(
    "sources", "manifest.json")

MANIFEST_SCHEMA = "anyonwiki-rank9-external-feedback-manifest@v1-candidate"
MANIFEST_PREFIX = "anyonwiki-rank9-external-feedback-manifest-sha256:"
FROZEN_MANIFEST_ID = (
    MANIFEST_PREFIX +
    "be561cbbbf3a0888f285c1420d3ff9254542ebcec4a51c67f61a1555297e4ec3")
RUN_SCHEMA = "anyonwiki-rank9-external-feedback-run@v1-candidate"
RUN_PREFIX = "anyonwiki-rank9-external-feedback-run-sha256:"
AUTHORITY = (
    "registered_rank9_external_feedback_process_local_campaign_payload_and_"
    "verdict_inert_telemetry_only_no_durable_replay_execution_provenance_or_"
    "scientific_verdict")
_SERIALIZED_EXECUTION_PROVENANCE = (
    "process_local_live_route_not_independently_replayable")
_PRODUCTION_CAMPAIGN_RUNNER = (
    CAMPAIGN.run_campaign_with_live_independent_worker)

_STAGES = (
    "CAMPAIGN_TOTAL",
    "PRIMARY_SOURCE_PROFILE_BUILD",
    "INDEPENDENT_SOURCE_PROFILE_BUILD",
)
_FALSE_FIELDS = (
    "scientific_verdict_authority",
    "source_truth_authority",
    "source_correctness_authority",
    "reproduction_authority",
    "category_mapping_authority",
    "category_equivalence_authority",
    "external_error_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
    "novelty_authority",
    "scientific_census_authority",
    "source_universe_completeness_authority",
    "durable_replay_authority",
    "execution_provenance_authority",
)


class AnyonWikiRank9ExternalFeedbackRejected(ValueError):
    """The frozen scope, exact denominator, or diagnostic result changed."""


def _reject(message: str) -> None:
    raise AnyonWikiRank9ExternalFeedbackRejected(message)


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise AnyonWikiRank9ExternalFeedbackRejected(
            "rank-nine feedback value is not exact JSON") from exc


def manifest_identity(body: dict[str, Any]) -> str:
    return MANIFEST_PREFIX + hashlib.sha256(CI.canonical_bytes(body)).hexdigest()


def _load_exact_json(path: Path) -> Any:
    try:
        return CI.loads_exact_json(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError) as exc:
        raise AnyonWikiRank9ExternalFeedbackRejected(
            "rank-nine feedback JSON is unavailable or non-exact: " + str(path)
        ) from exc


def load_manifest(path: str | Path = MANIFEST_PATH) -> dict[str, Any]:
    """Load the one immutable v1 selection; a reminted variant is rejected."""
    document = _load_exact_json(Path(path))
    schema = _load_exact_json(SCHEMA_PATH)
    try:
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.Draft202012Validator(schema).validate(document)
    except jsonschema.exceptions.SchemaError as exc:
        raise AnyonWikiRank9ExternalFeedbackRejected(
            "rank-nine feedback schema is malformed") from exc
    except jsonschema.exceptions.ValidationError as exc:
        raise AnyonWikiRank9ExternalFeedbackRejected(
            "rank-nine feedback manifest violates schema: " + exc.message
        ) from exc
    if document["manifest_id"] != manifest_identity(document["body"]):
        _reject("rank-nine feedback manifest ID does not bind its body")
    if document["manifest_id"] != FROZEN_MANIFEST_ID:
        _reject("rank-nine feedback v1 selection is not the frozen manifest")
    return _copy_exact(document)


def _record_index(manifest: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {
        row["record_id"]: row
        for row in manifest["body"]["cohort"]["records"]
    }


def _scope(manifest: dict[str, Any], scope_id: str) -> dict[str, Any]:
    if not isinstance(scope_id, str):
        _reject("rank-nine feedback scope ID must be a string")
    matches = [
        row for row in manifest["body"]["execution_scopes"]
        if row["scope_id"] == scope_id
    ]
    if len(matches) != 1:
        _reject("rank-nine feedback accepts only one registered exact scope")
    return matches[0]


def _source_registry_binding(manifest: dict[str, Any]):
    registry = _load_exact_json(SOURCE_REGISTRY_PATH)
    try:
        source = registry["sources"]["anyonwiki"]
        contract = source["source_universe_contract"]
        snapshot = source["public_membership_snapshot"]
        observed = {
            "source_id": "anyonwiki",
            "git_head": source["git_head"],
            "public_membership_snapshot_identity": snapshot["identity"],
            "public_membership_snapshot_sha256": snapshot["sha256"],
            "source_universe_contract_id": contract["id"],
            "source_universe_contract_schema": contract["schema"],
            "source_universe_contract_sha256": contract["sha256"],
        }
    except (KeyError, TypeError) as exc:
        raise AnyonWikiRank9ExternalFeedbackRejected(
            "committed AnyonWiki source registry binding is malformed") from exc
    expected = manifest["body"]["source_binding"]
    if observed != expected:
        _reject("frozen benchmark source pin differs from sources/manifest.json")
    return registry, {
        "identity_kind": "external_tree_sha256",
        "identity": expected["public_membership_snapshot_identity"],
        "sha256": expected["public_membership_snapshot_sha256"],
    }


class _DefaultProbe:
    def snapshot(self) -> tuple[int, int, int]:
        return (
            time.perf_counter_ns(),
            time.process_time_ns(),
            int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),
        )


class _Telemetry:
    def __init__(self, probe=None):
        self._probe = probe if probe is not None else _DefaultProbe()
        self._rows = {
            stage: {
                "call_count": 0,
                "wall_nanoseconds_observed": 0,
                "cpu_nanoseconds_observed": 0,
                "process_peak_rss_native_units_before": None,
                "process_peak_rss_native_units_after_max": None,
            }
            for stage in _STAGES
        }

    def observe(self, stage: str, operation: Callable[[], Any]) -> Any:
        if stage not in self._rows:
            _reject("unregistered telemetry stage")
        before = self._probe.snapshot()
        if (
                not isinstance(before, tuple) or len(before) != 3 or
                any(type(value) is not int or value < 0 for value in before)):
            _reject("telemetry probe returned a malformed snapshot")
        try:
            return operation()
        finally:
            after = self._probe.snapshot()
            if (
                    not isinstance(after, tuple) or len(after) != 3 or
                    any(type(value) is not int or value < 0 for value in after) or
                    after[0] < before[0] or after[1] < before[1]):
                _reject("telemetry probe clocks are malformed or non-monotone")
            row = self._rows[stage]
            row["call_count"] += 1
            row["wall_nanoseconds_observed"] += after[0] - before[0]
            row["cpu_nanoseconds_observed"] += after[1] - before[1]
            if row["process_peak_rss_native_units_before"] is None:
                row["process_peak_rss_native_units_before"] = before[2]
            prior = row["process_peak_rss_native_units_after_max"]
            row["process_peak_rss_native_units_after_max"] = max(
                after[2], after[2] if prior is None else prior)

    def document(self) -> dict[str, Any]:
        return {
            "verdict_inert": True,
            "platform_system": platform.system() or "UNKNOWN",
            "rss_native_unit": (
                "bytes_on_darwin_kibibytes_on_linux_platform_defined_elsewhere"),
            "stage_observations_overlap": True,
            "stages": [
                {"stage": stage, **copy.deepcopy(self._rows[stage])}
                for stage in _STAGES
            ],
        }


def _candidate_receipt(candidate: Any, role: str):
    try:
        receipt = candidate.receipt
        body = receipt["body"]
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise AnyonWikiRank9ExternalFeedbackRejected(
            role + " exact source candidate has no receipt body") from exc
    if not isinstance(body, dict):
        _reject(role + " exact source candidate receipt body is not an object")
    return receipt, body


def _closure_json(closure, reference, role, label):
    try:
        raw = closure[reference["artifact_id"]]
    except (KeyError, TypeError) as exc:
        raise AnyonWikiRank9ExternalFeedbackRejected(
            role + " candidate omits its " + label + " artifact") from exc
    if (
            not isinstance(raw, bytes) or
            len(raw) != reference.get("byte_count") or
            hashlib.sha256(raw).hexdigest() != reference.get("sha256")):
        _reject(role + " candidate changed its " + label + " artifact bytes")
    try:
        return CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeError, ValueError) as exc:
        raise AnyonWikiRank9ExternalFeedbackRejected(
            role + " candidate " + label + " is not exact JSON") from exc


def _validate_candidate_source_pin(
        candidate, receipt, body, role, expected_snapshot):
    expected_type = (
        SOURCE_P.AnyonWikiSL2PrimaryParseCandidate if role == "primary" else
        SOURCE_I.AnyonWikiSL2IndependentParseCandidate)
    if type(candidate) is not expected_type:
        _reject(role + " production source candidate is not the exact parser type")
    try:
        SOURCE_P.CONTRACT.validate_receipt(receipt)
        closure = candidate.artifact_closure()
        profile_reference = body["bindings"]["source_inventory_profile"]
        closure_reference = body["bindings"][
            "source_inventory_closure_manifest"]
        profile = _closure_json(
            closure, profile_reference, role, "source inventory profile")
        SOURCE_P.NATIVE.validate_profile(profile)
        closure_manifest = _closure_json(
            closure, closure_reference, role, "source inventory closure")
        occurrence = profile["body"]["source_occurrence"]
        snapshot_reference = occurrence["source_snapshot"]
        snapshot = _closure_json(
            closure, snapshot_reference, role, "source snapshot binding")
    except (KeyError, TypeError, ValueError) as exc:
        raise AnyonWikiRank9ExternalFeedbackRejected(
            role + " candidate source-pin closure is malformed") from exc
    if (
            not isinstance(closure_manifest, dict) or
            closure_manifest.get("source_inventory_profile") !=
            profile_reference or
            occurrence.get("source_id") != "anyonwiki" or
            occurrence.get("source_local_occurrence_id") !=
            body["source_record_id"] or
            snapshot != expected_snapshot):
        _reject(role + " candidate is not joined to the frozen source pin")


def _validate_candidate(
        candidate: Any, record: dict[str, Any], role: str, *,
        expected_snapshot, production_route: bool) -> None:
    receipt, body = _candidate_receipt(candidate, role)
    try:
        blocks = body["blocks"]
        counts = body["counts"]
        observed_h = sum(len(block["h_vectors"]) for block in blocks)
    except (KeyError, TypeError) as exc:
        raise AnyonWikiRank9ExternalFeedbackRejected(
            role + " exact source candidate has malformed structural counts") from exc
    if (
            body.get("source_id") != "anyonwiki" or
            body.get("source_record_id") != record["record_id"] or
            body.get("rank") != record["categorical_rank"] or
            not isinstance(blocks, list) or
            len(blocks) != record["physical_s_block_count"] or
            counts.get("block_count") != record["physical_s_block_count"] or
            observed_h != record["source_assertion_count"] or
            counts.get("h_vector_count") != record["source_assertion_count"]):
        _reject(role + " exact source candidate changed the frozen denominator")
    if production_route:
        _validate_candidate_source_pin(
            candidate, receipt, body, role, expected_snapshot)


class _PrimaryScopeSession(SOURCE_P.AnyonWikiSL2PrimaryParseSession):
    __slots__ = (
        "_delegate", "_record_ids", "_records", "_telemetry",
        "_expected_snapshot", "_production_route", "builds")

    def __init__(
            self, delegate, record_ids, records, telemetry,
            expected_snapshot, production_route):
        self._delegate = delegate
        self._record_ids = tuple(record_ids)
        self._records = records
        self._telemetry = telemetry
        self._expected_snapshot = expected_snapshot
        self._production_route = production_route
        self.builds: list[str] = []

    def supported_record_ids(self):
        return self._record_ids

    def build(self, record_id):
        if record_id not in self._records or record_id not in self._record_ids:
            _reject("primary build escaped the registered rank-nine scope")
        candidate = self._telemetry.observe(
            "PRIMARY_SOURCE_PROFILE_BUILD",
            lambda: self._delegate.build(record_id))
        _validate_candidate(
            candidate, self._records[record_id], "primary",
            expected_snapshot=self._expected_snapshot,
            production_route=self._production_route)
        self.builds.append(record_id)
        return candidate


class _IndependentScopeSession(
        SOURCE_I.AnyonWikiSL2IndependentParseSession):
    __slots__ = (
        "_delegate", "_record_ids", "_records", "_telemetry",
        "_expected_snapshot", "_production_route", "builds")

    def __init__(
            self, delegate, record_ids, records, telemetry,
            expected_snapshot, production_route):
        self._delegate = delegate
        self._record_ids = tuple(record_ids)
        self._records = records
        self._telemetry = telemetry
        self._expected_snapshot = expected_snapshot
        self._production_route = production_route
        self.builds: list[str] = []

    def supported_record_ids(self):
        return self._record_ids

    @contextmanager
    def live_record_stream(self):
        with self._delegate.live_record_stream():
            yield self

    def build(self, record_id):
        if record_id not in self._records or record_id not in self._record_ids:
            _reject("independent build escaped the registered rank-nine scope")
        candidate = self._telemetry.observe(
            "INDEPENDENT_SOURCE_PROFILE_BUILD",
            lambda: self._delegate.build(record_id))
        _validate_candidate(
            candidate, self._records[record_id], "independent",
            expected_snapshot=self._expected_snapshot,
            production_route=self._production_route)
        self.builds.append(record_id)
        return candidate


def _validate_live_domains(
        primary_session, independent_session, manifest, *, production_route):
    primary_ok = (
        type(primary_session) is SOURCE_P.AnyonWikiSL2PrimaryParseSession
        if production_route else
        isinstance(primary_session, SOURCE_P.AnyonWikiSL2PrimaryParseSession))
    independent_ok = (
        type(independent_session) is SOURCE_I.AnyonWikiSL2IndependentParseSession
        if production_route else
        isinstance(
            independent_session,
            SOURCE_I.AnyonWikiSL2IndependentParseSession))
    if not primary_ok or not independent_ok:
        _reject("rank-nine feedback requires the existing live parser sessions")
    primary_ids = tuple(primary_session.supported_record_ids())
    independent_ids = tuple(independent_session.supported_record_ids())
    if (
            primary_ids != independent_ids or
            len(primary_ids) != len(set(primary_ids))):
        _reject("primary and independent live source domains differ")
    cohort_ids = tuple(_record_index(manifest))
    if any(record_id not in primary_ids for record_id in cohort_ids):
        _reject("live source domain omits part of the frozen nine-record selection")
    if not production_route:
        return None

    registry, expected_snapshot = _source_registry_binding(manifest)
    try:
        primary_universe, primary_records, _primary_items = (
            SOURCE_P.INVENTORY._source_only_universe(
                primary_session._inventory._universe, registry))
        independent_universe, independent_records, _independent_items = (
            SOURCE_I.INVENTORY._source_only_universe(
                independent_session._inventory._universe, registry))
    except (AttributeError, KeyError, TypeError, ValueError, RuntimeError) as exc:
        raise AnyonWikiRank9ExternalFeedbackRejected(
            "live parser source-universe closure failed exact replay") from exc
    binding = manifest["body"]["source_binding"]
    if (
            primary_universe != independent_universe or
            primary_records.keys() != independent_records.keys() or
            primary_universe["body"].get("snapshot") != expected_snapshot or
            primary_universe["body"].get("universe_definition_id") !=
            binding["source_universe_contract_id"] or
            any(record_id not in primary_records for record_id in cohort_ids)):
        _reject("live primary/independent universes differ from the frozen pin")
    return expected_snapshot


def _campaign_summary(campaign: dict[str, Any]) -> dict[str, Any]:
    return _copy_exact({
        "product_denominator": campaign["product_denominator"],
        "source_denominator": campaign["source_denominator"],
        "outcome_counts": campaign["outcome_counts"],
        "exact_comparison_count": campaign["exact_comparison_count"],
        "complete_fibre_preparation_count": campaign[
            "complete_fibre_preparation_count"],
    })


def _run_identity(body: dict[str, Any]) -> str:
    return RUN_PREFIX + hashlib.sha256(CI.canonical_bytes(body)).hexdigest()


def scientific_projection(result: dict[str, Any]) -> dict[str, Any]:
    """Return the exact campaign projection, excluding all telemetry."""
    validated = validate_run_result(result)
    body = validated["body"]
    return _copy_exact({
        "manifest_id": body["manifest_id"],
        "scope_id": body["scope_id"],
        "execution_provenance": body["execution_provenance"],
        "source_pin_join_evidence_persisted": body[
            "source_pin_join_evidence_persisted"],
        "selected_denominator": body["selected_denominator"],
        "campaign_result": body["campaign_result"],
        "campaign_result_sha256": body["campaign_result_sha256"],
        "campaign_summary": body["campaign_summary"],
        "scope_execution": body["scope_execution"],
        "authority_boundaries": body["authority_boundaries"],
    })


def validate_run_result(value: Any) -> dict[str, Any]:
    result = _copy_exact(value)
    if (
            not isinstance(result, dict) or set(result) != {
                "schema", "run_id", "body"} or
            result["schema"] != RUN_SCHEMA or
            result["run_id"] != _run_identity(result["body"])):
        _reject("rank-nine feedback run envelope changed")
    body = result["body"]
    if not isinstance(body, dict) or set(body) != {
            "authority", "manifest_id", "scope_id", "execution_provenance",
            "source_pin_join_evidence_persisted", "selected_denominator",
            "campaign_result",
            "campaign_result_sha256", "campaign_summary", "scope_execution",
            "telemetry", "counters", "authority_boundaries"}:
        _reject("rank-nine feedback run body changed")
    manifest = load_manifest()
    scope = _scope(manifest, body["scope_id"])
    if (
            body["authority"] != AUTHORITY or
            body["manifest_id"] != manifest["manifest_id"] or
            body["execution_provenance"] !=
                _SERIALIZED_EXECUTION_PROVENANCE or
            body["source_pin_join_evidence_persisted"] is not False or
            body["selected_denominator"] != {
                "record_ids": scope["record_ids"], **scope["totals"]} or
            body["authority_boundaries"] != {
                field: False for field in _FALSE_FIELDS}):
        _reject("rank-nine feedback run changed its frozen scope or authority")
    execution = body["scope_execution"]
    if execution != {
            "selected_scope_exactly_accounted": True,
            "pilot_only": scope["pilot_only"],
            "full_frozen_nine_record_selection_executed": scope[
                "full_frozen_selection_execution"],
            "scientific_benchmark_completion_authority": False}:
        _reject("rank-nine feedback scope completion semantics changed")
    try:
        campaign = CAMPAIGN._validate_result(body["campaign_result"])
    except (ValueError, TypeError) as exc:
        raise AnyonWikiRank9ExternalFeedbackRejected(
            "embedded process-local campaign evidence failed replay") from exc
    expected_campaign_hash = hashlib.sha256(
        CI.canonical_bytes(campaign)).hexdigest()
    summary = _campaign_summary(campaign)
    if (
            body["campaign_result_sha256"] != expected_campaign_hash or
            body["campaign_summary"] != summary or
            summary["source_denominator"] != {
                "record_ids": scope["record_ids"],
                "record_count": scope["totals"]["record_count"],
                "assertion_count": scope["totals"]["source_assertion_count"]}):
        _reject("rank-nine feedback campaign summary changed its denominator")
    comparisons = summary["exact_comparison_count"]
    preparations = summary["complete_fibre_preparation_count"]
    counters = body["counters"]
    if (
            type(comparisons) is not int or type(preparations) is not int or
            not 0 <= preparations <= comparisons or
            counters != {
                "record_build_count": {
                    "primary": scope["totals"]["record_count"],
                    "independent": scope["totals"]["record_count"],
                },
                "source_assertion_count": scope["totals"][
                    "source_assertion_count"],
                "exact_comparison_count": comparisons,
                "complete_fibre_preparation_count": preparations,
                "fibre_cache_hit_count": comparisons - preparations,
                "fibre_cache_miss_count": preparations,
            }):
        _reject("rank-nine feedback fibre/cache counters changed")
    telemetry = body["telemetry"]
    if (
            not isinstance(telemetry, dict) or set(telemetry) != {
                "verdict_inert", "platform_system", "rss_native_unit",
                "stage_observations_overlap", "stages"} or
            telemetry["verdict_inert"] is not True or
            telemetry["stage_observations_overlap"] is not True or
            not isinstance(telemetry["platform_system"], str) or
            not telemetry["platform_system"] or
            telemetry["rss_native_unit"] != (
                "bytes_on_darwin_kibibytes_on_linux_platform_defined_elsewhere") or
            not isinstance(telemetry["stages"], list) or
            [row.get("stage") for row in telemetry["stages"]] != list(_STAGES)):
        _reject("rank-nine feedback telemetry envelope changed")
    expected_calls = {
        "CAMPAIGN_TOTAL": 1,
        "PRIMARY_SOURCE_PROFILE_BUILD": scope["totals"]["record_count"],
        "INDEPENDENT_SOURCE_PROFILE_BUILD": scope["totals"]["record_count"],
    }
    for row in telemetry["stages"]:
        if (
                not isinstance(row, dict) or set(row) != {
                    "stage", "call_count", "wall_nanoseconds_observed",
                    "cpu_nanoseconds_observed",
                    "process_peak_rss_native_units_before",
                    "process_peak_rss_native_units_after_max"} or
                row["call_count"] != expected_calls[row["stage"]] or
                any(type(row[field]) is not int or row[field] < 0 for field in (
                    "wall_nanoseconds_observed", "cpu_nanoseconds_observed",
                    "process_peak_rss_native_units_before",
                    "process_peak_rss_native_units_after_max")) or
                row["process_peak_rss_native_units_after_max"] <
                row["process_peak_rss_native_units_before"]):
            _reject("rank-nine feedback stage telemetry changed")
    return result


def _run_scope_impl(
        scope_id: str, *, resolved_package, product_domain_rows,
        product_executions,
        primary_session: SOURCE_P.AnyonWikiSL2PrimaryParseSession,
        independent_session: SOURCE_I.AnyonWikiSL2IndependentParseSession,
        campaign_runner, production_route, telemetry_probe=None):
    manifest = load_manifest()
    selected = _scope(manifest, scope_id)
    records = _record_index(manifest)
    selected_ids = tuple(selected["record_ids"])
    expected_snapshot = _validate_live_domains(
        primary_session, independent_session, manifest,
        production_route=production_route)

    telemetry = _Telemetry(telemetry_probe)
    primary = _PrimaryScopeSession(
        primary_session, selected_ids, records, telemetry,
        expected_snapshot, production_route)
    independent = _IndependentScopeSession(
        independent_session, selected_ids, records, telemetry,
        expected_snapshot, production_route)
    campaign = telemetry.observe(
        "CAMPAIGN_TOTAL",
        lambda: campaign_runner(
            resolved_package, product_domain_rows, product_executions,
            primary, independent))
    try:
        campaign = CAMPAIGN._validate_result(campaign)
    except (ValueError, TypeError) as exc:
        raise AnyonWikiRank9ExternalFeedbackRejected(
            "existing campaign rejected the rank-nine feedback result") from exc
    if primary.builds != list(selected_ids) or independent.builds != list(
            selected_ids):
        _reject("rank-nine feedback did not build each selected record once")
    expected_source = {
        "record_ids": list(selected_ids),
        "record_count": selected["totals"]["record_count"],
        "assertion_count": selected["totals"]["source_assertion_count"],
    }
    if campaign["source_denominator"] != expected_source:
        _reject("existing campaign changed the selected assertion denominator")

    comparisons = campaign["exact_comparison_count"]
    preparations = campaign["complete_fibre_preparation_count"]
    body = {
        "authority": AUTHORITY,
        "manifest_id": manifest["manifest_id"],
        "scope_id": selected["scope_id"],
        "execution_provenance": _SERIALIZED_EXECUTION_PROVENANCE,
        "source_pin_join_evidence_persisted": False,
        "selected_denominator": {
            "record_ids": list(selected_ids),
            **copy.deepcopy(selected["totals"]),
        },
        "campaign_result": campaign,
        "campaign_result_sha256": hashlib.sha256(
            CI.canonical_bytes(campaign)).hexdigest(),
        "campaign_summary": _campaign_summary(campaign),
        "scope_execution": {
            "selected_scope_exactly_accounted": True,
            "pilot_only": selected["pilot_only"],
            "full_frozen_nine_record_selection_executed": selected[
                "full_frozen_selection_execution"],
            "scientific_benchmark_completion_authority": False,
        },
        "telemetry": telemetry.document(),
        "counters": {
            "record_build_count": {
                "primary": len(primary.builds),
                "independent": len(independent.builds),
            },
            "source_assertion_count": campaign["source_denominator"][
                "assertion_count"],
            "exact_comparison_count": comparisons,
            "complete_fibre_preparation_count": preparations,
            "fibre_cache_hit_count": comparisons - preparations,
            "fibre_cache_miss_count": preparations,
        },
        "authority_boundaries": {field: False for field in _FALSE_FIELDS},
    }
    result = {"schema": RUN_SCHEMA, "run_id": _run_identity(body), "body": body}
    return validate_run_result(result)


def run_scope(
        scope_id: str, *, resolved_package, product_domain_rows,
        product_executions,
        primary_session: SOURCE_P.AnyonWikiSL2PrimaryParseSession,
        independent_session: SOURCE_I.AnyonWikiSL2IndependentParseSession,
        telemetry_probe=None) -> dict[str, Any]:
    """Run one registered scope through the hard-bound exact production route.

    The caller must invoke this only after source-blind product freeze.  No
    timeout, RAM cap, record truncation, assertion truncation, fibre truncation,
    or injectable campaign-runner option exists on this production API.
    ``PROFILE_TRIO_PILOT`` never represents execution of the full frozen
    nine-record benchmark selection.
    """
    if (CAMPAIGN.run_campaign_with_live_independent_worker is not
            _PRODUCTION_CAMPAIGN_RUNNER):
        _reject("rank-nine feedback production campaign runner changed")
    return _run_scope_impl(
        scope_id,
        resolved_package=resolved_package,
        product_domain_rows=product_domain_rows,
        product_executions=product_executions,
        primary_session=primary_session,
        independent_session=independent_session,
        campaign_runner=_PRODUCTION_CAMPAIGN_RUNNER,
        production_route=True,
        telemetry_probe=telemetry_probe)


def _run_scope_for_test(
        scope_id: str, *, resolved_package, product_domain_rows,
        product_executions, primary_session, independent_session,
        campaign_runner, telemetry_probe=None):
    """Private nonproduction seam; its result cannot claim the production route."""
    return _run_scope_impl(
        scope_id,
        resolved_package=resolved_package,
        product_domain_rows=product_domain_rows,
        product_executions=product_executions,
        primary_session=primary_session,
        independent_session=independent_session,
        campaign_runner=campaign_runner,
        production_route=False,
        telemetry_probe=telemetry_probe)
