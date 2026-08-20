"""Generate one flat current identity-registry candidate from frozen v19.

This generator is an explicit historical-differential tool.  The generated
runtime artifact and its current loader do not import the predecessor chain.
"""

import hashlib
import os
import tempfile

import identity_domain_registry as ROOT
import identity_domain_registry_artifact_v19 as HISTORICAL


OUTPUT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "identity_domain_registry_current_candidate.json")
REGISTRY_VERSION = "autotqft-identity-domains@current-candidate-1"


def current_document():
    historical, _raw = HISTORICAL.load_registry(
        expected_semantic_sha256=
            HISTORICAL.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    document = {
        "schema": ROOT.SCHEMA,
        "registry_version": REGISTRY_VERSION,
        "activation": "proposal-only",
        "file_encoding": ROOT.FILE_ENCODING,
        "profile_set": ROOT.PROFILE_SET,
        "entries": HISTORICAL.effective_entries(historical),
    }
    ROOT.validate_registry(document)
    return document


def main():
    document = current_document()
    raw = ROOT.registry_file_bytes(document)
    directory = os.path.dirname(OUTPUT)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".identity-domain-registry-current-", suffix=".tmp",
        dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, OUTPUT)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    print(
        "identity_domain_registry_current_candidate " +
        "entries=%d sha256=%s" % (
            len(document["entries"]), hashlib.sha256(raw).hexdigest()))


if __name__ == "__main__":
    main()
