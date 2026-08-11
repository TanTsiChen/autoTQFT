"""Atomically regenerate the reviewed scalar/A1 semantic seed candidate."""

import os
import tempfile

import canonical_identity as CI
import scalar_a1_release_semantic_seed_manifest as SEED
import solver_verifier_category_v2_release_candidate as RELEASE


def _assert_scientific_constant_differential(document):
    body = document["body"]
    if [row["route"] for row in body["accepted_routes"]] != sorted(
            RELEASE.SUPPORTED_ROUTES):
        raise RuntimeError(
            "semantic seed routes differ from the release implementation")
    profiles = {row["category_level"]: row
                for row in body["accepted_identity_profiles"]}
    for level, descriptor_name in (("F", "math_f"), ("R", "math_r")):
        descriptor = RELEASE._PROFILE_DESCRIPTORS[descriptor_name]
        if (
                profiles[level]["categorical_profile"] !=
                    RELEASE._CATEGORICAL_PROFILES[level] or
                profiles[level]["identity_profile"] !=
                    descriptor["identity_profile"] or
                profiles[level]["equivalence_ruleset"] !=
                    RELEASE._MATHEMATICAL_RULESETS[level]):
            raise RuntimeError(
                "semantic seed identity profile differs from release code")
    seeded_roles = {
        row["category_level"]: row["roles"]
        for row in body["release_role_requirements"]}
    for level in ("F", "R"):
        implementation_roles = [{
            key: value for key, value in row.items() if key != "schema"
        } for row in RELEASE._role_schema(level)]
        if seeded_roles[level] != implementation_roles:
            raise RuntimeError(
                "semantic seed route roles differ from release code")


def main():
    document = SEED.expected_document()
    SEED.validate_document(document)
    _assert_scientific_constant_differential(document)
    raw = CI.canonical_bytes(document)
    directory = os.path.dirname(SEED.DEFAULT_MANIFEST)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".scalar-a1-release-semantic-seed-", suffix=".tmp",
        dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.write(b"\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, SEED.DEFAULT_MANIFEST)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    print(document["manifest_id"])


if __name__ == "__main__":
    main()
