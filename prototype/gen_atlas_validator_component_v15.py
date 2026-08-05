"""Atomically regenerate the proposal-only receipt-backed C7 candidate."""

import hashlib
import os
import tempfile

import atlas_validator_component_registry_v15 as COMPONENT
import canonical_identity as CI


def main():
    document = COMPONENT.expected_document()
    raw = CI.canonical_bytes(document)
    directory = os.path.dirname(COMPONENT.DEFAULT_REGISTRY)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".atlas-validator-component-v15-", suffix=".tmp",
        dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.write(b"\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, COMPONENT.DEFAULT_REGISTRY)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    print(hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
