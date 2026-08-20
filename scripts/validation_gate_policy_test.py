#!/usr/bin/env python3
"""Adversarial controls for the validation-gate applicability boundary."""

import copy
import importlib.util
import os


HERE = os.path.dirname(os.path.abspath(__file__))
MODULE_PATH = os.path.join(HERE, "validation_gate_policy.py")


def _load_module():
    spec = importlib.util.spec_from_file_location(
        "autotqft_validation_gate_policy_under_test", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _reject(module, document, label, *, prepush_text):
    try:
        module.validate_policy(document, prepush_text=prepush_text)
    except ValueError:
        return
    raise AssertionError("validation-gate policy accepted " + label)


def _gate(document, gate_id):
    return next(gate for gate in document["gates"] if gate["gate_id"] == gate_id)


def main():
    module = _load_module()
    document = module.load_policy()
    with open(module.PREPUSH_PATH, encoding="utf-8") as handle:
        prepush_text = handle.read()
    by_id = module.validate_policy(document, prepush_text=prepush_text)
    assert list(by_id) == [
        "development_push",
        "affected_semantics",
        "current_provenance",
        "compatibility_archive",
        "scientific_milestone",
        "production_activation",
    ]
    assert by_id["development_push"]["layers"] == ["G0", "G1"]
    assert by_id["scientific_milestone"]["execution_status"] == (
        "claim_selected_active")
    assert by_id["production_activation"]["execution_status"] == "not_implemented"

    # The fixed kernel keeps one real proposal-to-N/F/R-to-CR-1 vertical and
    # the public KB no-mint boundary.  Standalone executor regressions and the
    # test-only legacy/debug KB candidate mechanics remain mandatory when
    # their proposition changes, but ordinary pushes must not rerun their
    # already represented category algebra.
    for retained in (
            "kb_legacy_writer_boundary_test.py",
            "based_ring_canonical_sat_test.py",
            "solver_verifier_proposal_adapters_test.py"):
        assert prepush_text.count(retained) == 1
    assert prepush_text.count("development_push_scientific_kernel.jl") == 2
    assert "matrix_equivalence_test.py --julia" not in prepush_text
    for separately_launched_julia in (
            "jl/ring_runner_v2_contract_test.jl",
            "jl/gate_test.jl",
            "jl/c4_test.jl"):
        assert separately_launched_julia not in prepush_text
    for focused_only in (
            "kb_ingest_test.py",
            "kb_native_ingest_boundary_test.py",
            "based_ring_canonical_lrat_test.py",
            "based_ring_canonical_evidence_package_test.py",
            "based_ring_canonicalization_integration_test.py",
            "solver_verifier_object_executor_test.py",
            "solver_verifier_braided_child_executor_test.py",
            "solver_verifier_cr1_adapter_test.py"):
        assert focused_only not in prepush_text

    changed = copy.deepcopy(document)
    changed["selection_policy"]["path_mapping_authority"] = True
    _reject(module, changed, "path-based scientific selection authority",
            prepush_text=prepush_text)

    changed = copy.deepcopy(document)
    changed["selection_policy"]["learned_selector_authority"] = True
    _reject(module, changed, "learned scientific selection authority",
            prepush_text=prepush_text)

    changed = copy.deepcopy(document)
    changed["selection_policy"]["unknown_change_may_skip_focused_validation"] = True
    _reject(module, changed, "unknown-change validation skipping",
            prepush_text=prepush_text)

    changed = copy.deepcopy(document)
    _gate(changed, "scientific_milestone")[
        "automatic_on_development_push"] = True
    _reject(module, changed, "automatic milestone execution",
            prepush_text=prepush_text)

    changed = copy.deepcopy(document)
    _gate(changed, "compatibility_archive")[
        "automatic_on_development_push"] = True
    _reject(module, changed, "automatic compatibility execution",
            prepush_text=prepush_text)

    changed = copy.deepcopy(document)
    _gate(changed, "scientific_milestone")["execution_status"] = "incomplete"
    _reject(module, changed, "stale current milestone incompleteness",
            prepush_text=prepush_text)

    changed = copy.deepcopy(document)
    _gate(changed, "scientific_milestone")["execution_status"] = "fixed_active"
    _reject(module, changed, "automatic-looking milestone readiness",
            prepush_text=prepush_text)

    changed = copy.deepcopy(document)
    _gate(changed, "production_activation")["execution_status"] = "fixed_active"
    _reject(module, changed, "false production readiness",
            prepush_text=prepush_text)

    changed = copy.deepcopy(document)
    _gate(changed, "affected_semantics")["layers"] = ["G1"]
    _reject(module, changed, "duplicated or reordered layer ownership",
            prepush_text=prepush_text)

    changed = copy.deepcopy(document)
    _gate(changed, "affected_semantics")["path_rules"] = ["prototype/**"]
    _reject(module, changed, "undeclared path routing rules",
            prepush_text=prepush_text)

    _reject(
        module,
        document,
        "a development script that omits its policy check",
        prepush_text=prepush_text.replace(
            '"$PY" scripts/validation_gate_policy.py --check', "", 1),
    )
    _reject(
        module,
        document,
        "a stronger milestone gate inside ordinary pre-push",
        prepush_text=(
            prepush_text
            + "\n./scripts/scientific_milestone_suites.sh\n"),
    )

    print(
        "validation_gate_policy_test: exact G0--G6 ownership, conservative "
        "unknown-change handling, no path/learned authority, no automatic "
        "G3--G6 escalation, and current readiness boundaries pass")


if __name__ == "__main__":
    main()
