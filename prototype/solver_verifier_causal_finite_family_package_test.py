"""Cheap structural and adversarial controls for the causal family package."""

import copy

import canonical_identity as CI
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_causal_finite_family_package as PACKAGE
import solver_verifier_contract as CONTRACT
import solver_verifier_normal_return_batch_archive_candidate as BATCH_ARCHIVE
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER


def _assignment(name, schema):
    raw = CI.canonical_bytes({"name": name, "profile": schema})
    return CONTRACT.artifact_reference(name, schema, raw), raw


def _fixture():
    assignments = {}

    def reference(name, schema):
        result, raw = _assignment(name, schema)
        assignments[result["artifact_id"]] = (result, raw)
        return result

    f = reference("package-f-presentation", ADAPTER.FUSION_PRESENTATION_PROFILE)
    r = reference("package-r-presentation", ADAPTER.BRAIDED_PRESENTATION_PROFILE)
    f_origin = reference("package-f-origin", ADAPTER.ORIGIN_SCHEMA)
    r_origin = reference("package-r-origin", ADAPTER.ORIGIN_SCHEMA)
    f_selection = reference("package-f-selection", BATCH_ARCHIVE.SELECTION_SCHEMA)
    r_selection = reference("package-r-selection", BATCH_ARCHIVE.SELECTION_SCHEMA)
    f_receipt = reference("package-f-receipt", CONTRACT.RECEIPT_SCHEMA)
    r_receipt = reference("package-r-receipt", CONTRACT.RECEIPT_SCHEMA)
    f_terminal = reference("package-f-terminal", ATTEMPT.TERMINAL_SCHEMA)
    r_terminal = reference("package-r-terminal", ATTEMPT.TERMINAL_SCHEMA)
    f_coverage = reference("package-f-coverage", CONTRACT.RECEIPT_SCHEMA)
    r_coverage = reference("package-r-coverage", CONTRACT.RECEIPT_SCHEMA)
    f_quotient = reference("package-f-quotient", CONTRACT.RECEIPT_SCHEMA)
    joint_quotient = reference("package-joint-quotient", CONTRACT.RECEIPT_SCHEMA)
    accounting = reference("package-accounting", CONTRACT.RECEIPT_SCHEMA)
    families = [{
        "family_kind": "fusion",
        "parent_fusion_presentation": None,
        "attempt_id": "causal-category-attempt-sha256-" + "1" * 64,
        "terminal_manifest_id":
            "closed-artifact-closure-manifest-sha256-" + "2" * 64,
        "attempt_terminal": f_terminal,
        "terminal_kind": "nonempty_solution_family",
        "presentations": [{
            "presentation": f,
            "selection_qualification": f_selection,
            "verification_receipt": f_receipt,
            "origin_artifacts": [f_origin],
        }],
        "coverage_receipt": f_coverage,
        "family_quotient_receipt": f_quotient,
    }, {
        "family_kind": "braiding",
        "parent_fusion_presentation": f,
        "attempt_id": "causal-category-attempt-sha256-" + "3" * 64,
        "terminal_manifest_id":
            "closed-artifact-closure-manifest-sha256-" + "4" * 64,
        "attempt_terminal": r_terminal,
        "terminal_kind": "nonempty_solution_family",
        "presentations": [{
            "presentation": r,
            "selection_qualification": r_selection,
            "verification_receipt": r_receipt,
            "origin_artifacts": [r_origin],
        }],
        "coverage_receipt": r_coverage,
        "family_quotient_receipt": None,
    }]
    document = PACKAGE.build_package(
        source_lane="category_coordinates", families=families,
        global_joint_quotient_receipt=joint_quotient,
        terminal_domain_accounting_receipt=accounting,
        artifact_references=[row[0] for row in assignments.values()])
    return document, tuple(assignments.values())


def _remint(document):
    document["package_id"] = PACKAGE._package_id(document["body"])
    return document


def _rejects(action, label):
    try:
        action()
    except PACKAGE.CausalFiniteFamilyPackageRejected:
        return
    raise AssertionError("causal finite-family package accepted " + label)


def main():
    document, assignments = _fixture()
    assert PACKAGE.validate_package(document) == document
    validated, references, resolver = PACKAGE._validated_assignments(
        document, assignments)
    assert validated == document
    assert set(references) == set(resolver)

    empty_r_families = copy.deepcopy(document["body"]["families"])
    empty_r_families[1]["terminal_kind"] = "empty_solution_domain"
    empty_r_families[1]["presentations"] = []
    empty_r = PACKAGE.build_package(
        source_lane="category_coordinates", families=empty_r_families,
        global_joint_quotient_receipt=None,
        terminal_domain_accounting_receipt=document["body"][
            "terminal_domain_accounting_receipt"],
        artifact_references=document["body"]["artifact_index"])
    assert empty_r["body"]["fusion_presentation_count"] == 1
    assert empty_r["body"]["braided_presentation_count"] == 0
    assert empty_r["body"]["empty_family_count"] == 1

    empty_f_family = copy.deepcopy(document["body"]["families"][0])
    empty_f_family["terminal_kind"] = "empty_solution_domain"
    empty_f_family["presentations"] = []
    empty_f_family["family_quotient_receipt"] = None
    empty_f = PACKAGE.build_package(
        source_lane="category_coordinates", families=[empty_f_family],
        global_joint_quotient_receipt=None,
        terminal_domain_accounting_receipt=document["body"][
            "terminal_domain_accounting_receipt"],
        artifact_references=document["body"]["artifact_index"])
    assert empty_f["body"]["fusion_presentation_count"] == 0
    assert empty_f["body"]["family_count"] == 1
    assert empty_f["body"]["empty_family_count"] == 1

    changed = copy.deepcopy(document)
    changed["body"]["scientific_authority"] = True
    _rejects(lambda: PACKAGE.validate_package(_remint(changed)),
             "scientific authority")

    changed = copy.deepcopy(document)
    changed["body"]["families"].pop()
    changed["body"]["family_count"] = 1
    changed["body"]["braided_presentation_count"] = 0
    _rejects(lambda: PACKAGE.validate_package(_remint(changed)),
             "a positive F parent without one R terminal family")

    changed = copy.deepcopy(document)
    changed["body"]["families"][1]["terminal_kind"] = "empty_solution_domain"
    changed["body"]["empty_family_count"] = 1
    _rejects(lambda: PACKAGE.validate_package(_remint(changed)),
             "an empty terminal retaining a presentation")

    changed = copy.deepcopy(document)
    changed["body"]["families"][1]["attempt_id"] = (
        changed["body"]["families"][0]["attempt_id"])
    _rejects(lambda: PACKAGE.validate_package(_remint(changed)),
             "one attempt assigned to two mathematical families")

    changed = copy.deepcopy(document)
    changed["body"]["families"][1]["family_quotient_receipt"] = (
        changed["body"]["global_joint_quotient_receipt"])
    _rejects(lambda: PACKAGE.validate_package(_remint(changed)),
             "a per-parent R quotient in place of the global joint quotient")

    changed = copy.deepcopy(document)
    changed["body"]["global_joint_quotient_receipt"] = None
    _rejects(lambda: PACKAGE.validate_package(_remint(changed)),
             "a positive braided union without its global quotient")

    changed = copy.deepcopy(document)
    omitted = changed["body"]["families"][0]["presentations"][0][
        "verification_receipt"]["artifact_id"]
    changed["body"]["artifact_index"] = [
        row for row in changed["body"]["artifact_index"]
        if row["artifact_id"] != omitted]
    changed["body"]["artifact_index_sha256"] = PACKAGE._artifact_index_digest(
        changed["body"]["artifact_index"])
    _rejects(lambda: PACKAGE.validate_package(_remint(changed)),
             "a role missing from the exact object index")

    changed = copy.deepcopy(document)
    changed["body"]["artifact_index"].reverse()
    changed["body"]["artifact_index_sha256"] = PACKAGE._artifact_index_digest(
        changed["body"]["artifact_index"])
    _rejects(lambda: PACKAGE.validate_package(_remint(changed)),
             "a noncanonical artifact index")

    _rejects(
        lambda: PACKAGE._validated_assignments(document, assignments[:-1]),
        "an incomplete exact object assignment set")
    _rejects(
        lambda: PACKAGE._validated_assignments(
            document, assignments + (assignments[0],)),
        "a repeated exact object assignment")

    print(
        "solver_verifier_causal_finite_family_package_test: one fusion "
        "family, exactly one R terminal per positive F parent, complete "
        "positive and empty F/R terminal semantics, complete presentation/"
        "owner dispositions, C8/quotient/accounting roles, "
        "canonical exact-object indexing, collision denial, and all "
        "identity/admission/writer/scientific authority ceilings passed")


if __name__ == "__main__":
    main()
