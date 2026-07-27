"""Strict contract for one constrained main-agent action.

A ``main-agent-action@v1`` does not create an executable command.  It selects
exactly one action already exposed by the deterministic kernel in a
content-bound ``main-agent-state@v1`` view.  The kernel independently checks
the state digest, action fingerprint, registered profile/capabilities,
campaign identity, source firewall, and ordinary task readiness before
execution.  Scientific verdicts and canonical writes remain downstream
mechanical postconditions.

Usage: python3 main_agent_contracts.py validate <file.json> [...]
"""
import json
import os
import re
import sys


SELECTION_SOURCES = ("main_agent", "deterministic_fifo_fallback")
EXECUTION_MODES = ("mechanical", "registered_worker")
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def _req(condition, message):
    if not condition:
        raise ValueError("main-agent-action@v1: " + message)


def _exact_keys(value, keys, where):
    _req(isinstance(value, dict), "%s must be an object" % where)
    expected = set(keys)
    actual = set(value)
    _req(
        actual == expected,
        "%s keys must be exactly %s (got extra=%s missing=%s)" %
        (where, sorted(expected), sorted(actual - expected),
         sorted(expected - actual)),
    )


def _text(value, where):
    _req(isinstance(value, str) and value.strip(),
         "%s must be a non-empty string" % where)


def _identifier(value, where):
    _req(isinstance(value, str) and _ID.fullmatch(value),
         "%s must be a portable identifier" % where)


def _sha256(value, where):
    _req(isinstance(value, str) and _SHA256.fullmatch(value),
         "%s must be a lowercase SHA-256 digest" % where)


def _relative_path(value, where):
    _text(value, where)
    _req("\\" not in value and not os.path.isabs(value),
         "%s must be a POSIX repository-relative path" % where)
    normalized = os.path.normpath(value).replace(os.sep, "/")
    _req(
        normalized == value and value not in (".", "..") and
        not value.startswith("../"),
        "%s must be a canonical repository-relative path" % where,
    )


def _text_list(value, where):
    _req(isinstance(value, list) and value,
         "%s must be a non-empty list" % where)
    for index, item in enumerate(value):
        _text(item, "%s[%d]" % (where, index))


def validate_main_agent_action(doc):
    _exact_keys(
        doc,
        (
            "schema", "decision", "selection_source", "state",
            "nomination", "rationale", "authority",
        ),
        "document",
    )
    _req(doc["schema"] == "main-agent-action@v1",
         "schema must be 'main-agent-action@v1'")
    _identifier(doc["decision"], "decision")
    _req(
        doc["selection_source"] in SELECTION_SOURCES,
        "selection_source must be one of %s" % (SELECTION_SOURCES,),
    )

    state = doc["state"]
    _exact_keys(state, ("artifact", "sha256"), "state")
    _relative_path(state["artifact"], "state.artifact")
    _req(
        state["artifact"].startswith("proposals/control/") and
        state["artifact"].endswith(".state.json"),
        "state.artifact must name a proposals/control state artifact",
    )
    _sha256(state["sha256"], "state.sha256")

    nomination = doc["nomination"]
    _exact_keys(
        nomination,
        (
            "task", "kind", "action_fingerprint", "execution_mode",
            "profile", "capability_sha256", "delegation_depth",
        ),
        "nomination",
    )
    _identifier(nomination["task"], "nomination.task")
    _identifier(nomination["kind"], "nomination.kind")
    _sha256(
        nomination["action_fingerprint"],
        "nomination.action_fingerprint",
    )
    _req(
        nomination["execution_mode"] in EXECUTION_MODES,
        "nomination.execution_mode must be one of %s" %
        (EXECUTION_MODES,),
    )
    _identifier(nomination["profile"], "nomination.profile")
    _sha256(
        nomination["capability_sha256"],
        "nomination.capability_sha256",
    )
    _req(
        isinstance(nomination["delegation_depth"], int) and
        not isinstance(nomination["delegation_depth"], bool) and
        nomination["delegation_depth"] in (0, 1),
        "nomination.delegation_depth must be 0 or 1",
    )
    if nomination["execution_mode"] == "mechanical":
        _req(
            nomination["delegation_depth"] == 0,
            "mechanical execution cannot delegate",
        )
    else:
        _req(
            nomination["delegation_depth"] == 1,
            "a registered worker is exactly one delegation level",
        )

    rationale = doc["rationale"]
    _exact_keys(
        rationale,
        (
            "objective", "evidence", "expected_progress",
            "open_obligations",
        ),
        "rationale",
    )
    _text(rationale["objective"], "rationale.objective")
    _text_list(rationale["evidence"], "rationale.evidence")
    _text(rationale["expected_progress"], "rationale.expected_progress")
    _text(rationale["open_obligations"], "rationale.open_obligations")

    authority = doc["authority"]
    _exact_keys(
        authority,
        (
            "scientific_verdict", "agent_direct_canonical_write",
            "rule_evolution", "source_firewall",
            "admission_authority",
        ),
        "authority",
    )
    _req(authority["scientific_verdict"] is False,
         "scientific_verdict must be false")
    _req(authority["agent_direct_canonical_write"] is False,
         "agent_direct_canonical_write must be false")
    _req(authority["rule_evolution"] is False,
         "rule_evolution must be false")
    _req(
        authority["source_firewall"] == "kernel_rechecked",
        "source_firewall must be 'kernel_rechecked'",
    )
    _req(
        authority["admission_authority"] ==
        "mechanical_postconditions_only",
        "admission_authority must be 'mechanical_postconditions_only'",
    )
    return doc


def main(argv):
    if len(argv) < 3 or argv[1] != "validate":
        print("usage: main_agent_contracts.py validate <file.json> [...]")
        return 2
    bad = 0
    for path in argv[2:]:
        try:
            validate_main_agent_action(json.load(open(path)))
            print("VALID   ", path)
        except (ValueError, OSError, json.JSONDecodeError) as exc:
            print("INVALID ", path, "--", exc)
            bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
