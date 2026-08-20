"""Differential controls for the direct current 83/86/88 projections."""

import ast
import os

import scalar_a1_release_direct_profile_subregistries as DIRECT
import scalar_a1_release_direct_release_profile_projection as DIRECT_RELEASE
import scalar_a1_release_current_direct_profile_registry as CURRENT


def main():
    release = DIRECT_RELEASE.compile_direct_release_profile_registry_candidate()
    qualification = (
        DIRECT.compile_direct_qualification_profile_registry_candidate())
    origin = DIRECT.compile_direct_origin_support_profile_registry_candidate()
    current_release = CURRENT.compile_current_release_basis_profile_registry_candidate()
    current_qualification = (
        CURRENT.compile_current_qualification_profile_registry_candidate())
    current_origin = CURRENT.compile_current_origin_support_profile_registry_candidate()

    assert release.document == current_release.document
    assert release.raw == current_release.raw
    assert release.reference == current_release.reference
    assert qualification.document == current_qualification.document
    assert qualification.raw == current_qualification.raw
    assert qualification.reference == current_qualification.reference
    assert origin.document == current_origin.document
    assert origin.raw == current_origin.raw
    assert origin.reference == current_origin.reference
    assert len(release._profiles) == DIRECT_RELEASE.RELEASE_PROFILE_COUNT
    assert len(qualification._profiles) == DIRECT.QUALIFICATION_PROFILE_COUNT
    assert len(origin._profiles) == DIRECT.ORIGIN_SUPPORT_PROFILE_COUNT

    path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "scalar_a1_release_direct_profile_subregistries.py")
    tree = ast.parse(open(path, "rb").read(), filename=path)
    imported = {
        alias.name
        for node in tree.body if isinstance(node, ast.Import)
        for alias in node.names}
    assert (
        "solver_verifier_category_v2_release_qualification_profile_registry"
        not in imported)
    assert (
        "solver_verifier_category_v2_release_origin_support_profile_registry"
        not in imported)

    print(
        "scalar_a1_release_direct_profile_subregistries_test: the direct "
        "snapshot projections reproduce the reviewed current 83-, 86-, and "
        "88-profile stage documents, raw bytes, and references without "
        "importing either historical composed compiler")


if __name__ == "__main__":
    main()
