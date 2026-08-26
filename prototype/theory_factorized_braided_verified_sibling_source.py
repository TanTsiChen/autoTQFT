"""Reopen and reverify every proved sibling under one factorized F parent.

The historical factorized discovery intentionally selected the first proved
braiding child.  Its completed braiding attempt nevertheless retained every
normal-return proposal and every local C5 receipt.  This adapter exposes that
already-frozen sibling set without rerunning the producer.  A second public
route freshly reopens the F/R attempts, reruns C4/C5 in one verifier process,
requires byte-identical qualifications and receipts, and evaluates every
proved sibling in one atomic SP2 batch.

Both returned objects are immutable and process-local.  They are source
inputs for later claim-specific C6/C7 and lane-neutral adapters, not durable
scientific results.  No solver, proposer, admission, release, writer, current
view, or product route is reachable and every exposed authority is false.
"""

from __future__ import annotations

import builtins
import hashlib
import os

import canonical_identity as CI
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_causal_survivor_identity as SURVIVOR
import solver_verifier_contract as CONTRACT
import solver_verifier_local_verification_campaign as LOCAL_CAMPAIGN
import solver_verifier_proposal_adapters as PROPOSAL
import theory_factorized_braided_source_reopen as SOURCE


SOURCE_SCHEMA = "factorized-braided-verified-sibling-source@v1-candidate"
IDENTITY_SET_SCHEMA = (
    "factorized-braided-verified-sibling-identities@v1-candidate")
_SOURCE_PREFIX = "factorized-braided-verified-sibling-source-sha256-"
_IDENTITY_PREFIX = "factorized-braided-verified-sibling-identities-sha256-"
_FALSE_AUTHORITIES = (
    "scientific_authority",
    "execution_authority",
    "category_validity_authority",
    "category_identity_authority",
    "equivalence_authority",
    "external_comparison_authority",
    "novelty_authority",
    "activation_authority",
    "admission_authority",
    "release_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "resume_authority",
    "standalone_durable_authority",
)


class FactorizedBraidedVerifiedSiblingRejected(ValueError):
    """The frozen sibling set or its exact archive joins changed."""


class FactorizedBraidedVerifiedSiblingUnavailable(RuntimeError):
    """The fresh verifier or SP2 runtime did not return normally."""


class FactorizedBraidedVerifiedSiblingDisagreement(RuntimeError):
    """Fresh C4/C5 or SP2 bytes disagreed with the frozen sibling set."""


def _build_public_api():
    rejected = FactorizedBraidedVerifiedSiblingRejected
    unavailable = FactorizedBraidedVerifiedSiblingUnavailable
    disagreement = FactorizedBraidedVerifiedSiblingDisagreement
    source_token = object()
    identity_token = object()
    issued_sources = {}
    issued_identities = {}
    public = {}
    source_contract = {}
    identity_contract = {}
    source_schema = SOURCE_SCHEMA
    identity_set_schema = IDENTITY_SET_SCHEMA
    source_prefix = _SOURCE_PREFIX
    identity_prefix = _IDENTITY_PREFIX
    false_authorities = tuple(_FALSE_AUTHORITIES)

    canonical_bytes = CI.canonical_bytes
    canonical_json = CI.canonical_json
    loads_exact_json = CI.loads_exact_json
    artifact_reference = CONTRACT.artifact_reference
    document_reference = CONTRACT.document_reference
    validate_artifact_reference = CONTRACT._validate_artifact_reference
    validate_receipt = CONTRACT.validate_verification_receipt
    source_reopen = SOURCE.reopen
    load_completed_attempt = ATTEMPT.load_completed_attempt
    completed_attempt_type = ATTEMPT.CompletedCausalCategoryAttempt
    completed_terminal_at = completed_attempt_type.terminal.fget
    terminal_reference = ATTEMPT.terminal_reference
    local_session_type = LOCAL_CAMPAIGN.LocalVerificationCampaignSession
    resolve_identity_batch = SURVIVOR.resolve_braided_survivor_identity_batch
    validate_identity_batch = SURVIVOR.validate_immediate_batch_result
    validate_identity_document = SURVIVOR._validate_document
    validate_batch_document = SURVIVOR._validate_batch_document
    load_spec = SURVIVOR._load_spec
    loads_qualification = (
        ATTEMPT.BATCH_ARCHIVE.loads_selection_qualification)
    origin_schema = PROPOSAL.ORIGIN_SCHEMA
    receipt_schema = CONTRACT.RECEIPT_SCHEMA
    selection_schema = ATTEMPT.BATCH_ARCHIVE.SELECTION_SCHEMA
    identity_schema = SURVIVOR.RESULT_SCHEMA
    batch_schema = SURVIVOR.BATCH_RESULT_SCHEMA
    braided_result_schema = SOURCE.IDENTITY.BRAIDED.SCHEMA
    source_identity_schema = SOURCE.IDENTITY.SCHEMA
    braided_directory = SOURCE.DISCOVERY._BRAIDED_DIRECTORY
    attempt_directory = SOURCE.IDENTITY.BRAIDED.ATTEMPT_DIRECTORY
    path_real = os.path.realpath
    path_join = os.path.join
    sha256 = hashlib.sha256
    open_file = builtins.open
    source_path = __file__

    with open_file(source_path, "rb") as handle:
        source_raw = handle.read()
    source_digest = sha256(source_raw).hexdigest()

    guarded = (
        (CI, "canonical_bytes", canonical_bytes),
        (CI, "canonical_json", canonical_json),
        (CI, "loads_exact_json", loads_exact_json),
        (CONTRACT, "artifact_reference", artifact_reference),
        (CONTRACT, "document_reference", document_reference),
        (CONTRACT, "_validate_artifact_reference",
         validate_artifact_reference),
        (CONTRACT, "validate_verification_receipt", validate_receipt),
        (SOURCE, "reopen", source_reopen),
        (ATTEMPT, "load_completed_attempt", load_completed_attempt),
        (ATTEMPT, "CompletedCausalCategoryAttempt", completed_attempt_type),
        (completed_attempt_type, "terminal",
         completed_attempt_type.terminal),
        (ATTEMPT, "terminal_reference", terminal_reference),
        (LOCAL_CAMPAIGN, "LocalVerificationCampaignSession",
         local_session_type),
        (SURVIVOR, "resolve_braided_survivor_identity_batch",
         resolve_identity_batch),
        (SURVIVOR, "validate_immediate_batch_result",
         validate_identity_batch),
        (SURVIVOR, "_validate_document", validate_identity_document),
        (SURVIVOR, "_validate_batch_document", validate_batch_document),
        (SURVIVOR, "_load_spec", load_spec),
        (ATTEMPT.BATCH_ARCHIVE, "loads_selection_qualification",
         loads_qualification),
        (PROPOSAL, "ORIGIN_SCHEMA", origin_schema),
        (CONTRACT, "RECEIPT_SCHEMA", receipt_schema),
        (ATTEMPT.BATCH_ARCHIVE, "SELECTION_SCHEMA", selection_schema),
        (SURVIVOR, "RESULT_SCHEMA", identity_schema),
        (SURVIVOR, "BATCH_RESULT_SCHEMA", batch_schema),
        (SOURCE.IDENTITY.BRAIDED, "SCHEMA", braided_result_schema),
        (SOURCE.IDENTITY, "SCHEMA", source_identity_schema),
        (SOURCE.DISCOVERY, "_BRAIDED_DIRECTORY", braided_directory),
        (SOURCE.IDENTITY.BRAIDED, "ATTEMPT_DIRECTORY", attempt_directory),
        (os.path, "realpath", path_real),
        (os.path, "join", path_join),
        (hashlib, "sha256", sha256),
        (builtins, "open", open_file),
    )

    def require_callpoints():
        if any(getattr(owner, name, None) is not expected
               for owner, name, expected in guarded):
            raise rejected("factorized sibling callpoints changed")
        if (
                globals().get("FactorizedBraidedVerifiedSiblingSource") is
                    not public.get("source_type") or
                globals().get(
                    "FactorizedBraidedVerifiedSiblingIdentities") is not
                    public.get("identity_type") or
                globals().get("reopen_verified_braided_siblings") is not
                    public.get("reopen") or
                globals().get("resolve_verified_sibling_identities") is not
                    public.get("resolve") or
                globals().get("validate_verified_sibling_source") is not
                    public.get("validate_source") or
                globals().get("validate_verified_sibling_identities") is not
                    public.get("validate_identities")):
            raise rejected("factorized sibling public route changed")
        if any(
                getattr(public["source_type"], name, None) is not expected
                for name, expected in source_contract.items()):
            raise rejected("factorized sibling source capability changed")
        if any(
                getattr(public["identity_type"], name, None) is not expected
                for name, expected in identity_contract.items()):
            raise rejected("factorized sibling identity capability changed")
        if (
                PROPOSAL.ORIGIN_SCHEMA != origin_schema or
                CONTRACT.RECEIPT_SCHEMA != receipt_schema or
                ATTEMPT.BATCH_ARCHIVE.SELECTION_SCHEMA != selection_schema or
                SURVIVOR.RESULT_SCHEMA != identity_schema or
                SURVIVOR.BATCH_RESULT_SCHEMA != batch_schema or
                SOURCE.IDENTITY.BRAIDED.SCHEMA != braided_result_schema or
                SOURCE.IDENTITY.SCHEMA != source_identity_schema or
                SOURCE.DISCOVERY._BRAIDED_DIRECTORY != braided_directory or
                SOURCE.IDENTITY.BRAIDED.ATTEMPT_DIRECTORY !=
                    attempt_directory):
            raise rejected("factorized sibling protocol changed")
        if (
                SOURCE_SCHEMA != source_schema or
                IDENTITY_SET_SCHEMA != identity_set_schema or
                _SOURCE_PREFIX != source_prefix or
                _IDENTITY_PREFIX != identity_prefix or
                tuple(_FALSE_AUTHORITIES) != false_authorities):
            raise rejected("factorized sibling public protocol changed")
        try:
            with open_file(source_path, "rb") as handle:
                current = handle.read()
        except OSError as exc:
            raise rejected("factorized sibling source is unavailable") from exc
        if current != source_raw or sha256(current).hexdigest() != source_digest:
            raise rejected("factorized sibling source changed after import")

    def copy_exact(value):
        try:
            return loads_exact_json(canonical_bytes(value).decode("utf-8"))
        except (TypeError, UnicodeError, ValueError) as exc:
            raise rejected("factorized sibling value is not exact JSON") \
                from exc

    def exact_assignment(reference, raw, label):
        if type(raw) is not bytes:
            raise rejected(label + " does not expose exact bytes")
        try:
            validate_artifact_reference(reference)
            expected = artifact_reference(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"])
        except (KeyError, TypeError, ValueError) as exc:
            raise rejected(label + " reference is invalid") from exc
        if reference != expected:
            raise rejected(label + " reference differs from exact bytes")
        return copy_exact(reference), raw

    def put(assignments, reference, raw, label):
        reference, raw = exact_assignment(reference, raw, label)
        artifact_id = reference["artifact_id"]
        prior = assignments.get(artifact_id)
        if prior is not None and prior != (reference, raw):
            raise rejected(label + " collided at one content address")
        assignments[artifact_id] = (reference, raw)

    def parse_assignment(assignments, reference, label):
        try:
            raw = assignments[reference["artifact_id"]][1]
            exact_assignment(reference, raw, label)
            return loads_exact_json(raw.decode("utf-8"))
        except rejected:
            raise
        except (KeyError, TypeError, UnicodeError, ValueError) as exc:
            raise rejected(label + " is absent or invalid") from exc

    def source_id(body):
        return source_prefix + sha256(canonical_bytes(body)).hexdigest()

    def identity_set_id(body):
        return identity_prefix + sha256(canonical_bytes(body)).hexdigest()

    def source_document(body):
        exact = copy_exact(body)
        document = {
            "schema": source_schema,
            "source_id": source_id(exact),
            "body": exact,
        }
        validate_source_document(document)
        return document

    def validate_source_document(document):
        try:
            if (
                    type(document) is not dict or
                    set(document) != {"schema", "source_id", "body"} or
                    document["schema"] != source_schema or
                    document["source_id"] != source_id(document["body"])):
                raise rejected("factorized sibling source envelope changed")
            body = document["body"]
            expected = {
                "source_parent_result", "source_selected_identity",
                "fusion_attempt_id", "fusion_terminal_manifest_id",
                "braiding_attempt_id", "braiding_terminal_manifest_id",
                "parent", "archived_fusion_count", "proved_fusion_count",
                "archived_child_count", "proved_sibling_count",
                "nonproved_child_count", "siblings",
                "producer_rerun", "source_result_deep_reopened",
                "completed_attempts_deep_reopened",
                "all_archived_children_accounted",
                "predecessor_selection_retained_not_privileged",
                *false_authorities,
            }
            if type(body) is not dict or set(body) != expected:
                raise rejected("factorized sibling source body changed")
            if any(body[field] is not False for field in false_authorities):
                raise rejected("factorized sibling source gained authority")
            if any(body[field] is not True for field in (
                    "source_result_deep_reopened",
                    "completed_attempts_deep_reopened",
                    "all_archived_children_accounted",
                    "predecessor_selection_retained_not_privileged")):
                raise rejected("factorized sibling source assurance changed")
            if body["producer_rerun"] is not False:
                raise rejected("factorized sibling source reran a producer")
            for field in (
                    "source_parent_result", "source_selected_identity"):
                validate_artifact_reference(body[field])
            for field in (
                    "fusion_attempt_id", "fusion_terminal_manifest_id",
                    "braiding_attempt_id", "braiding_terminal_manifest_id"):
                if type(body[field]) is not str or not body[field]:
                    raise rejected("factorized sibling attempt binding changed")
            if (
                    type(body["archived_fusion_count"]) is not int or
                    type(body["proved_fusion_count"]) is not int or
                    type(body["archived_child_count"]) is not int or
                    type(body["proved_sibling_count"]) is not int or
                    type(body["nonproved_child_count"]) is not int or
                    body["archived_fusion_count"] < 1 or
                    body["proved_fusion_count"] < 1 or
                    body["proved_fusion_count"] >
                        body["archived_fusion_count"] or
                    body["archived_child_count"] < 1 or
                    body["proved_sibling_count"] < 1 or
                    body["nonproved_child_count"] < 0 or
                    body["archived_child_count"] !=
                        body["proved_sibling_count"] +
                        body["nonproved_child_count"]):
                raise rejected("factorized sibling denominator changed")
            parent = body["parent"]
            if type(parent) is not dict or set(parent) != {
                    "verification_ordinal", "proposal", "receipt",
                    "selection_qualification", "origin_support"}:
                raise rejected("factorized sibling F parent changed")
            validate_row(parent, parent=True)
            siblings = body["siblings"]
            if (
                    type(siblings) is not list or
                    len(siblings) != body["proved_sibling_count"] or
                    [row.get("sibling_ordinal") for row in siblings] !=
                        list(range(1, len(siblings) + 1)) or
                    sum(row.get("selected_by_predecessor") is True
                        for row in siblings) != 1):
                raise rejected("factorized sibling rows changed")
            proposal_ids = []
            child_ordinals = []
            for row in siblings:
                validate_row(row, parent=False)
                proposal_ids.append(row["proposal"]["artifact_id"])
                child_ordinals.append(row["child_verification_ordinal"])
            if (
                    len(set(proposal_ids)) != len(proposal_ids) or
                    child_ordinals != sorted(child_ordinals) or
                    len(set(child_ordinals)) != len(child_ordinals)):
                raise rejected("factorized sibling ordering changed")
        except rejected:
            raise
        except (KeyError, TypeError, ValueError) as exc:
            raise rejected("factorized sibling source is malformed") from exc
        return document

    def validate_row(row, *, parent):
        expected = {
            "verification_ordinal", "proposal", "receipt",
            "selection_qualification", "origin_support"}
        if not parent:
            expected |= {
                "sibling_ordinal", "child_verification_ordinal",
                "selected_by_predecessor"}
        if type(row) is not dict or set(row) != expected:
            raise rejected("factorized sibling row fields changed")
        if type(row["verification_ordinal"]) is not int or row[
                "verification_ordinal"] < 1:
            raise rejected("factorized sibling verification ordinal changed")
        if not parent and (
                row["child_verification_ordinal"] !=
                    row["verification_ordinal"] or
                type(row["sibling_ordinal"]) is not int or
                type(row["selected_by_predecessor"]) is not bool):
            raise rejected("factorized child ordinal changed")
        for field in ("proposal", "receipt", "selection_qualification"):
            validate_artifact_reference(row[field])
        origins = row["origin_support"]
        if (
                type(origins) is not list or not origins or
                origins != sorted(origins, key=lambda value: value[
                    "artifact_id"]) or
                len({value["artifact_id"] for value in origins}) !=
                    len(origins)):
            raise rejected("factorized sibling origin support changed")
        for reference in origins:
            validate_artifact_reference(reference)

    def validate_identity_document_set(document):
        try:
            if (
                    type(document) is not dict or
                    set(document) != {"schema", "identity_set_id", "body"} or
                    document["schema"] != identity_set_schema or
                    document["identity_set_id"] != identity_set_id(
                        document["body"])):
                raise rejected("factorized sibling identity envelope changed")
            body = document["body"]
            expected = {
                "source_id", "identity_batch", "sibling_count", "rows",
                "fresh_verifier_process_count", "c4_reexecution_count",
                "c5_reexecution_count", "sp2_batch_process_count",
                "producer_rerun", "all_receipts_byte_identical",
                "all_occurrences_evaluated", "atomic_sp2_batch",
                *false_authorities,
            }
            if type(body) is not dict or set(body) != expected:
                raise rejected("factorized sibling identity body changed")
            if any(body[field] is not False for field in false_authorities):
                raise rejected("factorized sibling identities gained authority")
            if (
                    type(body["source_id"]) is not str or
                    not body["source_id"].startswith(source_prefix) or
                    type(body["sibling_count"]) is not int or
                    body["sibling_count"] < 1 or
                    body["fresh_verifier_process_count"] != 1 or
                    type(body["c4_reexecution_count"]) is not int or
                    body["c4_reexecution_count"] < 1 or
                    type(body["c5_reexecution_count"]) is not int or
                    body["c5_reexecution_count"] < body["sibling_count"] or
                    body["sp2_batch_process_count"] != 1 or
                    body["producer_rerun"] is not False or
                    body["all_receipts_byte_identical"] is not True or
                    body["all_occurrences_evaluated"] is not True or
                    body["atomic_sp2_batch"] is not True):
                raise rejected("factorized sibling identity accounting changed")
            validate_artifact_reference(body["identity_batch"])
            rows = body["rows"]
            if (
                    type(rows) is not list or
                    len(rows) != body["sibling_count"] or
                    [row.get("sibling_ordinal") for row in rows] !=
                        list(range(1, len(rows) + 1))):
                raise rejected("factorized sibling identity rows changed")
            for row in rows:
                if type(row) is not dict or set(row) != {
                        "sibling_ordinal", "proposal", "identity_result"}:
                    raise rejected(
                        "factorized sibling identity row fields changed")
                validate_artifact_reference(row["proposal"])
                validate_artifact_reference(row["identity_result"])
        except rejected:
            raise
        except (KeyError, TypeError, ValueError) as exc:
            raise rejected(
                "factorized sibling identities are malformed") from exc
        return document

    def qualification_reference(document):
        raw = canonical_bytes(document)
        return artifact_reference(
            document["qualification_id"], selection_schema, raw)

    def receipt_reference(document):
        validate_receipt(document)
        return document_reference(document)

    def proposal_and_raw(batch, reference, label):
        try:
            observed, raw = batch.proposal(reference["artifact_id"])
            if observed != reference:
                raise rejected(label + " proposal reference changed")
            exact_assignment(reference, raw, label)
            return raw
        except rejected:
            raise
        except (KeyError, TypeError, ValueError) as exc:
            raise rejected(label + " proposal is unavailable") from exc

    def same_f_parent(fusion_spec, braided_spec):
        if fusion_spec["R"]:
            raise rejected("factorized sibling F parent acquired R data")
        child_f = copy_exact(braided_spec)
        child_f["R"] = {}
        fields = (
            "schema", "indexing", "labels", "unit", "N", "F",
            "multiplicity_free", "unrecognised")
        if any(fusion_spec[field] != child_f[field] for field in fields):
            raise rejected("factorized sibling changed its exact F parent")
        if not braided_spec["R"]:
            raise rejected("factorized sibling has no braiding coordinates")

    def origin_state(source, proposal_ids, assignments):
        origin_by_proposal = {proposal_id: [] for proposal_id in proposal_ids}
        origin_documents = {}
        for reference, raw in source["origin_assignments"]:
            reference, raw = exact_assignment(
                reference, raw, "factorized proposal origin")
            try:
                document = loads_exact_json(raw.decode("utf-8"))
                if (
                        canonical_bytes(document) != raw or
                        document.get("schema") != origin_schema or
                        document.get("origin_id") != reference["artifact_id"]):
                    raise rejected("factorized proposal origin changed")
                proposal_id = document["body"]["proposal_artifact"][
                    "artifact_id"]
            except rejected:
                raise
            except (KeyError, TypeError, UnicodeError, ValueError) as exc:
                raise rejected("factorized proposal origin is invalid") from exc
            if proposal_id in origin_by_proposal:
                origin_by_proposal[proposal_id].append(reference)
                origin_documents[reference["artifact_id"]] = document
                put(assignments, reference, raw, "factorized proposal origin")
        closure = {
            reference["artifact_id"]: (reference, raw)
            for reference, raw in source["origin_closure_assignments"]}
        for proposal_id, references in origin_by_proposal.items():
            if not references:
                raise rejected(
                    "factorized sibling lacks its archived proposal origin")
            references.sort(key=lambda value: value["artifact_id"])
            for reference in references:
                document = origin_documents[reference["artifact_id"]]
                dependencies = [
                    *document["body"]["input_artifacts"],
                    *document["body"]["producer_artifacts"],
                    document["body"]["proposal_artifact"],
                ]
                for dependency in dependencies:
                    try:
                        observed, raw = closure[dependency["artifact_id"]]
                    except KeyError as exc:
                        raise rejected(
                            "factorized origin dependency is absent") from exc
                    if observed != dependency:
                        raise rejected(
                            "factorized origin dependency reference changed")
                    put(assignments, observed, raw,
                        "factorized proposal origin dependency")
        return origin_by_proposal

    def extract(discovery_directory, source_root, repo):
        try:
            source = source_reopen(
                discovery_directory, source_root, repo=repo)
            parent = source["parent"]
            parent_raw = source["parent_raw"]
            identity = source["identity"]
            identity_raw = source["identity_raw"]
            parent_body = parent["body"]
            selected = parent_body["selected"]
            fusion_summary = parent_body["fusion_attempt"]
            braiding_entry = parent_body["braiding_attempts"][
                selected["braiding_attempt_ordinal"] - 1]
            if braiding_entry["status"] != "COMPLETED":
                raise rejected("factorized sibling attempt is not complete")
            braided_summary = braiding_entry["attempt"]
            parent_ordinal = selected["parent_verification_ordinal"]
            parent_row = fusion_summary["verification_rows"][
                parent_ordinal - 1]
            if (
                    parent_row["receipt"]["body"]["outcome"] != "PROVED" or
                    braiding_entry["parent_verification_ordinal"] !=
                        parent_ordinal or
                    braiding_entry["parent_proposal_reference"] !=
                        parent_row["proposal_reference"] or
                    braiding_entry["parent_receipt_id"] !=
                        parent_row["receipt"]["receipt_id"]):
                raise rejected("factorized sibling F parent join changed")
            attempt_base = path_join(
                path_real(discovery_directory), braided_directory,
                attempt_directory)
            fusion_attempt = load_completed_attempt(
                attempt_base, fusion_summary["attempt_id"],
                fusion_summary["terminal_manifest_id"])
            braided_attempt = load_completed_attempt(
                attempt_base, braided_summary["attempt_id"],
                braided_summary["terminal_manifest_id"])
            fusion_batch = fusion_attempt.reopen_proposal_batch()
            braided_batch = braided_attempt.reopen_proposal_batch()
            if (
                    fusion_attempt.proposal_ids != tuple(sorted(
                        row["proposal_reference"]["artifact_id"]
                        for row in fusion_summary["verification_rows"])) or
                    braided_attempt.proposal_ids != tuple(sorted(
                        row["proposal_reference"]["artifact_id"]
                        for row in braided_summary["verification_rows"]))):
                raise rejected("factorized sibling attempt inventory changed")

            assignments = {}
            parent_result_reference = artifact_reference(
                parent["result_id"], braided_result_schema, parent_raw)
            source_identity_reference = artifact_reference(
                identity["result_id"], source_identity_schema, identity_raw)
            put(assignments, parent_result_reference, parent_raw,
                "factorized parent result")
            put(assignments, source_identity_reference, identity_raw,
                "factorized selected identity")
            for label, attempt in (
                    ("fusion", fusion_attempt),
                    ("braided", braided_attempt)):
                terminal = completed_terminal_at(attempt)
                terminal_raw = canonical_bytes(terminal)
                put(
                    assignments, terminal_reference(terminal), terminal_raw,
                    "factorized sibling " + label + " terminal")

            parent_reference = parent_row["proposal_reference"]
            parent_raw = proposal_and_raw(
                fusion_batch, parent_reference, "factorized F parent")
            fusion_spec = load_spec(parent_raw, "factorized sibling F parent")
            parent_receipt = parent_row["receipt"]
            parent_receipt_raw = canonical_bytes(parent_receipt)
            parent_receipt_reference = receipt_reference(parent_receipt)
            parent_qualification = parent_row["selection_qualification"]
            parent_qualification_raw = canonical_bytes(parent_qualification)
            parent_qualification_reference = qualification_reference(
                parent_qualification)
            put(assignments, parent_reference, parent_raw,
                "factorized F parent")
            put(assignments, parent_receipt_reference, parent_receipt_raw,
                "factorized F parent receipt")
            put(assignments, parent_qualification_reference,
                parent_qualification_raw,
                "factorized F parent qualification")

            proved = []
            selected_child = selected["child_verification_ordinal"]
            for child_ordinal, row in enumerate(
                    braided_summary["verification_rows"], 1):
                validate_receipt(row["receipt"])
                if row["receipt"]["body"]["outcome"] != "PROVED":
                    continue
                reference = row["proposal_reference"]
                raw = proposal_and_raw(
                    braided_batch, reference,
                    "factorized braided sibling %d" % child_ordinal)
                spec = load_spec(
                    raw, "factorized braided sibling %d" % child_ordinal)
                same_f_parent(fusion_spec, spec)
                receipt = row["receipt"]
                if receipt["body"]["parent_receipt_ids"] != [
                        parent_receipt["receipt_id"]]:
                    raise rejected(
                        "factorized sibling changed its F receipt parent")
                receipt_raw = canonical_bytes(receipt)
                receipt_ref = receipt_reference(receipt)
                qualification = row["selection_qualification"]
                qualification_raw = canonical_bytes(qualification)
                qualification_ref = qualification_reference(qualification)
                put(assignments, reference, raw,
                    "factorized braided sibling")
                put(assignments, receipt_ref, receipt_raw,
                    "factorized braided sibling receipt")
                put(assignments, qualification_ref, qualification_raw,
                    "factorized braided sibling qualification")
                proved.append({
                    "verification_ordinal": child_ordinal,
                    "child_verification_ordinal": child_ordinal,
                    "proposal": copy_exact(reference),
                    "receipt": copy_exact(receipt_ref),
                    "selection_qualification": copy_exact(qualification_ref),
                    "selected_by_predecessor": child_ordinal == selected_child,
                })
            if not proved:
                raise rejected("factorized attempt retained no proved sibling")
            proposal_ids = {
                parent_reference["artifact_id"],
                *(row["proposal"]["artifact_id"] for row in proved),
            }
            origin_by_proposal = origin_state(
                source, proposal_ids, assignments)
            parent_state = {
                "verification_ordinal": parent_ordinal,
                "proposal": copy_exact(parent_reference),
                "receipt": copy_exact(parent_receipt_reference),
                "selection_qualification": copy_exact(
                    parent_qualification_reference),
                "origin_support": copy_exact(origin_by_proposal[
                    parent_reference["artifact_id"]]),
            }
            siblings = []
            for sibling_ordinal, row in enumerate(proved, 1):
                exact = copy_exact(row)
                exact["sibling_ordinal"] = sibling_ordinal
                exact["origin_support"] = copy_exact(origin_by_proposal[
                    row["proposal"]["artifact_id"]])
                siblings.append(exact)
            body = {
                "source_parent_result": parent_result_reference,
                "source_selected_identity": source_identity_reference,
                "fusion_attempt_id": fusion_summary["attempt_id"],
                "fusion_terminal_manifest_id":
                    fusion_summary["terminal_manifest_id"],
                "braiding_attempt_id": braided_summary["attempt_id"],
                "braiding_terminal_manifest_id":
                    braided_summary["terminal_manifest_id"],
                "parent": parent_state,
                "archived_fusion_count": len(
                    fusion_summary["verification_rows"]),
                "proved_fusion_count": sum(
                    row["receipt"]["body"]["outcome"] == "PROVED"
                    for row in fusion_summary["verification_rows"]),
                "archived_child_count": len(
                    braided_summary["verification_rows"]),
                "proved_sibling_count": len(siblings),
                "nonproved_child_count": len(
                    braided_summary["verification_rows"]) - len(siblings),
                "siblings": siblings,
                "producer_rerun": False,
                "source_result_deep_reopened": True,
                "completed_attempts_deep_reopened": True,
                "all_archived_children_accounted": True,
                "predecessor_selection_retained_not_privileged": True,
                **{field: False for field in false_authorities},
            }
            document = source_document(body)
        except rejected:
            raise
        except SOURCE.FactorizedBraidedSourceRejected as exc:
            raise rejected(
                "factorized sibling source did not deeply reopen") from exc
        except (
                ATTEMPT.CausalCategoryAttemptRejected,
                SURVIVOR.CausalSurvivorIdentityRejected,
                KeyError, IndexError, OSError, TypeError, ValueError) as exc:
            raise rejected("factorized sibling source is incomplete") from exc
        ordered_assignments = tuple(
            assignments[artifact_id] for artifact_id in sorted(assignments))
        operational = {
            "attempt_base": attempt_base,
            "fusion_attempt_id": fusion_summary["attempt_id"],
            "fusion_terminal_manifest_id":
                fusion_summary["terminal_manifest_id"],
            "braiding_attempt_id": braided_summary["attempt_id"],
            "braiding_terminal_manifest_id":
                braided_summary["terminal_manifest_id"],
        }
        return document, ordered_assignments, operational

    class FactorizedBraidedVerifiedSiblingSource:
        """Immutable, process-local deep-reopen of one sibling set."""

        __slots__ = ("_source_id", "_sealed")

        def __init__(self, document, assignments, operational, *,
                     factory_token=None):
            if factory_token is not source_token:
                raise rejected("factorized sibling source lacks its factory")
            object.__setattr__(self, "_source_id", document["source_id"])
            object.__setattr__(self, "_sealed", True)
            issued_sources[self] = (
                canonical_bytes(document), tuple(
                    (canonical_bytes(reference), raw)
                    for reference, raw in assignments), dict(operational))

        def __setattr__(self, _name, _value):
            raise AttributeError("factorized sibling sources are immutable")

        def __reduce__(self):
            raise TypeError("factorized sibling sources are process-local")

        def __reduce_ex__(self, _protocol):
            raise TypeError("factorized sibling sources are process-local")

        @property
        def source_id(self):
            return self._source_id

        @property
        def sibling_count(self):
            state = issued_sources.get(self)
            if state is None:
                raise rejected("factorized sibling source is unissued")
            return loads_exact_json(state[0].decode("utf-8"))[
                "body"]["proved_sibling_count"]

        @property
        def document(self):
            state = issued_sources.get(self)
            if state is None:
                raise rejected("factorized sibling source is unissued")
            return loads_exact_json(state[0].decode("utf-8"))

        @property
        def artifact_assignments(self):
            state = issued_sources.get(self)
            if state is None:
                raise rejected("factorized sibling source is unissued")
            return tuple(
                (loads_exact_json(reference.decode("utf-8")), raw)
                for reference, raw in state[1])

        @property
        def scientific_authority(self):
            return False

        @property
        def execution_authority(self):
            return False

        @property
        def category_identity_authority(self):
            return False

        @property
        def admission_authority(self):
            return False

        @property
        def release_authority(self):
            return False

        @property
        def writer_authority(self):
            return False

        @property
        def product_authority(self):
            return False

    class FactorizedBraidedVerifiedSiblingIdentities:
        """Immutable live result of one fresh C4/C5 plus atomic SP2 batch."""

        __slots__ = ("_identity_set_id", "_source", "_sealed")

        def __init__(self, source, document, assignments, *,
                     factory_token=None):
            if factory_token is not identity_token:
                raise rejected(
                    "factorized sibling identities lack their factory")
            object.__setattr__(
                self, "_identity_set_id", document["identity_set_id"])
            object.__setattr__(self, "_source", source)
            object.__setattr__(self, "_sealed", True)
            issued_identities[self] = (
                source, canonical_bytes(document), tuple(
                    (canonical_bytes(reference), raw)
                    for reference, raw in assignments))

        def __setattr__(self, _name, _value):
            raise AttributeError("factorized sibling identities are immutable")

        def __reduce__(self):
            raise TypeError("factorized sibling identities are process-local")

        def __reduce_ex__(self, _protocol):
            raise TypeError("factorized sibling identities are process-local")

        @property
        def identity_set_id(self):
            return self._identity_set_id

        @property
        def source(self):
            return self._source

        @property
        def sibling_count(self):
            state = issued_identities.get(self)
            if state is None:
                raise rejected("factorized sibling identities are unissued")
            return loads_exact_json(state[1].decode("utf-8"))[
                "body"]["sibling_count"]

        @property
        def document(self):
            state = issued_identities.get(self)
            if state is None:
                raise rejected("factorized sibling identities are unissued")
            return loads_exact_json(state[1].decode("utf-8"))

        @property
        def artifact_assignments(self):
            state = issued_identities.get(self)
            if state is None:
                raise rejected("factorized sibling identities are unissued")
            return tuple(
                (loads_exact_json(reference.decode("utf-8")), raw)
                for reference, raw in state[2])

        @property
        def scientific_authority(self):
            return False

        @property
        def execution_authority(self):
            return False

        @property
        def category_identity_authority(self):
            return False

        @property
        def admission_authority(self):
            return False

        @property
        def release_authority(self):
            return False

        @property
        def writer_authority(self):
            return False

        @property
        def product_authority(self):
            return False

    def validate_source_capability(source):
        require_callpoints()
        if type(source) is not public["source_type"]:
            raise rejected("factorized sibling source has the wrong type")
        state = issued_sources.get(source)
        if state is None or source._sealed is not True:
            raise rejected("factorized sibling source is unissued")
        document = loads_exact_json(state[0].decode("utf-8"))
        validate_source_document(document)
        if source._source_id != document["source_id"]:
            raise rejected("factorized sibling source state changed")
        assignments = {}
        for reference_raw, raw in state[1]:
            reference = loads_exact_json(reference_raw.decode("utf-8"))
            put(assignments, reference, raw,
                "factorized sibling source assignment")
        body = document["body"]
        required = {
            body["source_parent_result"]["artifact_id"],
            body["source_selected_identity"]["artifact_id"],
            body["parent"]["proposal"]["artifact_id"],
            body["parent"]["receipt"]["artifact_id"],
            body["parent"]["selection_qualification"]["artifact_id"],
        }
        for row in body["siblings"]:
            required.update((
                row["proposal"]["artifact_id"],
                row["receipt"]["artifact_id"],
                row["selection_qualification"]["artifact_id"],
            ))
            required.update(ref["artifact_id"] for ref in row["origin_support"])
        required.update(
            ref["artifact_id"] for ref in body["parent"]["origin_support"])
        if not required.issubset(assignments):
            raise rejected("factorized sibling source assignments are missing")
        return document

    def validate_identity_capability(identities):
        require_callpoints()
        if type(identities) is not public["identity_type"]:
            raise rejected("factorized sibling identities have the wrong type")
        state = issued_identities.get(identities)
        if state is None or identities._sealed is not True:
            raise rejected("factorized sibling identities are unissued")
        source, raw, stored_assignments = state
        source_document_value = validate_source_capability(source)
        document = loads_exact_json(raw.decode("utf-8"))
        validate_identity_document_set(document)
        if (
                identities._identity_set_id != document["identity_set_id"] or
                identities._source is not source or
                document["body"]["source_id"] !=
                    source_document_value["source_id"] or
                document["body"]["c4_reexecution_count"] !=
                    source_document_value["body"][
                        "archived_fusion_count"] or
                document["body"]["c5_reexecution_count"] !=
                    source_document_value["body"][
                        "archived_child_count"] or
                document["body"]["sibling_count"] !=
                    source_document_value["body"][
                        "proved_sibling_count"] or
                [row["proposal"] for row in document["body"]["rows"]] !=
                    [row["proposal"] for row in
                     source_document_value["body"]["siblings"]]):
            raise rejected("factorized sibling identity state changed")
        assignments = {}
        for reference_raw, artifact_raw in stored_assignments:
            reference = loads_exact_json(reference_raw.decode("utf-8"))
            put(assignments, reference, artifact_raw,
                "factorized sibling identity assignment")
        batch_ref = document["body"]["identity_batch"]
        batch = parse_assignment(assignments, batch_ref,
                                 "factorized sibling SP2 batch")
        validate_batch_document(batch)
        if (
                batch["batch_id"] != batch_ref["artifact_id"] or
                batch["body"]["occurrence_ids"] != [
                    "factorized-braided-sibling-%04d" % ordinal
                    for ordinal in range(
                        1, document["body"]["sibling_count"] + 1)] or
                batch["body"]["occurrence_count"] !=
                    document["body"]["sibling_count"]):
            raise rejected("factorized sibling SP2 batch changed")
        for row, batch_row in zip(
                document["body"]["rows"],
                batch["body"]["occurrence_results"]):
            identity = parse_assignment(
                assignments, row["identity_result"],
                "factorized sibling identity result")
            validate_identity_document(identity)
            if identity != batch_row["result"]:
                raise rejected("factorized sibling identity row changed")
        return document

    def reopen(discovery_directory, source_root, *, repo=SOURCE.DISCOVERY.REPO):
        require_callpoints()
        document, assignments, operational = extract(
            discovery_directory, source_root, repo)
        return FactorizedBraidedVerifiedSiblingSource(
            document, assignments, operational, factory_token=source_token)

    def resolve(source, *, environment=None):
        require_callpoints()
        document = validate_source_capability(source)
        issued = issued_sources[source]
        operational = issued[2]
        assignments = {}
        for reference_raw, raw in issued[1]:
            reference = loads_exact_json(reference_raw.decode("utf-8"))
            put(assignments, reference, raw,
                "factorized sibling source assignment")
        body = document["body"]
        try:
            fusion_attempt = load_completed_attempt(
                operational["attempt_base"],
                operational["fusion_attempt_id"],
                operational["fusion_terminal_manifest_id"])
            braided_attempt = load_completed_attempt(
                operational["attempt_base"],
                operational["braiding_attempt_id"],
                operational["braiding_terminal_manifest_id"])
            parent_id = body["parent"]["proposal"]["artifact_id"]
            fusion_ids = tuple(sorted(fusion_attempt.proposal_ids))
            braided_ids = tuple(sorted(braided_attempt.proposal_ids))
            child_ids = tuple(
                row["proposal"]["artifact_id"] for row in body["siblings"])
            source_parent = parse_assignment(
                assignments, body["source_parent_result"],
                "factorized source parent result")
            source_fusion_rows = source_parent["body"]["fusion_attempt"][
                "verification_rows"]
            source_braiding_entries = [
                entry for entry in source_parent["body"][
                    "braiding_attempts"]
                if entry.get("status") == "COMPLETED" and
                entry.get("attempt", {}).get("attempt_id") ==
                    body["braiding_attempt_id"]]
            if len(source_braiding_entries) != 1:
                raise disagreement(
                    "factorized sibling source R attempt binding changed")
            source_braided_rows = source_braiding_entries[0]["attempt"][
                "verification_rows"]
            with local_session_type(environment=environment) as session:
                parent_results = tuple(fusion_attempt.verify_many(
                    fusion_ids, environment=environment,
                    verifier_session=session))
                if len(parent_results) != body["archived_fusion_count"]:
                    raise disagreement(
                        "factorized sibling F batch reverify count changed")
                fusion_by_id = {
                    verification.proposal_id: verification
                    for verification in parent_results}
                if set(fusion_by_id) != set(fusion_ids):
                    raise disagreement(
                        "factorized sibling F batch inventory changed")
                parent = fusion_by_id[parent_id]
                # Selection qualifications are batch-contextual.  Reproduce
                # the complete original F batch before allowing its selected
                # parent to authorize any dependent C5 replay.
                if len(source_fusion_rows) != len(parent_results):
                    raise disagreement(
                        "factorized sibling source F denominator changed")
                for source_row in source_fusion_rows:
                    proposal_id = source_row[
                        "proposal_reference"]["artifact_id"]
                    fresh = fusion_by_id.get(proposal_id)
                    if fresh is None or (
                            fresh.receipt != source_row["receipt"] or
                            fresh.qualification !=
                                source_row["selection_qualification"]):
                        raise disagreement(
                            "factorized sibling F reverify bytes changed")
                children = tuple(braided_attempt.verify_many(
                    braided_ids, parent_verification=parent,
                    environment=environment, verifier_session=session))
                if len(children) != body["archived_child_count"]:
                    raise disagreement(
                        "factorized sibling R reverify count changed")
            expected_parent_receipt = parse_assignment(
                assignments, body["parent"]["receipt"],
                "factorized parent receipt")
            expected_parent_qualification = parse_assignment(
                assignments, body["parent"]["selection_qualification"],
                "factorized parent qualification")
            if (
                    parent.proposal_id != parent_id or
                    parent.receipt != expected_parent_receipt or
                    parent.qualification != expected_parent_qualification):
                raise disagreement(
                    "factorized sibling F reverify bytes changed")
            children_by_id = {child.proposal_id: child for child in children}
            if set(children_by_id) != set(braided_ids):
                raise disagreement(
                    "factorized sibling R reverify inventory changed")
            if len(source_braided_rows) != len(children):
                raise disagreement(
                    "factorized sibling source R denominator changed")
            for source_row in source_braided_rows:
                proposal_id = source_row["proposal_reference"]["artifact_id"]
                fresh = children_by_id.get(proposal_id)
                if fresh is None or (
                        fresh.receipt != source_row["receipt"] or
                        fresh.qualification !=
                            source_row["selection_qualification"]):
                    raise disagreement(
                        "factorized sibling R reverify bytes changed")
            ordered_children = []
            for row in body["siblings"]:
                child = children_by_id[row["proposal"]["artifact_id"]]
                expected_receipt = parse_assignment(
                    assignments, row["receipt"],
                    "factorized sibling receipt")
                expected_qualification = parse_assignment(
                    assignments, row["selection_qualification"],
                    "factorized sibling qualification")
                if (
                        child.receipt != expected_receipt or
                        child.qualification != expected_qualification):
                    raise disagreement(
                        "factorized sibling R reverify bytes changed")
                ordered_children.append(child)
            occurrences = [{
                "occurrence_id": "factorized-braided-sibling-%04d" %
                    ordinal,
                "fusion_verification": parent,
                "braided_verification": child,
            } for ordinal, child in enumerate(ordered_children, 1)]
            handle = resolve_identity_batch(
                occurrences, environment=environment)
            batch = validate_identity_batch(handle)
            if (
                    batch["body"]["occurrence_ids"] != [
                        row["occurrence_id"] for row in occurrences] or
                    batch["body"]["occurrence_count"] != len(occurrences) or
                    batch["body"]["kernel_process_launch_count"] != 1 or
                    batch["body"]["braided_identity_evaluation_count"] !=
                        len(occurrences) or
                    batch["body"]["c4_execution_count"] != 0 or
                    batch["body"]["c5_execution_count"] != 0 or
                    batch["body"]["all_occurrences_evaluated"] is not True or
                    batch["body"]["atomic_full_batch_result"] is not True):
                raise disagreement(
                    "factorized sibling SP2 accounting changed")
        except (rejected, disagreement):
            raise
        except (
                LOCAL_CAMPAIGN.LocalVerificationCampaignUnavailable,
                SURVIVOR.CausalSurvivorIdentityUnavailable) as exc:
            raise unavailable(
                "factorized sibling verifier or SP2 is unavailable") from exc
        except SURVIVOR.CausalSurvivorIdentityDisagreement as exc:
            raise disagreement(
                "factorized sibling SP2 components disagree") from exc
        except (
                ATTEMPT.CausalCategoryAttemptRejected,
                SURVIVOR.CausalSurvivorIdentityRejected,
                KeyError, TypeError, ValueError) as exc:
            raise rejected(
                "factorized sibling identity execution was rejected") from exc

        batch_raw = canonical_bytes(batch)
        batch_reference = artifact_reference(
            batch["batch_id"], batch_schema, batch_raw)
        put(assignments, batch_reference, batch_raw,
            "factorized sibling SP2 batch")
        rows = []
        for ordinal, (source_row, batch_row) in enumerate(zip(
                body["siblings"], batch["body"]["occurrence_results"]), 1):
            identity = batch_row["result"]
            validate_identity_document(identity)
            identity_body = identity["body"]
            if (
                    identity_body["fusion_archive_binding"]["presentation"] !=
                        body["parent"]["proposal"] or
                    identity_body["fusion_archive_binding"]["receipt"] !=
                        body["parent"]["receipt"] or
                    identity_body["fusion_archive_binding"][
                        "selection_qualification"] !=
                        body["parent"]["selection_qualification"] or
                    identity_body["braided_archive_binding"]["presentation"] !=
                        source_row["proposal"] or
                    identity_body["braided_archive_binding"]["receipt"] !=
                        source_row["receipt"] or
                    identity_body["braided_archive_binding"][
                        "selection_qualification"] !=
                        source_row["selection_qualification"]):
                raise disagreement(
                    "factorized sibling SP2 archive binding changed")
            identity_raw = canonical_bytes(identity)
            identity_reference = artifact_reference(
                identity["result_id"], identity_schema, identity_raw)
            put(assignments, identity_reference, identity_raw,
                "factorized sibling identity result")
            rows.append({
                "sibling_ordinal": ordinal,
                "proposal": copy_exact(source_row["proposal"]),
                "identity_result": identity_reference,
            })
        identity_body = {
            "source_id": document["source_id"],
            "identity_batch": batch_reference,
            "sibling_count": len(rows),
            "rows": rows,
            "fresh_verifier_process_count": 1,
            "c4_reexecution_count": body["archived_fusion_count"],
            "c5_reexecution_count": body["archived_child_count"],
            "sp2_batch_process_count": 1,
            "producer_rerun": False,
            "all_receipts_byte_identical": True,
            "all_occurrences_evaluated": True,
            "atomic_sp2_batch": True,
            **{field: False for field in false_authorities},
        }
        identity_document = {
            "schema": identity_set_schema,
            "identity_set_id": identity_set_id(identity_body),
            "body": identity_body,
        }
        validate_identity_document_set(identity_document)
        result = FactorizedBraidedVerifiedSiblingIdentities(
            source, identity_document,
            tuple(assignments[key] for key in sorted(assignments)),
            factory_token=identity_token)
        validate_identity_capability(result)
        return result

    def bind(source_type, identity_type, reopen_function, resolve_function,
             validate_source_function, validate_identity_function):
        if public:
            raise rejected("factorized sibling route was bound twice")
        public.update({
            "source_type": source_type,
            "identity_type": identity_type,
            "reopen": reopen_function,
            "resolve": resolve_function,
            "validate_source": validate_source_function,
            "validate_identities": validate_identity_function,
        })
        for name in (
                "__init__", "__setattr__", "__reduce__", "__reduce_ex__",
                "source_id", "sibling_count", "document",
                "artifact_assignments", "scientific_authority",
                "execution_authority", "category_identity_authority",
                "admission_authority", "release_authority",
                "writer_authority", "product_authority"):
            source_contract[name] = getattr(source_type, name)
        for name in (
                "__init__", "__setattr__", "__reduce__", "__reduce_ex__",
                "identity_set_id", "source", "sibling_count", "document",
                "artifact_assignments", "scientific_authority",
                "execution_authority", "category_identity_authority",
                "admission_authority", "release_authority",
                "writer_authority", "product_authority"):
            identity_contract[name] = getattr(identity_type, name)

    bind(
        FactorizedBraidedVerifiedSiblingSource,
        FactorizedBraidedVerifiedSiblingIdentities,
        reopen, resolve, validate_source_capability,
        validate_identity_capability)
    return (
        FactorizedBraidedVerifiedSiblingSource,
        FactorizedBraidedVerifiedSiblingIdentities,
        reopen,
        resolve,
        validate_source_capability,
        validate_identity_capability,
    )


(
    FactorizedBraidedVerifiedSiblingSource,
    FactorizedBraidedVerifiedSiblingIdentities,
    reopen_verified_braided_siblings,
    resolve_verified_sibling_identities,
    validate_verified_sibling_source,
    validate_verified_sibling_identities,
) = _build_public_api()
del _build_public_api
