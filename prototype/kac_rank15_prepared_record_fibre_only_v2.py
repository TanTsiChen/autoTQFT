#!/usr/bin/env python3
"""Fibre-only successor for one sealed Kac rank-15 prepared cohort.

The public route accepts only the process-local capability returned by the
prepared-record v2 builder or its complete cross-process reopen.  It executes
the existing primary-plus-independent complete based-ring fibre on all 121
ordered record occurrences, including the diagonal, in frozen left-major
order.  There is no subset, pair cap, inverse-pair reduction, or alternate
mathematical implementation.

Each completed pair is atomically persisted as a verdict-inert diagnostic.
An operational failure leaves already completed pair files for diagnosis but
never publishes a final run.  The final document is published only after all
121 pair files reopen and validate.  Persisted pair and final bytes grant no
complete-fibre, benchmark, category-equivalence, or downstream authority.
The prepared-subject cache profile is a versioned, unactivated interface.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import sys
import tempfile
import time
from typing import Any, Callable, Mapping

import jsonschema

import canonical_identity as CI
import kac_rank15_prepared_record_bundle_v2 as RECORD
import solver_verifier_complete_based_ring_isomorphism as FIBRE


PAIR_SCHEMA = "kac-rank15-fibre-pair-diagnostic@v2-candidate"
RUN_SCHEMA = "kac-rank15-fibre-only-run@v2-candidate"
PAIR_PREFIX = "kac-rank15-fibre-pair-sha256:"
RUN_PREFIX = "kac-rank15-fibre-only-run-sha256:"
RUN_FILE = "kac_rank15_fibre_only_run_v2.json"
RECORD_COUNT = 11
PAIR_COUNT = RECORD_COUNT * RECORD_COUNT
_PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
_PROGRESS_SCHEMA = "scientific-operational-progress-event@v1-candidate"
_PROGRESS_LANE = "kac_rank15_prepared_record_fibre_only_v2"
_FIBRE_PROGRESS_PHASES = frozenset({
    "PRIMARY_CONSTRAINT_BACKTRACK",
    "INDEPENDENT_FIXED_ORDER_CONSTRAINT_BACKTRACK",
})

HERE = Path(__file__).resolve().parent
REPO = str(HERE.parent)
SCHEMA_PATH = HERE / "schemas" / (
    "kac_rank15_fibre_only_v2_candidate.schema.json")
_FROZEN_REPOSITORY_ROOT = os.path.realpath(REPO)
_TEST_TOKEN = object()

_FALSE_AUTHORITIES = (
    "complete_fibre_authority",
    "full_benchmark_completion_authority",
    "durable_replay_authority",
    "execution_provenance_authority",
    "source_truth_authority",
    "source_correctness_authority",
    "reproduction_authority",
    "category_equivalence_authority",
    "external_mapping_authority",
    "record_disposition_authority",
    "external_error_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
    "novelty_authority",
    "scientific_authority",
)


class KacRank15FibreOnlyRejected(ValueError):
    """A capability, result, route, or exact join is malformed."""


class KacRank15FibreOnlyUnavailable(RuntimeError):
    """Required fresh storage or persisted exact bytes are unavailable."""


class KacRank15FibreOnlyDisagreement(RuntimeError):
    """Two completed exact components disagree."""


try:
    _FROZEN_SCHEMA_RAW = SCHEMA_PATH.read_bytes()
    _FROZEN_SCHEMA_DOCUMENT = CI.loads_exact_json(
        _FROZEN_SCHEMA_RAW.decode("utf-8"))
    jsonschema.Draft202012Validator.check_schema(_FROZEN_SCHEMA_DOCUMENT)
    _FROZEN_SCHEMA_VALIDATOR = jsonschema.Draft202012Validator(
        _FROZEN_SCHEMA_DOCUMENT)
except (OSError, UnicodeError, TypeError, ValueError,
        jsonschema.SchemaError) as exc:
    raise KacRank15FibreOnlyUnavailable(
        "Kac fibre-only schema is unavailable or malformed") from exc


def _reject(message: str) -> None:
    raise KacRank15FibreOnlyRejected(message)


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise KacRank15FibreOnlyRejected(
            "Kac fibre-only value is not exact JSON") from exc


def _canonical_bytes(value: Any) -> bytes:
    return CI.canonical_bytes(value)


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _emit_operational_progress(
        *, ordinal: int, source_record_id: str, target_record_id: str,
        phase: str, state: str, message: str | None) -> None:
    """Best-effort ordered-pair observation with no scientific control role."""
    try:
        if (
                type(ordinal) is not int or not 1 <= ordinal <= PAIR_COUNT or
                type(source_record_id) is not str or not source_record_id or
                type(target_record_id) is not str or not target_record_id or
                type(phase) is not str or not phase or
                state not in {"STARTED", "OBSERVED", "RETURNED"} or
                (message is not None and
                 (type(message) is not str or not message))):
            return
        event = {
            "schema": _PROGRESS_SCHEMA,
            "lane": _PROGRESS_LANE,
            "context": "FIBRE_ONLY",
            "phase": phase,
            "unit_kind": "ORDERED_RECORD_PAIR",
            "unit_id": source_record_id + "->" + target_record_id,
            "unit_ordinal": ordinal,
            "unit_count": PAIR_COUNT,
            "state": state,
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "standalone_authority": False,
        }
        if message is not None:
            event["message"] = message
        sys.stderr.write(
            _PROGRESS_PREFIX + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        return


def _pair_progress_observer(
        *, ordinal: int, source_record_id: str, target_record_id: str,
        clock: Callable[[], float]) -> Callable[[dict[str, Any]], None]:
    """Translate inner fibre activity without controlling its computation."""
    started = clock()
    next_observation = started + 20 * 60

    def observe(event: dict[str, Any]) -> None:
        nonlocal next_observation
        try:
            if type(event) is not dict:
                return
            fields = set(event)
            phase = event["phase"]
            state = event["state"]
            if (
                    phase not in _FIBRE_PROGRESS_PHASES or
                    state not in {"STARTED", "OBSERVED", "RETURNED"}):
                return
            if phase in {
                    "PRIMARY_CONSTRAINT_BACKTRACK",
                    "INDEPENDENT_FIXED_ORDER_CONSTRAINT_BACKTRACK"}:
                if fields != {
                        "phase", "state", "search_nodes_visited",
                        "complete_candidates_checked",
                        "colour_preserving_candidate_bijection_count"}:
                    return
                nodes = event["search_nodes_visited"]
                checked = event["complete_candidates_checked"]
                denominator = event[
                    "colour_preserving_candidate_bijection_count"]
                if any(type(value) is not int or value < 0 for value in (
                        nodes, checked, denominator)):
                    return
                message = (
                    "search_nodes_visited=%d;complete_candidates_checked=%d;"
                    "colour_preserving_candidate_bijection_count=%d" % (
                        nodes, checked, denominator))
            else:
                if fields != {
                        "phase", "state", "candidate_bijections_checked",
                        "candidate_bijection_count"}:
                    return
                checked = event["candidate_bijections_checked"]
                denominator = event["candidate_bijection_count"]
                if (
                        type(checked) is not int or checked < 0 or
                        type(denominator) is not int or
                        denominator < checked):
                    return
                message = (
                    "candidate_bijections_checked=%d;"
                    "candidate_bijection_count=%d" % (
                        checked, denominator))
            now = clock()
            if state == "OBSERVED":
                if now < next_observation:
                    return
                elapsed = now - started
                next_observation = now + (
                    30 * 60 if elapsed < 2 * 60 * 60 else 60 * 60)
            _PRODUCTION_EMIT_PROGRESS(
                ordinal=ordinal, source_record_id=source_record_id,
                target_record_id=target_record_id, phase=phase,
                state=state, message=message)
        except Exception:
            return

    return observe


def _domain_id(prefix: str, domain: bytes, value: Any) -> str:
    return prefix + _PRODUCTION_SHA256(
        b"autoTQFT\0" + domain + b"\0" +
        _PRODUCTION_CANONICAL_BYTES(value))


def _pair_id(body: Mapping[str, Any]) -> str:
    return _PRODUCTION_DOMAIN_ID(
        PAIR_PREFIX, b"kac-rank15-fibre-pair@v2-candidate", body)


def _run_id(body: Mapping[str, Any]) -> str:
    return _PRODUCTION_DOMAIN_ID(
        RUN_PREFIX, b"kac-rank15-fibre-only-run@v2-candidate", body)


def _within(base: str, candidate: str) -> bool:
    try:
        return os.path.commonpath([base, candidate]) == base
    except ValueError:
        return False


def _require_repository(repo: str = REPO) -> str:
    try:
        caller = os.path.realpath(os.fspath(repo))
        modules = (
            (__file__,
             "prototype/kac_rank15_prepared_record_fibre_only_v2.py"),
            (RECORD.__file__,
             "prototype/kac_rank15_prepared_record_bundle_v2.py"),
            (FIBRE.__file__,
             "prototype/solver_verifier_complete_based_ring_isomorphism.py"),
            (CI.__file__, "prototype/canonical_identity.py"),
        )
    except (AttributeError, TypeError, ValueError) as exc:
        raise KacRank15FibreOnlyRejected(
            "Kac fibre-only repository binding is malformed") from exc
    if caller != _FROZEN_REPOSITORY_ROOT:
        _reject("Kac fibre-only caller repository changed")
    for observed, relative in modules:
        expected = os.path.realpath(os.path.join(
            caller, *relative.split("/")))
        if os.path.realpath(observed) != expected:
            _reject("Kac fibre-only module escaped the repository")
    expected_schema = os.path.realpath(os.path.join(
        caller, "prototype", "schemas",
        "kac_rank15_fibre_only_v2_candidate.schema.json"))
    if os.path.realpath(SCHEMA_PATH) != expected_schema:
        _reject("Kac fibre-only schema escaped the repository")
    return caller


def _schema_validator() -> jsonschema.Draft202012Validator:
    try:
        live = SCHEMA_PATH.read_bytes()
    except OSError as exc:
        raise KacRank15FibreOnlyUnavailable(
            "Kac fibre-only schema is unavailable") from exc
    if live != _FROZEN_SCHEMA_RAW:
        raise KacRank15FibreOnlyDisagreement(
            "Kac fibre-only schema changed after module import")
    return _FROZEN_SCHEMA_VALIDATOR


def _validate_schema(document: Any) -> dict[str, Any]:
    exact = _PRODUCTION_COPY_EXACT(document)
    try:
        _PRODUCTION_SCHEMA_VALIDATOR().validate(exact)
    except jsonschema.ValidationError as exc:
        raise KacRank15FibreOnlyRejected(
            "Kac fibre-only schema rejected the document") from exc
    return exact


def _prepare_output_root(output_root: str, repo: str) -> str:
    if type(output_root) is not str or not output_root:
        _reject("Kac fibre-only output root is absent")
    direct = os.path.abspath(output_root)
    parent = os.path.realpath(os.path.dirname(direct))
    resolved = os.path.join(parent, os.path.basename(direct))
    if (
            direct != resolved or not os.path.isdir(parent) or
            os.path.lexists(direct) or _PRODUCTION_WITHIN(repo, resolved)):
        raise KacRank15FibreOnlyUnavailable(
            "Kac fibre-only output root must be fresh and outside repo")
    try:
        os.mkdir(resolved, 0o700)
        os.mkdir(os.path.join(resolved, "pairs"), 0o700)
    except OSError as exc:
        raise KacRank15FibreOnlyUnavailable(
            "Kac fibre-only output root could not be created") from exc
    return resolved


def _require_existing_output_root(output_root: str, repo: str) -> str:
    try:
        direct = os.path.abspath(os.fspath(output_root))
        resolved = os.path.realpath(direct)
    except (TypeError, ValueError) as exc:
        raise KacRank15FibreOnlyRejected(
            "Kac fibre-only output root is malformed") from exc
    if (
            direct != resolved or not os.path.isdir(resolved) or
            os.path.islink(direct) or _PRODUCTION_WITHIN(repo, resolved)):
        raise KacRank15FibreOnlyUnavailable(
            "Kac fibre-only output root is unavailable")
    return resolved


def _safe_file(root: str, relative: str) -> str:
    if (
            type(relative) is not str or not relative or
            os.path.isabs(relative) or "\\" in relative or
            any(part in ("", ".", "..") for part in relative.split("/"))):
        _reject("Kac fibre-only relative path is nonportable")
    direct = os.path.abspath(os.path.join(root, *relative.split("/")))
    resolved = os.path.realpath(direct)
    if (
            direct != resolved or not _PRODUCTION_WITHIN(root, resolved) or
            os.path.islink(direct) or not os.path.isfile(resolved)):
        raise KacRank15FibreOnlyUnavailable(
            "Kac fibre-only persisted document is unavailable")
    return resolved


def _load_document(root: str, relative: str) -> tuple[dict[str, Any], bytes]:
    path = _PRODUCTION_SAFE_FILE(root, relative)
    try:
        raw = Path(path).read_bytes()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except OSError as exc:
        raise KacRank15FibreOnlyUnavailable(
            "Kac fibre-only persisted document could not be read") from exc
    except (UnicodeError, TypeError, ValueError) as exc:
        raise KacRank15FibreOnlyRejected(
            "Kac fibre-only persisted document is not exact JSON") from exc
    if raw != _PRODUCTION_CANONICAL_BYTES(document):
        _reject("Kac fibre-only persisted document is not canonical JSON")
    return document, raw


def _publish_atomic(root: str, relative: str, document: Any) -> bytes:
    directory = os.path.realpath(os.path.dirname(os.path.join(
        root, *relative.split("/"))))
    if not _PRODUCTION_WITHIN(root, directory) or not os.path.isdir(directory):
        _reject("Kac fibre-only publication directory changed")
    destination = os.path.join(root, *relative.split("/"))
    if os.path.lexists(destination):
        _reject("Kac fibre-only publication destination already exists")
    raw = _PRODUCTION_CANONICAL_BYTES(document)
    descriptor = None
    temporary = None
    try:
        descriptor, temporary = tempfile.mkstemp(
            prefix=".kac-rank15-fibre-v2-", dir=directory)
        with os.fdopen(descriptor, "wb") as handle:
            descriptor = None
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        if Path(temporary).read_bytes() != raw:
            _reject("Kac fibre-only temporary publication changed")
        os.link(temporary, destination)
    except FileExistsError as exc:
        raise KacRank15FibreOnlyRejected(
            "Kac fibre-only output appeared during publication") from exc
    except OSError as exc:
        raise KacRank15FibreOnlyUnavailable(
            "Kac fibre-only document could not be published") from exc
    finally:
        if descriptor is not None:
            os.close(descriptor)
        if temporary is not None:
            try:
                os.unlink(temporary)
            except OSError:
                pass
    return raw


def _validate_prepared_value(prepared: Any) -> dict[str, Any]:
    prepared = _PRODUCTION_COPY_EXACT(prepared)
    if not isinstance(prepared, dict):
        _reject("Kac fibre-only prepared cohort is not an exact object")
    records = prepared.get("records")
    if (
            type(prepared.get("bundle_id")) is not str or
            not prepared["bundle_id"] or not isinstance(records, list) or
            len(records) != RECORD_COUNT or
            len({row["record_id"] for row in records}) != RECORD_COUNT):
        _reject("Kac fibre-only prepared cohort changed its denominator")
    for row in records:
        subject_raw = _PRODUCTION_CANONICAL_BYTES(row["subject"])
        if (
                _PRODUCTION_SHA256(subject_raw) !=
                    row["exact_subject_sha256"] or
                row["n_validity"].get("n_validity_outcome") !=
                    "PROVED_VALID" or
                row["canonical_summary"].get(
                    "canonicalization_proposal_only") is not True or
                row["canonical_summary"].get(
                    "category_equivalence_authority") is not False):
            _reject("Kac fibre-only prepared record exact join changed")
    return prepared


def _prepared(capability: RECORD.PreparedRecordCohort) -> dict[str, Any]:
    return _PRODUCTION_VALIDATE_PREPARED_VALUE(
        _PRODUCTION_REQUIRE_PREPARED(capability))


def _synthetic_prepared(
        capability: RECORD.PreparedRecordCohort, *, _token=None
        ) -> dict[str, Any]:
    if _token is not _TEST_TOKEN:
        _reject("Kac fibre-only synthetic resolver lacks its private token")
    return _PRODUCTION_VALIDATE_PREPARED_VALUE(
        RECORD._require_synthetic_prepared_cohort(
            capability, _token=RECORD._NONPRODUCTION_TEST_TOKEN))


def _pair_document(
        prepared_bundle_id: str, ordinal: int,
        source: Mapping[str, Any], target: Mapping[str, Any],
        fibre_result: Any) -> dict[str, Any]:
    result = _PRODUCTION_VALIDATE_FIBRE(fibre_result)
    if (
            result["source_subject_sha256"] !=
                source["exact_subject_sha256"] or
            result["product_subject_sha256"] !=
                target["exact_subject_sha256"]):
        raise KacRank15FibreOnlyDisagreement(
            "Kac fibre-only result changed its exact subjects")
    body = {
        "authority": (
            "atomic_pair_diagnostic_only_no_durable_fibre_or_"
            "downstream_authority"),
        "prepared_bundle_id": prepared_bundle_id,
        "pair_ordinal": ordinal,
        "source_record_id": source["record_id"],
        "target_record_id": target["record_id"],
        "source_exact_subject_sha256": source["exact_subject_sha256"],
        "target_exact_subject_sha256": target["exact_subject_sha256"],
        "fibre_result": _PRODUCTION_COPY_EXACT(result),
        "verdict_inert_diagnostic": True,
        "authority_boundaries": {
            field: False for field in _FALSE_AUTHORITIES},
    }
    document = {
        "schema": PAIR_SCHEMA,
        "pair_id": _PRODUCTION_PAIR_ID(body),
        "body": body,
    }
    return _PRODUCTION_VALIDATE_SCHEMA(document)


def _run_document(prepared: Mapping[str, Any], bindings) -> dict[str, Any]:
    body = {
        "authority": (
            "complete_121_pair_diagnostic_assembly_only_no_durable_fibre_"
            "or_downstream_authority"),
        "prepared_bundle_id": prepared["bundle_id"],
        "record_count": RECORD_COUNT,
        "ordered_record_ids": [
            row["record_id"] for row in prepared["records"]],
        "ordered_pair_count": PAIR_COUNT,
        "pair_bindings": bindings,
        "counters": {
            "complete_fibre_call_count": PAIR_COUNT,
            "pair_diagnostic_publish_count": PAIR_COUNT,
            "record_stage_call_count": 0,
            "source_profile_build_count": 0,
            "n_validity_replay_count": 0,
            "canonical_proposal_count": 0,
            "canonical_validator_count": 0,
        },
        "execution_scope": {
            "all_121_ordered_pairs_including_diagonal": True,
            "source_order_and_occurrence_multiplicity_retained": True,
            "subset_or_pair_cap_present": False,
            "prepared_cache_profile": "UNACTIVATED_INTERFACE_ONLY",
            "final_requires_all_pair_diagnostics": True,
        },
        "authority_boundaries": {
            field: False for field in _FALSE_AUTHORITIES},
    }
    document = {
        "schema": RUN_SCHEMA,
        "run_id": _PRODUCTION_RUN_ID(body),
        "body": body,
    }
    return _PRODUCTION_VALIDATE_SCHEMA(document)


def _expected_pairs(records):
    ordinal = 0
    for source in records:
        for target in records:
            ordinal += 1
            yield ordinal, source, target


def _validate_run_prepared(
        document: Any, *, output_root: str,
        prepared: Mapping[str, Any], repo: str) -> dict[str, Any]:
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    _PRODUCTION_SCHEMA_VALIDATOR()
    output = _PRODUCTION_REQUIRE_EXISTING_OUTPUT(output_root, root)
    exact = _PRODUCTION_VALIDATE_SCHEMA(document)
    if exact.get("schema") != RUN_SCHEMA:
        _reject("Kac fibre-only final document has the wrong schema")
    body = exact["body"]
    records = prepared["records"]
    if (
            exact["run_id"] != _PRODUCTION_RUN_ID(body) or
            body["prepared_bundle_id"] != prepared["bundle_id"] or
            body["ordered_record_ids"] != [
                row["record_id"] for row in records] or
            body["authority_boundaries"] != {
                field: False for field in _FALSE_AUTHORITIES}):
        _reject("Kac fibre-only final prepared join or authority changed")
    bindings = body["pair_bindings"]
    for binding, (ordinal, source, target) in zip(
            bindings, _PRODUCTION_EXPECTED_PAIRS(records)):
        relative = "pairs/pair_%03d.json" % ordinal
        expected_binding = {
            "pair_ordinal": ordinal,
            "source_record_id": source["record_id"],
            "target_record_id": target["record_id"],
            "relative_path": relative,
        }
        if any(binding.get(key) != value for key, value in
               expected_binding.items()):
            _reject("Kac fibre-only pair binding changed order or occurrence")
        pair, raw = _PRODUCTION_LOAD_DOCUMENT(output, relative)
        if (
                binding["byte_count"] != len(raw) or
                binding["sha256"] != _PRODUCTION_SHA256(raw) or
                binding["pair_id"] != pair.get("pair_id")):
            raise KacRank15FibreOnlyDisagreement(
                "Kac fibre-only pair binding differs from persisted bytes")
        pair = _PRODUCTION_VALIDATE_SCHEMA(pair)
        pair_body = pair["body"]
        if (
                pair.get("schema") != PAIR_SCHEMA or
                pair["pair_id"] != _PRODUCTION_PAIR_ID(pair_body) or
                pair_body["prepared_bundle_id"] != prepared["bundle_id"] or
                pair_body["pair_ordinal"] != ordinal or
                pair_body["source_record_id"] != source["record_id"] or
                pair_body["target_record_id"] != target["record_id"] or
                pair_body["source_exact_subject_sha256"] !=
                    source["exact_subject_sha256"] or
                pair_body["target_exact_subject_sha256"] !=
                    target["exact_subject_sha256"] or
                pair_body["authority_boundaries"] != {
                    field: False for field in _FALSE_AUTHORITIES}):
            _reject("Kac fibre-only pair exact join or authority changed")
        result = _PRODUCTION_VALIDATE_FIBRE(pair_body["fibre_result"])
        if (
                _PRODUCTION_CANONICAL_BYTES(result) !=
                    _PRODUCTION_CANONICAL_BYTES(
                        pair_body["fibre_result"]) or
                result["source_subject_sha256"] !=
                    source["exact_subject_sha256"] or
                result["product_subject_sha256"] !=
                    target["exact_subject_sha256"]):
            raise KacRank15FibreOnlyDisagreement(
                "Kac fibre-only persisted fibre changed exact subject")
    return exact


def _validate_run_core(
        document: Any, *, output_root: str,
        capability: RECORD.PreparedRecordCohort, repo: str) -> dict[str, Any]:
    prepared = _PRODUCTION_PREPARED(capability)
    return _PRODUCTION_VALIDATE_RUN_PREPARED(
        document, output_root=output_root, prepared=prepared, repo=repo)


def _run_prepared_core(
        *, prepared: Mapping[str, Any], output_root: str,
        repo: str, worker: Callable[..., Any],
        observe_inner_fibre: bool) -> dict[str, Any]:
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    _PRODUCTION_SCHEMA_VALIDATOR()
    output = _PRODUCTION_PREPARE_OUTPUT(output_root, root)
    bindings = []
    for ordinal, source, target in _PRODUCTION_EXPECTED_PAIRS(
            prepared["records"]):
        _PRODUCTION_EMIT_PROGRESS(
            ordinal=ordinal, source_record_id=source["record_id"],
            target_record_id=target["record_id"],
            phase="COMPLETE_N_FIBRE", state="STARTED", message=None)
        if observe_inner_fibre:
            result = worker(
                source["subject"], target["subject"],
                progress=_PRODUCTION_PAIR_PROGRESS_OBSERVER(
                    ordinal=ordinal,
                    source_record_id=source["record_id"],
                    target_record_id=target["record_id"],
                    clock=_PRODUCTION_MONOTONIC))
        else:
            result = worker(source["subject"], target["subject"])
        pair = _PRODUCTION_PAIR_DOCUMENT(
            prepared["bundle_id"], ordinal, source, target, result)
        _PRODUCTION_EMIT_PROGRESS(
            ordinal=ordinal, source_record_id=source["record_id"],
            target_record_id=target["record_id"],
            phase="COMPLETE_N_FIBRE", state="RETURNED", message=None)
        relative = "pairs/pair_%03d.json" % ordinal
        raw = _PRODUCTION_PUBLISH(output, relative, pair)
        bindings.append({
            "pair_ordinal": ordinal,
            "source_record_id": source["record_id"],
            "target_record_id": target["record_id"],
            "relative_path": relative,
            "byte_count": len(raw),
            "sha256": _PRODUCTION_SHA256(raw),
            "pair_id": pair["pair_id"],
        })
    if len(bindings) != PAIR_COUNT:
        _reject("Kac fibre-only execution did not complete all ordered pairs")
    document = _PRODUCTION_RUN_DOCUMENT(prepared, bindings)
    exact = _PRODUCTION_VALIDATE_RUN_PREPARED(
        document, output_root=output, prepared=prepared, repo=root)
    _PRODUCTION_PUBLISH(output, RUN_FILE, exact)
    reopened, raw = _PRODUCTION_LOAD_DOCUMENT(output, RUN_FILE)
    if raw != _PRODUCTION_CANONICAL_BYTES(exact):
        raise KacRank15FibreOnlyDisagreement(
            "Kac fibre-only final publication changed")
    return _PRODUCTION_VALIDATE_RUN_PREPARED(
        reopened, output_root=output, prepared=prepared, repo=root)


def _run_core(
        *, capability: RECORD.PreparedRecordCohort, output_root: str,
        repo: str, worker: Callable[..., Any]) -> dict[str, Any]:
    prepared = _PRODUCTION_PREPARED(capability)
    return _PRODUCTION_RUN_PREPARED_CORE(
        prepared=prepared, output_root=output_root, repo=repo, worker=worker,
        observe_inner_fibre=True)


# Freeze direct scientific, capability, storage, and validation callpoints.
_PRODUCTION_COPY_EXACT = _copy_exact
_PRODUCTION_CANONICAL_BYTES = _canonical_bytes
_PRODUCTION_SHA256 = _sha256
_PRODUCTION_EMIT_PROGRESS = _emit_operational_progress
_PRODUCTION_PAIR_PROGRESS_OBSERVER = _pair_progress_observer
_PRODUCTION_MONOTONIC = time.monotonic
_PRODUCTION_DOMAIN_ID = _domain_id
_PRODUCTION_PAIR_ID = _pair_id
_PRODUCTION_RUN_ID = _run_id
_PRODUCTION_WITHIN = _within
_PRODUCTION_REQUIRE_PREPARED = RECORD.require_prepared_cohort
_PRODUCTION_ENUMERATE_FIBRE = FIBRE.enumerate_complete_fibre
_PRODUCTION_VALIDATE_FIBRE = FIBRE.validate_result
_PRODUCTION_REQUIRE_REPOSITORY = _require_repository
_PRODUCTION_SCHEMA_VALIDATOR = _schema_validator
_PRODUCTION_VALIDATE_SCHEMA = _validate_schema
_PRODUCTION_SAFE_FILE = _safe_file
_PRODUCTION_EXPECTED_PAIRS = _expected_pairs
_PRODUCTION_VALIDATE_PREPARED_VALUE = _validate_prepared_value
_PRODUCTION_PREPARED = _prepared
_PRODUCTION_PREPARE_OUTPUT = _prepare_output_root
_PRODUCTION_REQUIRE_EXISTING_OUTPUT = _require_existing_output_root
_PRODUCTION_LOAD_DOCUMENT = _load_document
_PRODUCTION_PUBLISH = _publish_atomic
_PRODUCTION_PAIR_DOCUMENT = _pair_document
_PRODUCTION_RUN_DOCUMENT = _run_document
_PRODUCTION_VALIDATE_RUN_PREPARED = _validate_run_prepared
_PRODUCTION_VALIDATE_RUN = _validate_run_core
_PRODUCTION_RUN_PREPARED_CORE = _run_prepared_core
_PRODUCTION_RUN_CORE = _run_core
_FROZEN_CALLPOINTS = (
    _copy_exact,
    _canonical_bytes,
    _sha256,
    _emit_operational_progress,
    _pair_progress_observer,
    time.monotonic,
    _domain_id,
    _pair_id,
    _run_id,
    _within,
    RECORD.require_prepared_cohort,
    RECORD._decode_prepared_capability,
    RECORD._canonical_bytes,
    RECORD._sha256,
    FIBRE.enumerate_complete_fibre,
    FIBRE.validate_result,
    _require_repository,
    _schema_validator,
    _validate_schema,
    _safe_file,
    _expected_pairs,
    _validate_prepared_value,
    _prepared,
    _prepare_output_root,
    _require_existing_output_root,
    _load_document,
    _publish_atomic,
    _pair_document,
    _run_document,
    _validate_run_prepared,
    _validate_run_core,
    _run_prepared_core,
    _run_core,
)


def _require_callpoints_core(_expected=_FROZEN_CALLPOINTS) -> None:
    definitions = (
        _copy_exact,
        _canonical_bytes,
        _sha256,
        _emit_operational_progress,
        _pair_progress_observer,
        time.monotonic,
        _domain_id,
        _pair_id,
        _run_id,
        _within,
        RECORD.require_prepared_cohort,
        RECORD._decode_prepared_capability,
        RECORD._canonical_bytes,
        RECORD._sha256,
        FIBRE.enumerate_complete_fibre,
        FIBRE.validate_result,
        _require_repository,
        _schema_validator,
        _validate_schema,
        _safe_file,
        _expected_pairs,
        _validate_prepared_value,
        _prepared,
        _prepare_output_root,
        _require_existing_output_root,
        _load_document,
        _publish_atomic,
        _pair_document,
        _run_document,
        _validate_run_prepared,
        _validate_run_core,
        _run_prepared_core,
        _run_core,
    )
    aliases = (
        _PRODUCTION_COPY_EXACT,
        _PRODUCTION_CANONICAL_BYTES,
        _PRODUCTION_SHA256,
        _PRODUCTION_EMIT_PROGRESS,
        _PRODUCTION_PAIR_PROGRESS_OBSERVER,
        _PRODUCTION_MONOTONIC,
        _PRODUCTION_DOMAIN_ID,
        _PRODUCTION_PAIR_ID,
        _PRODUCTION_RUN_ID,
        _PRODUCTION_WITHIN,
        _PRODUCTION_REQUIRE_PREPARED,
        RECORD._PRODUCTION_DECODE_PREPARED,
        RECORD._PRODUCTION_CANONICAL_BYTES,
        RECORD._PRODUCTION_SHA256,
        _PRODUCTION_ENUMERATE_FIBRE,
        _PRODUCTION_VALIDATE_FIBRE,
        _PRODUCTION_REQUIRE_REPOSITORY,
        _PRODUCTION_SCHEMA_VALIDATOR,
        _PRODUCTION_VALIDATE_SCHEMA,
        _PRODUCTION_SAFE_FILE,
        _PRODUCTION_EXPECTED_PAIRS,
        _PRODUCTION_VALIDATE_PREPARED_VALUE,
        _PRODUCTION_PREPARED,
        _PRODUCTION_PREPARE_OUTPUT,
        _PRODUCTION_REQUIRE_EXISTING_OUTPUT,
        _PRODUCTION_LOAD_DOCUMENT,
        _PRODUCTION_PUBLISH,
        _PRODUCTION_PAIR_DOCUMENT,
        _PRODUCTION_RUN_DOCUMENT,
        _PRODUCTION_VALIDATE_RUN_PREPARED,
        _PRODUCTION_VALIDATE_RUN,
        _PRODUCTION_RUN_PREPARED_CORE,
        _PRODUCTION_RUN_CORE,
    )
    if (
            len(definitions) != len(_expected) or
            len(aliases) != len(_expected) or
            any(actual is not expected for actual, expected in zip(
                definitions, _expected)) or
            any(actual is not expected for actual, expected in zip(
                aliases, _expected))):
        _reject("Kac fibre-only production callpoint binding changed")


def _seal_guard(core):
    def guard() -> None:
        if (
                _require_production_callpoints is not guard or
                _PRODUCTION_GUARD is not guard or
                _require_callpoints_core is not core):
            _reject("Kac fibre-only guard binding changed")
        core()
    return guard


_require_production_callpoints = _seal_guard(_require_callpoints_core)
_PRODUCTION_GUARD = _require_production_callpoints


def _make_public_run(core, guard):
    def public(
            *, capability: RECORD.PreparedRecordCohort, output_root: str,
            repo: str = REPO) -> dict[str, Any]:
        """Run the fixed 121-pair route from one sealed prepared cohort."""
        if (
                run_fibre_only is not public or
                _PRODUCTION_PUBLIC_RUN is not public):
            _reject("Kac fibre-only public run binding changed")
        guard()
        return core(
            capability=capability, output_root=output_root, repo=repo,
            worker=_PRODUCTION_ENUMERATE_FIBRE)
    return public


run_fibre_only = _make_public_run(_PRODUCTION_RUN_CORE, _PRODUCTION_GUARD)
_PRODUCTION_PUBLIC_RUN = run_fibre_only


def _make_public_validate(core, guard):
    def public(
            document: Any, *, output_root: str,
            capability: RECORD.PreparedRecordCohort,
            repo: str = REPO) -> dict[str, Any]:
        """Reopen all 121 diagnostic files; do not rerun mathematics."""
        if (
                validate_run_result is not public or
                _PRODUCTION_PUBLIC_VALIDATE is not public):
            _reject("Kac fibre-only public validator binding changed")
        guard()
        return core(
            document, output_root=output_root, capability=capability,
            repo=repo)
    return public


validate_run_result = _make_public_validate(
    _PRODUCTION_VALIDATE_RUN, _PRODUCTION_GUARD)
_PRODUCTION_PUBLIC_VALIDATE = validate_run_result


def _run_fibre_only_for_test(
        *, capability: RECORD.PreparedRecordCohort, output_root: str,
        worker: Callable[[Any, Any], Any], repo: str = REPO, _token=None):
    """Private failure-injection seam with no production provenance."""
    if _token is not _TEST_TOKEN:
        _reject("Kac fibre-only test seam lacks its private token")
    _PRODUCTION_GUARD()
    prepared = _synthetic_prepared(capability, _token=_TEST_TOKEN)
    return _PRODUCTION_RUN_PREPARED_CORE(
        prepared=prepared, output_root=output_root, repo=repo, worker=worker,
        observe_inner_fibre=False)


def _validate_run_result_for_test(
        document: Any, *, output_root: str,
        capability: RECORD.PreparedRecordCohort, repo: str = REPO,
        _token=None) -> dict[str, Any]:
    """Private structural replay for synthetic diagnostics only."""
    if _token is not _TEST_TOKEN:
        _reject("Kac fibre-only synthetic validator lacks its private token")
    _PRODUCTION_GUARD()
    prepared = _synthetic_prepared(capability, _token=_TEST_TOKEN)
    return _PRODUCTION_VALIDATE_RUN_PREPARED(
        document, output_root=output_root, prepared=prepared, repo=repo)
