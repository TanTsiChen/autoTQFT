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
DRIVER = os.path.join(HERE, "jl", "matrix_equivalence_driver.jl")
BATTERY = os.path.join(HERE, "jl", "matrix_equivalence_test.jl")
RELEASED_DRIVER = os.path.join(
    HERE, "jl", "candidate_equivalence_driver.jl")
DESIGN = os.path.join(
    REPO, "docs", "design",
    "equivalence-v2-candidate-pair-decision.md")

PAIR_RULESET = "equivalence@v2-candidate-pair-orbit-decision@proposal"
PAIR_SCHEMA = "matrix-equivalence-pair@proposal-v2"
CERTIFICATE_SCHEMA = "matrix-equivalence-unit-ideal@proposal-v1"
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

    driver = _read(DRIVER)
    assert "MatrixEquivalence" in driver
    assert "releases no rule" in driver

    battery = _read(BATTERY)
    assert "replay_distinct_certificate" in battery
    assert "a4_neargroup_classification_certificate.json" in battery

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
