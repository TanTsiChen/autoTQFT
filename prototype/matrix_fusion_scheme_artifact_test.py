"""Independent and adversarial controls for the D3.4 common-source artifact."""

import copy
from collections import Counter
from itertools import product
import json
import os
import tempfile

import jsonschema

from autotqft.evidence import exact_json as CI
import matrix_fusion_scheme_artifact as MFA


def rejects(function, label):
    try:
        function()
    except (
            ValueError,
            jsonschema.ValidationError,
            CI.IdentityCollisionError):
        return
    raise AssertionError(
        "invalid matrix fusion-scheme artifact accepted: " + label)


def _strict_unit_identities(ring):
    """Every unit-containing A4 predicate is zero with all other F entries free."""
    labels, unit = ring["labels"], ring["unit"]
    fusion = {tuple(row[:3]): row[3] for row in ring["N"]}
    coordinates = MFA._coordinate_data(
        labels, unit, fusion, MFA._associator_blocks(labels, unit, fusion))
    f_value = MFA._f_accessor(labels, unit, fusion, {
        key: MFA._var(index) for index, key in enumerate(coordinates["fkeys"], 1)})
    counts = Counter()
    for a, b, c, d, e, f in product(labels, repeat=6):
        mask = sum(1 << i for i, label in enumerate((a, b, c, d)) if label == unit)
        if not mask:
            continue
        for g, k, ell in product(labels, repeat=3):
            ranges = [range(1, fusion.get(edge, 0) + 1) for edge in (
                (a, b, f), (f, c, g), (g, d, e),
                (c, d, ell), (b, ell, k), (a, k, e))]
            for indices in product(*ranges):
                coordinate = (a, b, c, d, e, f, g, k, ell, *indices)
                assert not MFA._pentagon_residual(labels, fusion, f_value, coordinate), coordinate
                counts[mask] += 1
    assert set(counts) == set(range(1, 16))
    assert max(fusion.values()) == 2
    return counts


def main():
    artifact = MFA.load_artifact(
        MFA.FIXTURE_PATH)
    source = artifact["source_scheme"]
    gauge = artifact["gauge_action"]
    assert artifact["activation"] == "proposal-only"
    assert artifact["product_authority"] is False
    assert len(source["coordinates"]) == 249
    assert source["complete_equation_count"] == 1461
    assert [
        family["count"]
        for family in source["equation_families"]
    ] == [1250, 208, 3, 0]
    assert len(gauge["full_product_gl_factors"]) == 19
    assert len(gauge["strict_unit_variable_factors"]) == 12
    assert (
        gauge["negative_orbit_decision_available"]
        is False)
    assert gauge["theorem_bindings"][
        "closed_orbit_stabilizer"]["source_version"] == (
            "arXiv:1305.2229v1")
    assert gauge["theorem_bindings"][
        "geometric_quotient"]["source_version"] == (
            "arXiv:1509.03275v1")
    assert gauge["theorem_bindings"][
        "finite_orbit_support"]["locator"] == (
            "Theorem 2.28")
    assert (
        "NO_STRICT_UNIT_FULL_G_THEOREM_BRIDGE_VERIFIED"
        in artifact["limitations"])

    ring = artifact["based_ring"][
        "canonical_identity"]["payload"]
    rebuilt = MFA.build_artifact(
        ring["labels"],
        ring["unit"],
        ring["N"])
    assert CI.canonical_bytes(rebuilt) == CI.canonical_bytes(
        artifact)
    unit_counts = _strict_unit_identities(ring)

    # A complete source relabel and reorder is presentation data only.
    rename = {
        "1": "vacuum",
        "2": "x",
        "3": "y",
        "4": "z",
    }
    relabeled_rows = [
        [
            rename[row[0]],
            rename[row[1]],
            rename[row[2]],
            row[3],
        ]
        for row in reversed(ring["N"])
    ]
    relabeled = MFA.build_artifact(
        ["z", "vacuum", "y", "x"],
        "vacuum",
        relabeled_rows)
    assert CI.canonical_bytes(relabeled) == CI.canonical_bytes(
        artifact)
    assert _strict_unit_identities(dict(
        labels=["z", "vacuum", "y", "x"], unit="vacuum", N=relabeled_rows)) == unit_counts
    print("independent matrix strict-unit polynomials: PASS", sum(unit_counts.values()),
          "complete predicates; all 15 unit-position masks; arbitrary nonunit F")

    vec = MFA.build_artifact(
        ["u"], "u",
        [["u", "u", "u", 1]])
    assert vec["source_scheme"]["complete_equation_count"] == 1
    assert vec["source_scheme"]["coordinates"] == [
        {"kind": "zero_coordinate_anchor"},
    ]

    promoted = copy.deepcopy(artifact)
    promoted["product_authority"] = True
    rejects(
        lambda: MFA.validate_artifact(promoted),
        "proposal promoted to product")

    missing_coordinate = copy.deepcopy(artifact)
    missing_coordinate["source_scheme"][
        "coordinates"].pop()
    rejects(
        lambda: MFA.validate_artifact(
            missing_coordinate),
        "missing exact coordinate")

    missing_equation = copy.deepcopy(artifact)
    missing_equation["source_scheme"][
        "equation_families"][0][
            "polynomials"].pop()
    rejects(
        lambda: MFA.validate_artifact(
            missing_equation),
        "missing pentagon equation")

    changed_coefficient = copy.deepcopy(artifact)
    changed_coefficient["source_scheme"][
        "equation_families"][0][
            "polynomials"][0]["terms"][0][
                "coefficient"][0] += 1
    rejects(
        lambda: MFA.validate_artifact(
            changed_coefficient),
        "changed exact polynomial coefficient")

    missing_factor = copy.deepcopy(artifact)
    missing_factor["gauge_action"][
        "full_product_gl_factors"].pop()
    rejects(
        lambda: MFA.validate_artifact(
            missing_factor),
        "missing product-GL factor")

    reordered_factors = copy.deepcopy(artifact)
    reordered_factors["gauge_action"][
        "full_product_gl_factors"][0:2] = reversed(
            reordered_factors["gauge_action"][
                "full_product_gl_factors"][0:2])
    rejects(
        lambda: MFA.validate_artifact(
            reordered_factors),
        "noncanonical gauge-factor order")

    theorem_overclaim = copy.deepcopy(artifact)
    theorem_overclaim["gauge_action"][
        "theorem_hypotheses_verified_by_this_artifact"] = True
    rejects(
        lambda: MFA.validate_artifact(
            theorem_overclaim),
        "theorem-hypothesis overclaim")

    quotient_overclaim = copy.deepcopy(artifact)
    quotient_overclaim["limitations"].remove(
        "NO_GENERAL_PRODUCT_GL_QUOTIENT_COMPUTED")
    rejects(
        lambda: MFA.validate_artifact(
            quotient_overclaim),
        "general quotient overclaim")

    wrong_digest = copy.deepcopy(artifact)
    wrong_digest["bound_body_sha256"] = "0" * 64
    rejects(
        lambda: MFA.validate_artifact(
            wrong_digest),
        "wrong bound-body digest")

    changed_ring_envelope = copy.deepcopy(artifact)
    changed_ring_envelope["based_ring"][
        "canonical_identity"]["payload"][
            "rank"] = 5
    rejects(
        lambda: MFA.validate_artifact(
            changed_ring_envelope),
        "changed based-ring full envelope")

    raw = open(
        MFA.FIXTURE_PATH, "rb").read()
    duplicate = (
        raw.decode("utf-8").rstrip()[:-1] +
        ',"schema":"' + MFA.ARTIFACT_SCHEMA + '"}')
    rejects(
        lambda: MFA.loads_artifact(duplicate),
        "duplicate JSON key")

    with tempfile.TemporaryDirectory() as directory:
        path = os.path.join(
            directory, "artifact.json")
        with open(
                path, "w",
                encoding="utf-8") as handle:
            json.dump(artifact, handle, indent=2)
        rejects(
            lambda: MFA.load_artifact(path),
            "noncanonical persisted bytes")

    print(
        "MATRIX FUSION-SCHEME ARTIFACT TEST PASS: "
        "independent full polynomial/action reconstruction and "
        "mutations")


if __name__ == "__main__":
    main()
