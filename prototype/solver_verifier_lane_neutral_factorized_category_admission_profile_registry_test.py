#!/usr/bin/env python3
"""Focused controls for the factorized-category admission registry."""

from dataclasses import replace

import closed_artifact_closure as CLOSURE
import solver_verifier_lane_neutral_category_admission as ADMISSION
import solver_verifier_lane_neutral_factorized_category_admission_profile_registry \
    as PROFILE
import solver_verifier_lane_neutral_level1_cross_lane_join as CROSS_LANE


def main():
    base, registry = PROFILE._compiled_registry_pair()
    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    overlay = {
        CROSS_LANE.SCHEMA: CROSS_LANE.join_artifact_profile(),
        ADMISSION.SCHEMA: ADMISSION.admission_artifact_profile(),
    }
    assert len(base_rows) == PROFILE.BASE_PROFILE_COUNT == 95
    assert len(rows) == PROFILE.COMBINED_PROFILE_COUNT == 97
    assert set(rows) == set(base_rows) | set(overlay)
    assert all(rows[schema] == row for schema, row in base_rows.items())
    assert all(rows[schema] == CLOSURE._normalize_profile(profile)
               for schema, profile in overlay.items())
    targets = {
        target
        for profile in overlay.values()
        for _role, schemas in profile.dependency_rules
        for target in schemas}
    assert targets.issubset(rows)

    changed = dict(registry._profiles)
    changed[ADMISSION.SCHEMA] = replace(
        changed[ADMISSION.SCHEMA],
        identity_validation_profile="forged-factorized-admission@v1")
    forged = CLOSURE.compile_candidate_profile_registry(
        tuple(changed[schema] for schema in sorted(changed)))
    assert forged.document["registry_id"] != registry.document["registry_id"]
    assert forged.document != registry.document

    print(
        "solver_verifier_lane_neutral_factorized_category_admission_"
        "profile_registry_test=PASS base=95 overlay=2 combined=97 "
        "base_preserved=true authority=false registry_id=" +
        registry.document["registry_id"])


if __name__ == "__main__":
    main()
