#!/usr/bin/env python3
"""Run the complete causal-family verifier from one durable package."""

import argparse
import os
import sys


# ``python -I`` deliberately omits both PYTHONPATH and the script directory.
# Resolve this driver's checked sibling implementation explicitly so a fresh
# verifier never depends on the caller's session environment.
_PROTOTYPE_DIRECTORY = os.path.dirname(os.path.abspath(__file__))
if _PROTOTYPE_DIRECTORY not in sys.path:
    sys.path.insert(0, _PROTOTYPE_DIRECTORY)

import canonical_identity as CI
import solver_verifier_causal_family_admission as ADMISSION
import solver_verifier_causal_family_identity as IDENTITY
import solver_verifier_causal_family_independent_c6 as C6
import solver_verifier_causal_family_independent_c7 as C7
import solver_verifier_causal_family_release_package as RELEASE_PACKAGE
import solver_verifier_causal_family_release_qualification as QUALIFICATION
import solver_verifier_causal_finite_family_package as SOURCE_PACKAGE


def run(archive_directory, package_id):
    source = SOURCE_PACKAGE.load_package(archive_directory, package_id)
    identity = IDENTITY.execute_family_identity_consistency(source)
    independent_c6 = C6.execute_family_independent_c6(source)
    independent_c7 = C7.execute_family_independent_c7(source, identity)
    admission = ADMISSION.execute_family_candidate_admission(source, identity)
    qualification = QUALIFICATION.execute_family_release_basis_qualification(
        source, identity, independent_c6, independent_c7, admission)
    with open(__file__, "rb") as handle:
        driver_raw = handle.read()
    package, assignments = RELEASE_PACKAGE.build_package(
        qualification, driver_raw)
    publication = RELEASE_PACKAGE.publish_package(
        package, assignments, archive_directory)
    return package, publication


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive-directory", required=True)
    parser.add_argument("--package-id", required=True)
    parser.add_argument("--output", required=True)
    arguments = parser.parse_args()
    package, publication = run(
        os.path.abspath(arguments.archive_directory), arguments.package_id)
    output = {
        "schema": "scientific-causal-family-fresh-verifier-output@v1-candidate",
        "release_package_id": package["package_id"],
        "qualification_id": package["body"]["qualification_result"][
            "artifact_id"],
        "artifact_count": package["body"]["artifact_count"],
        "root_publication": publication["root_publication"],
        "objects_published_before_root": publication[
            "objects_published_before_root"],
        "fresh_physical_reload_complete": publication[
            "fresh_physical_reload_complete"],
        "released_authority": False,
        "current_view_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    raw = CI.canonical_bytes(output)
    with open(os.path.abspath(arguments.output), "xb") as handle:
        handle.write(raw)
    print(
        "run_solver_verifier_causal_family_release: published " +
        package["package_id"])


if __name__ == "__main__":
    main()
