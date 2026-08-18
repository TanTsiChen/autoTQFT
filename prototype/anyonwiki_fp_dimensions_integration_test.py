"""Full pinned AnyonWiki FP comparison through two independent engines.

The counts below are exact facts of the current pinned snapshot, never rank,
time, memory, or future-source caps.  A PASS proves complete processing and
agreement about exact matches and candidate residuals.  It does not turn a
candidate residual into an external-error verdict or grant reproduction.
"""
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))

import anyonwiki_fp_dimensions as PRIMARY


EXPECTED_RESIDUALS = {
    ("FR_3_1_0_3", "SOURCE_SYMBOLIC_TOTAL_FP_CONFLICT_CANDIDATE", None),
    ("FR_5_1_0_10", "SOURCE_SYMBOLIC_TOTAL_FP_CONFLICT_CANDIDATE", None),
    ("FR_6_1_0_14", "SOURCE_SYMBOLIC_TOTAL_FP_CONFLICT_CANDIDATE", None),
    ("FR_8_1_0_36", "SOURCE_SYMBOLIC_TOTAL_FP_CONFLICT_CANDIDATE", None),
    *{
        ("FR_8_1_0_36", "SOURCE_SYMBOLIC_OBJECT_FP_CONFLICT_CANDIDATE", label)
        for label in ("2", "3", "4", "5", "7", "8")
    },
}

FALSE_AUTHORITIES = (
    "pinned_counts_are_capability_limits",
    "decimal_values_are_exact_claims",
    "source_correctness_authority_granted",
    "record_disposition_granted",
    "external_error_claimed",
    "external_reproduction_authority_granted",
    "release_authority_granted",
    "writer_authority_granted",
    "product_authority_granted",
)


def _required(name):
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(name + " is required")
    return value


def _residual_projection(result):
    return {
        (row["ring"], row["kind"], row.get("object_label"))
        for row in result["scientific_residual_candidates"]
    }


def _assert_summary(result):
    assert result["pinned_snapshot_record_count"] == 353
    assert result["pinned_snapshot_object_count"] == 2718
    assert result["exact_symbolic_equality_count"] == 3061
    assert result["golden_ratio_definition_count"] == 5
    assert result["page_decimal_unique_nearest_count"] == 3071
    assert result["csv_decimal_unique_nearest_count"] == 3071
    assert {int(key): value for key, value in
            result["page_decimal_places"].items()} == {
                0: 1787, 2: 10, 3: 64, 4: 187, 5: 1023}
    assert {int(key): value for key, value in
            result["csv_decimal_places"].items()} == {
                13: 46, 14: 278, 15: 2747}
    assert result["scientific_residual_candidate_count"] == 10
    assert result["scientific_residual_candidate_kinds"] == {
        "SOURCE_SYMBOLIC_OBJECT_FP_CONFLICT_CANDIDATE": 6,
        "SOURCE_SYMBOLIC_TOTAL_FP_CONFLICT_CANDIDATE": 4,
    }
    assert _residual_projection(result) == EXPECTED_RESIDUALS
    assert result["all_selected_records_processed"] is True
    assert all(result[key] is False for key in FALSE_AUTHORITIES)


def main():
    root = _required("ANYONWIKI_DIR")
    julia = _required("JULIA_BIN")
    project = _required("JULIA_VERIFY_PROJECT")
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    independent_path = os.path.join(
        repo, "prototype", "jl", "anyonwiki_fp_dimensions_independent.jl")
    independent_raw = open(independent_path, "rb").read()
    assert b"anyonwiki_fp_dimensions.py" not in independent_raw
    assert b"PythonCall" not in independent_raw and b"PyCall" not in independent_raw

    started = time.monotonic()
    primary = PRIMARY.validate_pinned_corpus(root)
    primary_seconds = time.monotonic() - started
    _assert_summary(primary)

    started = time.monotonic()
    completed = subprocess.run(
        [
            julia, "--project=" + project, "--startup-file=no",
            "--history-file=no", independent_path, root,
        ],
        cwd=repo,
        env=os.environ.copy(),
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    independent_seconds = time.monotonic() - started
    if completed.stderr.strip():
        raise AssertionError(
            "independent FP replay emitted unexpected stderr: " +
            completed.stderr.strip())
    independent = json.loads(completed.stdout)
    _assert_summary(independent)

    assert independent["profile"] != primary["profile"]
    assert _residual_projection(independent) == _residual_projection(primary)
    assert independent["record_results"] == primary["record_results"]
    assert {
        key: independent[key] for key in (
            "pinned_snapshot_record_count",
            "pinned_snapshot_object_count",
            "exact_symbolic_equality_count",
            "golden_ratio_definition_count",
            "page_decimal_unique_nearest_count",
            "csv_decimal_unique_nearest_count",
            "scientific_residual_candidate_count",
            "scientific_residual_candidate_kinds",
        )
    } == {
        key: primary[key] for key in (
            "pinned_snapshot_record_count",
            "pinned_snapshot_object_count",
            "exact_symbolic_equality_count",
            "golden_ratio_definition_count",
            "page_decimal_unique_nearest_count",
            "csv_decimal_unique_nearest_count",
            "scientific_residual_candidate_count",
            "scientific_residual_candidate_kinds",
        )
    }
    print(
        "anyonwiki_fp_dimensions_integration_test=PASS "
        "records=353 objects=2718 symbolic_equal=3061 "
        "page_decimals=3071 csv_decimals=3071 residual_candidates=10 "
        "primary_seconds=%.3f independent_seconds=%.3f "
        "authority=false" % (primary_seconds, independent_seconds))


if __name__ == "__main__":
    main()
