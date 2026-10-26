"""Complete exact category predicates, independent of proof storage.

Direct verification returns mathematical checks and actual runtime observations.
It never constructs a category record or reads Python source for packaging.
R-on-NF is explicitly conditional; its caller must supply the positive NF proof
when constructing a complete retained product.
"""

from dataclasses import dataclass, field
import os
import platform

import jsonschema

from autotqft.evidence import category_contract as CONTRACT, exact_json as JSON
from autotqft.verification import scalar as SCALAR


class CategoryInputError(ValueError):
    def __init__(self, outcome, detail):
        super().__init__(detail)
        self.outcome = outcome


@dataclass
class CategoryCheck:
    scope: str
    checks: list
    runtime: dict
    native_sources: dict = field(repr=False)

    @property
    def outcome(self):
        return self.checks[-1]["outcome"]


def _stage(name, result):
    if (not isinstance(result, dict) or result.get("outcome") not in {
            "PROVED", "DISPROVED", "INPUT_INVALID", "INPUT_INCOMPLETE",
            "UNSUPPORTED", "UNRESOLVED"} or not isinstance(result.get("detail"), str)):
        raise RuntimeError("exact kernel returned a malformed " + name + " result")
    return dict(stage=name, outcome=result["outcome"], detail=result["detail"])


def _document(raw, *, braided):
    # Only the JSON decoder's ValueError means malformed input. Algebra and
    # runtime failures during subsequent mathematical checks do not.
    try:
        # Preserve supplied strings; category coordinates, not an identity
        # codec's Unicode normalization policy, determine mathematical validity.
        document = JSON.loads_source_json(raw, "category input")
    except (UnicodeError, ValueError) as error:
        raise CategoryInputError("INPUT_INVALID", str(error)) from error
    try:
        CONTRACT.validate_complete_spec_v3(document, braided=braided)
    except CONTRACT.IncompletePresentation as error:
        raise CategoryInputError("INPUT_INCOMPLETE", str(error)) from error
    except jsonschema.ValidationError as error:
        raise CategoryInputError("INPUT_INVALID", str(error)) from error
    return document


def verify(raw, *, braided, fusion_input=None, environment=None,
           native_source_root=None, native_new_session=True, deadline=None, progress=None,
           splitting_basis=None, coefficient_coordinates=None, near_group_source=None,
           native_check=None):
    """Verify supplied N/F(/R), or conditionally check R on the same N/F.

    fusion_input is original complete NF data, not proof of its validity.
    Supplying it therefore returns scope R-on-NF, never an unconditional NFR
    proof. Parent-proof ownership belongs to the product caller. No missing-data
    solver or identity operation is invoked. The native deadline is absolute
    monotonic time; operational failures remain UNRESOLVED at their actual stage.
    Optional original-byte matrix witnesses select existing exact mathematics:
    a false splitting proposal falls back to all pentagons; failed coefficient
    coordinates are a nonresult, never a refutation of the supplied category.
    A near-group source selects the qualified sufficient theorem with full N/F
    binding. Its five mathematical fields are group_orders, pairing, a, b and c;
    a false source or different F gauge is UNRESOLVED without generic fallback.
    """
    if not isinstance(raw, bytes) or type(braided) is not bool:
        raise TypeError("verify requires original bytes and an explicit braided boolean")
    if fusion_input is not None and (not braided or not isinstance(fusion_input, bytes)):
        raise TypeError("conditional R checking requires original NF bytes and braided=True")
    if any(value is not None and not isinstance(value, bytes)
           for value in (splitting_basis, coefficient_coordinates, near_group_source)):
        raise TypeError("mathematical witnesses require original bytes")
    result = CategoryCheck("R-on-NF" if fusion_input is not None else "NFR" if braided else "NF",
                           [], {}, {})
    stage = "intake"
    try:
        document = _document(raw, braided=braided)
        if document["indexing"] != "multiplicity@v2" and any(
                value is not None for value in (splitting_basis, coefficient_coordinates, near_group_source)):
            raise CategoryInputError("UNSUPPORTED", "auxiliary matrix witnesses require matrix indexing")
        if fusion_input is not None and (splitting_basis is not None or near_group_source is not None):
            raise CategoryInputError("UNSUPPORTED", "conditional R does not use a fusion witness")
        if splitting_basis is not None and near_group_source is not None:
            raise CategoryInputError("UNSUPPORTED", "select one fusion proof route, not two auxiliary witnesses")
        result.checks.append(dict(stage=stage, outcome="PROVED",
                                  detail="complete exact coordinates, bases and embeddings supplied"))
        if fusion_input is not None:
            stage = "fusion_binding"
            parent = _document(fusion_input, braided=False)
            try:
                equal = CONTRACT.same_fusion_coordinates(parent, document)
            except jsonschema.ValidationError as error:
                raise CategoryInputError("INPUT_INVALID", str(error)) from error
            if not equal:
                raise CategoryInputError("INPUT_INVALID",
                    "N/F coordinates differ from the parent; no gauge equivalence inferred")
            result.checks.append(dict(stage=stage, outcome="PROVED",
                                      detail="every N/F coordinate agrees with the supplied NF subject"))
        stage = "braiding" if fusion_input is not None else "fusion"
        selected = SCALAR.select_checked_data(document)
        if selected is not None:
            result.runtime = dict(backend="python", python=platform.python_version(),
                                  sympy=SCALAR.sympy.__version__)
            if fusion_input is None:
                fusion = SCALAR.check_fusion_data(**{key: selected[key] for key in (
                    "labels", "unit", "dual", "coefficients", "f_symbols")})
                result.checks.append(_stage(stage, fusion))
            if braided and result.outcome == "PROVED":
                stage = "braiding"
                braiding = SCALAR.check_braiding_data(**{key: selected[key] for key in (
                    "labels", "unit", "coefficients", "f_symbols", "r_symbols")})
                result.checks.append(_stage(stage, braiding))
        else:
            # Intake and optional parent binding are finished. The native
            # owner reads the original bytes; keeping these expanded JSON
            # trees alive throughout a long proof serves no consumer.
            del document
            if fusion_input is not None:
                del parent
            if native_check is None:
                from autotqft.backends.category_execution import native_check
            native, result.native_sources = native_check(raw, braided=braided,
                dependent=fusion_input is not None,
                environment=dict(os.environ if environment is None else environment),
                source_root=native_source_root, new_session=native_new_session,
                deadline=deadline, progress=progress, splitting_basis=splitting_basis,
                coefficient_coordinates=coefficient_coordinates, near_group_source=near_group_source)
            result.runtime = native["runtime"]
            if fusion_input is None:
                result.checks.append(_stage(stage, native["fusion"]))
            if braided and result.outcome == "PROVED":
                stage = "braiding"
                result.checks.append(_stage(stage, native["braiding"]))
    except CategoryInputError as error:
        result.checks.append(dict(stage=stage, outcome=error.outcome, detail=str(error)))
    except Exception as error:
        result.checks.append(dict(stage=stage, outcome="UNRESOLVED", detail=str(error)))
    return result
