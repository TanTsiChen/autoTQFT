"""Finite-window L0 manifest, release, replay, and mutation controls."""

import copy
import inspect
import json
import os
import shutil
import subprocess
import tempfile

from autotqft.evidence import exact_json as CI
import category_l0_release as RELEASE


HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST = os.path.join(
    HERE, "campaigns", "category_l0_multfree_ranks_1_7_release_v1.json")
FIXTURE = os.path.join(HERE, "jl", "category_l0_release_fixture.jl")
CAMPAIGN = os.path.join(HERE, "jl", "l0_exhaustion_campaign.jl")


def _must_fail(action):
    try:
        action()
    except Exception:
        return
    raise AssertionError("invalid category L0 release state was accepted")


def _julia_runtime():
    executable = os.environ.get("JULIA_BIN", "").strip()
    executable = executable or shutil.which("julia") or ""
    project = os.environ.get(
        "JULIA_VERIFY_PROJECT", os.path.join(HERE, "jl")).strip()
    if not executable or not os.path.isdir(project):
        raise AssertionError("category L0 release test requires Julia")
    return executable, project


def _run_fixture(arguments, *, environment=None):
    julia, project = _julia_runtime()
    completed = subprocess.run(
        [
            julia,
            "--project=" + project,
            "--startup-file=no",
            FIXTURE,
            *arguments,
        ],
        cwd=os.path.dirname(HERE),
        env=environment,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False)
    if completed.returncode != 0:
        raise AssertionError(
            completed.stderr.decode("utf-8", errors="replace"))


def _test_replayer(campaign_directory, persisted_bytes):
    with tempfile.TemporaryDirectory(
            prefix="autotqft-category-l0-test-replay-") as temporary:
        output = os.path.join(temporary, "replay.json")
        poisoned = dict(os.environ)
        for name in RELEASE.FORBIDDEN_BLIND_INPUT_ENVIRONMENT:
            poisoned[name] = "must-not-affect-category-l0"
        _run_fixture(
            ["replay", campaign_directory, output],
            environment=poisoned)
        with open(output, "rb") as handle:
            reproduced = handle.read()
        if reproduced != persisted_bytes:
            raise ValueError("test fresh replay bytes differ")


def _test_manifest(largest_rank):
    manifest = copy.deepcopy(RELEASE.load_manifest(MANIFEST))
    manifest["id"] = "category-l0-test-ranks-1-through-%d" % largest_rank
    manifest["coordinate_system"]["categorical_rank_points"] = list(
        range(1, largest_rank + 1))
    return RELEASE.validate_manifest(manifest)


def _canonical_write(path, document):
    with open(path, "wb") as handle:
        handle.write(CI.canonical_bytes(document))


def _governed_source_firewall_test():
    julia, project = _julia_runtime()
    snapshot = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=os.path.dirname(HERE),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
        text=True).stdout.strip()
    with tempfile.TemporaryDirectory(
            prefix="autotqft-category-l0-firewall-") as evidence:
        poisoned = dict(os.environ)
        for name in RELEASE.FORBIDDEN_BLIND_INPUT_ENVIRONMENT:
            poisoned[name] = "forbidden-source-input"
        completed = subprocess.run(
            [
                julia,
                "--project=" + project,
                "--startup-file=no",
                CAMPAIGN,
                "run",
                "1",
                evidence,
                "--code-snapshot",
                snapshot,
            ],
            cwd=os.path.dirname(HERE),
            env=poisoned,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False)
        assert completed.returncode != 0
        assert b"forbidden blind input environment variable" in completed.stderr
        assert os.listdir(evidence) == []


def main():
    released_manifest = RELEASE.load_manifest(MANIFEST)
    assert released_manifest["coordinate_system"] == {
        "categorical_rank_points": [1, 2, 3, 4, 5, 6, 7],
        "fusion_multiplicity_window_max": 1,
        "fusion_coefficient_domain": "integers_0_through_window_max",
        "object_level": "based_ring",
    }
    assert released_manifest["claim_boundaries"] == {
        "all_based_rings_at_listed_coordinates_claimed": True,
        "all_categorifications_claimed": False,
        "unlisted_ranks_claimed": False,
        "fusion_multiplicity_above_window_claimed": False,
        "largest_listed_rank_is_capability_boundary": False,
        "fusion_multiplicity_window_is_permanent_boundary": False,
        "absolute_category_census_claimed": False,
    }
    assert "fresh_replayer" not in inspect.signature(
        RELEASE.build_release).parameters
    assert "fresh_replayer" not in inspect.signature(
        RELEASE.validate_release).parameters
    assert "fresh_replayer" not in inspect.signature(
        RELEASE.validate_release_evidence).parameters
    _governed_source_firewall_test()

    with tempfile.TemporaryDirectory(
            prefix="autotqft-category-l0-release-") as evidence:
        _run_fixture(["build", evidence, "4"])
        manifest = _test_manifest(4)
        release = RELEASE._assemble_release(
            manifest,
            evidence,
            fresh_replayer=_test_replayer,
            producer_runtime={"julia_version": "test-only-julia"})
        assert release["schema"] == RELEASE.RELEASE_SCHEMA
        assert release["claim_grade"] == RELEASE.RELEASE_GRADE
        assert release["code_snapshot"] == "0" * 40
        assert [
            member["categorical_rank"]
            for member in release["members"]
        ] == [1, 2, 3, 4]
        assert [
            member["accepted_ring_count"]
            for member in release["members"]
        ] == [1, 2, 4, 10]
        assert release["total_accepted_based_ring_count"] == 17
        evidence_release, evidence_states = RELEASE.validate_release_evidence(
            release, evidence)
        assert evidence_release == release
        assert [
            state["member"]["categorical_rank"]
            for state in evidence_states
        ] == [1, 2, 3, 4]
        RELEASE._validate_release_with_replayer(
            release, evidence, fresh_replayer=_test_replayer)

        bad_manifest = copy.deepcopy(manifest)
        bad_manifest["coordinate_system"]["categorical_rank_points"] = [1, 3]
        _must_fail(lambda: RELEASE.validate_manifest(bad_manifest))
        bad_manifest = copy.deepcopy(manifest)
        bad_manifest["claim_boundaries"][
            "largest_listed_rank_is_capability_boundary"] = True
        _must_fail(lambda: RELEASE.validate_manifest(bad_manifest))
        bad_manifest = copy.deepcopy(manifest)
        bad_manifest["coordinate_system"][
            "fusion_multiplicity_window_max"] = 2
        _must_fail(lambda: RELEASE.validate_manifest(bad_manifest))

        for mutate in (
                lambda value: value.__setitem__("code_snapshot", "1" * 40),
                lambda value: value.__setitem__(
                    "total_accepted_based_ring_count", 16),
                lambda value: value.__setitem__(
                    "window_ring_set_sha256", "1" * 64),
                lambda value: value["members"][3].__setitem__(
                    "accepted_ring_count", 9),
                lambda value: value["checks"].__setitem__(
                    "all_subtree_covers_freshly_replayed", False)):
            changed = copy.deepcopy(release)
            mutate(changed)
            _must_fail(lambda changed=changed:
                       RELEASE._validate_release_with_replayer(
                           changed, evidence,
                           fresh_replayer=_test_replayer))

        replay_path = os.path.join(
            evidence, "ranks", "rank-0003", "replay.json")
        original = open(replay_path, "rb").read()
        replay = CI.loads_exact_json(original.decode("utf-8"))
        assert RELEASE.validate_l0_replay(replay)
        for key, value in (("rank", True), ("rank", 0), ("dual", []),
                ("aut_order", 0), ("pair_count", True), ("canonical_cellvec", []),
                ("N", []), ("schema", "unrecognized")):
            leaf = copy.deepcopy(replay["rings"][0])
            leaf[key] = value
            _must_fail(lambda leaf=leaf: RELEASE.based_ring_spec_from_l0_leaf(leaf))
        for key, value in (("accepted_ring_count", 0),
                ("accepted_ring_list_sha256", "1"*64), ("rings", [])):
            altered = copy.deepcopy(replay)
            altered[key] = value
            _must_fail(lambda altered=altered: RELEASE.validate_l0_replay(altered))
        replay["accepted_ring_count"] += 1
        _canonical_write(replay_path, replay)
        _must_fail(lambda: RELEASE._validate_release_with_replayer(
            release, evidence, fresh_replayer=_test_replayer))
        with open(replay_path, "wb") as handle:
            handle.write(original)

        plan = CI.loads_exact_json(open(
            os.path.join(evidence, "ranks", "rank-0002", "plan.json"),
            encoding="utf-8").read())
        subtree_relative = plan["layouts"][0]["subtrees"][0]["artifact"]
        subtree_path = os.path.join(
            evidence, "ranks", "rank-0002", *subtree_relative.split("/"))
        original_subtree = open(subtree_path, "rb").read()
        subtree = CI.loads_exact_json(original_subtree.decode("utf-8"))
        subtree["counters"]["nodes"] += 1
        _canonical_write(subtree_path, subtree)
        _must_fail(lambda: RELEASE._validate_release_with_replayer(
            release, evidence, fresh_replayer=_test_replayer))
        with open(subtree_path, "wb") as handle:
            handle.write(original_subtree)

        RELEASE._validate_release_with_replayer(
            release, evidence, fresh_replayer=_test_replayer)

    print(
        "category_l0_release_test: explicit finite rank/multiplicity scope, "
        "durable rank members, fresh exact subtree replay, independent "
        "based-ring identities, source poisoning, and mutation rejection pass")


if __name__ == "__main__":
    main()
