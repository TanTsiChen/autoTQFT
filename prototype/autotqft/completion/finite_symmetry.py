"""Deterministically complete finite-symmetry parameters to exact N/F/R.

Inputs remain untrusted, method-labelled theory-candidate envelopes.  This
module materializes complete exact presentations and content-bound proposal
artifacts but grants no verifier, identity, coverage, admission, or writer
authority.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
from types import MappingProxyType
import subprocess

import jsonschema

from autotqft.backends import julia_process as JULIA_PROCESS
from autotqft.evidence import exact_json as CI
from autotqft.completion import contract as CONTRACT
from autotqft.evidence import reference as REFERENCE
from autotqft.search import braided_ty as BRAIDED_TY
from autotqft.search import candidate as CANDIDATE
from autotqft.search import metaplectic as METAPLECTIC
from autotqft.search import pointed_bicharacter as POINTED_BICHARACTER
from autotqft.search import pointed_quadratic as POINTED_QUADRATIC
from autotqft.search import stacked_scalar as STACKED_SCALAR
from autotqft.search import scalar_subcategory as SCALAR_SUBCATEGORY
from autotqft.search import dihedral as DIHEDRAL
from autotqft.verification import environment as VERIFY_ENVIRONMENT
from autotqft.verification import scalar_spec as SPEC


BRAIDED_PRESENTATION_PROFILE = "complete-exact-nfr-presentation@v1"
_PROTOTYPE = Path(__file__).resolve().parents[2]
_REPO = _PROTOTYPE.parent
_METAPLECTIC_DRIVER = _PROTOTYPE / "jl" / "odd_metaplectic_so5_generate.jl"


class FiniteSymmetryCompletionRejected(ValueError):
    """The proposal input, output, or exact origin accounting is invalid."""


class FiniteSymmetryCompletionUnavailable(RuntimeError):
    """The configured exact constructor/solver runtime is unavailable."""



# The finite scalar completion capability has one source of route/constructor
# truth. Public program subsets and verifier domains refer to these bindings;
# this table neither loads plugins nor confers any scientific authority.
FAMILIES = MappingProxyType({
    constructor.PARAMETER_SCHEMA: MappingProxyType({
        "constructor": constructor, "route": constructor.CONSTRUCTOR_ROUTE,
        "label": label, "origin_suffix": origin, "completion_detail": detail,
    })
    for constructor, label, origin, detail in (
        (POINTED_BICHARACTER, "pointed bicharacter",
         lambda p: p["body"]["matrix_code"],
         "one frozen V4 symmetry parameter materialized one complete unverified exact N/F/R presentation"),
        (BRAIDED_TY, "braided TY V4",
         lambda p: "point-%04d" % p["body"]["point_ordinal"],
         "one frozen braided TY V4 normal-form parameter materialized one complete unverified exact N/F/R presentation"),
        (BRAIDED_TY.E3, "braided TY E3",
         lambda p: "point-%04d" % p["body"]["point_ordinal"],
         "one frozen braided TY E3 normal-form parameter materialized one complete unverified exact N/F/R presentation"),
        (POINTED_QUADRATIC.V4, "pointed quadratic-form V4",
         lambda p: p["body"]["parameter_code"],
         "one frozen V4 quadratic-form parameter materialized one complete unverified exact N/F/R presentation"),
        (POINTED_QUADRATIC.Z2_Z4, "pointed quadratic-form Z2 x Z4",
         lambda p: p["body"]["parameter_code"],
         "one frozen Z2 x Z4 quadratic-form parameter materialized one complete unverified exact N/F/R presentation"),
        (STACKED_SCALAR, "stacked scalar",
         lambda p: "pair-" + p["body"]["pair_code"][:16],
         "one frozen pair of retained scalar presentations materialized one complete unverified exact Deligne-product N/F/R presentation"),
        (SCALAR_SUBCATEGORY, "full scalar fusion subcategory",
         lambda _p: "full-subcategory",
         "one closed simple-object set in a complete scalar parent materialized the child's complete unverified exact N/F/R, not ambient coverage"),
        (DIHEDRAL, "dihedral representation",
         lambda p: "rotation-" + str(p["body"]["rotation_order"]),
         "one selected rotation order materialized complete unverified symmetric Rep(D_n) N/F/R, not a modular or physical TQFT"),
        (POINTED_QUADRATIC.Z3_Z3, "pointed quadratic-form Z3 x Z3",
         lambda p: p["body"]["parameter_code"],
         "one frozen Z3 x Z3 quadratic-form parameter materialized one complete unverified exact N/F/R presentation"),
        (METAPLECTIC, "odd metaplectic SO(5)",
         lambda _p: "p2-r1-kappa1-lambda1",
         "one fixed odd-metaplectic SO(5) formula parameter materialized one complete unverified exact N/F/R presentation"),
    )
})

def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _symmetry_parameter_candidate(
        candidate_raw, root, *, constructor, label):
    if not isinstance(candidate_raw, bytes):
        raise FiniteSymmetryCompletionRejected(
            label + " proposal envelope bytes are not frozen")
    try:
        candidate = CI.loads_exact_json(candidate_raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise FiniteSymmetryCompletionRejected(
            label + " proposal envelope is not exact JSON") from exc
    if CI.canonical_bytes(candidate) != candidate_raw:
        raise FiniteSymmetryCompletionRejected(
            label + " proposal envelope is not canonical")
    try:
        CANDIDATE.validate_parameter_candidate(candidate, root=root)
    except (OSError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise FiniteSymmetryCompletionRejected(
            label + " proposal envelope is invalid") from exc
    body = candidate["body"]
    payload = body["payload"]
    if (
            body["origin"]["coordinate_lane"] != "symmetry_coordinate" or
            payload["kind"] != "structured_ansatz" or
            payload["media_type"] != "application/json" or
            payload["payload_schema"] != constructor.PARAMETER_SCHEMA or
            body["requested_claim"] != {
                "presentation_profile": "scalar@v1",
                "blocking_profile": "braided_fusion_category",
                "blocking_claims": ["object_existence"],
                "optional_enrichment_profiles": [],
            }):
        raise FiniteSymmetryCompletionRejected(
            label + " proposal changed its symmetry task")
    try:
        payload_path = CANDIDATE.resolve_file(root, payload["file"])
        with open(payload_path, "rb") as handle:
            parameter_raw = handle.read()
        if (
                len(parameter_raw) != payload["byte_length"] or
                _sha256(parameter_raw) != payload["sha256"]):
            raise ValueError("parameter bytes changed after candidate validation")
        parameter = CI.loads_exact_json(parameter_raw.decode("utf-8"))
        if CI.canonical_bytes(parameter) != parameter_raw:
            raise ValueError("parameter bytes are not canonical")
        constructor.validate_parameter(parameter)
    except (
            OSError, TypeError, UnicodeDecodeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise FiniteSymmetryCompletionRejected(
            label + " parameter is invalid") from exc
    candidate_reference = REFERENCE.build(
        candidate["candidate_record_id"], CANDIDATE.SCHEMA, candidate_raw)
    parameter_reference, expected_parameter_raw = (
        constructor.parameter_reference(parameter))
    if expected_parameter_raw != parameter_raw:
        raise FiniteSymmetryCompletionRejected(
            label + " parameter bytes changed during validation")
    return (
        candidate, candidate_reference, candidate_raw,
        parameter, parameter_reference, parameter_raw)


def complete_candidate(
        candidate_raw, *, root, source_mode="source_blind_discovery"):
    """Complete one supported method-labelled candidate without granting validity.

    This is the shared finite-symmetry dispatch. Parameter-identical proposal
    methods retain their different origins but reach the same complete N/F/R.
    Unsupported families are refused before construction; no arbitrary
    constructor callback crosses this public boundary.
    """
    try:
        schema = CI.loads_exact_json(candidate_raw.decode("utf-8"))["body"]["payload"]["payload_schema"]
        family = FAMILIES[schema]
    except (AttributeError, KeyError, TypeError, UnicodeError, ValueError) as exc:
        raise FiniteSymmetryCompletionRejected(
            "candidate has no supported finite-symmetry parameter schema") from exc
    constructor, label = family["constructor"], family["label"]
    (
        candidate, candidate_reference, frozen_candidate_raw,
        parameter, parameter_reference, parameter_raw,
    ) = _symmetry_parameter_candidate(
        candidate_raw, root, constructor=constructor, label=label)
    stratum_reference, stratum_raw = constructor.stratum_reference()
    ruleset_reference, ruleset_raw = constructor.ruleset_reference()
    request = CONTRACT.build_request(
        target_profile="braided-fusion-category-validity@v1",
        presentation_profile=BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=[
            candidate_reference, parameter_reference,
            stratum_reference, ruleset_reference,
        ],
        exact_coordinate_domain=parameter_reference,
        solver_route_profile=constructor.CONSTRUCTOR_ROUTE,
        equivalence_profile="no-equivalence-claim@v1",
        source_mode=source_mode)
    try:
        construction = (
            _materialize_odd_metaplectic_so5(parameter) if constructor is METAPLECTIC else
            constructor.construct(parameter))
    except (OSError, RuntimeError, MemoryError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise FiniteSymmetryCompletionUnavailable(
            label + " constructor did not materialize a proposal") from exc
    # This is the fresh output of the selected constructor, not a supplied
    # construction document. Referencing it must not reconstruct the category.
    # It remains untrusted: full coordinate, origin and exact verifier checks
    # below and at the receiving boundary still apply.
    construction_raw = CI.canonical_bytes(construction)
    construction_reference = REFERENCE.build(
        construction["construction_id"], constructor.CONSTRUCTION_SCHEMA,
        construction_raw)
    spec = construction["body"]["spec"]
    try:
        SPEC.validate_complete(spec)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise FiniteSymmetryCompletionRejected(
            label + " constructor emitted invalid exact N/F/R") from exc
    rows = [{
        "origin_id": (
            candidate["candidate_record_id"] + "/" +
            family["origin_suffix"](parameter)),
        "spec": spec,
    }]
    try:
        return CONTRACT.materialize_batch(
            request, rows, "COMPLETED", 1, family["completion_detail"],
            lane="symmetry_coordinates",
            route=constructor.CONSTRUCTOR_ROUTE,
            source_mode=source_mode,
            presentation_profile=BRAIDED_PRESENTATION_PROFILE,
            input_artifacts=[
                candidate_reference, parameter_reference,
                stratum_reference, ruleset_reference,
            ],
            retained_input_bytes=[
                (candidate_reference, frozen_candidate_raw),
                (parameter_reference, parameter_raw),
                (stratum_reference, stratum_raw),
                (ruleset_reference, ruleset_raw),
            ],
            producer_artifacts=[construction_reference],
            retained_producer_bytes=[
                (construction_reference, construction_raw)])
    except CONTRACT.CompletionContractRejected as exc:
        raise FiniteSymmetryCompletionRejected(
            label + " completion accounting failed") from exc


def _materialize_odd_metaplectic_so5(parameter):
    environment = VERIFY_ENVIRONMENT.scrub_source_blind(os.environ)
    try:
        command = JULIA_PROCESS.configured_julia_command(
            environment, _METAPLECTIC_DRIVER, repo=_REPO)
        completed = subprocess.run(
            command, cwd=_REPO, env=environment, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=None, check=False)
        if completed.returncode != 0:
            raise RuntimeError("formula materializer returned nonzero")
        primary = CI.loads_exact_json(completed.stdout.decode("utf-8"))
        return METAPLECTIC.construct_from_primary(parameter, primary)
    except (OSError, RuntimeError, TypeError, UnicodeError, ValueError) as exc:
        raise FiniteSymmetryCompletionUnavailable(
            "odd metaplectic SO(5) formula materializer is unavailable") \
            from exc
