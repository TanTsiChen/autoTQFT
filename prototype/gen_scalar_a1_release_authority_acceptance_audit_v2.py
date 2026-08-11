"""Atomically regenerate the direct authority-acceptance v2 inventory."""

import os
import tempfile

import canonical_identity as CI
import scalar_a1_release_authority_acceptance_audit_v2 as AUDIT


def main():
    document = AUDIT.expected_document()
    raw = CI.canonical_bytes(document)
    directory = os.path.dirname(AUDIT.DEFAULT_AUDIT)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".scalar-a1-release-authority-acceptance-v2-",
        suffix=".tmp", dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.write(b"\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, AUDIT.DEFAULT_AUDIT)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    print(document["audit_id"])


if __name__ == "__main__":
    main()
