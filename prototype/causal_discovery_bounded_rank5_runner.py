#!/usr/bin/env python3
"""Complete released-L0 categorical-rank-five bounded discovery runner.

The scientific denominator is the frozen sixteen-record rank-five manifest.
One persistent source-blind proposer and one persistent exact verifier serve
the full cohort with global request ordinals.  Every normal-return F/R batch
is checked in full, every proved F parent opens R, and every proved R
occurrence is retained.

Validity is persisted, canonically reopened, and fully archive-replayed before
one atomic occurrence-preserving SP2 batch.  Persisted result validation may
replay exact Python identity algebra, but it never reruns C4, C5, or Julia SP2.
Own canon, all external databases, novelty, admission, release, and writers
remain outside this runner.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import sys
from typing import Any

import jsonschema

import canonical_identity as CI
import causal_discovery_bounded_multi_n_runner_core as CORE
import causal_discovery_bounded_rank2_pilot as BASE
import causal_discovery_bounded_rank5_manifest as MANIFEST
import causal_discovery_bounded_scientific_projection as PROJECTION
import solver_verifier_contract as CONTRACT


VALIDITY_SCHEMA = (
    "causal-discovery-bounded-rank5-validity-freeze@v1-candidate")
RESULT_SCHEMA = "causal-discovery-bounded-rank5-result@v1-candidate"
VALIDITY_FILE = "causal_discovery_bounded_rank5_validity_freeze.json"
RESULT_FILE = "causal_discovery_bounded_rank5_result.json"
ATTEMPT_DIRECTORY = BASE.ATTEMPT_DIRECTORY
COHORT_IDS = MANIFEST.COHORT_IDS
EXTERNAL_DATABASE_IDS = BASE.EXTERNAL_DATABASE_IDS

VALIDITY_AUTHORITY = (
    "complete_released_l0_rank5_source_blind_exact_f_r_occurrence_validity_"
    "freeze_no_identity_reference_novelty_or_admission")
RESULT_AUTHORITY = (
    "rank5_post_freeze_atomic_batch_sp2_identity_occurrences_no_own_canon_"
    "three_database_novelty_admission_release_or_product")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "causal_discovery_bounded_rank5_runner_v1_candidate.schema.json")
_FROZEN_REPOSITORY_ROOT = os.path.realpath(REPO)

_FALSE_AUTHORITIES = (
    "solution_family_exhaustion_authority",
    "candidate_search_completeness_authority",
    "global_equivalence_quotient_authority",
    "own_canon_reference_authority",
    "three_database_comparison_authority",
    "novelty_authority", "admission_authority", "release_authority",
    "current_view_authority", "writer_authority", "product_authority",
    "census_authority", "genesis_authority",
)
_IMMEDIATE_VALIDATION_TOKEN = object()
_NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN = object()


class BoundedRank5RunnerRejected(ValueError):
    """The cohort, frozen execution, join, or authority is malformed."""


class BoundedRank5RunnerUnavailable(RuntimeError):
    """A required proposer, verifier, archive, or SP2 runtime is unavailable."""


class BoundedRank5TopologyUnavailable(BoundedRank5RunnerUnavailable):
    """Exact operational topology differed without creating a verdict."""

    def __init__(self, diagnostic):
        try:
            raw = CI.canonical_json(diagnostic)
            self._diagnostic_raw = raw
        except (TypeError, ValueError) as exc:
            raise BoundedRank5RunnerUnavailable(
                "rank-5 topology diagnostic is not exact JSON") from exc
        super().__init__(
            "rank-5 persistent topology mismatch diagnostic=" + raw)

    @property
    def diagnostic(self):
        return CI.loads_exact_json(self._diagnostic_raw)


class BoundedRank5RunnerDisagreement(RuntimeError):
    """Completed exact identity components disagree."""


def _require_repository(
        repo: str = REPO,
        _expected_root: str = _FROZEN_REPOSITORY_ROOT) -> str:
    """Require every directly imported bounded-runner module from one root."""
    try:
        caller_root = os.path.realpath(os.fspath(repo))
        declared_roots = (
            os.path.realpath(os.fspath(REPO)),
            os.path.realpath(os.fspath(BASE.REPO)),
            os.path.realpath(os.fspath(MANIFEST.REPO)),
        )
        prototype_root = os.path.join(_expected_root, "prototype")
        actual_modules = (
            os.path.realpath(__file__),
            os.path.realpath(CORE.__file__),
            os.path.realpath(BASE.__file__),
            os.path.realpath(MANIFEST.__file__),
            os.path.realpath(PROJECTION.__file__),
        )
        expected_modules = (
            os.path.join(
                prototype_root,
                "causal_discovery_bounded_rank5_runner.py"),
            os.path.join(
                prototype_root,
                "causal_discovery_bounded_multi_n_runner_core.py"),
            os.path.join(
                prototype_root,
                "causal_discovery_bounded_rank2_pilot.py"),
            os.path.join(
                prototype_root,
                "causal_discovery_bounded_rank5_manifest.py"),
            os.path.join(
                prototype_root,
                "causal_discovery_bounded_scientific_projection.py"),
        )
    except (AttributeError, TypeError, ValueError) as exc:
        raise BoundedRank5RunnerRejected(
            "bounded rank-5 repository binding is malformed") from exc
    if (
            caller_root != _expected_root or
            declared_roots != (_expected_root,) * len(declared_roots) or
            actual_modules != expected_modules or
            os.path.realpath(_HERE) != prototype_root or
            os.path.realpath(SCHEMA_PATH) != os.path.join(
                prototype_root, "schemas",
                "causal_discovery_bounded_rank5_runner_v1_candidate."
                "schema.json")):
        raise BoundedRank5RunnerRejected(
            "bounded rank-5 modules do not share the caller repository")
    return caller_root


def _require_julia_project(environment, repo: str) -> str:
    """Bind the Julia executable/project before creating an output root."""
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    expected = os.path.realpath(os.path.join(root, "prototype", "jl"))
    try:
        configured_julia = environment["JULIA_BIN"].strip()
        configured = environment["JULIA_VERIFY_PROJECT"]
        actual = os.path.realpath(os.fspath(configured))
        resolved_julia = shutil.which(
            configured_julia, path=environment.get("PATH"))
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise BoundedRank5RunnerRejected(
            "bounded rank-5 Julia runtime is absent or malformed") from exc
    if (
            not configured_julia or resolved_julia is None or
            not os.access(resolved_julia, os.X_OK) or
            actual != expected or not os.path.isdir(expected)):
        raise BoundedRank5RunnerRejected(
            "bounded rank-5 Julia runtime is not executable or does not use "
            "the repository project")
    return expected


def _sha256(raw: bytes) -> str:
    return _PRODUCTION_HASHLIB_SHA256(raw).hexdigest()


def _copy_exact(value: Any) -> Any:
    try:
        return _PRODUCTION_CI_LOADS_EXACT_JSON(
            _PRODUCTION_CI_CANONICAL_JSON(value))
    except (TypeError, ValueError) as exc:
        raise BoundedRank5RunnerRejected(
            "bounded rank-5 value is not exact JSON") from exc


def _canonical_bytes(value: Any) -> bytes:
    return _PRODUCTION_CI_CANONICAL_BYTES(value)


def _schema_validator() -> jsonschema.Draft202012Validator:
    _PRODUCTION_REQUIRE_REPOSITORY(REPO)
    try:
        with open(SCHEMA_PATH, "rb") as handle:
            schema = _PRODUCTION_CI_LOADS_EXACT_JSON(
                handle.read().decode("utf-8"))
        _PRODUCTION_JSONSCHEMA_VALIDATOR.check_schema(schema)
    except (OSError, UnicodeError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise BoundedRank5RunnerUnavailable(
            "bounded rank-5 runner schema is unavailable") from exc
    return _PRODUCTION_JSONSCHEMA_VALIDATOR(schema)


def _artifact_file_reference(repo: str, relative: str, schema: str):
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    path = os.path.realpath(os.path.join(root, *relative.split("/")))
    if os.path.commonpath([root, path]) != root:
        raise BoundedRank5RunnerRejected(
            "bounded rank-5 source path escapes the repository")
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise BoundedRank5RunnerUnavailable(
            "bounded rank-5 source binding is unavailable") from exc
    return _PRODUCTION_ARTIFACT_REFERENCE(
        "bounded-rank5-source-sha256-" + _PRODUCTION_SHA256(raw),
        schema, raw), raw


_PRODUCTION_HASHLIB_SHA256 = hashlib.sha256
_PRODUCTION_CI_CANONICAL_BYTES = CI.canonical_bytes
_PRODUCTION_CI_CANONICAL_JSON = CI.canonical_json
_PRODUCTION_CI_LOADS_EXACT_JSON = CI.loads_exact_json
_PRODUCTION_JSONSCHEMA_VALIDATOR = jsonschema.Draft202012Validator
_PRODUCTION_ARTIFACT_REFERENCE = CONTRACT.artifact_reference
_PRODUCTION_DOCUMENT_REFERENCE = CONTRACT.document_reference
_PRODUCTION_BASE_CALLPOINT_CLOSURE = BASE._require_production_callpoints
_PRODUCTION_BASE_RING_SPEC = BASE._ring_spec
_PRODUCTION_BASE_SOURCE_BLIND_ENVIRONMENT = BASE._source_blind_environment
_PRODUCTION_BASE_SESSION_BINDING = BASE._session_binding
_PRODUCTION_BASE_EXECUTE_SEARCH_PHASE = BASE._execute_search_phase
_PRODUCTION_BASE_TOPOLOGY_OBSERVATION = BASE._topology_observation
_PRODUCTION_BASE_VALIDATE_ARCHIVE_STATE = BASE._validate_archive_state
_PRODUCTION_BASE_SURVIVOR_LOCATOR = BASE._survivor_locator
_PRODUCTION_BASE_VALIDATE_IDENTITY_DOCUMENT = BASE._validate_identity_document
_PRODUCTION_BASE_IDENTITY_ARCHIVE_JOIN = BASE._identity_archive_join
_PRODUCTION_BASE_EXECUTE_IDENTITY_BATCH_PHASE = (
    BASE._execute_identity_batch_phase)
_PRODUCTION_BASE_GUARD_OUTPUT_DIRECTORY = (
    BASE._PRODUCTION_GUARD_OUTPUT_DIRECTORY)
_PRODUCTION_BASE_WRITE_NEW = BASE._write_new
_PRODUCTION_BASE_LOAD_EXACT = BASE._load_exact
_PRODUCTION_BASE_CLOSE_SESSIONS = BASE._close_sessions
_PRODUCTION_CORE_EXECUTE_SEARCH_PHASE = CORE.execute_search_phase
_PRODUCTION_CORE_VERIFICATION_INVOCATION_PROFILE = (
    CORE.verification_invocation_profile)
_PRODUCTION_CORE_TOPOLOGY_OBSERVATION = CORE.topology_observation
_PRODUCTION_CORE_IDENTITY_OCCURRENCE_IDS = CORE.identity_occurrence_ids
_PRODUCTION_CORE_EXECUTE_IDENTITY_BATCH_PHASE = (
    CORE.execute_identity_batch_phase)
_PRODUCTION_MANIFEST_LOAD = MANIFEST.load_manifest
_PRODUCTION_MANIFEST_COHORT = MANIFEST.load_cohort
_PRODUCTION_SCIENTIFIC_PROJECTION = PROJECTION.scientific_projection


def _ring_spec(ring_id: str, record: dict[str, Any]) -> dict[str, Any]:
    try:
        return _PRODUCTION_BASE_RING_SPEC(
            ring_id, record, MANIFEST.RANK)
    except BASE.BoundedRank2PilotRejected as exc:
        raise BoundedRank5RunnerRejected(
            "released rank-5 record does not form an exact scalar N input") \
            from exc


def _load_cohort_core(repo: str = REPO) -> dict[str, Any]:
    """Load all sixteen source-derived rank-five inputs in frozen order."""
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    try:
        loaded = _PRODUCTION_MANIFEST_COHORT(repo=root)
    except MANIFEST.BoundedRank5ManifestRejected as exc:
        raise BoundedRank5RunnerRejected(
            "bounded rank-5 input manifest did not replay") from exc
    manifest = loaded["manifest"]
    manifest_reference, _manifest_raw = _PRODUCTION_ARTIFACT_FILE_REFERENCE(
        root,
        "prototype/campaigns/causal_discovery_bounded_rank5_manifest_v1.json",
        MANIFEST.MANIFEST_SCHEMA)
    release_reference, _release_raw = _PRODUCTION_ARTIFACT_FILE_REFERENCE(
        root, manifest["body"]["source_binding"]["released_window"]["file"],
        "category-coordinate-window-release@v1")
    canon_reference, _canon_raw = _PRODUCTION_ARTIFACT_FILE_REFERENCE(
        root, manifest["body"]["source_binding"]["canon_manifest"]["file"],
        BASE.L0_CANON.CANON_SCHEMA)
    rank_relative = manifest["body"]["source_binding"]["rank_file"]["file"]
    rank_reference, _rank_raw = _PRODUCTION_ARTIFACT_FILE_REFERENCE(
        root, rank_relative, BASE.L0_CANON.RANK_SCHEMA)
    manifest_rows = manifest["body"]["cohort"]["records"]
    rings = []
    for row, source in zip(manifest_rows, loaded["records"]):
        if (
                source["cohort_ordinal"] != row["cohort_ordinal"] or
                source["ring_id"] != row["ring_id"]):
            raise BoundedRank5RunnerRejected(
                "rank-5 manifest/source record join changed")
        record = source["source_record"]
        record_raw = _PRODUCTION_CANONICAL_BYTES(record)
        if _PRODUCTION_SHA256(record_raw) != row["source_record_sha256"]:
            raise BoundedRank5RunnerRejected(
                "rank-5 source record digest changed")
        spec = _PRODUCTION_RING_SPEC(row["ring_id"], record)
        spec_raw = _PRODUCTION_CANONICAL_BYTES(spec)
        rings.append({
            "cohort_ordinal": row["cohort_ordinal"],
            "ring_id": row["ring_id"],
            "categorical_rank": MANIFEST.RANK,
            "canon_position": row["canon_position"],
            "rank_file": rank_relative,
            "rank_file_reference": _PRODUCTION_COPY_EXACT(rank_reference),
            "source_record_reference": _PRODUCTION_ARTIFACT_REFERENCE(
                "bounded-rank5-l0-record-sha256-" +
                _PRODUCTION_SHA256(record_raw),
                row["source_record_schema"], record_raw),
            "input_spec": spec,
            "input_reference": _PRODUCTION_ARTIFACT_REFERENCE(
                "bounded-rank5-input-sha256-" +
                _PRODUCTION_SHA256(spec_raw),
                "complete-exact-n-presentation@v1", spec_raw),
        })
    if (
            tuple(row["ring_id"] for row in rings) != COHORT_IDS or
            [row["cohort_ordinal"] for row in rings] != list(
                range(1, MANIFEST.RECORD_COUNT + 1))):
        raise BoundedRank5RunnerRejected(
            "bounded rank-5 cohort is incomplete or reordered")
    return {
        "profile": "complete-released-l0-canonical-rank-5@v1",
        "selection_semantics": (
            "all_released_l0_canonical_records_at_categorical_rank_5"),
        "rank5_manifest_reference": manifest_reference,
        "rank5_manifest_id": manifest["manifest_id"],
        "release_reference": release_reference,
        "canon_manifest_reference": canon_reference,
        "ring_count": len(rings),
        "rings": rings,
    }


def _source_blind_environment(environment=None):
    try:
        return _PRODUCTION_BASE_SOURCE_BLIND_ENVIRONMENT(environment)
    except BASE.BoundedRank2PilotRejected as exc:
        raise BoundedRank5RunnerRejected(str(exc)) from exc


def _session_binding(proposer):
    try:
        return _PRODUCTION_BASE_SESSION_BINDING(proposer)
    except BASE.BoundedRank2PilotRejected as exc:
        raise BoundedRank5RunnerRejected(str(exc)) from exc


def _execute_search_phase(
        cohort, *, base_directory, environment, proposer, verifier,
        supervise_fusion, supervise_braiding, summarize):
    try:
        return _PRODUCTION_CORE_EXECUTE_SEARCH_PHASE(
            cohort, base_directory=base_directory, environment=environment,
            proposer=proposer, verifier=verifier,
            supervise_fusion=supervise_fusion,
            supervise_braiding=supervise_braiding, summarize=summarize,
            attempt_namespace="rank5-bounded",
            canonical_bytes=_PRODUCTION_CANONICAL_BYTES,
            sha256=_PRODUCTION_SHA256,
            copy_exact=_PRODUCTION_COPY_EXACT,
            survivor_locator=_PRODUCTION_SURVIVOR_LOCATOR,
            nonterminal_exception_types=(
                BASE.ATTEMPT.CausalCategoryAttemptNonterminal,),
            unavailable_fusion_message=(
                "fusion producer did not complete a normal-return archive"),
            unavailable_braiding_message=(
                "dependent R producer did not complete a normal-return "
                "archive"))
    except CORE.BoundedMultiNCoreUnavailable as exc:
        raise BoundedRank5RunnerUnavailable(str(exc)) from exc
    except CORE.BoundedMultiNCoreRejected as exc:
        raise BoundedRank5RunnerRejected(str(exc)) from exc


def _search_phase(
        cohort, *, base_directory, environment, proposer, verifier):
    if (
            type(proposer) is not BASE._PRODUCTION_PROPOSER_SESSION or
            type(verifier) is not BASE._PRODUCTION_VERIFIER_SESSION):
        raise BoundedRank5RunnerRejected(
            "production rank-5 search lacks its persistent sessions")
    return _PRODUCTION_EXECUTE_SEARCH_PHASE(
        cohort, base_directory=base_directory, environment=environment,
        proposer=proposer, verifier=verifier,
        supervise_fusion=BASE._PRODUCTION_SUPERVISE_FUSION,
        supervise_braiding=BASE._PRODUCTION_SUPERVISE_BRAIDING,
        summarize=BASE._PRODUCTION_ATTEMPT_SUMMARY)


def _nonproduction_injected_search_phase(
        cohort, *, base_directory, environment, proposer, verifier,
        supervise_fusion, supervise_braiding, summarize, _token=None):
    if _token is not _NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN:
        raise BoundedRank5RunnerRejected(
            "nonproduction rank-5 search lacks its private capability")
    return _execute_search_phase(
        cohort, base_directory=base_directory, environment=environment,
        proposer=proposer, verifier=verifier,
        supervise_fusion=supervise_fusion,
        supervise_braiding=supervise_braiding, summarize=summarize)


def _verification_invocation_profile(ring_runs):
    """Separate every verify call from nonempty worker transports."""
    try:
        return _PRODUCTION_CORE_VERIFICATION_INVOCATION_PROFILE(ring_runs)
    except CORE.BoundedMultiNCoreUnavailable as exc:
        raise BoundedRank5RunnerUnavailable(
            "rank-5 verification invocation summary is incomplete") from exc


def _topology_observation(proposer_telemetry, verifier_telemetry, ring_runs):
    try:
        return _PRODUCTION_CORE_TOPOLOGY_OBSERVATION(
            proposer_telemetry, verifier_telemetry, ring_runs,
            diagnostic_schema=(
                "causal-discovery-bounded-rank5-topology-mismatch@v1-"
                "diagnostic"))
    except CORE.BoundedMultiNCoreTopologyUnavailable as exc:
        raise BoundedRank5TopologyUnavailable(exc.diagnostic) from exc
    except CORE.BoundedMultiNCoreUnavailable as exc:
        raise BoundedRank5RunnerUnavailable(
            "rank-5 persistent campaign topology telemetry is incomplete") \
            from exc


def _implementation_binding(repo: str = REPO) -> dict[str, Any]:
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    files = (
        "prototype/causal_discovery_bounded_rank5_runner.py",
        "prototype/causal_discovery_bounded_multi_n_runner_core.py",
        "prototype/schemas/"
        "causal_discovery_bounded_rank5_runner_v1_candidate.schema.json",
        "prototype/causal_discovery_bounded_rank2_pilot.py",
        "prototype/causal_discovery_bounded_scientific_projection.py",
        "prototype/causal_discovery_bounded_rank5_manifest.py",
    )
    rows = []
    for relative in files:
        reference, raw = _PRODUCTION_ARTIFACT_FILE_REFERENCE(
            root, relative, "bounded-runner-implementation-source@v1")
        rows.append({
            "relative_path": relative,
            "byte_count": len(raw),
            "sha256": reference["sha256"],
        })
    return {
        "profile": "causal-discovery-bounded-rank5-runner@candidate-v1",
        "files": rows,
        "complete_transitive_component_closure_claimed": False,
    }


def _validity_id(body: dict[str, Any]) -> str:
    return (
        "causal-discovery-bounded-rank5-validity-sha256-" +
        _PRODUCTION_SHA256(
            b"autoTQFT\0bounded-rank5-validity@v1\0" +
            _PRODUCTION_CANONICAL_BYTES(body)))


def _result_id(body: dict[str, Any]) -> str:
    return (
        "causal-discovery-bounded-rank5-result-sha256-" +
        _PRODUCTION_SHA256(
            b"autoTQFT\0bounded-rank5-result@v1\0" +
            _PRODUCTION_CANONICAL_BYTES(body)))


def _validity_document(
        cohort, session_binding, ring_runs, live_survivors, topology,
        repo=REPO):
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    body = {
        "authority": VALIDITY_AUTHORITY,
        "implementation": _PRODUCTION_IMPLEMENTATION_BINDING(root),
        "source_mode": "source_blind_discovery",
        "cohort": _PRODUCTION_COPY_EXACT(cohort),
        "operational_scope": {
            "operational_rank_cap_applied": False,
            "operational_count_cap_applied": False,
            "diagnostic_wall_time_stop_seconds": None,
            "diagnostic_process_tree_memory_stop_bytes": None,
            "worker_count": 1,
            "time_for_space_substitution": False,
        },
        "proposer_session_binding": _PRODUCTION_COPY_EXACT(session_binding),
        "ring_runs": _PRODUCTION_COPY_EXACT(ring_runs),
        "survivor_locators": [
            _PRODUCTION_COPY_EXACT(row[0]) for row in live_survivors],
        "all_proved_f_parents_opened": True,
        "all_normal_return_batches_locally_verified_in_full": True,
        "all_proved_r_occurrences_retained": True,
        "identity_phase_started": False,
        "execution_topology_observation": _PRODUCTION_COPY_EXACT(topology),
        "full_worker_telemetry_persisted": False,
        "execution_topology_observation_persisted": True,
        "telemetry_verdict_authority": False,
        "persistent_artifact_emitted": True,
        "standalone_durable_validity_authority": False,
        **{field: False for field in _FALSE_AUTHORITIES},
    }
    return {
        "schema": VALIDITY_SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "validity_freeze_id": _PRODUCTION_VALIDITY_ID(body),
        "body": body,
    }


def _reference_matches(reference, raw: bytes, label: str) -> None:
    try:
        expected = _PRODUCTION_ARTIFACT_REFERENCE(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise BoundedRank5RunnerRejected(label + " reference is invalid") \
            from exc
    if expected != reference:
        raise BoundedRank5RunnerRejected(label + " bytes changed")


def _validate_archive_state(
        summary, role, base_directory, expected_ordinal, session_binding,
        expected_inputs=None):
    try:
        return _PRODUCTION_BASE_VALIDATE_ARCHIVE_STATE(
            summary, role, base_directory, expected_ordinal,
            session_binding, expected_inputs)
    except BASE.BoundedRank2PilotUnavailable as exc:
        raise BoundedRank5RunnerUnavailable(str(exc)) from exc
    except BASE.BoundedRank2PilotRejected as exc:
        raise BoundedRank5RunnerRejected(str(exc)) from exc


def _survivor_locator(
        ring, parent_ordinal, braiding_ordinal, child_ordinal,
        parent_row, child_row, survivor_ordinal):
    return _PRODUCTION_BASE_SURVIVOR_LOCATOR(
        ring, parent_ordinal, braiding_ordinal, child_ordinal,
        parent_row, child_row, survivor_ordinal)


def _validate_validity_freeze_core(
        document, *, result_root, repo=REPO, full_archive_reopen=True):
    """Validate the complete rank-five freeze; never rerun C4/C5/SP2."""
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    try:
        _PRODUCTION_SCHEMA_VALIDATOR().validate(document)
    except jsonschema.ValidationError as exc:
        raise BoundedRank5RunnerRejected(
            "bounded rank-5 validity schema rejected the document") from exc
    if document.get("schema") != VALIDITY_SCHEMA:
        raise BoundedRank5RunnerRejected(
            "document is not a rank-5 validity freeze")
    body = document["body"]
    if (
            document["validity_freeze_id"] != _PRODUCTION_VALIDITY_ID(body) or
            body["authority"] != VALIDITY_AUTHORITY or
            body["implementation"] !=
                _PRODUCTION_IMPLEMENTATION_BINDING(root) or
            body["source_mode"] != "source_blind_discovery" or
            body["identity_phase_started"] is not False or
            body["full_worker_telemetry_persisted"] is not False or
            body["execution_topology_observation_persisted"] is not True or
            body["telemetry_verdict_authority"] is not False or
            body["persistent_artifact_emitted"] is not True or
            body["standalone_durable_validity_authority"] is not False or
            any(body[field] is not False for field in _FALSE_AUTHORITIES)):
        raise BoundedRank5RunnerRejected(
            "bounded rank-5 validity crossed an authority boundary")
    cohort = _PRODUCTION_LOAD_COHORT(root)
    if body["cohort"] != cohort:
        raise BoundedRank5RunnerRejected(
            "bounded rank-5 validity changed its frozen cohort")
    if body["operational_scope"] != {
            "operational_rank_cap_applied": False,
            "operational_count_cap_applied": False,
            "diagnostic_wall_time_stop_seconds": None,
            "diagnostic_process_tree_memory_stop_bytes": None,
            "worker_count": 1,
            "time_for_space_substitution": False,
    }:
        raise BoundedRank5RunnerRejected(
            "bounded rank-5 validity acquired an operational cap")

    ring_runs = body["ring_runs"]
    if [row["ring_id"] for row in ring_runs] != list(COHORT_IDS):
        raise BoundedRank5RunnerRejected(
            "bounded rank-5 validity omitted or reordered a ring")
    ordinals = []
    proved_parent_count = 0
    attempt_ids = []
    terminal_locators = []
    expected_survivors = []
    base_directory = os.path.join(
        os.path.realpath(result_root), ATTEMPT_DIRECTORY)
    session_binding = body["proposer_session_binding"]
    for ring, run in zip(cohort["rings"], ring_runs):
        if (
                run["cohort_ordinal"] != ring["cohort_ordinal"] or
                run["ring_id"] != ring["ring_id"]):
            raise BoundedRank5RunnerRejected(
                "rank-5 ring run changed its exact cohort join")
        try:
            fusion_rows = BASE._PRODUCTION_VALIDATE_ATTEMPT_SUMMARY(
                run["fusion_attempt"], "fusion")
        except (KeyError, TypeError, ValueError) as exc:
            raise BoundedRank5RunnerRejected(
                "rank-5 F attempt summary is invalid") from exc
        attempt_ids.append(run["fusion_attempt"]["attempt_id"])
        terminal_locators.append((
            run["fusion_attempt"]["attempt_id"],
            run["fusion_attempt"]["terminal_manifest_id"]))
        proved = [
            ordinal for ordinal, row in enumerate(fusion_rows, 1)
            if row["receipt"]["body"]["outcome"] == "PROVED"]
        if [row["parent_verification_ordinal"]
                for row in run["braiding_attempts"]] != proved:
            raise BoundedRank5RunnerRejected(
                "rank-5 validity did not open every proved F parent")
        proved_parent_count += len(proved)
        ordinals.append(run["fusion_request_ordinal"])
        if full_archive_reopen:
            _PRODUCTION_VALIDATE_ARCHIVE_STATE(
                run["fusion_attempt"], "fusion", base_directory,
                run["fusion_request_ordinal"], session_binding,
                [ring["input_reference"]])
        for braiding_ordinal, row in enumerate(
                run["braiding_attempts"], 1):
            if (
                    row["status"] != "COMPLETED" or
                    row["nonterminal_attempt"] is not None):
                raise BoundedRank5RunnerRejected(
                    "rank-5 validity retained a non-normal R return")
            try:
                parent = BASE._PRODUCTION_VALIDATE_PARENT_JOIN(
                    row, run["fusion_attempt"], fusion_rows)
            except (KeyError, TypeError, ValueError) as exc:
                raise BoundedRank5RunnerRejected(
                    "rank-5 R attempt changed its F parent") from exc
            attempt_ids.append(row["attempt"]["attempt_id"])
            terminal_locators.append((
                row["attempt"]["attempt_id"],
                row["attempt"]["terminal_manifest_id"]))
            ordinals.append(row["request_ordinal"])
            if full_archive_reopen:
                state = _PRODUCTION_VALIDATE_ARCHIVE_STATE(
                    row["attempt"], "braiding", base_directory,
                    row["request_ordinal"], session_binding)
                expected_inputs = [
                    row["parent_proposal_reference"],
                    _PRODUCTION_DOCUMENT_REFERENCE(parent["receipt"]),
                ]
                if state["intent"]["body"]["input_artifacts"] != expected_inputs:
                    raise BoundedRank5RunnerRejected(
                        "fresh rank-5 R archive changed its exact F request")
            try:
                child_rows = BASE._PRODUCTION_VALIDATE_ATTEMPT_SUMMARY(
                    row["attempt"], "braiding")
            except (KeyError, TypeError, ValueError) as exc:
                raise BoundedRank5RunnerRejected(
                    "rank-5 R attempt summary is invalid") from exc
            for child_ordinal, child in enumerate(child_rows, 1):
                if child["receipt"]["body"]["outcome"] == "PROVED":
                    expected_survivors.append(_PRODUCTION_SURVIVOR_LOCATOR(
                        ring, row["parent_verification_ordinal"],
                        braiding_ordinal, child_ordinal, parent, child,
                        len(expected_survivors) + 1))
    if ordinals != list(range(1, len(ordinals) + 1)):
        raise BoundedRank5RunnerRejected(
            "rank-5 request ordinals are not one global sequence")
    if (
            len(attempt_ids) != len(set(attempt_ids)) or
            len(terminal_locators) != len(set(terminal_locators))):
        raise BoundedRank5RunnerRejected(
            "rank-5 validity repeats an attempt locator")
    if full_archive_reopen:
        expected_entries = {
            "attempt-" + _PRODUCTION_SHA256(attempt_id.encode("ascii"))
            for attempt_id in attempt_ids
        }
        try:
            actual_entries = set(os.listdir(base_directory))
        except OSError as exc:
            raise BoundedRank5RunnerRejected(
                "rank-5 attempt directory is unavailable") from exc
        if actual_entries != expected_entries or any(
                not os.path.isdir(os.path.join(base_directory, entry)) or
                os.path.islink(os.path.join(base_directory, entry))
                for entry in actual_entries):
            raise BoundedRank5RunnerRejected(
                "rank-5 attempt archive omitted or added roots")
    if body["survivor_locators"] != expected_survivors:
        raise BoundedRank5RunnerRejected(
            "rank-5 validity omitted or reordered a proved R occurrence")
    expected_topology = {
        "persistent_proposer_session_count": 1,
        "persistent_verifier_session_count": 1,
        "proposer_worker_process_started_count": 1,
        "proposer_worker_restart_count": 0,
        "proposer_worker_poison_count": 0,
        "global_request_count": len(ordinals),
        "fusion_request_count": len(ring_runs),
        "braiding_request_count": proved_parent_count,
        "verifier_worker_process_started_count": 1,
        "verifier_worker_restart_count": 0,
        "verifier_worker_poison_count": 0,
        "primary_verification_batch_count": (
            len(ring_runs) - sum(
                not run["fusion_attempt"]["proposal_ids"]
                for run in ring_runs)),
        "braided_child_verification_batch_count": (
            proved_parent_count - sum(
                not row["attempt"]["proposal_ids"]
                for run in ring_runs
                for row in run["braiding_attempts"])),
        "primary_verification_invocation_count": len(ring_runs),
        "braided_child_verification_invocation_count": proved_parent_count,
        "primary_empty_verification_invocation_count": sum(
            not run["fusion_attempt"]["proposal_ids"]
            for run in ring_runs),
        "braided_child_empty_verification_invocation_count": sum(
            not row["attempt"]["proposal_ids"]
            for run in ring_runs for row in run["braiding_attempts"]),
    }
    if body["execution_topology_observation"] != expected_topology:
        raise BoundedRank5RunnerRejected(
            "rank-5 persisted topology is inconsistent")
    return document


def _validity_reference(document):
    raw = _PRODUCTION_CANONICAL_BYTES(document)
    return _PRODUCTION_ARTIFACT_REFERENCE(
        document["validity_freeze_id"], VALIDITY_SCHEMA, raw)


def _validate_identity_document(document):
    try:
        return _PRODUCTION_BASE_VALIDATE_IDENTITY_DOCUMENT(document)
    except BASE.BoundedRank2PilotUnavailable as exc:
        raise BoundedRank5RunnerUnavailable(str(exc)) from exc
    except BASE.BoundedRank2PilotDisagreement as exc:
        raise BoundedRank5RunnerDisagreement(str(exc)) from exc
    except BASE.BoundedRank2PilotRejected as exc:
        raise BoundedRank5RunnerRejected(str(exc)) from exc


def _identity_archive_join(document, locator, cohort, ring_runs):
    try:
        return _PRODUCTION_BASE_IDENTITY_ARCHIVE_JOIN(
            document, locator, cohort, ring_runs)
    except BASE.BoundedRank2PilotRejected as exc:
        raise BoundedRank5RunnerRejected(str(exc)) from exc


def _identity_join(document, locator, cohort, ring_runs):
    _PRODUCTION_VALIDATE_IDENTITY_DOCUMENT(document)
    _PRODUCTION_IDENTITY_ARCHIVE_JOIN(
        document, locator, cohort, ring_runs)


def _execute_identity_batch_phase(
        frozen_validity, live_survivors, *, environment, resolve_batch,
        validate_immediate_batch, validate_join):
    try:
        return _PRODUCTION_CORE_EXECUTE_IDENTITY_BATCH_PHASE(
            frozen_validity, live_survivors, environment=environment,
            resolve_batch=resolve_batch,
            validate_immediate_batch=validate_immediate_batch,
            validate_join=validate_join,
            occurrence_id_prefix="bounded-rank5-survivor-",
            copy_exact=_PRODUCTION_COPY_EXACT,
            unavailable_exception_types=(
                BASE.SURVIVOR.CausalSurvivorIdentityUnavailable,),
            disagreement_exception_types=(
                BASE.SURVIVOR.CausalSurvivorIdentityDisagreement,
                CI.IdentityCollisionError),
            rejected_exception_types=(
                BASE.SURVIVOR.CausalSurvivorIdentityRejected,))
    except CORE.BoundedMultiNCoreUnavailable as exc:
        raise BoundedRank5RunnerUnavailable(str(exc)) from exc
    except CORE.BoundedMultiNCoreDisagreement as exc:
        raise BoundedRank5RunnerDisagreement(str(exc)) from exc
    except CORE.BoundedMultiNCoreRejected as exc:
        raise BoundedRank5RunnerRejected(str(exc)) from exc


def _identity_phase(frozen_validity, live_survivors, *, environment):
    """Run one atomic SP2 batch after the complete validity reopen."""
    return _PRODUCTION_EXECUTE_IDENTITY_BATCH_PHASE(
        frozen_validity, live_survivors, environment=environment,
        resolve_batch=BASE._PRODUCTION_RESOLVE_IDENTITY_BATCH,
        validate_immediate_batch=(
            BASE._PRODUCTION_VALIDATE_IMMEDIATE_IDENTITY_BATCH),
        validate_join=_identity_archive_join)


def _nonproduction_injected_identity_phase(
        frozen_validity, live_survivors, *, environment, resolve_batch,
        validate_immediate_batch, validate_join, _token=None):
    if _token is not _NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN:
        raise BoundedRank5RunnerRejected(
            "nonproduction rank-5 identity lacks its private capability")
    return _execute_identity_batch_phase(
        frozen_validity, live_survivors, environment=environment,
        resolve_batch=resolve_batch,
        validate_immediate_batch=validate_immediate_batch,
        validate_join=validate_join)


def _result_document(validity, identities, repo=REPO):
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    locators = validity["body"]["survivor_locators"]
    if len(identities) != len(locators):
        raise BoundedRank5RunnerRejected(
            "rank-5 identity count differs from survivor occurrence count")
    occurrences = [
        {
            "survivor_locator": _PRODUCTION_COPY_EXACT(locator),
            "survivor_identity_result": _PRODUCTION_COPY_EXACT(identity),
            "own_canon_status": "PENDING_NOT_EVALUATED",
        }
        for locator, identity in zip(locators, identities)
    ]
    body = {
        "authority": RESULT_AUTHORITY,
        "implementation": _PRODUCTION_IMPLEMENTATION_BINDING(root),
        "validity_freeze": _PRODUCTION_VALIDITY_REFERENCE(validity),
        "outcome": (
            "EXACT_IDENTITY_OCCURRENCES_ESTABLISHED" if occurrences else
            "NO_PROVED_R_OCCURRENCE_RETAINED"),
        "identity_occurrences": occurrences,
        "identity_kernel_execution_count": len(occurrences),
        "all_exact_valid_identity_occurrences_retained": True,
        "first_positive_short_circuit_used": False,
        "local_category_algebra_recomputed_post_freeze": False,
        "persisted_validator_replays_python_identity_validation": True,
        "persisted_validator_reruns_sp2_kernel": False,
        "own_canon": {
            "status": "PENDING_NOT_EVALUATED",
            "lookup_performed": False,
            "match_count": None,
            "empty_lookup_interpreted_as_new_identity": False,
        },
        "external_databases": [
            {"database_id": database_id, "status": "NOT_EVALUATED"}
            for database_id in EXTERNAL_DATABASE_IDS
        ],
        "persistent_artifact_emitted": True,
        "standalone_durable_identity_authority": False,
        **{field: False for field in _FALSE_AUTHORITIES},
    }
    return {
        "schema": RESULT_SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "result_id": _PRODUCTION_RESULT_ID(body),
        "body": body,
    }


def _load_exact(path, label):
    _PRODUCTION_REQUIRE_REPOSITORY(REPO)
    try:
        return _PRODUCTION_BASE_LOAD_EXACT(path, label)
    except BASE.BoundedRank2PilotRejected as exc:
        raise BoundedRank5RunnerRejected(str(exc)) from exc


def _validate_result_schema(document):
    try:
        _PRODUCTION_SCHEMA_VALIDATOR().validate(document)
    except jsonschema.ValidationError as exc:
        raise BoundedRank5RunnerRejected(
            "bounded rank-5 result schema rejected the document") from exc
    if document.get("schema") != RESULT_SCHEMA:
        raise BoundedRank5RunnerRejected(
            "document is not a bounded rank-5 result")


def _validate_result_envelope(document, validity, validity_raw, repo):
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    body = document["body"]
    _PRODUCTION_REFERENCE_MATCHES(
        body["validity_freeze"], validity_raw,
        "bounded rank-5 validity freeze")
    if (
            body["validity_freeze"] !=
                _PRODUCTION_VALIDITY_REFERENCE(validity) or
            document["result_id"] != _PRODUCTION_RESULT_ID(body) or
            body["authority"] != RESULT_AUTHORITY or
            body["implementation"] !=
                _PRODUCTION_IMPLEMENTATION_BINDING(root) or
            body["identity_kernel_execution_count"] !=
                len(body["identity_occurrences"]) or
            body["all_exact_valid_identity_occurrences_retained"] is not
                True or
            body["first_positive_short_circuit_used"] is not False or
            body["local_category_algebra_recomputed_post_freeze"] is not
                False or
            body["persisted_validator_replays_python_identity_validation"]
                is not True or
            body["persisted_validator_reruns_sp2_kernel"] is not False or
            body["persistent_artifact_emitted"] is not True or
            body["standalone_durable_identity_authority"] is not False or
            any(body[field] is not False for field in _FALSE_AUTHORITIES)):
        raise BoundedRank5RunnerRejected(
            "bounded rank-5 result crossed an authority boundary")
    locators = validity["body"]["survivor_locators"]
    if [row["survivor_locator"]
            for row in body["identity_occurrences"]] != locators:
        raise BoundedRank5RunnerRejected(
            "bounded rank-5 result omitted or reordered an occurrence")
    expected_outcome = (
        "EXACT_IDENTITY_OCCURRENCES_ESTABLISHED" if locators else
        "NO_PROVED_R_OCCURRENCE_RETAINED")
    if (
            body["identity_kernel_execution_count"] != len(locators) or
            body["outcome"] != expected_outcome):
        raise BoundedRank5RunnerRejected(
            "bounded rank-5 result changed its complete occurrence outcome")
    expected_own_canon = {
        "status": "PENDING_NOT_EVALUATED",
        "lookup_performed": False,
        "match_count": None,
        "empty_lookup_interpreted_as_new_identity": False,
    }
    if (
            body["own_canon"] != expected_own_canon or
            any(row["own_canon_status"] != "PENDING_NOT_EVALUATED"
                for row in body["identity_occurrences"]) or
            body["external_databases"] != [
                {"database_id": database_id, "status": "NOT_EVALUATED"}
                for database_id in EXTERNAL_DATABASE_IDS]):
        raise BoundedRank5RunnerRejected(
            "bounded rank-5 result invented reference or novelty status")
    return body


def _validate_result_identity_joins(body, validity):
    for row in body["identity_occurrences"]:
        _PRODUCTION_IDENTITY_JOIN(
            row["survivor_identity_result"], row["survivor_locator"],
            validity["body"]["cohort"], validity["body"]["ring_runs"])


def _validate_immediate_result_core(
        document, frozen_validity, *, result_root, repo=REPO, _token=None):
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    if _token is not _IMMEDIATE_VALIDATION_TOKEN:
        raise BoundedRank5RunnerRejected(
            "rank-5 immediate validation lacks its live-run capability")
    _PRODUCTION_VALIDATE_RESULT_SCHEMA(document)
    _PRODUCTION_VALIDATE_VALIDITY_FREEZE(
        frozen_validity, result_root=result_root, repo=root,
        full_archive_reopen=False)
    body = _PRODUCTION_VALIDATE_RESULT_ENVELOPE(
        document, frozen_validity,
        _PRODUCTION_CANONICAL_BYTES(frozen_validity), root)
    _PRODUCTION_VALIDATE_RESULT_IDENTITY_JOINS(body, frozen_validity)
    return document


def _validate_result_core(document, *, result_root, repo=REPO):
    """Reopen archives and Python identity evidence; never C4/C5/Julia SP2."""
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    _PRODUCTION_VALIDATE_RESULT_SCHEMA(document)
    validity, validity_raw = _PRODUCTION_LOAD_EXACT(
        os.path.join(os.path.realpath(result_root), VALIDITY_FILE),
        "bounded rank-5 validity freeze")
    body = _PRODUCTION_VALIDATE_RESULT_ENVELOPE(
        document, validity, validity_raw, root)
    _PRODUCTION_VALIDATE_VALIDITY_FREEZE(
        validity, result_root=result_root, repo=root,
        full_archive_reopen=True)
    _PRODUCTION_VALIDATE_RESULT_IDENTITY_JOINS(body, validity)
    return document


def _scientific_projection_core(document, validity):
    """Project a validated result without granting an additional authority."""
    _PRODUCTION_REQUIRE_REPOSITORY(REPO)
    return _PRODUCTION_SCIENTIFIC_PROJECTION(document, validity)


def _write_new(path, document):
    _PRODUCTION_REQUIRE_REPOSITORY(REPO)
    try:
        return _PRODUCTION_BASE_WRITE_NEW(path, document)
    except BASE.BoundedRank2PilotUnavailable as exc:
        raise BoundedRank5RunnerUnavailable(str(exc)) from exc


def _guard_output(output_dir, repo):
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    try:
        resolved = _PRODUCTION_BASE_GUARD_OUTPUT_DIRECTORY(output_dir, root)
    except BASE.BRAIDED.CausalDiscoveryBraidedPositiveRejected as exc:
        raise BoundedRank5RunnerRejected(str(exc)) from exc
    for name in (VALIDITY_FILE, RESULT_FILE):
        if os.path.lexists(os.path.join(resolved, name)):
            raise BoundedRank5RunnerRejected(
                "bounded rank-5 output already exists")
    return resolved


def _close_sessions(verifier, proposer):
    return _PRODUCTION_BASE_CLOSE_SESSIONS(verifier, proposer)


_PRODUCTION_SHA256 = _sha256
_PRODUCTION_COPY_EXACT = _copy_exact
_PRODUCTION_CANONICAL_BYTES = _canonical_bytes
_PRODUCTION_SCHEMA_VALIDATOR = _schema_validator
_PRODUCTION_ARTIFACT_FILE_REFERENCE = _artifact_file_reference
_PRODUCTION_REQUIRE_REPOSITORY = _require_repository
_PRODUCTION_REQUIRE_JULIA_PROJECT = _require_julia_project
_PRODUCTION_RING_SPEC = _ring_spec
_PRODUCTION_LOAD_COHORT_CORE = _load_cohort_core
_PRODUCTION_SOURCE_BLIND_ENVIRONMENT = _source_blind_environment
_PRODUCTION_SESSION_BINDING = _session_binding
_PRODUCTION_EXECUTE_SEARCH_PHASE = _execute_search_phase
_PRODUCTION_SEARCH_PHASE = _search_phase
_PRODUCTION_VERIFICATION_INVOCATION_PROFILE = (
    _verification_invocation_profile)
_PRODUCTION_TOPOLOGY_OBSERVATION = _topology_observation
_PRODUCTION_IMPLEMENTATION_BINDING = _implementation_binding
_PRODUCTION_VALIDITY_ID = _validity_id
_PRODUCTION_RESULT_ID = _result_id
_PRODUCTION_VALIDITY_DOCUMENT = _validity_document
_PRODUCTION_REFERENCE_MATCHES = _reference_matches
_PRODUCTION_VALIDATE_ARCHIVE_STATE = _validate_archive_state
_PRODUCTION_SURVIVOR_LOCATOR = _survivor_locator
_PRODUCTION_VALIDATE_VALIDITY_FREEZE_CORE = _validate_validity_freeze_core
_PRODUCTION_VALIDITY_REFERENCE = _validity_reference
_PRODUCTION_EXECUTE_IDENTITY_BATCH_PHASE = _execute_identity_batch_phase
_PRODUCTION_IDENTITY_PHASE = _identity_phase
_PRODUCTION_VALIDATE_IDENTITY_DOCUMENT = _validate_identity_document
_PRODUCTION_IDENTITY_ARCHIVE_JOIN = _identity_archive_join
_PRODUCTION_IDENTITY_JOIN = _identity_join
_PRODUCTION_RESULT_DOCUMENT = _result_document
_PRODUCTION_VALIDATE_RESULT_SCHEMA = _validate_result_schema
_PRODUCTION_VALIDATE_RESULT_ENVELOPE = _validate_result_envelope
_PRODUCTION_VALIDATE_RESULT_IDENTITY_JOINS = (
    _validate_result_identity_joins)
_PRODUCTION_VALIDATE_IMMEDIATE_RESULT_CORE = _validate_immediate_result_core
_PRODUCTION_VALIDATE_RESULT_CORE = _validate_result_core
_PRODUCTION_SCIENTIFIC_PROJECTION_CORE = _scientific_projection_core
_PRODUCTION_GUARD_OUTPUT = _guard_output
_PRODUCTION_WRITE_NEW = _write_new
_PRODUCTION_LOAD_EXACT = _load_exact
_PRODUCTION_CLOSE_SESSIONS = _close_sessions


_FROZEN_EXTERNAL_CALLPOINTS = (
    hashlib.sha256,
    CI.canonical_bytes,
    CI.canonical_json,
    CI.loads_exact_json,
    jsonschema.Draft202012Validator,
    CONTRACT.artifact_reference,
    CONTRACT.document_reference,
    MANIFEST.load_manifest,
    MANIFEST.load_cohort,
    PROJECTION.scientific_projection,
)
_FROZEN_CORE_CALLPOINTS = (
    CORE.execute_search_phase,
    CORE.verification_invocation_profile,
    CORE.topology_observation,
    CORE.identity_occurrence_ids,
    CORE.execute_identity_batch_phase,
)
_FROZEN_BASE_CALLPOINTS = (
    BASE._ring_spec,
    BASE._source_blind_environment,
    BASE._session_binding,
    BASE._execute_search_phase,
    BASE._topology_observation,
    BASE._validate_archive_state,
    BASE._survivor_locator,
    BASE._validate_identity_document,
    BASE._identity_archive_join,
    BASE._execute_identity_batch_phase,
    BASE._PRODUCTION_GUARD_OUTPUT_DIRECTORY,
    BASE._write_new,
    BASE._load_exact,
    BASE._close_sessions,
)
_FROZEN_INTERNAL_CALLPOINTS = (
    _sha256,
    _copy_exact,
    _canonical_bytes,
    _schema_validator,
    _artifact_file_reference,
    _require_repository,
    _require_julia_project,
    _ring_spec,
    _load_cohort_core,
    _source_blind_environment,
    _session_binding,
    _execute_search_phase,
    _search_phase,
    _verification_invocation_profile,
    _topology_observation,
    _implementation_binding,
    _validity_id,
    _result_id,
    _validity_document,
    _reference_matches,
    _validate_archive_state,
    _survivor_locator,
    _validate_validity_freeze_core,
    _validity_reference,
    _execute_identity_batch_phase,
    _identity_phase,
    _validate_identity_document,
    _identity_archive_join,
    _identity_join,
    _result_document,
    _validate_result_schema,
    _validate_result_envelope,
    _validate_result_identity_joins,
    _validate_immediate_result_core,
    _validate_result_core,
    _scientific_projection_core,
    _guard_output,
    _write_new,
    _load_exact,
    _close_sessions,
)


def _require_production_callpoints_core(
        _closure_expected=_PRODUCTION_BASE_CALLPOINT_CLOSURE,
        _external_expected=_FROZEN_EXTERNAL_CALLPOINTS,
        _core_expected=_FROZEN_CORE_CALLPOINTS,
        _base_expected=_FROZEN_BASE_CALLPOINTS,
        _internal_expected=_FROZEN_INTERNAL_CALLPOINTS):
    external_definitions = (
        hashlib.sha256,
        CI.canonical_bytes,
        CI.canonical_json,
        CI.loads_exact_json,
        jsonschema.Draft202012Validator,
        CONTRACT.artifact_reference,
        CONTRACT.document_reference,
        MANIFEST.load_manifest,
        MANIFEST.load_cohort,
        PROJECTION.scientific_projection,
    )
    external_aliases = (
        _PRODUCTION_HASHLIB_SHA256,
        _PRODUCTION_CI_CANONICAL_BYTES,
        _PRODUCTION_CI_CANONICAL_JSON,
        _PRODUCTION_CI_LOADS_EXACT_JSON,
        _PRODUCTION_JSONSCHEMA_VALIDATOR,
        _PRODUCTION_ARTIFACT_REFERENCE,
        _PRODUCTION_DOCUMENT_REFERENCE,
        _PRODUCTION_MANIFEST_LOAD,
        _PRODUCTION_MANIFEST_COHORT,
        _PRODUCTION_SCIENTIFIC_PROJECTION,
    )
    core_definitions = (
        CORE.execute_search_phase,
        CORE.verification_invocation_profile,
        CORE.topology_observation,
        CORE.identity_occurrence_ids,
        CORE.execute_identity_batch_phase,
    )
    core_aliases = (
        _PRODUCTION_CORE_EXECUTE_SEARCH_PHASE,
        _PRODUCTION_CORE_VERIFICATION_INVOCATION_PROFILE,
        _PRODUCTION_CORE_TOPOLOGY_OBSERVATION,
        _PRODUCTION_CORE_IDENTITY_OCCURRENCE_IDS,
        _PRODUCTION_CORE_EXECUTE_IDENTITY_BATCH_PHASE,
    )
    base_definitions = (
        BASE._ring_spec,
        BASE._source_blind_environment,
        BASE._session_binding,
        BASE._execute_search_phase,
        BASE._topology_observation,
        BASE._validate_archive_state,
        BASE._survivor_locator,
        BASE._validate_identity_document,
        BASE._identity_archive_join,
        BASE._execute_identity_batch_phase,
        BASE._PRODUCTION_GUARD_OUTPUT_DIRECTORY,
        BASE._write_new,
        BASE._load_exact,
        BASE._close_sessions,
    )
    base_aliases = (
        _PRODUCTION_BASE_RING_SPEC,
        _PRODUCTION_BASE_SOURCE_BLIND_ENVIRONMENT,
        _PRODUCTION_BASE_SESSION_BINDING,
        _PRODUCTION_BASE_EXECUTE_SEARCH_PHASE,
        _PRODUCTION_BASE_TOPOLOGY_OBSERVATION,
        _PRODUCTION_BASE_VALIDATE_ARCHIVE_STATE,
        _PRODUCTION_BASE_SURVIVOR_LOCATOR,
        _PRODUCTION_BASE_VALIDATE_IDENTITY_DOCUMENT,
        _PRODUCTION_BASE_IDENTITY_ARCHIVE_JOIN,
        _PRODUCTION_BASE_EXECUTE_IDENTITY_BATCH_PHASE,
        _PRODUCTION_BASE_GUARD_OUTPUT_DIRECTORY,
        _PRODUCTION_BASE_WRITE_NEW,
        _PRODUCTION_BASE_LOAD_EXACT,
        _PRODUCTION_BASE_CLOSE_SESSIONS,
    )
    internal_definitions = (
        _sha256, _copy_exact, _canonical_bytes, _schema_validator,
        _artifact_file_reference,
        _require_repository, _require_julia_project,
        _ring_spec, _load_cohort_core,
        _source_blind_environment, _session_binding,
        _execute_search_phase, _search_phase,
        _verification_invocation_profile, _topology_observation,
        _implementation_binding, _validity_id, _result_id,
        _validity_document, _reference_matches, _validate_archive_state,
        _survivor_locator, _validate_validity_freeze_core,
        _validity_reference, _execute_identity_batch_phase,
        _identity_phase, _validate_identity_document,
        _identity_archive_join, _identity_join, _result_document,
        _validate_result_schema, _validate_result_envelope,
        _validate_result_identity_joins, _validate_immediate_result_core,
        _validate_result_core, _scientific_projection_core,
        _guard_output, _write_new, _load_exact,
        _close_sessions,
    )
    internal_aliases = (
        _PRODUCTION_SHA256, _PRODUCTION_COPY_EXACT,
        _PRODUCTION_CANONICAL_BYTES, _PRODUCTION_SCHEMA_VALIDATOR,
        _PRODUCTION_ARTIFACT_FILE_REFERENCE,
        _PRODUCTION_REQUIRE_REPOSITORY,
        _PRODUCTION_REQUIRE_JULIA_PROJECT,
        _PRODUCTION_RING_SPEC, _PRODUCTION_LOAD_COHORT_CORE,
        _PRODUCTION_SOURCE_BLIND_ENVIRONMENT,
        _PRODUCTION_SESSION_BINDING, _PRODUCTION_EXECUTE_SEARCH_PHASE,
        _PRODUCTION_SEARCH_PHASE,
        _PRODUCTION_VERIFICATION_INVOCATION_PROFILE,
        _PRODUCTION_TOPOLOGY_OBSERVATION,
        _PRODUCTION_IMPLEMENTATION_BINDING,
        _PRODUCTION_VALIDITY_ID, _PRODUCTION_RESULT_ID,
        _PRODUCTION_VALIDITY_DOCUMENT,
        _PRODUCTION_REFERENCE_MATCHES,
        _PRODUCTION_VALIDATE_ARCHIVE_STATE,
        _PRODUCTION_SURVIVOR_LOCATOR,
        _PRODUCTION_VALIDATE_VALIDITY_FREEZE_CORE,
        _PRODUCTION_VALIDITY_REFERENCE,
        _PRODUCTION_EXECUTE_IDENTITY_BATCH_PHASE,
        _PRODUCTION_IDENTITY_PHASE,
        _PRODUCTION_VALIDATE_IDENTITY_DOCUMENT,
        _PRODUCTION_IDENTITY_ARCHIVE_JOIN, _PRODUCTION_IDENTITY_JOIN,
        _PRODUCTION_RESULT_DOCUMENT,
        _PRODUCTION_VALIDATE_RESULT_SCHEMA,
        _PRODUCTION_VALIDATE_RESULT_ENVELOPE,
        _PRODUCTION_VALIDATE_RESULT_IDENTITY_JOINS,
        _PRODUCTION_VALIDATE_IMMEDIATE_RESULT_CORE,
        _PRODUCTION_VALIDATE_RESULT_CORE,
        _PRODUCTION_SCIENTIFIC_PROJECTION_CORE,
        _PRODUCTION_GUARD_OUTPUT, _PRODUCTION_WRITE_NEW,
        _PRODUCTION_LOAD_EXACT, _PRODUCTION_CLOSE_SESSIONS,
    )
    if (
            BASE._require_production_callpoints is not _closure_expected or
            _PRODUCTION_BASE_CALLPOINT_CLOSURE is not _closure_expected or
            len(external_definitions) != len(_external_expected) or
            len(external_aliases) != len(_external_expected) or
            len(core_definitions) != len(_core_expected) or
            len(core_aliases) != len(_core_expected) or
            len(base_definitions) != len(_base_expected) or
            len(base_aliases) != len(_base_expected) or
            len(internal_definitions) != len(_internal_expected) or
            len(internal_aliases) != len(_internal_expected) or
            any(current is not expected for current, expected in zip(
                external_definitions, _external_expected)) or
            any(current is not expected for current, expected in zip(
                external_aliases, _external_expected)) or
            any(current is not expected for current, expected in zip(
                core_definitions, _core_expected)) or
            any(current is not expected for current, expected in zip(
                core_aliases, _core_expected)) or
            any(current is not expected for current, expected in zip(
                base_definitions, _base_expected)) or
            any(current is not expected for current, expected in zip(
                base_aliases, _base_expected)) or
            any(current is not expected for current, expected in zip(
                internal_definitions, _internal_expected)) or
            any(current is not expected for current, expected in zip(
                internal_aliases, _internal_expected))):
        raise BoundedRank5RunnerRejected(
            "public rank-5 runner production callpoint binding changed")
    _closure_expected()


def _seal_production_guard(core):
    def guard() -> None:
        if (
                _require_production_callpoints is not guard or
                _PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS is not guard or
                _require_production_callpoints_core is not core):
            raise BoundedRank5RunnerRejected(
                "public rank-5 runner guard binding changed")
        core()
    return guard


_require_production_callpoints = _seal_production_guard(
    _require_production_callpoints_core)
_PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS = (
    _require_production_callpoints)


def _seal_public_load_cohort(core, guard):
    def public(repo: str = REPO) -> dict[str, Any]:
        if (
                load_cohort is not public or
                _PRODUCTION_LOAD_COHORT is not public or
                _load_cohort_core is not core or
                _require_production_callpoints is not guard or
                _PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS is not guard):
            raise BoundedRank5RunnerRejected(
                "public rank-5 cohort loader binding changed")
        guard()
        return core(repo)
    return public


load_cohort = _seal_public_load_cohort(
    _PRODUCTION_LOAD_COHORT_CORE,
    _PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS)
load_cohort.__name__ = "load_cohort"
_PRODUCTION_LOAD_COHORT = load_cohort


def _seal_public_validity_validator(core, guard):
    def public(
            document, *, result_root, repo=REPO,
            full_archive_reopen=True):
        if (
                validate_validity_freeze is not public or
                _PRODUCTION_VALIDATE_VALIDITY_FREEZE is not public or
                _validate_validity_freeze_core is not core or
                _require_production_callpoints is not guard or
                _PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS is not guard):
            raise BoundedRank5RunnerRejected(
                "public rank-5 validity validator binding changed")
        guard()
        return core(
            document, result_root=result_root, repo=repo,
            full_archive_reopen=full_archive_reopen)
    return public


validate_validity_freeze = _seal_public_validity_validator(
    _PRODUCTION_VALIDATE_VALIDITY_FREEZE_CORE,
    _PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS)
validate_validity_freeze.__name__ = "validate_validity_freeze"
_PRODUCTION_VALIDATE_VALIDITY_FREEZE = validate_validity_freeze


def _seal_public_immediate_validator(core, guard):
    def public(
            document, frozen_validity, *, result_root, repo=REPO,
            _token=None):
        if (
                validate_immediate_result is not public or
                _PRODUCTION_VALIDATE_IMMEDIATE_RESULT is not public or
                _validate_immediate_result_core is not core or
                _require_production_callpoints is not guard or
                _PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS is not guard):
            raise BoundedRank5RunnerRejected(
                "public rank-5 immediate validator binding changed")
        guard()
        return core(
            document, frozen_validity, result_root=result_root, repo=repo,
            _token=_token)
    return public


validate_immediate_result = _seal_public_immediate_validator(
    _PRODUCTION_VALIDATE_IMMEDIATE_RESULT_CORE,
    _PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS)
validate_immediate_result.__name__ = "validate_immediate_result"
_PRODUCTION_VALIDATE_IMMEDIATE_RESULT = validate_immediate_result


def _seal_public_result_validator(core, guard):
    def public(document, *, result_root, repo=REPO):
        if (
                validate_result is not public or
                _PRODUCTION_VALIDATE_RESULT is not public or
                _validate_result_core is not core or
                _require_production_callpoints is not guard or
                _PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS is not guard):
            raise BoundedRank5RunnerRejected(
                "public rank-5 result validator binding changed")
        guard()
        return core(document, result_root=result_root, repo=repo)
    return public


validate_result = _seal_public_result_validator(
    _PRODUCTION_VALIDATE_RESULT_CORE,
    _PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS)
validate_result.__name__ = "validate_result"
_PRODUCTION_VALIDATE_RESULT = validate_result


def _seal_public_scientific_projection(core, guard):
    def public(document, validity):
        if (
                scientific_projection is not public or
                _PRODUCTION_PUBLIC_SCIENTIFIC_PROJECTION is not public or
                _scientific_projection_core is not core or
                _require_production_callpoints is not guard or
                _PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS is not guard):
            raise BoundedRank5RunnerRejected(
                "public rank-5 scientific projection binding changed")
        guard()
        return core(document, validity)
    return public


scientific_projection = _seal_public_scientific_projection(
    _PRODUCTION_SCIENTIFIC_PROJECTION_CORE,
    _PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS)
scientific_projection.__name__ = "scientific_projection"
_PRODUCTION_PUBLIC_SCIENTIFIC_PROJECTION = scientific_projection


def _run_core(*, output_dir, repo=REPO, environment=None):
    """Run the complete sixteen-record rank-five bounded cohort."""
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    clean_environment = _PRODUCTION_SOURCE_BLIND_ENVIRONMENT(environment)
    _PRODUCTION_REQUIRE_JULIA_PROJECT(clean_environment, root)
    output_dir = _PRODUCTION_GUARD_OUTPUT(output_dir, root)
    cohort = _PRODUCTION_LOAD_COHORT(root)
    base_directory = os.path.join(output_dir, ATTEMPT_DIRECTORY)
    proposer = None
    verifier = None
    try:
        cohort_digest = _PRODUCTION_SHA256(
            _PRODUCTION_CANONICAL_BYTES(cohort))[:24]
        proposer = BASE._PRODUCTION_PROPOSER_SESSION(
            session_nonce="bounded-rank5-runner-" + cohort_digest,
            environment=clean_environment)
        session_binding = _PRODUCTION_SESSION_BINDING(proposer)
        verifier = BASE._PRODUCTION_VERIFIER_SESSION(
            environment=clean_environment)
        ring_runs, live_survivors = _PRODUCTION_SEARCH_PHASE(
            cohort, base_directory=base_directory,
            environment=clean_environment, proposer=proposer,
            verifier=verifier)
        topology = _PRODUCTION_TOPOLOGY_OBSERVATION(
            proposer.telemetry, verifier.telemetry, ring_runs)
    except (BASE.PROPOSER_CAMPAIGN.CausalProposalCampaignUnavailable,
            BASE.LOCAL_CAMPAIGN.LocalVerificationCampaignUnavailable,
            OSError) as exc:
        raise BoundedRank5RunnerUnavailable(
            "rank-5 persistent campaign is unavailable") from exc
    except (BASE.ATTEMPT.CausalCategoryAttemptRejected,
            BASE.BRAIDED.CausalDiscoveryBraidedPositiveRejected,
            BASE.PROPOSER_CAMPAIGN.CausalProposalCampaignRejected,
            BASE.LOCAL_CAMPAIGN.LocalVerificationCampaignRejected) as exc:
        raise BoundedRank5RunnerRejected(
            "rank-5 exact proposal/archive pipeline rejected") from exc
    finally:
        active_error = sys.exc_info()[0] is not None
        close_error = _PRODUCTION_CLOSE_SESSIONS(verifier, proposer)
        if close_error is not None and not active_error:
            raise BoundedRank5RunnerUnavailable(
                "rank-5 persistent campaign did not close cleanly") \
                from close_error

    validity = _PRODUCTION_VALIDITY_DOCUMENT(
        cohort, session_binding, ring_runs, live_survivors, topology, root)
    validity_path = os.path.join(output_dir, VALIDITY_FILE)
    _PRODUCTION_WRITE_NEW(validity_path, validity)
    frozen_validity, frozen_raw = _PRODUCTION_LOAD_EXACT(
        validity_path, "bounded rank-5 validity freeze")
    if (
            frozen_raw != _PRODUCTION_CANONICAL_BYTES(validity) or
            frozen_validity != validity):
        raise BoundedRank5RunnerRejected(
            "rank-5 validity changed at persistence")
    _PRODUCTION_VALIDATE_VALIDITY_FREEZE(
        frozen_validity, result_root=output_dir, repo=root,
        full_archive_reopen=True)

    identities = _PRODUCTION_IDENTITY_PHASE(
        frozen_validity, live_survivors, environment=clean_environment)
    result = _PRODUCTION_RESULT_DOCUMENT(frozen_validity, identities, root)
    result_path = os.path.join(output_dir, RESULT_FILE)
    _PRODUCTION_WRITE_NEW(result_path, result)
    reopened_result, result_raw = _PRODUCTION_LOAD_EXACT(
        result_path, "bounded rank-5 result")
    if (
            result_raw != _PRODUCTION_CANONICAL_BYTES(result) or
            reopened_result != result):
        raise BoundedRank5RunnerRejected(
            "rank-5 result changed at persistence")
    _PRODUCTION_VALIDATE_IMMEDIATE_RESULT(
        reopened_result, frozen_validity, result_root=output_dir, repo=root,
        _token=_IMMEDIATE_VALIDATION_TOKEN)
    return reopened_result


_PRODUCTION_RUN_CORE = _run_core


def _seal_public_run(
        core, guard, cohort_loader, validity_validator,
        immediate_validator):
    def public(*, output_dir, repo=REPO, environment=None):
        """Run the complete sixteen-record rank-five bounded cohort."""
        if (
                run is not public or
                _PRODUCTION_RUN is not public or
                _run_core is not core or
                _PRODUCTION_RUN_CORE is not core or
                load_cohort is not cohort_loader or
                _PRODUCTION_LOAD_COHORT is not cohort_loader or
                validate_validity_freeze is not validity_validator or
                _PRODUCTION_VALIDATE_VALIDITY_FREEZE is not
                    validity_validator or
                validate_immediate_result is not immediate_validator or
                _PRODUCTION_VALIDATE_IMMEDIATE_RESULT is not
                    immediate_validator or
                _require_production_callpoints is not guard or
                _PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS is not guard):
            raise BoundedRank5RunnerRejected(
                "public rank-5 run binding changed")
        guard()
        return core(
            output_dir=output_dir, repo=repo, environment=environment)
    return public


run = _seal_public_run(
    _PRODUCTION_RUN_CORE,
    _PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS,
    _PRODUCTION_LOAD_COHORT,
    _PRODUCTION_VALIDATE_VALIDITY_FREEZE,
    _PRODUCTION_VALIDATE_IMMEDIATE_RESULT,
)
run.__name__ = "run"
_PRODUCTION_RUN = run


def _main_core(
        argv, run_call, load_exact_call, validate_call,
        require_repository_call):
    parser = argparse.ArgumentParser(
        description="run or validate the bounded rank-5 discovery cohort")
    commands = parser.add_subparsers(dest="command", required=True)
    run_parser = commands.add_parser("run")
    run_parser.add_argument("--output-dir", required=True)
    run_parser.add_argument("--repo", default=REPO)
    validate_parser = commands.add_parser("validate")
    validate_parser.add_argument("result")
    validate_parser.add_argument("--repo", default=REPO)
    arguments = parser.parse_args(argv)
    root = require_repository_call(arguments.repo)
    if arguments.command == "run":
        document = run_call(
            output_dir=arguments.output_dir, repo=root)
    else:
        result_path = os.path.realpath(arguments.result)
        document, _raw = load_exact_call(
            result_path, "bounded rank-5 result")
        validate_call(
            document, result_root=os.path.dirname(result_path),
            repo=root)
    print("bounded rank-5 runner: %s (%s)" % (
        document["result_id"], document["body"]["outcome"]))
    return 0


_PRODUCTION_MAIN_CORE = _main_core


def _seal_public_main(
        core, guard, run_call, load_exact_call, validate_call,
        require_repository_call):
    def public(argv=None):
        if (
                main is not public or
                _PRODUCTION_MAIN is not public or
                _main_core is not core or
                _PRODUCTION_MAIN_CORE is not core or
                run is not run_call or
                _PRODUCTION_RUN is not run_call or
                _PRODUCTION_LOAD_EXACT is not load_exact_call or
                validate_result is not validate_call or
                _PRODUCTION_VALIDATE_RESULT is not validate_call or
                _PRODUCTION_REQUIRE_REPOSITORY is not
                    require_repository_call or
                _require_production_callpoints is not guard or
                _PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS is not guard):
            raise BoundedRank5RunnerRejected(
                "public rank-5 main binding changed")
        guard()
        return core(
            argv, run_call, load_exact_call, validate_call,
            require_repository_call)
    return public


main = _seal_public_main(
    _PRODUCTION_MAIN_CORE,
    _PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS,
    _PRODUCTION_RUN,
    _PRODUCTION_LOAD_EXACT,
    _PRODUCTION_VALIDATE_RESULT,
    _PRODUCTION_REQUIRE_REPOSITORY)
main.__name__ = "main"
_PRODUCTION_MAIN = main


if __name__ == "__main__":
    raise SystemExit(_PRODUCTION_MAIN())
