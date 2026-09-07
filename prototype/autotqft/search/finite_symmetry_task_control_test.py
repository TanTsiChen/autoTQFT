#!/usr/bin/env python3
"""S1 byte-equality control (ADR 0054 D10, FR-7).

The standalone tool-free runner and the dsh finite-symmetry arm must send
the same task and stratum bytes; only the method label differs.  The pinned
digests freeze the request text: a change to the frozen S1 request is a
reviewed change of this control, never a silent drift.
"""

from __future__ import annotations

import hashlib
import sys

from autotqft import dshworker as WORKER
from autotqft.search import finite_symmetry_task as TASK
from autotqft.search import pointed_bicharacter_proposer as PROPOSER
from autotqft.search import pointed_bicharacter_response as RESPONSE

PINNED_TASK_PROMPT_SHA256 = "7e87d1d1934d5fdff5bd76a00dbd3aa97e3611bcd9bfca81f5363e5194cd515a"
PINNED_SYSTEM_PROMPT_SHA256 = "916793fce4bcc5f3f2d82046f3a956e3877b0ac4bd7e65282b5dd1bc3e8479a2"


def _sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main():
    standalone_task = PROPOSER.task_prompt()
    standalone_system = PROPOSER.system_prompt()
    assert _sha(standalone_task) == PINNED_TASK_PROMPT_SHA256, "standalone S1 task prompt drifted"
    assert _sha(standalone_system) == PINNED_SYSTEM_PROMPT_SHA256, "standalone S1 system prompt drifted"
    assert (TASK.EXPERIMENT_KEY, TASK.ARM, TASK.PRODUCER_RULESET) == (
        RESPONSE.EXPERIMENT_KEY, RESPONSE.ARM, RESPONSE.PRODUCER_RULESET), "frozen response literals diverged"
    served = WORKER.Worker("", "finite-symmetry").dispatch("finite-symmetry.task", {})
    assert served["task_prompt"] == standalone_task, "dsh arm task prompt differs from the standalone runner"
    assert served["task_prompt_sha256"] == PINNED_TASK_PROMPT_SHA256
    assert TASK.stratum_text() in standalone_task and served["stratum_sha256"] == _sha(TASK.stratum_text())
    assert TASK.system_prompt() == standalone_system
    try:
        PROPOSER.task_prompt(task_id="")
    except PROPOSER.PointedBicharacterProposerRejected:
        pass
    else:
        raise AssertionError("invalid task identity accepted")
    print("finite_symmetry_task_control_test: standalone and dsh S1 task/stratum bytes equal and pinned "
          "(task %s, stratum %s)" % (PINNED_TASK_PROMPT_SHA256[:12], served["stratum_sha256"][:12]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
