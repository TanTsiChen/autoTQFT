"""Regress the legacy-label compatibility boundary."""
import classification_semantics as CS


def main():
    assert CS.effective_type("UMTC") == CS.LEGACY_UMTC_REVERIFY
    assert CS.effective_type("MTC_nonunitary") == CS.LEGACY_NONUNITARY_MTC_REVERIFY
    assert CS.effective_type("MTC_pseudounitary") == \
        CS.LEGACY_PSEUDOUNITARY_MTC_REVERIFY

    pseudo = {"pseudo_unitary": True, "unitarizability": "UNRESOLVED"}
    assert CS.effective_type("UMTC", pseudo) == "MTC_pseudounitary"
    assert CS.effective_type("MTC_pseudounitary", pseudo) == "MTC_pseudounitary"

    unitary = {"pseudo_unitary": True, "unitarizability": "PROVED"}
    assert CS.effective_type("UMTC", unitary) == "UMTC"
    assert CS.effective_type("MTC_pseudounitary", unitary) == "UMTC"

    braided_only = {
        "pseudo_unitary": False,
        "unitarizability": "DISPROVED_BY_NON_PSEUDOUNITARITY",
        "spherical_structure": "NOT_SUPPLIED",
        "ribbon_structure": "NOT_SUPPLIED",
        "muger_center_kind": "trivial",
    }
    assert CS.effective_type("MTC_nonunitary", braided_only) == \
        CS.LEGACY_NONUNITARY_MTC_REVERIFY
    ribbon = dict(
        braided_only, spherical_structure="PROVED", ribbon_structure="PROVED")
    assert CS.effective_type("MTC_nonunitary", ribbon) == "MTC_nonunitary"

    assert CS.effective_type("nondegenerate_braided_nonunitary", braided_only) == \
        "nondegenerate_braided_nonunitary"
    print("classification_semantics_test: all legacy/current type assertions pass")


if __name__ == "__main__":
    main()
