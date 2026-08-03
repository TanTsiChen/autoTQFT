"""Frozen byte differential for the legacy MC-4 state/assembly closure.

The hashes were frozen immediately before the version-neutral state engine
was introduced.  The fixture reconstructs the complete legacy admission,
event, state, availability, policy, conflict, normalized-spine, assembly,
release-scope, and no-write writer path.  A successor implementation may
share mechanics with this path only while every frozen canonical byte remains
unchanged.
"""

import hashlib

import atlas_assembly_test as LEGACY
import canonical_identity as CI


_EXPECTED = {
    "assembled_revision": (
        "08f4c30d20aa47817cf0477802f42c7fd4267623a89fd83f6cc6a2e70f19dde0"),
    "claim_state_fold_identity": (
        "f4644d949563326dd9a793c9bd24dd330cd059801e7854b7c691f6c356d89cbc"),
    "conflict_report": (
        "862dce33d6cdfb91c0e14ae4eb3403d442a652b3cdf880a222a7815cfa9e2056"),
    "release_scope": (
        "c8aeb8eed26c248834e869520da6e77977740087030a2d3bca4d866231995e2d"),
    "writer_proposal": (
        "3a537a28819a973242fa41a683a47d1a0341c65f962f4367f3da888711b12c32"),
}


def _sha256(value):
    return hashlib.sha256(CI.canonical_bytes(value)).hexdigest()


def main():
    result = LEGACY.main()
    documents = {
        "conflict_report": result["conflict_report"],
        "assembled_revision": result["assembled_revision"],
        "release_scope": result["release_scope"],
        "writer_proposal": result["writer_proposal"],
        "claim_state_fold_identity": result["assembled_revision"][
            "canonical_identity"]["payload"]["claim_state_fold"][
                "canonical_identity"],
    }
    observed = {name: _sha256(value) for name, value in documents.items()}
    if observed != _EXPECTED:
        raise AssertionError(
            "legacy state/assembly canonical bytes changed: %r" % observed)
    print(
        "atlas_legacy_state_assembly_differential_test: frozen claim-state, "
        "conflict, assembly, release-scope, and no-write writer bytes passed")


if __name__ == "__main__":
    main()
