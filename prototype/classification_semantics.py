"""Current interpretation of classifier and KB type tags.

Historical objects remain immutable evidence records.  Their old type strings
must not, however, be presented as current proofs after the profile contract
has become stricter.  This module is the single compatibility boundary between
an asserted historical label and the strongest type justified by its explicit
structured evidence.
"""

LEGACY_UMTC_REVERIFY = "LEGACY_UMTC_CLAIM_REQUIRES_REVERIFICATION"
LEGACY_NONUNITARY_MTC_REVERIFY = (
    "LEGACY_NONUNITARY_MTC_CLAIM_REQUIRES_RIBBON_REVERIFICATION")
LEGACY_PSEUDOUNITARY_MTC_REVERIFY = (
    "LEGACY_PSEUDOUNITARY_MTC_CLAIM_REQUIRES_REVERIFICATION")

PROFILE_EVIDENCE_FIELDS = (
    "pseudo_unitary",
    "unitarizability",
    "spherical_structure",
    "spherical_structure_origin",
    "ribbon_structure",
    "ribbon_structure_origin",
    "muger_center_kind",
    "muger_center_simple_labels",
    "global_dimension",
    "fp_global_dimension",
    "lower_rung",
    "twist_h_exact",
    "twist_h_by_label_exact",
    "gauss_phase_exact",
    "central_charge_mod_8_exact",
)

CURRENT_MODULAR_TYPES = frozenset({
    "MTC_pseudounitary", "MTC_nonunitary", "UMTC",
})
LEGACY_REVIEW_TYPES = frozenset({
    LEGACY_UMTC_REVERIFY,
    LEGACY_NONUNITARY_MTC_REVERIFY,
    LEGACY_PSEUDOUNITARY_MTC_REVERIFY,
})


def effective_type(asserted_type, evidence=None):
    """Return the current, evidence-qualified interpretation of ``asserted_type``.

    `UMTC` requires an explicit compatible-unitary-structure proof.
    `MTC_pseudounitary` requires the current intrinsic pseudo-unitarity result
    and a separate unitarizability status.  A non-pseudo-unitary N/F/R record
    is not an MTC without explicit ribbon data, even when its braiding is
    non-degenerate.
    """
    evidence = evidence or {}
    pseudo = evidence.get("pseudo_unitary")
    unitarizability = evidence.get("unitarizability")

    if asserted_type == "UMTC":
        if pseudo is True and unitarizability == "PROVED":
            return "UMTC"
        if pseudo is True and unitarizability == "UNRESOLVED":
            return "MTC_pseudounitary"
        return LEGACY_UMTC_REVERIFY

    if asserted_type == "MTC_pseudounitary":
        if pseudo is True and unitarizability in ("PROVED", "UNRESOLVED"):
            return "UMTC" if unitarizability == "PROVED" else asserted_type
        return LEGACY_PSEUDOUNITARY_MTC_REVERIFY

    if asserted_type == "MTC_nonunitary":
        ribbon = evidence.get("ribbon_structure")
        spherical = evidence.get("spherical_structure")
        center = evidence.get("muger_center_kind")
        if (pseudo is False and
                unitarizability == "DISPROVED_BY_NON_PSEUDOUNITARITY" and
                spherical == "PROVED" and ribbon == "PROVED" and
                center == "trivial"):
            return asserted_type
        return LEGACY_NONUNITARY_MTC_REVERIFY

    return asserted_type


def effective_verdict(record):
    return effective_type(record.get("verdict"), record)


def explicit_profile_evidence(record):
    """Copy only registered structured classification evidence from a record."""
    return {field: record[field] for field in PROFILE_EVIDENCE_FIELDS
            if record.get(field) is not None}


def effective_kb_type(entry):
    derived = entry.get("derived") or {}
    return effective_type(
        (entry.get("classification") or {}).get("type"), derived)


def is_current_modular(type_tag):
    return type_tag in CURRENT_MODULAR_TYPES
