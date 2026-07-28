"""Writer and structural validator for the Rep(A4)-ring mini-trial certificate.

The artifact is explicitly proposal-only.  Its two embedded representatives
are generated as selector-free multiplicity `spec@v3` documents by the Julia
exact core.  `a4_neargroup_certificate_replay.jl` independently checks the
scientific content; this module owns schema, deterministic bytes, hashes and
cross-field structure only.
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import tempfile

import jsonschema

import db_schema
import mult_control_a4_twisted


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCHEMA_NAME = (
    "a4_neargroup_classification_"
    "certificate_proposal_v1.schema.json")
SCHEMA = (
    "a4-neargroup-classification-"
    "certificate@proposal-v1")
FIXTURE = os.path.join(
    HERE, "fixtures",
    "a4_neargroup_classification_certificate.json")
WRITER = os.path.join(
    HERE, "jl",
    "a4_neargroup_certificate_writer.jl")
SHA256 = re.compile(r"^[0-9a-f]{64}$")
LOCAL_PATH = re.compile(
    r"(?:/Users/|/home/|[A-Za-z]:\\\\)")

# scientific-ref: EGO_corollary_7_4_n3@arxiv_math_0304194v2
# scientific-ref: ENO_pseudo_unitary_canonical_pivotal@arxiv_math_0203060v11
# scientific-ref: Bartlett_pivotal_indicator_and_operator_formula@arxiv_1502_02882v2
# scientific-ref: Ng_Schauenburg_pseudo_unitary_FS_invariance@arxiv_math_0503167v2
EXPECTED_THEOREMS = {
    "classification": {
        "id": "EGO_corollary_7_4_n3@arxiv_math_0304194v2",
        "title": "Classification of fusion categories of dimension pq",
        "authors": [
            "Pavel Etingof",
            "Shlomo Gelaki",
            "Viktor Ostrik",
        ],
        "source": "https://arxiv.org/abs/math/0304194",
        "source_version": "arXiv:math/0304194v2",
        "locator": "Corollary 7.4, n=3",
        "role": (
            "exactly two complex monoidal classes for the "
            "mechanically checked Z3-plus-one-dimension-"
            "three hypotheses"),
    },
    "canonical_spherical_structure": {
        "id": (
            "ENO_pseudo_unitary_canonical_pivotal@"
            "arxiv_math_0203060v11"),
        "title": "On fusion categories",
        "authors": [
            "Pavel Etingof",
            "Dmitri Nikshych",
            "Viktor Ostrik",
        ],
        "source": "https://arxiv.org/abs/math/0203060",
        "source_version": "arXiv:math/0203060v11",
        "locator": "Proposition 8.23",
        "role": (
            "unique canonical positive pivotal structure "
            "on each verified pseudo-unitary parent"),
    },
    "pivotal_indicator_formula": {
        "id": (
            "Bartlett_pivotal_indicator_and_operator_"
            "formula@arxiv_1502_02882v2"),
        "title": "Fusion categories via string diagrams",
        "authors": ["Bruce Bartlett"],
        "source": "https://arxiv.org/abs/1502.02882",
        "source_version": "arXiv:1502.02882v2",
        "locator": (
            "pivotal indicators and pivotal-operator "
            "formula in Section 4"),
        "role": (
            "exact reconstruction of the underlying "
            "self-dual pivotal indicator from associator "
            "data"),
    },
    "indicator_invariance": {
        "id": (
            "Ng_Schauenburg_pseudo_unitary_FS_invariance@"
            "arxiv_math_0503167v2"),
        "title": (
            "Higher Frobenius-Schur Indicators for "
            "Pivotal Categories"),
        "authors": [
            "Siu-Hung Ng",
            "Peter Schauenburg",
        ],
        "source": "https://arxiv.org/abs/math/0503167",
        "source_version": "arXiv:math/0503167v2",
        "locator": (
            "Section 5: canonical pivotal structures and "
            "Frobenius-Schur indicators under monoidal "
            "equivalence"),
        "role": (
            "the opposite canonical self-dual indicators "
            "separate the two pseudo-unitary monoidal "
            "classes"),
    },
}
EXPECTED_CLASS_IDS = {
    "A4_NEARGROUP__trivial_v4_h3",
    "A4_NEARGROUP__nontrivial_v4_h3",
}
EXPECTED_CLASS_BINDINGS = {
    "A4_NEARGROUP__trivial_v4_h3": {
        "construction_id":
            "explicit_Rep_A4_intertwiners@v1",
        "class_kind": "trivial",
        "indicator": 1,
        "spec_cat": "trivial_v4_3cocycle_class",
    },
    "A4_NEARGROUP__nontrivial_v4_h3": {
        "construction_id":
            "explicit_Rep_A4_intertwiners_plus_"
            "invariant_v4_3cocycle@v1",
        "class_kind": "nontrivial",
        "indicator": -1,
        "spec_cat": "nontrivial_v4_3cocycle_class",
    },
}


class CertificateContractError(ValueError):
    pass


def _require(condition, message):
    if not condition:
        raise CertificateContractError(message)


def canonical_bytes(document):
    return json.dumps(
        document,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _sha(document):
    return hashlib.sha256(
        canonical_bytes(document)).hexdigest()


def validate(document):
    """Validate structure and content bindings, not the classification theorem."""
    jsonschema.validate(
        document, db_schema.schema(SCHEMA_NAME))
    _require(document["schema"] == SCHEMA, "unexpected certificate schema")
    raw = canonical_bytes(document).decode("utf-8")
    _require(
        LOCAL_PATH.search(raw) is None,
        "certificate contains a machine-local path")

    for key, expected in EXPECTED_THEOREMS.items():
        theorem = document["theorems"][key]
        _require(
            theorem == expected,
            "%s theorem record changed" % key)

    fusion_ring = document["fusion_ring"]
    fusion_subject = {
        "labels": fusion_ring["labels"],
        "unit": fusion_ring["unit"],
        "N": fusion_ring["N"],
    }
    _require(
        fusion_ring["fusion_tensor_sha256"] ==
        _sha(fusion_subject),
        "fusion tensor content hash disagrees")

    classes = document["classes"]
    class_ids = [row["class_id"] for row in classes]
    _require(
        set(class_ids) == EXPECTED_CLASS_IDS and
        len(class_ids) == len(set(class_ids)),
        "certificate class partition is not exactly the two declared classes")
    hashes = []
    indicators = []
    for row in classes:
        binding = EXPECTED_CLASS_BINDINGS[
            row["class_id"]]
        spec = db_schema.validate_spec_v3(
            row["representative_spec"])
        _require(
            row["construction_id"] ==
            binding["construction_id"] and
            row["cohomology"]["class_kind"] ==
            binding["class_kind"] and
            row["separating_invariant"]["value"] ==
            binding["indicator"] and
            spec["cat"] == binding["spec_cat"],
            "class identity, construction, cohomology, "
            "indicator, and exact parent are not bound")
        _require(
            spec["indexing"] == "multiplicity@v2",
            "classification representative is not matrix spec@v3")
        _require(
            spec["labels"] == fusion_ring["labels"] and
            spec["unit"] == fusion_ring["unit"] and
            spec["N"] == fusion_ring["N"],
            "classification representative changes the fusion tensor")
        _require(
            not spec["R"],
            "fusion-parent classification representative must not carry R")
        digest = _sha(spec)
        _require(
            SHA256.fullmatch(row["representative_sha256"]) and
            row["representative_sha256"] == digest,
            "representative exact content hash disagrees")
        hashes.append(digest)
        indicators.append(
            row["separating_invariant"]["value"])

    _require(
        len(set(hashes)) == 2,
        "the two class representatives have duplicate exact content")
    exactly_once = document["exactly_once"]
    _require(
        exactly_once["class_ids"] == sorted(class_ids),
        "exactly-once class IDs disagree")
    _require(
        exactly_once["representative_sha256"] ==
        sorted(hashes),
        "exactly-once representative hashes disagree")
    _require(
        exactly_once["separating_indicator_values"] ==
        sorted(indicators) == [-1, 1],
        "class-separating indicator partition disagrees")
    _require(
        fusion_ring["based_ring_automorphisms"] == [
            ["1", "1p", "1pp", "3"],
            ["1", "1pp", "1p", "3"],
        ],
        "based-ring automorphism census or order disagrees")
    return document


def build_candidate():
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get(
        "JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise RuntimeError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT must be "
            "set by .autotqft/env.local")
    with tempfile.TemporaryDirectory() as temporary:
        twisted_path = os.path.join(
            temporary, "twisted-v2.json")
        output_path = os.path.join(
            temporary, "certificate.json")
        with open(
                twisted_path, "w",
                encoding="utf-8") as handle:
            json.dump(
                db_schema.validate_spec_v2(
                    mult_control_a4_twisted.build()),
                handle,
                sort_keys=True)
        subprocess.run(
            [
                julia,
                "--startup-file=no",
                "--history-file=no",
                "--project=" + project,
                WRITER,
                twisted_path,
                output_path,
            ],
            cwd=ROOT,
            check=True)
        candidate = json.load(
            open(output_path, encoding="utf-8"))
    validate(candidate)
    return canonical_bytes(candidate) + b"\n"


def main():
    parser = argparse.ArgumentParser(
        description=(
            "build or check the proposal Rep(A4)-ring "
            "classification certificate"))
    actions = parser.add_mutually_exclusive_group(
        required=True)
    actions.add_argument(
        "--dry-run", action="store_true")
    actions.add_argument(
        "--check", action="store_true")
    actions.add_argument(
        "--write", action="store_true")
    parser.add_argument(
        "--output", default=FIXTURE)
    args = parser.parse_args()

    candidate = build_candidate()
    if args.dry_run:
        print(candidate.decode("utf-8"), end="")
        return
    if args.check:
        try:
            committed = open(
                args.output, "rb").read()
        except FileNotFoundError:
            raise SystemExit(
                "classification certificate is missing: " +
                args.output)
        if committed != candidate:
            raise SystemExit(
                "classification certificate differs from "
                "the deterministic writer")
        print(
            "a4 near-group classification certificate: "
            "deterministic bytes match")
        return

    output_dir = os.path.dirname(
        os.path.abspath(args.output))
    os.makedirs(output_dir, exist_ok=True)
    fd, temporary = tempfile.mkstemp(
        prefix=".a4-neargroup-certificate.",
        dir=output_dir)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(candidate)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, args.output)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    print("wrote " + args.output)


if __name__ == "__main__":
    main()
