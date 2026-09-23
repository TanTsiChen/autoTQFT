"""Complete N/dual controls; ordinary and independent math stay distinct."""

import copy
import itertools

import jsonschema

from autotqft.verification.coordinates import N
from autotqft.verification import independent_based_ring as N_INDEPENDENT
from autotqft.evidence import exact_json as CI



def rejects(action, label):
    try:
        action()
    except (
            ValueError, RuntimeError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid N coordinate behavior accepted: " + label)


def _raw(document):
    return CI.canonical_bytes(document)


def _dense_fibonacci():
    return {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.DENSE_ENCODING,
        "basis_labels": ["1", "x"],
        "unit_label": "1",
        "dual_labels": ["1", "x"],
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "coefficients": [1, 0, 0, 1, 0, 1, 1, 1],
    }


def _sparse_fibonacci():
    return {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.SPARSE_ENCODING,
        "basis_labels": ["1", "x"],
        "unit_label": "1",
        "dual_labels": ["1", "x"],
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "omitted_coordinate_semantics": N.SPARSE_OMISSION_SEMANTICS,
        "fusion_coefficients": [
            {"a": "1", "b": "1", "c": "1", "n": 1},
            {"a": "1", "b": "x", "c": "x", "n": 1},
            {"a": "x", "b": "1", "c": "x", "n": 1},
            {"a": "x", "b": "x", "c": "1", "n": 1},
            {"a": "x", "b": "x", "c": "x", "n": 1},
        ],
    }


def _relabelled_fibonacci():
    document = _sparse_fibonacci()
    document["basis_labels"] = ["x", "1"]
    document["dual_labels"] = ["x", "1"]
    document["fusion_coefficients"] = list(reversed(
        document["fusion_coefficients"]))
    return document


def _dense_s3_group_ring():
    # Exact regular based ring of the nonabelian group S3.  Composition is
    # written p after q, using image tuples on {0,1,2}.
    permutations = (
        (0, 1, 2), (0, 2, 1), (1, 0, 2),
        (1, 2, 0), (2, 0, 1), (2, 1, 0),
    )

    def multiply(p, q):
        return tuple(p[q[index]] for index in range(3))

    def inverse(p):
        return tuple(p.index(index) for index in range(3))

    positions = {permutation: index for index, permutation in enumerate(
        permutations)}
    labels = ["g%d" % index for index in range(len(permutations))]
    coefficients = []
    for a in permutations:
        for b in permutations:
            product = multiply(a, b)
            coefficients.extend(
                1 if c == product else 0 for c in permutations)
    return {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.DENSE_ENCODING,
        "basis_labels": labels,
        "unit_label": labels[positions[(0, 1, 2)]],
        "dual_labels": [
            labels[positions[inverse(permutation)]]
            for permutation in permutations],
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "coefficients": coefficients,
    }


def assert_decoding_boundary(owner, raw, payload):
    """Decoded data retains exact types, every coordinate and every convention."""
    assert CI.canonical_bytes(owner.decode(raw)) == CI.canonical_bytes(payload)
    owner.validate(payload)
    rejects(lambda: owner.validate(CI.loads_exact_json(raw.decode())),
            "encoded input substituted for complete ordered coordinates")
    for field in payload:
        changed = copy.deepcopy(payload)
        del changed[field]
        rejects(lambda: owner.validate(changed), field)



def check_n():
    dense_raw = _raw(_dense_fibonacci())
    sparse_raw = _raw(_sparse_fibonacci())
    dense = N.decode(dense_raw)
    sparse = N.decode(sparse_raw)
    assert_decoding_boundary(N, dense_raw, dense)
    assert (CI.canonical_bytes(dense) == CI.canonical_bytes(sparse))

    reordered_sparse = _sparse_fibonacci()
    reordered_sparse["fusion_coefficients"].reverse()
    reordered = N.decode(_raw(reordered_sparse))
    assert (CI.canonical_bytes(reordered) == CI.canonical_bytes(sparse))

    dense_verification = N.verify(
        dense)
    sparse_verification = N.verify(
        sparse)
    assert (CI.canonical_bytes(dense_verification) == CI.canonical_bytes(sparse_verification))
    assert dense_verification["outcome"] == "PROVED"
    assert dense_verification["ordinary"]["outcome"] == (
        "PROVED")
    assert dense_verification["independent"]["outcome"] == (
        "PROVED")
    relabelled = N.decode(_raw(_relabelled_fibonacci()))
    assert relabelled != dense
    assert N.verify(
        relabelled)["outcome"] == "PROVED"

    # Complete but inconsistent data is a proved-invalid presentation, not an
    # input error. No identity is minted by the checker.
    wrong_dual = _dense_fibonacci()
    wrong_dual["dual_labels"] = ["x", "1"]
    wrong_decoding = N.decode(_raw(wrong_dual))
    wrong_verification = N.verify(
        wrong_decoding)
    assert wrong_verification["outcome"] == "DISPROVED"
    assert wrong_verification["ordinary"]["outcome"] == (
        "DISPROVED")
    assert wrong_verification["independent"]["outcome"] == (
        "DISPROVED")
    # Arbitrary-size nonnegative integers are admitted by the coordinate
    # language.  The rank-two family x^2 = 1 + m x is a valid based ring for
    # every nonnegative integer m, so a huge m is preserved and proved rather
    # than being clipped by a historical enumeration window.
    large = _dense_fibonacci()
    large["coefficients"][-1] = 2 ** 100
    large_decoding = N.decode(_raw(large))
    assert large_decoding[
        "coefficients"][-1] == 2 ** 100
    large_verification = N.verify(
        large_decoding)
    assert large_verification["outcome"] == "PROVED"

    # A based ring is not assumed commutative.  Both exact paths accept the
    # nonabelian S3 group ring.
    noncommutative = N.decode(_raw(_dense_s3_group_ring()))
    noncommutative_verification = N.verify(
        noncommutative)
    assert noncommutative_verification["outcome"] == "PROVED"

    # Exhaust the small rank-two differential fixture domain.  This is test
    # coverage only, not a scientific coefficient window or runtime route.
    rank_two_base = dense
    for coefficients in itertools.product(range(3), repeat=8):
        rank_two_payload = copy.deepcopy(rank_two_base)
        rank_two_payload["coefficients"] = list(coefficients)
        ordinary_valid = N._ordinary_replay(rank_two_payload)["outcome"] == (
            "PROVED")
        independent_valid = N_INDEPENDENT.replay(rank_two_payload)[
            "outcome"] == "PROVED"
        assert ordinary_valid == independent_valid

    rank_one = {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.DENSE_ENCODING,
        "basis_labels": ["unit|label"],
        "unit_label": "unit|label",
        "dual_labels": ["unit|label"],
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "coefficients": [1],
    }
    rank_one_decoding = N.decode(_raw(rank_one))
    assert N.verify(
        rank_one_decoding)["outcome"] == (
            "PROVED")

    incomplete = _dense_fibonacci()
    incomplete["coefficients"].pop()
    rejects(
        lambda: N.decode(_raw(incomplete)),
        "dense tensor omitted one coordinate")
    boolean_value = _dense_fibonacci()
    boolean_value["coefficients"][0] = True
    rejects(
        lambda: N.decode(_raw(boolean_value)),
        "Boolean was accepted as an integer coefficient")
    duplicate = _sparse_fibonacci()
    duplicate["fusion_coefficients"].append(copy.deepcopy(
        duplicate["fusion_coefficients"][0]))
    rejects(
        lambda: N.decode(_raw(duplicate)),
        "sparse encoding repeated one coordinate")
    outside = _sparse_fibonacci()
    outside["fusion_coefficients"][0]["a"] = "outside"
    rejects(
        lambda: N.decode(_raw(outside)),
        "sparse encoding used an out-of-domain label")
    zero_sparse = _sparse_fibonacci()
    zero_sparse["fusion_coefficients"][0]["n"] = 0
    rejects(
        lambda: N.decode(_raw(zero_sparse)),
        "sparse encoding stored a nonpositive row")
    hidden_sparse_semantics = _sparse_fibonacci()
    del hidden_sparse_semantics["omitted_coordinate_semantics"]
    rejects(
        lambda: N.decode(_raw(hidden_sparse_semantics)),
        "sparse omission-to-zero semantics were implicit")
    rejects(
        lambda: N.decode(b"{\n  \"schema\": \"x\"\n}"),
        "noncanonical physical JSON bytes were accepted")
    rejects(
        lambda: N.decode(
            b'{"schema":"atlas-n-coordinate-blob@v1-candidate",'
            b'"schema":"atlas-n-coordinate-blob@v1-candidate"}'),
        "duplicate JSON key was accepted")

    original_replay = N_INDEPENDENT.replay
    try:
        N_INDEPENDENT.replay = lambda payload: {
            "schema": N_INDEPENDENT.SCHEMA,
            "checker": N_INDEPENDENT.CHECKER,
            "outcome": "DISPROVED",
            "predicate": "mutation_control",
            "witness": {},
        }
        rejects(
            lambda: N.verify(
                dense),
            "ordinary/independent replay disagreement was ignored")
    finally:
        N_INDEPENDENT.replay = original_replay

    print(
        "coordinates N controls: complete byte decoding, "
        "complete dense/sparse decoding, two exact validity replays, "
        "explicit dual checks, noncommutative and exhaustive "
        "rank-two differential controls, and adversarial controls pass")


if __name__ == "__main__":
    check_n()
