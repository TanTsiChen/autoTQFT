"""Complete based-ring coordinates with an explicit dual map.

Decoding establishes no validity. The ordinary and independent N checkers
retain separate algorithms; no category identity or F/R claim is created.
"""

import functools
import json
import os

import jsonschema

from autotqft.verification import independent_based_ring as N_INDEPENDENT
from autotqft.verification import based_ring as ORDINARY
from autotqft.evidence import exact_json as CI


_HERE = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


class _NCoordinates:
    """One complete N/dual coordinate contract, with two independent replays."""

    @functools.lru_cache(maxsize=1)
    def _blob_validator(self):
        with open(self.BLOB_SCHEMA_PATH, encoding="utf-8") as handle:
            schema = json.load(handle)
        jsonschema.Draft202012Validator.check_schema(schema)
        return jsonschema.Draft202012Validator(schema)

    def decode(self, raw):
        """Decode canonical exact JSON without issuing a category verdict."""
        if not isinstance(raw, bytes):
            raise ValueError(f"{self.LEVEL} physical blob must be exact bytes")
        try:
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except UnicodeDecodeError as exc:
            raise ValueError(f"{self.LEVEL} physical blob is not UTF-8") from exc
        if CI.canonical_bytes(document) != raw:
            raise ValueError(
                f"{self.LEVEL} physical blob is not canonical exact JSON bytes")
        decoded = self._decode_document(document)
        return self._logical_payload(document, *decoded)

    LEVEL = "N"

    ARTIFACT_PROFILE = "n_coordinates"
    BLOB_SCHEMA = "atlas-n-coordinate-blob@v1-candidate"
    LOGICAL_SCHEMA = "atlas-n-logical-coordinate-presentation@v2"
    DENSE_ENCODING = "dense-ordered-n-tensor@v1"
    SPARSE_ENCODING = "sparse-positive-n-tensor@v1"
    COORDINATE_ORDER = "basis-label-order-a-major-b-middle-c-minor@v1"
    FUSION_CONVENTION = "N_ab^c=dim_Hom(c,a_tensor_b)@v1"
    VALUE_LANGUAGE = "nonnegative-arbitrary-precision-integers@v1"
    SPARSE_OMISSION_SEMANTICS = (
        "all-unlisted-ordered-triples-have-coefficient-zero@v1")

    BLOB_SCHEMA_PATH = os.path.join(
        _HERE, "schemas", "atlas_n_coordinate_blob_v1_candidate.schema.json")

    def _decode_document(self, document):
        self._blob_validator().validate(document)
        labels = document["basis_labels"]
        unit = document["unit_label"]
        dual = document["dual_labels"]
        if unit not in labels:
            raise ValueError("N blob unit is outside the declared object universe")
        if len(dual) != len(labels) or any(label not in labels for label in dual):
            raise ValueError("N blob duality is not a total object-valued map")
        rank = len(labels)
        size = rank ** 3
        encoding = document["encoding_profile"]
        if encoding == self.DENSE_ENCODING:
            coefficients = document["coefficients"]
            if (
                    len(coefficients) != size or
                    any(not _is_int(value) or value < 0 for value in coefficients)):
                raise ValueError("dense N blob does not cover every ordered triple")
            return (list(coefficients),)
        if encoding != self.SPARSE_ENCODING:
            raise ValueError("N blob uses an unregistered encoding")
        positions = {label: index for index, label in enumerate(labels)}
        coefficients = [0] * size
        seen = set()
        for row in document["fusion_coefficients"]:
            if (
                    any(row[key] not in positions for key in ("a", "b", "c")) or
                    not _is_int(row["n"]) or row["n"] <= 0):
                raise ValueError("sparse N row is outside its exact universe")
            key = (positions[row["a"]], positions[row["b"]], positions[row["c"]])
            if key in seen:
                raise ValueError("sparse N blob repeats one logical coordinate")
            seen.add(key)
            a, b, c = key
            coefficients[(a * rank + b) * rank + c] = row["n"]
        return (coefficients,)

    def _logical_payload(self, document, coefficients):
        return {
            "schema": self.LOGICAL_SCHEMA,
            "artifact_profile": self.ARTIFACT_PROFILE,
            "basis_labels": list(document["basis_labels"]),
            "unit_label": document["unit_label"],
            "dual_labels": list(document["dual_labels"]),
            "coordinate_order": document["coordinate_order"],
            "fusion_convention": document["fusion_convention"],
            "value_language": document["value_language"],
            "coefficients": list(coefficients),
        }

    def validate(self, payload):
        fields = ("basis_labels", "unit_label", "dual_labels", "coordinate_order",
                  "fusion_convention", "value_language", "coefficients")
        if not isinstance(payload, dict) or not set(fields) <= payload.keys():
            raise ValueError("invalid N logical presentation")
        document = {"schema": self.BLOB_SCHEMA, "encoding_profile": self.DENSE_ENCODING,
                    **{key: payload[key] for key in fields}}
        expected = self._logical_payload(document, *self._decode_document(document))
        if CI.canonical_bytes(payload) != CI.canonical_bytes(expected):
            raise ValueError("N logical presentation differs from its complete decoding")
        return payload

    def _ordinary_replay(self, payload):
        labels = payload["basis_labels"]
        tokens = ["o%d" % index for index in range(len(labels))]
        position = {label: index for index, label in enumerate(labels)}
        rows = []
        rank = len(labels)
        for a in range(rank):
            for b in range(rank):
                for c in range(rank):
                    value = payload["coefficients"][(a * rank + b) * rank + c]
                    if value:
                        rows.append({
                            "a": tokens[a], "b": tokens[b], "c": tokens[c],
                            "n": value,
                        })
        spec = {
            "schema_version": "BasedRingPresentationSpec@v1",
            "convention_version": "autotqft-basedring-conventions@v0-draft",
            "basis_labels": tokens,
            "unit_label": tokens[position[payload["unit_label"]]],
            "dual": {
                tokens[index]: tokens[position[dual_label]]
                for index, dual_label in enumerate(payload["dual_labels"])
            },
            "fusion_coefficients": rows,
        }
        result = ORDINARY.check(spec)
        if result["outcome"] not in {ORDINARY.PROVED, ORDINARY.DISPROVED}:
            raise RuntimeError(
                "complete N presentation produced a non-scientific checker state")
        return result

    def verify(self, payload):
        """Check complete N and its explicitly stated dual, without minting an ID."""
        self.validate(payload)
        return self._run_replays(payload)

    def _run_replays(self, payload):
        ordinary = self._ordinary_replay(payload)
        independent = N_INDEPENDENT.replay(payload)
        if ordinary["outcome"] != independent["outcome"]:
            raise RuntimeError("independent based-ring replays disagree")
        return {"outcome": ordinary["outcome"],
                "ordinary": ordinary, "independent": independent}


N = _NCoordinates()
