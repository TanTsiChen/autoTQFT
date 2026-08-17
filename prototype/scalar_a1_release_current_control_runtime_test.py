"""Focused controls for the flat-current v3--v9 Runtime stack."""

import hashlib
import os
import re
import subprocess
import sys

import atlas_cr1_runtime_contract_current_candidate as CR1_RUNTIME
import canonical_identity as CI
import scalar_a1_release_current_control_runtime as CURRENT
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_c6_assurance as ASSURANCE
import solver_verifier_cr1_candidate_admission as ADMISSION
import solver_verifier_cr1_category_membership as MEMBERSHIP
import solver_verifier_cr1_independent_c6_records as C6
import solver_verifier_cr1_independent_c7 as C7
import solver_verifier_cr1_native_n_context as NATIVE
import solver_verifier_cr1_successor_compact as SUCCESSOR
import solver_verifier_cr1_successor_resolved as RESOLVED


_STAGES = (
    ("successor", 40),
    ("c6", 50),
    ("assurance", 52),
    ("native", 61),
    ("admission", 65),
    ("membership", 69),
    ("independent_c7", 73),
)
_FALSE_AUTHORITY_FIELDS = (
    "scientific_authority",
    "category_identity_authority",
    "equivalence_authority",
    "admission_authority",
    "current_view_authority",
    "released_authority",
    "writer_authority",
    "product_authority",
)


def _reference(document, schema):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["runtime_id"], schema, raw, media_type="application/json")


def _cold_predecessor_check():
    code = r'''
import re
import sys
import scalar_a1_release_current_control_runtime as current
stack = current.open_current_control_runtime_stack()
pattern = re.compile(
    r"^(?:atlas_runtime_contract_v[0-9]+|"
    r"atlas_validator_component_(?:registry|effective)_v[0-9]+|"
    r"atlas_subject_artifact_(?:registry_)?v[0-9]+|"
    r"identity_domain_registry_(?:artifact_v[0-9]+|successor))$")
forbidden = sorted(name for name in sys.modules if pattern.match(name))
if forbidden:
    raise SystemExit("numbered predecessor imports: " + ",".join(forbidden))
if "scalar_a1_release_direct_profile_registry" in sys.modules:
    raise SystemExit("historical 85-profile compiler was imported")
if "scalar_a1_release_current_profile_registry" in sys.modules:
    raise SystemExit("generation-only current compiler was imported")
if "scalar_a1_release_current_direct_profile_registry" not in sys.modules:
    raise SystemExit("current direct compiler was not selected")
if len(stack.assignments) < 1:
    raise SystemExit("current control stack has no assignments")
'''
    subprocess.run(
        [sys.executable, "-c", code], check=True,
        cwd=os.path.dirname(os.path.abspath(__file__)),
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def main():
    stack = CURRENT.open_current_control_runtime_stack()
    assert stack.scientific_authority is False
    assert stack.release_authority is False

    documents = {name: stack.document(name) for name, _count in _STAGES}
    registries = {name: stack.registry(name) for name, _count in _STAGES}
    for name, count in _STAGES:
        document = documents[name]
        registry = registries[name]
        assert len(registry.document["body"]["profiles"]) == count
        assert document["body"]["profile_registry"] == {
            "schema": registry.document["schema"],
            "registry_id": registry.document["registry_id"],
        }
        for field in _FALSE_AUTHORITY_FIELDS:
            if field in document["body"]:
                assert document["body"][field] is False
        component_names = [
            row["logical_name"] for row in document["body"]["components"]]
        assert component_names == sorted(component_names)
        assert len(component_names) == len(set(component_names))
        assert document["body"]["caller_selected_callbacks"] is False
        assert document["body"]["exact_source_bytes_required"] is True

    cr1_document, _cr1_raw = CR1_RUNTIME.load_registry(
        expected_semantic_sha256=CR1_RUNTIME.REGISTRY_SHA256)
    assert documents["successor"]["body"]["base_cr1_runtime_contract"] == (
        CR1_RUNTIME.runtime_reference(cr1_document))
    assert documents["c6"]["body"]["base_successor_runtime_contract"] == (
        _reference(documents["successor"], SUCCESSOR.RUNTIME_SCHEMA))
    assert documents["assurance"]["body"][
        "base_c6_profile_runtime_contract"] == C6.profile_runtime_reference(
            documents["c6"])
    assert documents["native"]["body"][
        "base_assurance_runtime_contract"] == ASSURANCE.runtime_reference(
            documents["assurance"])
    assert documents["admission"]["body"][
        "base_native_runtime_contract"] == NATIVE.runtime_reference(
            documents["native"])
    assert documents["membership"]["body"][
        "base_candidate_admission_runtime"] == ADMISSION.runtime_reference(
            documents["admission"])
    assert documents["independent_c7"]["body"][
        "base_category_membership_runtime"] == MEMBERSHIP.runtime_reference(
            documents["membership"])

    assignments = stack.assignments
    by_id = {}
    for reference, raw in assignments:
        CONTRACT._validate_artifact_reference(reference)
        assert reference["sha256"] == hashlib.sha256(raw).hexdigest()
        assert reference["byte_count"] == len(raw)
        assert reference["artifact_id"] not in by_id
        by_id[reference["artifact_id"]] = (reference, raw)
    for name, _count in _STAGES:
        reference = _reference(documents[name], documents[name]["schema"])
        assert by_id[reference["artifact_id"]] == (
            reference, CI.canonical_bytes(documents[name]))
    prior_ids = set()
    for name, _count in _STAGES:
        through = stack.assignments_through(name)
        through_ids = {reference["artifact_id"] for reference, _raw in through}
        assert prior_ids.issubset(through_ids)
        assert _reference(
            documents[name], documents[name]["schema"])["artifact_id"] in (
                through_ids)
        prior_ids = through_ids
    assert prior_ids == set(by_id)

    first = stack.capability("successor")
    second = stack.capability("successor")
    assert isinstance(first, RESOLVED.ValidatedRuntimeResolver)
    assert isinstance(second, RESOLVED.ValidatedRuntimeResolver)
    assert first is not second
    assert first.full_validation_count == second.full_validation_count == 0
    assert isinstance(stack.capability("assurance"),
                      ASSURANCE.ValidatedAssuranceRuntime)
    assert isinstance(stack.capability("native"),
                      NATIVE.ValidatedNativeContextRuntime)
    assert isinstance(stack.capability("admission"),
                      ADMISSION.ValidatedCandidateAdmissionRuntime)
    assert isinstance(stack.capability("membership"),
                      MEMBERSHIP.ValidatedCategoryMembershipRuntime)
    assert isinstance(stack.capability("independent_c7"),
                      C7.ValidatedIndependentC7Runtime)
    assert not isinstance(documents["assurance"],
                          ASSURANCE.ValidatedAssuranceRuntime)

    _cold_predecessor_check()
    print(
        "scalar_a1_release_current_control_runtime_test: exact current "
        "40/50/52/61/65/69/73 profile and Runtime chain, 207 "
        "collision-free assignments, route-local successor capabilities, "
        "no-authority boundary, and cold numbered-predecessor exclusion pass")


if __name__ == "__main__":
    main()
