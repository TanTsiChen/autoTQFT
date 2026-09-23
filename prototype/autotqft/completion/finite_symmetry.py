"""Deterministically complete structured parameters to exact N/F or N/F/R.

Inputs remain untrusted, method-labelled theory-candidate envelopes.  This
module materializes complete exact presentations and content-bound proposal
artifacts but grants no verifier, identity, coverage, admission, or writer
authority.
"""

from __future__ import annotations

from types import MappingProxyType

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.completion import contract as CONTRACT
from autotqft.evidence import reference as REFERENCE, category_contract as SPEC_CONTRACT
from autotqft.search import braided_ty as BRAIDED_TY
from autotqft.search import candidate as CANDIDATE
from autotqft.search import quantum_group as QUANTUM_GROUP
from autotqft.search.pointed_quadratic import BICHARACTER as POINTED_BICHARACTER
from autotqft.search import pointed_quadratic as POINTED_QUADRATIC
from autotqft.search.presented import SCALAR as PRESENTED_SCALAR, FUSION as PRESENTED_FUSION, BRAIDED as PRESENTED_BRAIDED
from autotqft.search import deligne as STACKED_SCALAR
from autotqft.search import subcategory as SUBCATEGORY
from autotqft.search.representation import DIHEDRAL, S3_DOUBLE, A4_DOUBLE, S3_TWISTED_DOUBLE, A4_TWISTED_DOUBLE, S4
from autotqft.verification import scalar_spec as SPEC


BRAIDED_PRESENTATION_PROFILE = "complete-exact-nfr-presentation@v1"


class FiniteSymmetryCompletionRejected(ValueError):
    """The proposal input, output, or exact origin accounting is invalid."""


class FiniteSymmetryCompletionUnavailable(RuntimeError):
    """The configured exact constructor/solver runtime is unavailable."""



# The structured completion capability has one source of route/constructor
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
        (BRAIDED_TY.V4, "braided TY V4",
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
         "one frozen pair of retained scalar presentations materialized complete unverified exact N/F/R for their Deligne product or explicitly selected full tensor subcategory"),
        (SUBCATEGORY.SCALAR, "full scalar fusion subcategory",
         lambda _p: "full-subcategory",
         "one closed simple-object set in a complete scalar parent materialized the child's complete unverified exact N/F/R, not ambient coverage"),
        (SUBCATEGORY.FUSION, "full fusion subcategory",
         lambda _p: "full-subcategory",
         "one closed simple-object set in a complete scalar or matrix parent materialized every child N/F coordinate, without braiding or ambient coverage"),
        (SUBCATEGORY.BRAIDED, "full braided fusion subcategory",
         lambda _p: "full-subcategory",
         "one closed simple-object set in a complete scalar or matrix parent materialized every child N/F/R coordinate, without ambient coverage"),
        (DIHEDRAL, "dihedral representation",
         lambda p: "rotation-" + str(p["body"]["rotation_order"]),
         "one selected rotation order materialized complete unverified symmetric Rep(D_n) N/F/R, not a modular or physical TQFT"),
        (S3_DOUBLE, "untwisted S3 Drinfeld double",
         lambda _p: "S3-untwisted",
         "one fixed graded S3-module construction materialized complete unverified N/F/R, not all doubles or a physical TQFT"),
        (A4_DOUBLE, "untwisted A4 Drinfeld double",
         lambda _p: "A4-untwisted",
         "one selected graded A4-module construction materialized complete unverified multiplicity-bearing N/F/R, not all doubles or a physical TQFT"),
        (S3_TWISTED_DOUBLE, "cyclic-inflation twisted S3 double",
         lambda p: "S3-cyclic-" + str(p["body"]["cyclic_cocycle"]),
         "one selected cyclic-inflation cocycle materialized complete unverified N/F/R; no general gauging, identity or physical claim"),
        (A4_TWISTED_DOUBLE, "cyclic-inflation twisted A4 double",
         lambda p: "A4-cyclic-" + str(p["body"]["cyclic_cocycle"]),
         "one selected cyclic-inflation cocycle materialized complete unverified multiplicity-bearing N/F/R; no general gauging, identity or physical claim"),
        (S4, "S4-ring tensor construction",
         lambda p: p["body"]["construction"],
         "one selected ordinary representation or coherent three-fermion equivariantization materialized complete unverified N/F/R, not a braiding change on fixed F or a census"),
        (POINTED_QUADRATIC.Z3_Z3, "pointed quadratic-form Z3 x Z3",
         lambda p: p["body"]["parameter_code"],
         "one frozen Z3 x Z3 quadratic-form parameter materialized one complete unverified exact N/F/R presentation"),
        (QUANTUM_GROUP.A1, "A1/WZW",
         lambda p: "level-" + str(p["body"]["level"]),
         "one selected positive A1 level materialized complete unverified exact N/F/R; the public four-level window is not a capability limit"),
        (QUANTUM_GROUP.SO5, "odd metaplectic SO(5)",
         lambda _p: "p2-r1-kappa1-lambda1",
         "one fixed odd-metaplectic SO(5) formula parameter materialized one complete unverified exact N/F/R presentation"),
        (PRESENTED_SCALAR, "presented scalar",
         lambda p: "method-" + p["body"]["method"]["version_id"][:16],
         "one complete scalar presentation emitted by an untrusted generated method was bound verbatim as one complete unverified exact N/F/R presentation; the passthrough constructor proves nothing"),
        (PRESENTED_FUSION, "presented fusion",
         lambda p: "method-" + p["body"]["method"]["version_id"][:16],
         "one untrusted complete scalar or matrix N/F presentation was bound unchanged; no braiding, category validity or identity claim"),
        (PRESENTED_BRAIDED, "presented braided",
         lambda p: "method-" + p["body"]["method"]["version_id"][:16],
         "one untrusted complete scalar or matrix N/F/R presentation was bound unchanged; no category validity or identity claim"),
    )
})

def complete_candidate(
        candidate_raw, *, root=None, parameter_raw=None,
        source_mode="source_blind_discovery"):
    """Complete one frozen method-labelled candidate without granting validity.

    Supply a source root OR frozen parameter bytes. The shared boundary fully
    validates either input and loads its exact bytes once. Unsupported
    families are refused before construction; no arbitrary constructor callback
    crosses this boundary. All methods preserve their declared complete profile.
    """
    if not isinstance(candidate_raw, bytes):
        raise FiniteSymmetryCompletionRejected(
            "finite-symmetry proposal envelope bytes are not frozen")
    try:
        candidate = CI.loads_exact_json(candidate_raw.decode("utf-8"))
        family = FAMILIES[candidate["body"]["payload"]["payload_schema"]]
    except (KeyError, UnicodeDecodeError, TypeError, ValueError) as exc:
        raise FiniteSymmetryCompletionRejected(
            "candidate has no supported finite-symmetry parameter schema") from exc
    constructor, label = family["constructor"], family["label"]
    presentation_profile = getattr(constructor, "PRESENTATION_PROFILE", BRAIDED_PRESENTATION_PROFILE)
    braided = presentation_profile == BRAIDED_PRESENTATION_PROFILE
    if CI.canonical_bytes(candidate) != candidate_raw:
        raise FiniteSymmetryCompletionRejected(
            label + " proposal envelope is not canonical")
    try:
        candidate, parameter, parameter_raw = CANDIDATE.load_parameter_candidate(
            candidate, root=root, parameter_raw=parameter_raw)
    except (OSError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise FiniteSymmetryCompletionRejected(
            label + " proposal envelope is invalid") from exc
    body = candidate["body"]
    if (
            body["origin"]["coordinate_lane"] != "symmetry_coordinate" or
            parameter["schema"] != constructor.PARAMETER_SCHEMA):
        raise FiniteSymmetryCompletionRejected(
            label + " proposal changed its symmetry task")
    try:
        parameter_reference, expected_parameter_raw = constructor.parameter_reference(parameter)
    except (
            OSError, TypeError, UnicodeDecodeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise FiniteSymmetryCompletionRejected(
            label + " parameter is invalid") from exc
    candidate_reference = REFERENCE.build(
        candidate["candidate_record_id"], CANDIDATE.SCHEMA, candidate_raw)
    if expected_parameter_raw != parameter_raw:
        raise FiniteSymmetryCompletionRejected(
            label + " parameter bytes changed during validation")
    stratum_reference, stratum_raw = (
        constructor.stratum_reference(tensor_closed=True)
        if constructor is STACKED_SCALAR and "simple_pairs" in parameter["body"]
        else constructor.stratum_reference())
    ruleset_reference, ruleset_raw = constructor.ruleset_reference()
    request = CONTRACT.build_request(
        target_profile="braided-fusion-category-validity@v1" if braided else "fusion-category-validity@v1",
        presentation_profile=presentation_profile,
        input_artifacts=[
            candidate_reference, parameter_reference,
            stratum_reference, ruleset_reference,
        ],
        exact_coordinate_domain=parameter_reference,
        solver_route_profile=constructor.CONSTRUCTOR_ROUTE,
        equivalence_profile="no-equivalence-claim@v1",
        source_mode=source_mode)
    try:
        construction = constructor.construct(parameter)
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
        if spec.get("indexing") == "multiplicity@v2" or not braided:
            SPEC_CONTRACT.validate_complete_spec_v3(spec, braided=braided)
        else:
            SPEC.validate_complete(spec)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise FiniteSymmetryCompletionRejected(
            label + " constructor emitted invalid complete exact presentation") from exc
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
            presentation_profile=presentation_profile,
            input_artifacts=[
                candidate_reference, parameter_reference,
                stratum_reference, ruleset_reference,
            ],
            retained_input_bytes=[
                (candidate_reference, candidate_raw),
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
