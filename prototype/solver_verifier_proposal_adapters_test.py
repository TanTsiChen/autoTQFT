"""Real category/symmetry proposal-to-verifier vertical controls."""

from autotqft.completion import contract as COMPLETION
import copy
import os
import pickle
import tempfile

from autotqft.evidence import exact_json as CI
from autotqft.verification import environment as VERIFY_ENVIRONMENT
import solver_verifier_contract as CONTRACT
import solver_verifier_normal_return_batch_archive_candidate as BATCH_ARCHIVE
from autotqft.verification import closed_object as OBJECT
import solver_verifier_proposal_adapters as PROPOSAL
from autotqft.completion import quantum_group as A1


HERE = os.path.dirname(os.path.abspath(__file__))


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("proposal adapter accepted " + label)


def _reference(name, profile, raw):
    return CONTRACT.artifact_reference(name, profile, raw)


def _assert_origin_closure(batch, expected_lane):
    bundle = batch.bundle
    seen = []
    for proposal in bundle["body"]["proposals"]:
        proposal_reference = proposal["proposal_artifact"]
        proposal_raw = batch.artifact_bytes(
            proposal_reference["artifact_id"])
        assert CONTRACT.artifact_reference(
            proposal_reference["artifact_id"],
            proposal_reference["artifact_schema"], proposal_raw,
            media_type=proposal_reference["media_type"]) == proposal_reference
        for origin_id in proposal["origin_ids"]:
            seen.append(origin_id)
            origin_raw = batch.artifact_bytes(origin_id)
            origin = CI.loads_exact_json(origin_raw.decode("utf-8"))
            assert CI.canonical_bytes(origin) == origin_raw
            assert origin["schema"] == PROPOSAL.ORIGIN_SCHEMA
            assert origin["origin_id"] == origin_id
            body = origin["body"]
            assert body["lane"] == expected_lane
            assert body["proposal_artifact"] == proposal_reference
            assert body["scientific_verdict"] == "NONE"
            assert body["coverage_authority"] is False
            assert body["equivalence_authority"] is False
            assert body["category_identity_authority"] is False
            assert body["admission_authority"] is False
            assert body["writer_authority"] is False
            assert body["product_authority"] is False
            assert body["producer_artifacts"]
            for reference in (
                    body["input_artifacts"] +
                    body["producer_artifacts"]):
                raw = batch.artifact_bytes(reference["artifact_id"])
                assert CONTRACT.artifact_reference(
                    reference["artifact_id"],
                    reference["artifact_schema"], raw,
                    media_type=reference["media_type"]) == reference
    accounting = bundle["body"]["materialization_accounting"]
    assert len(seen) == accounting["complete_presentations_materialized"]
    assert len(seen) == accounting["raw_engine_candidates_seen"]
    assert len(seen) == len(set(seen))


def _one_proposal(batch):
    proposals = batch.bundle["body"]["proposals"]
    assert len(proposals) == 1
    reference = proposals[0]["proposal_artifact"]
    return reference, batch.artifact_bytes(reference["artifact_id"])


def _producer_documents(batch):
    references = {}
    for proposal in batch.bundle["body"]["proposals"]:
        for origin_id in proposal["origin_ids"]:
            origin = CI.loads_exact_json(
                batch.artifact_bytes(origin_id).decode("utf-8"))
            for reference in origin["body"]["producer_artifacts"]:
                references[reference["artifact_id"]] = reference
    return [
        CI.loads_exact_json(
            batch.artifact_bytes(reference["artifact_id"]).decode("utf-8"))
        for reference in references.values()
    ]


def main():
    backend_calls = []
    process_calls = []
    original_command = PROPOSAL.BACKEND.configured_julia_command
    original_popen = PROPOSAL.subprocess.Popen

    def configured_command(environment, *arguments, repo):
        backend_calls.append((environment, arguments, repo))
        return ["configured-julia", *arguments]

    class Completed:
        returncode = 0

        def communicate(self):
            return b"{}", None

    def run_process(command, **keywords):
        process_calls.append((command, keywords))
        return Completed()

    PROPOSAL.BACKEND.configured_julia_command = configured_command
    PROPOSAL.subprocess.Popen = run_process
    try:
        assert PROPOSAL._run_category_driver(
            "fusion", b"{}", {"JULIA_BIN": "configured"}) == {}
    finally:
        PROPOSAL.BACKEND.configured_julia_command = original_command
        PROPOSAL.subprocess.Popen = original_popen
    assert len(backend_calls) == 1
    assert backend_calls[0][0] == {"JULIA_BIN": "configured"}
    assert backend_calls[0][1][0:2] == (
        PROPOSAL._CATEGORY_DRIVER, "fusion")
    assert backend_calls[0][2] == PROPOSAL._REPO
    assert len(process_calls) == 1
    assert process_calls[0][0][0:3] == [
        "configured-julia", PROPOSAL._CATEGORY_DRIVER, "fusion"]
    assert process_calls[0][1]["cwd"] == PROPOSAL._REPO

    rank_one_n = {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "R1_PROPOSAL_ADAPTER",
        "cat": "n-only-parent",
        "labels": ["1"],
        "unit": "1",
        "N": [["1", "1", "1", 1]],
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }
    n_raw = CI.canonical_bytes(rank_one_n)
    n_reference = _reference(
        "proposal-adapter-rank-one-n",
        "complete-exact-n-presentation@v1", n_raw)

    bad_environment = dict(os.environ)
    forbidden = (VERIFY_ENVIRONMENT.EXTERNAL_SOURCE_ENVIRONMENT |
                 VERIFY_ENVIRONMENT.theory_control_environment() | {"KB_DIR"})
    for name in forbidden:
        bad_environment[name] = "must-not-reach-source-blind-proposer"
    scrubbed = VERIFY_ENVIRONMENT.scrub_source_blind(bad_environment)
    assert all(name not in scrubbed for name in forbidden)
    for choice in (0, 1, None, "true", [], {}):
        for prepare, arguments in ((PROPOSAL._prepare_scalar_fusion, (None, None)),
                                   (PROPOSAL._prepare_scalar_braiding, (None,))):
            try:
                prepare(*arguments, full_domain=choice)
            except PROPOSAL.ProposalAdapterRejected as exc:
                assert "Boolean quantifier" in str(exc)
            else:
                raise AssertionError("ambiguous full-domain quantifier accepted")

    if not (os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_proposal_adapters_test: runtime unavailable; "
            "no scientific verdict")
        full_domain_controls()
        return

    fusion_batch = PROPOSAL.propose_scalar_fusion_children(
        n_reference, n_raw, source_mode="synthetic_regression")
    COMPLETION.validate_request(fusion_batch.request)
    COMPLETION.validate_bundle(
        fusion_batch.bundle, fusion_batch.request)
    assert fusion_batch.request["body"]["query_kind"] == (
        "find_one_presentation")
    assert fusion_batch.request["body"]["equivalence_profile"] == "no-equivalence-claim@v1"
    assert fusion_batch.request["body"]["scientific_scope"] == (
        "one_presentation_existence_search_no_family_claim")
    assert fusion_batch.request["body"]["operational_controls"] == (
        COMPLETION.default_operational_controls())
    assert fusion_batch.bundle["body"]["certificate_candidates"] == []
    assert fusion_batch.bundle["body"]["scientific_verdict"] == "NONE"
    _assert_origin_closure(fusion_batch, "category_coordinates")
    fusion_reference, fusion_raw = _one_proposal(fusion_batch)
    fusion_document = CI.loads_exact_json(fusion_raw.decode("utf-8"))
    assert fusion_document["N"] == rank_one_n["N"]
    assert fusion_document["R"] == {}

    fusion_bundle_before = CI.canonical_bytes(fusion_batch.bundle)
    fusion_execution = PROPOSAL.verify_one_proposal(
        fusion_batch, fusion_reference["artifact_id"])
    fusion_receipt = fusion_execution.receipt
    assert fusion_receipt["body"]["outcome"] == "PROVED"
    assert fusion_receipt["body"]["verifier_role"] == "primary_exact"
    assert fusion_receipt["body"]["solver_invoked"] is False

    braiding_batch = PROPOSAL.propose_scalar_braiding_children(
        fusion_execution, source_mode="synthetic_regression")
    COMPLETION.validate_request(braiding_batch.request)
    COMPLETION.validate_bundle(
        braiding_batch.bundle, braiding_batch.request)
    assert braiding_batch.request["body"]["query_kind"] == (
        "complete_partial_presentation")
    assert braiding_batch.request["body"]["equivalence_profile"] == "no-equivalence-claim@v1"
    assert braiding_batch.request["body"]["scientific_scope"] == (
        "declared_partial_coordinate_completion_no_family_claim")
    assert braiding_batch.bundle["body"]["certificate_candidates"] == []
    _assert_origin_closure(braiding_batch, "category_coordinates")
    braided_reference, braided_raw = _one_proposal(braiding_batch)
    braided_document = CI.loads_exact_json(braided_raw.decode("utf-8"))
    assert braided_document["N"] == fusion_document["N"]
    assert braided_document["F"] == fusion_document["F"]
    # Rank one has no stored nonunit F or R coordinate.  The exact bytes may
    # therefore agree, but NF and NFR remain different typed artifacts.
    assert braided_raw == fusion_raw
    assert braided_reference["artifact_id"] != fusion_reference["artifact_id"]
    assert braided_reference["artifact_schema"] != (
        fusion_reference["artifact_schema"])

    braided_execution = PROPOSAL.verify_one_proposal(
        braiding_batch, braided_reference["artifact_id"],
        parent_execution=fusion_execution)
    braided_receipt = braided_execution.receipt
    assert braided_receipt["body"]["outcome"] == "PROVED"
    assert braided_receipt["body"]["verifier_role"] == "dependent_exact"
    assert braided_receipt["body"]["parent_receipt_ids"] == [
        fusion_receipt["receipt_id"]]
    assert [
        row["cost_class"]
        for row in braided_receipt["body"]["predicate_plan"]
    ] == ["C0_contract_bytes", "C0_contract_bytes", "C5_child_profile"]
    assert all(
        row["cost_class"] != "C4_global_coherence"
        for row in braided_receipt["body"]["predicate_plan"])
    standalone_braided_execution = OBJECT.execute_closed_presentation(
        braided_reference, braided_raw, "braided_fusion_category")
    standalone_braided_receipt = standalone_braided_execution.receipt
    assert standalone_braided_receipt["body"]["outcome"] == (
        braided_receipt["body"]["outcome"])
    reused_chain_c4 = sum(
        row["cost_class"] == "C4_global_coherence"
        for receipt in (fusion_receipt, braided_receipt)
        for row in receipt["body"]["predicate_plan"])
    standalone_chain_c4 = sum(
        row["cost_class"] == "C4_global_coherence"
        for receipt in (fusion_receipt, standalone_braided_receipt)
        for row in receipt["body"]["predicate_plan"])
    assert reused_chain_c4 == 1
    assert standalone_chain_c4 == 2

    assert CI.canonical_bytes(fusion_batch.bundle) == fusion_bundle_before
    assert all(
        row["verification_state"] == "NOT_YET_VERIFIED"
        for row in fusion_batch.bundle["body"]["proposals"])
    assert all(
        row["verification_state"] == "NOT_YET_VERIFIED"
        for row in braiding_batch.bundle["body"]["proposals"])

    symmetry_batch = PROPOSAL.propose_a1_symmetry_category(
        1, source_mode="synthetic_regression")
    COMPLETION.validate_request(symmetry_batch.request)
    COMPLETION.validate_bundle(
        symmetry_batch.bundle, symmetry_batch.request)
    assert symmetry_batch.request["body"]["query_kind"] == (
        "complete_partial_presentation")
    assert symmetry_batch.request["body"]["target_profile"] == (
        braiding_batch.request["body"]["target_profile"])
    assert symmetry_batch.request["body"]["presentation_profile"] == (
        braiding_batch.request["body"]["presentation_profile"])
    _assert_origin_closure(symmetry_batch, "symmetry_coordinates")
    symmetry_reference, symmetry_raw = _one_proposal(symmetry_batch)
    symmetry_document = CI.loads_exact_json(symmetry_raw.decode("utf-8"))
    assert symmetry_document["ring"] == "A1-level-1-fusion-ring"
    assert symmetry_document["F"]
    assert symmetry_document["R"]
    symmetry_producer_documents = _producer_documents(symmetry_batch)
    assert len(symmetry_producer_documents) == 1
    assert symmetry_producer_documents[0]["schema"] == A1.PRIMARY_SCHEMA
    assert symmetry_producer_documents[0]["spec"] == symmetry_document
    symmetry_execution = PROPOSAL.verify_one_proposal(
        symmetry_batch, symmetry_reference["artifact_id"])
    assert symmetry_execution.receipt["body"]["outcome"] == "PROVED"
    assert symmetry_execution.receipt["body"]["solver_invoked"] is False
    original_category_driver = PROPOSAL._run_category_driver

    def duplicate_output(_mode, _raw, _environment):
        return {
            "schema": PROPOSAL.CATEGORY_OUTPUT_SCHEMA,
            "authority": PROPOSAL._OUTPUT_AUTHORITY,
            "mode": "fusion",
            "execution_outcome": "COMPLETED",
            "detail": "synthetic duplicate materialization control",
            "raw_engine_candidates_seen": 2,
            "complete_presentations": [
                {"origin_id": "synthetic/f-1", "spec": fusion_document},
                {"origin_id": "synthetic/f-2", "spec": fusion_document},
            ],
            "scientific_verdict": "NONE",
            "solution_family_exhaustion_authority": False,
            "empty_locus_authority": False,
            "exact_equivalence_authority": False,
            "category_identity_authority": False,
            "admission_authority": False,
            "writer_authority": False,
            "product_authority": False,
        }

    PROPOSAL._run_category_driver = duplicate_output
    try:
        duplicate_batch = PROPOSAL.propose_scalar_fusion_children(
            n_reference, n_raw, source_mode="synthetic_regression")
        duplicate_accounting = duplicate_batch.bundle["body"][
            "materialization_accounting"]
        assert len(duplicate_batch.bundle["body"]["proposals"]) == 1
        assert len(duplicate_batch.bundle["body"]["proposals"][0][
            "origin_ids"]) == 2
        assert duplicate_accounting[
            "complete_presentations_materialized"] == 2
        assert duplicate_accounting["distinct_complete_presentations"] == 1
        assert duplicate_accounting["byte_duplicate_materializations"] == 1

        changed_label = duplicate_output(None, None, None)
        changed_label["complete_presentations"] = copy.deepcopy(
            changed_label["complete_presentations"])
        changed_label["complete_presentations"][0]["spec"]["cat"] = (
            "solver-index-must-not-be-a-presentation-label")
        PROPOSAL._run_category_driver = (
            lambda _mode, _raw, _environment: changed_label)
        rejects(
            lambda: PROPOSAL.propose_scalar_fusion_children(
                n_reference, n_raw, source_mode="synthetic_regression"),
            "a solver-origin index disguised as a presentation label")
    finally:
        PROPOSAL._run_category_driver = original_category_driver

    fixture = os.path.join(
        HERE, "fixtures", "scalar_refinement_z3_parent.spec.json")
    supplied_f = CI.loads_exact_json(open(fixture, encoding="utf-8").read())
    supplied_f["R"] = {}
    supplied_f_raw = CI.canonical_bytes(supplied_f)
    supplied_f_reference = _reference(
        "proposal-adapter-supplied-f",
        "complete-exact-nf-presentation@v1", supplied_f_raw)
    rejects(
        lambda: PROPOSAL.propose_scalar_fusion_children(
            supplied_f_reference, supplied_f_raw),
        "a supplied F table on the N-only route")
    rejects(
        lambda: PROPOSAL.propose_scalar_braiding_children(object()),
        "an unproved F parent")
    rejects(
        lambda: PROPOSAL.verify_one_proposal(
            fusion_batch, fusion_reference["artifact_id"],
            parent_execution=fusion_execution),
        "a parent capability on the primary F verifier route")
    rejects(
        lambda: PROPOSAL.verify_one_proposal(
            braiding_batch, braided_reference["artifact_id"]),
        "an R child without its proved F parent")
    rejects(
        lambda: PROPOSAL.verify_one_proposal(
            fusion_batch, "solver-proposal-sha256-" + "0" * 64),
        "an ambient proposal outside the batch")
    rejects(
        lambda: PROPOSAL.propose_scalar_fusion_children(
            n_reference, n_raw + b"\n"),
        "N bytes outside their exact reference")
    rejects(lambda: pickle.dumps(fusion_batch), "a serializable batch")
    rejects(lambda: copy.copy(fusion_batch), "a copyable batch")

    full_domain_controls()

    print(
        "solver_verifier_proposal_adapters_test: scalar category N->F->R and "
        "symmetry A1->N/F/R use one lossless proposal contract; exact object "
        "checks retain the standalone verdict, dependent R reduces the tested "
        "parent-plus-child path from two C4 plans to one, "
        "all origins/producer outputs are content-bound, and no coverage/"
        "identity/writer authority leaked")


def full_domain_controls():
    original_command = PROPOSAL.BACKEND.configured_julia_command
    calls = []

    def command(environment, *arguments, repo):
        calls.append((environment, arguments, repo))
        return ["shared-untrusted-proposer-command"]

    PROPOSAL.BACKEND.configured_julia_command = command
    try:
        assert PROPOSAL._category_driver_command(
            {"runtime": "test"}, "driver", "arg") == [
                "shared-untrusted-proposer-command"]
    finally:
        PROPOSAL.BACKEND.configured_julia_command = original_command
    assert calls == [(
        {"runtime": "test"}, ("driver", "arg"), PROPOSAL._REPO)]

    if not (os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_proposal_adapters_test/full_domain: runtime "
            "unavailable; no scientific verdict")
        return

    n_only = {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "R1_PROPOSAL_ADAPTER_V2",
        "cat": "n-only-parent",
        "labels": ["1"],
        "unit": "1",
        "N": [["1", "1", "1", 1]],
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }
    n_raw = CI.canonical_bytes(n_only)
    n_reference = CONTRACT.artifact_reference(
        "proposal-adapter-v2-rank-one-n",
        "complete-exact-n-presentation@v1", n_raw)

    fusion_batch = PROPOSAL.propose_scalar_fusion_atlas(
        n_reference, n_raw, source_mode="synthetic_regression")
    assert isinstance(fusion_batch, COMPLETION.MaterializedProposalBatch)
    assert fusion_batch.request["body"]["query_kind"] == (
        "enumerate_declared_finite_solution_domain")
    assert fusion_batch.request["body"]["equivalence_profile"] == "fusion-equivalence@v1"
    assert fusion_batch.request["body"]["solver_route_profile"] == (
        "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1")
    assert len(fusion_batch.proposal_ids) == 1
    certificates = fusion_batch.bundle["body"]["certificate_candidates"]
    assert len(certificates) == 1
    assert certificates[0]["certificate_kind"] == (
        "solution_family_coverage")
    assert certificates[0]["scientific_authority"] is False
    certificate_reference = certificates[0]["artifact"]
    assert fusion_batch.artifact_bytes(
        certificate_reference["artifact_id"])

    fusion_execution = PROPOSAL.verify_one_proposal(
        fusion_batch, fusion_batch.proposal_ids[0])
    assert fusion_execution.receipt["body"]["outcome"] == "PROVED"

    braiding_batch = PROPOSAL.propose_scalar_braiding_family(
        fusion_execution, source_mode="synthetic_regression")
    assert isinstance(braiding_batch, COMPLETION.MaterializedProposalBatch)
    assert braiding_batch.request["body"]["query_kind"] == (
        "enumerate_declared_finite_solution_domain")
    assert braiding_batch.request["body"]["equivalence_profile"] == "joint-fr-equivalence@v1"
    assert braiding_batch.request["body"]["solver_route_profile"] == (
        "scalar-hexagon-enumeration-normal-return-batch@v1")
    assert len(braiding_batch.proposal_ids) == 1
    assert braiding_batch.bundle["body"]["certificate_candidates"] == []
    braided_execution = PROPOSAL.verify_one_proposal(
        braiding_batch, braiding_batch.proposal_ids[0],
        parent_execution=fusion_execution)
    assert braided_execution.receipt["body"]["outcome"] == "PROVED"
    assert [
        row["cost_class"]
        for row in braided_execution.receipt["body"]["predicate_plan"]
    ] == ["C0_contract_bytes", "C0_contract_bytes", "C5_child_profile"]

    # Reuse these actual native returns through the direct archive consumer;
    # the projection refactor must keep the atlas witnesses and R quantifier.
    with tempfile.TemporaryDirectory() as temporary:
        for name, batch in (
                ("atlas", fusion_batch), ("r-family", braiding_batch)):
            directory = os.path.join(temporary, name)
            capability = BATCH_ARCHIVE.archive_batch(batch, directory)
            state = BATCH_ARCHIVE._capability_state(capability)
            assert state["v1_bundle"] == batch.bundle
            assert state["v2_bundle"]["body"]["proposals"] == (
                batch.bundle["body"]["proposals"])
            assert state["request"]["body"]["query_kind"] == (
                "enumerate_declared_finite_solution_domain")
            assert all(state["resolver"][key] == batch.artifact_bytes(key)
                       for key in batch.artifact_ids)
            assert BATCH_ARCHIVE.load_archive(directory, capability.manifest_id).qualify_many() == (
                capability.qualify_many())
            assert state["replay_receipt"]["body"]["scientific_verdict"] == (
                "NONE")

    print(
        "solver_verifier_proposal_adapters_test/full_domain: "
        "rank-one full-atlas and per-F R-family public routes retain exact "
        "certificate/proposal bytes in the shared batch type, preserve "
        "their finite-domain quantifiers, and verify the R child without "
        "repeating C4 or granting producer-side scientific authority")


if __name__ == "__main__":
    main()
