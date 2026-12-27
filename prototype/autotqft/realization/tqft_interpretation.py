"""Bind conditional TQFT mathematics to checked full-chain category inputs."""

from autotqft.realization.category_input import export_category_input, property_view
from autotqft.evidence import category_properties as PROPERTIES
from autotqft.evidence.exact_json import same_source_value
from autotqft.verification import tqft as MATH

class InterpretationUnavailable(ValueError):
    """A valid category is outside, or fails a premise of, this interpretation."""

    def __init__(self, interpretation):
        self.interpretation = interpretation
        super().__init__(interpretation["reason"])


def interpret_retained_category(retained_root, *, profile, progress=None, witness=None, seconds=None, properties=None):
    """Derive a separately bound target through the public retained-data reader."""
    selection = {'properties': properties} if properties is not None else {}
    return interpret_category_input(export_category_input(retained_root, **selection),
        profile=profile, progress=progress, witness=witness, seconds=seconds, properties=properties)


def interpret_category_input(category, *, profile, progress=None, witness=None, seconds=None, properties=None):
    """Derive conditional predictions from one publicly checked category view.

    The caller owns its evidence read. This consumer does not reopen evidence
    or grant verification authority to an independently supplied dictionary.
    The general profile interprets complete N/F/R without choosing its
    statistics in advance. The explicit supplied-matrix profile still requires
    a bound metric/twist witness and a native-operation wall allowance.
    """
    spec = category['complete_presentation']
    received = None
    if properties is not None:
        received = PROPERTIES.inspect_record(properties,
            category_reference=category['retained_result_reference'],
            presentation_reference=category['construction_context']['subject'], spec=spec,
            braided=category['presentation_summary']['completeness'] == 'complete_N_F_R')
        if not same_source_value(category.get('mathematical_properties'), property_view(received)):
            raise ValueError("The category property view differs from its selected original record.")
    elif 'mathematical_properties' in category:
        raise ValueError("Interpretation needs the selected original property record, not its display tags.")
    checked = received['assessment'] if received is not None else None
    reuse = {'checked': checked} if checked is not None else {}
    if (profile == MATH.MATRIX_PROFILE and witness is None and checked is not None and
            set(checked['witnesses']) == {'gram', 'twists'}):
        # Explicit selection of this original supplies these exact structures;
        # no structure search or inference from a mathematical tag occurs.
        witness = {'complete_presentation_reference': category['construction_context']['subject'],
                   **checked['witnesses']}
    scalar_view = (profile not in (MATH.MATRIX_PROFILE, MATH.GENERAL_PROFILE) and
                   category['presentation_summary']['completeness'] == 'complete_N_F_R' and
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
    elif profile == MATH.GENERAL_PROFILE:
        result = MATH.derive_general(spec, category['construction_context']['subject'], witness, seconds, progress, **reuse)
    elif profile == MATH.MATRIX_PROFILE:
        result = MATH.derive_matrix(spec, category['construction_context']['subject'], witness, seconds, progress, **reuse)
    elif profile not in MATH.PROFILES:
        result = {"profile": profile, "status": "unsupported",
                  "reason": "No implemented interpreter for the requested profile.",
                  "derived_data": None}
    elif spec["indexing"] != "scalar@v1":
        result = {"profile": profile, "status": "unsupported",
                  "reason": "The implemented physical profiles require complete multiplicity-free N/F/R; this is not a category validity or realization obstruction.",
                  "derived_data": None}
    elif profile in (MATH.SELF_DUAL_PROFILE, MATH.UNITARY_SELF_DUAL_PROFILE):
        result = MATH.derive_self_dual(spec, profile=profile, progress=progress, **reuse)
    else:
        result = MATH.derive_pointed(spec, profile=profile, progress=progress, **reuse)
    if scalar_view:
        result['coordinate_view'] = 'Multiplicity indices are all 1 and omitted for this interpretation only; original coefficients, basis and proof binding are unchanged.'
    return _bind_interpretation(category, result)


def check_braiding_subject(category, result):
    if (result.get("profile") == MATH.GENERAL_PROFILE and result.get("status") == "interpreted"
            and category.get("presentation_summary", {}).get("completeness") != "complete_N_F_R"):
        raise ValueError("The given braiding requires a complete N/F/R presentation.")


def _bind_interpretation(category, result):
    check_braiding_subject(category, result)
    if 'mathematical_properties' in category:
        result['property_evidence'] = category['mathematical_properties']['reference']
    return {
        **result,
        "retained_result_reference": category["retained_result_reference"],
        "complete_presentation_reference": category["construction_context"]["subject"],
        "category_verification": "Reopened by the public evidence owner; this consumer does not replace verification.",
    }


def interpret_task_qualification(category, report):
    """Project the general interpretation from the qualification just computed for this task."""
    subject = category["construction_context"]["subject"]
    if (report["retained_result_reference"] != category["retained_result_reference"] or
            report["complete_presentation_reference"] != subject):
        raise ValueError("Qualification and interpretation require the same retained presentation.")
    return _bind_interpretation(category, MATH.physical_predictions(category["complete_presentation"], subject, report))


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
    if (document.get("status") not in ("interpreted", "unsupported", "inapplicable", "unresolved")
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
        if document["profile"] == MATH.GENERAL_PROFILE:
            from autotqft.verification.qualification import check_direct_predictions
            check_braiding_subject(category, document)
            document["derived_data"] = check_direct_predictions(document, category["complete_presentation"])
    elif document.get("derived_data") is not None:
        raise ValueError("An unavailable interpretation cannot supply positive derived predictions.")
    return document
