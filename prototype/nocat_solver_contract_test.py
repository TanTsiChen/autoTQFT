"""Real NOCAT counterexample regression for ADR 0039's two-query adapter."""

import json
import os
import tempfile

import canonical_identity as canonical
import kb_ingest
import nocat_recert
import ring_pipeline as pipeline
import solver_verifier_contract as contract

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def _vec_z2():
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "VEC_Z2_NOCAT_CONTRACT",
        "cat": "",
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
        "unrecognised": [],
        "multiplicity_free": True,
    }


def _load(path):
    raw = open(path, "rb").read()
    document = canonical.loads_exact_json(raw.decode("utf-8"))
    assert canonical.canonical_bytes(document) == raw
    return document


def _r4_010():
    entry = json.load(open(os.path.join(
        REPO, "kb", "objects", "NOCAT__R4_010.json"), encoding="utf-8"))
    obj = entry["payload"]["object"]
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "R4_010_NOCAT_CONTRACT",
        "cat": "",
        "labels": obj["labels"],
        "unit": obj["unit"],
        "N": obj["N"],
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }


def main():
    julia = os.environ["JULIA_BIN"]
    project = os.environ["JULIA_VERIFY_PROJECT"]
    controlled = {
        "AUTOTQFT_NOCAT_AUDIT": "1",
        "AUTOTQFT_GLOBAL_F_COVERAGE": "0",
        "AUTOTQFT_GLOBAL_F_COMPLETENESS": "0",
        "AUTOTQFT_F_COVERAGE_ROUTE": "auto",
        "AUTOTQFT_GLOBAL_BRAIDED_COMPLETENESS": "0",
    }
    manifest = json.load(open(os.path.join(
        HERE, "campaigns", "c4_nocat_v2.json"), encoding="utf-8"))
    requested_environment = nocat_recert.algorithm_environment(
        {**os.environ, **controlled}, manifest["execution"]["algorithm"], 1)
    changed_keys = (
        set(controlled) | nocat_recert.NOCAT_ALGORITHM_ENV |
        nocat_recert.NOCAT_THREAD_ENV)
    saved = {key: os.environ.get(key) for key in changed_keys}
    for key in changed_keys:
        if key in requested_environment:
            os.environ[key] = requested_environment[key]
        else:
            os.environ.pop(key, None)
    try:
        with tempfile.TemporaryDirectory(
                prefix="autotqft-nocat-contract-test-") as root:
            spec_path = os.path.join(root, "vec_z2.json")
            with open(spec_path, "wb") as handle:
                handle.write(canonical.canonical_bytes(_vec_z2()))
            run_dir = os.path.join(root, "run")
            outcome = pipeline.run_one(
                spec_path, run_dir, 0, julia, project)
            outdir = os.path.join(run_dir, "VEC_Z2_NOCAT_CONTRACT")
            if outcome["status"] != "COUNTEREXAMPLE":
                log_path = os.path.join(outdir, "runner.log")
                log = (open(log_path, encoding="utf-8").read()
                       if os.path.exists(log_path) else "<runner log absent>")
                raise AssertionError("%r\n%s" % (outcome, log))
            result = json.load(open(
                os.path.join(outdir, "ring_result.json"),
                encoding="utf-8"))
            assert result["pipeline_status"] == "COUNTEREXAMPLE"
            assert result["pentagon"]["n_checked"] == 1
            assert result["pentagon"]["n_solutions"] > 1

            attempts_root = os.path.join(
                outdir, pipeline.NOCAT_CONTRACT_ROOT)
            assert os.listdir(attempts_root) == ["attempt-000001"]
            attempt = os.path.join(attempts_root, "attempt-000001")
            find_request = _load(os.path.join(
                attempt, pipeline.NOCAT_FIND_REQUEST_FILE))
            empty_request = _load(os.path.join(
                attempt, pipeline.NOCAT_EMPTY_REQUEST_FILE))
            find_bundle = _load(os.path.join(
                attempt, pipeline.NOCAT_FIND_BUNDLE_FILE))
            assert not os.path.exists(os.path.join(
                attempt, pipeline.NOCAT_EMPTY_BUNDLE_FILE))
            assert find_request["body"]["query_kind"] == (
                "find_one_presentation")
            assert empty_request["body"]["query_kind"] == (
                "propose_empty_domain_certificate")
            assert find_bundle["body"]["execution_outcome"] == "COMPLETED"
            accounting = find_bundle["body"]["materialization_accounting"]
            assert accounting["complete_presentations_materialized"] == (
                result["pentagon"]["n_solutions"])
            assert accounting["complete_presentations_materialized"] > (
                result["pentagon"]["n_checked"])
            assert accounting[
                "all_materialized_complete_presentations_accounted"] is True
            assert all(
                row["verification_state"] == "NOT_YET_VERIFIED"
                for row in find_bundle["body"]["proposals"])
            selected_raw = open(os.path.join(
                outdir, result["pentagon"]["counterexample_spec"]), "rb").read()
            proposal_directory = os.path.join(attempt, "find_one_proposals")
            assert selected_raw in [
                open(os.path.join(proposal_directory, name), "rb").read()
                for name in os.listdir(proposal_directory)
            ]

            # A retry receives a new append-only attempt directory and cannot
            # overwrite the completed first attempt.
            first_bundle_raw = open(os.path.join(
                attempt, pipeline.NOCAT_FIND_BUNDLE_FILE), "rb").read()
            second_attempt, _second_find, _second_empty = (
                pipeline._prepare_nocat_contract(
                    outdir, spec_path, _vec_z2(), 0))
            assert os.path.basename(second_attempt) == "attempt-000002"
            assert open(os.path.join(
                attempt, pipeline.NOCAT_FIND_BUNDLE_FILE), "rb").read() == (
                    first_bundle_raw)

            # Exact-byte comparison follows a content-address hit.  Corrupting
            # even an unselected sibling must reject the archive.
            proposal_name = sorted(os.listdir(proposal_directory))[-1]
            proposal_path = os.path.join(proposal_directory, proposal_name)
            raw = bytearray(open(proposal_path, "rb").read())
            raw[-1] ^= 1
            with open(proposal_path, "wb") as handle:
                handle.write(raw)
            try:
                pipeline._validate_nocat_contract_attempt(
                    attempt, find_request, empty_request, result=result)
            except (ValueError, contract.ExecutionContractRejected):
                pass
            else:
                raise AssertionError(
                    "mutated NOCAT sibling proposal passed archive validation")

            # The separate empty-domain request is exercised on the smallest
            # current exact NOCAT regression.  Its certificate remains an
            # untrusted producer candidate: byte/hash binding is not an
            # independent content replay and cannot reproduce or upgrade the
            # historical compact NOCAT grade.
            empty_spec_path = os.path.join(root, "r4_010.json")
            with open(empty_spec_path, "wb") as handle:
                handle.write(canonical.canonical_bytes(_r4_010()))
            empty_run_dir = os.path.join(root, "empty-run")
            empty_outcome = pipeline.run_one(
                empty_spec_path, empty_run_dir, 0, julia, project)
            assert empty_outcome["status"] == "EMPTY", empty_outcome
            empty_outdir = os.path.join(
                empty_run_dir, "R4_010_NOCAT_CONTRACT")
            empty_result = json.load(open(os.path.join(
                empty_outdir, "ring_result.json"), encoding="utf-8"))
            empty_result_path = os.path.join(
                empty_outdir, "ring_result.json")
            previous_kb = kb_ingest.KB
            isolated_kb = os.path.join(root, "empty-ingest-kb")
            kb_ingest.KB = isolated_kb
            try:
                try:
                    kb_ingest.ingest_ring_result(
                        empty_result_path, empty_outdir)
                except kb_ingest.NativeIngestNoIndependentNocatReplay:
                    pass
                else:
                    raise AssertionError(
                        "producer-bound EMPTY upgraded the NOCAT KB without "
                        "independent content replay")
            finally:
                kb_ingest.KB = previous_kb
            assert not os.path.exists(os.path.join(
                isolated_kb, "events.jsonl"))
            assert not os.path.exists(os.path.join(
                isolated_kb, "objects"))
            empty_attempt = os.path.join(
                empty_outdir, pipeline.NOCAT_CONTRACT_ROOT,
                "attempt-000001")
            empty_find_request = _load(os.path.join(
                empty_attempt, pipeline.NOCAT_FIND_REQUEST_FILE))
            empty_domain_request = _load(os.path.join(
                empty_attempt, pipeline.NOCAT_EMPTY_REQUEST_FILE))
            empty_find_bundle = _load(os.path.join(
                empty_attempt, pipeline.NOCAT_FIND_BUNDLE_FILE))
            empty_domain_bundle = _load(os.path.join(
                empty_attempt, pipeline.NOCAT_EMPTY_BUNDLE_FILE))
            assert empty_find_bundle["body"]["proposals"] == []
            assert empty_domain_bundle["body"]["proposals"] == []
            assert [row["certificate_kind"] for row in
                    empty_domain_bundle["body"]["certificate_candidates"]] == [
                        "empty_locus"]
            assert empty_domain_bundle["body"][
                "materialization_accounting"][
                    "all_raw_candidate_dispositions_accounted"] is True
            assert empty_domain_bundle["body"]["scientific_verdict"] == "NONE"
            assert empty_domain_bundle["body"][
                "search_exhaustion_authority"] is False
            pipeline._validate_nocat_contract_attempt(
                empty_attempt, empty_find_request, empty_domain_request,
                result=empty_result)
    finally:
        for key, value in saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
    print(
        "nocat_solver_contract_test: two-query separation, lossless "
        "pre-verifier sibling accounting, producer-declared EMPTY retention, "
        "and no-independent-replay KB refusal pass")


if __name__ == "__main__":
    main()
