#!/usr/bin/env python3
"""Run the frozen Kac rank-15 exact-N feedback workload in exact stages.

Both live entrypoints are deliberately hard-bound to the existing primary Kac
native-profile session, its independent replay session, the current exact N
validity replay, and the proposal-only compact SAT canonicalizer.  The full
entrypoint then uses the existing two-implementation complete based-ring
fibre; the canonicalization checkpoint stops before every fibre.  Neither has
a subset, timeout, rank, mapping-count, or memory-cap option.

The compact result is process-local workload evidence.  It does not retain the
source closure, canonicalization proof blobs, or the complete fibre witnesses,
so it has no durable replay or execution-provenance authority.  In particular,
based-ring profile agreement is never category equivalence.
"""

from __future__ import annotations

import copy
import hashlib
import platform
from pathlib import Path
import resource
import time
from typing import Any, Callable

import jsonschema

import atlas_n_primary_artifact as N_ARTIFACT
import based_ring_canonical_sat as CANONICAL
import based_ring_canonicalization_integration as CANONICAL_INTEGRATION
import canonical_identity as CI
import external_record_native_claim_profile as NATIVE
import external_record_native_claim_profile_kac as SOURCE_PRIMARY
import external_record_native_claim_profile_kac_independent as SOURCE_INDEPENDENT
import solver_verifier_complete_based_ring_isomorphism as FIBRE


MANIFEST_PATH = Path(__file__).with_name("campaigns").joinpath(
    "kac_rank15_external_feedback_v1.json")
SCHEMA_PATH = Path(__file__).with_name("schemas").joinpath(
    "kac_rank15_external_feedback_manifest_v1_candidate.schema.json")
SOURCE_REGISTRY_PATH = Path(__file__).resolve().parent.parent.joinpath(
    "sources", "manifest.json")

MANIFEST_SCHEMA = "kac-rank15-external-feedback-manifest@v1-candidate"
MANIFEST_PREFIX = "kac-rank15-external-feedback-manifest-sha256:"
FROZEN_MANIFEST_ID = (
    MANIFEST_PREFIX +
    "8d986c185ba643955a637e2266d7b8194fd9c72889e25da4adcd16133526b69f")
RUN_SCHEMA = "kac-rank15-external-feedback-run@v1-candidate"
RUN_PREFIX = "kac-rank15-external-feedback-run-sha256:"
AUTHORITY = (
    "process_local_rank15_exact_n_canonicalization_and_complete_fibre_"
    "workload_summary_with_verdict_inert_telemetry_only_no_durable_replay_"
    "execution_provenance_or_category_equivalence_authority")
CHECKPOINT_SCHEMA = (
    "kac-rank15-external-feedback-canonicalization-checkpoint@v1-candidate")
CHECKPOINT_PREFIX = (
    "kac-rank15-external-feedback-canonicalization-checkpoint-sha256:")
CHECKPOINT_AUTHORITY = (
    "process_local_full_frozen_eleven_record_exact_n_proposal_only_"
    "canonicalization_checkpoint_with_zero_fibre_calls_and_verdict_inert_"
    "telemetry_only_no_durable_replay_execution_provenance_reproduction_"
    "full_benchmark_or_category_equivalence_authority")
SERIALIZED_EXECUTION_PROVENANCE = (
    "process_local_live_route_not_independently_replayable")
CANONICAL_ROUTE = (
    "compact_sat_complete_minimizer_proposal_with_direct_and_drup_replay")

_STAGES = (
    "BENCHMARK_TOTAL",
    "PRIMARY_SOURCE_PROFILE_BUILD",
    "INDEPENDENT_SOURCE_PROFILE_REPLAY",
    "EXACT_N_DERIVATION",
    "EXACT_N_VALIDITY_REPLAY",
    "EXACT_N_CANONICALIZATION",
    "COMPLETE_FIBRE_ALL_PAIRS",
)
_FALSE_FIELDS = (
    "scientific_verdict_authority",
    "source_truth_authority",
    "source_correctness_authority",
    "source_universe_completeness_authority",
    "exact_s_reconstruction_authority",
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
    "durable_replay_authority",
    "execution_provenance_authority",
)
_CHECKPOINT_FALSE_FIELDS = _FALSE_FIELDS + (
    "complete_fibre_execution_authority",
    "full_benchmark_completion_authority",
)


class KacRank15ExternalFeedbackRejected(ValueError):
    """The frozen denominator, exact route, or no-authority boundary changed."""


def _reject(message: str) -> None:
    raise KacRank15ExternalFeedbackRejected(message)


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise KacRank15ExternalFeedbackRejected(
            "Kac rank-15 feedback value is not exact JSON") from exc


def _sha256(value: Any) -> str:
    return hashlib.sha256(CI.canonical_bytes(value)).hexdigest()


def _load_exact_json(path: Path) -> Any:
    try:
        return CI.loads_exact_json(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError) as exc:
        raise KacRank15ExternalFeedbackRejected(
            "Kac rank-15 feedback JSON is unavailable or non-exact: " +
            str(path)) from exc


def manifest_identity(body: dict[str, Any]) -> str:
    return MANIFEST_PREFIX + _sha256(body)


def _record_ids(manifest: dict[str, Any]) -> tuple[str, ...]:
    return tuple(
        row["record_id"] for row in manifest["body"]["cohort"]["records"])


def _record_index(manifest: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {
        row["record_id"]: row
        for row in manifest["body"]["cohort"]["records"]
    }


def _validate_manifest_semantics(document: dict[str, Any]) -> None:
    body = document["body"]
    cohort = body["cohort"]
    records = cohort["records"]
    totals = cohort["totals"]
    ids = [row["record_id"] for row in records]
    if len(ids) != len(set(ids)):
        _reject("Kac rank-15 frozen records are not unique")
    additive = (
        "triangular_pair_row_count",
        "triangular_nonzero_term_count",
        "triangular_multiplicity_sum",
        "ordered_nonzero_n_row_count",
        "ordered_n_multiplicity_sum",
    )
    if (
            totals["record_count"] != len(records) or
            totals["canonicalization_count"] != len(records) or
            totals["ordered_pair_comparison_count"] != len(records) ** 2 or
            any(totals[field] != sum(row[field] for row in records)
                for field in additive)):
        _reject("Kac rank-15 frozen aggregate denominator changed")
    a1 = [row for row in records
          if row["stress_roles"] == ["A1_LEVEL14_SOURCE_BRIDGE"]]
    e8 = [row for row in records
          if row["stress_roles"] == ["DENSE_MULTIPLICITY_EIGHT"]]
    if (
            len(a1) != 1 or
            (a1[0]["algebra_type"], a1[0]["lie_rank"], a1[0]["level"]) !=
                ("A", 1, 14) or
            len(e8) != 1 or
            (e8[0]["algebra_type"], e8[0]["lie_rank"], e8[0]["level"]) !=
                ("E", 8, 5) or
            e8[0]["maximum_fusion_multiplicity"] != 8 or
            any(row["maximum_fusion_multiplicity"] > 8 for row in records)):
        _reject("Kac rank-15 A1_14 or E8_5 stress role changed")
    for row in records:
        suffix = ":%s:%d:%d" % (
            row["algebra_type"], row["lie_rank"], row["level"])
        if not row["record_id"].endswith(suffix):
            _reject("Kac rank-15 record ID differs from its query coordinates")


def load_manifest(path: str | Path = MANIFEST_PATH) -> dict[str, Any]:
    """Load the immutable eleven-record v1 workload selection."""
    document = _load_exact_json(Path(path))
    schema = _load_exact_json(SCHEMA_PATH)
    try:
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.Draft202012Validator(schema).validate(document)
    except jsonschema.exceptions.SchemaError as exc:
        raise KacRank15ExternalFeedbackRejected(
            "Kac rank-15 manifest schema is malformed") from exc
    except jsonschema.exceptions.ValidationError as exc:
        raise KacRank15ExternalFeedbackRejected(
            "Kac rank-15 manifest violates schema: " + exc.message) from exc
    if document["manifest_id"] != manifest_identity(document["body"]):
        _reject("Kac rank-15 manifest ID does not bind its body")
    if document["manifest_id"] != FROZEN_MANIFEST_ID:
        _reject("Kac rank-15 v1 selection is not the frozen manifest")
    _validate_manifest_semantics(document)
    return _copy_exact(document)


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
            _reject("unregistered Kac rank-15 telemetry stage")
        before = self._probe.snapshot()
        if (
                not isinstance(before, tuple) or len(before) != 3 or
                any(type(value) is not int or value < 0 for value in before)):
            _reject("Kac rank-15 telemetry snapshot is malformed")
        try:
            return operation()
        finally:
            after = self._probe.snapshot()
            if (
                    not isinstance(after, tuple) or len(after) != 3 or
                    any(type(value) is not int or value < 0
                        for value in after) or
                    after[0] < before[0] or after[1] < before[1]):
                _reject("Kac rank-15 telemetry clocks are non-monotone")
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


def _source_registry_binding(manifest: dict[str, Any]) -> dict[str, Any]:
    registry = _load_exact_json(SOURCE_REGISTRY_PATH)
    try:
        source = registry["sources"]["kac"]
        capture = source["source_capture_snapshot"]
        query = source["query_manifest"]
        replay = source["source_universe_replay"]
        observed = {
            "source_id": "kac",
            "source_capture_schema": capture["schema"],
            "source_capture_sha256": capture["sha256"],
            "source_capture_document_sha256": capture["document_sha256"],
            "source_capture_record_count": capture["n_records"],
            "query_manifest_id": query["id"],
            "query_manifest_schema": query["schema"],
            "query_manifest_sha256": query["sha256"],
            "source_universe_definition_id": replay["universe_definition_id"],
            "source_universe_id": replay["universe_id"],
        }
    except (KeyError, TypeError) as exc:
        raise KacRank15ExternalFeedbackRejected(
            "committed Kac source registry binding is malformed") from exc
    if observed != manifest["body"]["source_binding"]:
        _reject("frozen Kac rank-15 source binding differs from the registry")
    return source


def _selection_predicate(source_record: dict[str, Any]) -> bool:
    try:
        observation = source_record["observations"][
            source_record["canonical_observation"]]
        return (
            source_record["n_primaries"] == 15 and
            source_record["capture_depth"] ==
                "FULL_S_AND_FUSION_REQUESTED" and
            observation["fields"]["fusion"]["state"] ==
                "SOURCE_PRESENT_PARSED")
    except (KeyError, TypeError):
        return False


def _validate_live_selection(
        primary_session: SOURCE_PRIMARY.KacNativeClaimSession,
        independent_session: SOURCE_INDEPENDENT.KacNativeClaimReplaySession,
        manifest: dict[str, Any]) -> None:
    if (
            type(primary_session) is not _PRODUCTION_PRIMARY_SESSION_TYPE or
            type(independent_session) is not
                _PRODUCTION_INDEPENDENT_SESSION_TYPE):
        _reject("Kac rank-15 production run requires the exact live sessions")
    source = _PRODUCTION_SOURCE_REGISTRY_BINDING(manifest)
    try:
        primary_records = primary_session._capture_records
        independent_records = independent_session._records
        selected = tuple(
            record_id for record_id, record in primary_records.items()
            if _PRODUCTION_SELECTION_PREDICATE(record))
        primary_domain = tuple(
            _PRODUCTION_PRIMARY_SUPPORTED_IDS(primary_session))
        independent_domain = tuple(sorted(independent_records))
        universe = primary_session._universe
    except (AttributeError, KeyError, TypeError) as exc:
        raise KacRank15ExternalFeedbackRejected(
            "Kac rank-15 live source selection cannot be replayed") from exc
    if (
            selected != _PRODUCTION_RECORD_IDS(manifest) or
            primary_domain != independent_domain or
            set(primary_domain) != set(primary_records) or
            set(primary_records) != set(independent_records) or
            primary_session._source_pin != source or
            independent_session._source != source or
            universe.get("universe_id") !=
                manifest["body"]["source_binding"]["source_universe_id"] or
            universe.get("body", {}).get("universe_definition_id") !=
                manifest["body"]["source_binding"][
                    "source_universe_definition_id"]):
        _reject("Kac rank-15 live source selection differs from the frozen pin")


def _artifact_json(closure: dict[str, bytes], reference: dict[str, Any],
                   label: str) -> Any:
    try:
        raw = closure[reference["artifact_id"]]
    except (KeyError, TypeError) as exc:
        raise KacRank15ExternalFeedbackRejected(
            "Kac candidate omits " + label) from exc
    if not isinstance(raw, bytes):
        _reject("Kac candidate " + label + " is not frozen bytes")
    expected = NATIVE.artifact_reference(
        reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        _reject("Kac candidate " + label + " differs from its reference")
    try:
        return CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeError, ValueError) as exc:
        raise KacRank15ExternalFeedbackRejected(
            "Kac candidate " + label + " is not exact JSON") from exc


def _source_subject(candidate: Any, record: dict[str, Any]) -> dict[str, Any]:
    if type(candidate) is not SOURCE_PRIMARY.KacNativeClaimCandidate:
        _reject("Kac rank-15 source candidate is not the exact primary type")
    profile = candidate.profile
    closure = candidate.artifact_closure()
    try:
        NATIVE.validate_artifact_closure(profile, closure)
        occurrence = profile["body"]["source_occurrence"]
        source_record = _artifact_json(
            closure, occurrence["source_record"], "source record")
        fusion_items = [
            item for item in profile["body"]["items"]
            if item["native_item_key"] ==
                "observation:full_capture:field:fusion"]
        if len(fusion_items) != 1:
            _reject("Kac candidate has no unique full-capture fusion item")
        item = fusion_items[0]
        if item["item_kind"] != "SCIENTIFIC_ASSERTION":
            _reject("Kac full-capture fusion item is not a source assertion")
        payload = _artifact_json(
            closure, item["assertion"]["assertion_payload"],
            "fusion assertion payload")
        fusion = payload["source_field"]
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, KacRank15ExternalFeedbackRejected):
            raise
        raise KacRank15ExternalFeedbackRejected(
            "Kac rank-15 source candidate fusion closure is malformed") from exc
    if (
            payload.get("schema") !=
                SOURCE_PRIMARY.ASSERTION_PAYLOAD_SCHEMA or
            payload.get("claim_kind") != "kac_program_fusion_source_output" or
            payload.get("source_record_id") != record["record_id"] or
            payload.get("observation_key") != "full_capture" or
            fusion.get("state") != "SOURCE_PRESENT_PARSED" or
            _sha256(source_record) != record["source_record_sha256"] or
            _sha256(fusion) != record["source_fusion_field_sha256"]):
        _reject("Kac rank-15 fusion evidence differs from the frozen record")

    rows = fusion.get("rows")
    if not isinstance(rows, list):
        _reject("Kac rank-15 fusion field has no exact row list")
    coefficients: dict[tuple[int, int, int], int] = {}
    for row in rows:
        try:
            left, right = row["left"], row["right"]
            terms = row["terms"]
        except (KeyError, TypeError) as exc:
            raise KacRank15ExternalFeedbackRejected(
                "Kac rank-15 fusion row is malformed") from exc
        if (
                type(left) is not int or type(right) is not int or
                not 0 <= left <= right < 15 or not isinstance(terms, list) or
                not terms):
            _reject("Kac rank-15 fusion row leaves the triangular domain")
        for a, b in {(left, right), (right, left)}:
            for term in terms:
                try:
                    target = term["label"]
                    multiplicity = term["multiplicity"]
                except (KeyError, TypeError) as exc:
                    raise KacRank15ExternalFeedbackRejected(
                        "Kac rank-15 fusion term is malformed") from exc
                if (
                        type(target) is not int or not 0 <= target < 15 or
                        type(multiplicity) is not int or multiplicity <= 0):
                    _reject("Kac rank-15 fusion term leaves the exact domain")
                key = (a, b, target)
                prior = coefficients.get(key)
                if prior is not None and prior != multiplicity:
                    _reject("Kac commutative fusion expansion disagrees")
                coefficients[key] = multiplicity
    subject = {
        "labels": [str(index) for index in range(15)],
        "unit": "0",
        "N": [
            [str(a), str(b), str(c), multiplicity]
            for (a, b, c), multiplicity in sorted(coefficients.items())
        ],
        "zero_coefficients_implicit": True,
    }
    observed = {
        "triangular_pair_row_count": len(rows),
        "triangular_nonzero_term_count": sum(
            len(row["terms"]) for row in rows),
        "triangular_multiplicity_sum": sum(
            term["multiplicity"] for row in rows for term in row["terms"]),
        "maximum_fusion_multiplicity": max(
            term["multiplicity"] for row in rows for term in row["terms"]),
        "ordered_nonzero_n_row_count": len(subject["N"]),
        "ordered_n_multiplicity_sum": sum(row[3] for row in subject["N"]),
        "exact_subject_sha256": _sha256(subject),
    }
    if any(observed[field] != record[field] for field in observed):
        _reject("Kac rank-15 exact N differs from the frozen denominator")
    return subject


def _dual_labels(subject: dict[str, Any]) -> list[str]:
    unit = subject["unit"]
    tensor = {tuple(row[:3]): row[3] for row in subject["N"]}
    dual = []
    for left in subject["labels"]:
        partners = [
            right for right in subject["labels"]
            if tensor.get((left, right, unit), 0) == 1]
        if len(partners) != 1:
            _reject("Kac exact N does not determine one simple dual")
        dual.append(partners[0])
    return dual


def _logical_n(subject: dict[str, Any]) -> dict[str, Any]:
    blob = {
        "schema": N_ARTIFACT.BLOB_SCHEMA,
        "encoding_profile": N_ARTIFACT.SPARSE_ENCODING,
        "basis_labels": list(subject["labels"]),
        "unit_label": subject["unit"],
        "dual_labels": _dual_labels(subject),
        "coordinate_order": N_ARTIFACT.COORDINATE_ORDER,
        "fusion_convention": N_ARTIFACT.FUSION_CONVENTION,
        "value_language": N_ARTIFACT.VALUE_LANGUAGE,
        "omitted_coordinate_semantics":
            N_ARTIFACT.SPARSE_OMISSION_SEMANTICS,
        "fusion_coefficients": [
            {"a": row[0], "b": row[1], "c": row[2], "n": row[3]}
            for row in subject["N"]
        ],
    }
    return _PRODUCTION_N_DECODE(
        CI.canonical_bytes(blob))["logical_presentation"]


def _run_n_validity(subject: dict[str, Any]) -> dict[str, Any]:
    logical = _PRODUCTION_LOGICAL_N(subject)
    admission = _PRODUCTION_N_BUILD_ADMISSION(logical)
    _PRODUCTION_N_REPLAY_ADMISSION(admission)
    if admission["payload"]["outcome"] != "PROVED_VALID":
        _reject("Kac rank-15 exact N failed the two-path validity replay")
    return {
        "n_validity_outcome": "PROVED_VALID",
        "logical_n_id": logical["id"],
    }


def _run_canonicalization(subject: dict[str, Any]) -> dict[str, Any]:
    certificate, blobs = _PRODUCTION_CANONICAL_PROPOSE(
        subject["labels"], subject["unit"], subject["N"])
    certificate = _PRODUCTION_CANONICAL_VALIDATE(certificate, blobs)
    payload = certificate["canonical_payload"]
    return {
        "canonicalization_route": CANONICAL_ROUTE,
        "canonical_payload_sha256": _sha256(payload),
        "canonical_automorphism_order": payload["automorphism_order"],
        "canonicalization_proposal_only": True,
        "category_equivalence_authority": False,
    }


def _run_fibre(left: dict[str, Any], right: dict[str, Any]) -> dict[str, Any]:
    fibre = _PRODUCTION_FIBRE_ENUMERATE(
        left["subject"], right["subject"])
    return {
        "mapping_count": fibre["mapping_count"],
        "primary_enumerated_candidate_bijection_count": fibre[
            "enumerated_candidate_bijection_count"],
        "independent_enumerated_candidate_bijection_count": fibre[
            "independent_enumerated_candidate_bijection_count"],
        "primary_independent_exact_fibre_equal": fibre[
            "primary_independent_exact_fibre_equal"],
    }


class _ProductionSourceWorker:
    def __init__(self, primary, independent):
        self._primary = primary
        self._independent = independent

    def __call__(self, record: dict[str, Any], telemetry: _Telemetry):
        candidate = telemetry.observe(
            "PRIMARY_SOURCE_PROFILE_BUILD",
            lambda: _PRODUCTION_PRIMARY_BUILD(
                self._primary, record["record_id"]))
        replay = telemetry.observe(
            "INDEPENDENT_SOURCE_PROFILE_REPLAY",
            lambda: _PRODUCTION_INDEPENDENT_REPLAY(
                self._independent,
                candidate.profile_raw, candidate.artifact_closure()))
        if (
                replay.get("source_record_id") != record["record_id"] or
                replay.get("capture_depth") !=
                    "FULL_S_AND_FUSION_REQUESTED" or
                replay.get("all_source_field_occurrences_accounted_once") is
                    not True or
                replay.get("all_present_raw_occurrences_assigned_once") is
                    not True or
                any(value is not False for key, value in replay.items()
                    if key.endswith("authority_granted"))):
            _reject("independent Kac source-profile replay changed")
        subject = telemetry.observe(
            "EXACT_N_DERIVATION",
            lambda: _PRODUCTION_SOURCE_SUBJECT(candidate, record))
        return {
            "subject": subject,
            "summary": {
                "source_record_sha256": record["source_record_sha256"],
                "source_fusion_field_sha256":
                    record["source_fusion_field_sha256"],
                "exact_subject_sha256": record["exact_subject_sha256"],
            },
        }


def _expected_stage_calls(
        record_count: int, *, include_complete_fibres: bool = True
        ) -> dict[str, int]:
    return {
        "BENCHMARK_TOTAL": 1,
        "PRIMARY_SOURCE_PROFILE_BUILD": record_count,
        "INDEPENDENT_SOURCE_PROFILE_REPLAY": record_count,
        "EXACT_N_DERIVATION": record_count,
        "EXACT_N_VALIDITY_REPLAY": record_count,
        "EXACT_N_CANONICALIZATION": record_count,
        "COMPLETE_FIBRE_ALL_PAIRS": (
            record_count ** 2 if include_complete_fibres else 0),
    }


def _execute_record_canonicalization_core(
        manifest: dict[str, Any], telemetry: _Telemetry, source_worker,
        validity_worker, canonical_worker) -> dict[str, Any]:
    rows = []
    internal = []
    for ordinal, record in enumerate(
            manifest["body"]["cohort"]["records"], start=1):
        built = source_worker(record, telemetry)
        if not isinstance(built, dict) or set(built) != {"subject", "summary"}:
            _reject("Kac rank-15 source worker changed its private contract")
        validity = telemetry.observe(
            "EXACT_N_VALIDITY_REPLAY",
            lambda built=built: validity_worker(built["subject"]))
        canonical = telemetry.observe(
            "EXACT_N_CANONICALIZATION",
            lambda built=built: canonical_worker(built["subject"]))
        summary = {
            "record_ordinal": ordinal,
            "record_id": record["record_id"],
            **_copy_exact(built["summary"]),
            **_copy_exact(validity),
            **_copy_exact(canonical),
        }
        rows.append(summary)
        internal.append({
            "record_id": record["record_id"],
            "subject": built["subject"],
            "summary": summary,
        })
    return {"records": rows, "internal": internal}


def _execute_fibre_core(
        internal: list[dict[str, Any]], telemetry: _Telemetry,
        fibre_worker) -> dict[str, Any]:
    pairs = []
    pair_ordinal = 0
    primary_candidate_count = 0
    independent_candidate_count = 0
    for left in internal:
        for right in internal:
            pair_ordinal += 1
            fibre = telemetry.observe(
                "COMPLETE_FIBRE_ALL_PAIRS",
                lambda left=left, right=right: fibre_worker(left, right))
            mapping_count = fibre["mapping_count"]
            primary_candidate_count += fibre[
                "primary_enumerated_candidate_bijection_count"]
            independent_candidate_count += fibre[
                "independent_enumerated_candidate_bijection_count"]
            pairs.append({
                "pair_ordinal": pair_ordinal,
                "source_record_id": left["record_id"],
                "target_record_id": right["record_id"],
                "source_exact_subject_sha256": left["summary"][
                    "exact_subject_sha256"],
                "target_exact_subject_sha256": right["summary"][
                    "exact_subject_sha256"],
                "outcome": (
                    "BASED_RING_ISOMORPHIC" if mapping_count else
                    "BASED_RING_NONISOMORPHIC"),
                "mapping_count": mapping_count,
                "primary_independent_exact_fibre_equal": fibre[
                    "primary_independent_exact_fibre_equal"],
                "complete_fibre_enumerated": True,
                "n_or_profile_match_is_category_equivalence": False,
                "category_equivalence_authority": False,
            })
    return {
        "ordered_pair_results": pairs,
        "operational_counters": {
            "primary_candidate_bijection_count": primary_candidate_count,
            "independent_candidate_bijection_count":
                independent_candidate_count,
        },
    }


def _execute_core(
        manifest: dict[str, Any], telemetry: _Telemetry, source_worker,
        validity_worker, canonical_worker, fibre_worker) -> dict[str, Any]:
    record_execution = _PRODUCTION_EXECUTE_RECORD_CANONICALIZATION_CORE(
        manifest, telemetry, source_worker, validity_worker, canonical_worker)
    fibre_execution = _PRODUCTION_EXECUTE_FIBRE_CORE(
        record_execution["internal"], telemetry, fibre_worker)
    return {
        "records": record_execution["records"],
        **fibre_execution,
    }


def _run_identity(body: dict[str, Any]) -> str:
    return RUN_PREFIX + _sha256(body)


def _checkpoint_identity(body: dict[str, Any]) -> str:
    return CHECKPOINT_PREFIX + _sha256(body)


def _assemble_canonicalization_checkpoint(manifest, execution, telemetry):
    totals = manifest["body"]["cohort"]["totals"]
    body = {
        "authority": CHECKPOINT_AUTHORITY,
        "manifest_id": manifest["manifest_id"],
        "execution_provenance": SERIALIZED_EXECUTION_PROVENANCE,
        "source_pin_join_evidence_persisted": False,
        "durable_replay_authority": False,
        "execution_provenance_authority": False,
        "selected_denominator": {
            "record_ids": list(_record_ids(manifest)),
            **copy.deepcopy(totals),
        },
        "record_results": execution["records"],
        "ordered_pair_results": [],
        "scope_execution": {
            "full_frozen_eleven_record_selection_accounted_process_local":
                True,
            "all_eleven_record_canonicalizations_accounted_process_local":
                True,
            "complete_fibre_all_pairs_executed_process_local": False,
            "scientific_benchmark_completion_authority": False,
        },
        "telemetry": telemetry.document(),
        "counters": {
            "record_build_count": totals["record_count"],
            "independent_replay_count": totals["record_count"],
            "exact_n_count": totals["record_count"],
            "canonicalization_count": totals["canonicalization_count"],
            "ordered_pair_comparison_count": 0,
            "complete_fibre_call_count": 0,
        },
        "authority_boundaries": {
            field: False for field in _CHECKPOINT_FALSE_FIELDS},
    }
    result = {
        "schema": CHECKPOINT_SCHEMA,
        "checkpoint_id": _checkpoint_identity(body),
        "body": body,
    }
    return _PRODUCTION_VALIDATE_CANONICALIZATION_CHECKPOINT(result)


def _assemble_run(manifest, execution, telemetry):
    totals = manifest["body"]["cohort"]["totals"]
    pairs = execution["ordered_pair_results"]
    isomorphic = sum(
        row["outcome"] == "BASED_RING_ISOMORPHIC" for row in pairs)
    operational = execution["operational_counters"]
    body = {
        "authority": AUTHORITY,
        "manifest_id": manifest["manifest_id"],
        "execution_provenance": SERIALIZED_EXECUTION_PROVENANCE,
        "source_pin_join_evidence_persisted": False,
        "durable_replay_authority": False,
        "execution_provenance_authority": False,
        "selected_denominator": {
            "record_ids": list(_record_ids(manifest)),
            **copy.deepcopy(totals),
        },
        "record_results": execution["records"],
        "ordered_pair_results": pairs,
        "scope_execution": {
            "full_frozen_eleven_record_selection_accounted_process_local": True,
            "all_ordered_pairs_including_diagonal_accounted_process_local": True,
            "scientific_benchmark_completion_authority": False,
        },
        "telemetry": telemetry.document(),
        "counters": {
            "record_build_count": totals["record_count"],
            "independent_replay_count": totals["record_count"],
            "exact_n_count": totals["record_count"],
            "canonicalization_count": totals["canonicalization_count"],
            "ordered_pair_comparison_count": totals[
                "ordered_pair_comparison_count"],
            "based_ring_isomorphic_pair_count": isomorphic,
            "based_ring_nonisomorphic_pair_count": len(pairs) - isomorphic,
            "primary_candidate_bijection_count": operational[
                "primary_candidate_bijection_count"],
            "independent_candidate_bijection_count": operational[
                "independent_candidate_bijection_count"],
        },
        "authority_boundaries": {field: False for field in _FALSE_FIELDS},
    }
    result = {"schema": RUN_SCHEMA, "run_id": _run_identity(body), "body": body}
    return _PRODUCTION_VALIDATE_RUN_RESULT(result)


def _run_impl(
        *, source_worker, validity_worker, canonical_worker, fibre_worker,
        telemetry_probe=None):
    manifest = _PRODUCTION_LOAD_MANIFEST()
    telemetry = _PRODUCTION_TELEMETRY(telemetry_probe)
    execution = telemetry.observe(
        "BENCHMARK_TOTAL",
        lambda: _PRODUCTION_EXECUTE_CORE(
            manifest, telemetry, source_worker, validity_worker,
            canonical_worker, fibre_worker))
    return _PRODUCTION_ASSEMBLE_RUN(manifest, execution, telemetry)


def _run_canonicalization_checkpoint_impl(
        *, source_worker, validity_worker, canonical_worker,
        telemetry_probe=None):
    manifest = _PRODUCTION_LOAD_MANIFEST()
    telemetry = _PRODUCTION_TELEMETRY(telemetry_probe)
    execution = telemetry.observe(
        "BENCHMARK_TOTAL",
        lambda: _PRODUCTION_EXECUTE_RECORD_CANONICALIZATION_CORE(
            manifest, telemetry, source_worker, validity_worker,
            canonical_worker))
    return _PRODUCTION_ASSEMBLE_CANONICALIZATION_CHECKPOINT(
        manifest, execution, telemetry)


_PRODUCTION_RUN_IMPL = _run_impl
_PRODUCTION_CANONICALIZATION_CHECKPOINT_IMPL = (
    _run_canonicalization_checkpoint_impl)
_PRODUCTION_LOAD_MANIFEST = load_manifest
_PRODUCTION_TELEMETRY = _Telemetry
_PRODUCTION_TELEMETRY_OBSERVE = _Telemetry.observe
_PRODUCTION_EXECUTE_RECORD_CANONICALIZATION_CORE = (
    _execute_record_canonicalization_core)
_PRODUCTION_EXECUTE_FIBRE_CORE = _execute_fibre_core
_PRODUCTION_EXECUTE_CORE = _execute_core
_PRODUCTION_ASSEMBLE_CANONICALIZATION_CHECKPOINT = (
    _assemble_canonicalization_checkpoint)
_PRODUCTION_ASSEMBLE_RUN = _assemble_run
_PRODUCTION_LIVE_SELECTION = _validate_live_selection
_PRODUCTION_SOURCE_REGISTRY_BINDING = _source_registry_binding
_PRODUCTION_SELECTION_PREDICATE = _selection_predicate
_PRODUCTION_RECORD_IDS = _record_ids
_PRODUCTION_SOURCE_WORKER = _ProductionSourceWorker
_PRODUCTION_SOURCE_WORKER_INIT = _ProductionSourceWorker.__init__
_PRODUCTION_SOURCE_WORKER_CALL = _ProductionSourceWorker.__call__
_PRODUCTION_SOURCE_SUBJECT = _source_subject
_PRODUCTION_PRIMARY_SESSION_TYPE = SOURCE_PRIMARY.KacNativeClaimSession
_PRODUCTION_INDEPENDENT_SESSION_TYPE = (
    SOURCE_INDEPENDENT.KacNativeClaimReplaySession)
_PRODUCTION_PRIMARY_SUPPORTED_IDS = (
    SOURCE_PRIMARY.KacNativeClaimSession.supported_record_ids)
_PRODUCTION_PRIMARY_BUILD = SOURCE_PRIMARY.KacNativeClaimSession.build
_PRODUCTION_INDEPENDENT_REPLAY = (
    SOURCE_INDEPENDENT.KacNativeClaimReplaySession.replay)
_PRODUCTION_N_VALIDITY = _run_n_validity
_PRODUCTION_LOGICAL_N = _logical_n
_PRODUCTION_N_DECODE = N_ARTIFACT.decode_n_blob
_PRODUCTION_N_BUILD_ADMISSION = (
    CANONICAL_INTEGRATION.build_n_validity_admission)
_PRODUCTION_N_REPLAY_ADMISSION = (
    CANONICAL_INTEGRATION.replay_n_validity_admission)
_PRODUCTION_CANONICALIZATION = _run_canonicalization
_PRODUCTION_CANONICAL_PROPOSE = (
    CANONICAL.propose_certificate_bundle_untrusted)
_PRODUCTION_CANONICAL_VALIDATE = CANONICAL.validate_certificate_bundle
_PRODUCTION_FIBRE = _run_fibre
_PRODUCTION_FIBRE_ENUMERATE = FIBRE.enumerate_complete_fibre


def _validate_production_route_bindings() -> None:
    if (
            _run_impl is not _PRODUCTION_RUN_IMPL or
            _run_canonicalization_checkpoint_impl is not
                _PRODUCTION_CANONICALIZATION_CHECKPOINT_IMPL or
            load_manifest is not _PRODUCTION_LOAD_MANIFEST or
            _Telemetry is not _PRODUCTION_TELEMETRY or
            _Telemetry.observe is not _PRODUCTION_TELEMETRY_OBSERVE or
            _execute_record_canonicalization_core is not
                _PRODUCTION_EXECUTE_RECORD_CANONICALIZATION_CORE or
            _execute_fibre_core is not _PRODUCTION_EXECUTE_FIBRE_CORE or
            _execute_core is not _PRODUCTION_EXECUTE_CORE or
            _assemble_canonicalization_checkpoint is not
                _PRODUCTION_ASSEMBLE_CANONICALIZATION_CHECKPOINT or
            _assemble_run is not _PRODUCTION_ASSEMBLE_RUN or
            validate_canonicalization_checkpoint is not
                _PRODUCTION_VALIDATE_CANONICALIZATION_CHECKPOINT or
            validate_run_result is not _PRODUCTION_VALIDATE_RUN_RESULT or
            _validate_live_selection is not _PRODUCTION_LIVE_SELECTION or
            _source_registry_binding is not
                _PRODUCTION_SOURCE_REGISTRY_BINDING or
            _selection_predicate is not _PRODUCTION_SELECTION_PREDICATE or
            _record_ids is not _PRODUCTION_RECORD_IDS or
            _ProductionSourceWorker is not _PRODUCTION_SOURCE_WORKER or
            _ProductionSourceWorker.__init__ is not
                _PRODUCTION_SOURCE_WORKER_INIT or
            _ProductionSourceWorker.__call__ is not
                _PRODUCTION_SOURCE_WORKER_CALL or
            _source_subject is not _PRODUCTION_SOURCE_SUBJECT or
            SOURCE_PRIMARY.KacNativeClaimSession is not
                _PRODUCTION_PRIMARY_SESSION_TYPE or
            SOURCE_INDEPENDENT.KacNativeClaimReplaySession is not
                _PRODUCTION_INDEPENDENT_SESSION_TYPE or
            SOURCE_PRIMARY.KacNativeClaimSession.supported_record_ids is not
                _PRODUCTION_PRIMARY_SUPPORTED_IDS or
            SOURCE_PRIMARY.KacNativeClaimSession.build is not
                _PRODUCTION_PRIMARY_BUILD or
            SOURCE_INDEPENDENT.KacNativeClaimReplaySession.replay is not
                _PRODUCTION_INDEPENDENT_REPLAY or
            _run_n_validity is not _PRODUCTION_N_VALIDITY or
            _logical_n is not _PRODUCTION_LOGICAL_N or
            N_ARTIFACT.decode_n_blob is not _PRODUCTION_N_DECODE or
            CANONICAL_INTEGRATION.build_n_validity_admission is not
                _PRODUCTION_N_BUILD_ADMISSION or
            CANONICAL_INTEGRATION.replay_n_validity_admission is not
                _PRODUCTION_N_REPLAY_ADMISSION or
            _run_canonicalization is not _PRODUCTION_CANONICALIZATION or
            CANONICAL.propose_certificate_bundle_untrusted is not
                _PRODUCTION_CANONICAL_PROPOSE or
            CANONICAL.validate_certificate_bundle is not
                _PRODUCTION_CANONICAL_VALIDATE or
            _run_fibre is not _PRODUCTION_FIBRE or
            FIBRE.enumerate_complete_fibre is not
                _PRODUCTION_FIBRE_ENUMERATE):
        _reject("Kac rank-15 production route binding changed")


def run_canonicalization_checkpoint(
        *, primary_session: SOURCE_PRIMARY.KacNativeClaimSession,
        independent_session: SOURCE_INDEPENDENT.KacNativeClaimReplaySession,
        telemetry_probe=None) -> dict[str, Any]:
    """Run exact N validity and proposal-only canonicalization for all 11.

    The exact live source sessions and frozen selection are required.  This
    stage has no fibre, subset, truncation, timeout, or resource-cap parameter.
    Its compact result is process-local and grants no completion or category-
    equivalence authority.
    """
    _validate_production_route_bindings()
    manifest = _PRODUCTION_LOAD_MANIFEST()
    _PRODUCTION_LIVE_SELECTION(
        primary_session, independent_session, manifest)
    return _PRODUCTION_CANONICALIZATION_CHECKPOINT_IMPL(
        source_worker=_PRODUCTION_SOURCE_WORKER(
            primary_session, independent_session),
        validity_worker=_PRODUCTION_N_VALIDITY,
        canonical_worker=_PRODUCTION_CANONICALIZATION,
        telemetry_probe=telemetry_probe)


def run_full_cohort(
        *, primary_session: SOURCE_PRIMARY.KacNativeClaimSession,
        independent_session: SOURCE_INDEPENDENT.KacNativeClaimReplaySession,
        telemetry_probe=None) -> dict[str, Any]:
    """Run all 11 records and all 121 ordered fibres through exact routes.

    The sessions must already be opened over the pinned source universe.  The
    public route has no injectable runner and no truncation or resource-cap
    parameter.  A resource failure remains unresolved and is never converted
    into a mathematical verdict.
    """
    _validate_production_route_bindings()
    manifest = _PRODUCTION_LOAD_MANIFEST()
    _PRODUCTION_LIVE_SELECTION(
        primary_session, independent_session, manifest)
    return _PRODUCTION_RUN_IMPL(
        source_worker=_PRODUCTION_SOURCE_WORKER(
            primary_session, independent_session),
        validity_worker=_PRODUCTION_N_VALIDITY,
        canonical_worker=_PRODUCTION_CANONICALIZATION,
        fibre_worker=_PRODUCTION_FIBRE,
        telemetry_probe=telemetry_probe)


def _run_full_cohort_for_test(
        *, source_worker, validity_worker, canonical_worker, fibre_worker,
        telemetry_probe=None):
    """Private structural seam; serialized output gains no route authority."""
    return _run_impl(
        source_worker=source_worker,
        validity_worker=validity_worker,
        canonical_worker=canonical_worker,
        fibre_worker=fibre_worker,
        telemetry_probe=telemetry_probe)


def _run_canonicalization_checkpoint_for_test(
        *, source_worker, validity_worker, canonical_worker,
        telemetry_probe=None):
    """Private structural seam; output gains no production-route authority."""
    return _run_canonicalization_checkpoint_impl(
        source_worker=source_worker,
        validity_worker=validity_worker,
        canonical_worker=canonical_worker,
        telemetry_probe=telemetry_probe)


def verdict_inert_projection(result: dict[str, Any]) -> dict[str, Any]:
    """Return workload accounting with all operational telemetry removed."""
    body = validate_run_result(result)["body"]
    return _copy_exact({
        key: value for key, value in body.items()
        if key not in {"telemetry", "counters"}
    })


def checkpoint_verdict_inert_projection(
        result: dict[str, Any]) -> dict[str, Any]:
    """Return checkpoint accounting with operational telemetry removed."""
    body = validate_canonicalization_checkpoint(result)["body"]
    return _copy_exact({
        key: value for key, value in body.items()
        if key not in {"telemetry", "counters"}
    })


def _validate_record_results(body, manifest):
    records = body["record_results"]
    expected = manifest["body"]["cohort"]["records"]
    if not isinstance(records, list) or len(records) != len(expected):
        _reject("Kac rank-15 run changed the record-result denominator")
    exact_fields = {
        "record_ordinal", "record_id", "source_record_sha256",
        "source_fusion_field_sha256", "exact_subject_sha256",
        "n_validity_outcome", "logical_n_id", "canonicalization_route",
        "canonical_payload_sha256", "canonical_automorphism_order",
        "canonicalization_proposal_only", "category_equivalence_authority",
    }
    for ordinal, (row, frozen) in enumerate(zip(records, expected), start=1):
        if (
                not isinstance(row, dict) or set(row) != exact_fields or
                row["record_ordinal"] != ordinal or
                row["record_id"] != frozen["record_id"] or
                any(row[field] != frozen[field] for field in (
                    "source_record_sha256", "source_fusion_field_sha256",
                    "exact_subject_sha256")) or
                row["n_validity_outcome"] != "PROVED_VALID" or
                not isinstance(row["logical_n_id"], str) or
                not row["logical_n_id"] or
                row["canonicalization_route"] != CANONICAL_ROUTE or
                not isinstance(row["canonical_payload_sha256"], str) or
                len(row["canonical_payload_sha256"]) != 64 or
                any(character not in "0123456789abcdef"
                    for character in row["canonical_payload_sha256"]) or
                type(row["canonical_automorphism_order"]) is not int or
                row["canonical_automorphism_order"] <= 0 or
                row["canonicalization_proposal_only"] is not True or
                row["category_equivalence_authority"] is not False):
            _reject("Kac rank-15 record result crossed its exact boundary")
    return records


def _validate_pair_results(body, manifest, records):
    pairs = body["ordered_pair_results"]
    expected_ids = list(_record_ids(manifest))
    expected_pairs = [
        (left, right) for left in expected_ids for right in expected_ids]
    if not isinstance(pairs, list) or len(pairs) != len(expected_pairs):
        _reject("Kac rank-15 run changed the ordered-pair denominator")
    digests = {row["record_id"]: row["exact_subject_sha256"]
               for row in records}
    exact_fields = {
        "pair_ordinal", "source_record_id", "target_record_id",
        "source_exact_subject_sha256", "target_exact_subject_sha256",
        "outcome", "mapping_count",
        "primary_independent_exact_fibre_equal", "complete_fibre_enumerated",
        "n_or_profile_match_is_category_equivalence",
        "category_equivalence_authority",
    }
    for ordinal, (row, pair) in enumerate(zip(pairs, expected_pairs), start=1):
        left, right = pair
        mapping_count = row.get("mapping_count") if isinstance(row, dict) else None
        if (
                not isinstance(row, dict) or set(row) != exact_fields or
                row["pair_ordinal"] != ordinal or
                (row["source_record_id"], row["target_record_id"]) != pair or
                row["source_exact_subject_sha256"] != digests[left] or
                row["target_exact_subject_sha256"] != digests[right] or
                type(mapping_count) is not int or mapping_count < 0 or
                row["outcome"] != (
                    "BASED_RING_ISOMORPHIC" if mapping_count else
                    "BASED_RING_NONISOMORPHIC") or
                row["primary_independent_exact_fibre_equal"] is not True or
                row["complete_fibre_enumerated"] is not True or
                row["n_or_profile_match_is_category_equivalence"] is not False or
                row["category_equivalence_authority"] is not False):
            _reject("Kac rank-15 pair result crossed its exact boundary")
    return pairs


def _validate_telemetry(
        body, record_count, *, include_complete_fibres=True):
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
        _reject("Kac rank-15 telemetry envelope changed")
    expected_calls = _expected_stage_calls(
        record_count, include_complete_fibres=include_complete_fibres)
    for row in telemetry["stages"]:
        expected_call_count = expected_calls.get(
            row.get("stage") if isinstance(row, dict) else None)
        if (
                not isinstance(row, dict) or set(row) != {
                    "stage", "call_count", "wall_nanoseconds_observed",
                    "cpu_nanoseconds_observed",
                    "process_peak_rss_native_units_before",
                    "process_peak_rss_native_units_after_max"} or
                row["call_count"] != expected_call_count or
                any(type(row[field]) is not int or row[field] < 0 for field in (
                    "wall_nanoseconds_observed", "cpu_nanoseconds_observed")) or
                (expected_call_count == 0 and (
                    row["wall_nanoseconds_observed"] != 0 or
                    row["cpu_nanoseconds_observed"] != 0 or
                    row["process_peak_rss_native_units_before"] is not None or
                    row["process_peak_rss_native_units_after_max"] is not
                        None)) or
                (expected_call_count != 0 and (
                    type(row["process_peak_rss_native_units_before"]) is not
                        int or
                    row["process_peak_rss_native_units_before"] < 0 or
                    type(row["process_peak_rss_native_units_after_max"]) is
                        not int or
                    row["process_peak_rss_native_units_after_max"] <
                        row["process_peak_rss_native_units_before"]))):
            _reject("Kac rank-15 stage telemetry changed")


def validate_canonicalization_checkpoint(value: Any) -> dict[str, Any]:
    """Validate the non-durable eleven-record, zero-fibre checkpoint."""
    result = _copy_exact(value)
    if (
            not isinstance(result, dict) or set(result) != {
                "schema", "checkpoint_id", "body"} or
            result["schema"] != CHECKPOINT_SCHEMA or
            result["checkpoint_id"] != _checkpoint_identity(result["body"])):
        _reject("Kac rank-15 canonicalization checkpoint envelope changed")
    body = result["body"]
    exact_fields = {
        "authority", "manifest_id", "execution_provenance",
        "source_pin_join_evidence_persisted", "durable_replay_authority",
        "execution_provenance_authority", "selected_denominator",
        "record_results", "ordered_pair_results", "scope_execution",
        "telemetry", "counters", "authority_boundaries",
    }
    if not isinstance(body, dict) or set(body) != exact_fields:
        _reject("Kac rank-15 canonicalization checkpoint body changed")
    manifest = load_manifest()
    totals = manifest["body"]["cohort"]["totals"]
    expected_scope = {
        "full_frozen_eleven_record_selection_accounted_process_local": True,
        "all_eleven_record_canonicalizations_accounted_process_local": True,
        "complete_fibre_all_pairs_executed_process_local": False,
        "scientific_benchmark_completion_authority": False,
    }
    if (
            body["authority"] != CHECKPOINT_AUTHORITY or
            body["manifest_id"] != manifest["manifest_id"] or
            body["execution_provenance"] !=
                SERIALIZED_EXECUTION_PROVENANCE or
            body["source_pin_join_evidence_persisted"] is not False or
            body["durable_replay_authority"] is not False or
            body["execution_provenance_authority"] is not False or
            body["selected_denominator"] != {
                "record_ids": list(_record_ids(manifest)), **totals} or
            body["ordered_pair_results"] != [] or
            body["scope_execution"] != expected_scope or
            body["authority_boundaries"] != {
                field: False for field in _CHECKPOINT_FALSE_FIELDS}):
        _reject("Kac rank-15 checkpoint crossed its scope or authority")
    _validate_record_results(body, manifest)
    expected_counters = {
        "record_build_count": totals["record_count"],
        "independent_replay_count": totals["record_count"],
        "exact_n_count": totals["record_count"],
        "canonicalization_count": totals["canonicalization_count"],
        "ordered_pair_comparison_count": 0,
        "complete_fibre_call_count": 0,
    }
    if body["counters"] != expected_counters:
        _reject("Kac rank-15 checkpoint counters changed")
    _validate_telemetry(
        body, totals["record_count"], include_complete_fibres=False)
    return result


def validate_run_result(value: Any) -> dict[str, Any]:
    """Validate only the explicitly non-durable compact result boundary."""
    result = _copy_exact(value)
    if (
            not isinstance(result, dict) or set(result) != {
                "schema", "run_id", "body"} or
            result["schema"] != RUN_SCHEMA or
            result["run_id"] != _run_identity(result["body"])):
        _reject("Kac rank-15 run envelope changed")
    body = result["body"]
    exact_fields = {
        "authority", "manifest_id", "execution_provenance",
        "source_pin_join_evidence_persisted", "durable_replay_authority",
        "execution_provenance_authority", "selected_denominator",
        "record_results", "ordered_pair_results", "scope_execution",
        "telemetry", "counters", "authority_boundaries",
    }
    if not isinstance(body, dict) or set(body) != exact_fields:
        _reject("Kac rank-15 run body changed")
    manifest = load_manifest()
    totals = manifest["body"]["cohort"]["totals"]
    if (
            body["authority"] != AUTHORITY or
            body["manifest_id"] != manifest["manifest_id"] or
            body["execution_provenance"] != SERIALIZED_EXECUTION_PROVENANCE or
            body["source_pin_join_evidence_persisted"] is not False or
            body["durable_replay_authority"] is not False or
            body["execution_provenance_authority"] is not False or
            body["selected_denominator"] != {
                "record_ids": list(_record_ids(manifest)), **totals} or
            body["scope_execution"] != {
                "full_frozen_eleven_record_selection_accounted_process_local":
                    True,
                "all_ordered_pairs_including_diagonal_accounted_process_local":
                    True,
                "scientific_benchmark_completion_authority": False,
            } or
            body["authority_boundaries"] != {
                field: False for field in _FALSE_FIELDS}):
        _reject("Kac rank-15 run changed its scope or authority boundary")
    records = _validate_record_results(body, manifest)
    pairs = _validate_pair_results(body, manifest, records)
    isomorphic = sum(
        row["outcome"] == "BASED_RING_ISOMORPHIC" for row in pairs)
    counters = body["counters"]
    expected_fixed_counters = {
        "record_build_count": totals["record_count"],
        "independent_replay_count": totals["record_count"],
        "exact_n_count": totals["record_count"],
        "canonicalization_count": totals["canonicalization_count"],
        "ordered_pair_comparison_count": totals[
            "ordered_pair_comparison_count"],
        "based_ring_isomorphic_pair_count": isomorphic,
        "based_ring_nonisomorphic_pair_count": len(pairs) - isomorphic,
    }
    if (
            not isinstance(counters, dict) or
            set(counters) != set(expected_fixed_counters) | {
                "primary_candidate_bijection_count",
                "independent_candidate_bijection_count"} or
            any(counters[field] != value
                for field, value in expected_fixed_counters.items()) or
            any(type(counters[field]) is not int or counters[field] < sum(
                    row["mapping_count"] for row in pairs)
                for field in (
                    "primary_candidate_bijection_count",
                    "independent_candidate_bijection_count"))):
        _reject("Kac rank-15 run counters differ from exact rows")
    _validate_telemetry(body, totals["record_count"])
    return result


_PRODUCTION_VALIDATE_RUN_RESULT = validate_run_result
_PRODUCTION_VALIDATE_CANONICALIZATION_CHECKPOINT = (
    validate_canonicalization_checkpoint)
