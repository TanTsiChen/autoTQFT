"""Atomically regenerate the scalar/A1 execution-boundary candidate."""

import os
import tempfile

import scalar_a1_release_execution_boundary_manifest as BOUNDARY
import scalar_a1_release_runtime_record as RUNTIME_RECORD


def main():
    document = BOUNDARY.expected_document()
    BOUNDARY.validate_document(document)
    raw = RUNTIME_RECORD.canonical_bytes(document)
    directory = os.path.dirname(BOUNDARY.DEFAULT_MANIFEST)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".scalar-a1-release-execution-boundary-", suffix=".tmp",
        dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.write(b"\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, BOUNDARY.DEFAULT_MANIFEST)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    print(document["manifest_id"])


if __name__ == "__main__":
    main()
