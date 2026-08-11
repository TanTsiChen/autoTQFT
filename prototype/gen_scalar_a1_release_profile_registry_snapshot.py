"""Atomically regenerate the authority-free scalar/A1 profile snapshot."""

import hashlib
import os
import tempfile

import canonical_identity as CI
import scalar_a1_release_profile_registry_snapshot as SNAPSHOT
import solver_verifier_category_v2_release_origin_support_profile_registry as SOURCE


def main():
    compiled = (
        SOURCE.compile_category_v2_release_origin_support_profile_registry_candidate())
    document = compiled.document
    SNAPSHOT.validate_registry(document)
    SNAPSHOT.authority_acceptance_profile_graph(document)
    raw = CI.canonical_bytes(document)
    directory = os.path.dirname(SNAPSHOT.DEFAULT_SNAPSHOT)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".scalar-a1-release-profile-registry-",
        suffix=".tmp", dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.write(b"\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, SNAPSHOT.DEFAULT_SNAPSHOT)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    print(hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
