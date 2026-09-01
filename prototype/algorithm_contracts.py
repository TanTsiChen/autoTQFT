"""Structural contract for advisory algorithm proposals.

An algorithm-proposal@v1 may suggest how to attack an operational wall. It is
not a scientific verdict, a proof, or permission to change a frozen verifier.
The contract admits only the two insertion slots already authorized by the
scientific architecture: an accelerator whose output is independently replayed by
the existing exact evidence path, or an untrusted proposer whose candidates
are checked by the existing verifier.

Usage: python3 algorithm_contracts.py validate <file.json> [...]
"""
import json
import os
import re
import sys


INSERTION_SLOTS = (
    "certificate_producing_accelerator",
    "untrusted_proposer",
)
REQUIRED_CHECKS = {
    "scientific_output_equivalence",
    "certificate_replay",
    "fail_closed_miss",
}
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


def _req(condition, message):
    if not condition:
        raise ValueError("algorithm-proposal@v1: " + message)


def _text(value, where):
    _req(isinstance(value, str) and value.strip(),
         "%s must be a non-empty string" % where)


def _relative_path(value, where):
    _text(value, where)
    _req(not os.path.isabs(value), "%s must be repository-relative" % where)
    norm = os.path.normpath(value)
    _req(norm == value and norm not in (".", "..") and
         not norm.startswith(".." + os.sep),
         "%s must be a canonical repository-relative path" % where)


def _text_list(value, where, *, nonempty=True):
    _req(isinstance(value, list), "%s must be a list" % where)
    if nonempty:
        _req(value, "%s must not be empty" % where)
    for i, item in enumerate(value):
        _text(item, "%s[%d]" % (where, i))


def validate_algorithm_proposal(doc):
    _req(isinstance(doc, dict), "document must be a JSON object")
    _req(doc.get("schema") == "algorithm-proposal@v1",
         "schema must be 'algorithm-proposal@v1'")
    proposal = doc.get("proposal")
    _req(isinstance(proposal, str) and _ID.fullmatch(proposal),
         "proposal must be a portable identifier")
    _req(doc.get("verdict_scope") == "advisory",
         "verdict_scope must be the literal 'advisory'")

    wall = doc.get("wall")
    _req(isinstance(wall, dict), "wall must be an object")
    _text(wall.get("wall_id"), "wall.wall_id")
    _relative_path(wall.get("digest_artifact"), "wall.digest_artifact")
    _req(
        wall["digest_artifact"].startswith("proposals/ops/") and
        wall["digest_artifact"].endswith(".json"),
        "wall.digest_artifact must name a proposals/ops JSON artifact")
    _text(wall.get("observed_bottleneck"), "wall.observed_bottleneck")
    _text(doc.get("hypothesis"), "hypothesis")

    method = doc.get("method")
    _req(isinstance(method, dict), "method must be an object")
    _req(method.get("insertion_slot") in INSERTION_SLOTS,
         "method.insertion_slot must be one of %s" % (INSERTION_SLOTS,))
    for key in ("summary", "exact_fallback"):
        _text(method.get(key), "method." + key)
    _req(method.get("miss_semantics") == "nonterminal",
         "method.miss_semantics must be 'nonterminal'")
    _req(method.get("proposition_change") == "none",
         "method.proposition_change must be 'none'")
    _req(isinstance(method.get("new_certificate_form"), bool),
         "method.new_certificate_form must be Boolean")
    _req(isinstance(method.get("requires_rule_evolution"), bool),
         "method.requires_rule_evolution must be Boolean")
    if method["new_certificate_form"]:
        _req(method["requires_rule_evolution"],
             "a new certificate form requires rule evolution")

    certificate = doc.get("certificate")
    _req(isinstance(certificate, dict), "certificate must be an object")
    for key in ("form", "independent_checker"):
        _text(certificate.get(key), "certificate." + key)
    _req(certificate.get("terminal_authority") ==
         "existing_exact_verifier_or_replayer",
         "certificate.terminal_authority must remain the existing exact "
         "verifier or replayer")

    validation = doc.get("validation")
    _req(isinstance(validation, dict), "validation must be an object")
    for key in ("known_good_controls", "negative_controls", "frontier_cases"):
        _text_list(validation.get(key), "validation." + key)
    checks = validation.get("required_checks")
    _text_list(checks, "validation.required_checks")
    _req(REQUIRED_CHECKS.issubset(set(checks)),
         "validation.required_checks must include %s" %
         sorted(REQUIRED_CHECKS))

    falsifier = doc.get("falsifier")
    _req(isinstance(falsifier, dict), "falsifier must be an object")
    _text(falsifier.get("condition"), "falsifier.condition")
    _req(falsifier.get("action_on_trigger") == "reject_or_revise_method",
         "falsifier.action_on_trigger must be 'reject_or_revise_method'")

    resources = doc.get("resources")
    _req(isinstance(resources, dict), "resources must be an object")
    for key in ("expected_time_complexity", "expected_space_complexity",
                "thread_policy"):
        _text(resources.get(key), "resources." + key)
    _req(resources.get("pressure_profile_role") ==
         "diagnostic_not_scientific_boundary",
         "resources.pressure_profile_role must be "
         "'diagnostic_not_scientific_boundary'")

    provenance = doc.get("provenance")
    _req(isinstance(provenance, dict), "provenance must be an object")
    _text(provenance.get("trail"), "provenance.trail")
    return doc


def main(argv):
    if len(argv) < 3 or argv[1] != "validate":
        print("usage: algorithm_contracts.py validate <file.json> [...]")
        return 2
    bad = 0
    for path in argv[2:]:
        try:
            validate_algorithm_proposal(json.load(open(path)))
            print("VALID   ", path)
        except (ValueError, OSError, json.JSONDecodeError) as exc:
            print("INVALID ", path, "--", exc)
            bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
