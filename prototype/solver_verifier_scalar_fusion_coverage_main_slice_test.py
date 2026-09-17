"""Fresh nontrivial main-slice plus empty-strata C8 kernel control."""

from autotqft.completion import contract as COMPLETION
import json
import hashlib
import os
import subprocess
import tempfile

from autotqft.evidence import exact_json as CI
from autotqft.backends import exact_runtime as RUNTIME
from autotqft.verification import environment as VERIFY_ENVIRONMENT
import solver_verifier_contract as CONTRACT
from autotqft.verification.scalar_coverage import FUSION as COVERAGE
import solver_verifier_scalar_fusion_coverage_atlas_test as ATLAS


PRODUCER = os.path.join(
    ATLAS.HERE, "jl", "scientific_scalar_fusion_main_slice_fixture.jl")


def _fibonacci():
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "FIBONACCI_SV_C8_MAIN",
        "cat": "",
        "labels": ["1", "t"],
        "unit": "1",
        "N": [
            ["1", "1", "1", 1],
            ["1", "t", "t", 1],
            ["t", "1", "t", 1],
            ["t", "t", "1", 1],
            ["t", "t", "t", 1],
        ],
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }


def main():
    if not (os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_scalar_fusion_coverage_main_slice_test: "
            "runtime unavailable; no scientific verdict")
        return
    environment = dict(os.environ)
    environment.update({
        "AUTOTQFT_GLOBAL_F_COVERAGE": "1",
        "AUTOTQFT_GLOBAL_F_COMPLETENESS": "0",
        "AUTOTQFT_F_COVERAGE_ROUTE": "auto",
        "AUTOTQFT_GLOBAL_BRAIDED_COMPLETENESS": "0",
        "AUTOTQFT_NOCAT_AUDIT": "0",
        "AUTOTQFT_C4_UNBOUNDED_FALLBACK": "1",
    })
    domain_raw = CI.canonical_bytes(_fibonacci())
    domain_reference = CONTRACT.artifact_reference(
        "scalar-c8-fibonacci-main-domain",
        "exact-scalar-n-only-coordinate-domain@v1",
        domain_raw)
    presentation_profile = "complete-exact-scalar-presentation@v1"
    request = COMPLETION.build_request(
        query_kind="enumerate_declared_finite_solution_domain",
        target_profile="fusion-category-validity@v1",
        presentation_profile=presentation_profile,
        input_artifacts=[domain_reference],
        exact_coordinate_domain=domain_reference,
        solver_route_profile="exact-scalar-pentagon-main-slice-cover@v1",
        equivalence_profile="fusion-equivalence@v1",
        source_mode="synthetic_regression")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-fibonacci-c8-main-") as run_directory:
        completed = subprocess.run(
            [
                environment["JULIA_BIN"],
                "--startup-file=no",
                "--history-file=no",
                "--project=" + environment["JULIA_VERIFY_PROJECT"],
                PRODUCER,
                run_directory,
            ],
            cwd=ATLAS.REPO,
            env=environment,
            check=False,
            capture_output=True,
            text=True,
        )
        if completed.returncode != 0:
            raise AssertionError(
                "Fibonacci main-slice fixture failed: " +
                "stdout:\n" + completed.stdout.strip() +
                "\nstderr:\n" + completed.stderr.strip())
        coverage_claim = json.load(open(
            os.path.join(run_directory, "coverage.json"),
            encoding="utf-8"))
        assert coverage_claim["certified"] is True
        if coverage_claim["route"] != (
                "main_slice_plus_empty_pivot_strata"):
            raise AssertionError(
                "Fibonacci producer did not select the main-slice cover: " +
                CI.canonical_json(coverage_claim))
        proposal_references = []
        proposal_raw = []
        proposal_names = sorted(
            name for name in os.listdir(run_directory)
            if name.startswith("proposal_") and name.endswith(".json"))
        for name in proposal_names:
            raw = open(os.path.join(run_directory, name), "rb").read()
            proposal_raw.append(raw)
            proposal_references.append(CONTRACT.artifact_reference(
                "scalar-c8-fibonacci-main-f-sha256-" +
                hashlib.sha256(raw).hexdigest(),
                presentation_profile,
                raw))
        witness_bytes = {
            logical_name: open(
                os.path.join(run_directory, *logical_name.split("/")),
                "rb").read()
            for logical_name, _kind, _digest in
            COVERAGE.witness_reference_rows(coverage_claim)
        }
        first_witness = next(iter(witness_bytes))
        noncanonical_witnesses = dict(witness_bytes)
        noncanonical_witnesses[first_witness] += b"\n"
        try:
            COVERAGE.build_candidate(
                request, proposal_references, coverage_claim,
                noncanonical_witnesses)
        except (TypeError, ValueError):
            pass
        else:
            raise AssertionError(
                "scalar C8 accepted noncanonical exact witness bytes")
        candidate = COVERAGE.build_candidate(
            request, proposal_references, coverage_claim, witness_bytes)
        candidate_raw = CI.canonical_bytes(candidate)
        (_implementation, _implementation_raw, _implementation_reference,
         _component_closure, implementation_snapshot) = (
            COVERAGE._implementation_snapshot())
        scientific_environment = VERIFY_ENVIRONMENT.scrub_source_blind(
            environment, registry_raw=implementation_snapshot[
                "prototype/theory_boundary_registry.json"])
        runtime = RUNTIME.observe(
            scientific_environment,
            observation_context=(
                "scalar_fusion_solution_family_coverage_replay_process"),
            operational_timeout_seconds=None,
            repo=ATLAS.REPO)
        kernel = COVERAGE._run_kernel(
            domain_raw, candidate_raw, proposal_raw, witness_bytes, runtime,
            implementation_snapshot=implementation_snapshot,
            environment=scientific_environment)
        COVERAGE.validate_kernel(
            kernel, "main_slice_plus_empty_pivot_strata")
        if kernel["outcome"] != "PROVED":
            raise AssertionError(
                "Fibonacci main-slice C8 replay did not prove coverage: " +
                CI.canonical_json(kernel))
        assert kernel["checks"]["main_slice_count_replayed"] is True
        assert kernel["checks"][
            "every_proposal_is_in_replayed_main_slice"] is True
        assert kernel["checks"][
            "strata_manifest_is_exact_pivot_cover"] is True
        assert kernel["checks"][
            "every_pivot_zero_stratum_replayed_empty"] is True
        assert kernel["object_validity_recomputed"] is False
        assert kernel["global_quotient_computed"] is False
        print(
            "solver_verifier_scalar_fusion_coverage_main_slice_test: "
            "Fibonacci witnessed main-slice count, exact proposal membership, "
            "and every required pivot-zero stratum replay passed without "
            "object or quotient recomputation")


if __name__ == "__main__":
    main()
