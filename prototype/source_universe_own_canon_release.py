"""Validate the portable release pin for an own-canon source universe.

The large derived mapping tree remains under ``AUTOTQFT_DATA``. This
module binds that tree, the small repository contract, both replay
implementations, the source snapshot, and all released counts without storing
or accepting a host-specific absolute path.
"""

import argparse
import hashlib
import json
import os

import jsonschema

import gen_sources_manifest as SOURCE_MANIFEST
import source_universe as SOURCE
import theory_candidate as CANDIDATE


RELEASE_SCHEMA_PATH = os.path.join(
    os.path.dirname(__file__), "schemas",
    "own_canon_source_universe_release_v1.schema.json")
DEFAULT_RELEASE_PATH = os.path.join(
    SOURCE.REPO, "sources", "own_canon_universe_release_v1.json")


def _sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _repo_file(repo, relative):
    if (
            not isinstance(relative, str) or not relative or
            os.path.isabs(relative) or "\\" in relative or
            any(part in ("", ".", "..") for part in relative.split("/"))):
        raise ValueError("own-canon release pin contains a nonportable path")
    direct = os.path.abspath(os.path.join(repo, *relative.split("/")))
    resolved = os.path.realpath(direct)
    root = os.path.realpath(repo)
    if (
            os.path.commonpath([root, resolved]) != root or
            direct != resolved or not os.path.isfile(resolved)):
        raise ValueError("own-canon release-bound repository file is unsafe")
    return resolved


def _load(path, label):
    raw = open(path, "rb").read()
    return CANDIDATE._load_json_bytes(
        raw, label, allow_float=False)


def _tree_size(root):
    total = 0
    for directory, dirnames, filenames in os.walk(
            root, topdown=True, followlinks=False):
        dirnames.sort()
        if any(os.path.islink(os.path.join(directory, name))
               for name in dirnames):
            raise ValueError("own-canon derived tree contains a symlink")
        for filename in sorted(filenames):
            path = os.path.join(directory, filename)
            if os.path.islink(path) or not os.path.isfile(path):
                raise ValueError("own-canon derived tree has a nonregular item")
            total += os.path.getsize(path)
    return total


def validate(release_path, *, repo, artifact_root):
    repo = os.path.realpath(repo)
    artifact_root = os.path.realpath(artifact_root)
    release = _load(release_path, "own-canon universe release pin")
    schema = json.load(open(RELEASE_SCHEMA_PATH, encoding="utf-8"))
    jsonschema.Draft202012Validator(schema).validate(release)

    definition = release["definition"]
    definition_path = _repo_file(repo, definition["path"])
    definition_document = _load(
        definition_path, "own-canon universe definition")
    if (
            _sha256_file(definition_path) != definition["sha256"] or
            definition_document.get("schema") != definition["schema"] or
            definition_document.get("id") != definition["id"]):
        raise ValueError("own-canon universe definition pin is stale")

    for role, binding in release["replay_implementations"].items():
        implementation = _repo_file(repo, binding["path"])
        if _sha256_file(implementation) != binding["sha256"]:
            raise ValueError(
                "own-canon %s replay implementation pin is stale" % role)

    universe_path = os.path.join(artifact_root, "source_universe.json")
    universe = SOURCE.load_source_universe(
        universe_path, artifact_root=artifact_root)
    body = universe["body"]
    pinned = release["universe"]
    enumeration = body["enumeration"]
    actual = {
        "schema": universe["schema"],
        "universe_id": universe["universe_id"],
        "source_item_count": enumeration["source_item_count"],
        "source_record_count": enumeration["source_record_count"],
        "unresolved_source_item_count": enumeration[
            "unresolved_source_item_count"],
        "unresolved_source_record_count": enumeration[
            "unresolved_source_record_count"],
        "category_assertion_record_count": sum(
            record["record_kind"] == "categorification_record" and
            record["source_locator"].startswith("kb/objects/")
            for record in body["records"]),
        "nonterminal_assertion_record_count": sum(
            record["record_kind"] == "source_metadata_record" and
            record["source_locator"].startswith("kb/objects/")
            for record in body["records"]),
        "positive_validity_witness_record_count": sum(
            record["record_id"].startswith(
                "own_canon:validity-witness:")
            for record in body["records"]),
        "negative_assertion_item_count": sum(
            item["relative_path"].startswith("kb/objects/") and
            not item["record_ids"]
            for item in body["source_items"]),
    }
    if actual != pinned:
        raise ValueError("own-canon released universe summary is stale")
    if body["snapshot"] != release["snapshot"]:
        raise ValueError("own-canon released source snapshot is stale")

    artifact = release["derived_artifact"]
    tree_sha, file_count, _suffixes = (
        SOURCE_MANIFEST.portable_tree_identity(artifact_root))
    if (
            tree_sha != artifact["tree_sha256"] or
            file_count != artifact["file_count"] or
            _tree_size(artifact_root) != artifact["byte_length"]):
        raise ValueError("own-canon released derived tree is stale")
    return {
        "universe_id": universe["universe_id"],
        "snapshot_sha256": body["snapshot"]["sha256"],
        "source_item_count": enumeration["source_item_count"],
        "source_record_count": enumeration["source_record_count"],
        "derived_tree_sha256": tree_sha,
    }


def _main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--release", default=DEFAULT_RELEASE_PATH)
    parser.add_argument("--repo", default=SOURCE.REPO)
    parser.add_argument("--artifact-root", required=True)
    args = parser.parse_args()
    summary = validate(
        args.release, repo=args.repo, artifact_root=args.artifact_root)
    print(
        "source_universe_own_canon_release=PASS records=%d items=%d "
        "tree=%s" % (
            summary["source_record_count"], summary["source_item_count"],
            summary["derived_tree_sha256"]))


if __name__ == "__main__":
    _main()
