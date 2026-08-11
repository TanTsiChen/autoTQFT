"""Atomically regenerate the scalar/A1 category release RuntimeContract."""

import hashlib
import os
import tempfile

import atlas_runtime_contract_v11 as RUNTIME
import canonical_identity as CI


def main():
    document = RUNTIME.expected_document()
    raw = CI.canonical_bytes(document)
    directory = os.path.dirname(RUNTIME.DEFAULT_REGISTRY)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".atlas-runtime-v11-", suffix=".tmp", dir=directory)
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
