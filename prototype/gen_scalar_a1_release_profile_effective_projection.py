"""Atomically regenerate the standalone no-authority effective binding."""

import os
import tempfile

import canonical_identity as CI
import scalar_a1_release_profile_effective_projection as EFFECTIVE


def main():
    document = EFFECTIVE.expected_document()
    EFFECTIVE.validate_document(document)
    raw = CI.canonical_bytes(document)
    directory = os.path.dirname(EFFECTIVE.DEFAULT_EFFECTIVE)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".scalar-a1-release-profile-effective-",
        suffix=".tmp", dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.write(b"\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, EFFECTIVE.DEFAULT_EFFECTIVE)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    print(document["effective_id"])


if __name__ == "__main__":
    main()
