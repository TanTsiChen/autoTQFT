"""Build and validate candidate-scoped no-ingest discovery campaigns.

``discovery-campaign@v1`` is deliberately distinct from
the retired ``production-campaign@v2``. It binds one untrusted candidate, its exact
claim-obligation plan, a clean code snapshot, the released rules, all theory
boundary entries, and a two-phase external-source firewall.  It grants no
product ingest or writer authority.
"""

import argparse
import hashlib
import json
import os
import subprocess

import jsonschema

import discovery_claims as CLAIMS
import theory_boundary_gate as THEORY_BOUNDARY
import theory_candidate as CANDIDATE


SCHEMA = "discovery-campaign@v1"
BOUNDARY_SCHEMA = "discovery-boundary-disposition@v1"
AUTHORITY = "candidate_scoped_no_ingest_no_product_writer"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "discovery_campaign_v1.schema.json")
RULESET_FILE = "kb/registry/profiles.json"
CLAIM_REGISTRY_FILE = "prototype/discovery_claim_registry.json"
THEORY_BOUNDARY_FILE = "prototype/theory_boundary_registry.json"

EXTERNAL_SOURCE_ENVIRONMENT = frozenset({
    "AUTOTQFT_EXTERNAL_DB_ROOT",
    "ANYONWIKI_DIR",
    "GANNONHOEHN_DIR",
    "KAC_ARCHIVE",
    "KAC_BIN",
    "KAC_SOURCE_CAPTURE",
    "KAC_VALIDATION_DERIVED",
})

# A prior autoTQFT product is not an external database, so it stays distinct
# from the seven-variable external-source firewall recorded in campaign
# manifests.  It is nevertheless forbidden proposer input and must be removed
# at the same source-blind execution boundary.
PRIOR_PRODUCT_ENVIRONMENT = frozenset({"KB_DIR"})

_RUNTIME_ATTESTATION = [
    "python_runtime",
    "julia_runtime",
    "oscar_environment",
    "singular_runtime",
    "platform",
    "thread_environment",
    "resource_controls",
]

_EXACT_INPUT_AND_IDENTITY = {
    "numeric_algebraic_root_selector_resolution",
    "truncated_digest_identity_boundary",
    "artifact_identity_and_replay_controls",
}
_NOVELTY_BOUNDARIES = {
    "named_family_and_novelty_catalogue_scope",
    "kac_external_capture_window",
    "external_validation_depth_windows",
    "kac_product_comparison_rank",
    "external_numeric_minpoly_recognition_windows",
    "external_twist_rational_candidate_window",
    "external_numeric_validation_tolerances",
    "finite_external_convention_variant_sweep",
    "diagnostic_category_prefix_caps",
}
_REFINEMENT_LANES = {
    "pivotal_enrichment",
    "balanced_enrichment",
    "ribbon_enrichment",
    "modular_enrichment",
    "compatible_unitarity_enrichment",
}

_EXECUTION_POLICY = {
    "candidate_freeze_precedes_external_access": True,
    "proposal_miss_outcome":
        "UNRESOLVED_NO_NEGATIVE_NO_COVERAGE_CLAIM",
    "resource_stop_semantics":
        "OPERATIONAL_NONTERMINAL_OBLIGATION_REMAINS_OPEN",
    "optional_enrichment_failure_effect":
        "NO_EFFECT_ON_PROVED_BLOCKING_LOWER_PROFILE",
    "product_ingest": "forbidden",
    "product_writer": "forbidden",
    "runtime_attestation_required": list(_RUNTIME_ATTESTATION),
}


def _reject_floats(value):
    if isinstance(value, float):
        raise ValueError("discovery campaign contains a floating value")
    if isinstance(value, list):
        for item in value:
            _reject_floats(item)
    elif isinstance(value, dict):
        for item in value.values():
            _reject_floats(item)


def _canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _campaign_id(body):
    digest = hashlib.sha256(
        b"autoTQFT\0discovery-campaign@v1\0" +
        _canonical_bytes(body)).hexdigest()
    return "discovery-campaign-sha256:" + digest


def _repo_file(repo, relative):
    path = os.path.realpath(os.path.join(repo, relative))
    if os.path.commonpath([os.path.realpath(repo), path]) != os.path.realpath(repo):
        raise ValueError("repository binding escapes the repository")
    return path


def _ruleset_binding(repo):
    path = _repo_file(repo, RULESET_FILE)
    raw = open(path, "rb").read()
    document = CANDIDATE._load_json_bytes(
        raw, "ruleset registry", allow_float=False)
    current = document.get("current")
    if (
            document.get("schema") != "profiles-registry@v1" or
            not isinstance(current, str) or
            current not in document.get("rulesets", {})):
        raise ValueError("ruleset registry current key does not resolve")
    return {
        "schema": document["schema"],
        "file": RULESET_FILE,
        "file_sha256": hashlib.sha256(raw).hexdigest(),
        "ruleset": current,
    }


def _theory_boundary_binding(repo):
    path = _repo_file(repo, THEORY_BOUNDARY_FILE)
    registry, raw = THEORY_BOUNDARY.load_registry(path)
    nonretired = [
        row for row in registry["entries"] if row["status"] != "retired"
    ]
    return registry, {
        "schema": registry["schema"],
        "file": THEORY_BOUNDARY_FILE,
        "file_sha256": hashlib.sha256(raw).hexdigest(),
        "entry_count": len(registry["entries"]),
        "nonretired_entry_count": len(nonretired),
    }


def current_code_snapshot(repo=REPO, *, require_clean=True):
    def git(*args):
        return subprocess.check_output(
            ["git", *args], cwd=repo, text=True).strip()

    status = git("status", "--porcelain=v1")
    if require_clean and status:
        raise ValueError("discovery campaign requires a clean code snapshot")
    commit = git("rev-parse", "HEAD")
    tree = git("rev-parse", "HEAD^{tree}")
    return {
        "commit_sha": commit,
        "tree_sha": tree,
        "worktree_state": "clean" if not status else "dirty",
    }


def _validate_code_snapshot(repo, snapshot):
    if snapshot.get("worktree_state") != "clean":
        raise ValueError("discovery campaign snapshot is not clean")
    commit = snapshot.get("commit_sha")
    tree = snapshot.get("tree_sha")
    try:
        subprocess.check_call(
            ["git", "cat-file", "-e", "%s^{commit}" % commit],
            cwd=repo,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL)
        expected_tree = subprocess.check_output(
            ["git", "rev-parse", "%s^{tree}" % commit],
            cwd=repo, text=True).strip()
    except (subprocess.CalledProcessError, TypeError) as exc:
        raise ValueError("discovery code snapshot commit is unavailable") from exc
    if tree != expected_tree:
        raise ValueError("discovery code snapshot tree does not match its commit")
    return snapshot


def _selected_lane_ids(plan):
    return {
        row["id"]
        for field in ("blocking_lanes", "nonblocking_enrichment_lanes")
        for row in plan[field]
    }


def _boundary_relation(entry, plan):
    entry_id = entry["id"]
    semantic_class = entry["semantic_class"]
    lanes = _selected_lane_ids(plan)
    novelty_selected = "candidate_novelty" in lanes

    if entry_id in _EXACT_INPUT_AND_IDENTITY:
        return "selected_exact_input_and_identity_requirement"
    if entry_id == "supplied_f_r_non_enumerative_route":
        return "selected_nonenumerative_local_validity"
    if entry_id == "multiplicity_free_production_boundary":
        if plan["presentation_profile"] == "multiplicity@v2":
            return "scalar_production_route_not_selected"
        return "selected_nonenumerative_local_validity"
    if entry_id == "matrix_multiplicity_stack_boundary":
        if plan["presentation_profile"] == "multiplicity@v2":
            return (
                "selected_local_matrix_validity_global_components_retained")
        return "retained_outside_selected_claim"
    if entry_id == "categorical_refinement_enumeration_boundary":
        if lanes & _REFINEMENT_LANES:
            return "selected_profile_case_or_unresolved"
        return "retained_outside_selected_claim"
    if entry_id == "native_integer_addressability":
        return "selected_profile_case_or_unresolved"
    if novelty_selected and entry_id in _NOVELTY_BOUNDARIES:
        return "selected_reference_disposition_no_miss_authority"

    if semantic_class in {"scientific_window", "capability_boundary"}:
        return "retained_outside_selected_claim"
    if semantic_class == "proposer_control":
        return "proposer_only_miss_nonterminal"
    if semantic_class == "lossless_route_switch":
        return "lossless_route_if_selected"
    if semantic_class == "theorem_bound":
        return "theorem_hypotheses_if_selected"
    if semantic_class == "operational_stop":
        return "operational_nonterminal"
    if semantic_class == "diagnostic_scope":
        return "diagnostic_no_terminal_authority"
    if semantic_class == "representation_shape":
        return "exact_representation_if_selected"
    raise ValueError("unsupported theory boundary semantic class")


def build_boundary_disposition(registry, plan):
    rows = []
    for entry in sorted(registry["entries"], key=lambda row: row["id"]):
        if entry["status"] == "retired":
            continue
        rows.append({
            "id": entry["id"],
            "semantic_class": entry["semantic_class"],
            "registry_status": entry["status"],
            "claim_relation": _boundary_relation(entry, plan),
        })
    return {
        "schema": BOUNDARY_SCHEMA,
        "semantics":
            "accounting_only_does_not_close_or_waive_registry_gaps",
        "entries": rows,
    }


def _source_firewall(plan, claim_registry):
    lane_index = {
        row["id"]: row for row in claim_registry["lanes"]
    }
    selected = _selected_lane_ids(plan) | {"proposal_search"}
    blind = [
        row["id"] for row in claim_registry["lanes"]
        if row["id"] in selected and row["source_access"] == "forbidden"
    ]
    post_freeze = [
        row["id"] for row in claim_registry["lanes"]
        if row["id"] in selected and row["source_access"] ==
        "pinned_read_only_after_candidate_freeze"
    ]
    if any(lane not in lane_index for lane in selected):
        raise ValueError("discovery plan selects an unknown source-policy lane")
    return {
        "schema": "external-source-firewall@v1",
        "variables": sorted(EXTERNAL_SOURCE_ENVIRONMENT),
        "source_blind_lanes": blind,
        "post_freeze_source_lanes": post_freeze,
    }


def _scientific_control_firewall(theory_registry):
    controls = sorted({
        control
        for entry in theory_registry["entries"]
        for control in entry["controls"]
    })
    return {
        "schema": "claim-control-firewall@v1",
        "ambient_policy":
            "scrub_every_registry_control_then_install_only_lane_explicit_controls",
        "registry_controls": controls,
        # T-DISC-POSITIVE owns the successor lane-specific control set.  The
        # contract starts from no ambient theory switch, so product
        # completeness or NOCAT modes cannot leak into a candidate check.
        "installed_controls": {},
    }


def build_campaign(
        root, candidate_file, code_snapshot, *, repo=REPO,
        claim_registry_path=None):
    claim_registry_path = claim_registry_path or _repo_file(
        repo, CLAIM_REGISTRY_FILE)
    candidate_path = CANDIDATE._payload_path(root, candidate_file)
    candidate_raw = open(candidate_path, "rb").read()
    candidate = CANDIDATE._load_json_bytes(
        candidate_raw, "theory-candidate envelope", allow_float=False)
    CANDIDATE.validate_envelope(
        candidate, root=root, registry_path=claim_registry_path)
    request = candidate["body"]["requested_claim"]
    plan = CLAIMS.compile_plan(
        request["presentation_profile"],
        request["blocking_profile"],
        request["blocking_claims"],
        request["optional_enrichment_profiles"],
        registry_path=claim_registry_path)
    claim_registry, claim_raw = CLAIMS.load_registry(claim_registry_path)
    expected_claim_path = _repo_file(repo, CLAIM_REGISTRY_FILE)
    if os.path.realpath(claim_registry_path) != os.path.realpath(expected_claim_path):
        raise ValueError(
            "discovery campaign must bind the repository claim registry")
    theory_registry, theory_binding = _theory_boundary_binding(repo)
    _validate_code_snapshot(repo, code_snapshot)
    body = {
        "authority": AUTHORITY,
        "code_snapshot": dict(code_snapshot),
        "ruleset": _ruleset_binding(repo),
        "claim_registry": {
            "schema": claim_registry["schema"],
            "file": CLAIM_REGISTRY_FILE,
            "file_sha256": hashlib.sha256(claim_raw).hexdigest(),
        },
        "theory_boundary_registry": theory_binding,
        "theory_boundary_disposition": build_boundary_disposition(
            theory_registry, plan),
        "candidate": {
            "file": candidate_file,
            "file_sha256": hashlib.sha256(candidate_raw).hexdigest(),
            "candidate_record_id": candidate["candidate_record_id"],
        },
        "obligation_plan": plan,
        "source_firewall": _source_firewall(plan, claim_registry),
        "scientific_control_firewall": _scientific_control_firewall(
            theory_registry),
        "execution_policy": dict(_EXECUTION_POLICY),
    }
    campaign = {
        "schema": SCHEMA,
        "campaign_id": _campaign_id(body),
        "body": body,
    }
    validate_campaign(
        campaign, root=root, repo=repo,
        claim_registry_path=claim_registry_path)
    return campaign


def validate_campaign(
        campaign, *, root, repo=REPO, claim_registry_path=None):
    claim_registry_path = claim_registry_path or _repo_file(
        repo, CLAIM_REGISTRY_FILE)
    if os.path.realpath(claim_registry_path) != os.path.realpath(
            _repo_file(repo, CLAIM_REGISTRY_FILE)):
        raise ValueError(
            "discovery campaign must bind the repository claim registry")
    _reject_floats(campaign)
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator(schema).validate(campaign)
    body = campaign["body"]
    if body["authority"] != AUTHORITY:
        raise ValueError("discovery campaign authority changed")
    if campaign["campaign_id"] != _campaign_id(body):
        raise ValueError("discovery campaign identity is stale")
    _validate_code_snapshot(repo, body["code_snapshot"])
    if body["ruleset"] != _ruleset_binding(repo):
        raise ValueError("discovery campaign ruleset binding is stale")
    claim_registry, claim_raw = CLAIMS.load_registry(claim_registry_path)
    expected_claim_binding = {
        "schema": claim_registry["schema"],
        "file": CLAIM_REGISTRY_FILE,
        "file_sha256": hashlib.sha256(claim_raw).hexdigest(),
    }
    if body["claim_registry"] != expected_claim_binding:
        raise ValueError("discovery claim-registry binding is stale")
    theory_registry, theory_binding = _theory_boundary_binding(repo)
    if body["theory_boundary_registry"] != theory_binding:
        raise ValueError("discovery theory-boundary binding is stale")

    candidate_path = CANDIDATE._payload_path(
        root, body["candidate"]["file"])
    candidate_raw = open(candidate_path, "rb").read()
    if body["candidate"]["file_sha256"] != hashlib.sha256(
            candidate_raw).hexdigest():
        raise ValueError("discovery candidate-envelope bytes are stale")
    candidate = CANDIDATE._load_json_bytes(
        candidate_raw, "theory-candidate envelope", allow_float=False)
    CANDIDATE.validate_envelope(
        candidate, root=root, registry_path=claim_registry_path)
    if body["candidate"]["candidate_record_id"] != candidate[
            "candidate_record_id"]:
        raise ValueError("discovery candidate record identity is stale")
    request = candidate["body"]["requested_claim"]
    expected_plan = CLAIMS.compile_plan(
        request["presentation_profile"],
        request["blocking_profile"],
        request["blocking_claims"],
        request["optional_enrichment_profiles"],
        registry_path=claim_registry_path)
    if body["obligation_plan"] != expected_plan:
        raise ValueError("discovery obligation plan is stale or mutated")
    if body["theory_boundary_disposition"] != build_boundary_disposition(
            theory_registry, expected_plan):
        raise ValueError(
            "discovery theory-boundary disposition is stale or incomplete")
    if body["source_firewall"] != _source_firewall(
            expected_plan, claim_registry):
        raise ValueError("discovery source firewall is stale or mutated")
    if body["scientific_control_firewall"] != (
            _scientific_control_firewall(theory_registry)):
        raise ValueError(
            "discovery scientific-control firewall is stale or mutated")
    if body["execution_policy"] != _EXECUTION_POLICY:
        raise ValueError("discovery execution policy is stale or mutated")
    return campaign


def source_blind_environment(
        campaign, base_environment, *, root, repo=REPO):
    """Return the candidate-generation environment with all sources removed."""
    validate_campaign(campaign, root=root, repo=repo)
    environment = dict(base_environment)
    scientific_controls = campaign["body"][
        "scientific_control_firewall"]["registry_controls"]
    forbidden = (
        EXTERNAL_SOURCE_ENVIRONMENT | PRIOR_PRODUCT_ENVIRONMENT |
        set(scientific_controls))
    for variable in forbidden:
        environment.pop(variable, None)
    environment.update(campaign["body"][
        "scientific_control_firewall"]["installed_controls"])
    if any(variable in environment for variable in forbidden):
        raise ValueError("discovery source or claim-control firewall did not close")
    return environment


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="build or validate a candidate-scoped discovery campaign")
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build")
    build.add_argument("root")
    build.add_argument("candidate_file")
    build.add_argument("--repo", default=REPO)
    check = sub.add_parser("validate")
    check.add_argument("campaign")
    check.add_argument("--root", required=True)
    check.add_argument("--repo", default=REPO)
    args = parser.parse_args(argv)

    if args.command == "build":
        snapshot = current_code_snapshot(args.repo, require_clean=True)
        campaign = build_campaign(
            args.root, args.candidate_file, snapshot, repo=args.repo)
        print(json.dumps(campaign, indent=1, sort_keys=True))
        return 0
    document = CANDIDATE._load_json_bytes(
        open(args.campaign, "rb").read(),
        "discovery campaign", allow_float=False)
    validate_campaign(document, root=args.root, repo=args.repo)
    print(
        "discovery campaign: %s (%d boundary entries)" %
        (
            document["campaign_id"],
            len(document["body"]["theory_boundary_disposition"]["entries"]),
        ))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
