"""Adversarial controls for candidate-centered equivalence and novelty v1."""

import copy
import json
import os
import subprocess
import tempfile

import jsonschema

import candidate_equivalence as EQ
import discovery_campaign as CAMPAIGN
import first_positive as POSITIVE
import novelty_dossier as NOVELTY
import theory_candidate as CANDIDATE


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def _write_json(path, document):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=1, sort_keys=True)
        handle.write("\n")


def _write_text(path, text):
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def _must_fail(action, errors=(ValueError, jsonschema.ValidationError)):
    try:
        action()
    except errors:
        return
    raise AssertionError("off-contract novelty evidence was accepted")


def _snapshot():
    return {
        "commit_sha": subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=REPO, text=True).strip(),
        "tree_sha": subprocess.check_output(
            ["git", "rev-parse", "HEAD^{tree}"],
            cwd=REPO, text=True).strip(),
        "worktree_state": "clean",
    }


def _rename_spec(document):
    rename = {"1": "u", "a": "x", "b": "y"}
    out = copy.deepcopy(document)
    out["labels"] = [rename[label] for label in document["labels"]]
    out["unit"] = rename[document["unit"]]
    out["N"] = [
        [rename[a], rename[b], rename[c], n]
        for a, b, c, n in document["N"]
    ]
    out["F"] = {
        "|".join(rename[value] for value in key.split("|")): item
        for key, item in document["F"].items()
    }
    out["R"] = {
        "|".join(rename[value] for value in key.split("|")): item
        for key, item in document["R"].items()
    }
    out["ring"] = "renamed-z3"
    out["cat"] = "renamed-z3-control"
    return out


def _conjugate_braiding(document):
    out = copy.deepcopy(document)
    for value in out["R"].values():
        value["root_index"] = 3 - value["root_index"]
    out["cat"] = "opposite-braiding-control"
    return out


def _matrix_indexed(document):
    out = copy.deepcopy(document)
    out["indexing"] = "multiplicity@v2"
    out["F"] = {
        key + "|1|1|1|1": value
        for key, value in out["F"].items()
    }
    out["R"] = {
        key + "|1|1": value
        for key, value in out["R"].items()
    }
    return out


def _artifact(root, relative):
    return NOVELTY._artifact(root, relative)[2]


def _spec_artifact(root, relative, layer=None):
    document = json.load(open(os.path.join(root, relative)))
    result = {
        **_artifact(root, relative),
        "schema": document["schema"],
        "indexing": document["indexing"],
    }
    if layer is not None:
        result.update({
            "artifact_layer": layer,
            "source_assertion": False,
        })
    return result


def _source_snapshot(source_id):
    manifest = json.load(open(os.path.join(REPO, "sources", "manifest.json")))
    source = manifest["sources"][source_id]
    if source_id in {"anyonwiki", "gannon_hoehn"}:
        return {
            "identity_kind": "tree_sha256",
            "identity": source["tree_root_contract"]["id"],
            "sha256": source["tree_sha256"],
        }
    capture = source["source_capture_snapshot"]
    return {
        "identity_kind": "source_capture_sha256",
        "identity": capture["schema"],
        "sha256": capture["sha256"],
    }


def _inventory(root, source_id, spec_file, tag=""):
    raw_file = "references/%s%s.raw" % (source_id, tag)
    replay_file = "references/%s%s.replay" % (source_id, tag)
    _write_text(
        os.path.join(root, raw_file),
        "synthetic source-local record for %s\n" % source_id)
    _write_text(
        os.path.join(root, replay_file),
        "synthetic source-local enumeration replay for %s\n" % source_id)
    own = source_id == "own_canon"
    body = {
        "authority": NOVELTY.INVENTORY_AUTHORITY,
        "universe_role": "own_canon" if own else "external_source",
        "source_id": source_id,
        "source_snapshot": (
            {
                "identity_kind": "clean_own_canon_snapshot",
                "identity": "synthetic-own-canon@test",
                "sha256": "1" * 64,
            } if own else _source_snapshot(source_id)),
        "enumeration": {
            "declared_scope_complete": True,
            "source_local_record_count": 1,
            "source_local_identity_preserved": True,
            "deduplicated_before_accounting": False,
            "replay_claim": {
                "implementation_id": "synthetic-inventory-replay@test",
                "claimed_outcome": "SOURCE_LOCAL_ENUMERATION_REPLAYED",
                "artifact": _artifact(root, replay_file),
            },
        },
        "records": [{
            "record_id": source_id + ":record:1",
            "raw_source_record": {
                "artifact": _artifact(root, raw_file),
                "locator": "record:1",
            },
            "parse_state": (
                "OWN_CANON_PRESENT" if own else "SOURCE_PRESENT_PARSED"),
            "comparison_presentation": {
                "state": "AVAILABLE",
                "artifact": _spec_artifact(
                    root, spec_file,
                    "own_canon" if own else "validation_derived"),
            },
        }],
    }
    inventory = NOVELTY.seal_inventory(body, root=root)
    relative = "references/%s%s.inventory.json" % (source_id, tag)
    _write_json(os.path.join(root, relative), inventory)
    return relative


def _literature(root, spec_file):
    citation_file = "references/literature.raw"
    replay_file = "references/literature.replay"
    _write_text(
        os.path.join(root, citation_file),
        "synthetic versioned literature record\n")
    _write_text(
        os.path.join(root, replay_file),
        "synthetic literature query/result replay claim\n")
    body = {
        "authority": NOVELTY.LITERATURE_AUTHORITY,
        "scope_version": "synthetic-literature-scope@test",
        "cutoff_date": "2026-07-27",
        "methods": [{
            "method_id": "synthetic-query@test",
            "kind": "expert_curated",
            "query_or_procedure": "test-only fixed reference list",
        }],
        "inclusion_criteria": ["test-only category record"],
        "exclusion_criteria": [],
        "enumeration": {
            "declared_scope_complete": True,
            "result_count": 1,
            "record_identity_preserved": True,
            "deduplicated_before_accounting": False,
            "replay_claim": {
                "implementation_id": "synthetic-literature-replay@test",
                "claimed_outcome": (
                    "LITERATURE_QUERY_RESULT_ENUMERATION_REPLAYED"),
                "artifact": _artifact(root, replay_file),
            },
        },
        "records": [{
            "record_id": "literature:record:1",
            "citation": {
                "stable_identity": "synthetic-citation@test",
                "artifact": _artifact(root, citation_file),
            },
            "comparison_presentation": {
                "state": "AVAILABLE",
                "artifact": _spec_artifact(root, spec_file),
            },
        }],
        "search_miss_semantics": (
            "absence_from_this_versioned_search_is_not_a_theorem_of_"
            "absolute_novelty"),
        "absolute_novelty_claim": False,
    }
    scope = NOVELTY.seal_literature_scope(body, root=root)
    relative = "references/literature.scope.json"
    _write_json(os.path.join(root, relative), scope)
    return relative


def _prepare_positive(root, exact_file):
    candidate = CANDIDATE.build_envelope(
        root,
        exact_file,
        "claimed_exact_presentation",
        "application/json",
        "spec@v3",
        "category_coordinate",
        "exact_solver",
        "novelty-dossier-test@v1",
        "scalar@v1",
        "braided_fusion_category",
        ["reference_scoped_novelty"])
    candidate_file = "candidate.json"
    _write_json(os.path.join(root, candidate_file), candidate)
    campaign = CAMPAIGN.build_campaign(
        root, candidate_file, _snapshot(), repo=REPO)
    campaign_file = "campaign.json"
    _write_json(os.path.join(root, campaign_file), campaign)
    output_dir = os.path.join(root, "positive")
    POSITIVE.run(
        os.path.join(root, campaign_file), root=root,
        output_dir=output_dir, repo=REPO)
    result_file = "positive/" + POSITIVE.RESULT_FILE
    replay_file = "positive/first_positive_replay.json"
    POSITIVE.replay(
        os.path.join(root, result_file),
        os.path.join(root, campaign_file),
        root=root,
        output_path=os.path.join(root, replay_file),
        repo=REPO)
    return campaign_file, result_file, replay_file, (
        "positive/" + POSITIVE.POSITIVE_SPEC_FILE)


def main():
    fixture = os.path.join(
        HERE, "fixtures", "scalar_refinement_z3_parent.spec.json")
    _must_fail(lambda: EQ._new_output_path(
        REPO, "kb/off-contract-candidate-equivalence.json"))
    _must_fail(lambda: EQ._new_output_path(
        os.path.join(REPO, "prototype"),
        "fixtures/off-contract-candidate-equivalence.json"))
    with tempfile.TemporaryDirectory(
            prefix="autotqft-novelty-dossier-") as root:
        os.makedirs(os.path.join(root, "payloads"))
        os.makedirs(os.path.join(root, "references"))
        os.makedirs(os.path.join(root, "comparisons"))
        exact_file = "payloads/candidate.json"
        candidate_spec = json.load(open(fixture))
        _write_json(os.path.join(root, exact_file), candidate_spec)
        campaign_file, result_file, replay_file, verified_spec_file = (
            _prepare_positive(root, exact_file))

        renamed_file = "references/renamed.json"
        distinct_file = "references/distinct.json"
        incomplete_file = "references/incomplete.json"
        matrix_file = "references/matrix.json"
        n_only_nonisomorphic_file = (
            "references/n-only-nonisomorphic.json")
        invalid_based_ring_file = "references/invalid-based-ring.json"
        _write_json(
            os.path.join(root, renamed_file),
            _rename_spec(candidate_spec))
        _write_json(
            os.path.join(root, distinct_file),
            _conjugate_braiding(candidate_spec))
        incomplete = copy.deepcopy(candidate_spec)
        incomplete["R"] = {}
        _write_json(os.path.join(root, incomplete_file), incomplete)
        _write_json(
            os.path.join(root, matrix_file),
            _matrix_indexed(candidate_spec))
        n_only_nonisomorphic = {
            "schema": "spec@v3",
            "indexing": "scalar@v1",
            "labels": ["1", "x"],
            "unit": "1",
            "N": [
                ["1", "1", "1", 1],
                ["1", "x", "x", 1],
                ["x", "1", "x", 1],
                ["x", "x", "1", 1],
            ],
            "F": {},
            "R": {},
            "ring": "incomplete-z2-control",
            "cat": "not-a-proved-category-control",
            "multiplicity_free": True,
            "unrecognised": [],
        }
        _write_json(
            os.path.join(root, n_only_nonisomorphic_file),
            n_only_nonisomorphic)
        invalid_based_ring = copy.deepcopy(n_only_nonisomorphic)
        invalid_based_ring["N"] = invalid_based_ring["N"][:-1]
        invalid_based_ring["ring"] = "invalid-based-ring-control"
        _write_json(
            os.path.join(root, invalid_based_ring_file),
            invalid_based_ring)

        results = {}
        for name, reference in (
                ("renamed", renamed_file),
                ("distinct", distinct_file),
                ("incomplete", incomplete_file),
                ("matrix", matrix_file),
                ("n_only_nonisomorphic", n_only_nonisomorphic_file),
                ("invalid_based_ring", invalid_based_ring_file)):
            if name == "renamed":
                # Swap the shared reference path only while Julia runs.  The
                # exact result must still use the private snapshot created
                # from the already-hashed renamed bytes, then structural
                # validation sees the restored shared artifact.
                shared_path = os.path.join(root, reference)
                original_raw = open(shared_path, "rb").read()
                replacement_raw = open(
                    os.path.join(root, distinct_file), "rb").read()
                real_run = EQ.subprocess.run
                race_observed = {"driver": False}

                def swap_during_driver(command, *args, **kwargs):
                    is_driver = (
                        isinstance(command, (list, tuple)) and
                        any(os.path.basename(str(part)) ==
                            "candidate_equivalence_driver.jl"
                            for part in command))
                    if not is_driver:
                        return real_run(command, *args, **kwargs)
                    race_observed["driver"] = True
                    invoked_driver = next(
                        str(part) for part in command
                        if os.path.basename(str(part)) ==
                        "candidate_equivalence_driver.jl")
                    assert os.path.realpath(invoked_driver) != os.path.realpath(
                        EQ.DRIVER)
                    with open(shared_path, "wb") as handle:
                        handle.write(replacement_raw)
                    try:
                        return real_run(command, *args, **kwargs)
                    finally:
                        with open(shared_path, "wb") as handle:
                            handle.write(original_raw)

                EQ.subprocess.run = swap_during_driver
                try:
                    evidence = EQ.build_result(
                        root, verified_spec_file, reference,
                        "braided_fusion_category")
                finally:
                    EQ.subprocess.run = real_run
                    with open(shared_path, "wb") as handle:
                        handle.write(original_raw)
                assert race_observed["driver"]
            else:
                evidence = EQ.build_result(
                    root, verified_spec_file, reference,
                    "braided_fusion_category")
            relative = "comparisons/%s.json" % name
            _write_json(os.path.join(root, relative), evidence)
            results[name] = relative

        assert EQ.terminal_outcome(json.load(open(
            os.path.join(root, results["renamed"])))) == "EQUIVALENT"
        assert EQ.terminal_outcome(json.load(open(
            os.path.join(root, results["distinct"])))) == "DISTINCT"
        assert EQ.terminal_outcome(json.load(open(
            os.path.join(root, results["incomplete"])))) == "INDETERMINATE"
        assert EQ.terminal_outcome(json.load(open(
            os.path.join(root, results["matrix"])))) == "UNSUPPORTED"
        n_only_nonisomorphic = json.load(open(os.path.join(
            root, results["n_only_nonisomorphic"])))
        assert EQ.terminal_outcome(n_only_nonisomorphic) == "DISTINCT"
        assert n_only_nonisomorphic["body"]["kernel"]["proof_kind"] == (
            "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION")
        assert NOVELTY._exact_disposition(n_only_nonisomorphic) == (
            "EXACT_NECESSARY_INVARIANT_EXCLUSION")
        EQ.validate_result(n_only_nonisomorphic, root=root)
        invalid_based_ring = json.load(open(os.path.join(
            root, results["invalid_based_ring"])))
        assert EQ.terminal_outcome(invalid_based_ring) == "INPUT_INVALID"

        # The exact process must attest itself.  A sibling observation whose
        # thread facts do not describe the Julia comparison process cannot
        # produce a terminal kernel.
        renamed_evidence = json.load(open(os.path.join(
            root, results["renamed"])))
        mismatched_runtime = copy.deepcopy(
            renamed_evidence["body"]["runtime_attestation"])
        mismatched_runtime["body"]["thread_environment"][
            "julia_threads"] += 1
        mismatch = EQ._run_kernel(
            open(CANDIDATE._payload_path(
                root, verified_spec_file), "rb").read(),
            open(CANDIDATE._payload_path(
                root, renamed_file), "rb").read(),
            "braided_fusion_category",
            mismatched_runtime,
            implementation_snapshot=EQ._implementation_snapshot()[1],
            environment=EQ._scrubbed_environment())
        assert mismatch["outcome"] == "INDETERMINATE"
        assert mismatch["proof_kind"] == "IMPLEMENTATION_FAILURE"

        forged = json.load(open(os.path.join(
            root, results["incomplete"])))
        forged["body"]["kernel"].update({
            "outcome": "DISTINCT",
            "proof_kind": (
                "EXACT_COMPLETE_CHARACTER_LATTICE_ORBIT_SEPARATION"),
            "detail": "forged terminal string without exact replay",
            "evidence": {
                "based_ring_isomorphism_search_exhausted": True,
            },
        })
        forged["equivalence_record_id"] = EQ._record_id(forged["body"])
        _must_fail(lambda: EQ.validate_result(forged, root=root))

        inventory_files = {
            source_id: _inventory(root, source_id, distinct_file)
            for source_id in NOVELTY._SOURCE_IDS
        }
        literature_file = _literature(root, distinct_file)

        # Source-local completeness is not the same proposition as the later
        # cross-source union/entity-resolution closure.  The committed source
        # registry intentionally reports the latter incomplete; a registered
        # source-specific replay must still be allowed to close its own
        # universe after the pinned snapshot binding has been checked.
        anyonwiki_inventory = json.load(open(os.path.join(
            root, inventory_files["anyonwiki"])))
        source_registry = json.load(open(os.path.join(
            REPO, "sources", "manifest.json")))
        assert source_registry["external_union_inventory_status"].startswith(
            "INCOMPLETE:")
        registered = NOVELTY._INVENTORY_VALIDATOR_REGISTRY["anyonwiki"]
        old_universe_replayer = registered["universe_replayer"]
        try:
            registered["universe_replayer"] = (
                lambda inventory, registry, *, root, repo: True)
            validation = NOVELTY._inventory_validation(
                "anyonwiki",
                {
                    "source_id": "anyonwiki",
                    "state": "BOUND",
                },
                anyonwiki_inventory,
                source_registry,
                root=root,
                repo=REPO)
        finally:
            registered["universe_replayer"] = old_universe_replayer
        assert validation["universe_status"] == "REPLAYED_COMPLETE"

        all_item_keys = {
            (source_id, source_id + ":record:1")
            for source_id in NOVELTY._SOURCE_IDS
        } | {("literature", "literature:record:1")}
        all_distinct = {
            key: results["distinct"] for key in all_item_keys}
        dossier = NOVELTY.build_dossier(
            root, campaign_file, result_file, replay_file,
            inventory_files, literature_file, all_distinct, repo=REPO)
        # These are deliberately synthetic one-row manifests.  They exercise
        # item accounting but cannot fabricate inventory completeness: the
        # repository has no registered source-specific or literature-query
        # replay authority yet.
        assert dossier["body"]["mechanical_reference_status"] == (
            "ITEM_DISPOSITIONS_CLOSED_REFERENCE_UNIVERSE_VALIDATION_UNRESOLVED")
        assert dossier["body"]["claim_status"] == (
            "REFERENCE_SCOPED_UNRESOLVED")
        assert all(
            row["universe_status"] == "UNAVAILABLE"
            for row in dossier["body"]["inventory_validation"])
        assert all(
            auth["status"] == "UNRESOLVED"
            for row in dossier["body"]["inventory_validation"]
            for auth in row["record_authentication"])
        assert dossier["body"]["literature_validation"][
            "universe_status"] == "UNAVAILABLE"
        assert all(
            auth["status"] == "UNRESOLVED"
            for auth in dossier["body"]["literature_validation"][
                "record_authentication"])
        assert dossier["body"]["claim_limits"]["absolute_novelty"] == (
            "NOT_CLAIMED")
        assert len(dossier["body"]["dispositions"]) == 5

        assert NOVELTY._reference_status(
            [{
                "source_id": "own_canon",
                "record_id": "own:1",
                "outcome": "EXACT_DISTINCT",
            }],
            True,
            [{
                "source_id": source_id,
                "universe_status": "REPLAYED_COMPLETE",
                "record_authentication": ([{
                    "record_id": "own:1",
                    "status": "AUTHENTICATED",
                }] if source_id == "own_canon" else []),
            } for source_id in NOVELTY._SOURCE_IDS],
            {
                "universe_status": "UNAVAILABLE",
                "record_authentication": [],
            }) == (
                "ITEM_DISPOSITIONS_CLOSED_REFERENCE_UNIVERSE_VALIDATION_UNRESOLVED",
                "REFERENCE_SCOPED_UNRESOLVED")
        assert NOVELTY._reference_status(
            [{
                "source_id": "own_canon",
                "record_id": "own:1",
                "outcome": "EXACT_DISTINCT",
            }],
            True,
            [{
                "source_id": source_id,
                "universe_status": "REPLAYED_COMPLETE",
                "record_authentication": ([{
                    "record_id": "own:1",
                    "status": "AUTHENTICATED",
                }] if source_id == "own_canon" else []),
            } for source_id in NOVELTY._SOURCE_IDS],
            {
                "universe_status": "REPLAYED_COMPLETE",
                "record_authentication": [],
            }) == (
                "CLOSED_ALL_EXACT_DISTINCT",
                "REFERENCE_SCOPED_NOVELTY_ESTABLISHED")

        known_inventory_files = dict(inventory_files)
        known_inventory_files["own_canon"] = _inventory(
            root, "own_canon", renamed_file, tag="-known")
        one_known = dict(all_distinct)
        one_known[("own_canon", "own_canon:record:1")] = results[
            "renamed"]
        known = NOVELTY.build_dossier(
            root, campaign_file, result_file, replay_file,
            known_inventory_files, literature_file, one_known, repo=REPO)
        # Exact equality of two presentations cannot authenticate the
        # untrusted proposal's assertion that its reference belongs to the
        # named own-canon row.  With no registered inventory replayer this is
        # unresolved, not a known-match claim.
        assert known["body"]["claim_status"] == (
            "REFERENCE_SCOPED_UNRESOLVED")
        assert known["body"]["mechanical_reference_status"] == (
            "ITEM_DISPOSITIONS_CLOSED_REFERENCE_UNIVERSE_VALIDATION_UNRESOLVED")
        assert NOVELTY._reference_status(
            [{
                "source_id": "own_canon",
                "record_id": "own:1",
                "outcome": "EXACT_EQUIVALENT",
            }],
            False,
            [{
                "source_id": "own_canon",
                "universe_status": "UNAVAILABLE",
                "record_authentication": [{
                    "record_id": "own:1",
                    "status": "AUTHENTICATED",
                }],
            }],
            {
                "universe_status": "UNAVAILABLE",
                "record_authentication": [],
            }) == (
                "KNOWN_EQUIVALENT",
                "REFERENCE_SCOPED_KNOWN_MATCH")

        missing_inventory = dict(inventory_files)
        del missing_inventory["kac"]
        unresolved = NOVELTY.build_dossier(
            root, campaign_file, result_file, replay_file,
            missing_inventory, literature_file, all_distinct, repo=REPO)
        assert unresolved["body"]["claim_status"] == (
            "REFERENCE_SCOPED_UNRESOLVED")

        no_decision = dict(all_distinct)
        del no_decision[("anyonwiki", "anyonwiki:record:1")]
        unresolved = NOVELTY.build_dossier(
            root, campaign_file, result_file, replay_file,
            inventory_files, literature_file, no_decision, repo=REPO)
        assert unresolved["body"]["claim_status"] == (
            "REFERENCE_SCOPED_UNRESOLVED")

        mutations = []
        false_novel = copy.deepcopy(dossier)
        false_novel["body"]["claim_status"] = (
            "REFERENCE_SCOPED_NOVELTY_ESTABLISHED")
        false_novel["dossier_id"] = NOVELTY._hash_id(
            NOVELTY.DOSSIER_SCHEMA, false_novel["body"])
        mutations.append(false_novel)
        dropped_item = copy.deepcopy(dossier)
        dropped_item["body"]["dispositions"].pop()
        dropped_item["dossier_id"] = NOVELTY._hash_id(
            NOVELTY.DOSSIER_SCHEMA, dropped_item["body"])
        mutations.append(dropped_item)
        global_quotient = copy.deepcopy(dossier)
        global_quotient["body"]["claim_limits"][
            "global_equivalence_quotient"] = "CLAIMED"
        global_quotient["dossier_id"] = NOVELTY._hash_id(
            NOVELTY.DOSSIER_SCHEMA, global_quotient["body"])
        mutations.append(global_quotient)
        fabricated_inventory_closure = copy.deepcopy(dossier)
        for row in fabricated_inventory_closure["body"][
                "inventory_validation"]:
            row.update({
                "universe_status": "REPLAYED_COMPLETE",
                "universe_validator_id": (
                    "self-asserted-one-row-universe-replay@test"),
                "universe_reason": "fabricated closure",
            })
            for auth in row["record_authentication"]:
                auth.update({
                    "status": "AUTHENTICATED",
                    "reason": "fabricated record mapping",
                })
        fabricated_inventory_closure["body"][
            "mechanical_reference_status"] = "CLOSED_ALL_EXACT_DISTINCT"
        fabricated_inventory_closure["body"]["claim_status"] = (
            "REFERENCE_SCOPED_NOVELTY_ESTABLISHED")
        fabricated_inventory_closure["dossier_id"] = NOVELTY._hash_id(
            NOVELTY.DOSSIER_SCHEMA,
            fabricated_inventory_closure["body"])
        mutations.append(fabricated_inventory_closure)
        fabricated_literature_closure = copy.deepcopy(dossier)
        fabricated_literature_closure["body"][
            "literature_validation"].update({
                "universe_status": "REPLAYED_COMPLETE",
                "universe_validator_id": (
                    "self-asserted-literature-universe-replay@test"),
                "universe_reason": "fabricated literature closure",
            })
        for auth in fabricated_literature_closure["body"][
                "literature_validation"]["record_authentication"]:
            auth.update({
                "status": "AUTHENTICATED",
                "reason": "fabricated citation mapping",
            })
        fabricated_literature_closure["body"][
            "mechanical_reference_status"] = "CLOSED_ALL_EXACT_DISTINCT"
        fabricated_literature_closure["body"]["claim_status"] = (
            "REFERENCE_SCOPED_NOVELTY_ESTABLISHED")
        fabricated_literature_closure["dossier_id"] = NOVELTY._hash_id(
            NOVELTY.DOSSIER_SCHEMA,
            fabricated_literature_closure["body"])
        mutations.append(fabricated_literature_closure)
        fabricated_known_match = copy.deepcopy(known)
        fabricated_known_match["body"]["mechanical_reference_status"] = (
            "KNOWN_EQUIVALENT")
        fabricated_known_match["body"]["claim_status"] = (
            "REFERENCE_SCOPED_KNOWN_MATCH")
        fabricated_known_match["dossier_id"] = NOVELTY._hash_id(
            NOVELTY.DOSSIER_SCHEMA, fabricated_known_match["body"])
        mutations.append(fabricated_known_match)
        for mutation in mutations:
            _must_fail(lambda mutation=mutation: NOVELTY.validate_dossier(
                mutation, root=root, repo=REPO))

    print(
        "novelty_dossier_test: exact relabeling, strict separation, "
        "matrix fail-closed, all-source/literature replay accounting, and "
        "mutations pass")


if __name__ == "__main__":
    main()
