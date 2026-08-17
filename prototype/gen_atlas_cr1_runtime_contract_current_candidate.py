"""Atomically materialize the flat-current CR-1 Runtime candidate."""

import os
import tempfile

import atlas_cr1_runtime_contract_current_candidate as RUNTIME
import canonical_identity as CI


def main():
    document = RUNTIME.expected_document()
    raw = CI.canonical_bytes(document) + b"\n"
    directory = os.path.dirname(RUNTIME.DEFAULT_REGISTRY)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".atlas-cr1-runtime-current-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, RUNTIME.DEFAULT_REGISTRY)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    print(RUNTIME._sha256(raw))


if __name__ == "__main__":
    main()
