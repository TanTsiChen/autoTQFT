#!/usr/bin/env python3
"""Adversarial controls for the active ordinary-push entry inventory."""

import copy
import importlib.util
import os


HERE = os.path.dirname(os.path.abspath(__file__))
MODULE_PATH = os.path.join(HERE, "development_gate_entry_inventory.py")


def _load_module():
    spec = importlib.util.spec_from_file_location(
        "autotqft_development_gate_inventory_under_test", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _reject(
        module, document, label, *, prepush_text, aggregate_texts=None):
    try:
        module.validate_inventory(
            document,
            prepush_text=prepush_text,
            aggregate_texts=aggregate_texts,
        )
    except ValueError:
        return
    raise AssertionError("development-gate inventory accepted " + label)


def _insert_before(text, marker, addition):
    if text.count(marker) != 1:
        raise AssertionError("test mutation marker is not unique: " + marker)
    return text.replace(marker, addition + "\n" + marker, 1)


def _entry(document, entry_id):
    return next(
        entry for entry in document["entries"]
        if entry["entry_id"] == entry_id)


def main():
    module = _load_module()
    document = module.load_inventory()
    with open(module.PREPUSH_PATH, encoding="utf-8") as handle:
        prepush_text = handle.read()
    aggregate_path = "prototype/jl/development_push_scientific_kernel.jl"
    with open(os.path.join(module.REPO, aggregate_path), encoding="utf-8") as handle:
        aggregate_text = handle.read()
    aggregate_texts = {aggregate_path: aggregate_text}

    counts = module.validate_inventory(
        document,
        prepush_text=prepush_text,
        aggregate_texts=aggregate_texts,
    )
    assert counts == {
        "entry_count": 51,
        "temporary_transition_count": 14,
        "composite_component_count": 4,
        "runner_kind_counts": {
            "python": 48,
            "shell": 2,
            "julia": 1,
        },
    }
    assert document["selection_semantics"]["gate_enforcement"] == (
        "active_ordinary_prepush")
    assert document["selection_semantics"][
        "scientific_classification_authority"] is False
    assert document["selection_semantics"][
        "coordinated_inventory_shell_change"] == (
            "human_reviewed_rule_evolution")
    assert all(
        entry["current_execution_class"] in {"G0", "G1"}
        for entry in document["entries"])
    transition_ids = {
        entry["entry_id"] for entry in document["entries"]
        if entry["lifecycle"] == "temporary_transition"
    }
    assert transition_ids == {
        "g0-python-schema-contracts",
        "g0-kb-spine-fixture-mechanics",
        "g0-kb-validity-events",
        "g1-trace-form-independent-differential",
        "g1-nocat-whole-set-recertification",
        "g1-atlas-admission-boundary",
        "g1-atlas-record-assembly",
        "g1-atlas-record-state",
        "g0-ops-process-control",
        "g0-ring-pipeline-process-tree",
        "g1-legacy-acceptance-manifest",
        "g1-negative-perturbation-qualification",
        "g1-metamorphic-verifier-qualification",
        "g1-rung0-python-julia-differential",
    }
    assert all(
        entry["planned_claim_scoped_destination"]
        and entry["replacement_or_removal_blocker"]
        for entry in document["entries"]
        if entry["lifecycle"] == "temporary_transition")

    preamble_injection = prepush_text.replace(
        'PY="${AUTOTQFT_PYTHON:-python3}"',
        'python3 prototype/numberfield_test.py\n'
        'PY="${AUTOTQFT_PYTHON:-python3}"',
        1,
    )
    _reject(module, document, "executable work before the Python boundary",
            prepush_text=preamble_injection, aggregate_texts=aggregate_texts)

    interpreter_drift = prepush_text.replace("#!/bin/sh", "#!/bin/bash", 1)
    _reject(module, document, "a changed gate shell interpreter",
            prepush_text=interpreter_drift, aggregate_texts=aggregate_texts)

    omitted = prepush_text.replace(
        '"$PY" scripts/check_environment_test.py', "", 1)
    _reject(module, document, "one omitted direct entry", prepush_text=omitted,
            aggregate_texts=aggregate_texts)

    duplicated = _insert_before(
        prepush_text,
        'echo "suite: scripts/hooks/prepush_gate_test.py"',
        '"$PY" scripts/check_environment_test.py')
    _reject(module, document, "one duplicated direct entry",
            prepush_text=duplicated, aggregate_texts=aggregate_texts)

    first = '"$PY" scripts/check_environment_test.py'
    second = '"$PY" scripts/hooks/prepush_gate_test.py'
    reordered = prepush_text.replace(first, "__FIRST__", 1)
    reordered = reordered.replace(second, first, 1).replace("__FIRST__", second, 1)
    _reject(module, document, "reordered direct entries", prepush_text=reordered,
            aggregate_texts=aggregate_texts)

    loop_reordered = prepush_text.replace("db_schema_test.py", "__DB__", 1)
    loop_reordered = loop_reordered.replace(
        "kb_legacy_writer_boundary_test.py", "db_schema_test.py", 1)
    loop_reordered = loop_reordered.replace(
        "__DB__", "kb_legacy_writer_boundary_test.py", 1)
    _reject(module, document, "reordered aggregate loop entries",
            prepush_text=loop_reordered, aggregate_texts=aggregate_texts)

    status_label_drift = prepush_text.replace(
        'echo "suite: matrix_equivalence_test.py (structural)"',
        'echo "suite: canonical_identity_test.py"',
        1,
    )
    _reject(module, document, "a status label naming the wrong command",
            prepush_text=status_label_drift, aggregate_texts=aggregate_texts)

    unknown = _insert_before(
        prepush_text,
        'echo "prepush suites: DEVELOPMENT PUSH GATE PASS"',
        '"$PY" unreviewed_scientific_test.py')
    _reject(module, document, "an unknown ordinary-gate entry",
            prepush_text=unknown, aggregate_texts=aggregate_texts)

    after_pass = prepush_text + '\n"$PY" hidden_after_pass_test.py\n'
    _reject(module, document, "work hidden after the terminal PASS message",
            prepush_text=after_pass, aggregate_texts=aggregate_texts)

    echo_substitution = _insert_before(
        prepush_text,
        'echo "prepush suites: DEVELOPMENT PUSH GATE PASS"',
        'echo "$(\"$PY\" hidden_in_status_output_test.py)"')
    _reject(module, document, "an executable command hidden in status output",
            prepush_text=echo_substitution, aggregate_texts=aggregate_texts)

    predecessor_default = _insert_before(
        prepush_text,
        'echo "prepush suites: DEVELOPMENT PUSH GATE PASS"',
        'echo "suite: solver_verifier_proposal_adapters_test.py"\n'
        '"$PY" solver_verifier_proposal_adapters_test.py')
    _reject(module, document, "the predecessor proposal adapter as a default",
            prepush_text=predecessor_default, aggregate_texts=aggregate_texts)

    predecessor_substitution = prepush_text.replace(
        "source_blind_discover_own_canon_known_match_test.py",
        "solver_verifier_proposal_adapters_test.py",
        1,
    )
    _reject(module, document, "the predecessor substituted for the current sentinel",
            prepush_text=predecessor_substitution,
            aggregate_texts=aggregate_texts)

    own_canon_full = _insert_before(
        prepush_text,
        'echo "prepush suites: DEVELOPMENT PUSH GATE PASS"',
        '"$PY" solver_verifier_own_canon_scalar_reference_index_integration_test.py')
    _reject(module, document, "own-canon full integration as a default entry",
            prepush_text=own_canon_full, aggregate_texts=aggregate_texts)

    g5_default = _insert_before(
        prepush_text,
        "cd prototype",
        "./scripts/scientific_milestone_suites.sh --archive-directory X "
        "--package-id Y --output Z")
    _reject(module, document, "G5 milestone execution as a default entry",
            prepush_text=g5_default, aggregate_texts=aggregate_texts)

    g4_default = _insert_before(
        prepush_text,
        "cd prototype",
        "./scripts/compatibility_archive_suites.sh")
    _reject(module, document, "G4 compatibility execution as a default entry",
            prepush_text=g4_default, aggregate_texts=aggregate_texts)

    missing_julia_body = aggregate_text.replace(
        'Base.include(@__MODULE__, joinpath(@__DIR__, "c4_test.jl"))', "", 1)
    _reject(
        module,
        document,
        "a Julia aggregate with a missing test body",
        prepush_text=prepush_text,
        aggregate_texts={aggregate_path: missing_julia_body},
    )

    merged_julia_modules = aggregate_text.replace(
        "end\n\nmodule RingRunnerContractSuite\n", "", 1)
    _reject(
        module,
        document,
        "two Julia bodies merged into one wrapper module",
        prepush_text=prepush_text,
        aggregate_texts={aggregate_path: merged_julia_modules},
    )

    extra_julia_execution = aggregate_text.replace(
        'println("development_push_scientific_kernel: ALL PASS")',
        'run(`true`)\n'
        'println("development_push_scientific_kernel: ALL PASS")',
        1,
    )
    _reject(
        module,
        document,
        "extra executable work in the Julia aggregate",
        prepush_text=prepush_text,
        aggregate_texts={aggregate_path: extra_julia_execution},
    )

    block_comment_payload = aggregate_text.replace(
        "# Run the fixed development-push Julia propositions in one shared process.",
        "#= hidden =#; run(`true`)",
        1,
    )
    _reject(
        module,
        document,
        "a same-line Julia block-comment close followed by executable work",
        prepush_text=prepush_text,
        aggregate_texts={aggregate_path: block_comment_payload},
    )

    unreviewed_line_comment = aggregate_text.replace(
        "# Each body is included in a distinct wrapper module and fails the process",
        "# unreviewed replacement comment",
        1,
    )
    _reject(
        module,
        document,
        "an unreviewed Julia aggregate line-comment change",
        prepush_text=prepush_text,
        aggregate_texts={aggregate_path: unreviewed_line_comment},
    )

    matrix_include = (
        'Base.include(@__MODULE__, joinpath(@__DIR__, '
        '"matrix_equivalence_test.jl"))')
    ring_include = (
        'Base.include(@__MODULE__, joinpath(@__DIR__, '
        '"ring_runner_v2_contract_test.jl"))')
    reordered_julia = aggregate_text.replace(matrix_include, "__MATRIX__", 1)
    reordered_julia = reordered_julia.replace(
        ring_include, matrix_include, 1).replace("__MATRIX__", ring_include, 1)
    _reject(
        module,
        document,
        "reordered Julia aggregate bodies",
        prepush_text=prepush_text,
        aggregate_texts={aggregate_path: reordered_julia},
    )

    c4_include = (
        'Base.include(@__MODULE__, joinpath(@__DIR__, "c4_test.jl"))')
    gate_include = (
        'Base.include(@__MODULE__, joinpath(@__DIR__, "gate_test.jl"))')
    duplicated_julia = aggregate_text.replace(c4_include, gate_include, 1)
    _reject(
        module,
        document,
        "a duplicated Julia aggregate body",
        prepush_text=prepush_text,
        aggregate_texts={aggregate_path: duplicated_julia},
    )

    unknown_julia = aggregate_text.replace(
        c4_include,
        'Base.include(@__MODULE__, joinpath(@__DIR__, "unknown_test.jl"))',
        1,
    )
    _reject(
        module,
        document,
        "an unknown Julia aggregate body",
        prepush_text=prepush_text,
        aggregate_texts={aggregate_path: unknown_julia},
    )

    standalone_duplicate = _insert_before(
        prepush_text,
        'echo "prepush suites: DEVELOPMENT PUSH GATE PASS"',
        '"$JULIA_BIN" --startup-file=no --history-file=no '
        '--project="$JULIA_VERIFY_PROJECT" jl/c4_test.jl')
    _reject(module, document, "a standalone plus aggregate Julia duplicate",
            prepush_text=standalone_duplicate, aggregate_texts=aggregate_texts)

    changed = copy.deepcopy(document)
    changed["entries"].append(copy.deepcopy(changed["entries"][0]))
    _reject(module, changed, "a duplicated stable entry ID",
            prepush_text=prepush_text, aggregate_texts=aggregate_texts)

    changed = copy.deepcopy(document)
    fixed = _entry(changed, "g1-common-number-field")
    fixed["planned_claim_scoped_destination"] = ["G2"]
    fixed["replacement_or_removal_blocker"] = (
        "not permitted on a current-fixed entry")
    _reject(module, changed, "a current-fixed entry with a destination",
            prepush_text=prepush_text, aggregate_texts=aggregate_texts)

    changed = copy.deepcopy(document)
    transition = _entry(changed, "g1-rung0-python-julia-differential")
    transition["replacement_or_removal_blocker"] = None
    _reject(module, changed, "a temporary transition without its blocker",
            prepush_text=prepush_text, aggregate_texts=aggregate_texts)

    changed = copy.deepcopy(document)
    transition = _entry(changed, "g1-rung0-python-julia-differential")
    transition["planned_claim_scoped_destination"] = []
    _reject(module, changed, "a temporary transition without its destination",
            prepush_text=prepush_text, aggregate_texts=aggregate_texts)

    changed = copy.deepcopy(document)
    changed["selection_semantics"]["path_selector_authority"] = True
    _reject(module, changed, "path selector authority",
            prepush_text=prepush_text, aggregate_texts=aggregate_texts)

    changed = copy.deepcopy(document)
    changed["selection_semantics"]["learned_selector_authority"] = True
    _reject(module, changed, "learned selector authority",
            prepush_text=prepush_text, aggregate_texts=aggregate_texts)

    changed = copy.deepcopy(document)
    changed["selection_semantics"][
        "scientific_classification_authority"] = True
    _reject(module, changed, "automatic scientific-classification authority",
            prepush_text=prepush_text, aggregate_texts=aggregate_texts)

    changed = copy.deepcopy(document)
    _entry(changed, "g1-julia-scientific-kernel-aggregate")[
        "composite_components"] = []
    _reject(module, changed, "a declared Julia aggregate with no body",
            prepush_text=prepush_text, aggregate_texts=aggregate_texts)

    changed = copy.deepcopy(document)
    _entry(changed, "g1-julia-scientific-kernel-aggregate")[
        "exact_proposition"] = (
            "The wrapper modules prove that no process state is shared.")
    _reject(module, changed, "an overclaimed Julia isolation proposition",
            prepush_text=prepush_text, aggregate_texts=aggregate_texts)

    changed = copy.deepcopy(document)
    components = _entry(
        changed, "g1-julia-scientific-kernel-aggregate")[
            "composite_components"]
    components[1]["component_id"] = components[0]["component_id"]
    _reject(module, changed, "a duplicated Julia component ID",
            prepush_text=prepush_text, aggregate_texts=aggregate_texts)

    changed = copy.deepcopy(document)
    components = _entry(
        changed, "g1-julia-scientific-kernel-aggregate")[
            "composite_components"]
    components[1]["target"] = components[0]["target"]
    _reject(module, changed, "a duplicated Julia component target",
            prepush_text=prepush_text, aggregate_texts=aggregate_texts)

    changed = copy.deepcopy(document)
    components = _entry(
        changed, "g1-julia-scientific-kernel-aggregate")[
            "composite_components"]
    components[3]["target"] = "jl/../jl/c4_test.jl"
    _reject(module, changed, "a non-normalized Julia component path",
            prepush_text=prepush_text, aggregate_texts=aggregate_texts)

    # The unique Julia scientific kernel is a mechanically fixed current rule.
    # Replacing it with Python requires changing validator code and therefore a
    # visible human-reviewed rule evolution; inventory prose cannot bless it.
    changed = copy.deepcopy(document)
    julia_entry = _entry(changed, "g1-julia-scientific-kernel-aggregate")
    python_substitute = '"$PY" "causal_discovery_positive_test.py"'
    julia_entry["exact_command"] = python_substitute
    julia_entry["composite_components"] = []
    old_julia_command = (
        '"$JULIA_BIN" --startup-file=no --history-file=no \\\n'
        '    --project="$JULIA_VERIFY_PROJECT" \\\n'
        '    jl/development_push_scientific_kernel.jl')
    assert prepush_text.count(old_julia_command) == 1
    substituted_shell = prepush_text.replace(
        old_julia_command, python_substitute, 1)
    _reject(module, changed, "a coordinated Julia-to-Python substitution",
            prepush_text=substituted_shell, aggregate_texts=aggregate_texts)

    changed = copy.deepcopy(document)
    _entry(changed, "g1-common-number-field")[
        "current_execution_class"] = "G2"
    _reject(module, changed, "G2 execution inside the ordinary inventory",
            prepush_text=prepush_text, aggregate_texts=aggregate_texts)

    print(
        "development_gate_entry_inventory_test: exact 51-entry ordering, "
        "14 audited transitions with blockers, four-body Julia aggregation, "
        "exact preamble/status labels, derived runner kinds, no standalone "
        "duplication or Python/Julia substitution, current source-blind "
        "known-match sentinel with no predecessor/full-own-canon/G4/G5 "
        "default, active enforcement, and no path/learned/semantic selector "
        "authority PASS")


if __name__ == "__main__":
    main()
