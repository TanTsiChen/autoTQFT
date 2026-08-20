"""Source-blind causal F-to-dependent-R discovery candidate.

One complete scalar F normal return is archived and verified before any
dependent R producer is opened.  Every proved F parent is considered in solver
order; each opened R normal return is archived and verified in full.  One
content-bound persistent canonical verifier worker serves all of those
immutable batches.  The first proved braided child may stop later parent
searches because this is an existence claim, never an exhaustion claim.

The result carries no independent replay, identity, equivalence, novelty,
admission, release, writer, product, census, or genesis authority.
"""

import argparse
import hashlib
import json
import os

import jsonschema

import canonical_identity as CI
import discovery_candidate_context as DISCOVERY_CONTEXT
import discovery_campaign as CAMPAIGN
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_causal_proposal_campaign as PROPOSER_CAMPAIGN
import solver_verifier_contract as CONTRACT
import solver_verifier_local_verification_campaign as LOCAL_CAMPAIGN


SCHEMA = "causal-discovery-braided-positive-result@v1-candidate"
AUTHORITY = (
    "causal_archive_qualified_persistent_local_braided_positive_candidate_"
    "no_independent_replay_no_identity_no_admission_no_release_no_writer_no_"
    "product")
RESULT_FILE = "causal_discovery_braided_positive_result.json"
OUTPUT_SPEC_FILE = "verified_braided_positive_spec.json"
ATTEMPT_DIRECTORY = "causal_attempts"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "causal_discovery_braided_positive_result_v1_candidate.schema.json")

_FALSE_AUTHORITIES = (
    "independent_replay_authority", "solution_family_exhaustion_authority",
    "coverage_authority", "equivalence_authority", "identity_authority",
    "category_identity_authority", "novelty_authority",
    "admission_authority", "release_authority", "current_view_authority",
    "writer_authority", "product_authority", "census_authority",
    "genesis_authority",
)
_GUARDED_REPOSITORY_ROOTS = (
    "kb", "rings", "symmetry", "prototype/fixtures", "tasks")
_FUSION_ROUTES = {
    "scalar-pentagon-normal-return-batch@v1",
    "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1",
}
_BRAIDING_ROUTES = {
    "scalar-hexagon-normal-return-batch@v1",
    "scalar-hexagon-enumeration-normal-return-batch@v1",
}
_POST_FREEZE_CONSUMER_TOKEN = object()


class CausalDiscoveryBraidedPositiveRejected(ValueError):
    """The input, result, or exact F-to-R archive join is malformed."""


class CausalDiscoveryBraidedPositiveUnavailable(RuntimeError):
    """A configured proposer, archive, or canonical verifier is unavailable."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _canonical_bytes(value):
    return CI.canonical_bytes(value)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _result_id(body):
    return "causal-discovery-braided-positive-sha256-" + _sha256(
        _canonical_bytes([
            "autotqft-causal-discovery-braided-positive@v1", SCHEMA, body]))


def _schema_validator():
    try:
        document = CI.loads_exact_json(open(
            SCHEMA_PATH, encoding="utf-8").read())
        jsonschema.Draft202012Validator.check_schema(document)
    except (OSError, TypeError, ValueError, jsonschema.SchemaError) as exc:
        raise CausalDiscoveryBraidedPositiveUnavailable(
            "braided discovery result schema is unavailable") from exc
    return jsonschema.Draft202012Validator(document)


def _within(base, path):
    try:
        return os.path.commonpath([base, path]) == base
    except ValueError:
        return False


def _guard_output_directory(output_dir, repo):
    if not isinstance(output_dir, str) or not output_dir:
        raise CausalDiscoveryBraidedPositiveRejected(
            "output directory is absent")
    direct = os.path.abspath(output_dir)
    resolved = os.path.realpath(output_dir)
    repo_direct = os.path.abspath(repo)
    repo_resolved = os.path.realpath(repo)
    for relative in _GUARDED_REPOSITORY_ROOTS:
        for guarded in {
                os.path.abspath(os.path.join(repo_direct, relative)),
                os.path.realpath(os.path.join(repo_resolved, relative))}:
            if _within(guarded, direct) or _within(guarded, resolved):
                raise CausalDiscoveryBraidedPositiveRejected(
                    "braided discovery output cannot enter scientific state")
    if _within(repo_direct, direct):
        expected = os.path.join(
            repo_resolved, os.path.relpath(direct, repo_direct))
        if resolved != expected:
            raise CausalDiscoveryBraidedPositiveRejected(
                "braided discovery output traverses a repository symlink")
    if os.path.lexists(output_dir) and direct != resolved:
        raise CausalDiscoveryBraidedPositiveRejected(
            "braided discovery output directory is a symlink")
    os.makedirs(resolved, exist_ok=True)
    if any(os.path.lexists(os.path.join(resolved, name)) for name in (
            RESULT_FILE, OUTPUT_SPEC_FILE, ATTEMPT_DIRECTORY)):
        raise CausalDiscoveryBraidedPositiveRejected(
            "braided discovery output already exists")
    return resolved


def _write_new(path, raw):
    try:
        with open(path, "xb") as handle:
            handle.write(raw)
    except OSError as exc:
        raise CausalDiscoveryBraidedPositiveUnavailable(
            "braided discovery result could not be written") from exc


def _reference_matches(reference, raw, label):
    if not isinstance(raw, bytes):
        raise CausalDiscoveryBraidedPositiveRejected(
            label + " is not exact bytes")
    if (
            reference.get("byte_count") != len(raw) or
            reference.get("sha256") != _sha256(raw)):
        raise CausalDiscoveryBraidedPositiveRejected(
            label + " reference is stale")


def _base_body(context):
    campaign_body = context["campaign"]["body"]
    bindings = context["bindings"]
    return {
        "authority": AUTHORITY,
        "campaign": _copy_exact(bindings["campaign"]),
        "candidate": _copy_exact(bindings["candidate"]),
        "obligation_plan_sha256": _sha256(
            _canonical_bytes(campaign_body["obligation_plan"])),
        "input_spec": _copy_exact(context["input_spec"]),
        "request": _copy_exact(context["request"]),
        "ruleset": _copy_exact(bindings["ruleset"]),
        "source_mode": "source_blind_discovery",
    }


def _attempt_summary(attempt, verifications, role):
    if role not in {"fusion", "braiding"}:
        raise CausalDiscoveryBraidedPositiveRejected(
            "causal attempt summary role is unsupported")
    if tuple(row.proposal_id for row in verifications) != tuple(
            attempt.proposal_ids):
        raise CausalDiscoveryBraidedPositiveRejected(
            "canonical verifier omitted or reordered one archived proposal")
    rows = []
    raw_by_id = {}
    for verification in verifications:
        if type(verification) is not ATTEMPT.ArchiveQualifiedProposalVerification:
            raise CausalDiscoveryBraidedPositiveRejected(
                "canonical verifier returned an unqualified result")
        qualification = verification.qualification
        receipt = verification.receipt
        CONTRACT.validate_verification_receipt(receipt)
        reference = qualification["body"]["selected_proposal"]
        if receipt["body"]["subject"] != reference:
            raise CausalDiscoveryBraidedPositiveRejected(
                "canonical verifier changed its archived subject")
        try:
            raw = verification.execution.artifact_bytes(
                verification.proposal_id)
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalDiscoveryBraidedPositiveRejected(
                "canonical verifier lost selected proposal bytes") from exc
        _reference_matches(reference, raw, "verified archived proposal")
        if reference["artifact_id"] != verification.proposal_id:
            raise CausalDiscoveryBraidedPositiveRejected(
                "canonical verifier changed proposal identity")
        raw_by_id[verification.proposal_id] = raw
        rows.append({
            "proposal_reference": _copy_exact(reference),
            "selection_qualification": _copy_exact(qualification),
            "receipt": _copy_exact(receipt),
        })
    terminal = attempt.terminal
    terminal_raw = _canonical_bytes(terminal)
    terminal_reference = ATTEMPT.terminal_reference(terminal)
    _reference_matches(
        terminal_reference, terminal_raw, "causal terminal root")
    return raw_by_id, {
        "role": role,
        "attempt_id": attempt.attempt_id,
        "terminal_manifest_id": attempt.terminal_manifest_id,
        "terminal_reference": terminal_reference,
        "proposal_ids": list(attempt.proposal_ids),
        "verification_rows": rows,
        "all_archived_proposals_locally_verified": True,
    }


def _nonterminal_row(exc):
    return {
        "attempt_id": exc.attempt_id,
        "intent_manifest_id": exc.intent_manifest_id,
    }


def _finish_body(
        context, *, fusion_attempt=None, braiding_attempts=(), selected=None,
        reason=None, fusion_nonterminal=None):
    body = _base_body(context)
    body.update({
        "outcome": (
            "VERIFIED_BRAIDED_POSITIVE" if selected is not None else
            "UNRESOLVED"),
        "reason": None if selected is not None else reason,
        "fusion_attempt": fusion_attempt,
        "fusion_nonterminal_attempt": fusion_nonterminal,
        "braiding_attempts": list(braiding_attempts),
        "selected": selected,
        "selection_semantics": (
            "first_proved_braided_child_in_parent_then_child_solver_order_"
            "opened_batches_complete_no_exhaustion_inference"),
        "independent_replay_required_before_admission": False,
        "independent_replay_requirement_is_claim_selected": True,
        "independent_replay_carried_by_this_result": False,
    })
    body.update({field: False for field in _FALSE_AUTHORITIES})
    return body


def _document(context, **keywords):
    body = _finish_body(context, **keywords)
    return {
        "schema": SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "result_id": _result_id(body),
        "campaign_id": body["campaign"]["campaign_id"],
        "campaign_sha256": body["campaign"]["file_sha256"],
        "candidate_record_id": body["candidate"]["candidate_record_id"],
        "obligation_plan_sha256": body["obligation_plan_sha256"],
        "body": body,
    }


def _supported(context):
    document = context["input_document"]
    request = context["request"]
    return (
        document is not None and
        context["bindings"]["candidate"]["payload_kind"] ==
            "partial_exact_constraints" and
        request["presentation_profile"] == "scalar@v1" and
        request["blocking_profile"] == "braided_fusion_category" and
        document["indexing"] == "scalar@v1" and
        bool(document["N"]) and not document["F"] and not document["R"] and
        not document["unrecognised"])


def _validate_verifier_telemetry(telemetry, fusion_attempt, braiding_attempts):
    expected_primary = 1 if fusion_attempt["verification_rows"] else 0
    expected_child = sum(
        1 if row["attempt"]["verification_rows"] else 0
        for row in braiding_attempts if row["status"] == "COMPLETED")
    if (
            telemetry["worker_process_started_count"] != 1 or
            telemetry["worker_restart_count"] != 0 or
            telemetry["primary_batch_count"] != expected_primary or
            telemetry["braided_child_batch_count"] != expected_child or
            telemetry["batch_request_count"] !=
                expected_primary + expected_child or
            telemetry["worker_poison_count"] != 0):
        raise CausalDiscoveryBraidedPositiveUnavailable(
            "persistent verifier topology observation is inconsistent")


def _validate_proposer_telemetry(telemetry, braiding_attempts):
    opened_request_count = 1 + len(braiding_attempts)
    completed_response_count = 1 + sum(
        row["status"] == "COMPLETED" for row in braiding_attempts)
    if (
            telemetry["worker_process_started_count"] != 1 or
            telemetry["worker_restart_count"] != 0 or
            not (completed_response_count <= telemetry["request_count"] <=
                 opened_request_count) or
            telemetry["sealed_request_count"] != telemetry["request_count"] or
            not (telemetry["last_sealed_request_ordinal"] <=
                 opened_request_count) or
            telemetry["worker_poison_count"] not in {0, 1} or
            (telemetry["worker_poison_count"] == 0 and
             telemetry["request_count"] != opened_request_count)):
        raise CausalDiscoveryBraidedPositiveUnavailable(
            "persistent proposer topology observation is inconsistent")


def run(
        campaign_path, *, root, output_dir, repo=REPO, environment=None,
        _post_freeze_consumer=None, _post_freeze_token=None):
    """Run the current N-only scalar F-to-dependent-R existence slice."""
    if _post_freeze_consumer is not None and (
            not callable(_post_freeze_consumer) or
            _post_freeze_token is not _POST_FREEZE_CONSUMER_TOKEN):
        raise CausalDiscoveryBraidedPositiveRejected(
            "post-freeze consumer lacks the internal successor capability")
    output_dir = _guard_output_directory(output_dir, repo)
    context = DISCOVERY_CONTEXT.load(campaign_path, root=root, repo=repo)
    environment = CAMPAIGN.source_blind_environment(
        context["campaign"], os.environ if environment is None else environment,
        root=root, repo=repo)
    if not _supported(context):
        document = _document(
            context, reason="UNSUPPORTED_CURRENT_BRAIDED_DISCOVERY_PROFILE")
        _write_new(os.path.join(output_dir, RESULT_FILE), _canonical_bytes(document))
        validate_result(
            document, campaign_path, root=root, result_root=output_dir,
            repo=repo)
        return document

    input_raw = context["payload_raw"]
    input_reference = CONTRACT.artifact_reference(
        "causal-braided-discovery-input-sha256-" + _sha256(input_raw),
        "complete-exact-n-presentation@v1", input_raw)
    base_directory = os.path.join(output_dir, ATTEMPT_DIRECTORY)
    nonce_root = _sha256(input_raw)[:24]
    proposer = None
    try:
        proposer = PROPOSER_CAMPAIGN.CausalProposalCampaignSession(
            session_nonce="agent-causal-braided-" + nonce_root,
            environment=environment)
        fusion = ATTEMPT.supervise_scalar_fusion(
            input_reference, input_raw, base_directory=base_directory,
            attempt_nonce="agent-causal-braided-fusion-" + nonce_root,
            invocation_ordinal=1, environment=environment,
            source_mode="source_blind_discovery",
            proposal_session=proposer)
    except ATTEMPT.CausalCategoryAttemptNonterminal as exc:
        proposer.close()
        document = _document(
            context, reason="FUSION_PRODUCER_NONTERMINAL",
            fusion_nonterminal=_nonterminal_row(exc))
        _write_new(os.path.join(output_dir, RESULT_FILE), _canonical_bytes(document))
        validate_result(
            document, campaign_path, root=root, result_root=output_dir,
            repo=repo)
        return document
    except PROPOSER_CAMPAIGN.CausalProposalCampaignUnavailable as exc:
        raise CausalDiscoveryBraidedPositiveUnavailable(
            "persistent fusion proposer became unavailable") from exc
    except ATTEMPT.CausalCategoryAttemptRejected:
        if proposer is not None:
            proposer.close()
        raise
    except OSError as exc:
        if proposer is not None:
            proposer.close()
        raise CausalDiscoveryBraidedPositiveUnavailable(
            "fusion producer or archive could not start") from exc

    braiding_attempts = []
    selected = None
    selected_fusion_verification = None
    selected_braided_verification = None
    try:
        with LOCAL_CAMPAIGN.LocalVerificationCampaignSession(
                environment=environment) as verifier:
            fusion_verifications = tuple(fusion.verify_many(
                environment=environment, verifier_session=verifier))
            _fusion_raw_by_id, fusion_summary = _attempt_summary(
                fusion, fusion_verifications, "fusion")
            for parent_ordinal, parent in enumerate(fusion_verifications, 1):
                if parent.receipt["body"]["outcome"] != "PROVED":
                    continue
                parent_reference = parent.qualification["body"][
                    "selected_proposal"]
                parent_receipt = parent.receipt
                row = {
                    "parent_verification_ordinal": parent_ordinal,
                    "parent_proposal_reference": _copy_exact(parent_reference),
                    "parent_receipt_id": parent_receipt["receipt_id"],
                    "status": None,
                    "attempt": None,
                    "nonterminal_attempt": None,
                }
                child_invocation = len(braiding_attempts) + 2
                try:
                    braided = ATTEMPT.supervise_scalar_braiding(
                        parent, base_directory=base_directory,
                        attempt_nonce=(
                            "agent-causal-braided-child-%s-%06d" %
                            (nonce_root, parent_ordinal)),
                        invocation_ordinal=child_invocation,
                        environment=environment,
                        source_mode="source_blind_discovery",
                        proposal_session=proposer)
                    braided_verifications = tuple(braided.verify_many(
                        parent_verification=parent, environment=environment,
                        verifier_session=verifier))
                except ATTEMPT.CausalCategoryAttemptNonterminal as exc:
                    row["status"] = "NONTERMINAL"
                    row["nonterminal_attempt"] = _nonterminal_row(exc)
                    braiding_attempts.append(row)
                    if not proposer.worker_alive:
                        break
                    continue
                child_raw_by_id, child_summary = _attempt_summary(
                    braided, braided_verifications, "braiding")
                row["status"] = "COMPLETED"
                row["attempt"] = child_summary
                braiding_attempts.append(row)
                for child_ordinal, child_row in enumerate(
                        child_summary["verification_rows"], 1):
                    if child_row["receipt"]["body"]["outcome"] != "PROVED":
                        continue
                    proposal_id = child_row["proposal_reference"]["artifact_id"]
                    raw = child_raw_by_id[proposal_id]
                    output = {
                        "file": OUTPUT_SPEC_FILE,
                        "schema": "spec@v3",
                        "indexing": "scalar@v1",
                        "file_sha256": _sha256(raw),
                        "byte_length": len(raw),
                    }
                    _write_new(os.path.join(output_dir, OUTPUT_SPEC_FILE), raw)
                    selected = {
                        "parent_verification_ordinal": parent_ordinal,
                        "parent_proposal_reference": _copy_exact(parent_reference),
                        "parent_receipt_id": parent_receipt["receipt_id"],
                        "braiding_attempt_ordinal": len(braiding_attempts),
                        "child_verification_ordinal": child_ordinal,
                        "child_proposal_reference": _copy_exact(
                            child_row["proposal_reference"]),
                        "child_receipt_id": child_row["receipt"]["receipt_id"],
                        "output_spec": output,
                    }
                    selected_fusion_verification = parent
                    selected_braided_verification = braided_verifications[
                        child_ordinal - 1]
                    break
                if selected is not None:
                    break
            _validate_verifier_telemetry(
                verifier.telemetry, fusion_summary, braiding_attempts)
        proposer_telemetry = proposer.telemetry
        _validate_proposer_telemetry(
            proposer_telemetry, braiding_attempts)
        proposer.close()
    except LOCAL_CAMPAIGN.LocalVerificationCampaignUnavailable as exc:
        proposer.close()
        raise CausalDiscoveryBraidedPositiveUnavailable(
            "persistent canonical verifier became unavailable") from exc
    except PROPOSER_CAMPAIGN.CausalProposalCampaignUnavailable as exc:
        proposer.close()
        raise CausalDiscoveryBraidedPositiveUnavailable(
            "persistent dependent proposer became unavailable") from exc
    except (
            ATTEMPT.CausalCategoryAttemptRejected,
            CausalDiscoveryBraidedPositiveRejected):
        proposer.close()
        raise
    except OSError as exc:
        proposer.close()
        raise CausalDiscoveryBraidedPositiveUnavailable(
            "dependent braided producer or verifier could not run") from exc

    reason = None
    if selected is None:
        reason = (
            "PROPOSER_OPERATIONALLY_UNAVAILABLE" if
            any(row["status"] == "NONTERMINAL" for row in braiding_attempts)
            and proposer_telemetry["worker_poison_count"] == 1 else
            "NO_EXACT_FUSION_PARENT" if not any(
                row.receipt["body"]["outcome"] == "PROVED"
                for row in fusion_verifications) else
            "NO_EXACT_VERIFIED_BRAIDED_POSITIVE")
    document = _document(
        context, fusion_attempt=fusion_summary,
        braiding_attempts=braiding_attempts, selected=selected,
        reason=reason)
    result_path = os.path.join(output_dir, RESULT_FILE)
    _write_new(result_path, _canonical_bytes(document))
    try:
        frozen_raw = open(result_path, "rb").read()
        frozen_document = CI.loads_exact_json(frozen_raw.decode("utf-8"))
    except OSError as exc:
        raise CausalDiscoveryBraidedPositiveUnavailable(
            "braided discovery result could not be reopened") from exc
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CausalDiscoveryBraidedPositiveRejected(
            "braided discovery result did not reopen as exact JSON") from exc
    if (
            frozen_raw != _canonical_bytes(frozen_document) or
            frozen_document != document):
        raise CausalDiscoveryBraidedPositiveRejected(
            "braided discovery result changed at its persistence boundary")
    validate_result(
        frozen_document, campaign_path, root=root,
        result_root=output_dir, repo=repo)
    if _post_freeze_consumer is not None and selected is not None:
        _post_freeze_consumer(
            frozen_document, selected_fusion_verification,
            selected_braided_verification, dict(environment))
    return frozen_document


def _validate_context_binding(document, context):
    body = document["body"]
    for field, value in _base_body(context).items():
        if body[field] != value:
            raise CausalDiscoveryBraidedPositiveRejected(
                "braided discovery result changed its " + field)
    if (
            document["campaign_id"] != body["campaign"]["campaign_id"] or
            document["campaign_sha256"] != body["campaign"]["file_sha256"] or
            document["candidate_record_id"] !=
                body["candidate"]["candidate_record_id"] or
            document["obligation_plan_sha256"] !=
                body["obligation_plan_sha256"]):
        raise CausalDiscoveryBraidedPositiveRejected(
            "braided discovery top-level claim binding is stale")


def _validate_attempt_summary(summary, role):
    if summary["role"] != role:
        raise CausalDiscoveryBraidedPositiveRejected(
            "causal attempt summary role changed")
    rows = summary["verification_rows"]
    proposal_ids = summary["proposal_ids"]
    if (
            len(rows) != len(proposal_ids) or
            len(proposal_ids) != len(set(proposal_ids)) or
            summary["all_archived_proposals_locally_verified"] is not True):
        raise CausalDiscoveryBraidedPositiveRejected(
            "causal attempt batch accounting is incomplete")
    expected_route = (
        "shared-process-local-batch-exact-scalar-closed-object@v1"
        if role == "fusion" else
        "shared-process-local-batch-parent-dependent-scalar-or-matrix-hexagon@v1")
    for index, row in enumerate(rows):
        receipt = row["receipt"]
        try:
            CONTRACT.validate_verification_receipt(receipt)
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalDiscoveryBraidedPositiveRejected(
                "stored canonical verifier receipt is malformed") from exc
        if (
                row["proposal_reference"]["artifact_id"] !=
                    proposal_ids[index] or
                receipt["body"]["subject"] != row["proposal_reference"] or
                receipt["body"]["verification_route_profile"] !=
                    expected_route or
                receipt["body"]["solver_invoked"] is not False):
            raise CausalDiscoveryBraidedPositiveRejected(
                "causal attempt verification row changed its exact binding")
    return rows


def _reopen_attempt_summary(summary, base_directory, role):
    _validate_attempt_summary(summary, role)
    try:
        state = ATTEMPT._open_completed_attempt_state(
            base_directory, summary["attempt_id"],
            summary["terminal_manifest_id"])
    except (OSError, TypeError, ValueError) as exc:
        raise CausalDiscoveryBraidedPositiveRejected(
            "causal attempt archive did not reopen") from exc
    terminal = ATTEMPT.loads_terminal(state["terminal_raw"])
    proposal_ids = list(state["batch_capability"].proposal_ids)
    route = state["request"]["body"]["solver_route_profile"]
    if (
            ATTEMPT.terminal_reference(terminal) !=
                summary["terminal_reference"] or
            proposal_ids != summary["proposal_ids"] or
            (role == "fusion" and route not in _FUSION_ROUTES) or
            (role == "braiding" and route not in _BRAIDING_ROUTES)):
        raise CausalDiscoveryBraidedPositiveRejected(
            "causal attempt summary differs from its archive")
    try:
        indexes = ATTEMPT.BATCH_ARCHIVE._selection_indexes(state["batch_state"])
        reopened = tuple(
            ATTEMPT._archived_selection_from_state(
                state, proposal_id, selection_indexes=indexes)
            for proposal_id in proposal_ids)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalDiscoveryBraidedPositiveRejected(
            "causal archive selection could not be reconstructed") from exc
    raw_by_id = {}
    for stored, (qualification, reference, raw) in zip(
            summary["verification_rows"], reopened):
        if (
                stored["proposal_reference"] != reference or
                stored["selection_qualification"] != qualification):
            raise CausalDiscoveryBraidedPositiveRejected(
                "causal verification row changed its archive membership")
        raw_by_id[reference["artifact_id"]] = raw
    return state, raw_by_id


def _reopen_nonterminal_intent(summary, base_directory):
    try:
        attempt_directory = ATTEMPT._attempt_directory(
            base_directory, summary["attempt_id"])
        session = ATTEMPT.ARCHIVE.open_archive_session(
            ATTEMPT._intent_registry())
        closure = session.load(
            os.path.join(attempt_directory, "intent"),
            summary["intent_manifest_id"])
        if closure.root_ids != (summary["attempt_id"],):
            raise ValueError("nonterminal intent root changed")
        intent, _request = ATTEMPT._validate_loaded_intent_closure(closure)
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise CausalDiscoveryBraidedPositiveRejected(
            "nonterminal causal intent did not reopen exactly") from exc
    return intent


def _validate_parent_join(row, fusion_summary, fusion_rows):
    ordinal = row["parent_verification_ordinal"]
    if isinstance(ordinal, bool) or not isinstance(ordinal, int) or not (
            1 <= ordinal <= len(fusion_rows)):
        raise CausalDiscoveryBraidedPositiveRejected(
            "braiding attempt parent ordinal is invalid")
    parent = fusion_rows[ordinal - 1]
    if (
            parent["receipt"]["body"]["outcome"] != "PROVED" or
            row["parent_proposal_reference"] !=
                parent["proposal_reference"] or
            row["parent_receipt_id"] != parent["receipt"]["receipt_id"]):
        raise CausalDiscoveryBraidedPositiveRejected(
            "braiding attempt changed its exact proved F parent")
    if row["status"] == "COMPLETED":
        if row["attempt"] is None or row["nonterminal_attempt"] is not None:
            raise CausalDiscoveryBraidedPositiveRejected(
                "completed braiding attempt has inconsistent accounting")
        child_rows = _validate_attempt_summary(row["attempt"], "braiding")
        if any(
                child["receipt"]["body"]["parent_receipt_ids"] != [
                    row["parent_receipt_id"]]
                for child in child_rows):
            raise CausalDiscoveryBraidedPositiveRejected(
                "braiding receipt changed its exact F parent receipt")
    elif row["status"] == "NONTERMINAL":
        if row["attempt"] is not None or row["nonterminal_attempt"] is None:
            raise CausalDiscoveryBraidedPositiveRejected(
                "nonterminal braiding attempt has inconsistent accounting")
    else:
        raise CausalDiscoveryBraidedPositiveRejected(
            "braiding attempt has an unknown status")
    return parent


def _validate_envelope(document, campaign_path, *, root, repo):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise CausalDiscoveryBraidedPositiveRejected(
            "braided discovery result schema rejected the document") from exc
    if document["result_id"] != _result_id(document["body"]):
        raise CausalDiscoveryBraidedPositiveRejected(
            "braided discovery result identity is stale")
    body = document["body"]
    if (
            body["authority"] != AUTHORITY or
            any(body[field] is not False for field in _FALSE_AUTHORITIES)):
        raise CausalDiscoveryBraidedPositiveRejected(
            "braided discovery result crossed an authority ceiling")
    context = DISCOVERY_CONTEXT.load(campaign_path, root=root, repo=repo)
    _validate_context_binding(document, context)
    return body


def validate_immediate_run_output(
        document, campaign_path, *, root, result_root, repo=REPO):
    """Validate just-produced bytes without repeating archive or algebra work."""
    body = _validate_envelope(
        document, campaign_path, root=root, repo=repo)
    output_path = os.path.join(os.path.realpath(result_root), OUTPUT_SPEC_FILE)
    if body["reason"] == "UNSUPPORTED_CURRENT_BRAIDED_DISCOVERY_PROFILE":
        if any((
                body["fusion_attempt"] is not None,
                body["fusion_nonterminal_attempt"] is not None,
                bool(body["braiding_attempts"]), body["selected"] is not None,
                os.path.lexists(output_path))):
            raise CausalDiscoveryBraidedPositiveRejected(
                "unsupported braided discovery acquired execution state")
        return document
    if body["reason"] == "FUSION_PRODUCER_NONTERMINAL":
        if (
                body["fusion_attempt"] is not None or
                body["fusion_nonterminal_attempt"] is None or
                body["braiding_attempts"] or body["selected"] is not None or
                os.path.lexists(output_path)):
            raise CausalDiscoveryBraidedPositiveRejected(
                "nonterminal fusion producer acquired a scientific result")
        return document
    fusion_summary = body["fusion_attempt"]
    if fusion_summary is None or body["fusion_nonterminal_attempt"] is not None:
        raise CausalDiscoveryBraidedPositiveRejected(
            "braided discovery lacks one completed fusion attempt")
    fusion_rows = _validate_attempt_summary(fusion_summary, "fusion")
    attempts = body["braiding_attempts"]
    parent_ordinals = []
    attempt_ids = [fusion_summary["attempt_id"]]
    manifest_ids = [fusion_summary["terminal_manifest_id"]]
    any_child_positive = False
    for row in attempts:
        _validate_parent_join(row, fusion_summary, fusion_rows)
        parent_ordinals.append(row["parent_verification_ordinal"])
        if row["status"] == "COMPLETED":
            attempt_ids.append(row["attempt"]["attempt_id"])
            manifest_ids.append(row["attempt"]["terminal_manifest_id"])
            if any(
                    child["receipt"]["body"]["outcome"] == "PROVED"
                    for child in row["attempt"]["verification_rows"]):
                any_child_positive = True
        else:
            attempt_ids.append(row["nonterminal_attempt"]["attempt_id"])
            manifest_ids.append(
                row["nonterminal_attempt"]["intent_manifest_id"])
    if (
            len(attempt_ids) != len(set(attempt_ids)) or
            len(manifest_ids) != len(set(manifest_ids))):
        raise CausalDiscoveryBraidedPositiveRejected(
            "causal F-to-R attempt accounting reused an execution identity")
    if parent_ordinals != sorted(set(parent_ordinals)):
        raise CausalDiscoveryBraidedPositiveRejected(
            "braiding parent attempts are reordered or duplicated")
    proved_parent_ordinals = [
        ordinal for ordinal, row in enumerate(fusion_rows, 1)
        if row["receipt"]["body"]["outcome"] == "PROVED"]
    selected = body["selected"]
    if selected is None:
        operational_stop = body["reason"] == (
            "PROPOSER_OPERATIONALLY_UNAVAILABLE")
        expected_reason = (
            "NO_EXACT_FUSION_PARENT" if not proved_parent_ordinals else
            "NO_EXACT_VERIFIED_BRAIDED_POSITIVE")
        prefix = proved_parent_ordinals[:len(parent_ordinals)]
        if (
                body["outcome"] != "UNRESOLVED" or
                any_child_positive or os.path.lexists(output_path) or
                (operational_stop and (
                    not attempts or attempts[-1]["status"] != "NONTERMINAL" or
                    parent_ordinals != prefix)) or
                (not operational_stop and (
                    body["reason"] != expected_reason or
                    parent_ordinals != proved_parent_ordinals))):
            raise CausalDiscoveryBraidedPositiveRejected(
                "unresolved braided discovery omitted or promoted work")
    else:
        if body["outcome"] != "VERIFIED_BRAIDED_POSITIVE" or body["reason"] is not None:
            raise CausalDiscoveryBraidedPositiveRejected(
                "braided positive has inconsistent terminal state")
        parent_ordinal = selected["parent_verification_ordinal"]
        attempt_ordinal = selected["braiding_attempt_ordinal"]
        child_ordinal = selected["child_verification_ordinal"]
        if any(
                isinstance(value, bool) or not isinstance(value, int)
                for value in (parent_ordinal, attempt_ordinal, child_ordinal)):
            raise CausalDiscoveryBraidedPositiveRejected(
                "braided positive ordinal has the wrong type")
        if not (1 <= attempt_ordinal <= len(attempts)):
            raise CausalDiscoveryBraidedPositiveRejected(
                "selected braiding attempt ordinal is invalid")
        attempt_row = attempts[attempt_ordinal - 1]
        if (
                attempt_row["status"] != "COMPLETED" or
                attempt_row["parent_verification_ordinal"] != parent_ordinal or
                parent_ordinals != [
                    value for value in proved_parent_ordinals
                    if value <= parent_ordinal] or
                any_child_positive is not True):
            raise CausalDiscoveryBraidedPositiveRejected(
                "braided positive skipped an earlier proved parent")
        children = attempt_row["attempt"]["verification_rows"]
        if not (1 <= child_ordinal <= len(children)):
            raise CausalDiscoveryBraidedPositiveRejected(
                "selected braided child ordinal is invalid")
        child = children[child_ordinal - 1]
        parent = fusion_rows[parent_ordinal - 1]
        if (
                selected["parent_proposal_reference"] !=
                    parent["proposal_reference"] or
                selected["parent_receipt_id"] !=
                    parent["receipt"]["receipt_id"] or
                child["receipt"]["body"]["outcome"] != "PROVED" or
                selected["child_proposal_reference"] !=
                    child["proposal_reference"] or
                selected["child_receipt_id"] !=
                    child["receipt"]["receipt_id"] or
                any(row["receipt"]["body"]["outcome"] == "PROVED"
                    for prior in attempts[:attempt_ordinal - 1]
                    if prior["status"] == "COMPLETED"
                    for row in prior["attempt"]["verification_rows"]) or
                any(row["receipt"]["body"]["outcome"] == "PROVED"
                    for row in children[:child_ordinal - 1])):
            raise CausalDiscoveryBraidedPositiveRejected(
                "braided discovery selection is not the first proved child")
        if os.path.islink(output_path) or not os.path.isfile(output_path):
            raise CausalDiscoveryBraidedPositiveRejected(
                "selected braided spec is unavailable")
        try:
            raw = open(output_path, "rb").read()
        except OSError as exc:
            raise CausalDiscoveryBraidedPositiveRejected(
                "selected braided spec could not be read") from exc
        output = selected["output_spec"]
        if (
                output["byte_length"] != len(raw) or
                output["file_sha256"] != _sha256(raw) or
                selected["child_proposal_reference"]["byte_count"] !=
                    len(raw) or
                selected["child_proposal_reference"]["sha256"] !=
                    _sha256(raw)):
            raise CausalDiscoveryBraidedPositiveRejected(
                "selected braided spec changed after the run")
    return document


def validate_result(
        document, campaign_path, *, root, result_root, repo=REPO):
    """Freshly reopen every completed archive; never rerun category algebra."""
    validate_immediate_run_output(
        document, campaign_path, root=root,
        result_root=result_root, repo=repo)
    body = document["body"]
    if body["fusion_attempt"] is None:
        return document
    base_directory = os.path.join(
        os.path.realpath(result_root), ATTEMPT_DIRECTORY)
    fusion_state, _fusion_raw = _reopen_attempt_summary(
        body["fusion_attempt"], base_directory, "fusion")
    producer_session_binding = fusion_state["intent"]["body"][
        "producer_session_binding"]
    if producer_session_binding is None:
        raise CausalDiscoveryBraidedPositiveRejected(
            "ordinary discovery did not use its persistent proposer")
    fusion_rows = body["fusion_attempt"]["verification_rows"]
    child_raw_by_attempt = {}
    for attempt_ordinal, row in enumerate(body["braiding_attempts"], 1):
        if row["status"] != "COMPLETED":
            intent = _reopen_nonterminal_intent(
                row["nonterminal_attempt"], base_directory)
            if intent["body"]["producer_session_binding"] != (
                    producer_session_binding):
                raise CausalDiscoveryBraidedPositiveRejected(
                    "nonterminal child changed persistent proposer session")
            continue
        state, raw_by_id = _reopen_attempt_summary(
            row["attempt"], base_directory, "braiding")
        if state["intent"]["body"]["producer_session_binding"] != (
                producer_session_binding):
            raise CausalDiscoveryBraidedPositiveRejected(
                "dependent child changed persistent proposer session")
        parent_ordinal = row["parent_verification_ordinal"]
        parent = fusion_rows[parent_ordinal - 1]
        qualification = parent["selection_qualification"]
        qualification_raw = _canonical_bytes(qualification)
        qualification_reference = CONTRACT.artifact_reference(
            qualification["qualification_id"],
            ATTEMPT.BATCH_ARCHIVE.SELECTION_SCHEMA, qualification_raw)
        parent_receipt_reference = CONTRACT.document_reference(
            parent["receipt"])
        binding = state["intent"]["body"]["upstream_parent_binding"]
        if binding != {
                "parent_attempt_id": body["fusion_attempt"]["attempt_id"],
                "parent_attempt_terminal":
                    body["fusion_attempt"]["terminal_reference"],
                "parent_selection_qualification": qualification_reference,
                "parent_presentation": parent["proposal_reference"],
                "positive_parent_receipt": parent_receipt_reference}:
            raise CausalDiscoveryBraidedPositiveRejected(
                "dependent R archive changed its exact F parent closure")
        child_raw_by_attempt[attempt_ordinal] = raw_by_id
    if body["selected"] is None:
        return document
    selected = body["selected"]
    raw = open(os.path.join(
        os.path.realpath(result_root), OUTPUT_SPEC_FILE), "rb").read()
    archived_raw = child_raw_by_attempt[
        selected["braiding_attempt_ordinal"]][
            selected["child_proposal_reference"]["artifact_id"]]
    if raw != archived_raw:
        raise CausalDiscoveryBraidedPositiveRejected(
            "selected braided spec differs from its complete archive")
    return document


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="run or validate one causal braided positive candidate")
    subparsers = parser.add_subparsers(dest="command", required=True)
    run_parser = subparsers.add_parser("run")
    run_parser.add_argument("campaign")
    run_parser.add_argument("--root", required=True)
    run_parser.add_argument("--output-dir", required=True)
    run_parser.add_argument("--repo", default=REPO)
    validate_parser = subparsers.add_parser("validate")
    validate_parser.add_argument("result")
    validate_parser.add_argument("campaign")
    validate_parser.add_argument("--root", required=True)
    validate_parser.add_argument("--repo", default=REPO)
    arguments = parser.parse_args(argv)
    if arguments.command == "run":
        document = run(
            arguments.campaign, root=arguments.root,
            output_dir=arguments.output_dir, repo=arguments.repo)
    else:
        result_path = os.path.realpath(arguments.result)
        raw = open(result_path, "rb").read()
        document = CI.loads_exact_json(raw.decode("utf-8"))
        if _canonical_bytes(document) != raw:
            raise CausalDiscoveryBraidedPositiveRejected(
                "braided discovery result is not canonical exact JSON")
        validate_result(
            document, arguments.campaign, root=arguments.root,
            result_root=os.path.dirname(result_path), repo=arguments.repo)
    print("causal braided discovery positive: %s (%s)" % (
        document["result_id"], document["body"]["outcome"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
