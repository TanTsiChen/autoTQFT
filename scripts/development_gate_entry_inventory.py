#!/usr/bin/env python3
"""Validate the active exact inventory of the ordinary development gate.

This is an inventory checker, not a changed-file selector.  It neither infers
scientific dependencies nor chooses tests.  It binds the currently scheduled
G0/G1 entry sequence and the hidden bodies of composite entries so that a
stronger, duplicated, missing, or unreviewed command fails closed when the
checker is invoked.  The ordinary push invokes this checker and its adversarial
test before the applicability policy and scientific suites.  This enforcement
grants no scientific-classification authority.  A coordinated change to this
checker, its inventory, and the shell gate is human-reviewed rule evolution,
not an automatically justified semantic substitution.
"""

import argparse
import json
import os
import re
import shlex


REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INVENTORY_PATH = os.path.join(
    REPO, "scripts", "development_gate_entry_inventory.json")
PREPUSH_PATH = os.path.join(REPO, "scripts", "prepush_suites.sh")

TOP_LEVEL_KEYS = {
    "schema", "policy_authority", "selection_semantics", "entries",
    "claim_scoped_selectors",
}
SELECTION_SEMANTICS = {
    "inventory_is_static": True,
    "gate_enforcement": "active_ordinary_prepush",
    "path_selector_authority": False,
    "learned_selector_authority": False,
    "scientific_classification_authority": False,
    "coordinated_inventory_shell_change": "human_reviewed_rule_evolution",
    "unknown_entry_action": "fail_closed",
    "ordinary_push_layers": ["G0", "G1"],
}
ENTRY_KEYS = {
    "entry_id",
    "shell_group",
    "working_directory",
    "exact_command",
    "current_execution_class",
    "exact_proposition",
    "owner",
    "composite_components",
}
COMPONENT_KEYS = {"component_id", "target", "exact_proposition"}
CLAIM_SCOPED_SELECTOR_KEYS = {
    "selector_id", "gates", "working_directory", "exact_command",
    "exact_proposition", "owner",
}
ENTRY_ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LOOP_ITEM_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_./-]*\.py$")
SUITE_ECHO_RE = re.compile(r'^echo "suite: ([A-Za-z0-9_./:(), -]+)"$')
ALLOWED_CLASSES = {"G0", "G1"}
ALLOWED_OWNERS = {"production", "qualification", "compatibility"}
ALLOWED_SHELL_GROUPS = {"direct", "prototype_python_loop"}
ALLOWED_DESTINATIONS = {"G2", "G3", "G4", "G5", "G6"}

PYTHON_BOUNDARY = 'PY="${AUTOTQFT_PYTHON:-python3}"'
EXECUTABLE_PREAMBLE = [
    "set -e",
    'cd "$(dirname "$0")/.."',
    "git_local_env_vars=$(git rev-parse --local-env-vars 2>/dev/null || true)",
    "for git_local_env_var in $git_local_env_vars; do",
    'unset "$git_local_env_var"',
    "done",
    "[ -f .autotqft/env.local ] && . .autotqft/env.local",
    'export PYTHONPATH="$(pwd)/prototype"',
    PYTHON_BOUNDARY,
]
TERMINAL_PASS = 'echo "prepush suites: DEVELOPMENT PUSH GATE PASS"'
TERMINAL_NONCLAIM = (
    'echo "nonclaim: no scientific milestone, immutable release, '
    'external-union, genesis, writer, or product authority"')
STATUS_LABEL_OVERRIDES = {
    './scripts/test_privacy_scan.sh': "privacy self-test",
    './scripts/privacy_scan.sh incremental': (
        "privacy scan (incremental, verified frontier)"),
    '"$PY" scripts/hooks/prepush_gate_test.py': (
        "scripts/hooks/prepush_gate_test.py"),
    '"$PY" matrix_equivalence_test.py': (
        "matrix_equivalence_test.py (structural)"),
}
JULIA_AGGREGATE_ENTRY_ID = "g1-julia-scientific-kernel-aggregate"
JULIA_AGGREGATE_COMMAND = (
    '"$JULIA_BIN" --startup-file=no --history-file=no '
    '--project="$JULIA_VERIFY_PROJECT" '
    'jl/development_push_scientific_kernel.jl')
JULIA_AGGREGATE_PROPOSITION = (
    "One shared Julia process executes the four fixed exact-kernel bodies in "
    "distinct wrapper modules; the aggregate creates no shared verdict object, "
    "while Julia/package startup and runtime state are shared and wrapper "
    "modules do not prove process isolation.")
JULIA_AGGREGATE_COMPONENTS = (
    ("julia-matrix-equivalence-battery",
     "jl/matrix_equivalence_test.jl", "MatrixEquivalenceSuite"),
    ("julia-ring-runner-v2-contract",
     "jl/ring_runner_v2_contract_test.jl", "RingRunnerContractSuite"),
    ("julia-based-ring-gate", "jl/gate_test.jl", "BasedRingGateSuite"),
    ("julia-c4-completeness", "jl/c4_test.jl", "C4CompletenessSuite"),
)
JULIA_AGGREGATE_SOURCE_LINES = (
    "#!/usr/bin/env julia",
    "",
    "# Run the fixed development-push Julia propositions in one shared process.",
    "# Each body is included in a distinct wrapper module and fails the process",
    "# normally. The aggregate creates no shared verdict object. Julia/package",
    "# startup and runtime state are shared; wrapper modules do not prove process",
    "# isolation.",
    "",
    "module MatrixEquivalenceSuite",
    'Base.include(@__MODULE__, joinpath(@__DIR__, "matrix_equivalence_test.jl"))',
    "end",
    "",
    "module RingRunnerContractSuite",
    ('Base.include(@__MODULE__, joinpath(@__DIR__, '
     '"ring_runner_v2_contract_test.jl"))'),
    "end",
    "",
    "module BasedRingGateSuite",
    'Base.include(@__MODULE__, joinpath(@__DIR__, "gate_test.jl"))',
    "end",
    "",
    "module C4CompletenessSuite",
    'Base.include(@__MODULE__, joinpath(@__DIR__, "c4_test.jl"))',
    "end",
    "",
    'println("development_push_scientific_kernel: ALL PASS")',
)


def load_inventory(path=INVENTORY_PATH):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def _nonempty_string(value):
    return isinstance(value, str) and bool(value.strip())


def _normalized_relative_path(value, label):
    if not _nonempty_string(value) or os.path.isabs(value):
        raise ValueError(label + " must be one nonempty repository-relative path")
    if "\\" in value or os.path.normpath(value) != value or value.startswith("../"):
        raise ValueError(label + " must be a normalized portable path")
    return value


def _repo_target(working_directory, target):
    relative = target if working_directory == "." else os.path.join(
        working_directory, target)
    return os.path.normpath(relative).replace(os.sep, "/")


def _command_target(command):
    try:
        words = shlex.split(command)
    except ValueError as exc:
        raise ValueError("development-gate command is not valid shell words") from exc
    candidates = [
        word for word in words
        if word.endswith((".py", ".sh", ".jl"))
    ]
    if len(candidates) != 1:
        raise ValueError(
            "development-gate command must name exactly one script target: "
            + command)
    return candidates[0]


def _runner_kind(command):
    """Derive the interpreter kind; inventory prose cannot relabel it."""

    try:
        words = shlex.split(command)
    except ValueError as exc:
        raise ValueError("development-gate command is not valid shell words") from exc
    target = _command_target(command)
    if words and words[0] == "$PY" and target.endswith(".py"):
        return "python"
    if words and words[0] == "$JULIA_BIN" and target.endswith(".jl"):
        return "julia"
    if (words and words[0].startswith("./scripts/") and
            words[0] == target and target.endswith(".sh")):
        return "shell"
    raise ValueError(
        "development-gate interpreter and script target disagree: " + command)


def _status_label(command):
    if command in STATUS_LABEL_OVERRIDES:
        return STATUS_LABEL_OVERRIDES[command]
    return os.path.basename(_command_target(command))


def _read_command(lines, index):
    pieces = []
    while index < len(lines):
        piece = lines[index].strip()
        continued = piece.endswith("\\")
        if continued:
            piece = piece[:-1].rstrip()
        pieces.append(piece)
        index += 1
        if not continued:
            break
    if not pieces or pieces[-1].endswith("\\"):
        raise ValueError("development-gate command has an unterminated continuation")
    return " ".join(pieces), index


def extract_shell_entries(prepush_text):
    """Return the exact ordered logical invocations from the fixed shell gate."""

    lines = prepush_text.splitlines()
    if not lines or lines[0] != "#!/bin/sh":
        raise ValueError("development gate shell interpreter changed")
    executable_preamble = []
    start = None
    for index, line in enumerate(lines):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        executable_preamble.append(stripped)
        if stripped == PYTHON_BOUNDARY:
            start = index + 1
            break
    if start is None:
        raise ValueError("development gate has no configured Python boundary")
    if executable_preamble != EXECUTABLE_PREAMBLE:
        raise ValueError(
            "development-gate executable preamble changed or gained work")

    entries = []
    working_directory = "."
    index = start
    saw_terminal = False
    saw_nonclaim = False
    pending_status = None
    while index < len(lines):
        stripped = lines[index].strip()
        if stripped == TERMINAL_PASS:
            if saw_terminal or pending_status is not None:
                raise ValueError("development gate has an invalid terminal PASS")
            saw_terminal = True
            index += 1
            continue
        if stripped == TERMINAL_NONCLAIM:
            if not saw_terminal or saw_nonclaim or pending_status is not None:
                raise ValueError("development gate has an invalid terminal nonclaim")
            saw_nonclaim = True
            index += 1
            continue
        if not stripped or stripped.startswith("#"):
            index += 1
            continue
        if stripped.startswith("echo "):
            match = SUITE_ECHO_RE.fullmatch(stripped)
            if saw_terminal or pending_status is not None or match is None:
                raise ValueError("development-gate status label changed")
            pending_status = match.group(1)
            index += 1
            continue
        if saw_terminal:
            raise ValueError(
                "development gate launches work after its terminal PASS boundary")
        if stripped == "cd prototype":
            if working_directory != "." or pending_status is not None:
                raise ValueError("development gate changes working directory repeatedly")
            working_directory = "prototype"
            index += 1
            continue
        if stripped.startswith("for t in "):
            if working_directory != "prototype" or pending_status is not None:
                raise ValueError("prototype Python aggregate has the wrong working directory")
            declaration, index = _read_command(lines, index)
            if not declaration.startswith("for t in ") or not declaration.endswith("; do"):
                raise ValueError("development gate has an unsupported shell loop")
            item_text = declaration[len("for t in "):-len("; do")].strip()
            items = item_text.split()
            if not items or any(
                    not LOOP_ITEM_RE.fullmatch(item) or
                    os.path.normpath(item) != item or item.startswith("../")
                    for item in items):
                raise ValueError("prototype Python aggregate has an invalid component list")
            if len(items) != len(set(items)):
                raise ValueError("prototype Python aggregate repeats a component")
            body = []
            while index < len(lines) and lines[index].strip() != "done":
                if lines[index].strip():
                    body.append(lines[index].strip())
                index += 1
            if index == len(lines):
                raise ValueError("prototype Python aggregate is missing done")
            if body != ['echo "suite: $t"', '"$PY" "$t"']:
                raise ValueError("prototype Python aggregate body changed")
            index += 1
            entries.extend({
                "shell_group": "prototype_python_loop",
                "working_directory": "prototype",
                "exact_command": '"$PY" "' + item + '"',
                "runner_kind": "python",
                "status_label": "$t",
            } for item in items)
            continue
        if stripped.startswith(('"$PY" ', '"$JULIA_BIN" ', "./scripts/")):
            command, index = _read_command(lines, index)
            if pending_status != _status_label(command):
                raise ValueError(
                    "development-gate status label does not name its command")
            entries.append({
                "shell_group": "direct",
                "working_directory": working_directory,
                "exact_command": command,
                "runner_kind": _runner_kind(command),
                "status_label": pending_status,
            })
            pending_status = None
            continue
        raise ValueError(
            "unrecognized executable statement in development gate: " + stripped)
    if not saw_terminal or not saw_nonclaim:
        raise ValueError("development gate has no exact terminal PASS/nonclaim boundary")
    if pending_status is not None:
        raise ValueError("development gate has a status label without a command")
    if not entries:
        raise ValueError("development gate entry list is empty")
    return entries


def _validate_component(component, *, seen_ids, seen_targets):
    if not isinstance(component, dict) or set(component) != COMPONENT_KEYS:
        raise ValueError("composite component has an unexpected shape")
    component_id = component["component_id"]
    if not _nonempty_string(component_id) or not ENTRY_ID_RE.fullmatch(component_id):
        raise ValueError("composite component ID is not stable kebab-case")
    if component_id in seen_ids:
        raise ValueError("development-gate stable ID is duplicated: " + component_id)
    seen_ids.add(component_id)
    target = _normalized_relative_path(
        component["target"], "composite component target")
    if not target.endswith(".jl"):
        raise ValueError("composite component target must be a Julia test body")
    if target in seen_targets:
        raise ValueError("composite component target is duplicated: " + target)
    seen_targets.add(target)
    if not _nonempty_string(component["exact_proposition"]):
        raise ValueError("composite component needs one exact proposition")


def _validate_inventory_shape(document):
    if not isinstance(document, dict) or set(document) != TOP_LEVEL_KEYS:
        raise ValueError("development-gate inventory has an unexpected top-level shape")
    if document["schema"] != "development-gate-entry-inventory@v2":
        raise ValueError("development-gate inventory schema changed")
    if document["policy_authority"] != (
            "docs/decisions/0044-claim-scoped-validation-gates-and-artifact-lifecycle.md"):
        raise ValueError("development-gate inventory policy authority changed")
    if document["selection_semantics"] != SELECTION_SEMANTICS:
        raise ValueError(
            "development-gate inventory selection or enforcement semantics changed")
    entries = document["entries"]
    if not isinstance(entries, list) or not entries:
        raise ValueError("development-gate inventory must contain entries")
    selectors = document["claim_scoped_selectors"]
    if not isinstance(selectors, list):
        raise ValueError("claim-scoped selector inventory must be a list")

    seen_ids = set()
    seen_commands = set()
    composite_target_ids = set()
    normalized = []
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != ENTRY_KEYS:
            raise ValueError("development-gate entry has an unexpected shape")
        entry_id = entry["entry_id"]
        if not _nonempty_string(entry_id) or not ENTRY_ID_RE.fullmatch(entry_id):
            raise ValueError("development-gate entry ID is not stable kebab-case")
        if entry_id in seen_ids:
            raise ValueError("development-gate stable ID is duplicated: " + entry_id)
        seen_ids.add(entry_id)
        if entry["shell_group"] not in ALLOWED_SHELL_GROUPS:
            raise ValueError("development-gate shell group changed")
        if entry["working_directory"] not in {".", "prototype"}:
            raise ValueError("development-gate working directory changed")
        command = entry["exact_command"]
        if not _nonempty_string(command) or "\n" in command:
            raise ValueError("development-gate exact command is invalid")
        command_key = (
            entry["working_directory"], entry["shell_group"], command)
        if command_key in seen_commands:
            raise ValueError("development-gate exact command is duplicated")
        seen_commands.add(command_key)
        if entry["current_execution_class"] not in ALLOWED_CLASSES:
            raise ValueError("ordinary development gate may contain only G0/G1")
        if not _nonempty_string(entry["exact_proposition"]):
            raise ValueError("development-gate entry needs one exact proposition")
        if entry["owner"] not in ALLOWED_OWNERS:
            raise ValueError("development-gate entry owner is invalid")
        components = entry["composite_components"]
        if not isinstance(components, list):
            raise ValueError("composite component list must be explicit")
        target = _command_target(command)
        runner_kind = _runner_kind(command)
        if components:
            if not target.endswith(".jl"):
                raise ValueError("only a Julia aggregate may contain components")
            local_targets = set()
            for component in components:
                _validate_component(
                    component, seen_ids=seen_ids, seen_targets=local_targets)
                repo_target = _repo_target(
                    entry["working_directory"], component["target"])
                if repo_target in composite_target_ids:
                    raise ValueError(
                        "Julia component target appears in multiple aggregates")
                composite_target_ids.add(repo_target)
        elif target.endswith("development_push_scientific_kernel.jl"):
            raise ValueError("Julia scientific-kernel aggregate has no declared body")

        normalized.append({
            "shell_group": entry["shell_group"],
            "working_directory": entry["working_directory"],
            "exact_command": command,
            "runner_kind": runner_kind,
            "status_label": (
                "$t" if entry["shell_group"] == "prototype_python_loop"
                else _status_label(command)),
        })

    julia_entries = [
        entry for entry in entries
        if _runner_kind(entry["exact_command"]) == "julia"
    ]
    if len(julia_entries) != 1:
        raise ValueError(
            "development gate must retain its one reviewed Julia aggregate")
    aggregate = julia_entries[0]
    if (aggregate["entry_id"] != JULIA_AGGREGATE_ENTRY_ID or
            aggregate["working_directory"] != "prototype" or
            aggregate["shell_group"] != "direct" or
            aggregate["exact_command"] != JULIA_AGGREGATE_COMMAND or
            aggregate["exact_proposition"] != JULIA_AGGREGATE_PROPOSITION):
        raise ValueError("development-gate Julia aggregate identity changed")
    observed_components = tuple(
        (component["component_id"], component["target"])
        for component in aggregate["composite_components"])
    expected_components = tuple(
        (component_id, target)
        for component_id, target, _module_name in JULIA_AGGREGATE_COMPONENTS)
    if observed_components != expected_components:
        raise ValueError(
            "development-gate Julia aggregate component set changed")

    normalized_selectors = []
    for selector in selectors:
        if (
                not isinstance(selector, dict) or
                set(selector) != CLAIM_SCOPED_SELECTOR_KEYS):
            raise ValueError("claim-scoped selector has an unexpected shape")
        selector_id = selector["selector_id"]
        if (
                not _nonempty_string(selector_id) or
                not ENTRY_ID_RE.fullmatch(selector_id) or
                selector_id in seen_ids):
            raise ValueError("claim-scoped selector ID is invalid or duplicated")
        seen_ids.add(selector_id)
        gates = selector["gates"]
        if (
                not isinstance(gates, list) or not gates or
                len(gates) != len(set(gates)) or
                any(gate not in ALLOWED_DESTINATIONS for gate in gates)):
            raise ValueError("claim-scoped selector gates are invalid")
        if selector["working_directory"] not in {".", "prototype"}:
            raise ValueError("claim-scoped selector working directory changed")
        command = selector["exact_command"]
        if not _nonempty_string(command) or "\n" in command:
            raise ValueError("claim-scoped selector command is invalid")
        command_key = (selector["working_directory"], "direct", command)
        if command_key in seen_commands:
            raise ValueError("claim-scoped selector command is duplicated")
        seen_commands.add(command_key)
        _runner_kind(command)
        if not _nonempty_string(selector["exact_proposition"]):
            raise ValueError("claim-scoped selector needs one exact proposition")
        if selector["owner"] not in ALLOWED_OWNERS:
            raise ValueError("claim-scoped selector owner is invalid")
        normalized_selectors.append(selector)
    return entries, normalized, composite_target_ids, normalized_selectors


def _aggregate_source(repo, repo_target, aggregate_texts):
    if aggregate_texts is not None and repo_target in aggregate_texts:
        return aggregate_texts[repo_target]
    full_path = os.path.realpath(os.path.join(repo, repo_target))
    try:
        inside = os.path.commonpath(
            [os.path.realpath(repo), full_path]) == os.path.realpath(repo)
    except ValueError:
        inside = False
    if not inside or not os.path.isfile(full_path):
        raise ValueError("Julia aggregate is missing: " + repo_target)
    with open(full_path, encoding="utf-8") as handle:
        return handle.read()


def _validate_declared_files(entries, repo, selectors):
    targets = []
    for entry in entries:
        targets.append(_repo_target(
            entry["working_directory"], _command_target(entry["exact_command"])))
        targets.extend(
            _repo_target(entry["working_directory"], component["target"])
            for component in entry["composite_components"])
    targets.extend(
        _repo_target(
            selector["working_directory"],
            _command_target(selector["exact_command"]))
        for selector in selectors)
    for target in targets:
        full_path = os.path.realpath(os.path.join(repo, target))
        try:
            inside = os.path.commonpath(
                [os.path.realpath(repo), full_path]) == os.path.realpath(repo)
        except ValueError:
            inside = False
        if not inside or not os.path.isfile(full_path):
            raise ValueError(
                "development-gate inventory target is missing: " + target)


def _validate_composites(entries, *, repo, aggregate_texts):
    declared_component_targets = set()
    for entry in entries:
        components = entry["composite_components"]
        if not components:
            continue
        aggregate_target = _repo_target(
            entry["working_directory"], _command_target(entry["exact_command"]))
        text = _aggregate_source(repo, aggregate_target, aggregate_texts)
        observed = tuple(text.splitlines())
        if any("#=" in line or "=#" in line for line in observed):
            raise ValueError(
                "Julia aggregate may not contain block-comment delimiters: "
                + aggregate_target)
        if observed != JULIA_AGGREGATE_SOURCE_LINES:
            raise ValueError(
                "Julia aggregate reviewed source, wrapper, or comments changed: "
                + aggregate_target)
        declared_component_targets.update(
            _repo_target(entry["working_directory"], component["target"])
            for component in components)
    return declared_component_targets


def _reject_standalone_component_duplicates(shell_entries, component_targets):
    observed_targets = []
    for entry in shell_entries:
        target = _repo_target(
            entry["working_directory"], _command_target(entry["exact_command"]))
        observed_targets.append(target)
    duplicates = sorted(set(observed_targets) & component_targets)
    if duplicates:
        raise ValueError(
            "Julia aggregate component is also launched standalone: "
            + ", ".join(duplicates))


def validate_inventory(
        document, *, repo=REPO, prepush_text=None, aggregate_texts=None):
    """Validate inventory shape and exact equality with the current shell gate."""

    entries, expected_shell, _, selectors = _validate_inventory_shape(document)
    _validate_declared_files(entries, repo, selectors)
    if prepush_text is None:
        with open(os.path.join(repo, "scripts", "prepush_suites.sh"),
                  encoding="utf-8") as handle:
            prepush_text = handle.read()
    observed_shell = extract_shell_entries(prepush_text)
    component_targets = _validate_composites(
        entries, repo=repo, aggregate_texts=aggregate_texts)
    _reject_standalone_component_duplicates(observed_shell, component_targets)

    if observed_shell != expected_shell:
        common = min(len(observed_shell), len(expected_shell))
        mismatch = next((
            index for index in range(common)
            if observed_shell[index] != expected_shell[index]), common)
        observed = observed_shell[mismatch] if mismatch < len(observed_shell) else None
        expected = expected_shell[mismatch] if mismatch < len(expected_shell) else None
        raise ValueError(
            "development-gate shell inventory differs at logical entry %d; "
            "expected=%r observed=%r" % (mismatch + 1, expected, observed))

    component_count = sum(
        len(entry["composite_components"]) for entry in entries)
    runner_kind_counts = {
        kind: sum(
            _runner_kind(entry["exact_command"]) == kind for entry in entries)
        for kind in ("python", "shell", "julia")
    }
    return {
        "entry_count": len(entries),
        "claim_scoped_selector_count": len(selectors),
        "composite_component_count": component_count,
        "runner_kind_counts": runner_kind_counts,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="validate the static ordinary-development-gate inventory")
    parser.add_argument(
        "--check", action="store_true",
        help="accepted for explicit check-mode readability")
    parser.parse_args(argv)
    counts = validate_inventory(load_inventory())
    print(
        "development_gate_entry_inventory: PASS "
        "(%d exact G0/G1 entries; zero temporary transitions by schema; "
        "%d retained claim-scoped selectors; "
        "%d Julia aggregate components; active ordinary-push enforcement; "
        "no selector or "
        "scientific-classification authority)" % (
            counts["entry_count"],
            counts["claim_scoped_selector_count"],
            counts["composite_component_count"],
        ))


if __name__ == "__main__":
    main()
