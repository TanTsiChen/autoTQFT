"""Atomically persist the independent positive-authority replay receipt."""

import json
import os
import tempfile

import scalar_a1_release_authority_positive_inventory_independent as REPLAY


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
INPUT = os.path.join(
    HERE, "scalar_a1_release_authority_acceptance_audit_v2_candidate.json")
OUTPUT = os.path.join(
    HERE,
    "scalar_a1_release_authority_positive_independent_replay_v1_candidate."
    "json")


def _canonical(value):
    return json.dumps(
        value, ensure_ascii=True, sort_keys=True,
        separators=(",", ":")).encode("utf-8")


def main():
    raw = open(INPUT, "rb").read()
    document = REPLAY.build_receipt(raw, repo=REPO)
    encoded = _canonical(document)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".scalar-a1-authority-positive-independent-replay-",
        suffix=".tmp", dir=HERE)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(encoded)
            handle.write(b"\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, OUTPUT)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    print(document["receipt_id"])


if __name__ == "__main__":
    main()
