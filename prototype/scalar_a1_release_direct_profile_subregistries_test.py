"""Differential controls for the direct 80/83/85-profile projections."""

import ast
import os

import scalar_a1_release_direct_profile_subregistries as DIRECT
import scalar_a1_release_direct_release_profile_projection as DIRECT_RELEASE
import solver_verifier_category_v2_release_origin_support_profile_registry \
    as OLD_ORIGIN
import solver_verifier_category_v2_release_profile_registry as OLD_RELEASE
import solver_verifier_category_v2_release_qualification_profile_registry \
    as OLD_QUALIFICATION


def main():
    release = DIRECT_RELEASE.compile_direct_release_profile_registry_candidate()
    qualification = (
        DIRECT.compile_direct_qualification_profile_registry_candidate())
    origin = DIRECT.compile_direct_origin_support_profile_registry_candidate()
    old_qualification = (
        OLD_QUALIFICATION.
        compile_category_v2_release_qualification_profile_registry_candidate())
    old_origin = (
        OLD_ORIGIN.
        compile_category_v2_release_origin_support_profile_registry_candidate())
    old_release = OLD_RELEASE.compile_category_v2_release_profile_registry_candidate()

    assert release.document == old_release.document
    assert release.raw == old_release.raw
    assert release.reference == old_release.reference
    assert qualification.document == old_qualification.document
    assert qualification.raw == old_qualification.raw
    assert qualification.reference == old_qualification.reference
    assert origin.document == old_origin.document
    assert origin.raw == old_origin.raw
    assert origin.reference == old_origin.reference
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
        "snapshot projections reproduce the reviewed 80-, 83-, and 85-profile "
        "documents, raw bytes, and references without importing either "
        "historical composed compiler")


if __name__ == "__main__":
    main()
