"""Complete parent-bound F/R artifacts under the existing Atlas contracts.

F and R share canonical decoding, complete-entry accounting and replay
transport. Their fusion paths, strict-unit formulas, parent propositions and
ordinary/independent mathematical checkers remain distinct. This claim-scoped
owner does not compute an equivalence quotient or authorize publication.
"""

import functools
import json
import math
import os
import subprocess
import tempfile

import jsonschema

import atlas_n_primary_artifact as N_ARTIFACT
import atlas_subject_artifact_current_candidate as ARTIFACT_CONTRACT
from autotqft.evidence import exact_json as CI
import db_schema as DBS
import identity_domain_registry_current_candidate as IDENTITIES


_HERE = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
_REPO = os.path.dirname(_HERE)
_IDENTITY_REGISTRY = IDENTITIES.open_default_current_identity_registry()
_ARTIFACT_REGISTRY = (
    ARTIFACT_CONTRACT.open_default_current_subject_artifact_registry())


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _same_identity(left, right):
    return (
        left["id"] == right["id"] and
        CI.compare_identity_for_write(left, right))


class _MatrixArtifact:
    """Shared mechanics for the two fixed F/R coordinate contracts."""

    @functools.lru_cache(maxsize=2)
    def _blob_validator(self):
        with open(self.BLOB_SCHEMA_PATH, encoding="utf-8") as handle:
            schema = json.load(handle)
        jsonschema.Draft202012Validator.check_schema(schema)
        return jsonschema.Draft202012Validator(schema)

    def _fusion_space_bases(self, parent_data):
        payload, multiplicities = parent_data
        labels = payload["basis_labels"]
        return [
            {
                "a": a,
                "b": b,
                "c": c,
                "dimension": multiplicities[(a, b, c)],
                "basis_indices": list(range(
                    1, multiplicities[(a, b, c)] + 1)),
            }
            for a in labels for b in labels for c in labels
            if multiplicities[(a, b, c)] > 0
        ]

    def _decode_document(self, document, *, parent_data=None):
        self._blob_validator().validate(document)
        if parent_data is None:
            parent_data = self._parent_data(document[self.PARENT_FIELD])
        payload, _multiplicities = parent_data
        unit = payload["unit_label"]
        universe = self._coordinate_universe(parent_data)
        expected = set(universe)
        nonunit = {
            key for key in universe if unit not in key[:self.UNIT_ARITY]
        }
        supplied = {}
        for entry in document["entries"]:
            key = self._coordinate_key(entry)
            if key in supplied:
                raise ValueError(
                    f"{self.LEVEL} blob repeats one logical matrix coordinate")
            if key not in expected:
                raise ValueError(
                    f"{self.LEVEL} blob contains an out-of-universe coordinate")
            validate_algebraic_value(entry["value"])
            supplied[key] = _copy_exact(entry["value"])
        encoding = document["encoding_profile"]
        if encoding == self.DENSE_ENCODING:
            if set(supplied) != expected:
                raise ValueError(
                    f"dense {self.LEVEL} blob does not cover every admissible entry")
        elif encoding == self.STRICT_UNIT_ENCODING:
            if set(supplied) != nonunit:
                qualifier = "explicitly " if self.LEVEL == "F" else ""
                raise ValueError(
                    f"strict-unit {self.LEVEL} blob does not "
                    f"{qualifier}cover every nonunit entry")
        else:
            raise ValueError(f"{self.LEVEL} blob uses an unregistered encoding")
        values = {}
        for key in universe:
            fixed = self._strict_unit_value(key, unit)
            if fixed is None:
                values[key] = supplied[key]
                continue
            canonical = {"rat": [fixed, 1]}
            if key in supplied and supplied[key] != canonical:
                raise ValueError(
                    f"explicit strict-unit {self.LEVEL} entry contradicts reconstruction")
            values[key] = canonical
        return parent_data, universe, values

    def decode_blob(self, raw):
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
        parent_data, universe, values = self._decode_document(document)
        return {
            "schema": self.DECODING_SCHEMA,
            "artifact_profile": self.ARTIFACT_PROFILE,
            "encoding_profile": document["encoding_profile"],
            "physical_blob": _IDENTITY_REGISTRY.mint_identity(
                self._BLOB_PROFILE, document),
            "logical_presentation": _IDENTITY_REGISTRY.mint_identity(
                self._LOGICAL_PROFILE,
                self._logical_payload(document, parent_data, universe, values)),
            "profile_validity_established": False,
            "semantic_subject_minted": False,
            "released_authority": False,
            "product_authority": False,
        }

    def validate_blob_identity(self, identity):
        _IDENTITY_REGISTRY.validate_identity(self._BLOB_PROFILE, identity)
        self._decode_document(identity["payload"])
        CI.canonical_bytes(identity["payload"])
        return identity

    def _validate_logical_payload(self, payload):
        if not isinstance(payload, dict) or not {
                self.PARENT_FIELD, "coordinates"} <= payload.keys():
            raise ValueError(f"invalid {self.LEVEL} logical presentation")
        document = self._blob_document(
            payload[self.PARENT_FIELD], payload["coordinates"], self.DENSE_ENCODING)
        parent_data, universe, values = self._decode_document(document)
        expected = self._logical_payload(document, parent_data, universe, values)
        # Compare all types, order, bases, conventions and counts, not only values.
        if CI.canonical_bytes(payload) != CI.canonical_bytes(expected):
            raise ValueError(
                f"{self.LEVEL} logical presentation differs from its complete decoding")
        return payload

    def validate_logical_presentation_identity(self, identity):
        _IDENTITY_REGISTRY.validate_identity(self._LOGICAL_PROFILE, identity)
        self._validate_logical_payload(identity["payload"])
        return identity

    def validate_decoding(self, raw, decoding):
        expected = self.decode_blob(raw)
        if CI.canonical_bytes(decoding) != CI.canonical_bytes(expected):
            raise ValueError(
                f"{self.LEVEL} blob-to-logical decoding receipt changed")
        return decoding

    def _run_replays(self, logical_identity):
        document = DBS.validate_spec_v3(self._transport_spec(logical_identity))
        julia = os.environ.get("JULIA_BIN", "").strip()
        project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
        if not julia or not project:
            raise RuntimeError(
                "JULIA_BIN and JULIA_VERIFY_PROJECT are required for "
                f"exact {self.LEVEL} replay")
        with tempfile.TemporaryDirectory() as temporary:
            path = os.path.join(
                temporary, self.LEVEL.lower() + "-presentation.spec.json")
            with open(path, "wb") as handle:
                handle.write(CI.canonical_bytes(document))
            completed = subprocess.run(
                [
                    julia, "--startup-file=no", "--history-file=no",
                    "--project=" + project, self.JULIA_DRIVER, path,
                ],
                cwd=_REPO, text=True, stdout=subprocess.PIPE,
                stderr=None, check=False)
        if completed.returncode != 0:
            raise RuntimeError(
                f"exact {self.LEVEL} replay process failed with return code "
                f"{completed.returncode}")
        replay = CI.loads_exact_json(completed.stdout)
        if (
                not isinstance(replay, dict) or
                replay.get("schema") != self.REPLAY_SCHEMA or
                replay.get("semantic_equivalence_computed") is not False or
                replay.get("released_authority") is not False or
                replay.get("product_authority") is not False or
                set(replay) != {
                    "schema", "ordinary", "independent",
                    "semantic_equivalence_computed", "released_authority",
                    "product_authority"}):
            raise RuntimeError(f"exact {self.LEVEL} replay emitted an invalid receipt")
        for key in ("ordinary", "independent"):
            row = replay[key]
            if (
                    not isinstance(row, dict) or set(row) != {
                        "checker", "outcome", "detail"} or
                    not all(isinstance(row[field], str) for field in row)):
                raise RuntimeError(
                    f"exact {self.LEVEL} replay emitted an invalid checker row")
        return replay

    def validate_validity_proposition(self, identity):
        _IDENTITY_REGISTRY.validate_identity(self._PROPOSITION_PROFILE, identity)
        payload = identity["payload"]
        if (
                not isinstance(payload, dict) or
                payload.get("schema") != self.PROPOSITION_SCHEMA or
                "logical_presentation" not in payload or
                self.PARENT_PROOF not in payload):
            raise ValueError(f"invalid {self.LEVEL} validity proposition body")
        expected = self.build_validity_proposition(
            payload["logical_presentation"], payload[self.PARENT_PROOF])
        if not _same_identity(identity, expected):
            raise ValueError(
                f"{self.LEVEL} validity proposition does not replay exactly")
        return identity


def validate_algebraic_value(value):
    if not isinstance(value, dict):
        raise ValueError("F coordinate is not an exact algebraic-value object")
    fields = set(value)
    if fields == {"rat"}:
        pair = value["rat"]
        if (
                not isinstance(pair, list) or len(pair) != 2 or
                not all(_is_int(item) for item in pair) or
                pair[1] <= 0 or math.gcd(abs(pair[0]), pair[1]) != 1):
            raise ValueError("F coordinate is not a reduced exact rational")
        return value
    if fields != {"coeffs", "root_order", "root_index"}:
        raise ValueError("F coordinate uses an unsupported exact field set")
    coefficients = value["coeffs"]
    if (
            not isinstance(coefficients, list) or len(coefficients) < 3 or
            not all(_is_int(item) for item in coefficients) or
            coefficients[-1] <= 0 or
            functools.reduce(
                math.gcd, (abs(item) for item in coefficients), 0) != 1 or
            value["root_order"] != "real_imag_lex_exact@v1" or
            not _is_int(value["root_index"]) or
            not 1 <= value["root_index"] <= len(coefficients) - 1 or
            not DBS._is_irreducible_integer_polynomial(tuple(coefficients))):
        raise ValueError("F coordinate is not a canonical indexed exact root")
    return value


class _FArtifact(_MatrixArtifact):
    LEVEL = "F"
    PARENT_FIELD = "n_logical_presentation"
    PARENT_PROOF = "n_validity_proposition"
    UNIT_ARITY = 3

    ARTIFACT_PROFILE = "f_coordinates"
    BLOB_SCHEMA = "atlas-f-coordinate-blob@v1-candidate"
    LOGICAL_SCHEMA = "atlas-f-logical-coordinate-presentation@v1"
    DECODING_SCHEMA = "atlas-f-artifact-decoding@v1-candidate"
    PROPOSITION_SCHEMA = (
        "atlas-f-fusion-category-validity-proposition@v1-candidate")
    REPLAY_SCHEMA = "atlas-f-exact-dual-replay@v1-candidate"

    DENSE_ENCODING = "dense-all-admissible-associator-entries@v1"
    STRICT_UNIT_ENCODING = (
        "complete-nonunit-plus-strict-unit-reconstruction@v1")
    INDEXING_PROFILE = "multiplicity@v2"
    FUSION_SPACE_BASIS = "positive-integer-indices-1-through-N_ab_c@v1"
    SOURCE_PATH_ORDER = "e-label-then-alpha-then-beta@v1"
    TARGET_PATH_ORDER = "f-label-then-gamma-then-delta@v1"
    ASSOCIATOR_DIRECTION = (
        "alpha_abc_d:left-associated-to-right-associated@v1")
    UNIT_RECONSTRUCTION = (
        "strict-skeletal-leftmost-unit-precedence-a-b-c@v1")
    DUALITY_RIGIDITY = "simple-unit-pairing-and-nonzero-F-bubble@v1"
    # scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
    GAUGE_ACTION = "F_target=U_left*F_source*inverse(U_right)@v1"
    # scientific-ref: ENO_algebraic_number_field_model@arxiv_math_0203060v11
    VALUE_LANGUAGE = "spec@v3-indexed-exact-algebraic-number@v1"
    COORDINATE_ORDER = (
        "a-b-c-d-row-e-alpha-beta-column-f-gamma-delta@v1")
    DENSE_OMISSION = "none-all-admissible-coordinates-explicit@v1"
    STRICT_UNIT_OMISSION = (
        "only-strict-unit-coordinates-use-released-reconstruction@v1")

    BLOB_SCHEMA_PATH = os.path.join(
        _HERE, "schemas", "atlas_f_coordinate_blob_v1_candidate.schema.json")
    JULIA_DRIVER = os.path.join(
        _HERE, "jl", "atlas_f_primary_artifact_driver.jl")

    _BLOB_PROFILE = {
        "object_kind": "atlas_physical_artifact_blob",
        "identity_profile": "f-coordinate-physical-blob-body@v1",
        "equivalence_ruleset":
            "exact-canonical-blob-bytes-and-encoding-equality@v1",
    }
    _LOGICAL_PROFILE = {
        "object_kind": "atlas_logical_coordinate_presentation",
        "identity_profile": "complete-f-logical-coordinate-presentation@v1",
        "equivalence_ruleset":
            "exact-parent-bound-ordered-associator-presentation-equality@v1",
    }
    _PROPOSITION_PROFILE = {
        "object_kind": "atlas_profile_validity_proposition",
        "identity_profile": "f-fusion-category-validity-proposition-body@v1",
        "equivalence_ruleset":
            "exact-parent-bound-f-presentation-validity-proof-body-equality@v1",
    }

    _F_BINDING = _ARTIFACT_REGISTRY.resolve_artifact_binding("f_coordinates")
    if (
            _F_BINDING["physical_blob_identity_profile"] != _BLOB_PROFILE or
            _F_BINDING["logical_presentation_identity_profile"] !=
                _LOGICAL_PROFILE or
            _F_BINDING["validity_proposition_identity_profile"] !=
                _PROPOSITION_PROFILE or
            _F_BINDING["encoding_profiles"] != [
                STRICT_UNIT_ENCODING, DENSE_ENCODING] or
            _F_BINDING["indexing_profile"] != INDEXING_PROFILE or
            _F_BINDING["fusion_space_basis_profile"] != FUSION_SPACE_BASIS or
            _F_BINDING["source_path_order"] != SOURCE_PATH_ORDER or
            _F_BINDING["target_path_order"] != TARGET_PATH_ORDER or
            _F_BINDING["associator_direction"] != ASSOCIATOR_DIRECTION or
            _F_BINDING["unit_reconstruction"] != UNIT_RECONSTRUCTION or
            _F_BINDING["duality_rigidity_convention"] != DUALITY_RIGIDITY or
            _F_BINDING["gauge_action"] != GAUGE_ACTION or
            _F_BINDING["value_language"] != VALUE_LANGUAGE or
            _F_BINDING["coordinate_order"] != COORDINATE_ORDER):
        raise RuntimeError("F implementation differs from its bound artifact contract")

    def _parent_data(self, identity):
        N_ARTIFACT.validate_logical_presentation_identity(identity)
        payload = identity["payload"]
        labels = payload["basis_labels"]
        rank = len(labels)
        multiplicities = {}
        for a, label_a in enumerate(labels):
            for b, label_b in enumerate(labels):
                for c, label_c in enumerate(labels):
                    value = payload["coefficients"][(a * rank + b) * rank + c]
                    multiplicities[(label_a, label_b, label_c)] = value
        return payload, multiplicities

    def _coordinate_key(self, entry):
        return (
            entry["a"], entry["b"], entry["c"], entry["d"],
            entry["e"], entry["alpha"], entry["beta"],
            entry["f"], entry["gamma"], entry["delta"],
        )

    def _entry_from_key(self, key, value):
        a, b, c, d, e, alpha, beta, f, gamma, delta = key
        return {
            "a": a, "b": b, "c": c, "d": d,
            "e": e, "f": f,
            "alpha": alpha, "beta": beta,
            "gamma": gamma, "delta": delta,
            "value": _copy_exact(value),
        }

    def _coordinate_universe(self, parent_data):
        payload, multiplicities = parent_data
        labels = payload["basis_labels"]
        products = {}
        for (a, b, c), n in multiplicities.items():
            if n:
                products.setdefault((a, b), []).append((c, n))
        # Join only admissible fusion paths. This is the same full rectangular
        # row/column universe even when the supplied N has not passed associativity.
        rows, columns = {}, {}
        for a in labels:
            for b in labels:
                for c in labels:
                    for e, nab in products.get((a, b), ()):
                        for d, nec in products.get((e, c), ()):
                            rows.setdefault((a, b, c, d), []).extend(
                                (e, alpha, beta)
                                for alpha in range(1, nab + 1)
                                for beta in range(1, nec + 1))
                    for f, nbc in products.get((b, c), ()):
                        for d, naf in products.get((a, f), ()):
                            columns.setdefault((a, b, c, d), []).extend(
                                (f, gamma, delta)
                                for gamma in range(1, nbc + 1)
                                for delta in range(1, naf + 1))
        position = {label: index for index, label in enumerate(labels)}
        return [
            (*block, e, alpha, beta, f, gamma, delta)
            for block in sorted(rows.keys() & columns.keys(),
                                key=lambda key: tuple(position[x] for x in key))
            for e, alpha, beta in rows[block]
            for f, gamma, delta in columns[block]
        ]

    def _strict_unit_value(self, key, unit):
        a, b, c, d, e, alpha, beta, f, gamma, delta = key
        if a == unit:
            return int(e == b and f == d and beta == gamma)
        if b == unit:
            return int(e == a and f == c and beta == delta)
        if c == unit:
            return int(e == d and f == b and alpha == delta)
        return None

    def _logical_payload(self, document, parent_data, universe, values):
        parent = document["n_logical_presentation"]
        parent_payload, _multiplicities = parent_data
        unit = parent_payload["unit_label"]
        return {
            "schema": self.LOGICAL_SCHEMA,
            "artifact_profile": self.ARTIFACT_PROFILE,
            "n_logical_presentation": _copy_exact(parent),
            "basis_labels": list(parent_payload["basis_labels"]),
            "unit_label": unit,
            "dual_labels": list(parent_payload["dual_labels"]),
            "indexing_profile": self.INDEXING_PROFILE,
            "fusion_space_basis_profile": self.FUSION_SPACE_BASIS,
            "fusion_space_bases": self._fusion_space_bases(parent_data),
            "source_path_order": self.SOURCE_PATH_ORDER,
            "target_path_order": self.TARGET_PATH_ORDER,
            "associator_direction": self.ASSOCIATOR_DIRECTION,
            "unit_reconstruction": self.UNIT_RECONSTRUCTION,
            "duality_rigidity_convention": self.DUALITY_RIGIDITY,
            "gauge_action": self.GAUGE_ACTION,
            "value_language": self.VALUE_LANGUAGE,
            "coordinate_order": self.COORDINATE_ORDER,
            "independent_nonunit_coordinate_count": sum(
                unit not in key[:3] for key in universe),
            "coordinates": [
                self._entry_from_key(key, values[key])
                for key in universe
            ],
        }

    def _parent_sparse_rows(self, parent_payload):
        labels = parent_payload["basis_labels"]
        rank = len(labels)
        return [
            [labels[a], labels[b], labels[c], value]
            for a in range(rank) for b in range(rank) for c in range(rank)
            if (value := parent_payload["coefficients"][
                (a * rank + b) * rank + c]) > 0
        ]

    def _transport_spec(self, logical_identity):
        self.validate_logical_presentation_identity(logical_identity)
        payload = logical_identity["payload"]
        parent = payload["n_logical_presentation"]["payload"]
        source_labels = payload["basis_labels"]
        tokens = ["o%d" % index for index in range(len(source_labels))]
        token = dict(zip(source_labels, tokens))
        table = {}
        for entry in payload["coordinates"]:
            if payload["unit_label"] in (
                    entry["a"], entry["b"], entry["c"]):
                continue
            key = "|".join([
                token[entry[field]]
                for field in ("a", "b", "c", "d", "e", "f")
            ] + [
                str(entry[field])
                for field in ("alpha", "beta", "gamma", "delta")
            ])
            table[key] = _copy_exact(entry["value"])
        rows = [
            [token[a], token[b], token[c], value]
            for a, b, c, value in self._parent_sparse_rows(parent)
        ]
        return {
            "schema": "spec@v3",
            "indexing": "multiplicity@v2",
            "ring": "parent-bound-f-artifact",
            "cat": "candidate-presentation",
            "labels": tokens,
            "unit": token[payload["unit_label"]],
            "N": rows,
            "F": table,
            "R": {},
            "unrecognised": [],
            "multiplicity_free": all(row[3] <= 1 for row in rows),
        }

    def _proposition_payload(self, logical_identity, n_validity_proposition):
        self.validate_logical_presentation_identity(logical_identity)
        N_ARTIFACT.validate_validity_proposition(n_validity_proposition)
        n_payload = n_validity_proposition["payload"]
        parent = logical_identity["payload"]["n_logical_presentation"]
        if not _same_identity(n_payload["logical_presentation"], parent):
            raise ValueError("F validity proposition binds a different N presentation")
        if (
                n_payload["outcome"] != "PROVED_VALID" or
                n_payload["semantic_subject"] is None):
            raise ValueError("F validity requires a proved-valid exact N parent")

        replay = self._run_replays(logical_identity)
        ordinary = replay["ordinary"]["outcome"]
        independent = replay["independent"]["outcome"]
        if ordinary != independent:
            raise RuntimeError("ordinary and independent exact F replays disagree")
        if ordinary == "PROVED":
            outcome = "PROVED_VALID"
        elif ordinary == "DISPROVED":
            outcome = "PROVED_INVALID"
        else:
            outcome = "UNRESOLVED"

        parent_payload = parent["payload"]
        genuine_multiplicity = any(
            value > 1 for value in parent_payload["coefficients"])
        equivalence_status = (
            "UNRESOLVED_GENERAL_MATRIX_EQUIVALENCE_V2"
            if genuine_multiplicity else
            "PENDING_CONTENT_BOUND_SCALAR_EQUIVALENCE_COMPONENT")
        return {
            "schema": self.PROPOSITION_SCHEMA,
            "profile": "FusionCategoryProfile@v1",
            "logical_presentation": _copy_exact(logical_identity),
            "n_validity_proposition": _copy_exact(n_validity_proposition),
            "based_ring_semantic_parent": _copy_exact(
                n_payload["semantic_subject"]),
            "ordinary_and_independent_replay": replay,
            "outcome": outcome,
            "semantic_identity_resolution": {
                "required": True,
                "computed": False,
                "genuine_multiplicity": genuine_multiplicity,
                "status": equivalence_status,
            },
            "semantic_subject": None,
            "released_authority": False,
            "product_authority": False,
        }

    def build_validity_proposition(self,
            logical_identity, n_validity_proposition):
        """Replay local F validity without pretending to solve equivalence."""
        return _IDENTITY_REGISTRY.mint_identity(
            self._PROPOSITION_PROFILE,
            self._proposition_payload(logical_identity, n_validity_proposition))

    def semantic_subject_from_proposition(self, _proposition_identity):
        raise ValueError(
            "local F validity does not mint a semantic category subject; "
            "the applicable content-bound exact equivalence component is required")

    def _blob_document(self, parent, entries, encoding):
        return {
            "schema": self.BLOB_SCHEMA,
            "encoding_profile": encoding,
            "n_logical_presentation": _copy_exact(parent),
            "indexing_profile": self.INDEXING_PROFILE,
            "fusion_space_basis_profile": self.FUSION_SPACE_BASIS,
            "source_path_order": self.SOURCE_PATH_ORDER,
            "target_path_order": self.TARGET_PATH_ORDER,
            "associator_direction": self.ASSOCIATOR_DIRECTION,
            "unit_reconstruction": self.UNIT_RECONSTRUCTION,
            "duality_rigidity_convention": self.DUALITY_RIGIDITY,
            "gauge_action": self.GAUGE_ACTION,
            "value_language": self.VALUE_LANGUAGE,
            "coordinate_order": self.COORDINATE_ORDER,
            "omitted_coordinate_semantics": (
                self.DENSE_OMISSION if encoding == self.DENSE_ENCODING else self.STRICT_UNIT_OMISSION),
            "entries": entries,
        }

    def blob_document_from_spec_v3(self,
            spec, n_logical_presentation, *, encoding=STRICT_UNIT_ENCODING):
        """Losslessly adapt an existing exact spec@v3 F table into this blob.

        This adapter is transport-only: it checks exact N-parent equality and
        rewrites keys into delimiter-free coordinate rows.  It issues no validity
        or equivalence claim.
        """
        DBS.validate_spec_v3(spec)
        parent_data = self._parent_data(n_logical_presentation)
        parent_payload, _multiplicities = parent_data
        if (
                spec["labels"] != parent_payload["basis_labels"] or
                spec["unit"] != parent_payload["unit_label"]):
            raise ValueError("spec@v3 F table uses a different N label presentation")
        stated_n = {
            tuple(row[:3]): row[3]
            for row in spec["N"] if row[3] > 0
        }
        parent_n = {
            tuple(row[:3]): row[3]
            for row in self._parent_sparse_rows(parent_payload)
        }
        if stated_n != parent_n:
            raise ValueError("spec@v3 F table binds a different fusion tensor")
        if spec["unrecognised"]:
            raise ValueError("unrecognised F coordinates cannot enter an exact blob")

        entries = []
        universe = set(self._coordinate_universe(parent_data))
        unit = parent_payload["unit_label"]
        for raw_key, value in spec["F"].items():
            parts = raw_key.split("|")
            if spec["indexing"] == "scalar@v1":
                labels = parts
                indices = [1, 1, 1, 1]
            else:
                labels = parts[:6]
                indices = [int(item) for item in parts[6:]]
            a, b, c, d, e, f = labels
            alpha, beta, gamma, delta = indices
            coordinate_key = (
                a, b, c, d, e, alpha, beta, f, gamma, delta)
            if unit in (a, b, c):
                if coordinate_key not in universe:
                    raise ValueError(
                        "redundant strict-unit spec coordinate is out of universe")
                fixed = self._strict_unit_value(coordinate_key, unit)
                if fixed is None or value != {"rat": [fixed, 1]}:
                    raise ValueError(
                        "redundant strict-unit spec coordinate contradicts reconstruction")
                continue
            entries.append({
                "a": a, "b": b, "c": c, "d": d,
                "e": e, "f": f,
                "alpha": alpha, "beta": beta,
                "gamma": gamma, "delta": delta,
                "value": _copy_exact(value),
            })
        entries.sort(key=self._coordinate_key)
        document = self._blob_document(n_logical_presentation, entries, self.STRICT_UNIT_ENCODING)
        _parent, compact_universe, compact_values = self._decode_document(
            document, parent_data=parent_data)
        if encoding == self.STRICT_UNIT_ENCODING:
            return document
        if encoding != self.DENSE_ENCODING:
            raise ValueError("unsupported F blob adapter encoding")
        document["encoding_profile"] = self.DENSE_ENCODING
        document["omitted_coordinate_semantics"] = self.DENSE_OMISSION
        document["entries"] = [
            self._entry_from_key(key, compact_values[key])
            for key in compact_universe
        ]
        return document


F = _FArtifact()


class _RArtifact(_MatrixArtifact):
    LEVEL = "R"
    PARENT_FIELD = "f_logical_presentation"
    PARENT_PROOF = "f_validity_proposition"
    UNIT_ARITY = 2

    ARTIFACT_PROFILE = "r_coordinates"
    BLOB_SCHEMA = "atlas-r-coordinate-blob@v1-candidate"
    LOGICAL_SCHEMA = "atlas-r-logical-coordinate-presentation@v1"
    DECODING_SCHEMA = "atlas-r-artifact-decoding@v1-candidate"
    PROPOSITION_SCHEMA = (
        "atlas-r-braided-fusion-category-validity-proposition@v1-candidate")
    REPLAY_SCHEMA = "atlas-r-exact-dual-replay@v1-candidate"

    DENSE_ENCODING = "dense-all-admissible-braiding-entries@v1"
    STRICT_UNIT_ENCODING = (
        "complete-nonunit-plus-strict-unit-braiding-reconstruction@v1")
    INDEXING_PROFILE = "multiplicity@v2"
    FUSION_SPACE_BASIS = "positive-integer-indices-1-through-N_ab_c@v1"
    SOURCE_BASIS = "Hom(c,a_tensor_b)-positive-index-order@v1"
    TARGET_BASIS = "Hom(c,b_tensor_a)-positive-index-order@v1"
    BRAIDING_DIRECTION = (
        "c_ab:a_tensor_b-to-b_tensor_a-source-row-target-column@v1")
    UNIT_RECONSTRUCTION = "strict-skeletal-unit-braiding-identity@v1"
    # scientific-ref: EGNO_braiding_hexagons@tensor_categories_2015_def_8_1_1
    GAUGE_ACTION = "R_target=U_ab*R_source*inverse(U_ba)@v1"
    VALUE_LANGUAGE = "spec@v3-indexed-exact-algebraic-number@v1"
    COORDINATE_ORDER = "a-b-c-source-row-target-column@v1"
    DENSE_OMISSION = "none-all-admissible-coordinates-explicit@v1"
    STRICT_UNIT_OMISSION = (
        "only-strict-unit-braiding-coordinates-use-released-reconstruction@v1")

    BLOB_SCHEMA_PATH = os.path.join(
        _HERE, "schemas", "atlas_r_coordinate_blob_v1_candidate.schema.json")
    JULIA_DRIVER = os.path.join(
        _HERE, "jl", "atlas_r_primary_artifact_driver.jl")

    _BLOB_PROFILE = {
        "object_kind": "atlas_physical_artifact_blob",
        "identity_profile": "r-coordinate-physical-blob-body@v1",
        "equivalence_ruleset":
            "exact-canonical-blob-bytes-and-encoding-equality@v1",
    }
    _LOGICAL_PROFILE = {
        "object_kind": "atlas_logical_coordinate_presentation",
        "identity_profile": "complete-r-logical-coordinate-presentation@v1",
        "equivalence_ruleset":
            "exact-f-parent-bound-ordered-braiding-presentation-equality@v1",
    }
    _PROPOSITION_PROFILE = {
        "object_kind": "atlas_profile_validity_proposition",
        "identity_profile":
            "r-braided-fusion-category-validity-proposition-body@v1",
        "equivalence_ruleset": (
            "exact-f-parent-bound-r-presentation-validity-proof-body-"
            "equality@v1"),
    }

    _R_BINDING = _ARTIFACT_REGISTRY.resolve_artifact_binding("r_coordinates")
    if (
            _R_BINDING["physical_blob_identity_profile"] != _BLOB_PROFILE or
            _R_BINDING["logical_presentation_identity_profile"] !=
                _LOGICAL_PROFILE or
            _R_BINDING["validity_proposition_identity_profile"] !=
                _PROPOSITION_PROFILE or
            _R_BINDING["encoding_profiles"] != [
                STRICT_UNIT_ENCODING, DENSE_ENCODING] or
            _R_BINDING["indexing_profile"] != INDEXING_PROFILE or
            _R_BINDING["fusion_space_basis_profile"] != FUSION_SPACE_BASIS or
            _R_BINDING["source_basis_profile"] != SOURCE_BASIS or
            _R_BINDING["target_basis_profile"] != TARGET_BASIS or
            _R_BINDING["braiding_direction"] != BRAIDING_DIRECTION or
            _R_BINDING["unit_reconstruction"] != UNIT_RECONSTRUCTION or
            _R_BINDING["gauge_action"] != GAUGE_ACTION or
            _R_BINDING["value_language"] != VALUE_LANGUAGE or
            _R_BINDING["coordinate_order"] != COORDINATE_ORDER):
        raise RuntimeError("R implementation differs from its bound artifact contract")

    def _parent_data(self, f_identity):
        F.validate_logical_presentation_identity(f_identity)
        f_payload = f_identity["payload"]
        n_identity = f_payload["n_logical_presentation"]
        n_payload = n_identity["payload"]
        labels = n_payload["basis_labels"]
        rank = len(labels)
        multiplicities = {}
        for a, label_a in enumerate(labels):
            for b, label_b in enumerate(labels):
                for c, label_c in enumerate(labels):
                    multiplicities[(label_a, label_b, label_c)] = (
                        n_payload["coefficients"][(a * rank + b) * rank + c])
        return n_payload, multiplicities

    def _nv(self, multiplicities, a, b, c):
        return multiplicities.get((a, b, c), 0)

    def _coordinate_key(self, entry):
        return (
            entry["a"], entry["b"], entry["c"],
            entry["source_row"], entry["target_column"])

    def _entry_from_key(self, key, value):
        a, b, c, source_row, target_column = key
        return {
            "a": a,
            "b": b,
            "c": c,
            "source_row": source_row,
            "target_column": target_column,
            "value": _copy_exact(value),
        }

    def _coordinate_universe(self, parent_data):
        n_payload, multiplicities = parent_data
        labels = n_payload["basis_labels"]
        return [
            (a, b, c, source_row, target_column)
            for a in labels for b in labels for c in labels
            for source_row in range(1, self._nv(multiplicities, a, b, c) + 1)
            for target_column in range(1, self._nv(multiplicities, b, a, c) + 1)
        ]

    def _strict_unit_value(self, key, unit):
        a, b, _c, source_row, target_column = key
        if a == unit or b == unit:
            return int(source_row == target_column)
        return None

    def _braiding_blocks(self, parent_data):
        n_payload, multiplicities = parent_data
        labels = n_payload["basis_labels"]
        return [
            {
                "a": a,
                "b": b,
                "c": c,
                "source_dimension": self._nv(multiplicities, a, b, c),
                "target_dimension": self._nv(multiplicities, b, a, c),
            }
            for a in labels for b in labels for c in labels
            if (self._nv(multiplicities, a, b, c) > 0 or
                self._nv(multiplicities, b, a, c) > 0)
        ]

    def _logical_payload(self, document, parent_data, universe, values):
        parent = document["f_logical_presentation"]
        n_payload, _multiplicities = parent_data
        unit = n_payload["unit_label"]
        return {
            "schema": self.LOGICAL_SCHEMA,
            "artifact_profile": self.ARTIFACT_PROFILE,
            "f_logical_presentation": _copy_exact(parent),
            "basis_labels": list(n_payload["basis_labels"]),
            "unit_label": unit,
            "dual_labels": list(n_payload["dual_labels"]),
            "indexing_profile": self.INDEXING_PROFILE,
            "fusion_space_basis_profile": self.FUSION_SPACE_BASIS,
            "fusion_space_bases": self._fusion_space_bases(parent_data),
            "source_basis_profile": self.SOURCE_BASIS,
            "target_basis_profile": self.TARGET_BASIS,
            "braiding_direction": self.BRAIDING_DIRECTION,
            "unit_reconstruction": self.UNIT_RECONSTRUCTION,
            "gauge_action": self.GAUGE_ACTION,
            "value_language": self.VALUE_LANGUAGE,
            "coordinate_order": self.COORDINATE_ORDER,
            "braiding_blocks": self._braiding_blocks(parent_data),
            "independent_nonunit_coordinate_count": sum(
                key[0] != unit and key[1] != unit for key in universe),
            "coordinates": [
                self._entry_from_key(key, values[key])
                for key in universe
            ],
        }

    def _transport_spec(self, logical_identity):
        self.validate_logical_presentation_identity(logical_identity)
        payload = logical_identity["payload"]
        f_parent = payload["f_logical_presentation"]
        document = F._transport_spec(f_parent)
        labels = payload["basis_labels"]
        token = dict(zip(labels, document["labels"]))
        unit = payload["unit_label"]
        document["ring"] = "parent-bound-r-artifact"
        document["cat"] = "candidate-braiding-presentation"
        document["R"] = {
            "|".join([
                token[entry["a"]], token[entry["b"]], token[entry["c"]],
                str(entry["source_row"]), str(entry["target_column"]),
            ]): _copy_exact(entry["value"])
            for entry in payload["coordinates"]
            if entry["a"] != unit and entry["b"] != unit
        }
        return document

    def _proposition_payload(self, logical_identity, f_validity_proposition):
        self.validate_logical_presentation_identity(logical_identity)
        F.validate_validity_proposition(f_validity_proposition)
        f_payload = f_validity_proposition["payload"]
        parent = logical_identity["payload"]["f_logical_presentation"]
        if not _same_identity(f_payload["logical_presentation"], parent):
            raise ValueError("R validity proposition binds a different F presentation")
        if f_payload["outcome"] != "PROVED_VALID":
            raise ValueError("R validity requires a proved-valid exact F parent")

        replay = self._run_replays(logical_identity)
        ordinary = replay["ordinary"]["outcome"]
        independent = replay["independent"]["outcome"]
        if ordinary != independent:
            raise RuntimeError("ordinary and independent exact R replays disagree")
        if ordinary == "PROVED":
            outcome = "PROVED_VALID"
        elif ordinary == "DISPROVED":
            outcome = "PROVED_INVALID"
        else:
            outcome = "UNRESOLVED"

        n_payload = parent["payload"]["n_logical_presentation"]["payload"]
        genuine_multiplicity = any(
            value > 1 for value in n_payload["coefficients"])
        equivalence_status = (
            "UNRESOLVED_GENERAL_MATRIX_EQUIVALENCE_V2"
            if genuine_multiplicity else
            "PENDING_CONTENT_BOUND_JOINT_FR_EQUIVALENCE_COMPONENT")
        return {
            "schema": self.PROPOSITION_SCHEMA,
            "profile": "BraidedFusionCategoryProfile@v1",
            "logical_presentation": _copy_exact(logical_identity),
            "f_validity_proposition": _copy_exact(f_validity_proposition),
            "fusion_category_parent": _copy_exact(parent),
            "ordinary_and_independent_replay": replay,
            "outcome": outcome,
            "semantic_identity_resolution": {
                "required": True,
                "computed": False,
                "genuine_multiplicity": genuine_multiplicity,
                "status": equivalence_status,
            },
            "semantic_subject": None,
            "modularity_computed": False,
            "ribbon_refinement_computed": False,
            "released_authority": False,
            "product_authority": False,
        }

    def build_validity_proposition(self, logical_identity, f_validity_proposition):
        """Replay local R validity without pretending to solve equivalence."""
        return _IDENTITY_REGISTRY.mint_identity(
            self._PROPOSITION_PROFILE,
            self._proposition_payload(logical_identity, f_validity_proposition))

    def semantic_subject_from_proposition(self, _proposition_identity):
        raise ValueError(
            "local R validity does not mint a semantic braided category subject; "
            "the applicable content-bound exact joint F/R equivalence component "
            "is required")

    def _blob_document(self, parent, entries, encoding):
        return {
            "schema": self.BLOB_SCHEMA,
            "encoding_profile": encoding,
            "f_logical_presentation": _copy_exact(parent),
            "indexing_profile": self.INDEXING_PROFILE,
            "fusion_space_basis_profile": self.FUSION_SPACE_BASIS,
            "source_basis_profile": self.SOURCE_BASIS,
            "target_basis_profile": self.TARGET_BASIS,
            "braiding_direction": self.BRAIDING_DIRECTION,
            "unit_reconstruction": self.UNIT_RECONSTRUCTION,
            "gauge_action": self.GAUGE_ACTION,
            "value_language": self.VALUE_LANGUAGE,
            "coordinate_order": self.COORDINATE_ORDER,
            "omitted_coordinate_semantics": (
                self.DENSE_OMISSION if encoding == self.DENSE_ENCODING else self.STRICT_UNIT_OMISSION),
            "entries": entries,
        }

    def blob_document_from_spec_v3(self,
            spec, f_logical_presentation, *, encoding=STRICT_UNIT_ENCODING):
        """Losslessly adapt one exact spec@v3 R table into this blob.

        The adapter freshly rederives the exact F logical parent before accepting
        any R coordinate.  It is transport-only and issues no braided
        validity or equivalence claim.
        """
        DBS.validate_spec_v3(spec)
        parent_data = self._parent_data(f_logical_presentation)
        n_parent = f_logical_presentation["payload"]["n_logical_presentation"]
        derived_f_document = F.blob_document_from_spec_v3(
            spec, n_parent)
        derived_f = F.decode_blob(
            CI.canonical_bytes(derived_f_document))["logical_presentation"]
        if not _same_identity(derived_f, f_logical_presentation):
            raise ValueError("spec@v3 R table binds a different exact F parent")

        n_payload, _multiplicities = parent_data
        unit = n_payload["unit_label"]
        universe = set(self._coordinate_universe(parent_data))
        entries = []
        for raw_key, value in spec["R"].items():
            parts = raw_key.split("|")
            if spec["indexing"] == "scalar@v1":
                if len(parts) != 3:
                    raise ValueError("scalar R key does not have three segments")
                a, b, c = parts
                source_row, target_column = 1, 1
            else:
                if len(parts) != 5:
                    raise ValueError("matrix R key does not have five segments")
                a, b, c = parts[:3]
                try:
                    source_row, target_column = map(int, parts[3:])
                except ValueError as exc:
                    raise ValueError("matrix R key indices are not integers") from exc
            key = (a, b, c, source_row, target_column)
            if a == unit or b == unit:
                if key not in universe:
                    raise ValueError(
                        "redundant strict-unit R coordinate is out of universe")
                fixed = self._strict_unit_value(key, unit)
                if fixed is None or value != {"rat": [fixed, 1]}:
                    raise ValueError(
                        "redundant strict-unit R coordinate contradicts reconstruction")
                continue
            entries.append(self._entry_from_key(key, value))
        entries.sort(key=self._coordinate_key)
        document = self._blob_document(f_logical_presentation, entries, self.STRICT_UNIT_ENCODING)
        _parent, compact_universe, compact_values = self._decode_document(
            document, parent_data=parent_data)
        if encoding == self.STRICT_UNIT_ENCODING:
            return document
        if encoding != self.DENSE_ENCODING:
            raise ValueError("unsupported R blob adapter encoding")
        document["encoding_profile"] = self.DENSE_ENCODING
        document["omitted_coordinate_semantics"] = self.DENSE_OMISSION
        document["entries"] = [
            self._entry_from_key(key, compact_values[key])
            for key in compact_universe
        ]
        return document


R = _RArtifact()
