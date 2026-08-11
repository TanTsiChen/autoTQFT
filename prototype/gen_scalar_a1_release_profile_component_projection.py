"""Atomically regenerate the direct no-authority profile component."""

import os
import tempfile

import canonical_identity as CI
import scalar_a1_release_profile_component_projection as COMPONENT
import scalar_a1_release_repository_byte_envelope as REPOSITORY_ENVELOPE


def main():
    # Generation is a current-checkout operation. Downstream component metadata
    # may bind the frozen envelope cheaply, but a remint first proves that its
    # 348 named repository files still match both derivations.
    REPOSITORY_ENVELOPE.load_envelope()
    document = COMPONENT.expected_document()
    COMPONENT.validate_document(document)
    raw = CI.canonical_bytes(document)
    directory = os.path.dirname(COMPONENT.DEFAULT_COMPONENT)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".scalar-a1-release-profile-component-",
        suffix=".tmp", dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.write(b"\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, COMPONENT.DEFAULT_COMPONENT)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    print(document["component_id"])


if __name__ == "__main__":
    main()
