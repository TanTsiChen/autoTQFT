"""Bounded released-L0 source-blind multi-N discovery pilot.

This candidate deliberately has a small *scientific* input cohort: every
released L0 based ring of categorical rank one or two.  That declaration is
not an operational rank/count stop.  One persistent untrusted proposer and
one persistent exact C1/C4/C5 verifier serve the complete cohort.  Every
proved F return opens its dependent R request, every normal-return batch is
verified in full, and every proved R occurrence is retained.

The complete validity/archive document is written, canonically reloaded, and
freshly reopened before any identity work begins.  The post-freeze phase uses
one atomic Julia batch while evaluating SP2 exactly once per retained
occurrence.  Persisted validators never rerun C4, C5, or the Julia SP2 kernel,
but they do replay the Python exact identity validator.  Own-canon and the
three external databases are intentionally not read by this pilot.
"""

import argparse
import hashlib
import os
import sys

import jsonschema

import canonical_identity as CI
import category_l0_canon as L0_CANON
import causal_discovery_braided_identity as IDENTITY_JOIN
import causal_discovery_braided_positive as BRAIDED
import db_schema as DBS
import discovery_campaign as DISCOVERY_CAMPAIGN
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_causal_proposal_campaign as PROPOSER_CAMPAIGN
import solver_verifier_causal_survivor_identity as SURVIVOR
import solver_verifier_contract as CONTRACT
import solver_verifier_local_verification_campaign as LOCAL_CAMPAIGN
import solver_verifier_proposal_adapters_v2_candidate as PROPOSAL_ADAPTER


VALIDITY_SCHEMA = (
    "causal-discovery-bounded-rank2-pilot-validity-freeze@v1-candidate")
RESULT_SCHEMA = (
    "causal-discovery-bounded-rank2-pilot-result@v1-candidate")
VALIDITY_FILE = "causal_discovery_bounded_rank2_pilot_validity_freeze.json"
RESULT_FILE = "causal_discovery_bounded_rank2_pilot_result.json"
ATTEMPT_DIRECTORY = BRAIDED.ATTEMPT_DIRECTORY
COHORT_IDS = ("R1_001", "R2_001", "R2_002")
EXTERNAL_DATABASE_IDS = (
    "ANYONWIKI", "GANNON_HOEHN_YAMAUCHI", "FINITE_KAC_V2")

VALIDITY_AUTHORITY = (
    "released_l0_rank1_rank2_source_blind_exact_f_r_occurrence_validity_"
    "freeze_no_identity_no_reference_no_admission")
RESULT_AUTHORITY = (
    "post_freeze_exact_sp2_identity_occurrences_no_reference_comparison_"
    "no_admission_no_release_no_product")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "causal_discovery_bounded_rank2_pilot_v1_candidate.schema.json")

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

# These are captured once from the imported production modules.  Public
# ``run`` checks both the owning-module attributes and the internal successor
# callpoints before it creates an output directory.  Tests that need fakes use
# the separately named, token-gated nonproduction phase seams below.
_PRODUCTION_PROPOSER_SESSION = (
    PROPOSER_CAMPAIGN.CausalProposalCampaignSession)
_PRODUCTION_VERIFIER_SESSION = (
    LOCAL_CAMPAIGN.LocalVerificationCampaignSession)
_PRODUCTION_SUPERVISE_FUSION = ATTEMPT.supervise_scalar_fusion
_PRODUCTION_SUPERVISE_BRAIDING = ATTEMPT.supervise_scalar_braiding
_PRODUCTION_ATTEMPT_SUMMARY = BRAIDED._attempt_summary
_PRODUCTION_RESOLVE_IDENTITY_BATCH = (
    SURVIVOR.resolve_braided_survivor_identity_batch)
_PRODUCTION_VALIDATE_IMMEDIATE_IDENTITY_BATCH = (
    SURVIVOR.validate_immediate_batch_result)
_G2_DEVELOPMENT_RESOLVE_SINGLETON_IDENTITY = (
    SURVIVOR.resolve_braided_survivor_identity)
_G2_DEVELOPMENT_VALIDATE_IMMEDIATE_SINGLETON_IDENTITY = (
    SURVIVOR.validate_immediate_result)
_PRODUCTION_VALIDATE_ATTEMPT_SUMMARY = BRAIDED._validate_attempt_summary
_PRODUCTION_VALIDATE_PARENT_JOIN = BRAIDED._validate_parent_join
_PRODUCTION_REOPEN_ATTEMPT_SUMMARY = BRAIDED._reopen_attempt_summary
_PRODUCTION_EXPECTED_ARCHIVE_BINDING = (
    IDENTITY_JOIN._expected_archive_binding)
_PRODUCTION_VALIDATE_IDENTITY_DOCUMENT = SURVIVOR._validate_document
_PRODUCTION_GUARD_OUTPUT_DIRECTORY = BRAIDED._guard_output_directory
_PRODUCTION_LOAD_L0_CANON = L0_CANON.load_canon
_PRODUCTION_SCRUB_ENVIRONMENT = PROPOSAL_ADAPTER._scrubbed_environment
_PRODUCTION_VALIDATE_SCALAR_SPEC = DBS.validate_scalar_spec


class BoundedRank2PilotRejected(ValueError):
    """The cohort, frozen result, archive join, or authority is malformed."""


class BoundedRank2PilotUnavailable(RuntimeError):
    """A configured proposer, verifier, archive, or SP2 runtime is unavailable."""


class BoundedRank2PilotDisagreement(RuntimeError):
    """Completed exact components disagree on a scientific identity."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _canonical_bytes(value):
    return CI.canonical_bytes(value)


def _schema_validator():
    try:
        with open(SCHEMA_PATH, "rb") as handle:
            raw = handle.read()
        document = CI.loads_exact_json(raw.decode("utf-8"))
        jsonschema.Draft202012Validator.check_schema(document)
    except (OSError, TypeError, UnicodeDecodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise BoundedRank2PilotUnavailable(
            "bounded-rank2 pilot schema is unavailable") from exc
    return jsonschema.Draft202012Validator(document)


def _artifact_file_reference(repo, relative, artifact_schema):
    path = os.path.realpath(os.path.join(repo, *relative.split("/")))
    if os.path.commonpath([os.path.realpath(repo), path]) != os.path.realpath(
            repo):
        raise BoundedRank2PilotRejected("pilot source path escapes repository")
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise BoundedRank2PilotUnavailable(
            "bounded-rank2 pilot source is unavailable") from exc
    return CONTRACT.artifact_reference(
        "bounded-rank2-pilot-source-sha256-" + _sha256(raw),
        artifact_schema, raw), raw


def _ring_spec(ring_id, record, categorical_rank):
    rows = [
        [str(left), str(right), str(output), int(multiplicity)]
        for left, right, output, multiplicity in record["N"]
    ]
    labels = sorted({label for row in rows for label in row[:3]}, key=int)
    document = {
        "schema": DBS.SPEC_V3,
        "indexing": "scalar@v1",
        "ring": ring_id,
        "cat": "",
        "labels": labels,
        "unit": "1",
        "N": rows,
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": all(row[3] <= 1 for row in rows),
    }
    try:
        _PRODUCTION_VALIDATE_SCALAR_SPEC(document)
    except jsonschema.ValidationError as exc:
        raise BoundedRank2PilotRejected(
            "released L0 record does not form a scalar N input") from exc
    if len(labels) != categorical_rank or not document["multiplicity_free"]:
        raise BoundedRank2PilotRejected(
            "released L0 pilot record changed its declared scope")
    return document


def load_cohort(repo=REPO):
    """Load the exact released rank<=2 L0 cohort without prior-product data."""
    repo = os.path.realpath(repo)
    try:
        manifest, documents = _PRODUCTION_LOAD_L0_CANON(repo)
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise BoundedRank2PilotRejected(
            "released L0 canonical cohort did not validate") from exc
    rows_by_rank = {
        row["categorical_rank"]: row for row in manifest["rank_files"]}
    if set(documents) != set(rows_by_rank):
        raise BoundedRank2PilotRejected(
            "released L0 manifest and rank documents differ")

    release_reference, _release_raw = _artifact_file_reference(
        repo, L0_CANON.RELEASE_RELATIVE, L0_CANON.RELEASE.RELEASE_SCHEMA)
    manifest_reference, _manifest_raw = _artifact_file_reference(
        repo, L0_CANON.MANIFEST_RELATIVE, L0_CANON.CANON_SCHEMA)
    rings = []
    expected = []
    for categorical_rank in (1, 2):
        canon = documents.get(categorical_rank)
        canon_row = rows_by_rank.get(categorical_rank)
        if canon is None or canon_row is None:
            raise BoundedRank2PilotRejected(
                "released L0 rank-one/two cohort is incomplete")
        relative = L0_CANON.RANK_FILE_TEMPLATE % categorical_rank
        rank_reference, rank_raw = _artifact_file_reference(
            repo, relative, L0_CANON.RANK_SCHEMA)
        if (
                rank_reference["sha256"] != canon_row["sha256"] or
                _canonical_bytes(canon) != rank_raw or
                canon["count"] != len(canon["replay"]["rings"])):
            raise BoundedRank2PilotRejected(
                "released L0 rank binding changed")
        for position, record in enumerate(canon["replay"]["rings"], 1):
            ring_id = "R%d_%03d" % (categorical_rank, position)
            expected.append(ring_id)
            spec = _ring_spec(ring_id, record, categorical_rank)
            spec_raw = _canonical_bytes(spec)
            record_raw = _canonical_bytes(record)
            rings.append({
                "cohort_ordinal": len(rings) + 1,
                "ring_id": ring_id,
                "categorical_rank": categorical_rank,
                "canon_position": position,
                "rank_file": relative,
                "rank_file_reference": _copy_exact(rank_reference),
                "source_record_reference": CONTRACT.artifact_reference(
                    "bounded-rank2-pilot-l0-record-sha256-" +
                    _sha256(record_raw), "l0-accepted-ring@v1", record_raw),
                "input_spec": spec,
                "input_reference": CONTRACT.artifact_reference(
                    "bounded-rank2-pilot-input-sha256-" + _sha256(spec_raw),
                    "complete-exact-n-presentation@v1", spec_raw),
            })
    if tuple(expected) != COHORT_IDS:
        raise BoundedRank2PilotRejected(
            "released L0 rank-one/two cohort identity changed")
    return {
        "profile": "complete-released-l0-canonical-ranks-1-and-2@v1",
        "selection_semantics": (
            "all_released_l0_canonical_records_at_categorical_rank_1_or_2"),
        "release_reference": release_reference,
        "canon_manifest_reference": manifest_reference,
        "ring_count": len(rings),
        "rings": rings,
    }


def _source_blind_environment(environment=None):
    base = os.environ if environment is None else environment
    clean = _PRODUCTION_SCRUB_ENVIRONMENT(base)
    forbidden = set(DISCOVERY_CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | {
        "KB_DIR"}
    present = sorted(key for key in forbidden if key in clean)
    if present:
        raise BoundedRank2PilotRejected(
            "source-blind pilot retained forbidden source inputs")
    return clean


def _session_binding(proposer):
    try:
        return CONTRACT.artifact_reference(
            proposer.session_id, PROPOSER_CAMPAIGN.SNAPSHOT_SCHEMA,
            proposer.snapshot_manifest_raw)
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise BoundedRank2PilotRejected(
            "persistent proposer lacks an exact session binding") from exc


def _survivor_locator(
        ring, parent_ordinal, braiding_ordinal, child_ordinal,
        parent_row, child_row, survivor_ordinal):
    return {
        "survivor_ordinal": survivor_ordinal,
        "cohort_ordinal": ring["cohort_ordinal"],
        "ring_id": ring["ring_id"],
        "parent_verification_ordinal": parent_ordinal,
        "braiding_attempt_ordinal": braiding_ordinal,
        "child_verification_ordinal": child_ordinal,
        "parent_receipt_id": parent_row["receipt"]["receipt_id"],
        "child_receipt_id": child_row["receipt"]["receipt_id"],
    }


def _execute_search_phase(
        cohort, *, base_directory, environment, proposer, verifier,
        supervise_fusion, supervise_braiding, summarize,
        attempt_namespace="rank2-pilot"):
    if type(attempt_namespace) is not str or not attempt_namespace:
        raise BoundedRank2PilotRejected(
            "bounded search attempt namespace is absent")
    ring_runs = []
    live_survivors = []
    for ring in cohort["rings"]:
        input_raw = _canonical_bytes(ring["input_spec"])
        ordinal = proposer.next_request_ordinal
        nonce_root = _sha256(input_raw)[:20]
        try:
            fusion = supervise_fusion(
                ring["input_reference"], input_raw,
                base_directory=base_directory,
                attempt_nonce=("%s-%s-f-%s" %
                               (attempt_namespace,
                                ring["ring_id"].lower(), nonce_root)),
                invocation_ordinal=ordinal, environment=environment,
                source_mode="source_blind_discovery",
                proposal_session=proposer)
        except ATTEMPT.CausalCategoryAttemptNonterminal as exc:
            raise BoundedRank2PilotUnavailable(
                "fusion producer did not complete a normal-return archive") \
                from exc
        fusion_verifications = tuple(fusion.verify_many(
            environment=environment, verifier_session=verifier))
        _fusion_raws, fusion_summary = summarize(
            fusion, fusion_verifications, "fusion")
        braiding_attempts = []
        for parent_ordinal, parent in enumerate(fusion_verifications, 1):
            if parent.receipt["body"]["outcome"] != "PROVED":
                continue
            parent_row = fusion_summary["verification_rows"][
                parent_ordinal - 1]
            request_ordinal = proposer.next_request_ordinal
            try:
                braided = supervise_braiding(
                    parent, base_directory=base_directory,
                    attempt_nonce=("%s-%s-r-%06d-%s" %
                                   (attempt_namespace,
                                    ring["ring_id"].lower(), parent_ordinal,
                                    nonce_root)),
                    invocation_ordinal=request_ordinal,
                    environment=environment,
                    source_mode="source_blind_discovery",
                    proposal_session=proposer)
            except ATTEMPT.CausalCategoryAttemptNonterminal as exc:
                raise BoundedRank2PilotUnavailable(
                    "dependent R producer did not complete a normal-return "
                    "archive") from exc
            braided_verifications = tuple(braided.verify_many(
                parent_verification=parent, environment=environment,
                verifier_session=verifier))
            _child_raws, child_summary = summarize(
                braided, braided_verifications, "braiding")
            row = {
                "request_ordinal": request_ordinal,
                "parent_verification_ordinal": parent_ordinal,
                "parent_proposal_reference": _copy_exact(
                    parent_row["proposal_reference"]),
                "parent_receipt_id": parent_row["receipt"]["receipt_id"],
                "status": "COMPLETED",
                "attempt": child_summary,
                "nonterminal_attempt": None,
            }
            braiding_attempts.append(row)
            braiding_ordinal = len(braiding_attempts)
            for child_ordinal, (child, child_row) in enumerate(zip(
                    braided_verifications,
                    child_summary["verification_rows"]), 1):
                if child_row["receipt"]["body"]["outcome"] != "PROVED":
                    continue
                locator = _survivor_locator(
                    ring, parent_ordinal, braiding_ordinal, child_ordinal,
                    parent_row, child_row, len(live_survivors) + 1)
                live_survivors.append((locator, parent, child))
        ring_runs.append({
            "cohort_ordinal": ring["cohort_ordinal"],
            "ring_id": ring["ring_id"],
            "fusion_request_ordinal": ordinal,
            "fusion_attempt": fusion_summary,
            "braiding_attempts": braiding_attempts,
        })
    return ring_runs, live_survivors


def _search_phase(
        cohort, *, base_directory, environment, proposer, verifier):
    """Production validity phase with exact concrete campaign capabilities."""
    if (
            type(proposer) is not _PRODUCTION_PROPOSER_SESSION or
            type(verifier) is not _PRODUCTION_VERIFIER_SESSION):
        raise BoundedRank2PilotRejected(
            "production search lacks its concrete persistent sessions")
    return _execute_search_phase(
        cohort, base_directory=base_directory, environment=environment,
        proposer=proposer, verifier=verifier,
        supervise_fusion=_PRODUCTION_SUPERVISE_FUSION,
        supervise_braiding=_PRODUCTION_SUPERVISE_BRAIDING,
        summarize=_PRODUCTION_ATTEMPT_SUMMARY)


def _nonproduction_injected_search_phase(
        cohort, *, base_directory, environment, proposer, verifier,
        supervise_fusion, supervise_braiding, summarize, _token=None):
    """Private synthetic seam; its outputs have no production authority."""
    if _token is not _NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN:
        raise BoundedRank2PilotRejected(
            "nonproduction injected search lacks its private test capability")
    return _execute_search_phase(
        cohort, base_directory=base_directory, environment=environment,
        proposer=proposer, verifier=verifier,
        supervise_fusion=supervise_fusion,
        supervise_braiding=supervise_braiding, summarize=summarize)


def _topology_observation(proposer_telemetry, verifier_telemetry, ring_runs):
    braiding_count = sum(
        len(row["braiding_attempts"]) for row in ring_runs)
    expected_requests = len(ring_runs) + braiding_count
    try:
        observation = {
            "persistent_proposer_session_count": 1,
            "persistent_verifier_session_count": 1,
            "proposer_worker_process_started_count":
                proposer_telemetry["worker_process_started_count"],
            "proposer_worker_restart_count":
                proposer_telemetry["worker_restart_count"],
            "proposer_worker_poison_count":
                proposer_telemetry["worker_poison_count"],
            "global_request_count": proposer_telemetry["request_count"],
            "fusion_request_count":
                proposer_telemetry["fusion_request_count"],
            "braiding_request_count":
                proposer_telemetry["braiding_request_count"],
            "verifier_worker_process_started_count":
                verifier_telemetry["worker_process_started_count"],
            "verifier_worker_restart_count":
                verifier_telemetry["worker_restart_count"],
            "verifier_worker_poison_count":
                verifier_telemetry["worker_poison_count"],
            "primary_verification_batch_count":
                verifier_telemetry["primary_batch_count"],
            "braided_child_verification_batch_count":
                verifier_telemetry["braided_child_batch_count"],
        }
    except (KeyError, TypeError) as exc:
        raise BoundedRank2PilotUnavailable(
            "persistent campaign topology telemetry is incomplete") from exc
    if observation != {
            "persistent_proposer_session_count": 1,
            "persistent_verifier_session_count": 1,
            "proposer_worker_process_started_count": 1,
            "proposer_worker_restart_count": 0,
            "proposer_worker_poison_count": 0,
            "global_request_count": expected_requests,
            "fusion_request_count": len(ring_runs),
            "braiding_request_count": braiding_count,
            "verifier_worker_process_started_count": 1,
            "verifier_worker_restart_count": 0,
            "verifier_worker_poison_count": 0,
            "primary_verification_batch_count": len(ring_runs),
            "braided_child_verification_batch_count": braiding_count,
    }:
        raise BoundedRank2PilotUnavailable(
            "bounded-rank2 persistent topology was not operationally observed")
    return observation


def _implementation_binding(repo=REPO):
    files = (
        "prototype/causal_discovery_bounded_rank2_pilot.py",
        "prototype/schemas/"
        "causal_discovery_bounded_rank2_pilot_v1_candidate.schema.json",
    )
    rows = []
    for relative in files:
        reference, raw = _artifact_file_reference(
            repo, relative, "pilot-implementation-source@v1")
        rows.append({
            "relative_path": relative,
            "byte_count": len(raw),
            "sha256": reference["sha256"],
        })
    return {
        "profile": "causal-discovery-bounded-rank2-pilot@candidate-v1",
        "files": rows,
        "complete_transitive_component_closure_claimed": False,
    }


def _validity_id(body):
    return "causal-discovery-bounded-rank2-validity-sha256-" + _sha256(
        b"autoTQFT\0bounded-rank2-validity@v1\0" + _canonical_bytes(body))


def _result_id(body):
    return "causal-discovery-bounded-rank2-result-sha256-" + _sha256(
        b"autoTQFT\0bounded-rank2-result@v1\0" + _canonical_bytes(body))


def _validity_document(
        cohort, session_binding, ring_runs, live_survivors, topology,
        repo=REPO):
    body = {
        "authority": VALIDITY_AUTHORITY,
        "implementation": _implementation_binding(repo),
        "source_mode": "source_blind_discovery",
        "cohort": _copy_exact(cohort),
        "operational_scope": {
            "operational_rank_cap_applied": False,
            "operational_count_cap_applied": False,
            "diagnostic_wall_time_stop_seconds": None,
            "diagnostic_process_tree_memory_stop_bytes": None,
            "worker_count": 1,
            "time_for_space_substitution": False,
        },
        "proposer_session_binding": _copy_exact(session_binding),
        "ring_runs": _copy_exact(ring_runs),
        "survivor_locators": [
            _copy_exact(row[0]) for row in live_survivors],
        "all_proved_f_parents_opened": True,
        "all_normal_return_batches_locally_verified_in_full": True,
        "all_proved_r_occurrences_retained": True,
        "identity_phase_started": False,
        "execution_topology_observation": _copy_exact(topology),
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
        "validity_freeze_id": _validity_id(body),
        "body": body,
    }


def _reference_matches(reference, raw, label):
    try:
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise BoundedRank2PilotRejected(label + " reference is invalid") from exc
    if expected != reference:
        raise BoundedRank2PilotRejected(label + " bytes changed")


def _validate_archive_state(
        summary, role, base_directory, expected_ordinal, session_binding,
        expected_inputs=None):
    state, _raws = _PRODUCTION_REOPEN_ATTEMPT_SUMMARY(
        summary, base_directory, role)
    body = state["intent"]["body"]
    if (
            body["invocation_ordinal"] != expected_ordinal or
            body["source_mode"] != "source_blind_discovery" or
            body["producer_session_binding"] != session_binding or
            body["operational_controls"] !=
                CONTRACT.default_operational_controls() or
            (expected_inputs is not None and
             body["input_artifacts"] != expected_inputs)):
        raise BoundedRank2PilotRejected(
            "freshly reopened attempt changed its source, session, request, "
            "or operational controls")
    return state


def validate_validity_freeze(
        document, *, result_root, repo=REPO, full_archive_reopen=True):
    """Validate frozen bytes; full mode reopens archives without C4/C5/SP2."""
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise BoundedRank2PilotRejected(
            "bounded-rank2 validity-freeze schema rejected the document") \
            from exc
    if document.get("schema") != VALIDITY_SCHEMA:
        raise BoundedRank2PilotRejected("document is not a validity freeze")
    body = document["body"]
    if (
            document["validity_freeze_id"] != _validity_id(body) or
            body["authority"] != VALIDITY_AUTHORITY or
            body["implementation"] != _implementation_binding(repo) or
            body["source_mode"] != "source_blind_discovery" or
            body["identity_phase_started"] is not False or
            body["full_worker_telemetry_persisted"] is not False or
            body["execution_topology_observation_persisted"] is not True or
            body["telemetry_verdict_authority"] is not False or
            body["persistent_artifact_emitted"] is not True or
            body["standalone_durable_validity_authority"] is not False or
            any(body[field] is not False for field in _FALSE_AUTHORITIES)):
        raise BoundedRank2PilotRejected(
            "bounded-rank2 validity freeze crossed an authority boundary")
    cohort = load_cohort(repo)
    if body["cohort"] != cohort:
        raise BoundedRank2PilotRejected(
            "bounded-rank2 validity freeze changed its released cohort")
    expected_scope = {
        "operational_rank_cap_applied": False,
        "operational_count_cap_applied": False,
        "diagnostic_wall_time_stop_seconds": None,
        "diagnostic_process_tree_memory_stop_bytes": None,
        "worker_count": 1,
        "time_for_space_substitution": False,
    }
    if body["operational_scope"] != expected_scope:
        raise BoundedRank2PilotRejected(
            "bounded-rank2 validity freeze acquired an operational cap")
    ring_runs = body["ring_runs"]
    if [row["ring_id"] for row in ring_runs] != list(COHORT_IDS):
        raise BoundedRank2PilotRejected(
            "bounded-rank2 validity freeze omitted or reordered a ring")
    ordinals = []
    proved_parent_count = 0
    attempt_ids = []
    terminal_locators = []
    expected_survivor_locators = []
    base_directory = os.path.join(
        os.path.realpath(result_root), ATTEMPT_DIRECTORY)
    session_binding = body["proposer_session_binding"]
    for ring, run in zip(cohort["rings"], ring_runs):
        if (
                run["cohort_ordinal"] != ring["cohort_ordinal"] or
                run["ring_id"] != ring["ring_id"]):
            raise BoundedRank2PilotRejected(
                "bounded-rank2 run changed its cohort join")
        fusion_rows = _PRODUCTION_VALIDATE_ATTEMPT_SUMMARY(
            run["fusion_attempt"], "fusion")
        attempt_ids.append(run["fusion_attempt"]["attempt_id"])
        terminal_locators.append((
            run["fusion_attempt"]["attempt_id"],
            run["fusion_attempt"]["terminal_manifest_id"]))
        proved = [
            ordinal for ordinal, row in enumerate(fusion_rows, 1)
            if row["receipt"]["body"]["outcome"] == "PROVED"]
        if [row["parent_verification_ordinal"]
                for row in run["braiding_attempts"]] != proved:
            raise BoundedRank2PilotRejected(
                "bounded-rank2 run did not open every proved F parent")
        proved_parent_count += len(proved)
        ordinals.append(run["fusion_request_ordinal"])
        if full_archive_reopen:
            _validate_archive_state(
                run["fusion_attempt"], "fusion", base_directory,
                run["fusion_request_ordinal"], session_binding,
                [ring["input_reference"]])
        for braiding_ordinal, row in enumerate(
                run["braiding_attempts"], 1):
            if (
                    row["status"] != "COMPLETED" or
                    row["nonterminal_attempt"] is not None):
                raise BoundedRank2PilotRejected(
                    "bounded-rank2 freeze retained a non-normal R return")
            parent = _PRODUCTION_VALIDATE_PARENT_JOIN(
                row, run["fusion_attempt"], fusion_rows)
            attempt_ids.append(row["attempt"]["attempt_id"])
            terminal_locators.append((
                row["attempt"]["attempt_id"],
                row["attempt"]["terminal_manifest_id"]))
            ordinals.append(row["request_ordinal"])
            if full_archive_reopen:
                state = _validate_archive_state(
                    row["attempt"], "braiding", base_directory,
                    row["request_ordinal"], session_binding)
                # The archive's own validator already checks all retained
                # upstream bytes.  Here we additionally bind its two request
                # references to the persisted parent row without replaying C4.
                expected_inputs = [
                    row["parent_proposal_reference"],
                    CONTRACT.document_reference(parent["receipt"]),
                ]
                if state["intent"]["body"]["input_artifacts"] != expected_inputs:
                    raise BoundedRank2PilotRejected(
                        "fresh R archive changed its exact F parent request")
            for child_ordinal, child in enumerate(
                    row["attempt"]["verification_rows"], 1):
                if child["receipt"]["body"]["outcome"] == "PROVED":
                    expected_survivor_locators.append(_survivor_locator(
                        ring, row["parent_verification_ordinal"],
                        braiding_ordinal, child_ordinal, parent, child,
                        len(expected_survivor_locators) + 1))
    if ordinals != list(range(1, len(ordinals) + 1)):
        raise BoundedRank2PilotRejected(
            "bounded-rank2 request ordinals are not one global sequence")
    if (
            len(attempt_ids) != len(set(attempt_ids)) or
            len(terminal_locators) != len(set(terminal_locators))):
        raise BoundedRank2PilotRejected(
            "bounded-rank2 validity freeze repeats an attempt locator")
    if full_archive_reopen:
        expected_entries = {
            "attempt-" + _sha256(attempt_id.encode("ascii"))
            for attempt_id in attempt_ids
        }
        try:
            actual_entries = set(os.listdir(base_directory))
        except OSError as exc:
            raise BoundedRank2PilotRejected(
                "bounded-rank2 attempt directory is unavailable") from exc
        if actual_entries != expected_entries or any(
                not os.path.isdir(os.path.join(base_directory, entry)) or
                os.path.islink(os.path.join(base_directory, entry))
                for entry in actual_entries):
            raise BoundedRank2PilotRejected(
                "bounded-rank2 attempt archive has omitted or extra roots")
    if body["survivor_locators"] != expected_survivor_locators:
        raise BoundedRank2PilotRejected(
            "bounded-rank2 freeze omitted or reordered a proved R occurrence")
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
        "primary_verification_batch_count": len(ring_runs),
        "braided_child_verification_batch_count": proved_parent_count,
    }
    if body["execution_topology_observation"] != expected_topology:
        raise BoundedRank2PilotRejected(
            "bounded-rank2 persisted topology is inconsistent")
    return document


def _validity_reference(document):
    raw = _canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["validity_freeze_id"], VALIDITY_SCHEMA, raw)


def _validate_identity_document(document):
    """Replay the complete Python exact identity validator, but not Julia SP2."""
    try:
        return _PRODUCTION_VALIDATE_IDENTITY_DOCUMENT(document)
    except SURVIVOR.CausalSurvivorIdentityUnavailable as exc:
        raise BoundedRank2PilotUnavailable(
            "stored survivor identity implementation is unavailable") from exc
    except SURVIVOR.CausalSurvivorIdentityDisagreement as exc:
        raise BoundedRank2PilotDisagreement(
            "stored survivor identity components disagree") from exc
    except (
            SURVIVOR.CausalSurvivorIdentityRejected,
            KeyError, TypeError, ValueError) as exc:
        raise BoundedRank2PilotRejected(
            "stored survivor identity evidence is invalid") from exc


def _identity_archive_join(document, locator, cohort, ring_runs):
    run = ring_runs[locator["cohort_ordinal"] - 1]
    fusion_summary = run["fusion_attempt"]
    parent_row = fusion_summary["verification_rows"][
        locator["parent_verification_ordinal"] - 1]
    braiding_row = run["braiding_attempts"][
        locator["braiding_attempt_ordinal"] - 1]
    braided_summary = braiding_row["attempt"]
    child_row = braided_summary["verification_rows"][
        locator["child_verification_ordinal"] - 1]
    identity_body = document["body"]
    if (
            run["ring_id"] != locator["ring_id"] or
            parent_row["receipt"]["receipt_id"] !=
                locator["parent_receipt_id"] or
            child_row["receipt"]["receipt_id"] !=
                locator["child_receipt_id"] or
            identity_body["fusion_archive_binding"] !=
                _PRODUCTION_EXPECTED_ARCHIVE_BINDING(
                    fusion_summary, parent_row) or
            identity_body["braided_archive_binding"] !=
                _PRODUCTION_EXPECTED_ARCHIVE_BINDING(
                    braided_summary, child_row) or
            identity_body["equivalence_ruleset"] !=
                "equivalence@v1-joint-fr-gauge@2"):
        raise BoundedRank2PilotRejected(
            "survivor identity crossed its frozen archive occurrence")


def _identity_join(document, locator, cohort, ring_runs):
    _validate_identity_document(document)
    _identity_archive_join(document, locator, cohort, ring_runs)


_PRODUCTION_IDENTITY_ARCHIVE_JOIN = _identity_archive_join
_PRODUCTION_IDENTITY_JOIN = _identity_join


def _result_document(validity, identities, repo=REPO):
    locators = validity["body"]["survivor_locators"]
    if len(identities) != len(locators):
        raise BoundedRank2PilotRejected(
            "post-freeze identity count differs from survivor count")
    occurrences = []
    for locator, identity in zip(locators, identities):
        occurrences.append({
            "survivor_locator": _copy_exact(locator),
            "survivor_identity_result": _copy_exact(identity),
            "own_canon_status": "PENDING_NOT_EVALUATED",
        })
    body = {
        "authority": RESULT_AUTHORITY,
        "implementation": _implementation_binding(repo),
        "validity_freeze": _validity_reference(validity),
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
        "result_id": _result_id(body),
        "body": body,
    }


def _execute_singleton_identity_phase(
        frozen_validity, live_survivors, *, environment, resolve,
        validate_immediate, validate_join):
    locators = frozen_validity["body"]["survivor_locators"]
    if [row[0] for row in live_survivors] != locators:
        raise BoundedRank2PilotRejected(
            "live survivor capabilities differ from the frozen occurrences")
    identities = []
    for locator, fusion, braided in live_survivors:
        try:
            handle = resolve(fusion, braided, environment=environment)
            identity = validate_immediate(handle)
        except SURVIVOR.CausalSurvivorIdentityUnavailable as exc:
            raise BoundedRank2PilotUnavailable(
                "bounded-rank2 SP2 identity runtime is unavailable") from exc
        except SURVIVOR.CausalSurvivorIdentityDisagreement as exc:
            raise BoundedRank2PilotDisagreement(
                "bounded-rank2 exact SP2 components disagree") from exc
        except SURVIVOR.CausalSurvivorIdentityRejected as exc:
            raise BoundedRank2PilotRejected(
                "bounded-rank2 survivor cannot enter SP2") from exc
        validate_join(
            identity, locator, frozen_validity["body"]["cohort"],
            frozen_validity["body"]["ring_runs"])
        identities.append(identity)
    return identities


def _g2_development_singleton_identity_phase(
        frozen_validity, live_survivors, *, environment):
    """Development-only singleton oracle for the claim-scoped G2 differential."""
    return _execute_singleton_identity_phase(
        frozen_validity, live_survivors, environment=environment,
        resolve=_G2_DEVELOPMENT_RESOLVE_SINGLETON_IDENTITY,
        validate_immediate=(
            _G2_DEVELOPMENT_VALIDATE_IMMEDIATE_SINGLETON_IDENTITY),
        validate_join=_PRODUCTION_IDENTITY_ARCHIVE_JOIN)


_G2_DEVELOPMENT_SINGLETON_IDENTITY_PHASE = (
    _g2_development_singleton_identity_phase)


def _identity_occurrence_ids(
        locators, *, occurrence_id_prefix="bounded-rank2-survivor-"):
    if type(occurrence_id_prefix) is not str or not occurrence_id_prefix:
        raise BoundedRank2PilotRejected(
            "survivor occurrence-ID prefix is absent")
    try:
        ordinals = [row["survivor_ordinal"] for row in locators]
    except (KeyError, TypeError) as exc:
        raise BoundedRank2PilotRejected(
            "frozen survivor locators are malformed") from exc
    if ordinals != list(range(1, len(locators) + 1)):
        raise BoundedRank2PilotRejected(
            "frozen survivor occurrence order or multiplicity changed")
    return [
        "%s%04d" % (occurrence_id_prefix, ordinal) for ordinal in ordinals]


def _execute_identity_batch_phase(
        frozen_validity, live_survivors, *, environment, resolve_batch,
        validate_immediate_batch, validate_join,
        occurrence_id_prefix="bounded-rank2-survivor-"):
    locators = frozen_validity["body"]["survivor_locators"]
    if [row[0] for row in live_survivors] != locators:
        raise BoundedRank2PilotRejected(
            "live survivor capabilities differ from the frozen occurrences")
    occurrence_ids = _identity_occurrence_ids(
        locators, occurrence_id_prefix=occurrence_id_prefix)
    occurrences = [
        {
            "occurrence_id": occurrence_id,
            "fusion_verification": fusion,
            "braided_verification": braided,
        }
        for occurrence_id, (_locator, fusion, braided) in zip(
            occurrence_ids, live_survivors)
    ]
    try:
        handle = resolve_batch(occurrences, environment=environment)
        batch_document = validate_immediate_batch(handle)
    except SURVIVOR.CausalSurvivorIdentityUnavailable as exc:
        raise BoundedRank2PilotUnavailable(
            "bounded-rank2 SP2 identity batch runtime is unavailable") from exc
    except (SURVIVOR.CausalSurvivorIdentityDisagreement,
            CI.IdentityCollisionError) as exc:
        raise BoundedRank2PilotDisagreement(
            "bounded-rank2 exact SP2 batch components disagree") from exc
    except SURVIVOR.CausalSurvivorIdentityRejected as exc:
        raise BoundedRank2PilotRejected(
            "bounded-rank2 survivors cannot enter the SP2 batch") from exc

    try:
        body = batch_document["body"]
        rows = body["occurrence_results"]
        if (
                body["occurrence_ids"] != occurrence_ids or
                [row["occurrence_id"] for row in rows] != occurrence_ids or
                body["occurrence_count"] != len(occurrence_ids) or
                len(rows) != len(occurrence_ids) or
                body["kernel_process_launch_count"] !=
                    (1 if occurrence_ids else 0) or
                body["braided_identity_evaluation_count"] !=
                    len(occurrence_ids) or
                body["c4_execution_count"] != 0 or
                body["c5_execution_count"] != 0 or
                body["all_occurrences_reopened_before_kernel_launch"] is not
                    True or
                body["all_occurrences_evaluated"] is not True or
                body["occurrence_order_preserved"] is not True or
                body["mathematical_identity_deduplication_used"] is not False or
                body["atomic_full_batch_result"] is not True):
            raise BoundedRank2PilotRejected(
                "SP2 batch lost occurrence order, multiplicity, or topology")
        identities = [_copy_exact(row["result"]) for row in rows]
    except BoundedRank2PilotRejected:
        raise
    except (KeyError, TypeError, ValueError) as exc:
        raise BoundedRank2PilotRejected(
            "SP2 batch result is malformed") from exc

    for locator, identity in zip(locators, identities):
        validate_join(
            identity, locator, frozen_validity["body"]["cohort"],
            frozen_validity["body"]["ring_runs"])
    return identities


_PRODUCTION_EXECUTE_IDENTITY_BATCH_PHASE = _execute_identity_batch_phase


def _identity_phase(frozen_validity, live_survivors, *, environment):
    """Production one-batch, one-SP2-evaluation-per-occurrence successor."""
    return _PRODUCTION_EXECUTE_IDENTITY_BATCH_PHASE(
        frozen_validity, live_survivors, environment=environment,
        resolve_batch=_PRODUCTION_RESOLVE_IDENTITY_BATCH,
        validate_immediate_batch=(
            _PRODUCTION_VALIDATE_IMMEDIATE_IDENTITY_BATCH),
        validate_join=_PRODUCTION_IDENTITY_ARCHIVE_JOIN)


def _nonproduction_injected_identity_phase(
        frozen_validity, live_survivors, *, environment, resolve_batch,
        validate_immediate_batch, validate_join, _token=None):
    """Private synthetic SP2 seam; it cannot enter public ``run``."""
    if _token is not _NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN:
        raise BoundedRank2PilotRejected(
            "nonproduction injected identity lacks its private test capability")
    return _execute_identity_batch_phase(
        frozen_validity, live_survivors, environment=environment,
        resolve_batch=resolve_batch,
        validate_immediate_batch=validate_immediate_batch,
        validate_join=validate_join)


def _load_exact(path, label):
    if os.path.islink(path) or not os.path.isfile(path):
        raise BoundedRank2PilotRejected(
            label + " is not a real regular file")
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (OSError, UnicodeDecodeError, TypeError, ValueError) as exc:
        raise BoundedRank2PilotRejected(label + " could not be reopened") from exc
    if _canonical_bytes(document) != raw:
        raise BoundedRank2PilotRejected(label + " is not canonical exact JSON")
    return document, raw


def _validate_result_schema(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise BoundedRank2PilotRejected(
            "bounded-rank2 result schema rejected the document") from exc
    if document.get("schema") != RESULT_SCHEMA:
        raise BoundedRank2PilotRejected("document is not a pilot result")


def _validate_result_envelope(document, validity, validity_raw, repo):
    body = document["body"]
    _reference_matches(
        body["validity_freeze"], validity_raw,
        "bounded-rank2 validity freeze")
    if (
            body["validity_freeze"] != _validity_reference(validity) or
            document["result_id"] != _result_id(body) or
            body["authority"] != RESULT_AUTHORITY or
            body["implementation"] != _implementation_binding(repo) or
            body["identity_kernel_execution_count"] !=
                len(body["identity_occurrences"]) or
            body["all_exact_valid_identity_occurrences_retained"] is not True or
            body["first_positive_short_circuit_used"] is not False or
            body["local_category_algebra_recomputed_post_freeze"] is not False or
            body["persisted_validator_replays_python_identity_validation"]
                is not True or
            body["persisted_validator_reruns_sp2_kernel"] is not False or
            body["persistent_artifact_emitted"] is not True or
            body["standalone_durable_identity_authority"] is not False or
            any(body[field] is not False for field in _FALSE_AUTHORITIES)):
        raise BoundedRank2PilotRejected(
            "bounded-rank2 result crossed an authority boundary")
    locators = validity["body"]["survivor_locators"]
    if [row["survivor_locator"] for row in body["identity_occurrences"]] != locators:
        raise BoundedRank2PilotRejected(
            "bounded-rank2 result omitted or reordered an identity occurrence")
    if body["identity_kernel_execution_count"] != len(locators):
        raise BoundedRank2PilotRejected(
            "bounded-rank2 result did not run one SP2 per occurrence")
    expected_outcome = (
        "EXACT_IDENTITY_OCCURRENCES_ESTABLISHED" if locators else
        "NO_PROVED_R_OCCURRENCE_RETAINED")
    if body["outcome"] != expected_outcome:
        raise BoundedRank2PilotRejected(
            "bounded-rank2 result outcome changed")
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
        raise BoundedRank2PilotRejected(
            "bounded-rank2 result invented reference status")
    return body


def _validate_result_identity_joins(body, validity):
    for row in body["identity_occurrences"]:
        _PRODUCTION_IDENTITY_JOIN(
            row["survivor_identity_result"], row["survivor_locator"],
            validity["body"]["cohort"], validity["body"]["ring_runs"])


def validate_immediate_result(
        document, frozen_validity, *, result_root, repo=REPO, _token=None):
    """Validate just-produced bytes after the already completed full freeze."""
    if _token is not _IMMEDIATE_VALIDATION_TOKEN:
        raise BoundedRank2PilotRejected(
            "immediate validation lacks the live run capability")
    _validate_result_schema(document)
    _PRODUCTION_VALIDATE_VALIDITY_FREEZE(
        frozen_validity, result_root=result_root, repo=repo,
        full_archive_reopen=False)
    validity_raw = _canonical_bytes(frozen_validity)
    body = _validate_result_envelope(
        document, frozen_validity, validity_raw, repo)
    _validate_result_identity_joins(body, frozen_validity)
    return document


def validate_result(document, *, result_root, repo=REPO):
    """Replay Python identity validation without rerunning C4, C5, or SP2."""
    _validate_result_schema(document)
    validity, validity_raw = _load_exact(
        os.path.join(os.path.realpath(result_root), VALIDITY_FILE),
        "bounded-rank2 validity freeze")
    body = _validate_result_envelope(document, validity, validity_raw, repo)
    _PRODUCTION_VALIDATE_VALIDITY_FREEZE(
        validity, result_root=result_root, repo=repo,
        full_archive_reopen=True)
    _validate_result_identity_joins(body, validity)
    return document


def _write_new(path, document):
    try:
        with open(path, "xb") as handle:
            handle.write(_canonical_bytes(document))
    except OSError as exc:
        raise BoundedRank2PilotUnavailable(
            "bounded-rank2 pilot result could not be written") from exc


def _guard_output(output_dir, repo):
    try:
        resolved = _PRODUCTION_GUARD_OUTPUT_DIRECTORY(output_dir, repo)
    except BRAIDED.CausalDiscoveryBraidedPositiveRejected as exc:
        raise BoundedRank2PilotRejected(str(exc)) from exc
    for name in (VALIDITY_FILE, RESULT_FILE):
        if os.path.lexists(os.path.join(resolved, name)):
            raise BoundedRank2PilotRejected(
                "bounded-rank2 pilot output already exists")
    return resolved


def _close_sessions(verifier, proposer):
    first_error = None
    for session in (verifier, proposer):
        if session is None:
            continue
        try:
            session.close()
        except (LOCAL_CAMPAIGN.LocalVerificationCampaignUnavailable,
                PROPOSER_CAMPAIGN.CausalProposalCampaignUnavailable,
                OSError) as exc:
            if first_error is None:
                first_error = exc
    return first_error


_PRODUCTION_SEARCH_PHASE = _search_phase
_PRODUCTION_LOAD_COHORT_CALL = load_cohort
_PRODUCTION_SOURCE_BLIND_ENVIRONMENT = _source_blind_environment
_PRODUCTION_SESSION_BINDING = _session_binding
_PRODUCTION_TOPOLOGY_OBSERVATION = _topology_observation
_PRODUCTION_VALIDITY_DOCUMENT = _validity_document
_PRODUCTION_VALIDATE_VALIDITY_FREEZE = validate_validity_freeze
_PRODUCTION_IDENTITY_PHASE = _identity_phase
_PRODUCTION_RESULT_DOCUMENT = _result_document
_PRODUCTION_VALIDATE_IMMEDIATE_RESULT = validate_immediate_result
_PRODUCTION_GUARD_OUTPUT = _guard_output
_PRODUCTION_WRITE_NEW = _write_new
_PRODUCTION_LOAD_EXACT = _load_exact
_PRODUCTION_CLOSE_SESSIONS = _close_sessions


_PRODUCTION_EXTERNAL_CALLPOINTS = (
    _PRODUCTION_PROPOSER_SESSION,
    _PRODUCTION_VERIFIER_SESSION,
    _PRODUCTION_SUPERVISE_FUSION,
    _PRODUCTION_SUPERVISE_BRAIDING,
    _PRODUCTION_ATTEMPT_SUMMARY,
    _PRODUCTION_RESOLVE_IDENTITY_BATCH,
    _PRODUCTION_VALIDATE_IMMEDIATE_IDENTITY_BATCH,
    _PRODUCTION_VALIDATE_ATTEMPT_SUMMARY,
    _PRODUCTION_VALIDATE_PARENT_JOIN,
    _PRODUCTION_REOPEN_ATTEMPT_SUMMARY,
    _PRODUCTION_EXPECTED_ARCHIVE_BINDING,
    _PRODUCTION_VALIDATE_IDENTITY_DOCUMENT,
    _PRODUCTION_GUARD_OUTPUT_DIRECTORY,
    _PRODUCTION_LOAD_L0_CANON,
    _PRODUCTION_SCRUB_ENVIRONMENT,
    _PRODUCTION_VALIDATE_SCALAR_SPEC,
)
_PRODUCTION_INTERNAL_CALLPOINTS = (
    _PRODUCTION_LOAD_COHORT_CALL,
    _PRODUCTION_SOURCE_BLIND_ENVIRONMENT,
    _PRODUCTION_SESSION_BINDING,
    _PRODUCTION_SEARCH_PHASE,
    _PRODUCTION_TOPOLOGY_OBSERVATION,
    _PRODUCTION_VALIDITY_DOCUMENT,
    _PRODUCTION_VALIDATE_VALIDITY_FREEZE,
    _PRODUCTION_EXECUTE_IDENTITY_BATCH_PHASE,
    _PRODUCTION_IDENTITY_PHASE,
    _PRODUCTION_IDENTITY_ARCHIVE_JOIN,
    _PRODUCTION_IDENTITY_JOIN,
    _PRODUCTION_RESULT_DOCUMENT,
    _PRODUCTION_VALIDATE_IMMEDIATE_RESULT,
    _PRODUCTION_GUARD_OUTPUT,
    _PRODUCTION_WRITE_NEW,
    _PRODUCTION_LOAD_EXACT,
    _PRODUCTION_CLOSE_SESSIONS,
)


def _require_production_callpoints(
        _external_expected=_PRODUCTION_EXTERNAL_CALLPOINTS,
        _internal_expected=_PRODUCTION_INTERNAL_CALLPOINTS,
        _identity_document_expected=_validate_identity_document):
    external_current = (
        PROPOSER_CAMPAIGN.CausalProposalCampaignSession,
        LOCAL_CAMPAIGN.LocalVerificationCampaignSession,
        ATTEMPT.supervise_scalar_fusion,
        ATTEMPT.supervise_scalar_braiding,
        BRAIDED._attempt_summary,
        SURVIVOR.resolve_braided_survivor_identity_batch,
        SURVIVOR.validate_immediate_batch_result,
        BRAIDED._validate_attempt_summary,
        BRAIDED._validate_parent_join,
        BRAIDED._reopen_attempt_summary,
        IDENTITY_JOIN._expected_archive_binding,
        SURVIVOR._validate_document,
        BRAIDED._guard_output_directory,
        L0_CANON.load_canon,
        PROPOSAL_ADAPTER._scrubbed_environment,
        DBS.validate_scalar_spec,
    )
    external_aliases = (
        _PRODUCTION_PROPOSER_SESSION,
        _PRODUCTION_VERIFIER_SESSION,
        _PRODUCTION_SUPERVISE_FUSION,
        _PRODUCTION_SUPERVISE_BRAIDING,
        _PRODUCTION_ATTEMPT_SUMMARY,
        _PRODUCTION_RESOLVE_IDENTITY_BATCH,
        _PRODUCTION_VALIDATE_IMMEDIATE_IDENTITY_BATCH,
        _PRODUCTION_VALIDATE_ATTEMPT_SUMMARY,
        _PRODUCTION_VALIDATE_PARENT_JOIN,
        _PRODUCTION_REOPEN_ATTEMPT_SUMMARY,
        _PRODUCTION_EXPECTED_ARCHIVE_BINDING,
        _PRODUCTION_VALIDATE_IDENTITY_DOCUMENT,
        _PRODUCTION_GUARD_OUTPUT_DIRECTORY,
        _PRODUCTION_LOAD_L0_CANON,
        _PRODUCTION_SCRUB_ENVIRONMENT,
        _PRODUCTION_VALIDATE_SCALAR_SPEC,
    )
    internal_definitions = (
        load_cohort, _source_blind_environment, _session_binding,
        _search_phase, _topology_observation, _validity_document,
        validate_validity_freeze, _execute_identity_batch_phase,
        _identity_phase, _identity_archive_join, _identity_join,
        _result_document, validate_immediate_result, _guard_output,
        _write_new, _load_exact, _close_sessions,
    )
    internal_aliases = (
        _PRODUCTION_LOAD_COHORT_CALL,
        _PRODUCTION_SOURCE_BLIND_ENVIRONMENT,
        _PRODUCTION_SESSION_BINDING, _PRODUCTION_SEARCH_PHASE,
        _PRODUCTION_TOPOLOGY_OBSERVATION,
        _PRODUCTION_VALIDITY_DOCUMENT,
        _PRODUCTION_VALIDATE_VALIDITY_FREEZE,
        _PRODUCTION_EXECUTE_IDENTITY_BATCH_PHASE,
        _PRODUCTION_IDENTITY_PHASE, _PRODUCTION_IDENTITY_ARCHIVE_JOIN,
        _PRODUCTION_IDENTITY_JOIN, _PRODUCTION_RESULT_DOCUMENT,
        _PRODUCTION_VALIDATE_IMMEDIATE_RESULT, _PRODUCTION_GUARD_OUTPUT,
        _PRODUCTION_WRITE_NEW, _PRODUCTION_LOAD_EXACT,
        _PRODUCTION_CLOSE_SESSIONS,
    )
    if (
            len(external_current) != len(_external_expected) or
            len(internal_definitions) != len(_internal_expected) or
            any(current is not expected for current, expected in zip(
                external_current, _external_expected)) or
            any(current is not expected for current, expected in zip(
                external_aliases, _external_expected)) or
            any(current is not expected for current, expected in zip(
                internal_definitions, _internal_expected)) or
            any(current is not expected for current, expected in zip(
                internal_aliases, _internal_expected)) or
            _validate_identity_document is not _identity_document_expected):
        raise BoundedRank2PilotRejected(
            "public pilot run production callpoint binding changed")


def run(*, output_dir, repo=REPO, environment=None):
    """Run the finite rank<=2 pilot; this is intentionally not a full search."""
    _require_production_callpoints()
    output_dir = _PRODUCTION_GUARD_OUTPUT(output_dir, repo)
    cohort = _PRODUCTION_LOAD_COHORT_CALL(repo)
    clean_environment = _PRODUCTION_SOURCE_BLIND_ENVIRONMENT(environment)
    base_directory = os.path.join(output_dir, ATTEMPT_DIRECTORY)
    proposer = None
    verifier = None
    try:
        cohort_digest = _sha256(_canonical_bytes(cohort))[:24]
        proposer = _PRODUCTION_PROPOSER_SESSION(
            session_nonce="bounded-rank2-pilot-" + cohort_digest,
            environment=clean_environment)
        session_binding = _PRODUCTION_SESSION_BINDING(proposer)
        verifier = _PRODUCTION_VERIFIER_SESSION(
            environment=clean_environment)
        ring_runs, live_survivors = _PRODUCTION_SEARCH_PHASE(
            cohort, base_directory=base_directory,
            environment=clean_environment, proposer=proposer,
            verifier=verifier)
        proposer_telemetry = proposer.telemetry
        verifier_telemetry = verifier.telemetry
        topology = _PRODUCTION_TOPOLOGY_OBSERVATION(
            proposer_telemetry, verifier_telemetry, ring_runs)
    except (PROPOSER_CAMPAIGN.CausalProposalCampaignUnavailable,
            LOCAL_CAMPAIGN.LocalVerificationCampaignUnavailable,
            OSError) as exc:
        raise BoundedRank2PilotUnavailable(
            "bounded-rank2 persistent campaign is unavailable") from exc
    except (ATTEMPT.CausalCategoryAttemptRejected,
            BRAIDED.CausalDiscoveryBraidedPositiveRejected,
            PROPOSER_CAMPAIGN.CausalProposalCampaignRejected,
            LOCAL_CAMPAIGN.LocalVerificationCampaignRejected) as exc:
        raise BoundedRank2PilotRejected(
            "bounded-rank2 exact proposal/archive pipeline rejected") from exc
    finally:
        active_error = sys.exc_info()[0] is not None
        close_error = _PRODUCTION_CLOSE_SESSIONS(verifier, proposer)
        if close_error is not None and not active_error:
            raise BoundedRank2PilotUnavailable(
                "bounded-rank2 persistent campaign did not close cleanly") \
                from close_error

    validity = _PRODUCTION_VALIDITY_DOCUMENT(
        cohort, session_binding, ring_runs, live_survivors, topology, repo)
    validity_path = os.path.join(output_dir, VALIDITY_FILE)
    _PRODUCTION_WRITE_NEW(validity_path, validity)
    frozen_validity, frozen_raw = _PRODUCTION_LOAD_EXACT(
        validity_path, "bounded-rank2 validity freeze")
    if frozen_raw != _canonical_bytes(validity) or frozen_validity != validity:
        raise BoundedRank2PilotRejected(
            "bounded-rank2 validity freeze changed at persistence")
    _PRODUCTION_VALIDATE_VALIDITY_FREEZE(
        frozen_validity, result_root=output_dir, repo=repo,
        full_archive_reopen=True)

    identities = _PRODUCTION_IDENTITY_PHASE(
        frozen_validity, live_survivors, environment=clean_environment)
    result = _PRODUCTION_RESULT_DOCUMENT(frozen_validity, identities, repo)
    result_path = os.path.join(output_dir, RESULT_FILE)
    _PRODUCTION_WRITE_NEW(result_path, result)
    reopened_result, result_raw = _PRODUCTION_LOAD_EXACT(
        result_path, "bounded-rank2 pilot result")
    if result_raw != _canonical_bytes(result) or reopened_result != result:
        raise BoundedRank2PilotRejected(
            "bounded-rank2 pilot result changed at persistence")
    _PRODUCTION_VALIDATE_IMMEDIATE_RESULT(
        reopened_result, frozen_validity, result_root=output_dir, repo=repo,
        _token=_IMMEDIATE_VALIDATION_TOKEN)
    return reopened_result


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="run or validate the bounded rank<=2 discovery pilot")
    subparsers = parser.add_subparsers(dest="command", required=True)
    run_parser = subparsers.add_parser("run")
    run_parser.add_argument("--output-dir", required=True)
    run_parser.add_argument("--repo", default=REPO)
    validate_parser = subparsers.add_parser("validate")
    validate_parser.add_argument("result")
    validate_parser.add_argument("--repo", default=REPO)
    arguments = parser.parse_args(argv)
    if arguments.command == "run":
        document = run(
            output_dir=arguments.output_dir, repo=arguments.repo)
    else:
        result_path = os.path.realpath(arguments.result)
        document, _raw = _load_exact(
            result_path, "bounded-rank2 pilot result")
        validate_result(
            document, result_root=os.path.dirname(result_path),
            repo=arguments.repo)
    print("bounded rank<=2 pilot: %s (%s)" % (
        document["result_id"], document["body"]["outcome"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
