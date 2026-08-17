"""Cheap command-boundary controls for the explicit finite G5 entrypoint."""

import os
import subprocess


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "scientific_milestone_suites.sh")


def main():
    missing = subprocess.run(
        [SCRIPT], cwd=ROOT, capture_output=True, text=True)
    assert missing.returncode == 2
    assert "--archive-directory" in missing.stderr
    assert "--package-id" in missing.stderr
    assert "--output" in missing.stderr
    assert "absent receipt target" in missing.stderr

    help_result = subprocess.run(
        [SCRIPT, "--help"], cwd=ROOT, capture_output=True, text=True)
    assert help_result.returncode == 0
    assert "--archive-directory" in help_result.stdout
    assert "--package-id" in help_result.stdout
    assert "--output" in help_result.stdout

    duplicate = subprocess.run(
        [SCRIPT, "--archive-directory", "one",
         "--archive-directory", "two", "--package-id", "package",
         "--output", "receipt"],
        cwd=ROOT, capture_output=True, text=True)
    assert duplicate.returncode == 2

    with open(SCRIPT, encoding="utf-8") as handle:
        source = handle.read()
    runner = (
        "prototype/run_scalar_a1_fresh_current_milestone_"
        "independent_replay.py")
    assert source.count(runner) == 1
    for stale_entrypoint in (
            "prepush_suites.sh",
            "scalar_a1_release_direct_downstream_occurrence_observation_test.py",
            "scalar_a1_release_independent_layer37_replay_test.py",
            "scalar_a1_release_independent_layer85_replay_test.jl",
            "atlas_fr_receipt_backed_subject_test.py"):
        assert stale_entrypoint not in source

    print(
        "scientific_milestone_suites_test: G5 requires one explicit archive/"
        "package/absent-output tuple, invokes exactly one current independent "
        "replay, and contains no development or historical suite union")


if __name__ == "__main__":
    main()
