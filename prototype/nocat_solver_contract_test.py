"""Native NOCAT controls without a second Python scheduler or ingestion loop.

The two complete native subjects retain distinct find-one and empty-domain
requests, every unselected proposal, certificate bytes and explicit lack of
scientific authority for an uncorroborated producer EMPTY. No KB writer is called.
"""
from autotqft.completion import contract as COMPLETION
from autotqft.evidence import exact_json as canonical
from autotqft.verification.environment import scrub_source_blind
import hashlib
import copy
import json
import os
from pathlib import Path
import subprocess
import tempfile

import db_schema
from autotqft.evidence import reference as REFERENCE
import solver_verifier_proposal_adapters as ADAPTERS


HERE = Path(__file__).resolve().parent
REPO = HERE.parent


def _vec_z2():
    return {
        "schema": "spec@v3", "indexing": "scalar@v1",
        "ring": "VEC_Z2_NOCAT_CONTRACT", "cat": "",
        "labels": ["1", "x"], "unit": "1",
        "N": [["1", "1", "1", 1], ["1", "x", "x", 1],
              ["x", "1", "x", 1], ["x", "x", "1", 1]],
        "F": {}, "R": {}, "unrecognised": [], "multiplicity_free": True,
    }


def _r4_010():
    entry = json.loads((REPO / "kb/objects/NOCAT__R4_010.json").read_text())
    obj = entry["payload"]["object"]
    return {
        "schema": "spec@v3", "indexing": "scalar@v1",
        "ring": "R4_010_NOCAT_CONTRACT", "cat": "",
        "labels": obj["labels"], "unit": obj["unit"], "N": obj["N"],
        "F": {}, "R": {}, "unrecognised": [], "multiplicity_free": True,
    }


def _load(path):
    raw = Path(path).read_bytes()
    document = canonical.loads_exact_json(raw.decode("utf-8"))
    assert canonical.canonical_bytes(document) == raw
    return document


def _environment():
    # The same selected legacy algorithm, now a test input, not a scheduler.
    algorithm = json.loads((HERE / "campaigns/c4_nocat_v2.json").read_text())["execution"]["algorithm"]
    aliases = {
        "presolve_m1_units": "PRESOLVE_UNITS",
        "presolve_budget_seconds": "PRESOLVE_BUDGET",
        "c4_bounded_stage_budget_seconds": "C4_BOUNDED_STAGE_BUDGET",
        "stop_after_fusion_counterexample": "NOCAT_AUDIT",
    }
    environment = scrub_source_blind()
    for key, value in algorithm.items():
        encoded = (str(int(value)) if type(value) is bool else
                   ",".join(map(str, value)) if isinstance(value, list) else str(value))
        environment["AUTOTQFT_" + aliases.get(key, key.upper())] = encoded
    environment.update({
        "AUTOTQFT_GLOBAL_F_COVERAGE": "0", "AUTOTQFT_GLOBAL_F_COMPLETENESS": "0",
        "AUTOTQFT_F_COVERAGE_ROUTE": "auto", "AUTOTQFT_GLOBAL_BRAIDED_COMPLETENESS": "0",
        **{key: "1" for key in ("JULIA_NUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS",
                               "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS")},
    })
    return environment


def _run_native(spec, root, environment):
    """Execute the unchanged native calculation in one fresh test directory."""
    outdir = root / spec["ring"]
    outdir.mkdir()
    raw = canonical.canonical_bytes(spec)
    specpath = outdir / "input.json"
    specpath.write_bytes(raw)
    reference = REFERENCE.build(
        "nocat-input-sha256-" + hashlib.sha256(raw).hexdigest(), spec["schema"], raw, "application/json")
    common = dict(
        presentation_profile="complete-exact-scalar-presentation@v1",
        input_artifacts=[reference], exact_coordinate_domain=reference,
        equivalence_profile="no-equivalence-claim@v1", source_mode="external_validation_no_ingest",
        operational_controls=COMPLETION.operational_controls(wall_time_stop_seconds=None, worker_count=1))
    requests = [
        COMPLETION.build_request(query_kind="find_one_presentation", target_profile="fusion-category@v1",
                                solver_route_profile="historical-nocat-counterexample-scalar-pentagon@v1", **common),
        COMPLETION.build_request(query_kind="propose_empty_domain_certificate",
                                target_profile="scalar-fusion-category-empty-locus@v1",
                                solver_route_profile="historical-nocat-global-empty-locus@v1", **common),
    ]
    attempt = outdir / "solver_contract_attempts/attempt-000001"
    attempt.mkdir(parents=True)
    for stem, request in zip(("find_one", "empty_domain"), requests):
        (attempt / (stem + "_request.json")).write_bytes(canonical.canonical_bytes(request))
    completed = subprocess.run(
        [environment["JULIA_BIN"], "--startup-file=no", "--history-file=no",
         "--project=" + environment["JULIA_VERIFY_PROJECT"], str(HERE / "jl/ring_runner.jl"),
         str(specpath), str(outdir)],
        cwd=REPO, env=environment, capture_output=True, text=True, check=True)
    (outdir / "runner.log").write_text(completed.stdout + completed.stderr)
    for stem, (bundle, artifacts) in ADAPTERS.collect_native_nocat_return(requests, raw, outdir).items():
        (attempt / (stem + "_proposal_bundle.json")).write_bytes(canonical.canonical_bytes(bundle))
        for name, data in artifacts.items():
            target = attempt / name
            target.parent.mkdir(exist_ok=True)
            target.write_bytes(data)
    result = db_schema.validate_ring_result(json.loads((outdir / "ring_result.json").read_text()))
    print("NATIVE_NOCAT_COMPLETE", spec["ring"], result["pipeline_status"], flush=True)
    return outdir, attempt, result, requests


def _read_bundle(attempt, stem, request):
    assert _load(attempt / (stem + "_request.json")) == request
    bundle = _load(attempt / (stem + "_proposal_bundle.json"))
    COMPLETION.validate_bundle(bundle, request)
    raw_by_id = {}
    for suffix, references in (
            ("proposals", [row["proposal_artifact"] for row in bundle["body"]["proposals"]]),
            ("certificate_candidates", [row["artifact"] for row in bundle["body"]["certificate_candidates"]])):
        directory = attempt / (stem + "_" + suffix)
        expected = {reference["artifact_id"] + ".json": reference for reference in references}
        assert not directory.is_symlink()
        assert set(p.name for p in directory.iterdir()) == set(expected) if directory.exists() else not expected
        for name, reference in expected.items():
            path = directory / name
            assert path.is_file() and not path.is_symlink() and path.parent == directory
            raw = path.read_bytes()
            assert REFERENCE.build(reference["artifact_id"], reference["artifact_schema"],
                                               raw, reference["media_type"]) == reference
            if suffix == "proposals":
                _load(path)
            raw_by_id[reference["artifact_id"]] = raw
    return bundle, raw_by_id


def _check_return_boundary(outdir, requests):
    """Exercise the actual reader, including omitted and repeated siblings."""
    raw = (outdir / "input.json").read_bytes()
    manifest_path = outdir / "nocat_materializations.json"
    manifest_raw = manifest_path.read_bytes()
    manifest = _load(manifest_path)
    query = "find_one_presentation"

    def reject(changed, selected_requests=requests):
        manifest_path.write_bytes(canonical.canonical_bytes(changed))
        try:
            ADAPTERS.collect_native_nocat_return(selected_requests, raw, outdir)
        except (ValueError, OSError):
            pass
        else:
            raise AssertionError("malformed NOCAT return gained a complete bundle")
        finally:
            manifest_path.write_bytes(manifest_raw)

    reject(manifest, list(reversed(requests)))
    reject({"propose_empty_domain_certificate": manifest[query]})
    reject({**manifest, "enumerate_declared_finite_solution_domain": []})
    reject({query: manifest[query][:-1]})
    changed = copy.deepcopy(manifest)
    changed[query][1]["origin_id"] = changed[query][0]["origin_id"]
    reject(changed)
    changed = copy.deepcopy(manifest)
    changed[query][1]["path"] = "../input.json"
    reject(changed)
    changed = copy.deepcopy(manifest)
    changed[query][1]["path"] = changed[query][0]["path"]
    reject(changed)
    # A repeated materialization is not another category, but neither its
    # origin nor its occurrence count may disappear through byte deduplication.
    duplicate = outdir / ("solved_" + _vec_z2()["ring"] + "_3.json")
    duplicate.write_bytes((outdir / manifest[query][0]["path"]).read_bytes())
    result_path = outdir / "ring_result.json"
    result_raw = result_path.read_bytes()
    result = json.loads(result_raw)
    result["pentagon"]["n_solutions"] += 1
    result_path.write_text(json.dumps(result))
    changed = copy.deepcopy(manifest)
    changed[query].append({"origin_id": "main-slice/repeated", "path": duplicate.name})
    manifest_path.write_bytes(canonical.canonical_bytes(changed))
    try:
        bundle, _ = ADAPTERS.collect_native_nocat_return(requests, raw, outdir)["find_one"]
        counts = bundle["body"]["materialization_accounting"]
        assert counts["complete_presentations_materialized"] == 3
        assert counts["distinct_complete_presentations"] == 2
        assert counts["byte_duplicate_materializations"] == 1
        assert sum(len(row["origin_ids"]) for row in bundle["body"]["proposals"]) == 3
    finally:
        duplicate.unlink()
        result_path.write_bytes(result_raw)
        manifest_path.write_bytes(manifest_raw)


def main():
    environment = _environment()
    with tempfile.TemporaryDirectory(prefix="autotqft-native-nocat-controls-") as temporary:
        root = Path(temporary)
        outdir, attempt, result, requests = _run_native(_vec_z2(), root, environment)
        assert result["pipeline_status"] == "COUNTEREXAMPLE"
        assert result["pentagon"]["n_checked"] == 1 < result["pentagon"]["n_solutions"]
        assert requests[0]["body"]["query_kind"] == "find_one_presentation"
        assert requests[1]["body"]["query_kind"] == "propose_empty_domain_certificate"
        assert not (attempt / "empty_domain_proposal_bundle.json").exists()
        bundle, artifacts = _read_bundle(attempt, "find_one", requests[0])
        assert bundle["body"]["execution_outcome"] == "COMPLETED"
        accounting = bundle["body"]["materialization_accounting"]
        assert accounting["complete_presentations_materialized"] == result["pentagon"]["n_solutions"]
        assert accounting["all_materialized_complete_presentations_accounted"] is True
        assert all(row["verification_state"] == "NOT_YET_VERIFIED" for row in bundle["body"]["proposals"])
        assert (outdir / result["pentagon"]["counterexample_spec"]).read_bytes() in artifacts.values()
        _check_return_boundary(outdir, requests)
        # Every unselected sibling still belongs to this completed normal return.
        sibling = sorted((attempt / "find_one_proposals").iterdir())[-1]
        original = sibling.read_bytes()
        sibling.write_bytes(original[:-1] + bytes([original[-1] ^ 1]))
        try:
            _read_bundle(attempt, "find_one", requests[0])
        except (AssertionError, ValueError):
            pass
        else:
            raise AssertionError("corrupt unselected sibling passed complete byte accounting")

        empty_dir, attempt, result, requests = _run_native(_r4_010(), root, environment)
        assert result["pipeline_status"] == "EMPTY"
        find, _ = _read_bundle(attempt, "find_one", requests[0])
        empty, _ = _read_bundle(attempt, "empty_domain", requests[1])
        assert find["body"]["proposals"] == empty["body"]["proposals"] == []
        assert [row["certificate_kind"] for row in empty["body"]["certificate_candidates"]] == ["empty_locus"]
        assert empty["body"]["materialization_accounting"]["all_raw_candidate_dispositions_accounted"] is True
        assert empty["body"]["scientific_verdict"] == "NONE"
        assert empty["body"]["search_exhaustion_authority"] is False
    print("nocat_solver_contract_test: direct native two-query separation, complete sibling/certificate "
          "accounting and producer EMPTY retention without scientific authority pass")


if __name__ == "__main__":
    main()
