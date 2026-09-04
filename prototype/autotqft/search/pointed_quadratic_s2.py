#!/usr/bin/env python3
"""Freeze the first held-out pointed Z2 x Z4 S2 search plan.

This owner selects proposal coordinates only.  It proves the finite
automorphism cover used by the denominator, excludes the previously observed
control orbit, and freezes a small matched proposal budget.  Complete N/F/R
construction, verification, SP2 identity, retention, and later external
comparison remain in their existing owners.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
from itertools import product
import json
from pathlib import Path
from types import MappingProxyType

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
from . import pointed_bicharacter_proposer as LOCAL_PROPOSER
from . import pointed_quadratic as POINTED


SCHEMA = "symmetry-pointed-quadratic-z2-z4-s2-plan@v1-candidate"
PLAN_PREFIX = "symmetry-pointed-quadratic-z2-z4-s2-plan-sha256-"
EXPERIMENT_KEY = "pointed-z2-z4-held-out-s2-v1"
DETERMINISTIC_RULESET = "z2-z4-trace-circular-maximin-four@v1"
LLM_RULESET = "bounded-tool-free-z2-z4-orbit-representative-selection@v1"
PROPOSAL_SLOTS_PER_ARM = 4
RESPONSE_SCHEMA = (
    "symmetry-pointed-quadratic-z2-z4-s2-response@v1-candidate")
RESPONSE_AUTHORITY = "bounded_untrusted_s2_parameter_response_no_verdict"
TASK_ID = "T-AI-PROPOSE-Z2Z4-S2"
PROFILE = "finite-symmetry-pointed-z2-z4-s2"
ADJUDICATOR = "autotqft.search.pointed_quadratic_s2.validate_response"
ARTIFACT_PATH = "proposals/theory/T-AI-PROPOSE-Z2Z4-S2__llm_guided.json"
_DOMAIN = b"autoTQFT\0pointed-z2-z4-held-out-s2-plan@v1\0"
_CONTROL_PARAMETER_CODE = "p11-q1"
_PROTOTYPE = Path(__file__).resolve().parents[2]
_RESPONSE_SCHEMA_PATH = (
    _PROTOTYPE / "schemas" /
    "symmetry_pointed_quadratic_z2_z4_s2_response_v1_candidate.schema.json")
_FALSE_AUTHORITIES = MappingProxyType({
    "scientific_authority": False,
    "execution_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
    "family_exhaustion_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "global_equivalence_quotient_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "permanent_llm_share_authority": False,
    "permanent_proposer_role_authority": False,
})


class PointedQuadraticS2Rejected(ValueError):
    """The finite cover, held-out boundary, or frozen plan changed."""


def _reject(message: str) -> None:
    raise PointedQuadraticS2Rejected(message)


def _copy_exact(value: object):
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise PointedQuadraticS2Rejected(
            "pointed Z2 x Z4 S2 value is not exact JSON") from exc


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _content_id(body: object) -> str:
    return PLAN_PREFIX + _sha256(
        _DOMAIN + b"PLAN\0" + CI.canonical_bytes(body))


def _reference(document, id_field, schema):
    raw = CI.canonical_bytes(document)
    return REFERENCE.build(document[id_field], schema, raw)


def _add(left, right):
    return ((left[0] + right[0]) % 2, (left[1] + right[1]) % 4)


def _scale(multiplier, value):
    return ((multiplier * value[0]) % 2,
            (multiplier * value[1]) % 4)


def _apply(images, value):
    return _add(
        _scale(value[0], images[0]),
        _scale(value[1], images[1]))


def _automorphisms(coordinates):
    maps = []
    for images in product(coordinates, repeat=2):
        if (_scale(2, images[0]) != (0, 0) or
                _scale(4, images[1]) != (0, 0)):
            continue
        mapping = tuple(_apply(images, value) for value in coordinates)
        if len(set(mapping)) != len(coordinates):
            continue
        if not all(
                _apply(images, _add(left, right)) == _add(
                    _apply(images, left), _apply(images, right))
                for left in coordinates for right in coordinates):
            _reject("automorphism candidate lost the group law")
        maps.append(mapping)
    exact = tuple(sorted(set(maps)))
    if len(exact) != 8:
        _reject("Aut(Z/2 x Z/4) denominator changed")
    return exact


def _quadratic_trace(row, coordinates):
    p0, p1 = row["p_parameters"]
    q01 = row["q01_parameter"]
    return tuple(
        (2 * p0 * x0 * x0 + p1 * x1 * x1 +
         4 * q01 * x0 * x1) % 8
        for x0, x1 in coordinates)


def _orbit_rows():
    stratum = POINTED.Z2_Z4.stratum_document()
    body = stratum["body"]
    coordinates = tuple(
        tuple(row["coordinate"]) for row in body["label_coordinates"])
    coordinate_index = {
        coordinate: index for index, coordinate in enumerate(coordinates)}
    automorphisms = _automorphisms(coordinates)
    signatures = {}
    for point in body["parameter_points"]:
        signature = _quadratic_trace(point, coordinates)
        if signature in signatures:
            _reject("quadratic trace ceased to identify source parameters")
        signatures[signature] = point["parameter_code"]
    if len(signatures) != 64:
        _reject("source parameter denominator changed")
    points_by_code = {
        point["parameter_code"]: point for point in body["parameter_points"]}

    orbits = set()
    for signature in signatures:
        orbit = tuple(sorted({
            signatures[tuple(
                signature[coordinate_index[image]] for image in mapping)]
            for mapping in automorphisms
        }))
        orbits.add(orbit)
    ordered = sorted(orbits, key=lambda orbit: orbit[0])
    histogram = {
        str(size): sum(len(orbit) == size for orbit in ordered)
        for size in (1, 2, 4)}
    if len(ordered) != 30 or histogram != {"1": 8, "2": 16, "4": 6}:
        _reject("automorphism-orbit denominator changed")
    code_to_signature = {
        code: signature for signature, code in signatures.items()}
    rows = tuple({
        "representative_code": orbit[0],
        "representative_p_parameters": list(
            points_by_code[orbit[0]]["p_parameters"]),
        "representative_q01_parameter":
            points_by_code[orbit[0]]["q01_parameter"],
        "member_codes": list(orbit),
        "orbit_size": len(orbit),
        "representative_quadratic_trace_zeta8_exponents": list(
            code_to_signature[orbit[0]]),
    } for orbit in ordered)
    return automorphisms, rows


def _circular_trace_distance(left, right):
    return sum(
        min((a - b) % 8, (b - a) % 8)
        for a, b in zip(left, right, strict=True))


def _deterministic_codes(eligible_rows):
    by_code = {
        row["representative_code"]:
            tuple(row["representative_quadratic_trace_zeta8_exponents"])
        for row in eligible_rows}
    remaining = sorted(by_code)
    selected = [remaining.pop(0)]
    while len(selected) < PROPOSAL_SLOTS_PER_ARM:
        scores = {
            code: min(_circular_trace_distance(
                by_code[code], by_code[chosen]) for chosen in selected)
            for code in remaining}
        best = max(scores.values())
        chosen = min(code for code, score in scores.items() if score == best)
        selected.append(chosen)
        remaining.remove(chosen)
    return selected


def _plan_body():
    automorphisms, orbit_rows = _orbit_rows()
    control = [
        row for row in orbit_rows
        if _CONTROL_PARAMETER_CODE in row["member_codes"]]
    if len(control) != 1 or control[0]["member_codes"] != [
            "p11-q1", "p17-q0", "p31-q0", "p37-q1"]:
        _reject("previously observed control orbit changed")
    eligible = [
        row for row in orbit_rows
        if row["representative_code"] != control[0]["representative_code"]]
    eligible_members = sum(row["orbit_size"] for row in eligible)
    if len(eligible) != 29 or eligible_members != 60:
        _reject("held-out S2 denominator changed")
    stratum = POINTED.Z2_Z4.stratum_document()
    ruleset = POINTED.Z2_Z4.ruleset_document()
    deterministic_codes = _deterministic_codes(eligible)
    if deterministic_codes != [
            "p00-q0", "p24-q1", "p01-q1", "p15-q0"]:
        _reject("deterministic source-blind baseline changed")
    return {
        "authority": (
            "frozen_held_out_symmetry_search_plan_no_category_or_novelty_"
            "verdict"),
        "activation": "source-blind-s2-plan-frozen-not-yet-executed",
        "experiment_key": EXPERIMENT_KEY,
        "mathematical_task": {
            "coordinate_lane": "symmetry_coordinate",
            "family": POINTED.Z2_Z4.FAMILY,
            "parameter_schema": POINTED.Z2_Z4.PARAMETER_SCHEMA,
            "constructor_route": POINTED.Z2_Z4.CONSTRUCTOR_ROUTE,
            "constructor_output": "complete-exact-nfr-presentation@v1",
            "source_stratum": _reference(
                stratum, "stratum_id", POINTED.Z2_Z4.STRATUM_SCHEMA),
            "constructor_ruleset": _reference(
                ruleset, "ruleset_id", POINTED.Z2_Z4.RULESET_SCHEMA),
        },
        "finite_denominator": {
            "source_parameter_count": 64,
            "automorphism_count": len(automorphisms),
            "automorphism_orbit_count": len(orbit_rows),
            "parameter_orbit_cover_exactly_computed": True,
            "orbit_representative_rule": "lexicographically-minimum-code@v1",
            "orbit_size_histogram": {"1": 8, "2": 16, "4": 6},
            "reserved_observed_control_orbit": control[0],
            "reserved_orbit_reason": (
                "two members were executed before S2 target freeze"),
            "eligible_source_parameter_count": eligible_members,
            "eligible_orbit_count": len(eligible),
            "eligible_orbits": eligible,
        },
        "proposal_budget": {
            "proposal_slots_per_arm": PROPOSAL_SLOTS_PER_ARM,
            "total_proposal_slots": 2 * PROPOSAL_SLOTS_PER_ARM,
            "feedback_round_count": 0,
            "repeated_slots_retained_in_denominator": True,
            "deterministic_floor_slots": PROPOSAL_SLOTS_PER_ARM,
            "permanent_method_share_selected": False,
        },
        "proposal_methods": {
            "deterministic_control": {
                "ruleset": DETERMINISTIC_RULESET,
                "selection": (
                    "greedy maximin circular-L1 distance on exact quadratic "
                    "trace; lexicographic start and tie break"),
                "parameter_codes": deterministic_codes,
            },
            "llm_guided": {
                "ruleset": LLM_RULESET,
                "transport": "development-local-codex-zero-tool",
                "allowed_parameter_codes": [
                    row["representative_code"] for row in eligible],
                "available_features": [
                    "parameter_code", "p_parameters", "q01_parameter",
                    "orbit_size", "quadratic_trace_zeta8_exponents"],
            },
        },
        "source_firewall": {
            "external_database_rows_available_to_proposer": False,
            "prior_product_catalogue_available_to_proposer": False,
            "known_control_orbit_available_to_proposer": False,
            "unfrozen_sp2_identity_results_available_to_proposer": False,
            "post_freeze_comparison_answers_available_to_proposer": False,
            "tools_available_to_proposer": False,
        },
        "success_contract": {
            "complete_exact_nfr_required": True,
            "ordinary_exact_verifier_outcome_required": "PROVED",
            "second_exact_logical_replay_required": True,
            "complete_scalar_sp2_identity_required": True,
            "atomic_retention_and_public_reopen_required": True,
            "all_eight_slots_accounted_before_comparison": True,
            "external_novelty_computed_after_terminal_retention_only": True,
        },
        "execution_state": {
            "source_blind_generation_opened": False,
            "terminal_results_observed": 0,
            "scientific_verdict": "NONE",
        },
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def build_plan():
    """Return the exact pre-execution S2 plan."""
    body = _plan_body()
    return {
        "schema": SCHEMA,
        "plan_id": _content_id(body),
        "body": body,
    }


def validate_plan(document):
    """Reject any drift from the frozen finite denominator and method plan."""
    exact = _copy_exact(document)
    expected = build_plan()
    if (
            type(exact) is not dict or set(exact) != {
                "schema", "plan_id", "body"} or
            exact != expected or
            exact["plan_id"] != _content_id(exact["body"])):
        _reject("pointed Z2 x Z4 S2 plan changed")
    return exact


def plan_reference():
    plan = validate_plan(build_plan())
    return _reference(plan, "plan_id", SCHEMA)


@functools.lru_cache(maxsize=1)
def _response_schema_validator():
    try:
        schema = CI.loads_exact_json(
            _RESPONSE_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise PointedQuadraticS2Rejected(
            "S2 response schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def validate_response(document):
    """Validate four untrusted slots without constructing category data."""
    exact = _copy_exact(document)
    try:
        _response_schema_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise PointedQuadraticS2Rejected(
            "S2 response fails its strict schema") from exc
    plan = validate_plan(build_plan())
    allowed = plan["body"]["proposal_methods"]["llm_guided"][
        "allowed_parameter_codes"]
    if (
            exact["schema"] != RESPONSE_SCHEMA or
            exact["authority"] != RESPONSE_AUTHORITY or
            exact["experiment_key"] != EXPERIMENT_KEY or
            exact["plan_id"] != plan["plan_id"] or
            exact["arm"] != "llm_guided" or
            exact["producer_ruleset"] != LLM_RULESET or
            exact["proposal_count"] != PROPOSAL_SLOTS_PER_ARM or
            len(exact["parameter_codes"]) != PROPOSAL_SLOTS_PER_ARM or
            any(code not in allowed for code in exact["parameter_codes"]) or
            exact["authority_boundaries"] != dict(_FALSE_AUTHORITIES)):
        _reject("S2 response crossed its frozen plan")
    return exact


def build_response(parameter_codes):
    """Build a test/operator response; repeated slots remain measurable."""
    if not isinstance(parameter_codes, (list, tuple)):
        _reject("S2 response parameter codes are absent")
    return validate_response({
        "schema": RESPONSE_SCHEMA,
        "authority": RESPONSE_AUTHORITY,
        "experiment_key": EXPERIMENT_KEY,
        "plan_id": build_plan()["plan_id"],
        "arm": "llm_guided",
        "producer_ruleset": LLM_RULESET,
        "proposal_count": len(parameter_codes),
        "parameter_codes": list(parameter_codes),
        "authority_boundaries": dict(_FALSE_AUTHORITIES),
    })


def _proposal_rows(plan):
    return [{
        "parameter_code": row["representative_code"],
        "p_parameters": row["representative_p_parameters"],
        "q01_parameter": row["representative_q01_parameter"],
        "orbit_size": row["orbit_size"],
        "quadratic_trace_zeta8_exponents":
            row["representative_quadratic_trace_zeta8_exponents"],
    } for row in plan["body"]["finite_denominator"]["eligible_orbits"]]


def proposal_prompt():
    """Return the complete eligible-only, source-blind S2 prompt."""
    plan = validate_plan(build_plan())
    eligible = _proposal_rows(plan)
    response_schema = _RESPONSE_SCHEMA_PATH.read_text(encoding="utf-8")
    return "\n".join([
        "LOCAL DEVELOPMENT S2 SYSTEM INSTRUCTIONS",
        "You are an untrusted finite-symmetry parameter proposer. Use no",
        "tools and emit exactly the requested JSON document. You do not",
        "decide category validity, identity, equivalence, novelty, admission,",
        "release, or any permanent proposal-method allocation.",
        "",
        "TASK %s: held-out pointed Z/2 x Z/4 S2 proposal" % TASK_ID,
        "Plan ID: " + plan["plan_id"],
        "Select exactly four proposal slots from the eligible orbit",
        "representatives below. Repetitions are allowed but remain duplicate",
        "slots in the denominator. Prefer parameters you hypothesize will",
        "produce distinct complete braided-category identities.",
        "",
        "The table contains only constructor-input information: compact",
        "parameters, exact automorphism-orbit size, and quadratic-trace",
        "exponents modulo 8. It contains no verifier, SP2, external-database,",
        "prior-product, or post-freeze comparison result. Do not emit N, F,",
        "or R coordinates. There is no feedback round.",
        "",
        "Eligible representative table:",
        json.dumps(eligible, indent=1, sort_keys=True),
        "",
        "Response schema:",
        response_schema,
        "",
        "Output exactly one JSON document and no surrounding prose.",
    ])


def run_local_codex(
        output_directory, *, model, codex_commands=None, environment=None,
        _runner=None, _clock=None):
    """Generate and retain one zero-tool S2 response and run manifest."""
    options = {}
    if _runner is not None:
        options["_runner"] = _runner
    if _clock is not None:
        options["_clock"] = _clock
    return LOCAL_PROPOSER.run_local_contract(
        output_directory, model=model, prompt=proposal_prompt(),
        response_schema_path=_RESPONSE_SCHEMA_PATH,
        response_validator=validate_response, task_id=TASK_ID,
        profile=PROFILE, adjudicator=ADJUDICATOR,
        artifact_path=ARTIFACT_PATH, codex_commands=codex_commands,
        environment=environment, **options)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="inspect or run the frozen pointed Z2 x Z4 S2 proposal")
    parser.add_argument("--run-local-codex", action="store_true")
    parser.add_argument("--model")
    parser.add_argument("--output")
    arguments = parser.parse_args(argv)
    if arguments.run_local_codex:
        if not arguments.model or not arguments.output:
            parser.error("--run-local-codex requires --model and --output")
        result = run_local_codex(arguments.output, model=arguments.model)
        print(
            "pointed_quadratic_s2: ACCEPTED response_sha256=%s manifest=%s" % (
                result["manifest"]["artifact_sha256"],
                result["manifest"]["run"]),
            flush=True)
    else:
        if arguments.model or arguments.output:
            parser.error("--model/--output require --run-local-codex")
        print(CI.canonical_json(build_plan()))


if __name__ == "__main__":
    main()
