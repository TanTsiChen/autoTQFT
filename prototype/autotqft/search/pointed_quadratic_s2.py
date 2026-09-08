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
import os
from pathlib import Path
import sys
import tempfile
import time
from types import MappingProxyType

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.evidence import files as EVIDENCE_FILES
from autotqft.evidence import finite_symmetry as BRIDGE
from autotqft.evidence import reference as REFERENCE
from . import candidate as CANDIDATE
from . import pointed_bicharacter_proposer as LOCAL_PROPOSER
from . import pointed_quadratic as POINTED
import theory_agent_run_manifest as AGENT_RUN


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
TRIAL_SCHEMA = "symmetry-pointed-quadratic-z2-z4-s2-trial@v1-candidate"
TRIAL_PREFIX = "symmetry-pointed-quadratic-z2-z4-s2-trial-sha256-"
TRIAL_FILE = "TRIAL.json"
_PENDING_TRIAL_FILE = ".TRIAL.pending.json"
_TRIAL_DOMAIN = b"autoTQFT\0pointed-z2-z4-held-out-s2-trial@v1\0"
_TRIAL_AUTHORITY = "terminal_s2_method_observation_no_novelty_or_lifecycle_authority"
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


def _source_bytes(root, name, label):
    selected = Path(root).absolute()
    if selected.is_symlink() or not selected.is_dir():
        _reject(label + " root is unavailable")
    try:
        return Path(CANDIDATE.resolve_file(
            os.fspath(selected), name)).read_bytes()
    except (OSError, TypeError, ValueError) as exc:
        raise PointedQuadraticS2Rejected(label + " is unavailable") from exc


def _proposal_artifacts(proposal_directory):
    response_raw = _source_bytes(
        proposal_directory, LOCAL_PROPOSER.RESPONSE_FILE, "S2 response")
    manifest_raw = _source_bytes(
        proposal_directory, LOCAL_PROPOSER.MANIFEST_FILE, "S2 run manifest")
    try:
        response = validate_response(json.loads(response_raw.decode("utf-8")))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise PointedQuadraticS2Rejected("S2 response is invalid") from exc
    if AGENT_RUN.artifact_bytes(response) != response_raw:
        _reject("S2 response bytes are not canonical")
    try:
        LOCAL_PROPOSER.validate_local_run_manifest(
            manifest_raw, response_raw, task_id=TASK_ID, profile=PROFILE,
            adjudicator=ADJUDICATOR, artifact_path=ARTIFACT_PATH)
    except LOCAL_PROPOSER.PointedBicharacterProposerRejected as exc:
        raise PointedQuadraticS2Rejected("S2 run manifest is invalid") from exc
    return response, response_raw, manifest_raw


def _slots(response):
    methods = validate_plan(build_plan())["body"]["proposal_methods"]
    arms = (
        ("deterministic_control", "deterministic",
         "deterministic_enumerator", DETERMINISTIC_RULESET,
         methods["deterministic_control"]["parameter_codes"]),
        ("llm_guided", "llm-guided", "untrusted_worker", LLM_RULESET,
         response["parameter_codes"]),
    )
    rows = []
    for arm, prefix, producer, ruleset, codes in arms:
        for arm_ordinal, code in enumerate(codes, 1):
            rows.append({
                "ordinal": len(rows) + 1,
                "arm": arm,
                "arm_ordinal": arm_ordinal,
                "stem": "%s-%02d" % (prefix, arm_ordinal),
                "parameter_code": code,
                "producer_kind": producer,
                "producer_ruleset": ruleset,
            })
    if len(rows) != 2 * PROPOSAL_SLOTS_PER_ARM:
        _reject("S2 trial slot denominator changed")
    return rows


def _comparison(rows):
    grouped = {
        arm: [row for row in rows if row["arm"] == arm]
        for arm in ("deterministic_control", "llm_guided")}
    identities = {
        arm: {row["braided_category_identity_id"] for row in arm_rows}
        for arm, arm_rows in grouped.items()}
    left = identities["deterministic_control"]
    right = identities["llm_guided"]
    return {
        "terminal_slots_per_arm": {
            arm: len(arm_rows) for arm, arm_rows in grouped.items()},
        "repeated_parameter_slots_per_arm": {
            arm: len(arm_rows) - len({row["parameter_code"] for row in arm_rows})
            for arm, arm_rows in grouped.items()},
        "distinct_identity_count_per_arm": {
            arm: len(values) for arm, values in identities.items()},
        "shared_identity_count": len(left & right),
        "deterministic_only_identity_count": len(left - right),
        "llm_only_identity_count": len(right - left),
        "method_advantage_claimed": False,
        "external_novelty_computed": False,
        "permanent_method_share_selected": False,
    }


def _trial_body(response, manifest_raw, rows):
    return {
        "authority": _TRIAL_AUTHORITY,
        "plan": plan_reference(),
        "response": _copy_exact(response),
        "agent_run_manifest_raw_json": manifest_raw.decode("utf-8"),
        "slots": _copy_exact(rows),
        "comparison": _comparison(rows),
        "chain": {
            "all_eight_slots_terminal": True,
            "complete_exact_nfr_materialized_for_every_slot": True,
            "ordinary_exact_verifier_proved_every_slot": True,
            "second_exact_logical_replay_used_for_every_slot": True,
            "sp2_identity_computed_for_every_slot": True,
            "every_complete_category_retained_and_publicly_reopened": True,
            "partial_trial_reusable": False,
        },
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def validate_trial(document):
    """Validate closed S2 accounting; retained members are reopened separately."""
    exact = _copy_exact(document)
    body = exact.get("body") if type(exact) is dict else None
    if (
            type(exact) is not dict or
            set(exact) != {"schema", "trial_id", "body"} or
            exact.get("schema") != TRIAL_SCHEMA or type(body) is not dict or
            set(body) != {
                "authority", "plan", "response",
                "agent_run_manifest_raw_json", "slots", "comparison",
                "chain", "scientific_verdict", "authorities"} or
            exact["trial_id"] != TRIAL_PREFIX + _sha256(
                _TRIAL_DOMAIN + b"TRIAL\0" + CI.canonical_bytes(body)) or
            body["authority"] != _TRIAL_AUTHORITY or
            body["plan"] != plan_reference() or
            body["scientific_verdict"] != "NONE" or
            body["authorities"] != dict(_FALSE_AUTHORITIES)):
        _reject("S2 trial identity or authority changed")
    response = validate_response(body["response"])
    manifest_text = body["agent_run_manifest_raw_json"]
    if type(manifest_text) is not str or not manifest_text:
        _reject("S2 trial manifest bytes are absent")
    try:
        manifest_raw = manifest_text.encode("utf-8")
        LOCAL_PROPOSER.validate_local_run_manifest(
            manifest_raw, AGENT_RUN.artifact_bytes(response), task_id=TASK_ID,
            profile=PROFILE, adjudicator=ADJUDICATOR,
            artifact_path=ARTIFACT_PATH)
    except (UnicodeError,
            LOCAL_PROPOSER.PointedBicharacterProposerRejected) as exc:
        raise PointedQuadraticS2Rejected("S2 trial manifest changed") from exc
    rows = body["slots"]
    planned = _slots(response)
    fields = {
        "ordinal", "arm", "arm_ordinal", "parameter_code", "result",
        "braided_category_identity_id", "elapsed_ns"}
    if type(rows) is not list or len(rows) != len(planned):
        _reject("S2 trial row denominator changed")
    for row, slot in zip(rows, planned, strict=True):
        if (
                type(row) is not dict or set(row) != fields or
                any(row[field] != slot[field] for field in (
                    "ordinal", "arm", "arm_ordinal", "parameter_code")) or
                type(row["braided_category_identity_id"]) is not str or
                not row["braided_category_identity_id"] or
                type(row["elapsed_ns"]) is not int or row["elapsed_ns"] < 0):
            _reject("S2 trial row changed")
        try:
            REFERENCE.validate(row["result"])
        except (KeyError, TypeError, ValueError) as exc:
            raise PointedQuadraticS2Rejected(
                "S2 trial result reference is invalid") from exc
    if body != _trial_body(response, manifest_raw, rows):
        _reject("S2 trial terminal accounting changed")
    return exact


def _trial_document(response, manifest_raw, rows):
    body = _trial_body(response, manifest_raw, rows)
    return validate_trial({
        "schema": TRIAL_SCHEMA,
        "trial_id": TRIAL_PREFIX + _sha256(
            _TRIAL_DOMAIN + b"TRIAL\0" + CI.canonical_bytes(body)),
        "body": body,
    })


def _fresh_trial_root(path, repo):
    output = Path(path).absolute()
    try:
        inside = os.path.commonpath([
            os.path.realpath(repo), os.path.realpath(output),
        ]) == os.path.realpath(repo)
    except (OSError, TypeError, ValueError) as exc:
        raise PointedQuadraticS2Rejected("S2 trial output path is invalid") \
            from exc
    if (
            inside or os.path.lexists(output) or output.parent.is_symlink() or
            not output.parent.is_dir()):
        _reject("S2 trial output must be one fresh path outside the repository")
    try:
        output.mkdir()
        (output / "members").mkdir()
        EVIDENCE_FILES.fsync_directory(output)
        EVIDENCE_FILES.fsync_directory(output.parent)
    except OSError as exc:
        raise PointedQuadraticS2Rejected(
            "S2 trial output could not be initialized") from exc
    return output


def _write_new(path, raw):
    try:
        EVIDENCE_FILES.write_bytes_new(path, raw)
    except (OSError, TypeError) as exc:
        raise PointedQuadraticS2Rejected(
            "S2 trial output could not be written exclusively") from exc


@functools.lru_cache(maxsize=1)
def _parameters_by_code():
    values = {
        row["body"]["parameter_code"]: row
        for row in POINTED.Z2_Z4.all_parameters()}
    if len(values) != 64:
        _reject("S2 constructor parameter denominator changed")
    return values


def _slot_progress(slot, state):
    try:
        sys.stderr.write("AUTOTQFT_PROGRESS " + CI.canonical_json({
            "schema": "scientific-operational-progress-event@v1-candidate",
            "lane": "symmetry_pointed_z2_z4_s2",
            "context": "MATCHED_S2_TRIAL",
            "phase": "RETAINED_COMPLETE_CATEGORY_PROPOSAL_SLOT",
            "unit_kind": "COMPLETE_CATEGORY_PROPOSAL",
            "unit_id": slot["stem"],
            "unit_ordinal": slot["ordinal"],
            "unit_count": 2 * PROPOSAL_SLOTS_PER_ARM,
            "state": state,
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "standalone_authority": False,
        }) + "\n")
        sys.stderr.flush()
    except Exception:
        return


def _run_slot(slot, output, repo, environment):
    parameter = POINTED.Z2_Z4.validate_parameter(
        _parameters_by_code()[slot["parameter_code"]])
    with tempfile.TemporaryDirectory(prefix="autotqft-z2-z4-s2-input-") as root:
        root_path = Path(root)
        _write_new(root_path / "parameter.json", CI.canonical_bytes(parameter))
        candidate = CANDIDATE.build_parameter_candidate(
            root, "parameter.json", POINTED.Z2_Z4.PARAMETER_SCHEMA,
            "symmetry_coordinate", slot["producer_kind"],
            slot["producer_ruleset"])
        _write_new(root_path / "candidate.json", CI.canonical_bytes(candidate))
        member = output / "members" / slot["stem"]
        _slot_progress(slot, "STARTED")
        started = time.monotonic_ns()
        try:
            summary = BRIDGE.run_real(
                "candidate.json", source_root=root,
                output_directory=os.fspath(member), repo=repo,
                environment=environment)
            retained = BRIDGE.inspect_retained_result(member, summary)
        except Exception:
            _slot_progress(slot, "FAILED")
            raise
    if (
            summary.get("source_candidate_record_id") !=
                candidate["candidate_record_id"] or
            summary.get("proposal_method_origin") != candidate["body"]["origin"] or
            summary.get("disposition") !=
                "TERMINAL_COMPLETE_VERIFIED_IDENTITY" or
            summary.get("complete_exact_nfr_materialized") is not True or
            summary.get("public_durable_reopen_passed") is not True):
        _reject("S2 retained category crossed its slot")
    _slot_progress(slot, "RETURNED")
    return {
        "ordinal": slot["ordinal"],
        "arm": slot["arm"],
        "arm_ordinal": slot["arm_ordinal"],
        "parameter_code": slot["parameter_code"],
        "result": _copy_exact(retained["result_reference"]),
        "braided_category_identity_id": summary[
            "braided_category_identity_id"],
        "elapsed_ns": time.monotonic_ns() - started,
    }


def _reopen_trial(output, terminal_file, repo, *, inspect_members=False):
    trial_raw = _source_bytes(output, terminal_file, "S2 terminal trial")
    try:
        trial = validate_trial(CI.loads_exact_json(trial_raw.decode("utf-8")))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise PointedQuadraticS2Rejected("S2 terminal trial is invalid") from exc
    if CI.canonical_bytes(trial) != trial_raw:
        _reject("S2 terminal trial bytes are not canonical")
    response = trial["body"]["response"]
    response_raw = _source_bytes(
        output, LOCAL_PROPOSER.RESPONSE_FILE, "stored S2 response")
    manifest_raw = _source_bytes(
        output, LOCAL_PROPOSER.MANIFEST_FILE, "stored S2 run manifest")
    if (
            response_raw != AGENT_RUN.artifact_bytes(response) or
            manifest_raw.decode("utf-8") !=
                trial["body"]["agent_run_manifest_raw_json"]):
        _reject("stored S2 proposal provenance changed")
    slots = _slots(response)
    root_entries = {path.name for path in Path(output).iterdir()}
    members = Path(output) / "members"
    if (
            root_entries != {
                LOCAL_PROPOSER.RESPONSE_FILE, LOCAL_PROPOSER.MANIFEST_FILE,
                "members", terminal_file} or
            members.is_symlink() or not members.is_dir() or
            {path.name for path in members.iterdir()} != {
                slot["stem"] for slot in slots}):
        _reject("S2 terminal trial topology changed")
    inspected = []
    for row, slot in zip(trial["body"]["slots"], slots, strict=True):
        member = members / slot["stem"]
        summary = BRIDGE.reopen(member, repo=repo)
        retained = BRIDGE.inspect_retained_result(member, summary)
        parameter = POINTED.Z2_Z4.validate_parameter(CI.loads_exact_json(
            retained["source_parameter_raw"].decode("utf-8")))
        candidate = CI.loads_exact_json(
            retained["source_candidate_raw"].decode("utf-8"))
        if (
                parameter["body"]["parameter_code"] !=
                    slot["parameter_code"] or
                candidate["body"]["origin"] != {
                    "coordinate_lane": "symmetry_coordinate",
                    "producer_kind": slot["producer_kind"],
                    "producer_ruleset": slot["producer_ruleset"],
                } or
                retained["result_reference"] != row["result"] or
                summary["braided_category_identity_id"] !=
                    row["braided_category_identity_id"] or
                summary["public_durable_reopen_passed"] is not True):
            _reject("stored S2 retained category changed")
        inspected.append({
            "ordinal": slot["ordinal"],
            "arm": slot["arm"],
            "arm_ordinal": slot["arm_ordinal"],
            "parameter_code": slot["parameter_code"],
            "braided_category_identity_id": summary[
                "braided_category_identity_id"],
            "retained": retained,
        })
    if inspect_members:
        return {
            "trial": trial,
            "trial_raw": trial_raw,
            "members": inspected,
        }
    return trial


def reopen_trial(output_directory, *, repo=BRIDGE.DEFAULT_REPO):
    """Reopen every retained category before returning the S2 observation."""
    return _reopen_trial(Path(output_directory).absolute(), TRIAL_FILE, repo)


def inspect_retained_members(output_directory, *, repo=BRIDGE.DEFAULT_REPO):
    """Deeply reopen S2 and return its already-validated member bytes."""
    return _reopen_trial(
        Path(output_directory).absolute(), TRIAL_FILE, repo,
        inspect_members=True)


def run_trial(
        proposal_directory, *, output_directory, repo=BRIDGE.DEFAULT_REPO,
        environment=None):
    """Run the frozen 4+4 S2 denominator through the common category bridge."""
    runtime = dict(os.environ if environment is None else environment)
    if runtime != dict(os.environ):
        _reject("S2 trial requires the current environment")
    response, response_raw, manifest_raw = _proposal_artifacts(
        proposal_directory)
    output = _fresh_trial_root(output_directory, repo)
    _write_new(output / LOCAL_PROPOSER.RESPONSE_FILE, response_raw)
    _write_new(output / LOCAL_PROPOSER.MANIFEST_FILE, manifest_raw)
    rows = [
        _run_slot(slot, output, repo, runtime) for slot in _slots(response)]
    trial = _trial_document(response, manifest_raw, rows)
    pending = output / _PENDING_TRIAL_FILE
    _write_new(pending, CI.canonical_bytes(trial))
    EVIDENCE_FILES.fsync_directory(output)
    if _reopen_trial(output, _PENDING_TRIAL_FILE, repo) != trial:
        _reject("pending S2 terminal trial changed on reopen")
    try:
        os.replace(pending, output / TRIAL_FILE)
        EVIDENCE_FILES.fsync_directory(output)
    except OSError as exc:
        raise PointedQuadraticS2Rejected(
            "S2 terminal trial could not be published") from exc
    return trial


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="inspect or run the frozen pointed Z2 x Z4 S2 proposal")
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--run-local-codex", action="store_true")
    actions.add_argument("--run-trial", action="store_true")
    actions.add_argument("--reopen-trial", action="store_true")
    parser.add_argument("--model")
    parser.add_argument("--output")
    parser.add_argument("--proposal")
    parser.add_argument("--repo", default=BRIDGE.DEFAULT_REPO)
    arguments = parser.parse_args(argv)
    if arguments.run_local_codex:
        if not arguments.model or not arguments.output or arguments.proposal:
            parser.error("--run-local-codex requires --model and --output")
        result = run_local_codex(arguments.output, model=arguments.model)
        print(
            "pointed_quadratic_s2: ACCEPTED response_sha256=%s manifest=%s" % (
                result["manifest"]["artifact_sha256"],
                result["manifest"]["run"]),
            flush=True)
    elif arguments.run_trial:
        if not arguments.proposal or not arguments.output or arguments.model:
            parser.error("--run-trial requires --proposal and --output")
        print(CI.canonical_json(run_trial(
            arguments.proposal, output_directory=arguments.output,
            repo=arguments.repo, environment=dict(os.environ))))
    elif arguments.reopen_trial:
        if not arguments.output or arguments.model or arguments.proposal:
            parser.error("--reopen-trial requires only --output")
        print(CI.canonical_json(reopen_trial(
            arguments.output, repo=arguments.repo)))
    else:
        if arguments.model or arguments.output or arguments.proposal:
            parser.error("run arguments require one explicit action")
        print(CI.canonical_json(build_plan()))


if __name__ == "__main__":
    main()
