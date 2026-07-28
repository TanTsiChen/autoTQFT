"""C4 historical-NOCAT re-certification barrier and harvest writer.

The compute phase runs ring_pipeline from a frozen snapshot with ingestion disabled. Harvest first
validates the entire manifest exactly once, every ring_result@v2 proof, every witness byte hash,
and every N payload identity. Only then does it release rules@0.2 and serially upgrade the KB.
"""
import argparse
import glob
import hashlib
import json
import math
import os
import re

import db_schema
import kb_ingest
import kb_validity

SCHEMA = "nocat-recert-manifest@v2"
SHA256 = re.compile(r"^[0-9a-f]{64}$")
ALGORITHM_KEYS = {
    "pentagon_engine", "pentagon_presolve", "presolve_m1_units",
    "presolve_budget_seconds", "presolve_max_pops",
    "presolve_fallback_max_pops",
    "c4_certificate_first", "c4_gauge_basis",
    "c4_candidate_search",
    "c4_candidate_window", "c4_candidate_window_min_generators",
    "c4_bounded_gb", "c4_bounded_stage_budget_seconds",
    "c4_slice_degree_bounds", "c4_strata_degree_bounds",
    "c4_strata_gauge", "c4_strata_cover", "c4_generator_core",
    "c4_generator_core_threshold", "c4_witness_smax",
    "c4_unbounded_fallback", "c4_toric_full_determinant",
    "c4_toric_max_branch_variables",
    "stop_after_fusion_counterexample",
}
RESOURCE_POLICY = {
    "time_is_hard_constraint": False,
    "memory_is_hard_constraint": False,
    "resource_exit": "UNRESOLVED",
    "retry_may_raise_or_disable_limits": True,
    "closure_requires_zero_resource_exits": True,
    "algorithmic_controls_are_proposer_only": True,
    "exact_fallback_required_after_miss": True,
}


def _n_object(spec):
    return {
        "rank": len(spec["labels"]),
        "labels": spec["labels"],
        "unit": spec["unit"],
        "N": sorted(spec["N"]),
    }


def _payload_sha(obj):
    payload = {"object_schema": "umtc-v1", "object": obj}
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def _positive_ladder(value):
    return (isinstance(value, list) and value and
            all(isinstance(v, int) and not isinstance(v, bool) and v > 0 for v in value) and
            value == sorted(set(value)))


def _validate_algorithm(execution):
    """The recertification algorithm is part of the frozen experiment, not ambient shell state."""
    alg = execution.get("algorithm")
    if not isinstance(alg, dict) or set(alg) != ALGORITHM_KEYS:
        raise ValueError("manifest must declare the complete C4 algorithm policy")
    if (alg["pentagon_engine"] != "singular" or alg["pentagon_presolve"] is not True or
            alg["presolve_m1_units"] is not True or
            not isinstance(alg["presolve_budget_seconds"], int) or
            isinstance(alg["presolve_budget_seconds"], bool) or
            alg["presolve_budget_seconds"] < 0 or
            not isinstance(alg["presolve_max_pops"], int) or
            isinstance(alg["presolve_max_pops"], bool) or
            alg["presolve_max_pops"] < 0 or
            not isinstance(alg["presolve_fallback_max_pops"], int) or
            isinstance(alg["presolve_fallback_max_pops"], bool) or
            alg["presolve_fallback_max_pops"] < 0 or
            alg["c4_certificate_first"] is not True or
            alg["c4_gauge_basis"] != "cost_aware" or
            alg["c4_candidate_search"] != "adaptive_term_count" or
            not isinstance(alg["c4_candidate_window"], int) or
            isinstance(alg["c4_candidate_window"], bool) or
            alg["c4_candidate_window"] <= 0 or
            not isinstance(alg["c4_candidate_window_min_generators"], int) or
            isinstance(alg["c4_candidate_window_min_generators"], bool) or
            alg["c4_candidate_window_min_generators"] <= 0 or
            alg["c4_bounded_gb"] != "std" or
            not isinstance(alg["c4_bounded_stage_budget_seconds"], int) or
            isinstance(alg["c4_bounded_stage_budget_seconds"], bool) or
            alg["c4_bounded_stage_budget_seconds"] < 0 or
            not _positive_ladder(alg["c4_slice_degree_bounds"]) or
            not _positive_ladder(alg["c4_strata_degree_bounds"]) or
            alg["c4_strata_gauge"] != "m1_basis" or
            alg["c4_strata_cover"] != "product_then_pivots" or
            alg["c4_generator_core"] != "term_count_geometric_prefix" or
            not isinstance(alg["c4_generator_core_threshold"], int) or
            isinstance(alg["c4_generator_core_threshold"], bool) or
            alg["c4_generator_core_threshold"] <= 0 or
            not isinstance(alg["c4_witness_smax"], int) or
            isinstance(alg["c4_witness_smax"], bool) or
            alg["c4_witness_smax"] <= 0 or
            alg["c4_unbounded_fallback"] is not True or
            alg["c4_toric_full_determinant"] is not True or
            alg["stop_after_fusion_counterexample"] is not True or
            not isinstance(alg["c4_toric_max_branch_variables"], int) or
            isinstance(alg["c4_toric_max_branch_variables"], bool) or
            not 1 <= alg["c4_toric_max_branch_variables"] <= 12):
        raise ValueError("manifest C4 algorithm policy is unsupported or incomplete")
    return alg


def load_manifest(path, kb_dir=None, repo=None):
    doc = json.load(open(path))
    if doc.get("schema") != SCHEMA or doc.get("ruleset") != kb_ingest.RULESET:
        raise ValueError("manifest schema or target ruleset is not current")
    execution = doc.get("execution", {})
    budget = execution.get("budget_seconds")
    memory = execution.get("mem_envelope_gb")
    if (execution.get("jobs") != 1 or execution.get("threads_per_worker") != 1 or
            execution.get("ingest") is not False or
            not isinstance(budget, int) or isinstance(budget, bool) or budget < 0 or
            not isinstance(memory, (int, float)) or isinstance(memory, bool) or
            not math.isfinite(memory) or memory < 0):
        raise ValueError("manifest must specify a single-threaded, serial, no-ingest "
                         "compute phase with nonnegative, disable-able watchdogs")
    if execution.get("resource_policy") != RESOURCE_POLICY:
        raise ValueError("manifest must declare resource limits scientifically non-semantic")
    _validate_algorithm(execution)
    rows = doc.get("rings", [])
    invalidated = doc.get("invalidated_targets")
    rings = [r.get("ring") for r in rows]
    specs = [r.get("spec") for r in rows]
    if (not rows or len(rings) != len(set(rings)) or
            len(specs) != len(set(specs)) or
            not isinstance(invalidated, list)):
        raise ValueError("manifest ring/spec partition is empty or not unique")
    for row in rows:
        if (not isinstance(row.get("spec"), str) or
                os.path.basename(row["spec"]) != row["spec"] or
                not SHA256.fullmatch(str(row.get("payload_sha256", "")))):
            raise ValueError("manifest contains an unsafe spec name or invalid payload hash")
    excluded_rings = [row.get("ring") for row in invalidated]
    if (len(excluded_rings) != len(set(excluded_rings)) or
            set(excluded_rings) & set(rings)):
        raise ValueError("manifest active and invalidated targets are not disjoint")
    for row in invalidated:
        if (set(row) != {
                "ring", "payload_sha256", "validity_event_id"} or
                not isinstance(row["ring"], str) or not row["ring"] or
                not SHA256.fullmatch(str(row["payload_sha256"])) or
                not isinstance(row["validity_event_id"], str) or
                not row["validity_event_id"].startswith("EV-")):
            raise ValueError("manifest contains an invalid evidence-validity exclusion")
    kb_dir = kb_ingest.KB if kb_dir is None else kb_dir
    repo = os.path.dirname(kb_dir) if repo is None else repo
    folded = kb_validity.current_validity(kb=kb_dir, repo=repo)
    current_invalidated = {
        sid[len("NOCAT:"):]: event
        for sid, event in folded.items()
        if sid.startswith("NOCAT:") and
        event["evidence_validity"] == "INVALIDATED"
    }
    declared = {row["ring"]: row for row in invalidated}
    if set(declared) != set(current_invalidated):
        raise ValueError(
            "manifest invalidated-target set differs from the current validity registry")
    for ring, row in declared.items():
        event = current_invalidated[ring]
        if (row["payload_sha256"] != event["subject_payload_sha256"] or
                row["validity_event_id"] != event["event_id"]):
            raise ValueError(
                "manifest invalidation identity differs for %s" % ring)
    return doc


def resolve_specs(manifest_path, spec_dir, kb_dir=None, repo=None):
    """Resolve and identity-check the exact manifest set in submission order."""
    man = load_manifest(manifest_path, kb_dir=kb_dir, repo=repo)
    paths = []
    for row in man["rings"]:
        path = os.path.join(spec_dir, row["spec"])
        if not os.path.isfile(path):
            raise ValueError("missing manifest spec: %s" % row["spec"])
        spec = db_schema.validate_spec(
            db_schema.load_spec_document(path))
        if spec.get("ring") != row["ring"]:
            raise ValueError("manifest/spec ring mismatch for %s" % row["spec"])
        if spec.get("F") or spec.get("R"):
            raise ValueError(
                "C4 NOCAT audit requires an N-only spec for %s" % row["ring"])
        if _payload_sha(_n_object(spec)) != row["payload_sha256"]:
            raise ValueError("manifest/spec N payload mismatch for %s" % row["ring"])
        paths.append(os.path.abspath(path))
    return paths


def validate_run(manifest_path, run_dir, kb_dir=None, repo=None):
    """Whole-set barrier: return validated (ring, result_path, result_doc) rows."""
    man = load_manifest(manifest_path, kb_dir=kb_dir, repo=repo)
    expected = {r["ring"]: r for r in man["rings"]}
    result_paths = sorted(glob.glob(os.path.join(run_dir, "*", "ring_result.json")))
    found = {}
    validated = []
    for path in result_paths:
        doc = db_schema.validate_ring_result(json.load(open(path)))
        ring = doc["ring"]
        if ring in found:
            raise ValueError("duplicate ring_result for %s" % ring)
        found[ring] = path
        if ring not in expected:
            raise ValueError("unexpected ring_result outside the manifest: %s" % ring)
        if doc["pipeline_status"] != "EMPTY":
            raise ValueError("%s is %s, not C4-admitted EMPTY" %
                             (ring, doc["pipeline_status"]))
        if _payload_sha(doc["object"]) != expected[ring]["payload_sha256"]:
            raise ValueError("%s result N payload differs from the frozen manifest" % ring)
        kb_ingest._nocat_proof_grade(doc, path)
        validated.append((ring, path, doc))
    missing = sorted(set(expected) - set(found))
    if missing:
        raise ValueError("missing C4 results: %s" % ", ".join(missing))

    summary_path = os.path.join(run_dir, "run_summary.json")
    summary = json.load(open(summary_path))
    if summary.get("n_specs") != len(expected):
        raise ValueError("run summary cardinality does not match the manifest")
    submitted = [r.get("spec") for r in summary.get("rows", [])]
    if set(submitted) != {r["spec"] for r in man["rings"]} or len(submitted) != len(set(submitted)):
        raise ValueError("run summary is not an exact spec partition")
    return sorted(validated)


def validate_kb_targets(manifest_path, kb_dir=None, repo=None):
    """Bind the harvest target set to the current historical KB objects before any mutation."""
    kb_dir = kb_ingest.KB if kb_dir is None else kb_dir
    repo = os.path.dirname(kb_dir) if repo is None else repo
    man = load_manifest(manifest_path, kb_dir=kb_dir, repo=repo)
    expected = {r["ring"]: r for r in man["rings"]}
    excluded = {r["ring"]: r for r in man["invalidated_targets"]}
    present = {
        os.path.basename(path)[len("NOCAT__"):-len(".json")]
        for path in glob.glob(os.path.join(kb_dir, "objects", "NOCAT__*.json"))
    }
    if present != set(expected) | set(excluded):
        raise ValueError("current KB NOCAT set differs from the frozen campaign manifest")
    folded = kb_validity.current_validity(kb=kb_dir, repo=repo)
    for ring, row in {**expected, **excluded}.items():
        path = os.path.join(kb_dir, "objects", "NOCAT__%s.json" % ring)
        entry = json.load(open(path))
        if (entry.get("id") != "NOCAT:%s" % ring or
                entry.get("classification", {}).get("type") != "no_categorification" or
                entry.get("payload_sha256") != row["payload_sha256"] or
                _payload_sha(entry["payload"]["object"]) != row["payload_sha256"]):
            raise ValueError("%s KB target identity differs from the frozen manifest" % ring)
        status = kb_validity.status_for_entry(
            entry, kb=kb_dir, repo=repo, folded=folded)
        expected_status = "INVALIDATED" if ring in excluded else "VALID"
        if status != expected_status:
            raise ValueError(
                "%s evidence validity is %s, expected %s" %
                (ring, status, expected_status))


def harvest(manifest_path, run_dir, check_only=False):
    rows = validate_run(manifest_path, run_dir)
    validate_kb_targets(manifest_path)
    if check_only:
        print("nocat-recert: %d/%d artifacts pass the whole-set C4 barrier" %
              (len(rows), len(rows)))
        return
    kb_ingest.release_c4_ruleset()
    for ring, path, _doc in rows:
        kb_ingest.ingest_ring_result(path, os.path.dirname(path))
    for ring, _path, _doc in rows:
        entry_path = os.path.join(
            kb_ingest.KB, "objects", "NOCAT__%s.json" % ring)
        entry = json.load(open(entry_path))
        if entry.get("window", {}).get("ruleset") != kb_ingest.RULESET:
            raise RuntimeError("%s did not receive the C4 ruleset stamp" % ring)
        db_schema.validate_nocat_grade(entry["grades"]["no_categorification"])
    print("nocat-recert: %d/%d NOCAT entries upgraded under %s" %
          (len(rows), len(rows), kb_ingest.RULESET))


def main():
    ap = argparse.ArgumentParser(description="C4 historical-NOCAT campaign barrier")
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("resolve")
    p.add_argument("--manifest", required=True)
    p.add_argument("--spec-dir", required=True)
    p = sub.add_parser("harvest")
    p.add_argument("--manifest", required=True)
    p.add_argument("--run", required=True)
    p.add_argument("--check-only", action="store_true")
    args = ap.parse_args()
    if args.command == "resolve":
        for path in resolve_specs(args.manifest, args.spec_dir):
            print(path)
    else:
        harvest(args.manifest, args.run, args.check_only)


if __name__ == "__main__":
    main()
