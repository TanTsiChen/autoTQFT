"""Actual complete F proposal/archive/verification/C8/quotient, not a fixture driver."""

import copy
import os
from pathlib import Path
import tempfile
from unittest.mock import patch

from autotqft.completion import scalar as ADAPTER
from autotqft.evidence import exact_json as CI, reference as REFERENCE, scalar_batch as ARCHIVE
from autotqft.identity import scalar_quotient as QUOTIENT
from autotqft.search import scalar_attempt as ATTEMPT
from autotqft.verification import local_batch as VERIFICATION
from autotqft.verification.scalar_coverage import FUSION as COVERAGE
from autotqft.verification.scalar_coverage_test import _premise_controls, _retained_controls, rejects


def _fibonacci():
    return dict(schema="spec@v3", indexing="scalar@v1", ring="FIBONACCI_SV_C8_MAIN",
                cat="", labels=["1", "t"], unit="1",
                N=[["1", "1", "1", 1], ["1", "t", "t", 1], ["t", "1", "t", 1],
                   ["t", "t", "1", 1], ["t", "t", "t", 1]],
                F={}, R={}, unrecognised=[], multiplicity_free=True)


def check_family(document, expected_count, expected_orbits, directory, *, environment=None):
    """Use the public chain; callers may retain its existing ordinary artifacts."""
    environment = dict(os.environ if environment is None else environment)
    raw = CI.canonical_bytes(document)
    reference = REFERENCE.build("main-slice-domain", "complete-exact-n-presentation@v1", raw)
    attempt = ATTEMPT.supervise_scalar_fusion(
        reference, raw, base_directory=directory, attempt_nonce="main-slice",
        invocation_ordinal=1, environment=environment, source_mode="synthetic_regression",
        full_domain=True, coverage_method="main_slice")
    with patch("subprocess.Popen", side_effect=AssertionError("archive read launched algebra")):
        batch = attempt.reopen_proposal_batch()
    original = {key: batch.artifact_bytes(key) for key in batch.artifact_ids}
    assert batch.bundle["body"]["scientific_verdict"] == "NONE"
    assert len(batch.proposal_ids) == expected_count
    candidates = batch.bundle["body"]["certificate_candidates"]
    assert len(candidates) == 1 and candidates[0]["scientific_authority"] is False
    candidate = COVERAGE.loads_candidate(batch.artifact_bytes(candidates[0]["artifact"]["artifact_id"]))
    assert candidate["body"]["coverage_route"] == "main_slice_plus_empty_pivot_strata"
    refs = [row["proposal_artifact"] for row in candidate["body"]["proposal_bindings"]]
    assert len(refs) == expected_count
    proposal_raw = {ref["artifact_id"]: batch.artifact_bytes(ref["artifact_id"]) for ref in refs}
    witnesses = {row["logical_name"]: batch.artifact_bytes(row["artifact"]["artifact_id"])
                 for row in candidate["body"]["witness_artifacts"]}
    changed = dict(witnesses)
    changed[next(iter(changed))] += b"\n"
    rejects(lambda: COVERAGE.build_candidate(
        batch.request, refs, candidate["body"]["coverage"], changed),
        "noncanonical exact witness bytes")
    inputs = dict(request=batch.request, bundle=batch.bundle, candidate=candidate,
                  proposal_bytes_by_id=proposal_raw, disposition_receipts_by_proposal_id={},
                  request_domain_bytes_by_id={reference["artifact_id"]: raw})
    with patch("subprocess.Popen", side_effect=AssertionError("unproved objects reached C8 algebra")):
        rejects(lambda: COVERAGE.execute_family_coverage(
            **inputs, witness_bytes_by_logical_name=witnesses),
            "a coverage candidate before actual object verification")
    first = batch.proposal_ids[0]
    single = VERIFICATION.verify_one_proposal(batch, first, environment=environment)
    assert single.receipt["body"]["outcome"] == "PROVED"
    assert single.receipt["body"]["proposition_profile"] == "fusion-category-validity@v1"
    assert single.receipt["body"]["subject"] == batch.proposal(first)[0]
    with patch.object(VERIFICATION.OBJECT, "execute_closed_presentation",
                      side_effect=AssertionError("wrong-parent F request reached verification")):
        rejects(lambda: VERIFICATION.verify_one_proposal(
            batch, first, parent_execution=single, environment=environment),
            "a main-slice F proposal carrying a parent execution")
    verified = attempt.verify_many(environment=environment)
    assert all(row.execution.receipt["body"]["outcome"] == "PROVED" for row in verified)
    inputs["disposition_receipts_by_proposal_id"] = {
        row.proposal_id: row.execution.receipt for row in verified}
    _premise_controls(COVERAGE, inputs)
    with patch("subprocess.Popen", side_effect=AssertionError("changed witness reached native replay")):
        rejects(lambda: COVERAGE.execute_family_coverage(
            **inputs, witness_bytes_by_logical_name=changed), "changed admitted witness bytes")
    execution = COVERAGE.execute_family_coverage(
        **inputs, witness_bytes_by_logical_name=witnesses, environment=environment)
    assert execution.receipt["body"]["outcome"] == "PROVED"
    _retained_controls(COVERAGE, execution, inputs)
    kernel_id, = [key for key in execution.artifact_ids
                  if key.startswith("scalar-fusion-coverage-kernel-sha256-")]
    kernel = CI.loads_exact_json(execution.artifact_bytes(kernel_id).decode())
    for name in ("main_slice_count_replayed", "every_proposal_is_in_replayed_main_slice",
                 "strata_manifest_is_exact_pivot_cover", "every_pivot_zero_stratum_replayed_empty"):
        assert kernel["checks"][name] is True
    assert kernel["object_validity_recomputed"] is False
    assert kernel["global_quotient_computed"] is False
    proof = QUOTIENT.execute_scalar_fusion_global_quotient(execution, environment=environment)
    assert proof.receipt["body"]["outcome"] == "PROVED"
    quotient_id, = [key for key in proof.artifact_ids
                    if key.startswith("scalar-fusion-global-quotient-kernel-sha256-")]
    quotient = CI.loads_exact_json(proof.artifact_bytes(quotient_id).decode())
    assert len(quotient["quotient"]["orbits"]) == expected_orbits

    # A normal return without a closed cover must still retain every proposal.
    # This is a synthetic control, not a claimed execution of another solver.
    output_id, = [key for key in batch.artifact_ids
                  if batch.artifact_reference(key)["artifact_schema"] == ADAPTER.CATEGORY_COVERAGE_OUTPUT_SCHEMA]
    output = copy.deepcopy(CI.loads_exact_json(batch.artifact_bytes(output_id).decode()))
    output["coverage_candidate_payload"] = None
    output["detail"] = "synthetic unclosed main-slice cover; all returned points remain"
    prepared = ADAPTER.prepare_scalar_fusion(reference, raw, full_domain=True,
        coverage_method="main_slice", environment=environment, source_mode="synthetic_regression")
    with patch("subprocess.Popen", side_effect=AssertionError("unclosed archive launched algebra")):
        unclosed = ADAPTER.complete_scalar_return(prepared, output, {})
        assert unclosed.proposal_ids == batch.proposal_ids
        assert unclosed.bundle["body"]["certificate_candidates"] == []
        recorded = ARCHIVE.archive_batch(unclosed, Path(directory, "unclosed-control"))
        reopened = ARCHIVE.load_archive_state(Path(directory, "unclosed-control"), recorded["manifest_id"])["batch"]
        assert reopened.bundle == unclosed.bundle
        fallback = ADAPTER.prepare_scalar_fusion(reference, raw, full_domain=True,
            environment=environment, source_mode="synthetic_regression")
        assert fallback["mode"] == "fusion_atlas"
        assert fallback["request"]["request_id"] != prepared["request"]["request_id"]
        unchanged = attempt.reopen_proposal_batch()
        assert original == {key: unchanged.artifact_bytes(key) for key in original}
    print("MAIN_SLICE_PUBLIC_CHAIN_PASS", document["ring"], "NF", expected_count,
          "orbits", expected_orbits, "witness_bytes", sum(map(len, witnesses.values())), flush=True)
    return batch, execution, proof


def main():
    if not (os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT")):
        print("main-slice public chain: runtime unavailable; no scientific verdict")
        return
    with tempfile.TemporaryDirectory(prefix="autotqft-main-slice-public-") as directory:
        check_family(_fibonacci(), 2, 2, directory)


if __name__ == "__main__":
    main()
