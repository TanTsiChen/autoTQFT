"""Compile and validate claim-calibrated Stage-I verification plans.

The registry has planning authority only.  It selects exact obligations from
two independent axes:

* the categorical profile of one supplied presentation; and
* the scientific scope being claimed for that presentation or campaign.

It never issues a verdict and never grants writer authority.  In particular,
``multiplicity@v2`` selects the matrix coordinate verifier but does not imply a
matrix solver-exhaustion or global-quotient claim.  Optional stronger profiles
are emitted as nonblocking enrichment lanes, so their failure cannot erase a
proved lower-profile object.
"""

import argparse
import hashlib
import json
import os

import jsonschema


REGISTRY_SCHEMA = "discovery-claim-registry@v1"
PLAN_SCHEMA = "discovery-obligation-plan@v1"
AUTHORITY = "claim_planning_only_no_verdict_no_writer"

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(_HERE, "discovery_claim_registry.json")
REGISTRY_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "discovery_claim_registry_v1.schema.json")
PLAN_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "discovery_obligation_plan_v1.schema.json")

_DISCOVERY_ALLOWED_CLAIMS = {
    "object_existence",
    "reference_scoped_novelty",
}
_GLOBAL_LANES = {
    "symmetry_family_coverage",
    "finite_window_census",
    "external_route_qualification",
    "blind_product_genesis",
    "external_union_validation",
}
_LOCAL_EXACT_LANES = {
    "fusion_validity",
    "braided_enrichment",
    "pivotal_enrichment",
    "balanced_enrichment",
    "ribbon_enrichment",
    "modular_enrichment",
    "compatible_unitarity_enrichment",
}
_FORBIDDEN_INFERENCES = [
    "a proposal miss or operational stop cannot imply nonexistence",
    "one exact presentation cannot imply solution-family exhaustion",
    "candidate-centered equivalence cannot imply a global exactly-once quotient",
    "failure of an optional enrichment cannot reject a proved lower profile",
    "absence of a database or literature match cannot by itself prove novelty",
]
_PRODUCT_GENESIS_PARENTS = (
    "finite_window_census",
    "symmetry_family_coverage",
)
_PRODUCT_GENESIS_OBLIGATIONS = (
    "three_source_route_qualification_item_accounting",
    "qualification_genesis_dependency_closure",
    "qualification_no_ingest_no_product_writer",
    "clean_blind_product_restart",
    "guarded_product_item_accounting",
    "product_exactly_once_category_identity",
    "three_source_native_profile_record_union_disposition",
    "external_validation_claim_separation",
    "canonical_spine_and_migration_replay",
)
_PRODUCT_GENESIS_DIMENSIONS = (
    "product_item_accounting",
    "external_native_profile_record_union_disposition",
)


def _no_duplicate_object(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate JSON key in discovery claim input")
        out[key] = value
    return out


def _load_exact_json_bytes(raw, label):
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("%s is not UTF-8" % label) from exc
    try:
        return json.loads(
            text,
            object_pairs_hook=_no_duplicate_object,
            parse_float=lambda _value: (
                (_ for _ in ()).throw(
                    ValueError(
                        "%s contains a floating-point JSON value" % label))),
            parse_constant=lambda _value: (
                (_ for _ in ()).throw(
                    ValueError(
                        "%s contains a non-finite JSON value" % label))),
        )
    except json.JSONDecodeError as exc:
        raise ValueError("%s is not valid JSON" % label) from exc


def _reject_floats(value, label):
    if isinstance(value, float):
        raise ValueError("%s contains a floating-point value" % label)
    if isinstance(value, list):
        for item in value:
            _reject_floats(item, label)
    elif isinstance(value, dict):
        for item in value.values():
            _reject_floats(item, label)


def _schema(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def _unique_index(rows, label):
    index = {}
    for row in rows:
        item_id = row["id"]
        if item_id in index:
            raise ValueError("duplicate %s ID %s" % (label, item_id))
        index[item_id] = row
    return index


def _closure(index, roots, label):
    state = {}
    ordered = []

    def visit(item_id):
        if item_id not in index:
            raise ValueError("unknown %s %s" % (label, item_id))
        if state.get(item_id) == "visiting":
            raise ValueError("cyclic %s inheritance at %s" % (label, item_id))
        if state.get(item_id) == "done":
            return
        state[item_id] = "visiting"
        for parent in index[item_id].get("parents", []):
            visit(parent)
        state[item_id] = "done"
        ordered.append(item_id)

    for root in roots:
        visit(root)
    return ordered


def _ordered_subset(order, selected):
    selected = set(selected)
    return [item for item in order if item in selected]


def _group_obligations(registry, obligation_ids):
    obligations = _unique_index(registry["obligations"], "obligation")
    selected = set(obligation_ids)
    rows = []
    for lane in registry["lanes"]:
        lane_ids = [
            row["id"] for row in registry["obligations"]
            if row["lane"] == lane["id"] and row["id"] in selected
        ]
        if lane_ids:
            rows.append({"id": lane["id"], "obligations": lane_ids})
    accounted = {
        item for row in rows for item in row["obligations"]
    }
    if accounted != selected or not selected.issubset(obligations):
        raise ValueError("obligation grouping is incomplete")
    return rows


def validate_registry(registry):
    _reject_floats(registry, "discovery claim registry")
    jsonschema.Draft202012Validator(
        _schema(REGISTRY_SCHEMA_PATH)).validate(registry)
    if (registry["schema"] != REGISTRY_SCHEMA or
            registry["authority"] != AUTHORITY):
        raise ValueError("unsupported discovery claim registry authority")

    dimensions = _unique_index(
        registry["completeness_dimensions"], "completeness dimension")
    lanes = _unique_index(registry["lanes"], "lane")
    obligations = _unique_index(registry["obligations"], "obligation")
    presentations = _unique_index(
        registry["presentation_profiles"], "presentation profile")
    profiles = _unique_index(
        registry["categorical_profiles"], "categorical profile")
    claims = _unique_index(registry["claim_scopes"], "claim scope")

    if set(presentations) != {"scalar@v1", "multiplicity@v2"}:
        raise ValueError("discovery presentation profiles are incomplete")
    if set(registry["discovery_campaign_allowed_claims"]) != (
            _DISCOVERY_ALLOWED_CLAIMS):
        raise ValueError("discovery campaign claim authority changed")

    for obligation in obligations.values():
        if obligation["lane"] not in lanes:
            raise ValueError(
                "obligation %s names an unknown lane" % obligation["id"])
    for row, label in (
            (presentations, "presentation profile"),
            (profiles, "categorical profile"),
            (claims, "claim scope")):
        for item in row.values():
            unknown = set(item["obligations"]) - set(obligations)
            if unknown:
                raise ValueError(
                    "%s %s names unknown obligations %s" %
                    (label, item["id"], sorted(unknown)))

    for profile_id in profiles:
        _closure(profiles, [profile_id], "categorical profile")
    for claim_id in claims:
        _closure(claims, [claim_id], "claim scope")
    for claim in claims.values():
        unknown = set(claim["required_completeness_dimensions"]) - set(
            dimensions)
        if unknown:
            raise ValueError(
                "claim %s names unknown completeness dimensions %s" %
                (claim["id"], sorted(unknown)))

    for profile in profiles.values():
        profile_lanes = {
            obligations[item]["lane"] for item in profile["obligations"]
        }
        if not profile_lanes.issubset(_LOCAL_EXACT_LANES):
            raise ValueError(
                "categorical profile %s contains nonlocal obligations" %
                profile["id"])
    for presentation in presentations.values():
        if any(
                obligations[item]["lane"] != "candidate_intake"
                for item in presentation["obligations"]):
            raise ValueError(
                "presentation indexing must be checked at candidate intake")

    for lane_id in (
            {"candidate_intake", "independent_replay"} |
            _LOCAL_EXACT_LANES |
            {"symmetry_family_coverage", "finite_window_census",
             "blind_product_genesis"}):
        if lanes[lane_id]["source_access"] != "forbidden":
            raise ValueError(
                "%s may not read external proposal sources" % lane_id)
    if lanes["candidate_novelty"]["source_access"] != (
            "pinned_read_only_after_candidate_freeze"):
        raise ValueError("candidate novelty may run only after candidate freeze")
    if lanes["external_route_qualification"]["source_access"] != (
            "pinned_read_only_for_no_ingest_qualification"):
        raise ValueError(
            "external route qualification must be pinned and no-ingest")
    if lanes["external_union_validation"]["source_access"] != (
            "pinned_read_only_after_product_freeze"):
        raise ValueError(
            "external-union validation may run only after product freeze")
    if lanes["external_union_validation"]["authority"] != (
            "guarded_validation_annex_no_product_writer"):
        raise ValueError(
            "external-union validation has annex-only no-patch authority")
    if lanes["blind_product_genesis"]["authority"] != (
            "guarded_product_authority"):
        raise ValueError(
            "only blind product genesis may hold guarded product authority")

    object_claim = claims["object_existence"]
    if object_claim["required_completeness_dimensions"] != [
            "object_coordinate_closure"]:
        raise ValueError(
            "object existence must require only object-coordinate closure")
    novelty_closure = _closure(
        claims, ["reference_scoped_novelty"], "claim scope")
    novelty_dimensions = {
        dimension
        for claim_id in novelty_closure
        for dimension in claims[claim_id][
            "required_completeness_dimensions"]
    }
    if novelty_dimensions != {
            "object_coordinate_closure",
            "candidate_reference_universe_disposition"}:
        raise ValueError("novelty claim has the wrong completeness dimensions")

    product_claim = claims["product_genesis"]
    if tuple(product_claim["parents"]) != _PRODUCT_GENESIS_PARENTS:
        raise ValueError(
            "product genesis must retain both released proposal coordinates")
    if tuple(product_claim["obligations"]) != (
            _PRODUCT_GENESIS_OBLIGATIONS):
        raise ValueError(
            "product genesis differs from the qualification/blind-build/"
            "native-profile-validation contract")
    if tuple(product_claim["required_completeness_dimensions"]) != (
            _PRODUCT_GENESIS_DIMENSIONS):
        raise ValueError(
            "product closure must separate blind item accounting from the "
            "native-profile external record union")
    if "external_source_entity_resolution" in obligations:
        raise ValueError(
            "product genesis cannot require universal external identity")

    for claim_id in registry["discovery_campaign_allowed_claims"]:
        closure = _closure(claims, [claim_id], "claim scope")
        claim_obligations = {
            item for member in closure for item in claims[member]["obligations"]
        }
        claim_lanes = {
            obligations[item]["lane"] for item in claim_obligations
        }
        if claim_lanes & _GLOBAL_LANES:
            raise ValueError(
                "discovery claim %s incorrectly requires global work" %
                claim_id)
    return registry


def load_registry(path=DEFAULT_REGISTRY):
    raw = open(path, "rb").read()
    registry = _load_exact_json_bytes(raw, "discovery claim registry")
    validate_registry(registry)
    return registry, raw


def compile_plan(
        presentation_profile, blocking_profile, blocking_claims,
        optional_enrichment_profiles=(), *, registry_path=DEFAULT_REGISTRY):
    registry, raw = load_registry(registry_path)
    presentations = _unique_index(
        registry["presentation_profiles"], "presentation profile")
    profiles = _unique_index(
        registry["categorical_profiles"], "categorical profile")
    claims = _unique_index(registry["claim_scopes"], "claim scope")
    dimensions = [row["id"] for row in registry["completeness_dimensions"]]

    if presentation_profile not in presentations:
        raise ValueError("unknown presentation profile %s" % presentation_profile)
    profile_closure = _closure(
        profiles, [blocking_profile], "categorical profile")
    claim_closure = _closure(claims, blocking_claims, "claim scope")
    if not set(claim_closure).issubset(_DISCOVERY_ALLOWED_CLAIMS):
        raise ValueError(
            "discovery plan may request only object existence and scoped novelty")

    profile_order = [row["id"] for row in registry["categorical_profiles"]]
    claim_order = [row["id"] for row in registry["claim_scopes"]]
    optional = []
    optional_closure = []
    for profile_id in optional_enrichment_profiles:
        closure = _closure(profiles, [profile_id], "categorical profile")
        if blocking_profile not in closure:
            raise ValueError(
                "optional profile %s does not refine blocking profile %s" %
                (profile_id, blocking_profile))
        optional.append(profile_id)
        optional_closure.extend(closure)
    optional = _ordered_subset(profile_order, optional)
    optional_closure = _ordered_subset(profile_order, optional_closure)

    blocking_obligations = set(presentations[presentation_profile]["obligations"])
    for profile_id in profile_closure:
        blocking_obligations.update(profiles[profile_id]["obligations"])
    required_dimensions = set()
    for claim_id in claim_closure:
        blocking_obligations.update(claims[claim_id]["obligations"])
        required_dimensions.update(
            claims[claim_id]["required_completeness_dimensions"])

    enrichment_obligations = set()
    for profile_id in optional_closure:
        enrichment_obligations.update(profiles[profile_id]["obligations"])
    enrichment_obligations -= blocking_obligations

    plan = {
        "schema": PLAN_SCHEMA,
        "registry": {
            "schema": registry["schema"],
            "file_sha256": hashlib.sha256(raw).hexdigest(),
        },
        "presentation_profile": presentation_profile,
        "blocking_profile": blocking_profile,
        "blocking_claims": _ordered_subset(claim_order, claim_closure),
        "optional_enrichment_profiles": optional,
        "blocking_lanes": _group_obligations(
            registry, blocking_obligations),
        "nonblocking_enrichment_lanes": _group_obligations(
            registry, enrichment_obligations),
        "completeness_dimensions": [
            {
                "id": dimension,
                "disposition": (
                    "required_for_blocking_claim"
                    if dimension in required_dimensions else
                    "retained_outside_selected_claim"),
            }
            for dimension in dimensions
        ],
        "forbidden_inferences": list(_FORBIDDEN_INFERENCES),
    }
    validate_plan(plan, registry_path=registry_path, recompute=False)
    return plan


def validate_plan(plan, *, registry_path=DEFAULT_REGISTRY, recompute=True):
    _reject_floats(plan, "discovery obligation plan")
    jsonschema.Draft202012Validator(
        _schema(PLAN_SCHEMA_PATH)).validate(plan)
    registry, raw = load_registry(registry_path)
    if plan["registry"] != {
            "schema": registry["schema"],
            "file_sha256": hashlib.sha256(raw).hexdigest()}:
        raise ValueError("discovery obligation plan registry binding is stale")
    if recompute:
        expected = compile_plan(
            plan["presentation_profile"],
            plan["blocking_profile"],
            plan["blocking_claims"],
            plan["optional_enrichment_profiles"],
            registry_path=registry_path)
        if plan != expected:
            raise ValueError(
                "discovery obligation plan is incomplete, stale, or mutated")
    return plan


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="build or validate a claim-calibrated discovery plan")
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build")
    build.add_argument("presentation_profile")
    build.add_argument("blocking_profile")
    build.add_argument(
        "--claim", action="append", dest="claims", required=True)
    build.add_argument(
        "--optional-profile", action="append", default=[])
    build.add_argument("--registry", default=DEFAULT_REGISTRY)
    check = sub.add_parser("validate")
    check.add_argument("plan")
    check.add_argument("--registry", default=DEFAULT_REGISTRY)
    args = parser.parse_args(argv)

    if args.command == "build":
        print(json.dumps(
            compile_plan(
                args.presentation_profile,
                args.blocking_profile,
                args.claims,
                args.optional_profile,
                registry_path=args.registry),
            indent=1, sort_keys=True))
        return 0
    document = _load_exact_json_bytes(
        open(args.plan, "rb").read(), "discovery obligation plan")
    validate_plan(document, registry_path=args.registry)
    print(
        "discovery obligation plan: %s / %s (%d blocking lanes, %d optional lanes)" %
        (
            document["presentation_profile"],
            document["blocking_profile"],
            len(document["blocking_lanes"]),
            len(document["nonblocking_enrichment_lanes"]),
        ))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
