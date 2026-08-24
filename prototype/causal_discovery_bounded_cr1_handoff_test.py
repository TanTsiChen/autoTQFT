#!/usr/bin/env python3
"""Focused no-Julia controls for the bounded completed-attempt CR-1 handoff."""

import copy
import os
import pickle
import tempfile

import canonical_identity as CI
import causal_discovery_bounded_cr1_handoff as HANDOFF
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_causal_category_attempt_test as ATTEMPT_FIX
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter_test as CR1_FIX
import solver_verifier_cr1_independent_c6 as INDEPENDENT_C6
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("bounded CR-1 handoff accepted " + label)


def _output(mode, spec):
    return {
        "schema": ADAPTER.CATEGORY_OUTPUT_SCHEMA,
        "authority": ADAPTER._OUTPUT_AUTHORITY,
        "mode": mode,
        "execution_outcome": "COMPLETED",
        "detail": "bounded CR-1 process-local handoff regression",
        "raw_engine_candidates_seen": 1,
        "complete_presentations": [{
            "origin_id": "bounded-cr1/" + mode + "/point-000001",
            "spec": copy.deepcopy(spec),
        }],
        "scientific_verdict": "NONE",
        "solution_family_exhaustion_authority": False,
        "empty_locus_authority": False,
        "exact_equivalence_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def _recorded_runtime(observation_context):
    """Build portable exact-runtime evidence without launching Julia."""
    runtime = CR1_FIX.RUNTIME
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    project, manifest = runtime._pinned_files(repo)
    project_raw = open(project, "rb").read()
    manifest_raw = open(manifest, "rb").read()
    manifest_document = runtime.tomllib.loads(manifest_raw.decode("utf-8"))
    versions = {
        name: runtime._manifest_version(manifest_document, name)
        for name in ("Hecke", "Nemo", "Singular", "Singular_jll")
    }
    body = {
        "python_runtime": {
            "implementation": "CPython",
            "version": runtime.python_platform.python_version(),
        },
        "julia_runtime": {
            "implementation": "Julia",
            "version": manifest_document["julia_version"],
        },
        "oscar_environment": {
            "project_identity": runtime.PROJECT_IDENTITY,
            "project_toml_sha256": runtime._sha256(project_raw),
            "manifest_toml_sha256": runtime._sha256(manifest_raw),
            "manifest_julia_version": manifest_document["julia_version"],
            "package_versions": {
                name: {"manifest": versions[name], "runtime": versions[name]}
                for name in ("Hecke", "Nemo", "Singular")
            } | {
                "Oscar": {
                    "manifest": "NOT_IN_PINNED_MANIFEST",
                    "runtime": "NOT_IN_PINNED_PROJECT",
                },
            },
        },
        "singular_runtime": {
            "julia_package_version": versions["Singular"],
            "singular_jll_manifest_version": versions["Singular_jll"],
        },
        "platform": {
            "kernel": "synthetic",
            "architecture": "synthetic",
            "word_size_bits": 64,
        },
        "thread_environment": {
            "julia_threads": 1,
            "variables": {
                name: "UNSET"
                for name in (
                    "JULIA_NUM_THREADS", "OPENBLAS_NUM_THREADS",
                    "OMP_NUM_THREADS", "MKL_NUM_THREADS",
                    "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS",
                    "NUMEXPR_NUM_THREADS")
            },
        },
        "resource_controls": {
            "wall_time_seconds": "DISABLED",
            "memory_limit": "NOT_INSTALLED",
            "semantics": "operational_only_nonterminal_on_exhaustion",
        },
    }
    document = {
        "schema": runtime.SCHEMA,
        "attestation_id": runtime._attestation_id(
            observation_context, body),
        "observation_context": observation_context,
        "body": body,
    }
    runtime.validate_recorded(document, repo=repo)
    return document


def _archive_qualified(attempt, *, parent=None):
    state = ATTEMPT._fresh_completed_attempt_state(attempt)
    proposal_id = attempt.proposal_ids[0]
    qualification, reference, raw = ATTEMPT._archived_selection_from_state(
        state, proposal_id)
    runtime = CR1_FIX.RUNTIME
    original_observe = runtime.observe
    runtime.observe = lambda _environment, *, observation_context, **_kwargs: (
        _recorded_runtime(observation_context))
    try:
        execution = (
            CR1_FIX._fusion_execution(reference, raw)
            if parent is None else
            CR1_FIX._braided_execution(parent.execution, reference, raw))
    finally:
        runtime.observe = original_observe
    return ATTEMPT._archive_qualified_execution(
        state, proposal_id, qualification, reference, execution)


def _fusion_attempt(base, nonce):
    return ATTEMPT_FIX.run_synthetic(
        base, nonce, _output("fusion", ATTEMPT_FIX.rank_one_n()),
        ordinal=1)


def _braided_attempt(base, parent):
    original = ADAPTER._run_category_driver

    def driver(mode, _raw, _environment, *, launch_observer=None):
        assert mode == "braiding"
        assert callable(launch_observer)
        launch_observer()
        return _output("braiding", ATTEMPT_FIX.rank_one_n())

    ADAPTER._run_category_driver = driver
    try:
        return ATTEMPT.supervise_scalar_braiding(
            parent, base_directory=base, attempt_nonce="r-success-0001",
            invocation_ordinal=2, source_mode="synthetic_regression",
            environment={})
    finally:
        ADAPTER._run_category_driver = original


def main():
    with tempfile.TemporaryDirectory() as temporary:
        fusion_attempt = _fusion_attempt(temporary, "f-success-0001")
        fusion_verification = _archive_qualified(fusion_attempt)
        braided_attempt = _braided_attempt(temporary, fusion_verification)
        braided_verification = _archive_qualified(
            braided_attempt, parent=fusion_verification)

        def forbidden_work(*_arguments, **_keywords):
            raise AssertionError(
                "bounded CR-1 handoff launched producer or verifier work")

        original_producer = ADAPTER._run_category_driver
        original_verifier = ATTEMPT.LOCAL_BATCH.execute_primary_batch
        try:
            ADAPTER._run_category_driver = forbidden_work
            ATTEMPT.LOCAL_BATCH.execute_primary_batch = forbidden_work
            handoff = HANDOFF.close_completed_scalar_fr_chain(
                fusion_attempt, fusion_verification,
                braided_attempt, braided_verification)
        finally:
            ADAPTER._run_category_driver = original_producer
            ATTEMPT.LOCAL_BATCH.execute_primary_batch = original_verifier

        records = handoff.adapter_records
        assert [row["canonical_identity"]["payload"]["record_level"]
                for row in records] == ["F", "R"]
        assert [row["canonical_identity"]["payload"]["route"]
                for row in records] == ["scalar_category", "scalar_category"]
        assert handoff.cr1_root["body"][
            "category_algebra_recomputed"] is False
        assert handoff.cr1_root["body"]["scientific_authority"] is False
        assert handoff.scientific_authority is False
        assert handoff.identity_authority is False
        assert handoff.resume_authority is False
        assert handoff.product_authority is False
        assert type(handoff.runtime_bound_route) is (
            HANDOFF.CR1_RUNTIME.RuntimeBoundCategoryReceiptChain)
        assert handoff.runtime_bound_route.root == handoff.cr1_root

        # The public type cannot be reminted, and no factory token or mint
        # function remains in module globals.  Downstream C6 is deliberately
        # not executed in this no-Julia focused test; its exact implementation
        # is closure-bound rather than caller-replaceable.
        assert "_FACTORY_TOKEN" not in vars(HANDOFF)
        assert "_mint_handoff" not in vars(HANDOFF)
        rejects(
            lambda: HANDOFF.BoundedCR1Handoff(object(), records),
            "a caller-minted process-local handoff")
        c6_closure = tuple(
            cell.cell_contents for cell in
            HANDOFF.BoundedCR1Handoff.execute_independent_c6.__closure__)
        assert INDEPENDENT_C6.execute_route in c6_closure

        # Coherent direct-owner replacements must fail before any forged leaf
        # or archive replay enters the already imported public route.
        forged = {"entered": []}

        def forbidden(label):
            def enter(*_arguments, **_keywords):
                forged["entered"].append(label)
                raise AssertionError("forged " + label + " entered")
            return enter

        guarded = (
            (HANDOFF.CR1_RUNTIME, "close_scalar_category_receipt_chain"),
            (HANDOFF.SUCCESSOR, "open_adapter_session"),
            (HANDOFF.CONTRACT, "validate_verification_receipt"),
            (HANDOFF.ATTEMPT.ArchiveQualifiedProposalVerification,
             "receipt"),
            (HANDOFF.SUCCESSOR.CR1SuccessorAdapterSession,
             "build_adapter_records"),
        )
        originals = [
            (owner, name, getattr(owner, name)) for owner, name in guarded]
        try:
            for owner, name, _original in originals:
                setattr(owner, name, forbidden(name))
            rejects(
                lambda: HANDOFF.close_completed_scalar_fr_chain(
                    fusion_attempt, fusion_verification,
                    braided_attempt, braided_verification),
                "coherently replaced external callpoints")
        finally:
            for owner, name, original in originals:
                setattr(owner, name, original)
        assert forged == {"entered": []}
        repeated = HANDOFF.close_completed_scalar_fr_chain(
            fusion_attempt, fusion_verification,
            braided_attempt, braided_verification)
        assert repeated.adapter_records == records
        assert repeated.cr1_root == handoff.cr1_root

        other_attempt = _fusion_attempt(temporary, "f-success-0002")
        rejects(
            lambda: HANDOFF.close_completed_scalar_fr_chain(
                other_attempt, fusion_verification,
                braided_attempt, braided_verification),
            "a verification from another F attempt")
        rejects(
            lambda: HANDOFF.close_completed_scalar_fr_chain(
                fusion_attempt, braided_verification,
                braided_attempt, fusion_verification),
            "swapped F/R verifications")
        rejects(
            lambda: HANDOFF.close_completed_scalar_fr_chain(
                object(), fusion_verification,
                braided_attempt, braided_verification),
            "a forged completed attempt")
        rejects(lambda: copy.copy(handoff), "a copied process-local handoff")
        rejects(lambda: pickle.dumps(handoff), "a serialized handoff")

    print(
        "causal_discovery_bounded_cr1_handoff_test: PASS; one completed "
        "F/R attempt pair deep-reopens into the existing runtime-bound CR-1 "
        "and successor-adapter APIs through a closure-private route without "
        "producer/verifier replay, C8, identity, resume, persistence, or "
        "product authority")


if __name__ == "__main__":
    main()
