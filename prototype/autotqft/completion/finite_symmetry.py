"""Deterministically complete structured parameters to exact N/F or N/F/R.

Inputs remain untrusted, method-labelled theory-candidate envelopes.  This
module materializes complete exact presentations but grants no verifier, identity, coverage, admission, or writer
authority.
"""

from __future__ import annotations

from types import MappingProxyType

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.search import braided_ty as BRAIDED_TY
from autotqft.search import candidate as CANDIDATE
from autotqft.search import quantum_group as QUANTUM_GROUP
from autotqft.search.pointed_quadratic import BICHARACTER as POINTED_BICHARACTER
from autotqft.search import pointed_quadratic as POINTED_QUADRATIC
from autotqft.search.presented import SCALAR as PRESENTED_SCALAR, FUSION as PRESENTED_FUSION, BRAIDED as PRESENTED_BRAIDED
from autotqft.search import deligne as STACKED_SCALAR
from autotqft.search import subcategory as SUBCATEGORY
from autotqft.search.representation import DIHEDRAL, S3_DOUBLE, A4_DOUBLE, S3_TWISTED_DOUBLE, A4_TWISTED_DOUBLE, S4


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

def complete_candidate(candidate_raw, *, root=None, parameter_raw=None):
    """Load one untrusted proposal and return its complete construction.

    Files are loaded once at the candidate boundary. Constructors check their
    mathematical inputs; verification owns coherence. No stratum, ruleset,
    source inventory or intermediate content-addressed documents are produced.
    Retained evidence is assembled by the evidence writer, not by completion.
    """
    if not isinstance(candidate_raw, bytes):
        raise FiniteSymmetryCompletionRejected("proposal input must be bytes")
    try:
        candidate = CI.loads_canonical_document(candidate_raw, "proposal envelope")
        candidate, parameter, _ = CANDIDATE.load_parameter_candidate(
            candidate, root=root, parameter_raw=parameter_raw)
        family = FAMILIES[parameter["schema"]]
        constructor = family["constructor"]
        if candidate["body"]["origin"]["coordinate_lane"] != "symmetry_coordinate":
            raise ValueError("proposal changed its coordinate lane")
        # The typed mathematical parameter owns NF/NFR scope. Legacy generic
        # envelopes use scalar/braided defaults even for complete matrix NF;
        # those duplicate hints do not override the parameter or exact proof.
        return constructor.construct(parameter)
    except (KeyError, OSError, TypeError, UnicodeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise FiniteSymmetryCompletionRejected("invalid structured category proposal") from exc
    except (RuntimeError, MemoryError) as exc:
        raise FiniteSymmetryCompletionUnavailable("constructor did not finish") from exc
