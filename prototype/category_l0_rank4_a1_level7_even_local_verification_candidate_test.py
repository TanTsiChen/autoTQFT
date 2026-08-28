"""Real focused durable-reopen control for the R4_005 A1-even route."""

import os
from pathlib import Path
import tempfile

import category_l0_rank4_a1_level7_even_local_verification_candidate as VERIFY


def main():
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "category_l0_rank4_a1_level7_even_local_verification_"
            "candidate_test=UNRUN exact Julia runtime unavailable")
        return
    with tempfile.TemporaryDirectory(
            prefix="autotqft-r4-005-a1-even-local-verification-test-") as root:
        output = Path(root) / "archive"
        result = VERIFY.run_real(output, environment=os.environ.copy())
        assert result["ring_id"] == "R4_005"
        assert result["cohort_ordinal"] == 5
        assert result["source"] == "A1_LEVEL_7_EVEN_FULL_SUBCATEGORY"
        assert result["source_to_target"] == [
            {"source_label": "0", "target_label": "1"},
            {"source_label": "2", "target_label": "4"},
            {"source_label": "4", "target_label": "3"},
            {"source_label": "6", "target_label": "2"},
        ]
        assert result["coordinate_counts"] == {"N": 30, "F": 335, "R": 23}
        assert len(result["receipt_ids"]) == 1
        assert result["proposal_byte_replay_without_julia_passed"] is True
        assert result["contract_fusion_braided_proved"] is True
        assert result["public_durable_reopen_passed"] is True
        assert all(result[name] is False for name in VERIFY._FALSE_AUTHORITIES)

        original_generate = VERIFY.ROUTE.A1.generate_primary
        VERIFY.ROUTE.A1.generate_primary = (
            lambda *_args, **_kwargs: (_ for _ in ()).throw(
                AssertionError("public durable reopen invoked Julia")))
        try:
            reopened = VERIFY.reopen(output, result["manifest_id"])
        finally:
            VERIFY.ROUTE.A1.generate_primary = original_generate
        assert reopened == result

    print(
        "category_l0_rank4_a1_level7_even_local_verification_"
        "candidate_test=PASS complete proposal closure, ordinary exact "
        "N/F/R verification, root-last archive, and Julia-free public reopen")


if __name__ == "__main__":
    main()
