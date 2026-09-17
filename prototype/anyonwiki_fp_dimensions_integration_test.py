"""Pinned AnyonWiki FP comparison through two independent engines.

The counts below are exact facts of the current pinned snapshot, never rank,
time, memory, or future-source caps.  A PASS proves complete processing and
agreement about exact matches and candidate residuals.  It does not turn a
candidate residual into an external-error verdict or grant reproduction.
Repeat ``--record RECORD`` for a bounded comparison instead of the full corpus.
"""
import argparse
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


def _assert_summary(result, selected=None):
    if selected is not None:
        assert result["selected_records"] == sorted(selected)
        assert [row["ring"] for row in result["record_results"]] == sorted(selected)
        assert result["pinned_snapshot_record_count"] == len(selected)
        assert _residual_projection(result) == {
            row for row in EXPECTED_RESIDUALS if row[0] in selected}
        assert result["scientific_residual_candidate_count"] == len(
            _residual_projection(result))
        for row in result["record_results"]:
            fields = row["object_count"] + 1
            assert row["exact_symbolic_equality_count"] + len(
                row["scientific_residuals"]) == fields
            assert row["page_decimal_unique_nearest_count"] == fields
            assert row["csv_decimal_unique_nearest_count"] == fields
        assert result["all_selected_records_processed"] is True
        assert all(result[key] is False for key in FALSE_AUTHORITIES)
        return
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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", action="append", dest="records")
    parser.add_argument("--output", help="write comparison JSON to a new file")
    args = parser.parse_args()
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
    def progress(completed, total, ring):
        print("fp_primary completed=%d/%d next=%s elapsed_seconds=%.3f" % (
            completed, total, ring or "none", time.monotonic() - started),
            file=sys.stderr, flush=True)

    primary = PRIMARY.validate_pinned_corpus(
        root, selected_rings=args.records,
        progress=progress if args.records else None)
    primary_seconds = time.monotonic() - started
    _assert_summary(primary, args.records)

    started = time.monotonic()
    completed = subprocess.run(
        [
            julia, "--project=" + project, "--startup-file=no",
            "--history-file=no", independent_path, root, *(args.records or []),
        ],
        cwd=repo,
        env=os.environ.copy(),
        check=True,
        stdout=subprocess.PIPE,
        stderr=None if args.records else subprocess.PIPE,
        text=True,
    )
    independent_seconds = time.monotonic() - started
    if completed.stderr and completed.stderr.strip():
        raise AssertionError(
            "independent FP replay emitted unexpected stderr: " +
            completed.stderr.strip())
    independent = json.loads(completed.stdout)
    _assert_summary(independent, args.records)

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
    if args.output:
        with open(args.output, "x", encoding="utf-8") as handle:
            json.dump(primary, handle, sort_keys=True, indent=2)
            handle.write("\n")
    print(
        "anyonwiki_fp_dimensions_integration_test=PASS "
        "scope=%s records=%d objects=%d symbolic_equal=%d "
        "residual_candidates=%d "
        "primary_seconds=%.3f independent_seconds=%.3f "
        "authority=false" % (
            "selected_records" if args.records else "full_pinned_snapshot",
            primary["pinned_snapshot_record_count"],
            primary["pinned_snapshot_object_count"],
            primary["exact_symbolic_equality_count"],
            primary["scientific_residual_candidate_count"],
            primary_seconds, independent_seconds))


if __name__ == "__main__":
    main()
