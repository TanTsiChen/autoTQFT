"""Tamper controls for the proposal Rep(A4)-ring classification certificate."""

import argparse
import copy
import hashlib
import json
import os
import subprocess
import tempfile

import jsonschema

import a4_neargroup_certificate as certificate


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPLAYER = os.path.join(
    HERE, "jl", "a4_neargroup_certificate_replay.jl")


def _load_fixture():
    with open(
            certificate.FIXTURE,
            encoding="utf-8") as handle:
        return json.load(handle)


def _mutations(document):
    """Return named one-fault artifacts spanning every proof dependency."""
    rows = []

    missing_class = copy.deepcopy(document)
    missing_class["classes"].pop()
    rows.append(("missing-class", missing_class, True))

    duplicate_class = copy.deepcopy(document)
    duplicate_class["classes"][1] = copy.deepcopy(
        duplicate_class["classes"][0])
    rows.append(("duplicate-class", duplicate_class, True))

    swapped_identity = copy.deepcopy(document)
    first, second = swapped_identity["classes"]
    first["class_id"], second["class_id"] = (
        second["class_id"], first["class_id"])
    rows.append(("identity-binding", swapped_identity, True))

    theorem_version = copy.deepcopy(document)
    theorem_version["theorems"]["classification"][
        "source_version"] = "arXiv:math/0304194v1"
    rows.append(("theorem-version", theorem_version, True))

    theorem_role = copy.deepcopy(document)
    theorem_role["theorems"]["classification"][
        "role"] = "general product-GL quotient theorem"
    rows.append(("theorem-authority", theorem_role, True))

    missing_automorphism = copy.deepcopy(document)
    missing_automorphism["fusion_ring"][
        "based_ring_automorphisms"].pop()
    rows.append((
        "automorphism-census",
        missing_automorphism,
        True))

    false_indicator = copy.deepcopy(document)
    false_indicator["classes"][0][
        "separating_invariant"]["value"] *= -1
    rows.append(("indicator-binding", false_indicator, True))

    overclaim = copy.deepcopy(document)
    overclaim["limitations"][
        "general_product_gl_quotient_closed"] = True
    rows.append(("general-quotient-overclaim", overclaim, True))

    false_restriction = copy.deepcopy(document)
    false_restriction["classes"][0]["cohomology"][
        "restriction_value"] *= -1
    rows.append((
        "cohomology-restriction",
        false_restriction,
        False))

    altered_parent = copy.deepcopy(document)
    parent = altered_parent["classes"][0][
        "representative_spec"]
    key = sorted(parent["F"])[0]
    parent["F"][key] = {"rat": [2, 1]}
    altered_parent["classes"][0][
        "representative_sha256"] = hashlib.sha256(
            certificate.canonical_bytes(parent)).hexdigest()
    altered_parent["exactly_once"][
        "representative_sha256"] = sorted(
            row["representative_sha256"]
            for row in altered_parent["classes"])
    rows.append(("pentagon-tamper", altered_parent, False))

    false_exactly_once = copy.deepcopy(document)
    false_exactly_once["exactly_once"][
        "verified_distinct_lower_bound"] = 1
    rows.append(("exactly-once-accounting", false_exactly_once, True))
    return rows


def _expect_python_controls(document, mutations):
    certificate.validate(document)
    for name, mutation, structural in mutations:
        if not structural:
            continue
        try:
            certificate.validate(mutation)
        except (
                certificate.CertificateContractError,
                jsonschema.ValidationError,
                ValueError):
            continue
        raise AssertionError(
            "Python structural validator accepted " + name)


def _replay(documents):
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get(
        "JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise RuntimeError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT must be "
            "set by .autotqft/env.local")
    with tempfile.TemporaryDirectory() as temporary:
        paths = []
        for name, document in documents:
            path = os.path.join(temporary, name + ".json")
            with open(path, "wb") as handle:
                handle.write(
                    certificate.canonical_bytes(document))
                handle.write(b"\n")
            paths.append(path)
        completed = subprocess.run(
            [
                julia,
                "--startup-file=no",
                "--history-file=no",
                "--project=" + project,
                REPLAYER,
                *paths,
            ],
            cwd=ROOT,
            check=True,
            stdout=subprocess.PIPE,
            stderr=None,
            text=True)
    results = [
        json.loads(line)
        for line in completed.stdout.splitlines()
        if line.strip()]
    if len(results) != len(documents):
        raise AssertionError(
            "independent replayer did not return one "
            "result per artifact")
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--julia",
        action="store_true",
        help=(
            "also regenerate deterministic bytes and "
            "run the independent exact replayer"))
    args = parser.parse_args()

    document = _load_fixture()
    mutations = _mutations(document)
    _expect_python_controls(document, mutations)

    if args.julia:
        candidate = certificate.build_candidate()
        committed = open(
            certificate.FIXTURE, "rb").read()
        if candidate != committed:
            raise AssertionError(
                "committed certificate is not the "
                "deterministic exact-core output")
        results = _replay(
            [("valid", document)] +
            [
                (name, mutation)
                for name, mutation, _ in mutations
            ])
        if results[0]["outcome"] != "CERTIFICATE_PROVED":
            raise AssertionError(
                "valid certificate failed independent replay")
        for (name, _, _), result in zip(
                mutations, results[1:]):
            if result["outcome"] != "CERTIFICATE_REJECTED":
                raise AssertionError(
                    "independent replayer accepted " + name)
        print(
            "a4 near-group classification certificate: "
            "deterministic writer, exact replay, and "
            "%d tamper controls passed" % len(mutations))
        return

    print(
        "a4 near-group classification certificate: "
        "schema and Python structural tamper controls passed "
        "(use --julia for exact replay)")


if __name__ == "__main__":
    main()
