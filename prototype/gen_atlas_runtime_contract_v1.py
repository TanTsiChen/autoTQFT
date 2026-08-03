"""Regenerate the exact successor RuntimeContract candidate.

Generation has no release authority.  The caller must copy the printed
semantic SHA-256 into ``atlas_runtime_contract_v1.py`` and then run the full
runtime and affected scientific differentials.
"""

import hashlib
import os
import tempfile

import atlas_runtime_contract_v1 as RUNTIME
import canonical_identity as CI


def main():
    document = RUNTIME.expected_document()
    raw = CI.canonical_bytes(document)
    directory = os.path.dirname(RUNTIME.DEFAULT_REGISTRY)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".atlas-runtime-contract-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.write(b"\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, RUNTIME.DEFAULT_REGISTRY)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    print(hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
