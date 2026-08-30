#!/usr/bin/env python3
"""Validate the vendor-neutral G0--G6 gate-applicability contract.

This checker validates routing policy only. It neither selects scientific
dependencies nor executes a stronger gate, and a pass grants no scientific
authority.
"""

import argparse
import json
import os

import development_gate_entry_inventory as DEVELOPMENT_INVENTORY


REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POLICY_PATH = os.path.join(REPO, "scripts", "validation_gate_policy.json")
PREPUSH_PATH = os.path.join(REPO, "scripts", "prepush_suites.sh")

CURRENT_DEVELOPMENT_SENTINEL = (
    "autotqft/evidence/finite_symmetry_test.py")
PREDECESSOR_DEVELOPMENT_SENTINEL = (
    "source_blind_discover_own_canon_known_match_test.py")
PREDECESSOR_PROPOSAL_ADAPTER = "solver_verifier_proposal_adapters_test.py"
FULL_OWN_CANON_INTEGRATION = (
    "solver_verifier_own_canon_scalar_reference_index_integration_test.py")

TOP_LEVEL_KEYS = {"schema", "policy_authority", "selection_policy", "gates"}
GATE_KEYS = {
    "gate_id",
    "layers",
    "trigger",
    "phase",
    "execution_status",
    "entrypoint",
    "automatic_on_development_push",
    "requires_explicit_scope_declaration",
    "authority_ceiling",
    "run_when",
    "do_not_run_when",
    "nonclaims",
}
SELECTION_POLICY = {
    "semantic_declaration_required": True,
    "path_mapping_authority": False,
    "learned_selector_authority": False,
    "unknown_change_action": "fail_closed_for_explicit_dependency_review",
    "unknown_change_may_skip_focused_validation": False,
    "unreleased_compatibility_default": False,
    "resource_stop_scientific_verdict": False,
}
EXPECTED_GATES = {
    "development_push": {
        "layers": ("G0", "G1"),
        "trigger": "every_supported_local_push",
        "phase": "before_push",
        "execution_status": "fixed_active",
        "entrypoint": "scripts/prepush_suites.sh",
        "automatic_on_development_push": True,
        "requires_explicit_scope_declaration": False,
        "authority_ceiling": "repository_integrity_and_fixed_scientific_kernel",
    },
    "affected_semantics": {
        "layers": ("G2",),
        "trigger": "declared_changed_proposition",
        "phase": "before_coherent_commit",
        "execution_status": "selected_per_change",
        "entrypoint": None,
        "automatic_on_development_push": False,
        "requires_explicit_scope_declaration": True,
        "authority_ceiling": "declared_changed_proposition_only",
    },
    "current_provenance": {
        "layers": ("G3",),
        "trigger": "explicit_current_provenance_claim",
        "phase": "before_current_provenance_claim",
        "execution_status": "selected_per_claim",
        "entrypoint": None,
        "automatic_on_development_push": False,
        "requires_explicit_scope_declaration": True,
        "authority_ceiling": "declared_current_provenance_claim_only",
    },
    "compatibility_archive": {
        "layers": ("G4",),
        "trigger": "explicit_supported_migration_or_archive_claim",
        "phase": "before_support_or_archive_claim",
        "execution_status": "selected_per_claim",
        "entrypoint": None,
        "automatic_on_development_push": False,
        "requires_explicit_scope_declaration": True,
        "authority_ceiling": "declared_supported_archive_or_migration_only",
    },
    "scientific_milestone": {
        "layers": ("G5",),
        "trigger": "explicit_scientific_milestone_closure",
        "phase": "before_named_milestone_closure",
        "execution_status": "claim_selected_active",
        "entrypoint": "scripts/scientific_milestone_suites.sh",
        "automatic_on_development_push": False,
        "requires_explicit_scope_declaration": True,
        "authority_ceiling": "declared_finite_milestone_claim_only",
    },
    "production_activation": {
        "layers": ("G6",),
        "trigger": "explicit_production_activation",
        "phase": "before_stage1_product_activation",
        "execution_status": "not_implemented",
        "entrypoint": None,
        "automatic_on_development_push": False,
        "requires_explicit_scope_declaration": True,
        "authority_ceiling": "declared_stage1_product_activation_only",
    },
}


def _nonempty_strings(value):
    return (
        isinstance(value, list)
        and bool(value)
        and all(isinstance(item, str) and item.strip() for item in value)
    )


def _repo_file(repo, relative):
    if not isinstance(relative, str) or not relative or os.path.isabs(relative):
        raise ValueError("gate entrypoint must be one nonempty repo-relative path")
    if "\\" in relative or relative != os.path.normpath(relative):
        raise ValueError("gate entrypoint is not a normalized portable path")
    candidate = os.path.realpath(os.path.join(repo, relative))
    try:
        inside = os.path.commonpath(
            [os.path.realpath(repo), candidate]) == os.path.realpath(repo)
    except ValueError:
        inside = False
    if not inside:
        raise ValueError("gate entrypoint escapes the repository")
    if not os.path.isfile(candidate) or not os.access(candidate, os.X_OK):
        raise ValueError("gate entrypoint is missing or not executable: " + relative)
    return candidate


def load_policy(path=POLICY_PATH):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def validate_policy(
        document, *, repo=REPO, prepush_text=None, inventory_document=None):
    if not isinstance(document, dict) or set(document) != TOP_LEVEL_KEYS:
        raise ValueError("validation-gate policy has an unexpected top-level shape")
    if document["schema"] != "validation-gate-applicability@v1":
        raise ValueError("validation-gate policy schema changed")
    if document["policy_authority"] != (
            "docs/decisions/0044-claim-scoped-validation-gates-and-artifact-lifecycle.md"):
        raise ValueError("validation-gate policy authority changed")
    if document["selection_policy"] != SELECTION_POLICY:
        raise ValueError(
            "validation selection policy weakened or acquired undeclared authority")

    gates = document["gates"]
    if not isinstance(gates, list) or len(gates) != len(EXPECTED_GATES):
        raise ValueError("validation-gate policy must contain exactly G0--G6 owners")
    by_id = {}
    observed_layers = []
    for gate in gates:
        if not isinstance(gate, dict) or set(gate) != GATE_KEYS:
            raise ValueError("validation gate has an unexpected shape")
        gate_id = gate["gate_id"]
        if not isinstance(gate_id, str) or not gate_id:
            raise ValueError("validation gate ID must be one nonempty string")
        if gate_id in by_id:
            raise ValueError("validation gate ID is duplicated")
        by_id[gate_id] = gate
        if not _nonempty_strings(gate["layers"]):
            raise ValueError("validation gate layers must be nonempty strings")
        if not _nonempty_strings(gate["run_when"]):
            raise ValueError("validation gate needs an explicit positive trigger explanation")
        if not _nonempty_strings(gate["do_not_run_when"]):
            raise ValueError("validation gate needs an explicit exclusion explanation")
        if not _nonempty_strings(gate["nonclaims"]):
            raise ValueError("validation gate must state its nonclaims")
        if len(gate["nonclaims"]) != len(set(gate["nonclaims"])):
            raise ValueError("validation gate nonclaims are duplicated")
        if type(gate["automatic_on_development_push"]) is not bool:
            raise ValueError("automatic-on-push must be boolean")
        if type(gate["requires_explicit_scope_declaration"]) is not bool:
            raise ValueError("explicit-scope requirement must be boolean")
        observed_layers.extend(gate["layers"])

    if set(by_id) != set(EXPECTED_GATES):
        raise ValueError("validation-gate owner set changed")
    if observed_layers != ["G0", "G1", "G2", "G3", "G4", "G5", "G6"]:
        raise ValueError("G0--G6 layers are missing, duplicated, or reordered")

    for gate_id, expected in EXPECTED_GATES.items():
        gate = by_id[gate_id]
        for field, expected_value in expected.items():
            actual = tuple(gate[field]) if field == "layers" else gate[field]
            if actual != expected_value:
                raise ValueError(
                    "%s gate changed %s applicability" % (gate_id, field))
        if gate["entrypoint"] is not None:
            _repo_file(repo, gate["entrypoint"])

    automatic = [
        gate["gate_id"] for gate in gates
        if gate["automatic_on_development_push"]
    ]
    if automatic != ["development_push"]:
        raise ValueError("only the G0/G1 development gate may run automatically")
    if by_id["scientific_milestone"]["execution_status"] != (
            "claim_selected_active"):
        raise ValueError("current scientific-milestone execution state changed")
    if by_id["production_activation"]["execution_status"] != "not_implemented":
        raise ValueError("production activation is represented as implemented")

    if prepush_text is None:
        with open(os.path.join(repo, "scripts", "prepush_suites.sh"),
                  encoding="utf-8") as handle:
            prepush_text = handle.read()
    if inventory_document is None:
        inventory_document = DEVELOPMENT_INVENTORY.load_inventory(
            os.path.join(
                repo, "scripts", "development_gate_entry_inventory.json"))
    DEVELOPMENT_INVENTORY.validate_inventory(
        inventory_document, repo=repo, prepush_text=prepush_text)

    command_lines = [
        line.strip() for line in prepush_text.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    inventory_command = (
        '"$PY" scripts/development_gate_entry_inventory.py --check')
    inventory_test_command = (
        '"$PY" scripts/development_gate_entry_inventory_test.py')
    source_inventory_command = (
        '"$PY" scripts/source_lifecycle_inventory.py --check')
    source_inventory_test_command = (
        '"$PY" scripts/source_lifecycle_inventory_test.py')
    policy_command = '"$PY" scripts/validation_gate_policy.py --check'
    policy_test_command = '"$PY" scripts/validation_gate_policy_test.py'
    privacy_command = "./scripts/test_privacy_scan.sh"
    if command_lines.count(inventory_command) != 1:
        raise ValueError(
            "development gate must execute the exact inventory once")
    if command_lines.count(inventory_test_command) != 1:
        raise ValueError(
            "development gate must execute the inventory regression once")
    if command_lines.count(source_inventory_command) != 1:
        raise ValueError(
            "development gate must execute the source lifecycle inventory once")
    if command_lines.count(source_inventory_test_command) != 1:
        raise ValueError(
            "development gate must execute the source lifecycle regression once")
    if command_lines.count(policy_command) != 1:
        raise ValueError("development gate must execute the policy validator exactly once")
    if command_lines.count(policy_test_command) != 1:
        raise ValueError("development gate must execute the policy regression exactly once")
    if command_lines.count(privacy_command) != 1:
        raise ValueError("development gate privacy self-test ownership changed")
    early_checks = [
        command_lines.index(inventory_command),
        command_lines.index(inventory_test_command),
        command_lines.index(source_inventory_command),
        command_lines.index(source_inventory_test_command),
        command_lines.index(policy_command),
        command_lines.index(policy_test_command),
        command_lines.index(privacy_command),
    ]
    if early_checks != sorted(early_checks):
        raise ValueError(
            "exact inventory and gate applicability must precede expensive suites")
    inventory_commands = [
        entry["exact_command"] for entry in inventory_document["entries"]
    ]
    current_sentinel_command = (
        '"$PY" "' + CURRENT_DEVELOPMENT_SENTINEL + '"')
    if inventory_commands.count(current_sentinel_command) != 1:
        raise ValueError(
            "ordinary gate must retain the one current complete vertical")
    if any(
            PREDECESSOR_DEVELOPMENT_SENTINEL in command
            for command in inventory_commands):
        raise ValueError(
            "predecessor development sentinel returned to ordinary pre-push")
    if any(
            PREDECESSOR_PROPOSAL_ADAPTER in command
            for command in inventory_commands):
        raise ValueError(
            "predecessor proposal adapter returned to ordinary pre-push")
    if any(
            FULL_OWN_CANON_INTEGRATION in command
            for command in inventory_commands):
        raise ValueError(
            "full own-canon integration entered ordinary pre-push")
    for gate_id in (
            "scientific_milestone", "current_provenance",
            "compatibility_archive", "production_activation"):
        entrypoint = by_id[gate_id]["entrypoint"]
        if (entrypoint is not None and
                any(entrypoint in line for line in command_lines)):
            raise ValueError(
                "development gate directly invokes stronger gate: " + gate_id)
    return by_id


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="validate the committed G0--G6 gate-applicability contract")
    parser.add_argument("--check", action="store_true",
                        help="accepted for explicit check-mode readability")
    parser.parse_args(argv)
    validate_policy(load_policy())
    print(
        "validation_gate_policy: PASS (G0--G6 owners fixed; only G0/G1 "
        "automatic; G5 claim-selected and explicit; G6 not implemented)")


if __name__ == "__main__":
    main()
