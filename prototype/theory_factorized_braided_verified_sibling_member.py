#!/usr/bin/env python3
"""Assure the unselected factorized braided sibling as a common member.

The predecessor sibling source proves that one rank-two fusion parent has two
distinct archived braided children which both pass the ordinary C4/C5 gate.
Its identity successor freshly replays the complete archived batches and runs
one atomic SP2 batch over both children.  This module consumes that sealed,
process-local capability and treats predecessor selection as historical only:
the unique unselected sibling receives one fresh independent two-path C6
execution and complete independent C7 replays at F and R before the existing
lane-neutral member builder is called.

No producer is rerun and nothing is durably published.  The returned
capability and every serialized observation remain authority-free.  Admission,
cross-lane equivalence, novelty, release, current-view, writer, and product
actions belong to later consumers.
"""

from __future__ import annotations

import builtins
import hashlib
import os

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_fr_independent_c7 as C7
import atlas_n_primary_artifact as N_ARTIFACT
import atlas_r_primary_artifact as R_ARTIFACT
import canonical_identity as CI
import category_l0_exact_independent_c6_archive_core_candidate as C6
import solver_verifier_causal_survivor_identity as SURVIVOR
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_verified_category as COMMON
import theory_factorized_braided_verified_sibling_source as SIBLING


MEMBER_SET_SCHEMA = (
    "theory-factorized-braided-verified-sibling-member-set@v1-candidate")
C6_ASSURANCE_SCHEMA = (
    "theory-factorized-braided-verified-sibling-c6-assurance@v1-candidate")
C7_ASSURANCE_SCHEMA = (
    "theory-factorized-braided-verified-sibling-c7-assurance@v1-candidate")

_MEMBER_SET_PREFIX = (
    "theory-factorized-braided-verified-sibling-member-set-sha256-")
_C6_ASSURANCE_PREFIX = (
    "theory-factorized-braided-verified-sibling-c6-assurance-sha256-")
_C7_ASSURANCE_PREFIX = (
    "theory-factorized-braided-verified-sibling-c7-assurance-sha256-")
_C7_F_PREFIX = (
    "theory-factorized-braided-verified-sibling-c7-f-sha256-")
_C7_R_PREFIX = (
    "theory-factorized-braided-verified-sibling-c7-r-sha256-")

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
    "standalone_authority",
)


class FactorizedBraidedVerifiedSiblingMemberRejected(ValueError):
    """The sibling, independent assurance, or member join changed."""


class FactorizedBraidedVerifiedSiblingMemberUnavailable(RuntimeError):
    """A fresh independent C6 or C7 process did not return normally."""


def _build_public_api():
    rejected = FactorizedBraidedVerifiedSiblingMemberRejected
    unavailable = FactorizedBraidedVerifiedSiblingMemberUnavailable
    token = object()
    issued = {}
    public = {}
    capability_contract = {}

    canonical_bytes = CI.canonical_bytes
    canonical_json = CI.canonical_json
    loads_exact_json = CI.loads_exact_json
    artifact_reference = CONTRACT.artifact_reference
    validate_artifact_reference = CONTRACT._validate_artifact_reference
    validate_receipt = CONTRACT.validate_verification_receipt
    validate_sibling_identities = SIBLING.validate_verified_sibling_identities
    identity_type = SIBLING.FactorizedBraidedVerifiedSiblingIdentities
    identity_document_at = identity_type.document.fget
    identity_assignments_at = identity_type.artifact_assignments.fget
    identity_source_at = identity_type.source.fget
    source_type = SIBLING.FactorizedBraidedVerifiedSiblingSource
    source_document_at = source_type.document.fget
    execute_primary_pair = C6.execute_primary_pair
    replay_category_identity = C7.replay_category_identity
    validate_survivor_identity = SURVIVOR._validate_document
    validate_logical_n = N_ARTIFACT.validate_logical_presentation_identity
    validate_logical_f = F_ARTIFACT.validate_logical_presentation_identity
    validate_logical_r = R_ARTIFACT.validate_logical_presentation_identity
    build_member = COMMON.build_braided_member_candidate
    validate_member = COMMON.validate_member
    validate_member_with_artifacts = COMMON.validate_member_with_artifacts
    member_reference = COMMON.member_reference
    receipt_schema = CONTRACT.RECEIPT_SCHEMA
    survivor_schema = SURVIVOR.RESULT_SCHEMA
    c7_schema = C7.MATH_SCHEMA
    sibling_source_schema = SIBLING.SOURCE_SCHEMA
    sibling_identity_schema = SIBLING.IDENTITY_SET_SCHEMA
    member_schema = COMMON.SCHEMA
    logical_n_schema = N_ARTIFACT.LOGICAL_SCHEMA
    logical_f_schema = F_ARTIFACT.LOGICAL_SCHEMA
    logical_r_schema = R_ARTIFACT.LOGICAL_SCHEMA
    identity_collision = CI.IdentityCollisionError
    c6_rejected = C6.ExactIndependentC6ArchiveCoreRejected
    c6_unavailable = C6.ExactIndependentC6ArchiveCoreUnavailable
    c7_rejected = C7.IndependentC7Rejected
    c7_unavailable = C7.IndependentC7Unavailable
    c7_disagreement = C7.IndependentC7Disagreement
    environment_store = os.environ
    source_path = __file__
    open_file = builtins.open
    sha256 = hashlib.sha256

    with open_file(source_path, "rb") as handle:
        source_raw = handle.read()
    source_digest = sha256(source_raw).hexdigest()

    guarded = (
        (CI, "canonical_bytes", canonical_bytes),
        (CI, "canonical_json", canonical_json),
        (CI, "loads_exact_json", loads_exact_json),
        (CONTRACT, "artifact_reference", artifact_reference),
        (CONTRACT, "_validate_artifact_reference",
         validate_artifact_reference),
        (CONTRACT, "validate_verification_receipt", validate_receipt),
        (SIBLING, "validate_verified_sibling_identities",
         validate_sibling_identities),
        (SIBLING, "FactorizedBraidedVerifiedSiblingIdentities",
         identity_type),
        (SIBLING, "FactorizedBraidedVerifiedSiblingSource", source_type),
        (C6, "execute_primary_pair", execute_primary_pair),
        (C7, "replay_category_identity", replay_category_identity),
        (SURVIVOR, "_validate_document", validate_survivor_identity),
        (N_ARTIFACT, "validate_logical_presentation_identity",
         validate_logical_n),
        (F_ARTIFACT, "validate_logical_presentation_identity",
         validate_logical_f),
        (R_ARTIFACT, "validate_logical_presentation_identity",
         validate_logical_r),
        (COMMON, "build_braided_member_candidate", build_member),
        (COMMON, "validate_member", validate_member),
        (COMMON, "validate_member_with_artifacts",
         validate_member_with_artifacts),
        (COMMON, "member_reference", member_reference),
        (CONTRACT, "RECEIPT_SCHEMA", receipt_schema),
        (SURVIVOR, "RESULT_SCHEMA", survivor_schema),
        (C7, "MATH_SCHEMA", c7_schema),
        (SIBLING, "SOURCE_SCHEMA", sibling_source_schema),
        (SIBLING, "IDENTITY_SET_SCHEMA", sibling_identity_schema),
        (COMMON, "SCHEMA", member_schema),
        (N_ARTIFACT, "LOGICAL_SCHEMA", logical_n_schema),
        (F_ARTIFACT, "LOGICAL_SCHEMA", logical_f_schema),
        (R_ARTIFACT, "LOGICAL_SCHEMA", logical_r_schema),
        (CI, "IdentityCollisionError", identity_collision),
        (C6, "ExactIndependentC6ArchiveCoreRejected", c6_rejected),
        (C6, "ExactIndependentC6ArchiveCoreUnavailable", c6_unavailable),
        (C7, "IndependentC7Rejected", c7_rejected),
        (C7, "IndependentC7Unavailable", c7_unavailable),
        (C7, "IndependentC7Disagreement", c7_disagreement),
        (os, "environ", environment_store),
        (identity_type, "document", identity_type.document),
        (identity_type, "artifact_assignments",
         identity_type.artifact_assignments),
        (identity_type, "source", identity_type.source),
        (source_type, "document", source_type.document),
        (builtins, "open", open_file),
        (hashlib, "sha256", sha256),
    )

    false_authorities = tuple(_FALSE_AUTHORITIES)
    protocols = (
        MEMBER_SET_SCHEMA, C6_ASSURANCE_SCHEMA, C7_ASSURANCE_SCHEMA,
        _MEMBER_SET_PREFIX, _C6_ASSURANCE_PREFIX, _C7_ASSURANCE_PREFIX,
        _C7_F_PREFIX, _C7_R_PREFIX,
    )

    def fail(message):
        raise rejected(message)

    def require_callpoints():
        if any(getattr(owner, name, None) is not expected
               for owner, name, expected in guarded):
            fail("factorized sibling member callpoints changed")
        if (
                globals().get("FactorizedBraidedVerifiedSiblingMember") is
                    not public.get("type") or
                globals().get("build_verified_unselected_sibling_member") is
                    not public.get("build") or
                globals().get("validate_verified_unselected_sibling_member")
                    is not public.get("validate")):
            fail("factorized sibling member public route changed")
        if any(
                getattr(public["type"], name, None) is not expected
                for name, expected in capability_contract.items()):
            fail("factorized sibling member capability changed")
        if (
                protocols != (
                    MEMBER_SET_SCHEMA, C6_ASSURANCE_SCHEMA,
                    C7_ASSURANCE_SCHEMA, _MEMBER_SET_PREFIX,
                    _C6_ASSURANCE_PREFIX, _C7_ASSURANCE_PREFIX,
                    _C7_F_PREFIX, _C7_R_PREFIX) or
                tuple(_FALSE_AUTHORITIES) != false_authorities or
                CONTRACT.RECEIPT_SCHEMA != receipt_schema or
                SURVIVOR.RESULT_SCHEMA != survivor_schema or
                C7.MATH_SCHEMA != c7_schema or
                SIBLING.SOURCE_SCHEMA != sibling_source_schema or
                SIBLING.IDENTITY_SET_SCHEMA != sibling_identity_schema or
                COMMON.SCHEMA != member_schema or
                N_ARTIFACT.LOGICAL_SCHEMA != logical_n_schema or
                F_ARTIFACT.LOGICAL_SCHEMA != logical_f_schema or
                R_ARTIFACT.LOGICAL_SCHEMA != logical_r_schema):
            fail("factorized sibling member protocol changed")
        try:
            with open_file(source_path, "rb") as handle:
                current = handle.read()
        except OSError as exc:
            raise rejected(
                "factorized sibling member source is unavailable") from exc
        if current != source_raw or sha256(current).hexdigest() != source_digest:
            fail("factorized sibling member source changed after import")

    def copy_exact(value):
        try:
            return loads_exact_json(canonical_json(value))
        except (TypeError, UnicodeError, ValueError) as exc:
            raise rejected(
                "factorized sibling member value is not exact JSON") from exc

    def content_id(prefix, body):
        return prefix + sha256(canonical_bytes(body)).hexdigest()

    def exact_assignment(reference, raw, label):
        if type(raw) is not bytes:
            fail(label + " is not exact bytes")
        try:
            validate_artifact_reference(reference)
            expected = artifact_reference(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"])
        except (KeyError, TypeError, ValueError) as exc:
            raise rejected(label + " has an invalid reference") from exc
        if expected != reference:
            fail(label + " reference differs from exact bytes")
        return copy_exact(reference), raw

    def put(store, reference, raw, label):
        exact_reference, exact_raw = exact_assignment(
            reference, raw, label)
        artifact_id = exact_reference["artifact_id"]
        value = (exact_reference, exact_raw)
        prior = store.get(artifact_id)
        if prior is not None and prior != value:
            raise identity_collision(
                "factorized sibling member artifact address collided")
        store[artifact_id] = value

    def parse_assignment(store, reference, label):
        try:
            stored_reference, raw = store[reference["artifact_id"]]
        except (KeyError, TypeError) as exc:
            raise rejected(label + " bytes are absent") from exc
        if stored_reference != reference:
            fail(label + " reference changed")
        try:
            document = loads_exact_json(raw.decode("utf-8"))
        except (UnicodeError, TypeError, ValueError) as exc:
            raise rejected(label + " is not exact JSON") from exc
        if canonical_bytes(document) != raw:
            fail(label + " is not canonical exact JSON")
        return document

    def document_reference(document, id_field, schema):
        raw = canonical_bytes(document)
        return artifact_reference(document[id_field], schema, raw), raw

    def logical_reference(document, schema):
        raw = canonical_bytes(document)
        return artifact_reference(document["id"], schema, raw), raw

    def artifact_index(store, excluded=()):
        omitted = set(excluded)
        return sorted(
            [copy_exact(reference) for artifact_id, (reference, _raw)
             in store.items() if artifact_id not in omitted],
            key=lambda row: row["artifact_id"])

    def validate_authorities(body):
        if any(body.get(field) is not False for field in false_authorities):
            fail("factorized sibling member gained authority")

    def root_document(schema, prefix, body, id_field):
        exact = copy_exact(body)
        document = {
            "schema": schema,
            id_field: content_id(prefix, exact),
            "body": exact,
        }
        validate_root_document(document, schema, prefix, id_field)
        return document

    def validate_root_document(document, schema, prefix, id_field):
        if (
                type(document) is not dict or
                set(document) != {"schema", id_field, "body"} or
                document["schema"] != schema or
                document[id_field] != content_id(prefix, document["body"])):
            fail("factorized sibling member assurance envelope changed")
        body = document["body"]
        if type(body) is not dict:
            fail("factorized sibling member assurance body changed")
        validate_authorities(body)
        index = body.get("artifact_index")
        if (
                type(index) is not list or
                index != sorted(index, key=lambda row: row["artifact_id"]) or
                len({row["artifact_id"] for row in index}) != len(index)):
            fail("factorized sibling member assurance index changed")
        for reference in index:
            validate_artifact_reference(reference)
        return document

    def c7_reference(document, prefix):
        raw = canonical_bytes(document)
        return artifact_reference(
            prefix + sha256(raw).hexdigest(), c7_schema, raw), raw

    def validate_c7_replay(document, logical, primary, fusion_parent, level):
        if (
                type(document) is not dict or
                set(document) != {"schema", "body"} or
                document["schema"] != c7_schema):
            fail("factorized sibling independent C7 envelope changed")
        body = document["body"]
        if (
                body.get("level") != level or
                body.get("logical_presentation") != logical or
                body.get("primary_semantic_subject") != primary or
                body.get("independent_semantic_subject") != primary or
                body.get("independent_fusion_parent") != fusion_parent or
                body.get("complete_minimizer_fibre") is not True or
                body.get("complete_sp2_envelope_agreement") is not True or
                body.get("category_algebra_recomputed") is not False or
                body.get("unknown_coordinates_selected") is not False or
                body.get("solver_invoked") is not False or
                body.get("admission_authority") is not False or
                body.get("released_authority") is not False or
                body.get("writer_authority") is not False or
                body.get("product_authority") is not False):
            fail("factorized sibling independent C7 replay changed scope")
        return document

    def validate_c6_execution(execution, pair, artifacts):
        if (
                type(execution) is not dict or
                execution.get("pair", {}).get("fusion", {}).get(
                    "subject") != pair["fusion_subject"] or
                execution.get("pair", {}).get("braided", {}).get(
                    "subject") != pair["braided_subject"] or
                execution["pair"]["braided"]["parent_fusion_subject"] !=
                    pair["fusion_subject"] or
                execution["pair"]["fusion"]["primary_receipt"] !=
                    pair["fusion_receipt_reference"] or
                execution["pair"]["braided"]["primary_receipt"] !=
                    pair["braided_receipt_reference"] or
                execution["pair"]["fusion"]["outcome"] != "PROVED" or
                execution["pair"]["braided"]["outcome"] != "PROVED" or
                execution["kernel"]["fusion_execution_count"] != 1 or
                execution["kernel"]["braided_kernel_execution_count"] != 1):
            fail("factorized sibling independent C6 execution changed")
        for level in ("fusion", "braided"):
            path = execution["pair"][level]
            receipt_fields = (
                ("primary_receipt", "primary"),
                ("independent_receipt", "independent"),
                ("assurance_receipt", "assurance"),
            )
            for field, label in receipt_fields:
                receipt = parse_assignment(
                    artifacts, path[field],
                    "factorized sibling C6 " + level + " " + label)
                validate_receipt(receipt)
                if (
                        receipt["body"]["outcome"] != "PROVED" or
                        receipt["body"]["subject"] != path["subject"]):
                    fail("factorized sibling C6 receipt changed outcome")
        return execution

    def source_state(identities):
        validate_sibling_identities(identities)
        identity_document = identity_document_at(identities)
        source = identity_source_at(identities)
        source_document = source_document_at(source)
        assignments = {}
        for reference, raw in identity_assignments_at(identities):
            put(assignments, reference, raw,
                "factorized sibling identity assignment")
        identity_reference, identity_raw = document_reference(
            identity_document, "identity_set_id", sibling_identity_schema)
        source_reference, source_raw_value = document_reference(
            source_document, "source_id", sibling_source_schema)
        put(assignments, identity_reference, identity_raw,
            "factorized sibling identity set")
        put(assignments, source_reference, source_raw_value,
            "factorized sibling source set")
        source_rows = source_document["body"]["siblings"]
        identity_rows = identity_document["body"]["rows"]
        if (
                len(source_rows) != 2 or len(identity_rows) != 2 or
                [row["proposal"] for row in source_rows] !=
                    [row["proposal"] for row in identity_rows]):
            fail("factorized sibling member expects the exact two-row source")
        unselected = [
            (source_row, identity_row)
            for source_row, identity_row in zip(source_rows, identity_rows)
            if source_row["selected_by_predecessor"] is False]
        if (
                sum(row["selected_by_predecessor"] is True
                    for row in source_rows) != 1 or
                len(unselected) != 1):
            fail("factorized sibling selection boundary changed")
        source_row, identity_row = unselected[0]
        if (
                source_row["sibling_ordinal"] != 2 or
                identity_row["sibling_ordinal"] != 2):
            fail("factorized unselected sibling ordinal changed")
        identity_result = parse_assignment(
            assignments, identity_row["identity_result"],
            "factorized sibling identity result")
        validate_survivor_identity(identity_result)
        identity_body = identity_result["body"]
        parent = source_document["body"]["parent"]
        if (
                identity_body["fusion_archive_binding"]["presentation"] !=
                    parent["proposal"] or
                identity_body["fusion_archive_binding"]["receipt"] !=
                    parent["receipt"] or
                identity_body["braided_archive_binding"]["presentation"] !=
                    source_row["proposal"] or
                identity_body["braided_archive_binding"]["receipt"] !=
                    source_row["receipt"]):
            fail("factorized sibling identity archive join changed")
        return {
            "identity_document": identity_document,
            "identity_reference": identity_reference,
            "source_document": source_document,
            "source_reference": source_reference,
            "source_row": source_row,
            "identity_row": identity_row,
            "identity_result": identity_result,
            "identity_result_reference": identity_row["identity_result"],
            "parent": parent,
            "assignments": assignments,
        }

    def build_c6(state, environment):
        assignments = state["assignments"]
        parent = state["parent"]
        sibling = state["source_row"]
        fusion_receipt = parse_assignment(
            assignments, parent["receipt"],
            "factorized sibling primary F receipt")
        braided_receipt = parse_assignment(
            assignments, sibling["receipt"],
            "factorized sibling primary R receipt")
        pair = {
            "fusion_subject": parent["proposal"],
            "fusion_subject_raw": assignments[
                parent["proposal"]["artifact_id"]][1],
            "fusion_receipt": fusion_receipt,
            "fusion_receipt_raw": assignments[
                parent["receipt"]["artifact_id"]][1],
            "fusion_receipt_reference": parent["receipt"],
            "braided_subject": sibling["proposal"],
            "braided_subject_raw": assignments[
                sibling["proposal"]["artifact_id"]][1],
            "braided_receipt": braided_receipt,
            "braided_receipt_raw": assignments[
                sibling["receipt"]["artifact_id"]][1],
            "braided_receipt_reference": sibling["receipt"],
        }
        try:
            execution = execute_primary_pair(
                state["identity_document"]["identity_set_id"],
                sibling_identity_schema,
                assignments[state["identity_reference"]["artifact_id"]][1],
                pair, environment)
        except c6_unavailable as exc:
            raise unavailable(
                "factorized sibling independent C6 is unavailable") from exc
        except c6_rejected as exc:
            raise rejected(
                "factorized sibling independent C6 was rejected") from exc
        c6_artifacts = dict(execution["artifacts"])
        put(c6_artifacts, state["identity_result_reference"],
            assignments[state["identity_result_reference"]["artifact_id"]][1],
            "factorized sibling C6 identity result")
        validate_c6_execution(execution, pair, c6_artifacts)
        body = {
            "source_identity_set": state["identity_reference"],
            "source_identity_result": state["identity_result_reference"],
            "sibling_ordinal": 2,
            "independent_implementation": execution[
                "implementation_reference"],
            "join_implementation": execution[
                "join_implementation_reference"],
            "runtime_contract": execution["runtime_reference"],
            "kernel_input": execution["input_state"]["reference"],
            "kernel_result": execution["kernel_reference"],
            "paths": execution["pair"],
            "artifact_index": artifact_index(c6_artifacts),
            "fusion_execution_count": 1,
            "braided_execution_count": 1,
            "all_primary_independent_assurance_receipts_proved": True,
            "producer_rerun": False,
            **{field: False for field in false_authorities},
        }
        root = root_document(
            C6_ASSURANCE_SCHEMA, _C6_ASSURANCE_PREFIX, body,
            "assurance_id")
        reference, raw = document_reference(
            root, "assurance_id", C6_ASSURANCE_SCHEMA)
        put(c6_artifacts, reference, raw,
            "factorized sibling C6 assurance root")
        return execution, root, reference, c6_artifacts

    def build_c7(state, environment):
        identity_body = state["identity_result"]["body"]
        logical_f = identity_body["logical_f"]
        logical_r = identity_body["logical_r"]
        fusion_subject = identity_body["fusion_semantic_parent"]
        braided_subject = identity_body["semantic_subject"]
        try:
            fusion_replay = replay_category_identity(
                logical_f, fusion_subject, level="F",
                julia_bin=environment.get("JULIA_BIN"),
                julia_project=environment.get("JULIA_VERIFY_PROJECT"))
            braided_replay = replay_category_identity(
                logical_r, braided_subject, level="R",
                julia_bin=environment.get("JULIA_BIN"),
                julia_project=environment.get("JULIA_VERIFY_PROJECT"))
        except c7_disagreement as exc:
            raise rejected(
                "factorized sibling independent C7 disagreed") from exc
        except c7_rejected as exc:
            raise rejected(
                "factorized sibling independent C7 was rejected") from exc
        except (c7_unavailable, OSError, RuntimeError) as exc:
            raise unavailable(
                "factorized sibling independent C7 is unavailable") from exc
        validate_c7_replay(
            fusion_replay, logical_f, fusion_subject, fusion_subject, "F")
        validate_c7_replay(
            braided_replay, logical_r, braided_subject, fusion_subject, "R")
        artifacts = {}
        fusion_reference, fusion_raw = c7_reference(
            fusion_replay, _C7_F_PREFIX)
        braided_reference, braided_raw = c7_reference(
            braided_replay, _C7_R_PREFIX)
        put(artifacts, fusion_reference, fusion_raw,
            "factorized sibling C7 F replay")
        put(artifacts, braided_reference, braided_raw,
            "factorized sibling C7 R replay")
        put(artifacts, state["identity_reference"],
            state["assignments"][state["identity_reference"][
                "artifact_id"]][1],
            "factorized sibling C7 identity set")
        put(artifacts, state["identity_result_reference"],
            state["assignments"][state["identity_result_reference"][
                "artifact_id"]][1],
            "factorized sibling C7 identity result")
        logical_references = []
        for logical, schema, label in (
                (identity_body["logical_n"], logical_n_schema, "N"),
                (logical_f, logical_f_schema, "F"),
                (logical_r, logical_r_schema, "R")):
            reference, raw = logical_reference(logical, schema)
            put(artifacts, reference, raw,
                "factorized sibling logical " + label)
            logical_references.append(reference)
        body = {
            "source_identity_set": state["identity_reference"],
            "source_identity_result": state["identity_result_reference"],
            "sibling_ordinal": 2,
            "logical_n": logical_references[0],
            "logical_f": logical_references[1],
            "logical_r": logical_references[2],
            "fusion_primary_sp2": fusion_subject,
            "braided_primary_sp2": braided_subject,
            "fusion_replay": fusion_reference,
            "braided_replay": braided_reference,
            "artifact_index": artifact_index(artifacts),
            "fresh_fusion_replay_count": 1,
            "fresh_braided_replay_count": 1,
            "complete_sp2_envelope_agreement": True,
            "category_algebra_recomputed": False,
            **{field: False for field in false_authorities},
        }
        root = root_document(
            C7_ASSURANCE_SCHEMA, _C7_ASSURANCE_PREFIX, body,
            "assurance_id")
        reference, raw = document_reference(
            root, "assurance_id", C7_ASSURANCE_SCHEMA)
        put(artifacts, reference, raw,
            "factorized sibling C7 assurance root")
        return root, reference, artifacts

    def merge_assignments(target, source, label):
        values = source.values() if type(source) is dict else source
        for ordinal, assignment in enumerate(values, 1):
            if (
                    not isinstance(assignment, (tuple, list)) or
                    len(assignment) != 2):
                fail(label + " assignment changed shape")
            put(target, assignment[0], assignment[1],
                label + " %d" % ordinal)

    def build_member_state(state, c6_execution, c6_reference,
                           c6_artifacts, c7_reference, c7_artifacts):
        assignments = dict(state["assignments"])
        merge_assignments(assignments, c6_artifacts,
                          "factorized sibling C6 artifact")
        merge_assignments(assignments, c7_artifacts,
                          "factorized sibling C7 artifact")
        identity = state["identity_result"]
        identity_body = identity["body"]
        for logical, schema, label in (
                (identity_body["logical_n"], logical_n_schema, "N"),
                (identity_body["logical_f"], logical_f_schema, "F"),
                (identity_body["logical_r"], logical_r_schema, "R")):
            reference, raw = logical_reference(logical, schema)
            put(assignments, reference, raw,
                "factorized sibling member logical " + label)
        rank = len(identity_body["logical_n"]["payload"]["basis_labels"])
        member, generated = build_member(
            source_lane="category_coordinates",
            source_member_key=(
                "factorized-braided-sibling/" +
                state["source_row"]["proposal"]["artifact_id"]),
            simple_object_rank=rank,
            source_execution_root=state["identity_reference"],
            local_validity_assurance=c6_reference,
            identity_assurance=c7_reference,
            origin_evidence=state["identity_result_reference"],
            origin_support=state["source_row"]["origin_support"],
            physical_fusion_presentation=state["parent"]["proposal"],
            physical_braided_presentation=state["source_row"]["proposal"],
            logical_n=identity_body["logical_n"],
            logical_f=identity_body["logical_f"],
            logical_r=identity_body["logical_r"],
            primary_fusion_validity_receipt=c6_execution[
                "pair"]["fusion"]["primary_receipt"],
            independent_fusion_validity_receipt=c6_execution[
                "pair"]["fusion"]["independent_receipt"],
            fusion_assurance_receipt=c6_execution[
                "pair"]["fusion"]["assurance_receipt"],
            primary_braided_validity_receipt=c6_execution[
                "pair"]["braided"]["primary_receipt"],
            independent_braided_validity_receipt=c6_execution[
                "pair"]["braided"]["independent_receipt"],
            braided_assurance_receipt=c6_execution[
                "pair"]["braided"]["assurance_receipt"],
            fusion_source_sp2_identity=identity_body[
                "fusion_semantic_parent"],
            braided_source_sp2_identity=identity_body["semantic_subject"])
        for reference, raw in generated:
            put(assignments, reference, raw,
                "factorized sibling generated member artifact")
        reference = member_reference(member)
        raw = canonical_bytes(member)
        put(assignments, reference, raw,
            "factorized sibling lane-neutral member")
        validate_member(member)
        validate_member_with_artifacts(
            member, {key: value[1] for key, value in assignments.items()})
        if (
                member["body"]["source_execution_root"] !=
                    state["identity_reference"] or
                member["body"]["local_validity_assurance"] != c6_reference or
                member["body"]["identity_assurance"] != c7_reference or
                member["body"]["origin_evidence"] !=
                    state["identity_result_reference"] or
                member["body"]["physical_braided_presentation"] !=
                    state["source_row"]["proposal"]):
            fail("factorized sibling lane-neutral member join changed")
        return member, reference, assignments

    def member_set_document(state, member, member_ref, c6_ref, c7_ref,
                            assignments):
        body = {
            "source_sibling_set": state["source_reference"],
            "source_identity_set": state["identity_reference"],
            "source_identity_result": state["identity_result_reference"],
            "sibling_ordinal": 2,
            "source_proposal": state["source_row"]["proposal"],
            "selected_by_predecessor": False,
            "member": member_ref,
            "local_validity_assurance": c6_ref,
            "identity_assurance": c7_ref,
            "artifact_index": artifact_index(assignments),
            "source_proved_sibling_count": 2,
            "unselected_member_count": 1,
            "fresh_independent_c6_process_count": 1,
            "fresh_independent_c7_process_count": 2,
            "producer_rerun": False,
            "all_local_validity_paths_proved": True,
            "all_identity_replays_agreed": True,
            "lane_neutral_member_validated": True,
            **{field: False for field in false_authorities},
        }
        document = root_document(
            MEMBER_SET_SCHEMA, _MEMBER_SET_PREFIX, body, "member_set_id")
        if member["body"]["source_member_key"] != (
                "factorized-braided-sibling/" +
                state["source_row"]["proposal"]["artifact_id"]):
            fail("factorized sibling member key changed")
        return document

    def validate_member_set_document(document, assignments):
        validate_root_document(
            document, MEMBER_SET_SCHEMA, _MEMBER_SET_PREFIX,
            "member_set_id")
        body = document["body"]
        if (
                body.get("sibling_ordinal") != 2 or
                body.get("selected_by_predecessor") is not False or
                body.get("source_proved_sibling_count") != 2 or
                body.get("unselected_member_count") != 1 or
                body.get("fresh_independent_c6_process_count") != 1 or
                body.get("fresh_independent_c7_process_count") != 2 or
                body.get("producer_rerun") is not False or
                body.get("all_local_validity_paths_proved") is not True or
                body.get("all_identity_replays_agreed") is not True or
                body.get("lane_neutral_member_validated") is not True):
            fail("factorized sibling member accounting changed")
        expected_ids = set(assignments) - {document["member_set_id"]}
        if {row["artifact_id"] for row in body["artifact_index"]} != expected_ids:
            fail("factorized sibling member exact closure changed")
        for reference in body["artifact_index"]:
            exact_assignment(
                reference, assignments[reference["artifact_id"]][1],
                "factorized sibling member indexed artifact")
        member = parse_assignment(
            assignments, body["member"],
            "factorized sibling lane-neutral member")
        validate_member(member)
        validate_member_with_artifacts(
            member, {key: value[1] for key, value in assignments.items()})
        c6_root = parse_assignment(
            assignments, body["local_validity_assurance"],
            "factorized sibling C6 assurance")
        c7_root = parse_assignment(
            assignments, body["identity_assurance"],
            "factorized sibling C7 assurance")
        validate_root_document(
            c6_root, C6_ASSURANCE_SCHEMA, _C6_ASSURANCE_PREFIX,
            "assurance_id")
        validate_root_document(
            c7_root, C7_ASSURANCE_SCHEMA, _C7_ASSURANCE_PREFIX,
            "assurance_id")
        c6_body = c6_root["body"]
        c7_body = c7_root["body"]
        if (
                c6_body.get("source_identity_set") !=
                    body["source_identity_set"] or
                c6_body.get("source_identity_result") !=
                    body["source_identity_result"] or
                c6_body.get("sibling_ordinal") != 2 or
                c6_body.get("fusion_execution_count") != 1 or
                c6_body.get("braided_execution_count") != 1 or
                c6_body.get(
                    "all_primary_independent_assurance_receipts_proved")
                    is not True or
                c6_body.get("producer_rerun") is not False or
                c7_body.get("source_identity_set") !=
                    body["source_identity_set"] or
                c7_body.get("source_identity_result") !=
                    body["source_identity_result"] or
                c7_body.get("sibling_ordinal") != 2 or
                c7_body.get("fresh_fusion_replay_count") != 1 or
                c7_body.get("fresh_braided_replay_count") != 1 or
                c7_body.get("complete_sp2_envelope_agreement") is not True or
                c7_body.get("category_algebra_recomputed") is not False):
            fail("factorized sibling assurance accounting changed")
        for assurance_body in (c6_body, c7_body):
            for reference in assurance_body["artifact_index"]:
                exact_assignment(
                    reference, assignments[reference["artifact_id"]][1],
                    "factorized sibling assurance indexed artifact")
        identity_result = parse_assignment(
            assignments, body["source_identity_result"],
            "factorized sibling member identity result")
        validate_survivor_identity(identity_result)
        identity_body = identity_result["body"]
        if (
                c7_body["fusion_primary_sp2"] !=
                    identity_body["fusion_semantic_parent"] or
                c7_body["braided_primary_sp2"] !=
                    identity_body["semantic_subject"]):
            fail("factorized sibling C7 primary identity changed")
        fusion_replay = parse_assignment(
            assignments, c7_body["fusion_replay"],
            "factorized sibling C7 F replay")
        braided_replay = parse_assignment(
            assignments, c7_body["braided_replay"],
            "factorized sibling C7 R replay")
        validate_c7_replay(
            fusion_replay, identity_body["logical_f"],
            identity_body["fusion_semantic_parent"],
            identity_body["fusion_semantic_parent"], "F")
        validate_c7_replay(
            braided_replay, identity_body["logical_r"],
            identity_body["semantic_subject"],
            identity_body["fusion_semantic_parent"], "R")
        expected_logical_refs = []
        for logical, schema, label in (
                (identity_body["logical_n"], logical_n_schema, "N"),
                (identity_body["logical_f"], logical_f_schema, "F"),
                (identity_body["logical_r"], logical_r_schema, "R")):
            reference, raw = logical_reference(logical, schema)
            exact_assignment(
                reference, assignments[reference["artifact_id"]][1],
                "factorized sibling C7 logical " + label)
            if assignments[reference["artifact_id"]][1] != raw:
                fail("factorized sibling C7 logical bytes changed")
            expected_logical_refs.append(reference)
        if (
                [c7_body[field] for field in (
                    "logical_n", "logical_f", "logical_r")] !=
                expected_logical_refs):
            fail("factorized sibling C7 logical references changed")
        if (
                c6_body["paths"]["fusion"]["outcome"] != "PROVED" or
                c6_body["paths"]["braided"]["outcome"] != "PROVED"):
            fail("factorized sibling C6 assurance lost a positive path")
        for level in ("fusion", "braided"):
            path = c6_body["paths"][level]
            for field in (
                    "primary_receipt", "independent_receipt",
                    "assurance_receipt"):
                receipt = parse_assignment(
                    assignments, path[field],
                    "factorized sibling reopened C6 " + level + " " + field)
                validate_receipt(receipt)
                if (
                        receipt["body"]["outcome"] != "PROVED" or
                        receipt["body"]["subject"] != path["subject"]):
                    fail("factorized sibling reopened C6 receipt changed")
        if (
                c6_body["paths"]["braided"]["parent_fusion_subject"] !=
                    c6_body["paths"]["fusion"]["subject"] or
                member["body"]["physical_fusion_presentation"] !=
                    c6_body["paths"]["fusion"]["subject"] or
                member["body"]["physical_braided_presentation"] !=
                    c6_body["paths"]["braided"]["subject"]):
            fail("factorized sibling reopened C6 parent join changed")
        if (
                member["body"]["source_execution_root"] !=
                    body["source_identity_set"] or
                member["body"]["origin_evidence"] !=
                    body["source_identity_result"] or
                member["body"]["physical_braided_presentation"] !=
                    body["source_proposal"] or
                member["body"]["local_validity_assurance"] !=
                    body["local_validity_assurance"] or
                member["body"]["identity_assurance"] !=
                    body["identity_assurance"]):
            fail("factorized sibling member-set join changed")
        return document, member

    class FactorizedBraidedVerifiedSiblingMember:
        """Immutable process-local assurance for the unselected sibling."""

        __slots__ = ("_member_set_id", "_identities", "_sealed")

        def __init__(self, identities, document, assignments, *,
                     factory_token=None):
            if factory_token is not token:
                fail("factorized sibling member lacks its exact factory")
            object.__setattr__(
                self, "_member_set_id", document["member_set_id"])
            object.__setattr__(self, "_identities", identities)
            object.__setattr__(self, "_sealed", True)
            issued[self] = (
                identities, canonical_bytes(document), tuple(
                    (canonical_bytes(reference), raw)
                    for reference, raw in assignments))

        def __setattr__(self, _name, _value):
            raise AttributeError(
                "factorized sibling members are immutable")

        def __reduce__(self):
            raise TypeError(
                "factorized sibling members are process-local")

        def __reduce_ex__(self, _protocol):
            raise TypeError(
                "factorized sibling members are process-local")

        @property
        def member_set_id(self):
            return self._member_set_id

        @property
        def source_identities(self):
            return self._identities

        @property
        def document(self):
            state = issued.get(self)
            if state is None:
                fail("factorized sibling member is unissued")
            return loads_exact_json(state[1].decode("utf-8"))

        @property
        def member(self):
            state = issued.get(self)
            if state is None:
                fail("factorized sibling member is unissued")
            document = loads_exact_json(state[1].decode("utf-8"))
            assignments = {
                loads_exact_json(reference.decode("utf-8"))["artifact_id"]:
                    (loads_exact_json(reference.decode("utf-8")), raw)
                for reference, raw in state[2]}
            return parse_assignment(
                assignments, document["body"]["member"],
                "factorized sibling member")

        @property
        def artifact_assignments(self):
            state = issued.get(self)
            if state is None:
                fail("factorized sibling member is unissued")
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
        def category_validity_authority(self):
            return False

        @property
        def category_identity_authority(self):
            return False

        @property
        def equivalence_authority(self):
            return False

        @property
        def external_comparison_authority(self):
            return False

        @property
        def novelty_authority(self):
            return False

        @property
        def activation_authority(self):
            return False

        @property
        def admission_authority(self):
            return False

        @property
        def release_authority(self):
            return False

        @property
        def current_view_authority(self):
            return False

        @property
        def writer_authority(self):
            return False

        @property
        def product_authority(self):
            return False

        @property
        def resume_authority(self):
            return False

        @property
        def standalone_authority(self):
            return False

    def validate_capability(capability):
        require_callpoints()
        if type(capability) is not public["type"]:
            fail("factorized sibling member has the wrong type")
        state = issued.get(capability)
        if state is None or capability._sealed is not True:
            fail("factorized sibling member is unissued")
        identities, raw, stored = state
        validate_sibling_identities(identities)
        if capability._identities is not identities:
            fail("factorized sibling member source changed")
        document = loads_exact_json(raw.decode("utf-8"))
        identity_document = identity_document_at(identities)
        source_document = source_document_at(identity_source_at(identities))
        identity_reference, _identity_raw = document_reference(
            identity_document, "identity_set_id", sibling_identity_schema)
        source_reference, _source_raw = document_reference(
            source_document, "source_id", sibling_source_schema)
        if (
                document["body"]["source_identity_set"] !=
                    identity_reference or
                document["body"]["source_sibling_set"] != source_reference or
                document["body"]["source_proposal"] !=
                    source_document["body"]["siblings"][1]["proposal"] or
                source_document["body"]["siblings"][1][
                    "selected_by_predecessor"] is not False):
            fail("factorized sibling member current source join changed")
        assignments = {}
        for reference_raw, artifact_raw in stored:
            reference = loads_exact_json(reference_raw.decode("utf-8"))
            put(assignments, reference, artifact_raw,
                "factorized sibling member stored assignment")
        validate_member_set_document(document, assignments)
        if capability._member_set_id != document["member_set_id"]:
            fail("factorized sibling member identity changed")
        return document

    def build(identities, *, environment):
        require_callpoints()
        if (
                type(environment) is not dict or
                environment != dict(environment_store)):
            fail("factorized sibling member requires the current environment")
        state = source_state(identities)
        c6_execution, _c6_root, c6_reference, c6_artifacts = build_c6(
            state, environment)
        _c7_root, c7_reference, c7_artifacts = build_c7(
            state, environment)
        member, member_ref, assignments = build_member_state(
            state, c6_execution, c6_reference, c6_artifacts,
            c7_reference, c7_artifacts)
        document = member_set_document(
            state, member, member_ref, c6_reference, c7_reference,
            assignments)
        reference, raw = document_reference(
            document, "member_set_id", MEMBER_SET_SCHEMA)
        put(assignments, reference, raw,
            "factorized sibling member-set root")
        ordered = tuple(assignments[key] for key in sorted(assignments))
        result = FactorizedBraidedVerifiedSiblingMember(
            identities, document, ordered, factory_token=token)
        validate_capability(result)
        return result

    def bind(capability_type, build_function, validate_function):
        if public:
            fail("factorized sibling member route was bound twice")
        public.update({
            "type": capability_type,
            "build": build_function,
            "validate": validate_function,
        })
        for name in (
                "__init__", "__setattr__", "__reduce__", "__reduce_ex__",
                "member_set_id", "source_identities", "document", "member",
                "artifact_assignments", "scientific_authority",
                "execution_authority", "category_validity_authority",
                "category_identity_authority", "equivalence_authority",
                "external_comparison_authority", "novelty_authority",
                "activation_authority", "admission_authority",
                "release_authority", "current_view_authority",
                "writer_authority", "product_authority",
                "resume_authority", "standalone_authority"):
            capability_contract[name] = getattr(capability_type, name)

    bind(FactorizedBraidedVerifiedSiblingMember, build, validate_capability)
    return (
        FactorizedBraidedVerifiedSiblingMember,
        build,
        validate_capability,
    )


(
    FactorizedBraidedVerifiedSiblingMember,
    build_verified_unselected_sibling_member,
    validate_verified_unselected_sibling_member,
) = _build_public_api()
del _build_public_api
