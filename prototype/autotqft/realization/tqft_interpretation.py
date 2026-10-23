"""Bind conditional TQFT mathematics to checked full-chain category inputs."""

from autotqft.realization.category_input import export_category_input
from autotqft.verification import tqft as MATH

class InterpretationUnavailable(ValueError):
    """A valid category is outside, or fails a premise of, this interpretation."""

    def __init__(self, interpretation):
        self.interpretation = interpretation
        super().__init__(interpretation["reason"])


def interpret_retained_category(retained_root, *, profile, progress=None, witness=None, seconds=None):
    """Derive a separately bound target through the public retained-data reader."""
    return interpret_category_input(export_category_input(retained_root), profile=profile, progress=progress,
                                    witness=witness, seconds=seconds)


def interpret_category_input(category, *, profile, progress=None, witness=None, seconds=None):
    """Derive conditional predictions from one publicly checked category view.

    The caller owns its evidence read. This consumer does not reopen evidence
    or grant verification authority to an independently supplied dictionary.
    The matrix profile requires a supplied presentation-bound witness and a
    native-operation wall budget; it does not repeat category coherence.
    Select a profile explicitly. Failure of that scope is not a classification
    of the category or a proof that no other physical interpretation exists.
    """
    spec = category['complete_presentation']
    scalar_view = (profile != MATH.MATRIX_PROFILE and category['presentation_summary']['completeness'] == 'complete_N_F_R' and
                   spec['indexing'] == 'multiplicity@v2' and all(n <= 1 for *_, n in spec['N']))
    if scalar_view:
        # The public evidence owner has checked complete coordinate bounds.
        # With every fusion multiplicity <= 1, each explicit multiplicity
        # index is 1. Omit those redundant indices in this local view only;
        # neither the coefficients, fusion bases nor the retained proof change.
        spec = {**spec, 'indexing': 'scalar@v1', 'multiplicity_free': True,
                **{table: {'|'.join(key.split('|')[:count]): value
                           for key, value in spec[table].items()}
                   for table, count in (('F', 6), ('R', 3))}}
    if category['presentation_summary']['completeness'] != 'complete_N_F_R':
        result = {"profile": profile, "status": "unsupported", "derived_data": None,
                  "reason": "This interpretation requires complete N/F/R; missing braiding is not a category refutation."}
    elif profile == MATH.MATRIX_PROFILE:
        result = MATH.derive_matrix(spec, category['construction_context']['subject'], witness, seconds, progress)
    elif profile not in MATH.PROFILES:
        result = {"profile": profile, "status": "unsupported",
                  "reason": "No implemented interpreter for the requested profile.",
                  "derived_data": None}
    elif spec["indexing"] != "scalar@v1":
        result = {"profile": profile, "status": "unsupported",
                  "reason": "The implemented physical profiles require complete multiplicity-free N/F/R; this is not a category validity or realization obstruction.",
                  "derived_data": None}
    elif profile in (MATH.SELF_DUAL_PROFILE, MATH.UNITARY_SELF_DUAL_PROFILE):
        result = MATH.derive_self_dual(spec, profile=profile, progress=progress)
    else:
        result = MATH.derive_pointed(spec, profile=profile, progress=progress)
    if scalar_view:
        result['coordinate_view'] = 'Multiplicity indices are all 1 and omitted for this interpretation only; original coefficients, basis and proof binding are unchanged.'
    return {
        **result,
        "retained_result_reference": category["retained_result_reference"],
        "complete_presentation_reference": category["construction_context"]["subject"],
        "category_verification": "Reopened by the public evidence owner; this consumer does not replace verification.",
    }


def check_supplied_interpretation(raw, category):
    """Bind a supplied physical interpretation without claiming its qualification.

    The interpretation owner supplies its scientific checks and scope. This
    input reader enforces exact category association and explicit nonpredictions;
    a status string or matching hash does not establish physical correctness.
    """
    from autotqft.evidence.exact_json import loads_source_json, reject_floats
    document = loads_source_json(raw, allow_float=True)
    # Old task views predate construction_context; their original subject
    # remains readable without rewriting the immutable task.
    subject = (category["construction_context"]["subject"] if "construction_context" in category
               else category["retained_result"]["body"]["artifacts"]["complete_presentation"])
    if (not isinstance(document, dict) or
            document.get("retained_result_reference") != category["retained_result_reference"] or
            document.get("complete_presentation_reference") != subject):
        raise ValueError("A supplied interpretation must bind the selected retained result and complete presentation.")
    if (document.get("status") not in {"interpreted", "unsupported", "inapplicable", "unresolved"}
            or not isinstance(document.get("profile"), str) or not document["profile"].strip()):
        raise ValueError("A supplied interpretation needs a named scope and an explicit status.")
    if document["status"] == "interpreted":
        if (not isinstance(document.get("derived_data"), dict) or
                not document.get("checks") or not document.get("limitations") or
                not (document.get("physical_scope") or document.get("physical_structure"))):
            raise ValueError("Supplied predictions need their checks, physical structure/scope and limitations.")
        # Exact theory predictions stay exact. Operational diagnostics and
        # descriptive metadata are not mathematical coefficients.
        reject_floats(document["derived_data"])
    elif document.get("derived_data") is not None:
        raise ValueError("An unavailable interpretation cannot supply positive derived predictions.")
    return document
