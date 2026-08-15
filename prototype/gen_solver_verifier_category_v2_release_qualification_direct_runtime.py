"""Atomically regenerate the direct qualification Runtime candidate."""

import os
import tempfile

import canonical_identity as CI
import solver_verifier_category_v2_release_qualification_direct_runtime \
    as RUNTIME


def main():
    document = RUNTIME.expected_document()
    RUNTIME.validate_registry(document)
    raw = CI.canonical_bytes(document)
    directory = os.path.dirname(RUNTIME.DEFAULT_REGISTRY)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".scalar-a1-direct-qualification-runtime-",
        suffix=".tmp", dir=directory)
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
    print(document["runtime_id"])


if __name__ == "__main__":
    main()
