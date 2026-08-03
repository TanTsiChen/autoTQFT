"""Adversarial controls for the ADR 0037 closed package/locator slice."""

import copy
import hashlib
import os
import tempfile

import based_ring_canonical_evidence_package as P
import canonical_identity as CI


def rejects(action, label, exceptions=(P.PackageEvidenceRejected,)):
    try:
        action()
    except exceptions:
        return
    raise AssertionError("invalid package behavior accepted: " + label)


def _write_members(directory):
    payloads = {
        "certificate.json": b'{"candidate":"exact"}',
        "lex-minimality.cnf": b"p cnf 1 1\n1 0\n",
        "lex-minimality.lrat": b"2 0 1 0\n",
        "minimizer-completeness.cnf": b"p cnf 1 1\n-1 0\n",
        "minimizer-completeness.lrat": b"2 0 1 0\n",
    }
    for name, raw in payloads.items():
        with open(os.path.join(directory, name), "xb") as handle:
            handle.write(raw)
    return payloads


def _remint(manifest, payload):
    changed = copy.deepcopy(manifest)
    changed["package_identity"] = CI.mint_identity(
        P.MANIFEST_DOMAIN, P.MANIFEST_NAMESPACE, payload)
    return changed


def main():
    with tempfile.TemporaryDirectory() as directory:
        payloads = _write_members(directory)
        manifest = P.build_manifest(directory)
        P.validate_manifest(manifest)
        rows = P.validate_package_members(manifest, directory)
        assert len(rows) == 5
        assert set(row["role"] for row in rows) == set(
            spec["role"] for spec in P.required_member_specs())
        serialized = CI.canonical_bytes(manifest)
        assert os.fsencode(directory) not in serialized
        assert b"/" not in b"".join(
            row["logical_name"].encode("ascii") for row in rows)

        with P.open_verified_member(
                manifest, directory, "canonicalization_certificate") as handle:
            assert handle.read() == payloads["certificate.json"]

        changed_payload = copy.deepcopy(manifest["package_identity"]["payload"])
        changed_payload["members"][0]["sha256"] = "0" * 64
        wrong_digest = _remint(manifest, changed_payload)
        P.validate_manifest(wrong_digest)
        rejects(
            lambda: P.validate_package_members(wrong_digest, directory),
            "wrong member digest")

        changed_payload = copy.deepcopy(manifest["package_identity"]["payload"])
        changed_payload["members"][0]["byte_count"] += 1
        wrong_size = _remint(manifest, changed_payload)
        P.validate_manifest(wrong_size)
        rejects(
            lambda: P.validate_package_members(wrong_size, directory),
            "wrong member size")

        changed_payload = copy.deepcopy(manifest["package_identity"]["payload"])
        changed_payload["members"][0]["logical_name"] = "../certificate.json"
        unsafe = _remint(manifest, changed_payload)
        rejects(lambda: P.validate_manifest(unsafe), "parent traversal")

        changed_payload = copy.deepcopy(manifest["package_identity"]["payload"])
        changed_payload["members"][0]["logical_name"] = "/certificate.json"
        absolute = _remint(manifest, changed_payload)
        rejects(lambda: P.validate_manifest(absolute), "absolute member name")

        changed_payload = copy.deepcopy(manifest["package_identity"]["payload"])
        changed_payload["members"][1] = copy.deepcopy(
            changed_payload["members"][0])
        duplicate = _remint(manifest, changed_payload)
        rejects(lambda: P.validate_manifest(duplicate), "duplicate role/name")

        changed_payload = copy.deepcopy(manifest["package_identity"]["payload"])
        changed_payload["members"] = changed_payload["members"][:-1]
        changed_payload["member_count"] = 4
        missing_role = _remint(manifest, changed_payload)
        rejects(lambda: P.validate_manifest(missing_role), "missing role")

        # A different envelope cannot retain the old collision-safe address.
        stale_address = copy.deepcopy(manifest)
        stale_address["package_identity"]["payload"]["members"][0][
            "sha256"] = hashlib.sha256(b"different").hexdigest()
        rejects(
            lambda: P.validate_manifest(stale_address),
            "equal address with a changed envelope")

        missing_path = os.path.join(directory, "lex-minimality.cnf")
        saved = missing_path + ".saved"
        os.rename(missing_path, saved)
        rejects(
            lambda: P.validate_package_members(manifest, directory),
            "declared missing member")
        os.rename(saved, missing_path)

        symlink_path = os.path.join(directory, "lex-minimality.cnf")
        saved = symlink_path + ".saved"
        os.rename(symlink_path, saved)
        os.symlink(os.path.basename(saved), symlink_path)
        rejects(
            lambda: P.validate_package_members(manifest, directory),
            "symlink member")
        os.unlink(symlink_path)
        os.rename(saved, symlink_path)

        replacement = os.path.join(directory, "replacement.tmp")
        with open(replacement, "xb") as handle:
            handle.write(payloads["certificate.json"])

        def replace_during_consumption():
            path = os.path.join(directory, "certificate.json")
            saved_path = path + ".opened"
            try:
                with P.open_verified_member(
                        manifest, directory,
                        "canonicalization_certificate") as handle:
                    assert handle.read(1) == b"{"
                    os.rename(path, saved_path)
                    os.rename(replacement, path)
            finally:
                if os.path.exists(path):
                    os.unlink(path)
                if os.path.exists(saved_path):
                    os.rename(saved_path, path)

        rejects(replace_during_consumption, "member path replacement")

        rejects(
            lambda: P.validate_package_members(manifest, directory + ".gone"),
            "unavailable operational root",
            exceptions=(P.PackageLocatorUnresolved,))

    print(
        "based_ring_canonical_evidence_package_test: closed roles, portable "
        "identity, streaming digest/size, no-follow lookup, replacement "
        "detection, collision-safe envelope, and typed rejection/unresolved "
        "boundaries passed")


if __name__ == "__main__":
    main()
