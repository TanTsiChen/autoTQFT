#!/usr/bin/env python3
"""Nontrivial causal full-atlas retention and C8 replay controls."""

import copy
import hashlib
import os
import subprocess
import sys
import tempfile

import canonical_identity as CI
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_braiding_domain_accounting as ACCOUNTING
import solver_verifier_causal_family_admission as FAMILY_ADMISSION
import solver_verifier_causal_family_identity as FAMILY_IDENTITY
import solver_verifier_causal_family_independent_c6 as FAMILY_INDEPENDENT_C6
import solver_verifier_causal_family_independent_c7 as FAMILY_INDEPENDENT_C7
import solver_verifier_causal_finite_family_package as FAMILY_PACKAGE
import solver_verifier_causal_finite_family_package_independent_replay as \
    FAMILY_PACKAGE_REPLAY
import solver_verifier_causal_family_release_qualification as \
    FAMILY_RELEASE_QUALIFICATION
import solver_verifier_causal_family_release_package as \
    FAMILY_RELEASE_PACKAGE
import solver_verifier_causal_product_current_view as CAUSAL_PRODUCT
import solver_verifier_causal_product_modular_projection as MODULAR_PROJECTION
import solver_verifier_contract as CONTRACT
import solver_verifier_frozen_family as FAMILY
import solver_verifier_postarchive_quotient_candidate as POST_QUOTIENT
import solver_verifier_scalar_braiding_coverage as R_COVERAGE
import solver_verifier_scalar_braiding_quotient as R_QUOTIENT
import solver_verifier_scalar_fusion_coverage as COVERAGE
import solver_verifier_scalar_fusion_quotient as F_QUOTIENT
import solver_verifier_solution_domain as DOMAIN


R2_001_RELEASE_SHA256 = (
    "903010a295ba12d58e0d06c051f9916f7e74389eae4998e71191012a2c22e1e9")
R2_001_PAIR_FILES = (
    "evidence/category/R2_001/solved_R2_001_1_R1.json",
    "evidence/category/R2_001/solved_R2_001_1_R2.json",
    "evidence/category/R2_001/solved_R2_001_2_R1.json",
    "evidence/category/R2_001/solved_R2_001_2_R2.json",
)


def reject(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("causal full-atlas path accepted " + label)


def _coordinate_projection(raw, *, include_r):
    document = CI.loads_exact_json(raw.decode("utf-8"))
    assert CI.canonical_bytes(document) == raw
    labels = document["labels"]
    positions = {label: index for index, label in enumerate(labels)}
    assert len(positions) == len(labels)
    assert document["schema"] == "spec@v3"
    assert document["indexing"] == "scalar@v1"
    assert document["multiplicity_free"] is True
    assert document["unrecognised"] == []

    def table(field):
        rows = []
        for key, value in document[field].items():
            coordinates = [positions[token] for token in key.split("|")]
            rows.append([coordinates, value])
        rows.sort(key=lambda row: row[0])
        return rows

    projection = {
        "rank": len(labels),
        "unit": positions[document["unit"]],
        "N": sorted([
            [positions[a], positions[b], positions[c], multiplicity]
            for a, b, c, multiplicity in document["N"]]),
        "F": table("F"),
    }
    if include_r:
        projection["R"] = table("R")
    return CI.canonical_bytes(projection)


def _artifact_references(value):
    """Extract explicit compact references without inferring payload roles."""
    if isinstance(value, dict):
        if value.get("schema") == CONTRACT.ARTIFACT_REFERENCE_SCHEMA:
            CONTRACT._validate_artifact_reference(value)
            yield value
            return
        for child in value.values():
            yield from _artifact_references(child)
    elif isinstance(value, list):
        for child in value:
            yield from _artifact_references(child)


class _PackageObjects:
    """Collision-safe causal exact-object collector for the package control.

    Each verifier/C8/quotient execution owns its newly materialized evidence
    bytes but may reference an upstream execution closure.  Callers add
    executions in causal order, so every nonlocal reference must already be
    present with the exact same compact reference; an unseen or conflicting
    upstream object remains a hard failure.
    """

    def __init__(self):
        self.references = {}
        self.raw = {}

    def add(self, reference, raw):
        CONTRACT._validate_artifact_reference(reference)
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
        assert expected == reference
        artifact_id = reference["artifact_id"]
        if artifact_id in self.references:
            assert self.references[artifact_id] == reference
            assert self.raw[artifact_id] == raw
            return
        self.references[artifact_id] = copy.deepcopy(reference)
        self.raw[artifact_id] = raw

    def add_execution(self, execution):
        raw_by_id = {
            artifact_id: execution.artifact_bytes(artifact_id)
            for artifact_id in execution.artifact_ids}
        references = {}
        for raw in raw_by_id.values():
            try:
                document = CI.loads_exact_json(raw.decode("utf-8"))
            except (UnicodeDecodeError, ValueError):
                continue
            for reference in _artifact_references(document):
                artifact_id = reference["artifact_id"]
                prior = references.get(artifact_id)
                assert prior is None or prior == reference
                references[artifact_id] = reference
        receipt = execution.receipt
        references[receipt["receipt_id"]] = CONTRACT.document_reference(receipt)
        local_without_reference = set(raw_by_id) - set(references)
        upstream_references = set(references) - set(raw_by_id)
        unseen_upstream = upstream_references - set(self.references)
        conflicting_upstream = sorted(
            artifact_id for artifact_id in upstream_references
            if artifact_id in self.references and
            self.references[artifact_id] != references[artifact_id])
        if local_without_reference or unseen_upstream or conflicting_upstream:
            raise AssertionError({
                "execution_objects_without_discovered_reference": sorted(
                    local_without_reference),
                "unseen_upstream_references": sorted(unseen_upstream),
                "conflicting_upstream_references": conflicting_upstream,
            })
        for artifact_id in sorted(raw_by_id):
            self.add(references[artifact_id], raw_by_id[artifact_id])

    def add_attempt_roles(self, attempt):
        state = ATTEMPT._open_completed_attempt_state(
            attempt._base_directory, attempt.attempt_id,
            attempt.terminal_manifest_id)
        terminal_reference = ATTEMPT.terminal_reference(state["terminal"])
        self.add(terminal_reference, state["terminal_raw"])
        batch = state["batch_state"]
        index = {
            reference["artifact_id"]: reference
            for reference in batch["root"]["body"]["artifact_index"]}
        for proposal in batch["v2_bundle"]["body"]["proposals"]:
            proposal_reference = proposal["proposal_artifact"]
            self.add(
                proposal_reference,
                batch["resolver"][proposal_reference["artifact_id"]])
            for origin_id in proposal["origin_ids"]:
                self.add(index[origin_id], batch["resolver"][origin_id])
        return state

    def assignments(self):
        return tuple(
            (self.references[artifact_id], self.raw[artifact_id])
            for artifact_id in sorted(self.raw))


def _package_presentation_rows(objects, attempt, verifications):
    state = objects.add_attempt_roles(attempt)
    batch = state["batch_state"]
    index = {
        reference["artifact_id"]: reference
        for reference in batch["root"]["body"]["artifact_index"]}
    proposals = {
        row["proposal_artifact"]["artifact_id"]: row
        for row in batch["v2_bundle"]["body"]["proposals"]}
    rows = []
    for verification in sorted(
            verifications, key=lambda value: value.proposal_id):
        objects.add_execution(verification.execution)
        qualification = verification.qualification
        qualification_raw = CI.canonical_bytes(qualification)
        qualification_reference = CONTRACT.artifact_reference(
            qualification["qualification_id"],
            FAMILY_PACKAGE.BATCH_ARCHIVE.SELECTION_SCHEMA,
            qualification_raw)
        objects.add(qualification_reference, qualification_raw)
        proposal = proposals[verification.proposal_id]
        rows.append({
            "presentation": copy.deepcopy(proposal["proposal_artifact"]),
            "selection_qualification": qualification_reference,
            "verification_receipt": CONTRACT.document_reference(
                verification.receipt),
            "origin_artifacts": sorted(
                [copy.deepcopy(index[origin_id])
                 for origin_id in proposal["origin_ids"]],
                key=lambda reference: reference["artifact_id"]),
        })
    assert len(rows) == len(proposals)
    return state, rows


def _frozen_r2_001_pair_bytes():
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    release_root = os.path.join(
        repo, "symmetry", "a1_s1_category_crosspath_level_1_release_v1")
    release_raw = open(os.path.join(release_root, "release.json"), "rb").read()
    assert hashlib.sha256(release_raw).hexdigest() == R2_001_RELEASE_SHA256
    release = CI.loads_exact_json(release_raw.decode("utf-8"))
    artifact_digests = {
        row["file"]: row["sha256"] for row in release["artifacts"]}
    values = []
    for relative_path in R2_001_PAIR_FILES:
        raw = open(os.path.join(release_root, relative_path), "rb").read()
        assert hashlib.sha256(raw).hexdigest() == artifact_digests[relative_path]
        values.append(raw)
    return values


def vec_z2():
    return {
        "schema": "spec@v3", "indexing": "scalar@v1",
        "ring": "VEC_Z2_CAUSAL_FULL_ATLAS", "cat": "n-only",
        "labels": ["1", "x"], "unit": "1",
        "N": [
            ["1", "1", "1", 1], ["1", "x", "x", 1],
            ["x", "1", "x", 1], ["x", "x", "1", 1],
        ],
        "F": {}, "R": {}, "unrecognised": [],
        "multiplicity_free": True,
    }


def main(*, post_modular_projection=None, post_modular_denominator=None):
    if not (os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_causal_full_atlas_test: runtime unavailable; "
            "no scientific verdict")
        return
    n_raw = CI.canonical_bytes(vec_z2())
    n_reference = CONTRACT.artifact_reference(
        "causal-full-atlas-vec-z2-n",
        "complete-exact-n-presentation@v1", n_raw)
    with tempfile.TemporaryDirectory(
            prefix="autotqft-causal-full-atlas-") as temporary:
        poisoned_environment = dict(os.environ)
        for key in (
                "AUTOTQFT_EXTERNAL_DB_ROOT", "ANYONWIKI_DIR",
                "GANNONHOEHN_DIR", "KAC_ARCHIVE", "KAC_BIN",
                "KAC_SOURCE_CAPTURE", "KAC_VALIDATION_DERIVED"):
            poisoned_environment[key] = os.path.join(
                temporary, "external-answer-key-poison", key)
        attempt = ATTEMPT.supervise_scalar_fusion_atlas(
            n_reference, n_raw, base_directory=temporary,
            attempt_nonce="vec-z2-atlas-0001", invocation_ordinal=2,
            environment=poisoned_environment,
            source_mode="source_blind_production")
        assert attempt.terminal["body"]["mode"] == "fusion_atlas"
        assert len(attempt.proposal_ids) == 2

        state = ATTEMPT._open_completed_attempt_state(
            temporary, attempt.attempt_id, attempt.terminal_manifest_id)
        batch = state["batch_state"]
        request = batch["request"]
        bundle = batch["v1_bundle"]
        assert request["body"]["query_kind"] == (
            "enumerate_declared_finite_solution_domain")
        certificates = bundle["body"]["certificate_candidates"]
        assert len(certificates) == 1
        coverage_reference = certificates[0]["artifact"]
        coverage_raw = batch["resolver"][coverage_reference["artifact_id"]]
        coverage = COVERAGE.loads_exact_scalar_fusion_coverage_candidate(
            coverage_raw)
        witness_rows = coverage["body"]["witness_artifacts"]
        assert witness_rows
        assert all(
            row["artifact"]["artifact_id"] in batch["resolver"]
            for row in witness_rows)

        verifications = list(attempt.verify_many())
        assert {result.proposal_id for result in verifications} == set(
            attempt.proposal_ids)
        assert all(
            result.receipt["body"]["outcome"] == "PROVED"
            for result in verifications)
        proposals = {
            row["proposal_artifact"]["artifact_id"]:
                row["proposal_artifact"]
            for row in bundle["body"]["proposals"]}
        subject_bytes = {
            proposal_id: batch["resolver"][proposal_id]
            for proposal_id in proposals}
        receipts = {
            result.proposal_id: result.receipt for result in verifications}
        family = FAMILY.build_frozen_parent_family(
            "fusion-category-validity@v1", [{
                "subject_reference": proposals[proposal_id],
                "subject_bytes": subject_bytes[proposal_id],
                "receipt": receipts[proposal_id],
            } for proposal_id in sorted(proposals)])
        receipt_bytes = {
            receipt["receipt_id"]: CI.canonical_bytes(receipt)
            for receipt in receipts.values()}
        resolved_family = FAMILY.resolve_frozen_parent_family(
            family, subject_bytes_by_id=subject_bytes,
            receipt_bytes_by_id=receipt_bytes)
        c8_input = DOMAIN.build_solution_domain_family_input(
            request, bundle, resolved_family,
            coverage_candidate_bytes=coverage_raw,
            disposition_receipts_by_proposal_id=receipts)
        resolved_c8 = DOMAIN.resolve_solution_domain_family_input(
            c8_input,
            request_bytes=CI.canonical_bytes(request),
            bundle_bytes=CI.canonical_bytes(bundle),
            resolved_positive_family=resolved_family,
            coverage_candidate_bytes=coverage_raw,
            proposal_bytes_by_id=subject_bytes,
            receipt_bytes_by_id=receipt_bytes,
            request_domain_bytes_by_id={
                n_reference["artifact_id"]: n_raw})
        witness_bytes = {
            row["logical_name"]:
                batch["resolver"][row["artifact"]["artifact_id"]]
            for row in witness_rows}
        execution = COVERAGE.execute_scalar_fusion_solution_family_coverage(
            resolved_c8, witness_bytes_by_logical_name=witness_bytes)
        assert execution.receipt["body"]["outcome"] == "PROVED"
        assert execution.receipt["body"]["verification_scope"] == (
            "declared_solution_family")
        # Start the durable-package evidence index at the first positive C8
        # safepoint.  Any exact-object accounting defect must fail before the
        # more expensive R families and global quotient are launched.
        package_objects = _PackageObjects()
        f_state, f_presentation_rows = _package_presentation_rows(
            package_objects, attempt, verifications)
        package_objects.add_execution(execution)

        f_quotient_candidate = (
            POST_QUOTIENT.propose_scalar_fusion_quotient_candidate(
                resolved_c8, execution))
        archived_f_quotient = POST_QUOTIENT.archive_quotient_candidate(
            f_quotient_candidate,
            os.path.join(temporary, "f-quotient-candidate"))
        assert archived_f_quotient.scientific_authority is False
        assert archived_f_quotient.equivalence_authority is False
        frozen_f_quotient = archived_f_quotient.resolve()
        f_quotient_execution = F_QUOTIENT.execute_scalar_fusion_global_quotient(
            resolved_c8, execution, frozen_f_quotient)
        assert f_quotient_execution.receipt["body"]["outcome"] == "PROVED"
        assert frozen_f_quotient["body"]["quotient_claim"]["orbits"] == [
            [1], [2]]
        package_objects.add_execution(f_quotient_execution)

        # Every proved atlas F parent owns one distinct causal R producer
        # attempt.  Its entire normal-return batch is archived before any
        # braided child is checked, and the child verifier consumes the exact
        # archived F terminal/qualification/presentation/receipt binding.  No
        # child repeats the parent's C4 pentagon proof.
        braided_attempts = []
        braided_verifications = []
        braided_coverage_executions = []
        braided_coverage_groups = []
        package_braiding_families = []
        for index, parent in enumerate(verifications, 1):
            braided_attempt = ATTEMPT.supervise_scalar_braiding_family(
                parent, base_directory=temporary,
                attempt_nonce="vec-z2-r-family-%04d" % index,
                invocation_ordinal=10 + index,
                environment=poisoned_environment,
                source_mode="source_blind_production")
            assert len(braided_attempt.proposal_ids) == 2
            braided_state = ATTEMPT._open_completed_attempt_state(
                temporary, braided_attempt.attempt_id,
                braided_attempt.terminal_manifest_id)
            assert braided_state["request"]["body"]["query_kind"] == (
                "enumerate_declared_finite_solution_domain")
            assert braided_state["request"]["body"][
                "solver_route_profile"] == (
                    "scalar-hexagon-enumeration-normal-return-batch@v1")
            children = list(braided_attempt.verify_many(
                parent_verification=parent))
            assert {child.proposal_id for child in children} == set(
                braided_attempt.proposal_ids)
            assert all(
                child.receipt["body"]["outcome"] == "PROVED"
                for child in children)
            assert all(
                [row["cost_class"] for row in child.receipt["body"][
                    "predicate_plan"]] == [
                        "C0_contract_bytes", "C0_contract_bytes",
                        "C5_child_profile"]
                for child in children)

            # The normal-return R batch is immutable history.  A separate
            # post-archive process rebuilds the exact hexagon system, proposes
            # only a count witness, and archives that untrusted candidate under
            # its own root.  C8 then binds both roots plus every positive child
            # receipt without mutating the producer bundle.
            candidate, candidate_witnesses = (
                ATTEMPT.propose_archived_scalar_braiding_coverage_candidate(
                    braided_attempt, parent))
            archived_candidate = (
                ATTEMPT.archive_scalar_braiding_coverage_candidate(
                    candidate, candidate_witnesses,
                    os.path.join(
                        temporary, "r-coverage-candidate-%04d" % index)))
            assert archived_candidate.scientific_authority is False
            assert archived_candidate.coverage_authority is False
            archived_coverage, archived_witnesses = (
                archived_candidate.resolve())
            assert archived_coverage == candidate
            assert archived_witnesses == candidate_witnesses

            r_batch = braided_state["batch_state"]
            r_request = braided_state["request"]
            r_bundle = r_batch["v1_bundle"]
            r_proposals = {
                row["proposal_artifact"]["artifact_id"]:
                    row["proposal_artifact"]
                for row in r_bundle["body"]["proposals"]}
            r_subject_bytes = {
                proposal_id: r_batch["resolver"][proposal_id]
                for proposal_id in r_proposals}
            r_receipts = {
                child.proposal_id: child.receipt for child in children}
            r_receipt_bytes = {
                receipt["receipt_id"]: CI.canonical_bytes(receipt)
                for receipt in r_receipts.values()}
            r_family = FAMILY.build_frozen_parent_family(
                "braided-fusion-category-validity@v1", [{
                    "subject_reference": r_proposals[proposal_id],
                    "subject_bytes": r_subject_bytes[proposal_id],
                    "receipt": r_receipts[proposal_id],
                } for proposal_id in sorted(r_proposals)])
            resolved_r_family = FAMILY.resolve_frozen_parent_family(
                r_family, subject_bytes_by_id=r_subject_bytes,
                receipt_bytes_by_id=r_receipt_bytes)
            r_candidate_raw = CI.canonical_bytes(archived_coverage)
            r_candidate_reference = R_COVERAGE.candidate_reference(
                archived_coverage)
            r_c8_input = DOMAIN.build_solution_domain_family_input(
                r_request, r_bundle, resolved_r_family,
                coverage_candidate_bytes=r_candidate_raw,
                coverage_candidate_binding=DOMAIN.POST_ARCHIVE_CANDIDATE,
                coverage_candidate_reference=r_candidate_reference,
                disposition_receipts_by_proposal_id=r_receipts)
            request_domain_references = {}
            for reference in [
                    *r_request["body"]["input_artifacts"],
                    r_request["body"]["exact_coordinate_domain"]]:
                request_domain_references[reference["artifact_id"]] = reference
            request_domain_bytes = {
                artifact_id: parent.execution.artifact_bytes(artifact_id)
                for artifact_id in request_domain_references}
            resolved_r_c8 = DOMAIN.resolve_solution_domain_family_input(
                r_c8_input,
                request_bytes=CI.canonical_bytes(r_request),
                bundle_bytes=CI.canonical_bytes(r_bundle),
                resolved_positive_family=resolved_r_family,
                coverage_candidate_bytes=r_candidate_raw,
                proposal_bytes_by_id=r_subject_bytes,
                receipt_bytes_by_id=r_receipt_bytes,
                request_domain_bytes_by_id=request_domain_bytes)
            r_c8_execution = (
                R_COVERAGE.execute_scalar_braiding_solution_family_coverage(
                    resolved_r_c8,
                    witness_bytes_by_logical_name=archived_witnesses))
            assert r_c8_execution.receipt["body"]["outcome"] == "PROVED"
            assert r_c8_execution.receipt["body"][
                "verification_scope"] == "declared_solution_family"
            assert archived_coverage["body"]["coverage"]["extracted"] == 2
            assert archived_coverage["body"]["coverage_route"] == (
                "replayed_hexagon_witness")
            r_state, r_presentation_rows = _package_presentation_rows(
                package_objects, braided_attempt, children)
            package_objects.add_execution(r_c8_execution)
            parent_reference = r_state["intent"]["body"][
                "upstream_parent_binding"]["parent_presentation"]
            package_braiding_families.append({
                "family_kind": "braiding",
                "parent_fusion_presentation": copy.deepcopy(parent_reference),
                "attempt_id": braided_attempt.attempt_id,
                "terminal_manifest_id": braided_attempt.terminal_manifest_id,
                "attempt_terminal": ATTEMPT.terminal_reference(
                    r_state["terminal"]),
                "terminal_kind": "nonempty_solution_family",
                "presentations": r_presentation_rows,
                "coverage_receipt": CONTRACT.document_reference(
                    r_c8_execution.receipt),
                "family_quotient_receipt": None,
            })
            braided_attempts.append(braided_attempt)
            braided_verifications.extend(children)
            braided_coverage_executions.append(r_c8_execution)
            braided_coverage_groups.append({
                "resolved_input": resolved_r_c8,
                "coverage_execution": r_c8_execution,
            })
        assert len(braided_attempts) == 2
        assert len(braided_verifications) == 4
        assert len(braided_coverage_executions) == 2

        global_r_subject_bytes = {}
        global_r_receipt_bytes = {}
        global_r_members = []
        for child in braided_verifications:
            reference = child.receipt["body"]["subject"]
            raw = child.execution.artifact_bytes(reference["artifact_id"])
            receipt = child.receipt
            global_r_subject_bytes[reference["artifact_id"]] = raw
            global_r_receipt_bytes[receipt["receipt_id"]] = (
                CI.canonical_bytes(receipt))
            global_r_members.append({
                "subject_reference": reference,
                "subject_bytes": raw,
                "receipt": receipt,
            })
        global_r_family = FAMILY.build_frozen_parent_family(
            "braided-fusion-category-validity@v1", global_r_members)
        resolved_global_r_family = FAMILY.resolve_frozen_parent_family(
            global_r_family,
            subject_bytes_by_id=global_r_subject_bytes,
            receipt_bytes_by_id=global_r_receipt_bytes)
        joint_quotient_candidate = (
            POST_QUOTIENT.propose_scalar_braiding_quotient_candidate(
                resolved_global_r_family, braided_coverage_groups))
        archived_joint_quotient = POST_QUOTIENT.archive_quotient_candidate(
            joint_quotient_candidate,
            os.path.join(temporary, "joint-fr-quotient-candidate"))
        assert archived_joint_quotient.scientific_authority is False
        assert archived_joint_quotient.equivalence_authority is False
        frozen_joint_quotient = archived_joint_quotient.resolve()
        joint_quotient_execution = (
            R_QUOTIENT.execute_scalar_braiding_global_quotient(
                resolved_global_r_family, braided_coverage_groups,
                frozen_joint_quotient))
        assert joint_quotient_execution.receipt["body"]["outcome"] == "PROVED"
        assert frozen_joint_quotient["body"]["quotient_claim"]["orbits"] == [
            [1], [2], [3], [4]]

        accounting_input = ACCOUNTING.build_braiding_domain_accounting_input(
            resolved_family, braided_coverage_groups, [],
            joint_quotient_execution)
        accounting_execution = ACCOUNTING.execute_braiding_domain_accounting(
            accounting_input, resolved_family, braided_coverage_groups, [],
            joint_quotient_execution)
        assert accounting_execution.receipt["body"]["outcome"] == "PROVED"
        assert len(accounting_input["body"]["terminal_domains"]) == 2
        assert all(
            row["terminal_kind"] == "nonempty_solution_family"
            for row in accounting_input["body"]["terminal_domains"])

        # Freeze the completed causal calculation as one portable package
        # index.  This copies exact scientific evidence objects but retains
        # the causal attempts as physical archives under the same run root;
        # the package loader freshly reopens every attempt and compares the
        # complete returned owner sets before accepting the index.  It grants
        # no independent-replay, identity, admission, or writer authority.
        families = [{
            "family_kind": "fusion",
            "parent_fusion_presentation": None,
            "attempt_id": attempt.attempt_id,
            "terminal_manifest_id": attempt.terminal_manifest_id,
            "attempt_terminal": ATTEMPT.terminal_reference(
                f_state["terminal"]),
            "terminal_kind": "nonempty_solution_family",
            "presentations": f_presentation_rows,
            "coverage_receipt": CONTRACT.document_reference(
                execution.receipt),
            "family_quotient_receipt": CONTRACT.document_reference(
                f_quotient_execution.receipt),
        }, *package_braiding_families]
        package_objects.add_execution(joint_quotient_execution)
        package_objects.add_execution(accounting_execution)
        families.sort(key=lambda row: (
            0 if row["family_kind"] == "fusion" else 1,
            "" if row["parent_fusion_presentation"] is None else
            row["parent_fusion_presentation"]["artifact_id"],
            row["attempt_id"],
        ))
        package = FAMILY_PACKAGE.build_package(
            source_lane="category_coordinates", families=families,
            global_joint_quotient_receipt=CONTRACT.document_reference(
                joint_quotient_execution.receipt),
            terminal_domain_accounting_receipt=CONTRACT.document_reference(
                accounting_execution.receipt),
            artifact_references=package_objects.references.values())
        package_result = FAMILY_PACKAGE.publish_package(
            package, package_objects.assignments(), temporary)
        assert package_result["artifact_count"] == len(
            package_objects.references)
        assert package_result["physical_package_replayed"] is True
        assert package_result["category_algebra_recomputed"] is False
        assert package_result["independent_package_replay_complete"] is False
        assert all(package_result[field] is False for field in (
            "scientific_authority", "identity_authority",
            "admission_authority", "writer_authority", "product_authority"))
        reloaded_package = FAMILY_PACKAGE.load_package(
            temporary, package["package_id"])
        assert reloaded_package.document == package
        assert set(reloaded_package.artifact_ids) == set(
            package_objects.references)

        relabelled = copy.deepcopy(package)
        relabelled["body"]["source_lane"] = "symmetry_coordinates"
        relabelled["package_id"] = FAMILY_PACKAGE._package_id(
            relabelled["body"])
        reject(
            lambda: FAMILY_PACKAGE._validate_attempt_archives(
                relabelled, temporary, package_objects.raw),
            "a caller-only symmetry-lane relabelling of category origins")

        # Replay the physical package in a fresh isolated process whose
        # implementation imports only the standard library.  This separately
        # reconstructs archive graphs, returned proposal/owner sets,
        # selections, and receipt roles.  It deliberately does not rerun C4,
        # C5, C7, C8, SP2 identity, admission, or writer logic.
        replay_output = os.path.join(
            temporary, "independent-family-physical-replay.json")
        replay_driver = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "solver_verifier_causal_finite_family_package_independent_replay.py")
        replay_command = [
            sys.executable, "-I", replay_driver,
            "--archive-directory", temporary,
            "--package-id", package["package_id"],
            "--output", replay_output,
        ]
        completed = subprocess.run(
            replay_command, check=False, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True)
        assert completed.returncode == 0, completed.stderr
        replay_raw = open(replay_output, "rb").read()
        replay_receipt = FAMILY_PACKAGE_REPLAY.loads_replay_receipt(
            replay_raw, package_document=package)
        replay_body = replay_receipt["body"]
        assert replay_body["package_physical_replay_complete"] is True
        assert replay_body["attempt_count"] == 3
        assert replay_body["archive_manifest_count"] == 9
        assert all(replay_body[field] is False for field in (
            "normal_return_producer_semantics_independently_recomputed",
            "category_algebra_recomputed",
            "object_validity_independently_recomputed",
            "finite_domain_coverage_independently_recomputed",
            "equivalence_quotients_independently_recomputed",
            "terminal_domain_accounting_independently_recomputed",
            "mathematical_replay_complete", "category_identity_authority",
            "admission_authority", "writer_authority",
            "scientific_authority"))

        # A missing indexed package object must produce no replay receipt.  The
        # control touches only this temporary test archive and restores the
        # exact object before the causal fixture continues.
        withheld_reference = families[0]["presentations"][0][
            "selection_qualification"]
        withheld_path = FAMILY_PACKAGE._object_path(
            temporary, withheld_reference["artifact_id"])
        retained_path = withheld_path + ".withheld-control"
        os.rename(withheld_path, retained_path)
        missing_output = os.path.join(
            temporary, "missing-object-replay-must-not-exist.json")
        try:
            missing = subprocess.run(
                [*replay_command[:-1], missing_output], check=False,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            assert missing.returncode != 0
            assert not os.path.exists(missing_output)
        finally:
            os.rename(retained_path, withheld_path)

        # Consume only the freshly reopened package capability.  One batched
        # exact kernel constructs the common based-ring context once,
        # computes every F SP2 identity once, and reuses that exact F parent
        # for all of its R children.  Python independently remints every
        # identity/lattice and requires both directions of agreement with the
        # separately proved global quotients.  This remains pre-admission and
        # carries no current-view or writer authority.
        identity_execution = (
            FAMILY_IDENTITY.execute_family_identity_consistency(
                reloaded_package))
        identity_result = identity_execution.result
        identity_body = identity_result["body"]
        assert identity_body["source_package"] == (
            CONTRACT.artifact_reference(
                package["package_id"], FAMILY_PACKAGE.SCHEMA,
                CI.canonical_bytes(package)))
        assert identity_body["fusion_presentation_count"] == 2
        assert identity_body["fusion_identity_count"] == 2
        assert identity_body["braided_presentation_count"] == 4
        assert identity_body["braided_identity_count"] == 4
        assert all(
            identity_body[field] is True
            for field in FAMILY_IDENTITY._TRUE_FIELDS)
        assert all(
            identity_body[field] is False
            for field in FAMILY_IDENTITY._FALSE_FIELDS)
        assert set(reloaded_package.artifact_ids).issubset(
            identity_execution.artifact_ids)

        # Independently replay complete local category algebra.  One fresh
        # process proves each F presentation exactly once; an R child enters
        # the complete two-hexagon calculation only after its N/F transport
        # equals that independently proved parent.  Ordinary positive receipts
        # remain exact parents, never substitutes for this C6 mathematics.
        independent_c6_execution = (
            FAMILY_INDEPENDENT_C6.execute_family_independent_c6(
                reloaded_package))
        independent_c6_body = independent_c6_execution.result["body"]
        assert independent_c6_body["fusion_replay_count"] == 2
        assert independent_c6_body["braided_replay_count"] == 4
        assert independent_c6_body[
            "all_presentations_independently_proved"] is True
        assert independent_c6_body[
            "independent_c6_assurance_established"] is True
        assert all(
            independent_c6_body[field] is True
            for field in FAMILY_INDEPENDENT_C6._RESULT_TRUE_FIELDS)
        assert all(
            independent_c6_body[field] is False
            for field in FAMILY_INDEPENDENT_C6._RESULT_FALSE_FIELDS)
        assert set(reloaded_package.artifact_ids).issubset(
            independent_c6_execution.artifact_ids)
        repeated_presentation = copy.deepcopy(
            independent_c6_execution.result)
        repeated_presentation["body"]["braided_replays"][1][
            "presentation"] = copy.deepcopy(
                repeated_presentation["body"]["braided_replays"][0][
                    "presentation"])
        repeated_presentation["result_id"] = (
            FAMILY_INDEPENDENT_C6._content_id(
                FAMILY_INDEPENDENT_C6.RESULT_PREFIX,
                FAMILY_INDEPENDENT_C6.RESULT_TAG,
                repeated_presentation["body"]))
        reject(
            lambda: FAMILY_INDEPENDENT_C6.validate_result(
                repeated_presentation),
            "a repeated presentation in persisted independent C6 evidence")
        repeated_receipt = copy.deepcopy(independent_c6_execution.result)
        repeated_receipt["body"]["braided_replays"][1][
            "independent_receipt"] = copy.deepcopy(
                repeated_receipt["body"]["braided_replays"][0][
                    "independent_receipt"])
        repeated_receipt["result_id"] = (
            FAMILY_INDEPENDENT_C6._content_id(
                FAMILY_INDEPENDENT_C6.RESULT_PREFIX,
                FAMILY_INDEPENDENT_C6.RESULT_TAG,
                repeated_receipt["body"]))
        reject(
            lambda: FAMILY_INDEPENDENT_C6.validate_result(repeated_receipt),
            "a repeated receipt in persisted independent C6 evidence")

        # Reconstruct every scalar SP2 through a genuinely separate C7 path.
        # The complete canonical-label minimizer fibre is enumerated once for
        # the common based ring, all monomials are evaluated in one isolated
        # Julia process, and each independent F result is reused by its R
        # children.  Exact agreement is required presentation by presentation;
        # this layer still carries neither independent C6 nor release authority.
        independent_c7_execution = (
            FAMILY_INDEPENDENT_C7.execute_family_independent_c7(
                reloaded_package, identity_execution))
        independent_c7_body = independent_c7_execution.result["body"]
        assert independent_c7_body["fusion_replay_count"] == 2
        assert independent_c7_body["braided_replay_count"] == 4
        assert independent_c7_body["minimizer_count"] == 1
        assert all(
            independent_c7_body[field] is True
            for field in FAMILY_INDEPENDENT_C7._TRUE_FIELDS)
        assert all(
            independent_c7_body[field] is False
            for field in FAMILY_INDEPENDENT_C7._FALSE_FIELDS)
        assert set(identity_execution.artifact_ids).issubset(
            independent_c7_execution.artifact_ids)

        # Candidate admission is a cheap exact join after the mathematical
        # work has closed.  It emits one candidate category record per SP2
        # while retaining every presentation, positive receipt, selection,
        # and origin occurrence.  It does not query a current DB or write.
        admission_execution = (
            FAMILY_ADMISSION.execute_family_candidate_admission(
                reloaded_package, identity_execution))
        admission_body = admission_execution.result["body"]
        assert admission_body["category_count"] == 6
        assert admission_body["fusion_category_count"] == 2
        assert admission_body["braided_category_count"] == 4
        assert admission_body["presentation_count"] == 6
        assert admission_body["origin_occurrence_count"] == 6
        assert all(
            admission_body[field] is True
            for field in FAMILY_ADMISSION._TRUE_FIELDS)
        assert all(
            admission_body[field] is False
            for field in FAMILY_ADMISSION._FALSE_FIELDS)
        assert set(identity_execution.artifact_ids).issubset(
            admission_execution.artifact_ids)

        # Join the completed scientific propositions presentation by
        # presentation.  This stage performs no algebra or orbit search.  It
        # remints ADR-0042 mathematical identities and memberships from the
        # exact spec/logical pairs, computing the common based ring once only
        # after exact N equality, and groups database-facing classes without
        # discarding any presentation or origin evidence.  Fresh-process
        # composite publication/current-view/writer authority remain later
        # boundaries.
        qualification_execution = (
            FAMILY_RELEASE_QUALIFICATION.execute_family_release_basis_qualification(
                reloaded_package, identity_execution,
                independent_c6_execution, independent_c7_execution,
                admission_execution))
        qualification_body = qualification_execution.result["body"]
        assert qualification_body["presentation_count"] == 6
        assert qualification_body["membership_count"] == 6
        assert qualification_body["assurance_count"] == 6
        assert qualification_body["category_class_count"] == 6
        assert qualification_body["fusion_category_class_count"] == 2
        assert qualification_body["braided_category_class_count"] == 4
        assert qualification_body["origin_occurrence_count"] == 6
        assert all(
            qualification_body[field] is True
            for field in FAMILY_RELEASE_QUALIFICATION._TRUE_FIELDS)
        assert all(
            qualification_body[field] is False
            for field in FAMILY_RELEASE_QUALIFICATION._FALSE_FIELDS)
        assert set(reloaded_package.artifact_ids).issubset(
            qualification_execution.artifact_ids)

        # The family-batched remint must be byte-identical to the accepted
        # one-presentation ADR-0042 remint.  This differential is a test-only
        # oracle; production does not repeat the common based-ring work.
        release_module = FAMILY_RELEASE_QUALIFICATION.RELEASE
        reminted_by_membership = {}
        for level in ("F", "R"):
            for assurance in qualification_body["assurances"]:
                assurance_body = assurance["body"]
                if assurance_body["category_level"] != level:
                    continue
                logical_raw = independent_c7_execution.artifact_bytes(
                    assurance_body["logical_presentation"]["artifact_id"])
                logical = CI.loads_exact_json(logical_raw.decode("utf-8"))
                spec_raw = reloaded_package.artifact_bytes(
                    assurance_body["presentation"]["artifact_id"])
                membership_body = assurance_body["membership_claim"][
                    "canonical_identity"]["payload"]
                parent = None
                if level == "R":
                    parent = reminted_by_membership[
                        membership_body["fusion_parent_membership"][
                            "artifact_id"]]
                remint_one = release_module.remint_mathematical_identity
                reminted = remint_one(
                        assurance_body["primary_sp2_identity"], logical,
                        spec_raw, fusion_parent=parent)
                assert CI.compare_identity_for_write(
                    reminted,
                    assurance_body["mathematical_category_identity"])
                membership_ref = (
                    release_module.membership_reference(
                        assurance_body["membership_claim"]))
                reminted_by_membership[membership_ref["artifact_id"]] = (
                    reminted)
        assert len(reminted_by_membership) == 6
        repeated_assurance = copy.deepcopy(qualification_execution.result)
        repeated_assurance["body"]["assurances"].append(copy.deepcopy(
            repeated_assurance["body"]["assurances"][-1]))
        repeated_assurance["qualification_id"] = (
            FAMILY_RELEASE_QUALIFICATION._content_id(
                FAMILY_RELEASE_QUALIFICATION.RESULT_PREFIX,
                FAMILY_RELEASE_QUALIFICATION.RESULT_TAG,
                repeated_assurance["body"]))
        reject(
            lambda: FAMILY_RELEASE_QUALIFICATION.validate_result(
                repeated_assurance),
            "one membership assurance repeated in the family qualification")
        qualification_execution_type = getattr(
            FAMILY_RELEASE_QUALIFICATION,
            "CausalFamilyReleaseQualificationExecution")
        reject(
            lambda: qualification_execution_type({}, {}),
            "a caller-forged family release-qualification capability")

        # Production uses the durable family package as the solver/verifier
        # interface.  Launch a new isolated Python process from only that root;
        # it runs primary identity, independent C6, independent C7, admission,
        # and the release-basis join once, publishes every reachable artifact
        # object first, and publishes one qualification package root last.
        fresh_output_path = os.path.join(
            temporary, "fresh-family-verifier-output.json")
        fresh_driver = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "run_solver_verifier_causal_family_release.py")
        fresh_completed = subprocess.run(
            [
                sys.executable, "-I", fresh_driver,
                "--archive-directory", temporary,
                "--package-id", package["package_id"],
                "--output", fresh_output_path,
            ],
            check=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True)
        assert fresh_completed.returncode == 0, fresh_completed.stderr
        fresh_output_raw = open(fresh_output_path, "rb").read()
        fresh_output = CI.loads_exact_json(fresh_output_raw.decode("utf-8"))
        assert CI.canonical_bytes(fresh_output) == fresh_output_raw
        assert set(fresh_output) == {
            "schema", "release_package_id", "qualification_id",
            "artifact_count", "root_publication",
            "objects_published_before_root",
            "fresh_physical_reload_complete", "released_authority",
            "current_view_authority", "writer_authority",
            "product_authority",
        }
        assert fresh_output["schema"] == (
            "scientific-causal-family-fresh-verifier-output@v1-candidate")
        assert fresh_output["root_publication"] == "PUBLISHED"
        assert fresh_output["objects_published_before_root"] is True
        assert fresh_output["fresh_physical_reload_complete"] is True
        assert all(fresh_output[field] is False for field in (
            "released_authority", "current_view_authority",
            "writer_authority", "product_authority"))
        fresh_release_package = FAMILY_RELEASE_PACKAGE.load_package(
            temporary, fresh_output["release_package_id"])
        fresh_package_body = fresh_release_package.document["body"]
        assert fresh_output["artifact_count"] == len(
            fresh_release_package.artifact_ids)
        assert fresh_package_body["source_package"] == (
            CONTRACT.artifact_reference(
                package["package_id"], FAMILY_PACKAGE.SCHEMA,
                CI.canonical_bytes(package)))
        assert all(
            fresh_package_body[field] is True
            for field in FAMILY_RELEASE_PACKAGE._TRUE_FIELDS)
        assert all(
            fresh_package_body[field] is False
            for field in FAMILY_RELEASE_PACKAGE._FALSE_FIELDS)
        assert fresh_release_package.qualification == (
            qualification_execution.result)
        assert fresh_output["qualification_id"] == (
            qualification_execution.result["qualification_id"])
        assert set(qualification_execution.artifact_ids).issubset(
            fresh_release_package.artifact_ids)

        # Project every qualified braided category through the new source-
        # blind modular-data lane.  The two symmetric Vec(Z2) braidings remain
        # typed inapplicable; the two semion braidings independently produce
        # exact S/theta/Gauss data.  Poisoned external-source variables are
        # deliberately present and cannot enter either product computation.
        r_assurance_ids = MODULAR_PROJECTION.eligible_r_assurance_ids(
            fresh_release_package)
        assert len(r_assurance_ids) == 4
        modular_projections = []
        modular_domain = []
        inapplicable = 0
        for assurance_id in r_assurance_ids:
            try:
                projection = MODULAR_PROJECTION.execute_projection(
                    fresh_release_package, assurance_id,
                    environment=poisoned_environment)
            except MODULAR_PROJECTION.CausalProductModularProjectionInapplicable:
                inapplicable += 1
                modular_domain.append({
                    "assurance_id": assurance_id,
                    "state": "TYPED_INAPPLICABLE",
                    "projection_id": None,
                })
                continue
            result = projection.result
            assert all(
                result["body"][field] is True
                for field in MODULAR_PROJECTION._TRUE_FIELDS)
            assert all(
                result["body"][field] is False
                for field in MODULAR_PROJECTION._FALSE_FIELDS)
            primary_ref = result["body"]["primary_projection"]
            independent_ref = result["body"]["independent_projection"]
            assert primary_ref["sha256"] == independent_ref["sha256"]
            primary = CI.loads_exact_json(
                projection.artifact_bytes(
                    primary_ref["artifact_id"]).decode("utf-8"))
            assert primary["outcome"] == "PROVED"
            assert primary["source_input_used"] is False
            assert primary["external_mapping_used"] is False
            modular_projections.append(projection)
            modular_domain.append({
                "assurance_id": assurance_id,
                "state": "EXACT_MODULAR_PROJECTION",
                "projection_id": result["projection_id"],
            })
        assert inapplicable == 2
        assert len(modular_projections) == 2
        assert [row["assurance_id"] for row in modular_domain] == list(
            r_assurance_ids)
        assert [row["state"] for row in modular_domain].count(
            "TYPED_INAPPLICABLE") == 2
        assert [row["state"] for row in modular_domain].count(
            "EXACT_MODULAR_PROJECTION") == 2
        assert sorted(
            CI.loads_exact_json(
                projection.artifact_bytes(
                    projection.result["body"]["primary_projection"][
                        "artifact_id"]).decode("utf-8"))[
                            "central_charge_mod_8"]
            for projection in modular_projections) == [[1, 1], [7, 1]]
        if post_modular_projection is not None:
            post_modular_projection(
                temporary, fresh_release_package,
                tuple(modular_projections))
        if post_modular_denominator is not None:
            post_modular_denominator(
                temporary, fresh_release_package,
                tuple(modular_domain), tuple(modular_projections))

        # Withholding one indexed downstream root makes a fresh physical load
        # fail and does not permit a partially available qualification.
        qualification_reference = fresh_package_body["qualification_result"]
        qualification_path = FAMILY_PACKAGE._object_path(
            temporary, qualification_reference["artifact_id"])
        retained_qualification_path = qualification_path + ".withheld-control"
        os.rename(qualification_path, retained_qualification_path)
        try:
            reject(
                lambda: FAMILY_RELEASE_PACKAGE.load_package(
                    temporary, fresh_output["release_package_id"]),
                "a release package with a withheld qualification root")
        finally:
            os.rename(retained_qualification_path, qualification_path)

        # The first real current-view/writer vertical consumes only the fresh
        # causal qualification package.  It performs no category algebra or
        # equivalence search: six complete mathematical identities become six
        # current records, while all presentations, memberships, assurances,
        # and origins remain exact referenced members.  Immutable objects are
        # published before one head-revision root and the single active head is
        # replaced last.  The directory is a candidate product only; every
        # release/product authority field remains false.
        first_product_directory = os.path.join(
            temporary, "candidate-product-first-clean-genesis")
        first_write = CAUSAL_PRODUCT.apply_release_package(
            first_product_directory, temporary,
            fresh_output["release_package_id"],
            expected_head_revision_id=None)
        first_write_body = first_write["body"]
        assert first_write_body["outcome"] == "COMMITTED"
        assert first_write_body["prewrite_current_view_load_count"] == 1
        assert first_write_body["postwrite_fresh_reload_count"] == 1
        assert first_write_body["input_release_package_load_count"] == 1
        assert first_write_body["head_root_publication"] == "PUBLISHED"
        assert first_write_body["active_head_replacement"] == "REPLACED"
        assert first_write_body["commit_response_loss_recovered"] is False
        assert first_write_body["category_algebra_recomputed"] is False
        assert first_write_body["equivalence_recomputed"] is False
        assert first_write_body[
            "declared_source_modes_source_blind"] is True
        assert first_write_body[
            "external_source_influence_closure_established"] is False
        assert all(
            first_write_body[field] is False
            for field in CAUSAL_PRODUCT._FALSE_AUTHORITY_FIELDS)
        first_head_id = first_write_body["active_head"]["artifact_id"]
        first_view = CAUSAL_PRODUCT.open_current_view(
            first_product_directory,
            expected_head_revision_id=first_head_id)
        first_snapshot = first_view.snapshot["body"]
        assert first_snapshot["generation"] == 1
        assert first_snapshot["record_count"] == 6
        assert first_snapshot["fusion_category_count"] == 2
        assert first_snapshot["braided_category_count"] == 4
        assert first_snapshot["physical_presentation_count"] == 6
        assert first_snapshot["logical_presentation_count"] == 6
        assert first_snapshot["membership_count"] == 6
        assert first_snapshot["assurance_occurrence_count"] == 6
        assert first_snapshot["assurance_artifact_count"] == 6
        assert first_snapshot["origin_occurrence_count"] == 6
        assert first_snapshot["origin_artifact_count"] == 6
        assert first_snapshot["release_package_count"] == 1
        assert first_snapshot["source_lanes"] == ["category_coordinates"]
        assert len(first_view.records) == 6

        # Exact retry from the selected head changes no object, root, or
        # active pointer.  Repeating the original request after a lost commit
        # response recognizes its exact immutable old-head/package transition
        # rather than treating the committed write as a stale-head failure.
        retry = CAUSAL_PRODUCT.apply_release_package(
            first_product_directory, temporary,
            fresh_output["release_package_id"],
            expected_head_revision_id=first_head_id)
        assert retry["body"]["outcome"] == "IDEMPOTENT"
        assert retry["body"]["active_head"]["artifact_id"] == first_head_id
        assert retry["body"]["product_mutation_performed"] is False
        assert retry["body"]["commit_response_loss_recovered"] is False
        recovered = CAUSAL_PRODUCT.apply_release_package(
            first_product_directory, temporary,
            fresh_output["release_package_id"],
            expected_head_revision_id=None)
        assert recovered["body"]["outcome"] == "RECOVERED_COMMIT"
        assert recovered["body"]["active_head"]["artifact_id"] == (
            first_head_id)
        assert recovered["body"]["product_mutation_performed"] is False
        assert recovered["body"]["commit_response_loss_recovered"] is True

        # Fault injection at each durable publication boundary leaves either
        # the old empty selector or one exactly recoverable committed head.
        # Retrying never reruns solver, C6, C7, or equivalence work.
        for phase in (
                "object_published", "snapshot_object_published",
                "objects_published", "head_root_published",
                "active_head_staged", "active_head_replaced"):
            interrupted_product = os.path.join(
                temporary, "candidate-product-interrupted-" + phase)

            def stop_at(observed, expected=phase):
                if observed == expected:
                    raise RuntimeError("fault injection at " + observed)

            reject(
                lambda: CAUSAL_PRODUCT.apply_release_package(
                    interrupted_product, temporary,
                    fresh_output["release_package_id"],
                    expected_head_revision_id=None,
                    _publication_observer=stop_at),
                "an injected publication interruption at " + phase)
            interrupted_view = CAUSAL_PRODUCT.open_current_view(
                interrupted_product)
            resumed = CAUSAL_PRODUCT.apply_release_package(
                interrupted_product, temporary,
                fresh_output["release_package_id"],
                expected_head_revision_id=None)
            if phase == "active_head_replaced":
                assert interrupted_view.head is not None
                assert resumed["body"]["outcome"] == "RECOVERED_COMMIT"
            else:
                assert interrupted_view.head is None
                assert resumed["body"]["outcome"] == "COMMITTED"
            assert CAUSAL_PRODUCT.open_current_view(
                interrupted_product).snapshot == first_view.snapshot

        # A second independent empty directory obtains the identical current
        # snapshot and head bytes.  This is a deterministic finite vertical,
        # not the later all-manifest Stage-I genesis claim.
        second_product_directory = os.path.join(
            temporary, "candidate-product-second-clean-genesis")
        second_write = CAUSAL_PRODUCT.apply_release_package(
            second_product_directory, temporary,
            fresh_output["release_package_id"],
            expected_head_revision_id=None)
        assert second_write["body"]["outcome"] == "COMMITTED"
        assert second_write["body"]["active_head"] == (
            first_write_body["active_head"])
        assert second_write["body"]["current_snapshot"] == (
            first_write_body["current_snapshot"])

        # Equal-address unequal-byte state is never selected by first/last
        # writer policy.  The common publisher quarantines it, no active head
        # appears, and the candidate product remains at empty state.
        collision_product_directory = os.path.join(
            temporary, "candidate-product-collision-control")
        (_product, collision_objects, _roots, _active,
         _locks) = CAUSAL_PRODUCT._layout(
             collision_product_directory, create=True)
        outer_package_reference = (
            CAUSAL_PRODUCT._release_package_reference(
                fresh_release_package.document))
        collision_path = CAUSAL_PRODUCT._object_path(
            collision_objects, outer_package_reference["artifact_id"])
        with open(collision_path, "xb") as handle:
            handle.write(b"unequal-collision-control")
            handle.flush()
            os.fsync(handle.fileno())
        reject(
            lambda: CAUSAL_PRODUCT.apply_release_package(
                collision_product_directory, temporary,
                fresh_output["release_package_id"],
                expected_head_revision_id=None),
            "an unequal-byte object collision")
        collision_view = CAUSAL_PRODUCT.open_current_view(
            collision_product_directory, expected_head_revision_id=None)
        assert collision_view.head is None
        assert collision_view.snapshot["body"]["record_count"] == 0
        quarantine_directory = collision_product_directory + "-quarantine"
        quarantine_entries = sorted(os.listdir(quarantine_directory))
        assert len(quarantine_entries) == 1
        with open(os.path.join(
                quarantine_directory, quarantine_entries[0],
                "manifest.json"), "rb") as handle:
            collision_manifest = CI.loads_exact_json(
                handle.read().decode("utf-8"))
        assert collision_manifest["address_kind"] == "artifact"
        assert collision_manifest["address"] == (
            outer_package_reference["artifact_id"])
        assert collision_manifest["product_authority"] is False

        missing = dict(witness_bytes)
        missing.pop(next(iter(missing)))
        reject(
            lambda: COVERAGE.execute_scalar_fusion_solution_family_coverage(
                resolved_c8, witness_bytes_by_logical_name=missing),
            "one omitted atlas witness")
        changed = copy.deepcopy(witness_bytes)
        first = next(iter(changed))
        changed[first] = changed[first] + b"\n"
        reject(
            lambda: COVERAGE.execute_scalar_fusion_solution_family_coverage(
                resolved_c8, witness_bytes_by_logical_name=changed),
            "one changed atlas witness")

        # Only after the new source-blind chain and all of its exact quotients
        # are frozen do we read the earlier promoted R2_001 release.  Compare
        # complete scalar coordinate sets modulo display labels and metadata;
        # the baseline never supplies an input, expected root, or route hint to
        # the producer/verifier chain above.
        old_pair_bytes = _frozen_r2_001_pair_bytes()
        new_f = {
            _coordinate_projection(raw, include_r=False)
            for raw in subject_bytes.values()}
        old_f = {
            _coordinate_projection(raw, include_r=False)
            for raw in old_pair_bytes}
        new_fr = {
            _coordinate_projection(raw, include_r=True)
            for raw in global_r_subject_bytes.values()}
        old_fr = {
            _coordinate_projection(raw, include_r=True)
            for raw in old_pair_bytes}
        assert len(new_f) == len(old_f) == 2
        assert len(new_fr) == len(old_fr) == 4
        assert new_f == old_f
        assert new_fr == old_fr

    print(
        "solver_verifier_causal_full_atlas_test: Vec(Z2) returns two exact "
        "F presentations with unique semantic origins; the coverage "
        "candidate and every leaf witness are archived before either object "
        "verifier runs, one immutable batch load feeds separate per-member "
        "verifiers, a later fresh C8 process proves the declared family, "
        "each proved F owns one separately archived two-member R batch whose "
        "dependent child checks never repeat C4, each R batch obtains its own "
        "separately archived count witness and fresh C8 proof, and missing or "
        "changed witnesses fail closed; separately proposed and archived F "
        "and joint F/R partitions replay as two and four exact orbits, then "
        "receipt-only terminal-domain accounting closes every F parent; one "
        "objects-first/root-last finite-family package binds and physically "
        "reopens every attempt, presentation, owner, disposition, C8, "
        "quotient, and accounting object; a fresh standard-library-only "
        "reader independently reconstructs all package/archive bytes, "
        "manifest graphs, returned owner sets, selections, receipt roles, "
        "and causal parent links while explicitly leaving category algebra, "
        "C7/C8 mathematics, identity, admission, and writer authority false; "
        "a subsequent family-scoped exact identity bridge computes each F "
        "SP2 once, reuses it for every R child, independently checks every "
        "saturated character lattice, and proves both directions of the "
        "2-F/4-FR quotient-to-identity partitions; one family-batched "
        "independent C6 process then proves every F once and all four R "
        "children through complete hexagon checks after exact F-parent reuse; "
        "a separate family-batched "
        "C7 implementation then exhausts the canonical-label minimizer fibre "
        "and independently reconstructs all six SP2 identities with no C6 "
        "or release authority; a final light admission "
        "join emits six unique SP2 candidate-category records while retaining "
        "all six presentations, positive receipts, selections, and origins, "
        "without current-view or writer authority; an exact release-basis "
        "join then remints six ADR-0042 memberships using one common-N/common-"
        "based-ring calculation, reproduces the accepted one-presentation "
        "remint byte for byte, and retains six membership assurances in six "
        "mathematical category classes without invoking algebra, orbit search, "
        "current-view, or writer code; a separate isolated Python verifier "
        "then starts only from the durable family package, reproduces that "
        "qualification exactly, publishes its complete reachable artifact "
        "closure objects-first/root-last, reloads it physically, and fails "
        "closed when the qualification object is withheld, while trust, "
        "current-view, release, and writer authority remain false; "
        "the authority-free causal product transaction then consumes that "
        "qualification once, retains six exact category records and all "
        "presentation/membership/assurance/origin edges, publishes immutable "
        "objects before one head root and atomically selects one active head "
        "without category-algebra or equivalence recomputation, proves exact "
        "retry idempotence, stale-head rejection, unequal-byte collision "
        "quarantine, and identical output from a second empty directory; "
        "only "
        "after closure, the complete 2-F/4-FR coordinate sets reproduce the "
        "pinned prior R2_001 release exactly")


if __name__ == "__main__":
    main()
