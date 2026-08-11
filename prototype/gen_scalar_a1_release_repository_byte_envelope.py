"""Atomically regenerate the conservative scalar/A1 repository envelope."""

import os
import tempfile

import canonical_identity as CI
import scalar_a1_release_repository_byte_envelope as ENVELOPE


def main():
    document = ENVELOPE.expected_document()
    ENVELOPE.validate_document(document)
    raw = CI.canonical_bytes(document)
    directory = os.path.dirname(ENVELOPE.DEFAULT_ENVELOPE)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".scalar-a1-release-repository-byte-envelope-",
        suffix=".tmp", dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.write(b"\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, ENVELOPE.DEFAULT_ENVELOPE)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    print(document["envelope_id"])


if __name__ == "__main__":
    main()
