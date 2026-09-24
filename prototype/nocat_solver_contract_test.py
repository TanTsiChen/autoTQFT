"""Native NOCAT controls without a second Python scheduler or ingestion loop.

The two complete native subjects retain distinct find-one and empty-domain
requests, every unselected proposal, certificate bytes and explicit lack of
scientific authority for an uncorroborated producer EMPTY. No KB writer is called.
"""
from autotqft.evidence import exact_json as canonical
from autotqft.verification.environment import scrub_source_blind
import hashlib
import copy
import json
import os
from pathlib import Path
from unittest.mock import patch

import jsonschema

from autotqft.evidence import category_contract as db_schema
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import local_batch as LOCAL
from autotqft.completion import scalar as ADAPTERS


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


def _run_query(spec, environment, *, empty=False):
    raw = canonical.canonical_bytes(spec)
    reference = REFERENCE.build(
        "nocat-input-sha256-" + hashlib.sha256(raw).hexdigest(),
        "complete-exact-n-presentation@v1", raw)
    return ADAPTERS.propose_scalar_fusion(reference, raw, empty_domain=empty,
        environment=environment, source_mode="external_validation_no_ingest")


def main():
    environment = _environment()
    rank_one = _vec_z2()
    rank_one.update(ring="R1_NOCAT_CONTRACT", labels=["1"], N=[["1", "1", "1", 1]])
    for spec, count in ((_vec_z2(), 2), (rank_one, 1)):
        print("NOCAT_POSITIVE_START", spec["ring"], flush=True)
        returned, native_query = [], ADAPTERS.run_category_driver
        def observe_query(*args, **kwargs):
            output = native_query(*args, **kwargs)
            returned.append(output)
            return output
        with patch.object(ADAPTERS, "run_category_driver", side_effect=observe_query):
            batch = _run_query(spec, environment)
        body = batch.bundle["body"]
        assert batch.request["body"]["query_kind"] == "find_one_presentation"
        assert len(batch.proposal_ids) == count
        assert body["materialization_accounting"]["complete_presentations_materialized"] == count
        assert all(row["verification_state"] == "NOT_YET_VERIFIED" for row in body["proposals"])
        # A single fully checked witness refutes nonexistence. The complete
        # producer batch still contains every sibling and no coverage claim.
        checked = LOCAL.verify_one_proposal(batch, batch.proposal_ids[0], environment=environment)
        assert checked.receipt["body"]["outcome"] == "PROVED"
        assert body["scientific_verdict"] == "NONE"
        assert body["search_exhaustion_authority"] is False
        assert body["certificate_candidates"] == []
        if count == 1:
            continue
        output = returned[0]
        def reject(changed):
            with patch.object(ADAPTERS, "run_category_driver", return_value=changed):
                try:
                    _run_query(spec, environment)
                except (ValueError, jsonschema.ValidationError):
                    return
                raise AssertionError("malformed complete return was accepted")
        changed = copy.deepcopy(output)
        changed["complete_presentations"].pop()
        reject(changed)
        changed = copy.deepcopy(output)
        changed["complete_presentations"][1]["origin_id"] = changed["complete_presentations"][0]["origin_id"]
        reject(changed)
        changed = copy.deepcopy(output)
        changed["complete_presentations"][1]["spec"]["N"].pop()
        reject(changed)
        changed = copy.deepcopy(output)
        changed["complete_presentations"].append(copy.deepcopy(changed["complete_presentations"][0]))
        changed["complete_presentations"][-1]["origin_id"] = "main-slice/repeated"
        changed["raw_engine_candidates_seen"] += 1
        with patch.object(ADAPTERS, "run_category_driver", return_value=changed):
            repeated = _run_query(spec, environment)
        accounting = repeated.bundle["body"]["materialization_accounting"]
        assert accounting["complete_presentations_materialized"] == 3
        assert accounting["distinct_complete_presentations"] == 2
        assert accounting["byte_duplicate_materializations"] == 1
        assert sum(len(row["origin_ids"]) for row in repeated.bundle["body"]["proposals"]) == 3
        # The empty-domain query may also return a positive witness; it never
        # turns a request to disprove existence into an empty verdict.
        positive = _run_query(spec, environment, empty=True)
        assert positive.request["body"]["query_kind"] == "propose_empty_domain_certificate"
        assert positive.bundle["body"]["certificate_candidates"] == []
        assert sorted(positive.proposal(key)[1] for key in positive.proposal_ids) == sorted(
            batch.proposal(key)[1] for key in batch.proposal_ids)
        assert LOCAL.verify_one_proposal(
            positive, positive.proposal_ids[0], environment=environment).receipt["body"]["outcome"] == "PROVED"

    print("NOCAT_GLOBAL_EMPTY_START R4_010", flush=True)
    spec = _r4_010()
    find = _run_query(spec, environment)
    assert not find.proposal_ids and not find.bundle["body"]["certificate_candidates"]
    captured = []
    native = ADAPTERS.run_category_driver
    def capture(*args, **kwargs):
        result = native(*args, **kwargs)
        captured.append(result)
        return result
    with patch.object(ADAPTERS, "run_category_driver", side_effect=capture):
        empty = _run_query(spec, environment, empty=True)
    output, witnesses = captured[0]
    body = empty.bundle["body"]
    assert body["execution_outcome"] == "COMPLETED"
    assert not empty.proposal_ids
    assert [row["certificate_kind"] for row in body["certificate_candidates"]] == ["empty_locus"]
    assert body["scientific_verdict"] == "NONE" and body["search_exhaustion_authority"] is False
    assert body["materialization_accounting"]["all_raw_candidate_dispositions_accounted"] is True
    candidate = json.loads(empty.artifact_bytes(body["certificate_candidates"][0]["artifact"]["artifact_id"]))
    assert candidate["request_id"] == empty.request["request_id"]
    refs = db_schema.nocat_proof_witnesses(candidate["proof"])
    assert len(refs) == 2
    for reference in refs:
        assert witnesses[reference["file"]] in [empty.artifact_bytes(key) for key in empty.artifact_ids]

    def reject_empty(changed_output, changed_witnesses):
        with patch.object(ADAPTERS, "run_category_driver", return_value=(changed_output, changed_witnesses)):
            try:
                _run_query(spec, environment, empty=True)
            except (ValueError, jsonschema.ValidationError):
                return
            raise AssertionError("incomplete or contradictory global F-empty candidate was accepted")
    changed = dict(witnesses)
    changed.pop(refs[-1]["file"])
    reject_empty(output, changed)
    changed = dict(witnesses)
    changed[refs[-1]["file"]] += b" "
    reject_empty(output, changed)
    reject_empty({**output, "empty_locus_proof": None}, witnesses)
    # Exercise the live empty-domain consumer, not a retired whole-ring
    # reporting envelope. Counts cannot hide missing, repeated or overlapping
    # pivot domains; an authentic byte binding does not repair false premises.
    for mutation in ("missing_stratum", "repeat_witness", "failed_replay", "wrong_scope",
                     "pivot_count", "m1_count", "duplicate_m1", "duplicate_stratum",
                     "overlap", "failed_binding", "unsafe_path"):
        proof = copy.deepcopy(candidate["proof"])
        strata = proof["strata"]
        if mutation == "missing_stratum":
            strata["strata"] = []
        elif mutation == "repeat_witness":
            strata["strata"][0]["witness"] = proof["slice"]["witness"]
        elif mutation == "failed_replay":
            proof["slice"]["replay"]["replayed"] = False
        elif mutation == "wrong_scope":
            proof["scope"] = "main_gauge_slice"
        elif mutation == "pivot_count":
            strata["pivots"] += 1
        elif mutation == "m1_count":
            strata["m1"] = []
            strata["m1_pivots"] = 1
            strata["pivots"] = 1 + strata["strata_pivots"]
        elif mutation == "duplicate_m1":
            strata["m1"] = [strata["strata"][0]["pivot"]] * 2
            strata["m1_pivots"] = 2
            strata["pivots"] = 2 + strata["strata_pivots"]
        elif mutation == "duplicate_stratum":
            strata["strata"].append(copy.deepcopy(strata["strata"][0]))
            strata["strata_pivots"] += 1
            strata["pivots"] += 1
        elif mutation == "overlap":
            strata["m1"].append(strata["strata"][0]["pivot"])
            strata["m1_pivots"] += 1
            strata["pivots"] += 1
        elif mutation == "failed_binding":
            proof["slice"]["replay"]["checks"]["binding_gens_sha256"] = False
        else:
            proof["slice"]["witness"]["file"] = "../outside.json"
        raw = json.dumps(proof, sort_keys=True, separators=(",", ":")).encode()
        changed = {**witnesses, "nocat/empty_proof.json": raw}
        reminted = {**output, "empty_locus_proof": {
            "file": "nocat/empty_proof.json", "sha256": hashlib.sha256(raw).hexdigest()}}
        reject_empty(reminted, changed)
    # A bounded miss retains all partial witness bytes without an empty claim.
    with patch.object(ADAPTERS, "run_category_driver", return_value=(
            {**output, "execution_outcome": "UNSUPPORTED", "empty_locus_proof": None},
            {name: raw for name, raw in witnesses.items() if name != "nocat/empty_proof.json"})):
        unresolved = _run_query(spec, environment, empty=True)
    assert unresolved.bundle["body"]["execution_outcome"] == "UNSUPPORTED"
    assert unresolved.bundle["body"]["certificate_candidates"] == []
    print("nocat_solver_contract_test: current two-query producer, all siblings, global F proof/witness "
          "accounting and nonterminal controls pass; no empty-locus authority")


if __name__ == "__main__":
    main()
