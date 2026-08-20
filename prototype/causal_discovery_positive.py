"""Agent-facing causal archive-qualified first-positive candidate.

The current implementation slice accepts one source-blind scalar N-only
``spec@v3`` candidate for the fusion-category profile.  It archives the whole
normal-return F batch before verification and verifies that immutable batch in
one local Julia process.  The result is candidate evidence only: fresh
independent replay, identity/equivalence, novelty, admission, release, writer,
and product authority remain absent.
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
import solver_verifier_contract as CONTRACT


SCHEMA = "causal-discovery-positive-result@v1-candidate"
AUTHORITY = (
    "causal_archive_qualified_local_positive_candidate_no_independent_replay_"
    "no_identity_no_admission_no_release_no_writer_no_product")
RESULT_FILE = "causal_discovery_positive_result.json"
OUTPUT_SPEC_FILE = "verified_positive_spec.json"
ATTEMPT_DIRECTORY = "causal_attempts"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "causal_discovery_positive_result_v1_candidate.schema.json")

_FALSE_AUTHORITIES = (
    "independent_replay_authority", "solution_family_exhaustion_authority",
    "coverage_authority", "equivalence_authority", "identity_authority",
    "category_identity_authority", "novelty_authority",
    "admission_authority", "release_authority", "current_view_authority",
    "writer_authority", "product_authority", "genesis_authority",
)
_GUARDED_REPOSITORY_ROOTS = (
    "kb", "rings", "symmetry", "prototype/fixtures", "tasks")


class CausalDiscoveryPositiveRejected(ValueError):
    """The candidate input, result, or archived linkage is malformed."""


class CausalDiscoveryPositiveUnavailable(RuntimeError):
    """The configured causal producer/verifier path is unavailable."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _canonical_bytes(value):
    return CI.canonical_bytes(value)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _result_id(body):
    return "causal-discovery-positive-sha256-" + _sha256(
        _canonical_bytes([
            "autotqft-causal-discovery-positive@v1", SCHEMA, body]))


def _schema_validator():
    try:
        document = CI.loads_exact_json(open(
            SCHEMA_PATH, encoding="utf-8").read())
        jsonschema.Draft202012Validator.check_schema(document)
    except (OSError, TypeError, ValueError, jsonschema.SchemaError) as exc:
        raise CausalDiscoveryPositiveUnavailable(
            "causal discovery result schema is unavailable") from exc
    return jsonschema.Draft202012Validator(document)


def _within(base, path):
    try:
        return os.path.commonpath([base, path]) == base
    except ValueError:
        return False


def _guard_output_directory(output_dir, repo):
    if not isinstance(output_dir, str) or not output_dir:
        raise CausalDiscoveryPositiveRejected("output directory is absent")
    direct = os.path.abspath(output_dir)
    resolved = os.path.realpath(output_dir)
    repo_direct = os.path.abspath(repo)
    repo_resolved = os.path.realpath(repo)
    for relative in _GUARDED_REPOSITORY_ROOTS:
        for guarded in {
                os.path.abspath(os.path.join(repo_direct, relative)),
                os.path.realpath(os.path.join(repo_resolved, relative))}:
            if _within(guarded, direct) or _within(guarded, resolved):
                raise CausalDiscoveryPositiveRejected(
                    "causal discovery output cannot enter scientific state")
    if _within(repo_direct, direct):
        expected = os.path.join(
            repo_resolved, os.path.relpath(direct, repo_direct))
        if resolved != expected:
            raise CausalDiscoveryPositiveRejected(
                "causal discovery output traverses a repository symlink")
    if os.path.lexists(output_dir) and direct != resolved:
        raise CausalDiscoveryPositiveRejected(
            "causal discovery output directory is a symlink")
    os.makedirs(resolved, exist_ok=True)
    if any(os.path.lexists(os.path.join(resolved, name)) for name in (
            RESULT_FILE, OUTPUT_SPEC_FILE, ATTEMPT_DIRECTORY)):
        raise CausalDiscoveryPositiveRejected(
            "causal discovery output already exists")
    return resolved


def _write_new(path, raw):
    try:
        with open(path, "xb") as handle:
            handle.write(raw)
    except OSError as exc:
        raise CausalDiscoveryPositiveUnavailable(
            "causal discovery result could not be written") from exc


def _reference_matches(reference, raw, label):
    if not isinstance(raw, bytes):
        raise CausalDiscoveryPositiveRejected(label + " is not exact bytes")
    if (
            reference.get("byte_count") != len(raw) or
            reference.get("sha256") != _sha256(raw)):
        raise CausalDiscoveryPositiveRejected(label + " reference is stale")


def _base_body(context):
    body = context["campaign"]["body"]
    bindings = context["bindings"]
    return {
        "authority": AUTHORITY,
        "campaign": _copy_exact(bindings["campaign"]),
        "candidate": _copy_exact(bindings["candidate"]),
        "obligation_plan_sha256": _sha256(
            _canonical_bytes(body["obligation_plan"])),
        "input_spec": _copy_exact(context["input_spec"]),
        "request": _copy_exact(context["request"]),
        "ruleset": _copy_exact(bindings["ruleset"]),
        "source_mode": "source_blind_discovery",
    }


def _attempt_summary(attempt, verifications):
    # The process-local verification wrappers were minted from the one complete
    # fresh-open snapshot owned by ``verify_many``.  Consume their exact subject
    # bytes here; the persisted result validator below will independently reopen
    # the archive once after publication.
    if tuple(row.proposal_id for row in verifications) != tuple(
            attempt.proposal_ids):
        raise CausalDiscoveryPositiveRejected(
            "causal batch verifier omitted or reordered one proposal")
    verification_rows = []
    proposal_raw_by_id = {}
    for verification in verifications:
        if type(verification) is not ATTEMPT.ArchiveQualifiedProposalVerification:
            raise CausalDiscoveryPositiveRejected(
                "causal batch verifier returned an unqualified result")
        qualification = verification.qualification
        receipt = verification.receipt
        CONTRACT.validate_verification_receipt(receipt)
        reference = qualification["body"]["selected_proposal"]
        if receipt["body"]["subject"] != reference:
            raise CausalDiscoveryPositiveRejected(
                "causal batch receipt changed its archived subject")
        try:
            raw = verification.execution.artifact_bytes(
                verification.proposal_id)
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalDiscoveryPositiveRejected(
                "causal batch result lost its selected proposal bytes") from exc
        _reference_matches(reference, raw, "causal verified proposal")
        if reference["artifact_id"] != verification.proposal_id:
            raise CausalDiscoveryPositiveRejected(
                "causal batch qualification changed its proposal identity")
        proposal_raw_by_id[verification.proposal_id] = raw
        verification_rows.append({
            "proposal_reference": _copy_exact(reference),
            "selection_qualification": _copy_exact(qualification),
            "receipt": _copy_exact(receipt),
        })
    terminal = attempt.terminal
    terminal_raw = _canonical_bytes(terminal)
    terminal_reference = ATTEMPT.terminal_reference(terminal)
    _reference_matches(
        terminal_reference, terminal_raw, "causal terminal root")
    return proposal_raw_by_id, {
        "role": "fusion",
        "attempt_id": attempt.attempt_id,
        "terminal_manifest_id": attempt.terminal_manifest_id,
        "terminal_reference": terminal_reference,
        "proposal_ids": list(attempt.proposal_ids),
        "verification_rows": verification_rows,
        "all_archived_proposals_locally_verified": True,
        "batch_verifier_process_count": 1 if verification_rows else 0,
    }


def _finish_body(context, *, attempt=None, selected=None, reason=None,
                 nonterminal=None):
    body = _base_body(context)
    body.update({
        "outcome": "VERIFIED_POSITIVE" if selected is not None else "UNRESOLVED",
        "reason": None if selected is not None else reason,
        "attempt": attempt,
        "selected": selected,
        "nonterminal_attempt": nonterminal,
        "selection_semantics": (
            "first_proved_archived_member_in_solver_order_no_exhaustion_inference"),
        "independent_replay_required_before_admission": True,
        "independent_replay_carried_by_this_result": False,
    })
    body.update({field: False for field in _FALSE_AUTHORITIES})
    return body


def _document(context, *, attempt=None, selected=None, reason=None,
              nonterminal=None):
    body = _finish_body(
        context, attempt=attempt, selected=selected, reason=reason,
        nonterminal=nonterminal)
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
        request["blocking_profile"] == "fusion_category" and
        document["indexing"] == "scalar@v1" and
        bool(document["N"]) and not document["F"] and not document["R"] and
        not document["unrecognised"])


def run(campaign_path, *, root, output_dir, repo=REPO, environment=None):
    """Run the current N-only scalar-F causal first-positive slice."""
    output_dir = _guard_output_directory(output_dir, repo)
    context = DISCOVERY_CONTEXT.load(campaign_path, root=root, repo=repo)
    environment = CAMPAIGN.source_blind_environment(
        context["campaign"], os.environ if environment is None else environment,
        root=root, repo=repo)
    if not _supported(context):
        document = _document(
            context, reason="UNSUPPORTED_CURRENT_CAUSAL_DISCOVERY_PROFILE")
        _write_new(os.path.join(output_dir, RESULT_FILE), _canonical_bytes(document))
        validate_result(
            document, campaign_path, root=root, result_root=output_dir,
            repo=repo)
        return document

    input_raw = context["payload_raw"]
    input_reference = CONTRACT.artifact_reference(
        "causal-discovery-input-sha256-" + _sha256(input_raw),
        "complete-exact-n-presentation@v1", input_raw)
    base_directory = os.path.join(output_dir, ATTEMPT_DIRECTORY)
    nonce = "agent-causal-fusion-" + _sha256(input_raw)[:24]
    try:
        attempt = ATTEMPT.supervise_scalar_fusion(
            input_reference, input_raw, base_directory=base_directory,
            attempt_nonce=nonce, invocation_ordinal=1,
            environment=environment, source_mode="source_blind_discovery")
        verifications = tuple(attempt.verify_many(environment=environment))
    except ATTEMPT.CausalCategoryAttemptNonterminal as exc:
        document = _document(
            context, reason="CAUSAL_PRODUCER_NONTERMINAL",
            nonterminal={
                "attempt_id": exc.attempt_id,
                "intent_manifest_id": exc.intent_manifest_id,
            })
        _write_new(os.path.join(output_dir, RESULT_FILE), _canonical_bytes(document))
        validate_result(
            document, campaign_path, root=root, result_root=output_dir,
            repo=repo)
        return document
    except OSError as exc:
        raise CausalDiscoveryPositiveUnavailable(
            "causal producer or batch verifier could not start") from exc

    proposal_raw_by_id, attempt_summary = _attempt_summary(
        attempt, verifications)
    selected = None
    for ordinal, row in enumerate(
            attempt_summary["verification_rows"], 1):
        if row["receipt"]["body"]["outcome"] != "PROVED":
            continue
        proposal_id = row["proposal_reference"]["artifact_id"]
        raw = proposal_raw_by_id[proposal_id]
        output_binding = {
            "file": OUTPUT_SPEC_FILE,
            "schema": "spec@v3",
            "indexing": "scalar@v1",
            "file_sha256": _sha256(raw),
            "byte_length": len(raw),
        }
        _write_new(os.path.join(output_dir, OUTPUT_SPEC_FILE), raw)
        selected = {
            "verification_ordinal": ordinal,
            "proposal_reference": _copy_exact(row["proposal_reference"]),
            "receipt_id": row["receipt"]["receipt_id"],
            "output_spec": output_binding,
        }
        break
    document = _document(
        context, attempt=attempt_summary, selected=selected,
        reason=None if selected is not None else "NO_EXACT_VERIFIED_POSITIVE")
    _write_new(os.path.join(output_dir, RESULT_FILE), _canonical_bytes(document))
    validate_result(
        document, campaign_path, root=root, result_root=output_dir, repo=repo)
    return document


def _validate_context_binding(document, context):
    body = document["body"]
    expected = _base_body(context)
    for field, value in expected.items():
        if body[field] != value:
            raise CausalDiscoveryPositiveRejected(
                "causal discovery result changed its " + field)
    if (
            document["campaign_id"] != body["campaign"]["campaign_id"] or
            document["campaign_sha256"] != body["campaign"]["file_sha256"] or
            document["candidate_record_id"] !=
                body["candidate"]["candidate_record_id"] or
            document["obligation_plan_sha256"] !=
                body["obligation_plan_sha256"]):
        raise CausalDiscoveryPositiveRejected(
            "causal discovery top-level claim binding is stale")


def _validate_result_envelope_and_context(
        document, campaign_path, *, root, repo):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise CausalDiscoveryPositiveRejected(
            "causal discovery result schema rejected the document") from exc
    if document["result_id"] != _result_id(document["body"]):
        raise CausalDiscoveryPositiveRejected(
            "causal discovery result identity is stale")
    body = document["body"]
    if body["authority"] != AUTHORITY:
        raise CausalDiscoveryPositiveRejected(
            "causal discovery result authority changed")
    if any(body[field] is not False for field in _FALSE_AUTHORITIES):
        raise CausalDiscoveryPositiveRejected(
            "causal discovery result crossed an authority ceiling")
    context = DISCOVERY_CONTEXT.load(campaign_path, root=root, repo=repo)
    _validate_context_binding(document, context)
    return body


def validate_immediate_run_output(
        document, campaign_path, *, root, result_root, repo=REPO):
    """Check the exact output of the just-completed local ``run`` action.

    ``run`` performs the complete archive reopen before it returns.  This
    action-local checker detects any changed result/spec bytes and reconstructs
    every self-contained ordering, receipt, selection, and authority boundary
    without reopening the same archive with the same implementation.  It is
    not a reusable persisted-evidence validator: every later consumer must call
    :func:`validate_result`, which freshly reopens the complete archive.
    """
    body = _validate_result_envelope_and_context(
        document, campaign_path, root=root, repo=repo)
    if body["outcome"] == "UNRESOLVED":
        if body["selected"] is not None or body["reason"] is None:
            raise CausalDiscoveryPositiveRejected(
                "unresolved causal discovery selected a positive")
        if body["reason"] == "UNSUPPORTED_CURRENT_CAUSAL_DISCOVERY_PROFILE":
            if body["attempt"] is not None or body["nonterminal_attempt"] is not None:
                raise CausalDiscoveryPositiveRejected(
                    "unsupported causal discovery acquired an attempt")
            return document
        if body["reason"] == "CAUSAL_PRODUCER_NONTERMINAL":
            if body["attempt"] is not None or body["nonterminal_attempt"] is None:
                raise CausalDiscoveryPositiveRejected(
                    "nonterminal causal producer has inconsistent accounting")
            return document
        if body["reason"] != "NO_EXACT_VERIFIED_POSITIVE":
            raise CausalDiscoveryPositiveRejected(
                "unresolved causal discovery has an unknown reason")

    attempt_row = body["attempt"]
    selected = body["selected"]
    if attempt_row is None or body["nonterminal_attempt"] is not None:
        raise CausalDiscoveryPositiveRejected(
            "causal discovery lacks one completed attempt")
    rows = attempt_row["verification_rows"]
    proposal_ids = attempt_row["proposal_ids"]
    if (
            len(rows) != len(proposal_ids) or
            attempt_row["all_archived_proposals_locally_verified"] is not True or
            attempt_row["batch_verifier_process_count"] != (1 if rows else 0)):
        raise CausalDiscoveryPositiveRejected(
            "causal discovery batch verification accounting is incomplete")
    for index, row in enumerate(rows):
        receipt = row["receipt"]
        try:
            CONTRACT.validate_verification_receipt(receipt)
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalDiscoveryPositiveRejected(
                "stored causal local receipt is malformed") from exc
        if (
                row["proposal_reference"]["artifact_id"] != proposal_ids[index] or
                receipt["body"]["subject"] != row["proposal_reference"]):
            raise CausalDiscoveryPositiveRejected(
                "causal discovery verification row changed its result binding")
    output_path = os.path.join(
        os.path.realpath(result_root), OUTPUT_SPEC_FILE)
    if body["outcome"] == "UNRESOLVED":
        if any(row["receipt"]["body"]["outcome"] == "PROVED" for row in rows):
            raise CausalDiscoveryPositiveRejected(
                "no-positive result omitted a proved archived member")
        if os.path.lexists(output_path):
            raise CausalDiscoveryPositiveRejected(
                "no-positive result retained a selected output spec")
        return document
    if selected is None or body["reason"] is not None:
        raise CausalDiscoveryPositiveRejected(
            "verified causal discovery lacks its exact selection")
    ordinal = selected["verification_ordinal"]
    if isinstance(ordinal, bool) or not isinstance(ordinal, int) or not (
            1 <= ordinal <= len(rows)):
        raise CausalDiscoveryPositiveRejected(
            "causal discovery selected ordinal is invalid")
    selected_row = rows[ordinal - 1]
    if (
            selected_row["receipt"]["body"]["outcome"] != "PROVED" or
            selected["proposal_reference"] !=
                selected_row["proposal_reference"] or
            selected["receipt_id"] != selected_row["receipt"]["receipt_id"] or
            any(row["receipt"]["body"]["outcome"] == "PROVED"
                for row in rows[:ordinal - 1])):
        raise CausalDiscoveryPositiveRejected(
            "causal discovery selection is not the first proved member")
    if os.path.islink(output_path) or not os.path.isfile(output_path):
        raise CausalDiscoveryPositiveRejected(
            "causal discovery selected spec is unavailable")
    try:
        raw = open(output_path, "rb").read()
    except OSError as exc:
        raise CausalDiscoveryPositiveRejected(
            "causal discovery selected spec could not be read") from exc
    output = selected["output_spec"]
    if (
            output["byte_length"] != len(raw) or
            output["file_sha256"] != _sha256(raw)):
        raise CausalDiscoveryPositiveRejected(
            "causal discovery selected spec changed after the run")
    return document


def validate_result(
        document, campaign_path, *, root, result_root, repo=REPO):
    """Validate persisted bindings without treating a stored receipt as replay."""
    validate_immediate_run_output(
        document, campaign_path, root=root,
        result_root=result_root, repo=repo)
    body = document["body"]
    if body["outcome"] == "UNRESOLVED" and body["reason"] in {
            "UNSUPPORTED_CURRENT_CAUSAL_DISCOVERY_PROFILE",
            "CAUSAL_PRODUCER_NONTERMINAL"}:
        return document
    attempt_row = body["attempt"]
    selected = body["selected"]
    if attempt_row is None or body["nonterminal_attempt"] is not None:
        raise CausalDiscoveryPositiveRejected(
            "causal discovery lacks one completed attempt")
    base_directory = os.path.join(
        os.path.realpath(result_root), ATTEMPT_DIRECTORY)
    try:
        # One fully validated physical reopen defines this validation
        # transaction.  Reconstruct proposal qualifications from that same
        # immutable snapshot instead of rereading the identical archive two
        # more times; a later validate_result call still starts a fresh reopen.
        state = ATTEMPT._open_completed_attempt_state(
            base_directory, attempt_row["attempt_id"],
            attempt_row["terminal_manifest_id"])
    except (OSError, TypeError, ValueError) as exc:
        raise CausalDiscoveryPositiveRejected(
            "causal discovery attempt archive did not reopen") from exc
    terminal = ATTEMPT.loads_terminal(state["terminal_raw"])
    proposal_ids = list(state["batch_capability"].proposal_ids)
    if (
            ATTEMPT.terminal_reference(terminal) !=
                attempt_row["terminal_reference"] or
            proposal_ids != attempt_row["proposal_ids"]):
        raise CausalDiscoveryPositiveRejected(
            "causal discovery attempt summary differs from its archive")
    rows = attempt_row["verification_rows"]
    try:
        selection_indexes = ATTEMPT.BATCH_ARCHIVE._selection_indexes(
            state["batch_state"])
        reopened = tuple(
            ATTEMPT._archived_selection_from_state(
                state, proposal_id, selection_indexes=selection_indexes)
            for proposal_id in proposal_ids)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalDiscoveryPositiveRejected(
            "causal discovery archive selection could not be reconstructed") \
            from exc
    qualifications = [row[0] for row in reopened]
    references = [row[1] for row in reopened]
    archived_raw_by_id = {
        reference["artifact_id"]: archived_raw
        for _qualification, reference, archived_raw in reopened}
    if (
            len(qualifications) != len(rows) or
            len(references) != len(rows)):
        raise CausalDiscoveryPositiveRejected(
            "causal discovery batch verification accounting is incomplete")
    for row, reference, qualification in zip(
            rows, references, qualifications):
        if (
                row["proposal_reference"] != reference or
                row["selection_qualification"] != qualification):
            raise CausalDiscoveryPositiveRejected(
                "causal discovery verification row changed its archive binding")
    if body["outcome"] == "UNRESOLVED":
        return document
    output = selected["output_spec"]
    output_path = os.path.join(os.path.realpath(result_root), output["file"])
    raw = open(output_path, "rb").read()
    archived_raw = archived_raw_by_id[
        selected["proposal_reference"]["artifact_id"]]
    if (
            raw != archived_raw or output["byte_length"] != len(raw) or
            output["file_sha256"] != _sha256(raw)):
        raise CausalDiscoveryPositiveRejected(
            "causal discovery selected spec differs from its archive")
    return document


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="run or validate one causal category positive candidate")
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
            raise CausalDiscoveryPositiveRejected(
                "causal discovery result is not canonical exact JSON")
        validate_result(
            document, arguments.campaign, root=arguments.root,
            result_root=os.path.dirname(result_path), repo=arguments.repo)
    print("causal discovery positive: %s (%s)" % (
        document["result_id"], document["body"]["outcome"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
