"""Atomically regenerate the direct scalar/A1 Runtime candidate."""

import os
import tempfile

import canonical_identity as CI
import identity_domain_registry_current_candidate as IDENTITIES
import scalar_a1_release_repository_byte_envelope as REPOSITORY_ENVELOPE
import scalar_a1_release_repository_byte_envelope_independent as INDEPENDENT
import scalar_a1_release_runtime_contract as RUNTIME
import scalar_a1_release_semantic_seed_manifest as SEMANTIC_SEED


def main():
    SEMANTIC_SEED.load_manifest()
    identity_capability = IDENTITIES.open_default_current_identity_registry()
    identity = identity_capability.document
    identity_raw = identity_capability.raw
    bound_identity, bound_identity_raw = (
        RUNTIME._load_identity_registry_binding())
    if identity != bound_identity or identity_raw != bound_identity_raw:
        raise RuntimeError(
            "flat-current identity validation differs from the Runtime binding")
    _envelope, envelope_raw = REPOSITORY_ENVELOPE.load_envelope()
    INDEPENDENT.replay(envelope_raw, repo=RUNTIME.REPO)
    document = RUNTIME.expected_document()
    RUNTIME.validate_document(document)
    raw = CI.canonical_bytes(document)
    directory = os.path.dirname(RUNTIME.DEFAULT_RUNTIME)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".scalar-a1-release-runtime-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.write(b"\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, RUNTIME.DEFAULT_RUNTIME)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    print(document["runtime_id"])


if __name__ == "__main__":
    main()
