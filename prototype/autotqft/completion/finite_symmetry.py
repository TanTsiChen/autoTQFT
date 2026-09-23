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
        "label": label,
    })
    for constructor, label in (
        (POINTED_BICHARACTER, "pointed bicharacter"),
        (BRAIDED_TY.V4, "braided TY V4"), (BRAIDED_TY.E3, "braided TY E3"),
        (POINTED_QUADRATIC.V4, "pointed quadratic-form V4"),
        (POINTED_QUADRATIC.Z2_Z4, "pointed quadratic-form Z2 x Z4"),
        (STACKED_SCALAR, "stacked scalar"),
        (SUBCATEGORY.SCALAR, "full scalar fusion subcategory"),
        (SUBCATEGORY.FUSION, "full fusion subcategory"),
        (SUBCATEGORY.BRAIDED, "full braided fusion subcategory"),
        (DIHEDRAL, "dihedral representation"),
        (S3_DOUBLE, "untwisted S3 Drinfeld double"),
        (A4_DOUBLE, "untwisted A4 Drinfeld double"),
        (S3_TWISTED_DOUBLE, "cyclic-inflation twisted S3 double"),
        (A4_TWISTED_DOUBLE, "cyclic-inflation twisted A4 double"),
        (S4, "S4-ring tensor construction"),
        (POINTED_QUADRATIC.Z3_Z3, "pointed quadratic-form Z3 x Z3"),
        (QUANTUM_GROUP.A1, "A1/WZW"), (QUANTUM_GROUP.SO5, "odd metaplectic SO(5)"),
        (PRESENTED_SCALAR, "presented scalar"),
        (PRESENTED_FUSION, "presented fusion"), (PRESENTED_BRAIDED, "presented braided"),
    )
})

def complete_candidate(
        candidate_raw, *, root=None, parameter_raw=None):
    """Complete one frozen method-labelled candidate without granting validity.

    Supply a source root OR frozen parameter bytes. The shared boundary fully
    validates either input and loads its exact bytes once. Unsupported
    families are refused before construction; no arbitrary constructor callback
    crosses this boundary. All methods preserve their declared complete profile.
    Return the six original (reference, bytes) members by role. A single
    construction has no generic batch, solver request or materialization origin;
    source mode belongs to the caller's retained result, not the mathematics.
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
    spec_raw = CI.canonical_bytes(spec)
    return {
        "source_candidate": (candidate_reference, candidate_raw),
        "source_parameter": (parameter_reference, parameter_raw),
        "stratum": (stratum_reference, stratum_raw),
        "ruleset": (ruleset_reference, ruleset_raw),
        "construction": (construction_reference, construction_raw),
        "complete_presentation": (CONTRACT.presentation_reference(spec_raw, presentation_profile), spec_raw),
    }
