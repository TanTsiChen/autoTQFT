"""Regenerate a contiguous RuntimeContract successor chain in one process.

Every layer still constructs its complete expected document and writes it
atomically.  The shared process permits exact-bound predecessor validation
caches to be reused; it does not create independent or release evidence.
"""

import argparse
import hashlib
import os
import tempfile

import atlas_runtime_contract_v6 as V6
import atlas_runtime_contract_v7 as V7
import atlas_runtime_contract_v8 as V8
import atlas_runtime_contract_v9 as V9
import atlas_runtime_contract_v10 as V10
import atlas_runtime_contract_v11 as V11
import atlas_runtime_contract_v12 as V12
import canonical_identity as CI


_RUNTIMES = (
    (6, V6),
    (7, V7),
    (8, V8),
    (9, V9),
    (10, V10),
    (11, V11),
    (12, V12),
)


def _atomic_write(path, raw, version):
    directory = os.path.dirname(path)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".atlas-runtime-v%d-chain-" % version,
        suffix=".tmp", dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.write(b"\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise


def regenerate(start_version):
    selected = [row for row in _RUNTIMES if row[0] >= start_version]
    if not selected or selected[0][0] != start_version:
        raise ValueError("runtime chain start must be an integer from 6 to 12")

    results = []
    for version, module in selected:
        document = module.expected_document()
        raw = CI.canonical_bytes(document)
        _atomic_write(module.DEFAULT_REGISTRY, raw, version)
        digest = hashlib.sha256(raw).hexdigest()
        module.REGISTRY_SEMANTIC_SHA256 = digest
        results.append((version, digest))

    for version, module in selected:
        document, raw = module.load_registry(
            expected_semantic_sha256=module.REGISTRY_SEMANTIC_SHA256)
        canonical = CI.canonical_bytes(document)
        if raw != canonical + b"\n":
            raise ValueError(
                "runtime-v%d chain output is not exact canonical bytes" %
                version)

    return tuple(results)


def main():
    parser = argparse.ArgumentParser(
        description=(
            "regenerate RuntimeContract v6-v12 successors with exact-bound "
            "same-process predecessor reuse"))
    parser.add_argument(
        "--start", type=int, default=6, choices=range(6, 13),
        help="first RuntimeContract version to regenerate (default: 6)")
    args = parser.parse_args()
    for version, digest in regenerate(args.start):
        print("v%d %s" % (version, digest))


if __name__ == "__main__":
    main()
