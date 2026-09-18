"""Lossless scalar retention, physical failure and exact F/R consumer controls."""

import copy
import os
import tempfile
from pathlib import Path
from unittest.mock import patch

from autotqft.completion import contract as COMPLETION, scalar as SCALAR
from autotqft.evidence import exact_json as CI, reference as REFERENCE
from autotqft.evidence import scalar_batch as ARCHIVE
from autotqft.verification import local_batch as VERIFY
from solver_verifier_contract_test import mint_document_body


def reject(action):
    try:
        action()
    except (ValueError, TypeError, KeyError, RuntimeError):
        return
    raise AssertionError("invalid retained scalar return was accepted")


def category_output(mode, rows, detail="focused direct return"):
    return {
        "schema": SCALAR.CATEGORY_OUTPUT_SCHEMA,
        "authority": "untrusted_coordinate_solver_output_no_verdict_no_coverage_no_identity_no_writer",
        "mode": mode, "execution_outcome": "COMPLETED", "detail": detail,
        "raw_engine_candidates_seen": len(rows), "complete_presentations": copy.deepcopy(rows),
        "scientific_verdict": "NONE", "solution_family_exhaustion_authority": False,
        "empty_locus_authority": False, "exact_equivalence_authority": False,
        "category_identity_authority": False, "admission_authority": False,
        "writer_authority": False, "product_authority": False,
    }


def build_batch():
    # Same complete raw return as the pre-cut archive control, including its
    # duplicate occurrence. The original request/bundle/origin bytes must match.
    parent = {
        "schema": "spec@v3", "indexing": "scalar@v1",
        "ring": "NORMAL_RETURN_BATCH_ARCHIVE_VEC_Z2", "cat": "normal-return-batch-archive-parent",
        "labels": ["1", "x"], "unit": "1",
        "N": [["1", "1", "1", 1], ["1", "x", "x", 1],
              ["x", "1", "x", 1], ["x", "x", "1", 1]],
        "F": {}, "R": {}, "unrecognised": [], "multiplicity_free": True,
    }
    raw = CI.canonical_bytes(parent)
    ref = REFERENCE.build("normal-return-batch-archive-n-parent", "complete-exact-n-presentation@v1", raw)
    prepared = SCALAR.prepare_scalar_fusion(ref, raw, source_mode="synthetic_regression", environment={})
    rows = []
    for index, sign in enumerate((-1, -1, 1), 1):
        child = copy.deepcopy(parent)
        child["F"] = {"x|x|x|x|1|1": {"rat": [sign, 1]}}
        rows.append({"origin_id": "archive/o" + str(index), "spec": child})
    return SCALAR.complete_scalar_return(prepared, category_output(
        "fusion", rows, "focused A(o1,o2 duplicate) plus B(o3) archive return"))


def assignments(batch):
    return [(batch.artifact_reference(key), batch.artifact_bytes(key)) for key in batch.artifact_ids]


def same_batch(first, second):
    assert first.request == second.request and first.bundle == second.bundle
    assert assignments(first) == assignments(second)


def retained(batch):
    with tempfile.TemporaryDirectory() as directory, patch.object(
            SCALAR, "run_category_driver", side_effect=AssertionError("read launched producer")), \
            patch.object(VERIFY, "execute_primary_batch", side_effect=AssertionError("read ran verifier")):
        state = ARCHIVE.archive_batch(batch, directory)
        same_batch(batch, state["batch"])
        reopened = ARCHIVE.load_archive_state(directory, state["manifest_id"])
        same_batch(batch, reopened["batch"])
        assert state["root_reference"] == COMPLETION.bundle_reference(batch.bundle, batch.request)
        assert ARCHIVE.select(reopened["batch"]) == tuple(batch.bundle["body"]["proposals"])
        # Every original object participates in a fresh read. A prior success
        # never authorizes reuse after physical evidence has changed.
        for target in sorted(Path(directory, "objects").iterdir()):
            raw = target.read_bytes()
            with target.open("r+b") as handle:
                handle.write(b"!" if raw[:1] != b"!" else b"?")
            reject(lambda: ARCHIVE.load_archive_state(directory, state["manifest_id"]))
            with target.open("r+b") as handle:
                handle.write(raw)
        same_batch(batch, ARCHIVE.load_archive_state(directory, state["manifest_id"])["batch"])
        return reopened["batch"]


def controls():
    batch = build_batch()
    returned = retained(batch)
    assert sorted(len(row["origin_ids"]) for row in ARCHIVE.select(returned)) == [1, 2]
    assert returned.bundle["body"]["materialization_accounting"]["byte_duplicate_materializations"] == 1
    for chosen in ([], [batch.proposal_ids[0]], list(reversed(batch.proposal_ids))):
        assert [row["proposal_artifact"]["artifact_id"] for row in ARCHIVE.select(batch, chosen)] == sorted(chosen)
    for chosen in ("not-a-list", ["outside"], [batch.proposal_ids[0]] * 2, [None]):
        reject(lambda: ARCHIVE.select(batch, chosen))
    original = assignments(batch)
    # Missing, noncanonical, reminted aliases and undeclared additions must all
    # fail independently of proposal count and of a superficially valid schema.
    for index, (reference, raw) in enumerate(original):
        reject(lambda: ARCHIVE.reconstruct(original[:index] + original[index + 1:]))
        changed = list(original)
        changed[index] = (REFERENCE.build(reference["artifact_id"], reference["artifact_schema"], raw + b" "), raw + b" ")
        reject(lambda: ARCHIVE.reconstruct(changed))
        alias = REFERENCE.build("alias-" + reference["artifact_id"], reference["artifact_schema"], raw)
        changed[index] = (alias, raw)
        reject(lambda: ARCHIVE.reconstruct(changed))
        reject(lambda: ARCHIVE.reconstruct(original + [(alias, raw)]))
    reject(lambda: ARCHIVE.reconstruct(original + original[:1]))
    for change in ("owners", "raw_count", "disposition", "verdict"):
        body = copy.deepcopy(batch.bundle["body"])
        if change == "owners":
            first, second = body["proposals"]
            first["origin_ids"][0], second["origin_ids"][0] = second["origin_ids"][0], first["origin_ids"][0]
            first["origin_ids"].sort()
            second["origin_ids"].sort()
        elif change == "raw_count":
            body["materialization_accounting"]["raw_engine_candidates_seen"] += 1
        elif change == "disposition":
            body["materialization_accounting"]["all_raw_candidate_dispositions_accounted"] = False
        else:
            body["scientific_verdict"] = "PROVED"
        document = mint_document_body(COMPLETION.BUNDLE_SCHEMA, body)
        raw = CI.canonical_bytes(document)
        ref = REFERENCE.build(document["bundle_id"], COMPLETION.BUNDLE_SCHEMA, raw)
        changed = [(r, b) for r, b in original if r["artifact_schema"] != COMPLETION.BUNDLE_SCHEMA] + [(ref, raw)]
        reject(lambda: ARCHIVE.reconstruct(changed))
    # A completed empty return remains an unverified proposal batch. A failed
    # producer cannot become an empty-domain theorem or a completed archive.
    request = batch.request
    ref = request["body"]["input_artifacts"][0]
    prepared = SCALAR.prepare_scalar_fusion(ref, batch.artifact_bytes(ref["artifact_id"]),
                                            source_mode="synthetic_regression", environment={})
    for outcome in ("COMPLETED", "UNSUPPORTED", "IMPLEMENTATION_FAILURE"):
        output = category_output("fusion", [])
        output["execution_outcome"] = outcome
        empty = SCALAR.complete_scalar_return(prepared, output)
        if outcome == "COMPLETED":
            assert retained(empty).proposal_ids == ()
            assert empty.bundle["body"]["scientific_verdict"] == "NONE"
        else:
            reject(lambda: ARCHIVE.reconstruct(assignments(empty)))
    print("scalar_batch_test: PASS complete inventory, duplicates, quantifiers, failures and fresh reads")


def native_controls():
    """Real ordinary and complete-domain F/R returns through the new archive."""
    from solver_verifier_causal_category_attempt_test import rank_one_n
    for full_domain in (False, True):
        parent = rank_one_n("retained-native-parent")
        raw = CI.canonical_bytes(parent)
        ref = REFERENCE.build("native-scalar-parent", "complete-exact-n-presentation@v1", raw)
        fusion = retained(SCALAR.propose_scalar_fusion(
            ref, raw, full_domain=full_domain, source_mode="synthetic_regression"))
        assert len(fusion.proposal_ids) == 1
        assert len(fusion.bundle["body"]["certificate_candidates"]) == int(full_domain)
        query = "enumerate_declared_finite_solution_domain" if full_domain else "find_one_presentation"
        assert fusion.request["body"]["query_kind"] == query
        verified = VERIFY.verify_one_proposal(fusion, fusion.proposal_ids[0])
        assert verified.receipt["body"]["outcome"] == "PROVED"
        braiding = retained(SCALAR.propose_scalar_braiding(
            verified, full_domain=full_domain, source_mode="synthetic_regression"))
        assert len(braiding.proposal_ids) == 1
        assert braiding.request["body"]["query_kind"] == (
            query if full_domain else "complete_partial_presentation")
        child = VERIFY.verify_one_proposal(braiding, braiding.proposal_ids[0], parent_execution=verified)
        assert child.receipt["body"]["outcome"] == "PROVED"
        assert child.receipt["body"]["parent_receipt_ids"] == [verified.receipt["receipt_id"]]
        assert all(row["cost_class"] != "C4_global_coherence" for row in child.receipt["body"]["predicate_plan"])
        reject(lambda: VERIFY.verify_one_proposal(braiding, braiding.proposal_ids[0]))
        print("scalar_batch_test: native full_domain=%s F/R PASS" % full_domain, flush=True)


if __name__ == "__main__":
    import sys
    controls()
    if "--native" in sys.argv:
        native_controls()
