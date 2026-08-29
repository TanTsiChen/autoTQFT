"""Structural gate for the proposal-only equivalence@v2 candidate-pair lane.

The exact decision battery lives in ``prototype/jl/matrix_equivalence_test.jl``
and needs the pinned Julia environment; run it here with ``--julia``.  The
default mode checks the structural contract that must hold on every machine:
the proposal lane exists, carries proposal-only authority markers and pinned
scientific-reference bindings, and the RELEASED candidate-equivalence adapter
still fails closed on matrix pairs (no silent release).
"""

import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
MODULE = os.path.join(HERE, "jl", "src", "MatrixEquivalence.jl")
DUAL_BASIS_CHECKER = os.path.join(
    HERE, "jl", "src", "MatrixGaugeWitnessDualBasis.jl")
DRIVER = os.path.join(HERE, "jl", "matrix_equivalence_driver.jl")
PARENT_RECEIPT_DRIVER = os.path.join(
    HERE, "jl", "matrix_equivalence_parent_receipt_driver.jl")
RELATIVE_EXPERIMENT_DRIVER = os.path.join(
    HERE, "jl", "matrix_relative_coefficient_home_experiment.jl")
RELATIVE_EXPERIMENT_TEST = os.path.join(
    HERE, "jl", "matrix_relative_coefficient_home_experiment_test.jl")
BATTERY = os.path.join(HERE, "jl", "matrix_equivalence_test.jl")
RELEASED_DRIVER = os.path.join(
    HERE, "jl", "candidate_equivalence_driver.jl")
DESIGN = os.path.join(
    REPO, "docs", "design",
    "equivalence-v2-candidate-pair-decision.md")

PAIR_RULESET = (
    "equivalence@v2-candidate-pair-orbit-decision@proposal-v2")
PAIR_SCHEMA = "matrix-equivalence-pair@proposal-v3"
CERTIFICATE_SCHEMA = "matrix-equivalence-unit-ideal@proposal-v2"
DUAL_BASIS_RULESET = (
    "equivalence@v2-matrix-gauge-witness-dual-basis@proposal-v1")
MAPPING_DIRECTION = (
    "candidate_target_labels_to_reference_source_labels")
REQUIRED_REFERENCES = (
    "scientific-ref: "
    "Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1",
    "scientific-ref: "
    "Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1",
)


def _read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def structural():
    module = _read(MODULE)
    assert PAIR_RULESET in module
    assert PAIR_SCHEMA in module
    assert CERTIFICATE_SCHEMA in module
    assert "no_global_quotient" in module
    assert "no_rule_release" in module
    for marker in REQUIRED_REFERENCES:
        assert marker in module, marker
    # A miss of the proposer-only witness search must be nonterminal.
    assert "INDETERMINATE" in module
    assert "failure to find a witness is not a refutation" in module
    assert "matrix-equivalence-subject-pair@proposal-v1" in module
    assert "engine-independent but not" in module
    assert "implementation-independent" in module
    assert "LABEL_BASIS_MISMATCH" not in module
    assert "MatrixGaugeWitnessDualBasis.jl" in module
    assert "target_to_source_labels" in module
    assert "target_basis_gauge" in module

    checker = _read(DUAL_BASIS_CHECKER)
    assert DUAL_BASIS_RULESET in checker
    assert MAPPING_DIRECTION in checker
    for marker in REQUIRED_REFERENCES:
        assert marker in checker, marker
    assert "target_fusion" in checker
    assert "source_fusion" in checker
    assert "_transport_f_table" in checker
    assert "_transport_r_table" in checker
    assert "GaugeClasses.verify_matrix_parent_gauge_witness" in checker
    assert "no pairwise negative" in checker
    assert "length(target_labels) == length(source_labels)" in checker
    assert "repeated source image" in checker

    driver = _read(DRIVER)
    assert "MatrixEquivalence" in driver
    assert "releases no rule" in driver

    parent_receipt_driver = _read(PARENT_RECEIPT_DRIVER)
    assert "length(ARGS) in (5, 6, 7)" in parent_receipt_driver
    assert "embedded_relative_candidate@v1" in parent_receipt_driver
    assert "MatrixEquivalence._decide_proved_pair" in parent_receipt_driver
    assert "nondefault_coefficient_home_experiment" in parent_receipt_driver
    assert '"default_coefficient_home_route_changed"] = false' in (
        parent_receipt_driver)
    assert "unsupported non-default coefficient-home experiment" in (
        parent_receipt_driver)

    relative_experiment = _read(RELATIVE_EXPERIMENT_DRIVER)
    assert "matrix-relative-coefficient-home-experiment@v1-candidate" in (
        relative_experiment)
    assert "_relative_coefficient_home" in relative_experiment
    assert "coefficient_home_from_descriptor" in relative_experiment
    assert "no_category_verdict_no_pair_verdict_no_db_write_no_resume" in (
        relative_experiment)
    assert '"endpoint_profile_reverified" => false' in relative_experiment
    assert '"scientific_authority" => false' in relative_experiment
    assert '"resume_authority" => false' in relative_experiment
    assert '"descriptor" =>' not in relative_experiment

    relative_experiment_test = _read(RELATIVE_EXPERIMENT_TEST)
    assert "constructed_coordinates_exact" in relative_experiment_test
    assert "descriptor_reconstructed_coordinates_exact" in (
        relative_experiment_test)
    assert "COEFFICIENT_HOME_RELATIVE_MERGE" in relative_experiment_test

    battery = _read(BATTERY)
    assert "replay_distinct_certificate" in battery
    assert "a4_neargroup_classification_certificate.json" in battery
    assert "z2-twisted-renamed.json" in battery
    assert "a4-reference-renamed.json" in battery
    assert "MatrixGaugeWitnessDualBasis.MAPPING_DIRECTION" in battery
    for adversarial_control in (
            "nonfusion_replay",
            "duplicate_replay",
            "rank_mismatch_replay",
            "missing_gauge",
            "singular_replay",
            "mutated_source_F",
            "mutated_source_R",
            "bad_coordinate_basis",
            "DIRECT_EXACT_WITNESS_REPLAY",
            "STRUCTURED_PERMUTATION_THEN_EXACT_WITNESS_REPLAY",
            "QQ_GROEBNER_THEN_EXACT_WITNESS_REPLAY",
            "GaugeClasses.verify_matrix_parent_gauge_witness"):
        assert adversarial_control in battery

    # The released adapter must keep failing closed on matrix pairs until
    # the rule-evolution human gate; the proposal lane never edits it.
    released = _read(RELEASED_DRIVER)
    assert "MATRIX_EQUIVALENCE_UNRELEASED" in released

    design = _read(DESIGN)
    assert "MatrixEquivalence.jl" in design
    assert "proposal" in design

    print(
        "matrix_equivalence_test: structural contract holds "
        "(proposal-only lane, released adapter fail-closed, "
        "references bound)")


def julia_battery():
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise SystemExit(
            "JULIA_BIN and JULIA_VERIFY_PROJECT must be set for --julia")
    completed = subprocess.run(
        [
            julia,
            "--startup-file=no",
            "--history-file=no",
            "--project=" + project,
            BATTERY,
        ],
        cwd=os.path.join(HERE, "jl"),
        check=False,
    )
    if completed.returncode != 0:
        raise SystemExit("matrix equivalence Julia battery failed")
    completed = subprocess.run(
        [
            julia,
            "--startup-file=no",
            "--history-file=no",
            "--project=" + project,
            RELATIVE_EXPERIMENT_TEST,
        ],
        cwd=os.path.join(HERE, "jl"),
        check=False,
    )
    if completed.returncode != 0:
        raise SystemExit(
            "relative coefficient-home experiment Julia test failed")
    print("matrix_equivalence_test: Julia battery PASS")


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--julia",
        action="store_true",
        help="also run the exact Julia decision battery")
    arguments = parser.parse_args(argv)
    structural()
    if arguments.julia:
        julia_battery()


if __name__ == "__main__":
    main(sys.argv[1:])
