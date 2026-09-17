#!/usr/bin/env python3
"""The frozen pointed-V4 S1 calibration request (system and task prompt).

One source of the bytes both proposal hosts send: the claim-scoped standalone
tool-free runner (``pointed_bicharacter_proposer``) and the DeepSeek Harness
finite-symmetry arm (``autotqft.search.programs.finite_symmetry``).  Equal
bytes across hosts are the S1 byte-equality control (ADR 0054 D10, FR-7);
the hosts differ only in their method label (tools on or off).  This module
owns text and its digests; it has no request, validation, verdict, or writer
role.

``python -B -m autotqft.search.finite_symmetry_task`` prints the task prompt
so a launcher can pass the exact bytes as the session task.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
import json
import sys

from .pointed_quadratic import BICHARACTER as CONSTRUCTOR

TASK_ID = "T-AI-PROPOSE-V4-S1"
TASK_TITLE = "Real clean-context pointed-V4 S1 calibration proposal"
# Frozen literals of the response contract (`pointed_bicharacter_response`,
# claim-scoped); the claim-scoped control asserts they still agree.
EXPERIMENT_KEY = "v4-real-llm-first-calibration-v1"
ARM = "llm_guided"
PRODUCER_RULESET = "bounded-tool-free-v4-bicharacter-selection@v1"

_PROTOTYPE = Path(__file__).resolve().parents[2]
RESPONSE_SCHEMA_PATH = (
    _PROTOTYPE / "schemas" /
    "theory_symmetry_pointed_bicharacter_proposal_response_v1_candidate."
    "schema.json")
_SYSTEM_PROMPT_TEXT = """\
You are an untrusted experimental finite-symmetry parameter proposer. You
receive one exact bounded prompt and emit only the requested JSON document.
For the current S1 calibration, select exactly four matrix codes from the
supplied finite V4 stratum. You have no tools, feedback round, external
database answer key, prior product catalogue, or verifier result.

Do not emit N, F, or R coordinates and do not propose a fusion tensor outside
the supplied stratum. Do not claim category validity, existence, completeness,
equivalence, novelty, admission, release, or a permanent proposer role. The
repository's deterministic constructor and exact verifier decide all
mathematical outcomes after your response freezes. Output exactly the JSON
document requested by the task, with no surrounding prose.
"""


class FiniteSymmetryTaskRejected(ValueError):
    """The frozen request could not be assembled exactly."""


def _read_regular_text(path, label):
    try:
        raw = Path(path).read_bytes()
    except OSError as exc:
        raise FiniteSymmetryTaskRejected(label + " is unavailable") from exc
    try:
        return raw.decode("utf-8")
    except UnicodeError as exc:
        raise FiniteSymmetryTaskRejected(label + " is not UTF-8") from exc


def system_prompt():
    return _SYSTEM_PROMPT_TEXT


def response_schema_text():
    """The response schema bytes embedded in the task, as UTF-8 text."""
    return _read_regular_text(
        RESPONSE_SCHEMA_PATH, "symmetry proposal response schema")


def stratum_text():
    """The frozen stratum bytes embedded in the task."""
    return json.dumps(CONSTRUCTOR.stratum_document(), indent=1, sort_keys=True)


def task_prompt(task_id=TASK_ID, title=TASK_TITLE):
    """Return the complete source-blind prompt for the fixed four-slot arm."""
    if (
            type(task_id) is not str or not task_id or
            type(title) is not str or not title):
        raise FiniteSymmetryTaskRejected("proposal task identity is invalid")
    return "\n".join([
        "TASK %s: %s" % (task_id, title),
        "",
        "BOUNDED SOURCE-BLIND V4 SYMMETRY-PARAMETER EXPERIMENT",
        "Experiment key: " + EXPERIMENT_KEY,
        "Arm: " + ARM,
        "Producer ruleset: " + PRODUCER_RULESET,
        "",
        "Select exactly four proposal slots from the frozen finite stratum",
        "below. A matrix code lists m00,m01,m10,m11 for a two-by-two",
        "matrix M over F2. The deterministic downstream constructor uses",
        "R(a,b)=(-1)^(a^T M b) and the trivial associator. Repeated codes",
        "are permitted but remain repeated proposal slots in the measured",
        "denominator. Choose parameters that you hypothesize will maximize",
        "distinct complete braided-category identities per four slots.",
        "",
        "Do not emit N, F, or R coordinates. Do not claim category validity,",
        "equivalence, novelty, family coverage, or completeness. Exact",
        "external-database rows, prior product entries, and post-freeze",
        "comparison answers are unavailable. You have no tools or feedback.",
        "",
        "Frozen constructor stratum:",
        stratum_text(),
        "",
        "Response schema:",
        response_schema_text(),
        "",
        "Output exactly one JSON document and no surrounding prose.",
    ])


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def digests():
    """Digests of the frozen request parts, for manifests and controls."""
    return {
        "task_id": TASK_ID,
        "task_prompt_sha256": sha256_text(task_prompt()),
        "system_prompt_sha256": sha256_text(system_prompt()),
        "stratum_sha256": sha256_text(stratum_text()),
    }


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["--digests"]:
        sys.stdout.write(json.dumps(digests(), indent=1, sort_keys=True) + "\n")
        return 0
    if argv:
        sys.stderr.write("usage: python -B -m autotqft.search.finite_symmetry_task [--digests]\n")
        return 2
    sys.stdout.write(task_prompt())
    return 0


if __name__ == "__main__":
    sys.exit(main())
