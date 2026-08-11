"""Atomically regenerate the selected-proposal origin-support overlay."""

import hashlib
import os
import tempfile

import canonical_identity as CI
import identity_domain_registry_artifact_v19 as REGISTRY


def main():
    document = REGISTRY.expected_document()
    raw = CI.canonical_bytes(document)
    directory = os.path.dirname(REGISTRY.DEFAULT_REGISTRY)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".identity-domain-registry-v19-", suffix=".tmp",
        dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.write(b"\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, REGISTRY.DEFAULT_REGISTRY)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    print(hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
