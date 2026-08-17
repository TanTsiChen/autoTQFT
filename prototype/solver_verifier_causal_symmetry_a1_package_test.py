#!/usr/bin/env python3
"""Focused release-evidence and archive controls for the A1 package."""

import copy
import os
import tempfile

import canonical_identity as CI
import solver_verifier_causal_symmetry_a1_attempt as ATTEMPT
import solver_verifier_causal_symmetry_a1_package as PACKAGE
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
FAMILY_RELEASE = os.path.join(
    REPO, "symmetry", "a1_s1_levels_1_4_release_v1")
CROSSPATH_RELEASE = os.path.join(
    REPO, "symmetry", "a1_s1_category_crosspath_level_1_release_v1")


def _exact(path):
    with open(path, "rb") as handle:
        raw = handle.read()
    document = CI.loads_exact_json(raw.decode("utf-8"))
    assert CI.canonical_bytes(document) == raw
    return document


def _primary(level):
    candidate = _exact(os.path.join(
        FAMILY_RELEASE, "members", "level-%04d" % level,
        "construction_replay_identity.json"))["payload"]["candidate"]
    return {
        "schema": ADAPTER.A1.PRIMARY_SCHEMA,
        "level": level,
        "standard_zeta": candidate["standard_zeta"],
        "qfactorial_index_max": candidate["qfactorial_index_max"],
        "spec": candidate["spec"],
        "coverage": candidate["coverage"],
        "producer_checks": candidate["producer_checks"],
    }


def _remint(document):
    document["package_id"] = PACKAGE._package_id(document["body"])
    return document


def _reject(action, label, expected=(TypeError, ValueError, RuntimeError)):
    try:
        action()
    except expected:
        return
    raise AssertionError("A1 family package accepted " + label)


def main():
    original_generate = ADAPTER.A1.generate_primary
    original_verify = ADAPTER.OBJECT.execute_closed_presentation
    original_independent = ADAPTER.A1.independent_replay
    original_spine = ADAPTER.A1.ordinary_spine_integration
    generated = []

    def generate(level, *, environment=None, launch_observer=None):
        assert callable(launch_observer)
        assert all(
            name not in environment
            for name in ADAPTER.A1.FORBIDDEN_BLIND_INPUT_ENVIRONMENT)
        launch_observer()
        generated.append(level)
        return copy.deepcopy(_primary(level))

    def algebra_forbidden(*_args, **_kwargs):
        raise AssertionError("category algebra ran in the causal A1 package")

    ADAPTER.A1.generate_primary = generate
    ADAPTER.OBJECT.execute_closed_presentation = algebra_forbidden
    ADAPTER.A1.independent_replay = algebra_forbidden
    ADAPTER.A1.ordinary_spine_integration = algebra_forbidden
    try:
        with tempfile.TemporaryDirectory() as temporary:
            attempts = [
                ATTEMPT.supervise_a1_member(
                    level, base_directory=temporary,
                    attempt_nonce="a1-package-level-%d" % level,
                    invocation_ordinal=level,
                    environment={
                        "ANYONWIKI_DIR": "/forbidden/anyonwiki",
                        "KAC_BIN": "/forbidden/kac",
                        "KB_DIR": "/forbidden/prior-product",
                    })
                for level in (1, 2, 3, 4)]
            assert generated == [1, 2, 3, 4]

            document, assignments = PACKAGE.build_levels_1_4_package(
                attempts, family_release_directory=FAMILY_RELEASE,
                crosspath_release_directory=CROSSPATH_RELEASE)
            body = document["body"]
            assert body["source_lane"] == "symmetry_coordinates"
            assert body["parameter_points"] == [
                {"level": level} for level in (1, 2, 3, 4)]
            assert body["family_count"] == 1
            assert body["member_count"] == 4
            assert body["braided_presentation_count"] == 4
            assert body["origin_occurrence_count"] == 4
            assert body["family_release_file_count"] == 18
            assert body["crosspath_release_file_count"] == 17
            assert body["members"][0]["level_1_crosspath_replay"] == (
                body["level_1_category_crosspath_replay"])
            assert all(
                row["level_1_crosspath_replay"] is None
                for row in body["members"][1:])
            assert [
                row["complete_f_key_count"] for row in body["members"]] == (
                    [1, 14, 71, 238])
            assert [
                row["complete_r_key_count"] for row in body["members"]] == (
                    [1, 5, 13, 26])
            assert all(body[field] is False for field in PACKAGE._FALSE_FIELDS)

            result = PACKAGE.publish_package(
                document, assignments, temporary)
            assert result["physical_package_replayed"] is True
            assert result["root_publication"] == "PUBLISHED"
            assert result["category_algebra_recomputed"] is False
            assert all(result[field] is False for field in (
                "scientific_authority", "release_authority",
                "writer_authority", "product_authority"))
            loaded = PACKAGE.load_package(
                temporary, document["package_id"])
            assert loaded.document == document
            assert set(loaded.artifact_ids) == {
                row["artifact_id"] for row in body["artifact_index"]}
            assert all(getattr(loaded, field) is False for field in (
                "scientific_authority", "release_authority",
                "writer_authority", "product_authority"))

            repeated = PACKAGE.publish_package(
                document, assignments, temporary)
            assert repeated["root_publication"] == "IDEMPOTENT"
            assert repeated["objects_published"] == 0
            assert repeated["objects_idempotent"] == len(assignments)

            first_reference = body["artifact_index"][0]
            first_path = PACKAGE._object_path(
                temporary, first_reference["artifact_id"])
            retained_path = first_path + ".retained-valid"
            quarantine = os.path.join(temporary, "collision-quarantine")
            os.rename(first_path, retained_path)
            try:
                with open(first_path, "wb") as handle:
                    handle.write(b"unequal-a1-package-collision-control")
                _reject(
                    lambda: PACKAGE.publish_package(
                        document, assignments, temporary,
                        quarantine_directory=quarantine),
                    "an equal-address unequal-byte object",
                    expected=(PACKAGE.ARCHIVE.DurableArchiveCollision,))
            finally:
                os.unlink(first_path)
                os.rename(retained_path, first_path)
            collision_entries = sorted(os.listdir(quarantine))
            assert len(collision_entries) == 1
            collision_manifest = _exact(os.path.join(
                quarantine, collision_entries[0], "manifest.json"))
            assert collision_manifest["address_kind"] == "artifact"
            assert collision_manifest["address"] == (
                first_reference["artifact_id"])
            assert collision_manifest["product_authority"] is False

            root_path = PACKAGE._package_path(
                temporary, document["package_id"])
            retained_root = root_path + ".retained-valid"
            prior_quarantine_entries = set(os.listdir(quarantine))
            os.rename(root_path, retained_root)
            try:
                with open(root_path, "wb") as handle:
                    handle.write(b"unequal-a1-package-root-control")
                _reject(
                    lambda: PACKAGE.publish_package(
                        document, assignments, temporary,
                        quarantine_directory=quarantine),
                    "an equal-address unequal-byte package root",
                    expected=(PACKAGE.ARCHIVE.DurableArchiveCollision,))
            finally:
                os.unlink(root_path)
                os.rename(retained_root, root_path)
            new_entries = set(os.listdir(quarantine)) - (
                prior_quarantine_entries)
            assert len(new_entries) == 1
            root_collision_manifest = _exact(os.path.join(
                quarantine, new_entries.pop(), "manifest.json"))
            assert root_collision_manifest["address_kind"] == "manifest"
            assert root_collision_manifest["address"] == document["package_id"]
            assert root_collision_manifest["product_authority"] is False

            changed = copy.deepcopy(document)
            changed["body"]["writer_authority"] = True
            _reject(lambda: PACKAGE.validate_package(_remint(changed)),
                    "writer authority")

            changed = copy.deepcopy(document)
            changed["body"]["members"][0], changed["body"]["members"][1] = (
                changed["body"]["members"][1],
                changed["body"]["members"][0])
            _reject(lambda: PACKAGE.validate_package(_remint(changed)),
                    "noncanonical parameter order")

            changed = copy.deepcopy(document)
            changed["body"]["family_release_occurrences"].pop()
            changed["body"]["family_release_file_count"] -= 1
            _reject(lambda: PACKAGE.validate_package(_remint(changed)),
                    "incomplete released family evidence")

            changed = copy.deepcopy(document)
            extra_raw = CI.canonical_bytes({"unowned_extra": True})
            extra_reference = PACKAGE.CONTRACT.artifact_reference(
                "unowned-a1-package-extra", "test-extra@v1", extra_raw)
            changed["body"]["artifact_index"].append(extra_reference)
            changed["body"]["artifact_index"].sort(
                key=lambda row: row["artifact_id"])
            changed["body"]["artifact_index_sha256"] = (
                PACKAGE._artifact_index_digest(
                    changed["body"]["artifact_index"]))
            _reject(lambda: PACKAGE.validate_package(_remint(changed)),
                    "unowned extra evidence object")

            changed = copy.deepcopy(document)
            changed["body"]["members"][1]["complete_f_key_count"] += 1
            changed = _remint(changed)
            _reject(
                lambda: PACKAGE._validated_assignments(changed, assignments),
                "N/F/R count differing from exact evidence")

            _reject(
                lambda: PACKAGE._validated_assignments(
                    document, assignments[:-1]),
                "missing exact evidence object")

            first_object = body["artifact_index"][0]
            object_path = PACKAGE._object_path(
                temporary, first_object["artifact_id"])
            held = object_path + ".withheld"
            os.rename(object_path, held)
            try:
                _reject(
                    lambda: PACKAGE.load_package(
                        temporary, document["package_id"]),
                    "missing physical package object")
            finally:
                os.rename(held, object_path)
    finally:
        ADAPTER.A1.generate_primary = original_generate
        ADAPTER.OBJECT.execute_closed_presentation = original_verify
        ADAPTER.A1.independent_replay = original_independent
        ADAPTER.A1.ordinary_spine_integration = original_spine

    print(
        "solver_verifier_causal_symmetry_a1_package_test: four source-blind "
        "causal attempts, all exact N/F/R proposals and origins, complete "
        "18-file family evidence, complete 17-file level-one cross-path, "
        "objects-first/root-last replay, idempotence, collision/missing-role "
        "denial, no category algebra, and all authority ceilings passed")


if __name__ == "__main__":
    main()
