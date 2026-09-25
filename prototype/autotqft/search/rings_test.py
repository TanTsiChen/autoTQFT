"""Finite-window L0 manifest, release, replay, and mutation controls."""

import copy
import contextlib
import inspect
import io
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.search import rings as RELEASE


HERE = RELEASE._HERE
MANIFEST = os.path.join(
    HERE, "campaigns", "category_l0_multfree_ranks_1_7_release_v1.json")


def _must_fail(action):
    try:
        action()
    except (ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid category L0 release state was accepted")


def _run_fixture(arguments, *, environment=None):
    print("L0_FIXTURE_STARTED", arguments[0], flush=True)
    # Test-only calls use the same campaign owner with a visibly nonproduction
    # snapshot, not a second Julia command implementation. Fresh public release
    # still requires its exact clean committed source.
    with patch.dict(os.environ, os.environ if environment is None else environment, clear=True):
        with RELEASE._NativeSearch() as native:
            if arguments[0] == "build":
                for rank in range(1, int(arguments[2]) + 1):
                    root = Path(arguments[1], "ranks", "rank-%04d" % rank)
                    plan, _ = RELEASE._plan(native, rank, 8, "0"*40, RELEASE.REFERENCE)
                    RELEASE._run_campaign(native, plan, root)
                    RELEASE._publish(root / "replay.json", RELEASE._replay_campaign(native, plan, root))
            else:
                root = Path(arguments[1])
                result = RELEASE._replay_campaign(native, RELEASE._document(root / "plan.json"), root)
                RELEASE._publish(Path(arguments[2]), result)
    print("L0_FIXTURE_RETURNED", arguments[0], flush=True)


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
        with patch.dict(os.environ, poisoned, clear=True), patch.object(
                RELEASE, "_NativeSearch", side_effect=AssertionError("poisoned invocation launched a worker")):
            for arguments in (["run", "1", evidence], ["compare-replay", evidence]):
                _must_fail(lambda: RELEASE.main(arguments + ["--code-snapshot", snapshot]))
        assert os.listdir(evidence) == []


def _write_repository_canon(root, release_raw, manifest, documents):
    rings = os.path.join(root, "rings")
    os.makedirs(rings, exist_ok=True)
    with open(
            os.path.join(rings, os.path.basename(RELEASE.RELEASE_RELATIVE)),
            "wb") as handle:
        handle.write(release_raw)
    with open(
            os.path.join(rings, os.path.basename(RELEASE.MANIFEST_RELATIVE)),
            "wb") as handle:
        handle.write(CI.canonical_bytes(manifest))
    for rank, document in documents.items():
        with open(
                os.path.join(rings, "rings_rank%d.json" % rank),
                "wb") as handle:
            handle.write(CI.canonical_bytes(document))


def _test_canon(release, states):
    RELEASE._require_source_blind_environment({})
    poisoned = {
        name: "must-not-affect-category-l0-canon"
        for name in RELEASE.FORBIDDEN_BLIND_INPUT_ENVIRONMENT
    }
    _must_fail(lambda: RELEASE._require_source_blind_environment(poisoned))
    RELEASE._validate_worktree_status(b"", allow_writer_targets=False)
    recoverable = (
        b" M rings/rings_rank1.json\0"
        b"?? rings/category_l0_canon_v1.json\0")
    RELEASE._validate_worktree_status(
        recoverable, allow_writer_targets=True)
    _must_fail(lambda: RELEASE._validate_worktree_status(
        recoverable, allow_writer_targets=False))
    _must_fail(lambda: RELEASE._validate_worktree_status(
        b" M prototype/autotqft/search/rings.py\0",
        allow_writer_targets=True))
    _must_fail(lambda: RELEASE._validate_worktree_status(
        b"R  rings/rings_rank1.json\0rings/old.json\0",
        allow_writer_targets=True))

    with tempfile.TemporaryDirectory(
            prefix="autotqft-category-l0-staging-parent-") as temporary:
        nested = os.path.join(temporary, "not-yet-present", "staging")
        RELEASE._create_staging_directory(nested)
        assert os.path.isdir(nested)
        _must_fail(lambda: RELEASE._create_staging_directory(nested))

    release_raw = CI.canonical_bytes(release)
    manifest, documents = RELEASE._derive_canon(
        release, release_raw, states)

    assert manifest["schema"] == RELEASE.CANON_SCHEMA
    assert sorted(documents) == [1, 2, 3, 4]
    assert [documents[rank]["count"] for rank in sorted(documents)] == [
        1, 2, 4, 10]
    assert manifest["total_accepted_based_ring_count"] == 17
    assert all(
        document["schema"] == RELEASE.RANK_SCHEMA and
        document["replay"] == states[rank - 1]["replay_document"] and
        document["checks"]["historical_ring_list_not_used_as_input"]
        for rank, document in sorted(documents.items()))
    RELEASE.validate_canon_documents(
        release, release_raw, manifest, documents)

    # Generated output still satisfies the unchanged wire schemas. Its full
    # reconstruction, not a second output-schema pass, owns ordinary reads.
    for document in (manifest, *documents.values()):
        RELEASE._canon_validator().validate(document)
    with patch.object(RELEASE.VBR, "check", wraps=RELEASE.VBR.check) as independent, \
            patch.object(RELEASE.SPINE, "validate_based_ring_identity",
                         side_effect=AssertionError("fresh identity revalidated itself")):
        RELEASE.validate_canon_documents(release, release_raw, manifest, documents)
        assert independent.call_count == manifest["total_accepted_based_ring_count"]
    for key, value in (("schema", "rings@v1"), ("rank", True), ("count", 0),
                       ("fusion_multiplicity_window_max", 2), ("extra", 1)):
        changed = copy.deepcopy(documents)
        changed[2][key] = value
        _must_fail(lambda: RELEASE.validate_canon_documents(
            release, release_raw, manifest, changed))
    changed = copy.deepcopy(documents)
    changed[2].pop("replay")
    _must_fail(lambda: RELEASE.validate_canon_documents(
        release, release_raw, manifest, changed))
    changed_manifest = copy.deepcopy(manifest)
    changed_manifest["extra"] = 1
    _must_fail(lambda: RELEASE.validate_canon_documents(
        release, release_raw, changed_manifest, documents))

    changed = copy.deepcopy(documents)
    changed[3]["release_binding"]["sha256"] = "1" * 64
    _must_fail(lambda: RELEASE.validate_canon_documents(
        release, release_raw, manifest, changed))

    changed = copy.deepcopy(documents)
    changed[2]["release_binding"]["member_sha256"] = "2" * 64
    _must_fail(lambda: RELEASE.validate_canon_documents(
        release, release_raw, manifest, changed))

    changed = copy.deepcopy(documents)
    changed[4]["replay"]["rings"][0]["N"][0][3] = 2
    _must_fail(lambda: RELEASE.validate_canon_documents(
        release, release_raw, manifest, changed))

    changed = copy.deepcopy(documents)
    changed[1]["checks"]["accepted_ring_list_exact"] = False
    _must_fail(lambda: RELEASE.validate_canon_documents(
        release, release_raw, manifest, changed))

    missing = copy.deepcopy(documents)
    missing.pop(3)
    _must_fail(lambda: RELEASE.validate_canon_documents(
        release, release_raw, manifest, missing))

    changed_manifest = copy.deepcopy(manifest)
    changed_manifest["rank_files"][2]["sha256"] = "3" * 64
    _must_fail(lambda: RELEASE.validate_canon_documents(
        release, release_raw, changed_manifest, documents))

    changed_manifest = copy.deepcopy(manifest)
    changed_manifest["total_accepted_based_ring_count"] = 16
    _must_fail(lambda: RELEASE.validate_canon_documents(
        release, release_raw, changed_manifest, documents))

    _must_fail(lambda: RELEASE.validate_canon_documents(
        release, release_raw + b"\n", manifest, documents))

    changed_release = copy.deepcopy(release)
    changed_release["window_ring_set_sha256"] = "4" * 64
    _must_fail(lambda: RELEASE.validate_canon_documents(
        changed_release, CI.canonical_bytes(changed_release),
        manifest, documents))

    with tempfile.TemporaryDirectory(
            prefix="autotqft-category-l0-repository-") as repository:
        _write_repository_canon(
            repository, release_raw, manifest, documents)
        loaded_manifest, loaded_documents = RELEASE.load_canon(repository)
        assert loaded_manifest == manifest
        assert loaded_documents == documents

        changed_manifest = copy.deepcopy(manifest)
        changed_manifest["rank_files"][0]["sha256"] = "5" * 64
        _write_repository_canon(
            repository, release_raw, changed_manifest, documents)
        _must_fail(lambda: RELEASE.load_canon(repository))

        _write_repository_canon(
            repository, release_raw, manifest, documents)
        missing_path = os.path.join(repository, "rings", "rings_rank3.json")
        os.unlink(missing_path)
        _must_fail(lambda: RELEASE.load_canon(repository))

        _write_repository_canon(
            repository, release_raw, manifest, documents)
        extra_path = os.path.join(repository, "rings", "rings_rank99.json")
        with open(extra_path, "wb") as handle:
            handle.write(CI.canonical_bytes(documents[4]))
        _must_fail(lambda: RELEASE.load_canon(repository))
        os.unlink(extra_path)

        changed_release = copy.deepcopy(release)
        changed_release["producer_runtime"]["julia_version"] = (
            "mutated-test-runtime")
        _write_repository_canon(
            repository, CI.canonical_bytes(changed_release),
            manifest, documents)
        _must_fail(lambda: RELEASE.load_canon(repository))


def _campaign_controls():
    # Historical partial-v2 attempts use their producing source, not an alias
    # that silently changes their search algorithm or counter interpretation.
    _must_fail(lambda: RELEASE._profile({
        "schema": "l0-partial-canonical-exhaustion-plan@v2-candidate",
        "enumerator_ruleset": "enum-multfree@v2-candidate-partial-canonical-lex-pruning"}))
    unused = Mock()
    _must_fail(lambda: RELEASE._plan(unused, 3, 2, "0" * 40,
                                     "PARTIAL_CANONICAL_REFERENCE_V2"))
    unused.partition.assert_not_called()
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            RELEASE.main(["run-partial-v2", "3", "unused", "--code-snapshot", "0" * 40])
        except SystemExit as error:
            assert error.code == 2
        else:
            raise AssertionError("retired search command was accepted")
    for failed in (False, True):
        worker = RELEASE._NativeSearch()
        worker.process = Mock()
        if failed:
            worker.process.wait.side_effect = [subprocess.TimeoutExpired("refused operation", 5), -9]
        else:
            worker.process.wait.return_value = 0
        worker.__exit__(ValueError if failed else None, None, None)
        worker.process.terminate.assert_not_called()
        if failed:
            worker.process.kill.assert_called_once_with()
            assert worker.process.wait.call_args_list[0].kwargs == {"timeout": 5}
            assert worker.process.wait.call_args_list[1].kwargs == {}
        else:
            worker.process.kill.assert_not_called()
            worker.process.wait.assert_called_once_with()
    snapshot = "0" * 40
    with tempfile.TemporaryDirectory(prefix="autotqft-l0-campaign-") as temporary, \
            RELEASE._NativeSearch() as native:
        roots = Path(temporary)
        outputs = []
        expected_counters = {}
        original_attempts = {}
        for profile in (RELEASE.REFERENCE, RELEASE.INCREMENTAL):
            plan, _ = RELEASE._plan(native, 3, 2, snapshot, profile)
            assert "activation_evidence" not in plan and "incremental_associativity_activated" not in plan
            assert all(layout["subtree_count"] == len(layout["subtrees"]) for layout in plan["layouts"])
            rows = RELEASE._rows(plan)
            assert len({row["subtree_id"] for row in rows}) == len(rows)
            root = roots / profile
            partial = RELEASE._run_campaign(native, plan, root, 1)
            assert partial["completed_subtrees"] == 1 and partial["pending_subtrees"] == len(rows) - 1
            assert partial["campaign_state"] == "PARTIAL_NONTERMINAL"
            _must_fail(lambda: RELEASE._replay_campaign(native, plan, root))
            _must_fail(lambda: RELEASE._replay_campaign(native, plan, root, comparison_snapshot="1"*40))
            first_path = root / rows[0]["artifact"]
            first_bytes = first_path.read_bytes()

            # A complete artifact may precede the derived index at interruption.
            RELEASE._prepare_plan(native, plan, root)
            for ordinal, result in native.subtrees([rows[1]], len(rows), "RUN"):
                RELEASE._publish(root / rows[ordinal-1]["artifact"], RELEASE._artifact(plan, rows[ordinal-1], result))
            crash_path = root / rows[1]["artifact"]
            crash_bytes = crash_path.read_bytes()
            assert RELEASE._document(root / "index.json")["items"][1]["state"] == "PENDING"
            resumed = RELEASE._run_campaign(native, plan, root, 1)
            assert resumed["completed_subtrees"] == 3
            assert crash_path.read_bytes() == crash_bytes and first_path.read_bytes() == first_bytes
            index = RELEASE._run_campaign(native, plan, root)
            assert index["pending_subtrees"] == 0 and index["completed_subtrees"] == len(rows)
            inventory = {p: p.read_bytes() for p in root.rglob("*.json")}
            assert RELEASE._run_campaign(native, plan, root) == index
            assert inventory == {p: p.read_bytes() for p in root.rglob("*.json")}
            replay = RELEASE._replay_campaign(native, plan, root)
            assert replay["accepted_ring_count"] == 4
            assert replay["replayed_subtrees"] == len(rows)
            assert all(replay["checks"].values())
            expected_counters[profile] = [RELEASE._document(root / row["artifact"])["counters"] for row in rows]
            if profile == RELEASE.REFERENCE:
                assert index["scientific_exhaustion_claim"] is False
                assert replay["scientific_exhaustion_claim"] is True
            else:
                assert index["candidate_replay_complete"] is False
                assert replay["candidate_replay_complete"] is True
                assert replay["claim_grade"] == "NONAUTHORITATIVE_CANDIDATE_REPLAY"
                assert replay["authorities"] == RELEASE._AUTHORITIES
            outputs.append(replay["rings"])
            replay_path = root / "replay.json"
            assert RELEASE._publish(replay_path, replay)
            assert not RELEASE._publish(replay_path, replay)
            assert RELEASE._document(replay_path) == replay

            for mutate in (
                    lambda p: p["layouts"][0]["subtrees"][0]["prefix"].__setitem__(0, 2),
                    lambda p: p.__setitem__("code_snapshot", "1" * 40),
                    lambda p: p["implementation_sources"][0].__setitem__("sha256", "a" * 64)):
                changed = copy.deepcopy(plan)
                mutate(changed)
                _must_fail(lambda: RELEASE._run_campaign(native, changed, root))
            original_index = (root / "index.json").read_bytes()
            for mutate in (
                    lambda p: p.__setitem__("completed_subtrees", True),
                    lambda p: p["items"].pop(),
                    lambda p: p["items"][0].__setitem__("artifact_sha256", "1" * 64),
                    lambda p: p.__setitem__("extra", 1)):
                changed = copy.deepcopy(index)
                mutate(changed)
                _canonical_write(root / "index.json", changed)
                _must_fail(lambda: RELEASE._status(plan, root))
                (root / "index.json").write_bytes(original_index)

            first_artifact = RELEASE._document(first_path)
            for mutate in (
                    lambda a: a["counters"].__setitem__("nodes", True),
                    lambda a: a["counters"].__setitem__("nodes", a["counters"]["nodes"] + 1),
                    lambda a: a.__setitem__("accepted_leaf_count", True),
                    lambda a: a.__setitem__("prefix", []),
                    lambda a: a.__setitem__("extra", 1)):
                changed = copy.deepcopy(first_artifact)
                mutate(changed)
                _canonical_write(first_path, changed)
                _must_fail(lambda: RELEASE._run_campaign(native, plan, root))
                _must_fail(lambda: RELEASE._replay_campaign(native, plan, root))
                first_path.write_bytes(first_bytes)
            extra = root / "subtrees" / "extra.json"
            extra.write_bytes(first_bytes)
            _must_fail(lambda: RELEASE._status(plan, root))
            extra.unlink()
            first_path.unlink()
            _must_fail(lambda: RELEASE._status(plan, root))
            first_path.write_bytes(first_bytes)

            if profile != RELEASE.REFERENCE:
                changed = copy.deepcopy(plan)
                changed["authorities"]["scientific_authority"] = True
                _must_fail(lambda: RELEASE._prepare_plan(native, changed, root))
            if profile == RELEASE.INCREMENTAL:
                changed = copy.deepcopy(plan)
                changed["execution_profile"] = "another-algorithm"
                _must_fail(lambda: RELEASE._prepare_plan(native, changed, root))
            original_attempts[profile] = (plan, {p.relative_to(root): p.read_bytes() for p in root.rglob("*.json")})
        assert outputs[0] == outputs[1]
        for rank, depth in ((1, 0), (3, 0), (3, 8)):
            plan, _ = RELEASE._plan(native, rank, depth, snapshot, RELEASE.REFERENCE)
            root = roots / ("reference-r%d-d%d" % (rank, depth))
            RELEASE._run_campaign(native, plan, root)
            persisted = RELEASE._document(root / "plan.json")
            replay = RELEASE._replay_campaign(native, persisted, root)
            assert replay["accepted_ring_count"] == (1 if rank == 1 else 4)
            if rank == 3:
                assert replay["rings"] == outputs[0]
            else:
                leaf = replay["rings"][0]
                for mutate in (
                        lambda a: a.__setitem__("rank", True),
                        lambda a: a["dual"].__setitem__(0, True),
                        lambda a: a.__setitem__("aut_order", True),
                        lambda a: a.__setitem__("pair_count", False),
                        lambda a: a["N"][0].__setitem__(3, True),
                        lambda a: a["N"][0].__setitem__(3, 1.0)):
                    changed = copy.deepcopy(leaf)
                    mutate(changed)
                    _must_fail(lambda: RELEASE._leaf_based_ring_identity(changed))
        duplicate = roots / "duplicate.json"
        duplicate.write_bytes(b'{"schema":"x","schema":"y"}')
        _must_fail(lambda: RELEASE._document(duplicate))
        real = roots / "real"
        real.mkdir()
        linked = roots / "linked"
        linked.symlink_to(real)
        _must_fail(lambda: RELEASE._run_campaign(native, plan, linked))
        depots = [roots / "depot1", roots / "depot2" / "future"]
        for target in (RELEASE._ROOT, roots, depots[0], depots[0] / "result", depots[1].parent):
            _must_fail(lambda: RELEASE._external(target, depots))
        assert RELEASE._external(roots / "other", depots) == (roots / "other").resolve()
    print("L0_CAMPAIGN_CONTROLS_PASS reference/incremental/full recovery/replay/negative controls", flush=True)

    # Native thread count changes scheduling only. A closed progress consumer
    # must not change any accepted ring, counter or complete replay obligation.
    process_factory = RELEASE.subprocess.Popen
    def closed_progress(*args, **kwargs):
        kwargs["stderr"] = subprocess.PIPE
        process = process_factory(*args, **kwargs)
        process.stderr.close()
        return process
    with tempfile.TemporaryDirectory(prefix="autotqft-l0-threaded-") as temporary, \
            patch.dict(os.environ, {"JULIA_NUM_THREADS": "2"}), \
            patch.object(RELEASE.subprocess, "Popen", side_effect=closed_progress), \
            RELEASE._NativeSearch() as native:
        for profile in (RELEASE.REFERENCE, RELEASE.INCREMENTAL):
            plan, _ = RELEASE._plan(native, 3, 2, snapshot, profile)
            root = Path(temporary, profile)
            RELEASE._run_campaign(native, plan, root)
            assert RELEASE._replay_campaign(native, plan, root)["rings"] == outputs[0]
            assert [RELEASE._document(root / row["artifact"])["counters"] for row in RELEASE._rows(plan)] == expected_counters[profile]
            prior_plan, prior_bytes = original_attempts[profile]
            prior = Path(temporary, "prior-" + profile)
            for relative, raw in prior_bytes.items():
                path = prior / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(raw)
            comparison = RELEASE._replay_campaign(native, prior_plan, prior, comparison_snapshot="1"*40)
            assert comparison["accepted_leaves_equal"] and comparison["counters_equal"]
            assert comparison["accepted_ring_count"] == 4 and comparison["differing_subtrees"] == []
            assert comparison["subtrees_compared"] == len(RELEASE._rows(prior_plan))
            assert comparison["current_attempt"]["plan_id"] != prior_plan["plan_id"]
            assert comparison["authorities"] == RELEASE._AUTHORITIES
            if profile == RELEASE.INCREMENTAL:
                printed = io.StringIO()
                # Exercise the public parser and the real current native calculation.
                # Only fixture snapshot cleanliness and process entry are substituted.
                with patch.object(RELEASE, "_NativeSearch", return_value=contextlib.nullcontext(native)), \
                        patch.object(RELEASE, "_clean_snapshot") as clean, \
                        patch.object(RELEASE, "_require_source_blind_environment"), \
                        patch.object(RELEASE, "_publish", side_effect=AssertionError("comparison wrote evidence")), \
                        contextlib.redirect_stdout(printed):
                    RELEASE.main(["compare-replay", str(prior), "--code-snapshot", "1"*40])
                clean.assert_called_once_with("1"*40)
                assert CI.loads_exact_json(printed.getvalue()) == comparison
            if profile != RELEASE.REFERENCE:
                assert comparison["current_attempt"]["runtime_profile"]["julia_threads"] == 2
                assert prior_plan["runtime_profile"]["julia_threads"] == 1
                # Comparing does not authorize continuation in the old runtime-bound attempt.
                _must_fail(lambda: RELEASE._run_campaign(native, prior_plan, prior))
                _must_fail(lambda: RELEASE._replay_campaign(native, prior_plan, prior))
            for mutate in (
                    lambda p: p.__setitem__("rank", 2),
                    lambda p: p["layouts"][0]["dual"].reverse(),
                    lambda p: p["layouts"][0]["subtrees"][0]["prefix"].__setitem__(0, 1),
                    lambda p: p.__setitem__("requested_prefix_depth", 0),
                    lambda p: p.__setitem__("unaccounted_mathematical_domain", "extra"),
                    lambda p: p.__setitem__("enumerator_ruleset", "not-the-selected-rules")):
                changed = copy.deepcopy(prior_plan)
                mutate(changed)
                body = {k: v for k, v in changed.items() if k not in {"plan_id", "plan_sha256"}}
                digest = RELEASE._sha256(CI.canonical_bytes(body))
                changed.update(plan_sha256=digest, plan_id=RELEASE._PROFILES[profile][5] + "P-sha256-" + digest)
                _must_fail(lambda: RELEASE._replay_campaign(native, changed, prior, comparison_snapshot="1"*40))
            # A complete backend disagreement is reported at its full denominator;
            # a stopped backend never returns a partial successful comparison.
            rows = RELEASE._rows(prior_plan)
            results = [(r["ordinal"], {k: RELEASE._document(prior / r["artifact"])[k]
                       for k in ("counters", "accepted_leaves")}) for r in rows]
            selected = next(i for i, (_, result) in enumerate(results) if result["accepted_leaves"])
            for alter_leaves in (False, True):
                changed = copy.deepcopy(results)
                changed[selected][1]["counters"]["nodes"] += 1
                if alter_leaves:
                    changed[selected][1]["accepted_leaves"].pop()
                    changed[selected][1]["counters"]["accepts"] -= 1
                with patch.object(native, "subtrees", return_value=iter(changed)):
                    unequal = RELEASE._replay_campaign(native, prior_plan, prior, comparison_snapshot="1"*40)
                assert unequal["subtrees_compared"] == len(rows)
                assert unequal["accepted_leaves_equal"] is (not alter_leaves) and not unequal["counters_equal"]
                assert len(unequal["differing_subtrees"]) == 1
            def interrupted(*_args):
                yield results[0]
                raise ValueError("interrupted test kernel")
            with patch.object(native, "subtrees", side_effect=interrupted):
                _must_fail(lambda: RELEASE._replay_campaign(native, prior_plan, prior, comparison_snapshot="1"*40))
            changed = copy.deepcopy(prior_plan)
            changed["implementation_sources"][0]["sha256"] = "f"*64
            _must_fail(lambda: RELEASE._replay_campaign(native, changed, prior, comparison_snapshot="1"*40))
            assert prior_bytes == {p.relative_to(prior): p.read_bytes() for p in prior.rglob("*.json")}
    print("L0_THREAD_AND_FAILED_OBSERVER_PASS", flush=True)


def main():
    _campaign_controls()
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
        _test_canon(release, evidence_states)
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
        try:
            RELEASE._validate_release_with_replayer(
                release, evidence, fresh_replayer=_test_replayer)
        except ValueError as exc:
            assert "persisted L0 index or completed subtree bytes differ" in str(exc)
        else:
            raise AssertionError("changed native subtree was accepted")
        with open(subtree_path, "wb") as handle:
            handle.write(original_subtree)

        RELEASE._validate_release_with_replayer(
            release, evidence, fresh_replayer=_test_replayer)

    print(
        "category_l0_release_test: explicit finite rank/multiplicity scope, "
        "durable rank members, fresh exact subtree replay, independent "
        "based-ring identities, canonical rank publication/read, source poisoning, and mutation rejection pass")


if __name__ == "__main__":
    main()
