"""Two bounded quantum-group proposal domains using existing exact formulas.

A1 levels 1--4 and the fixed SO(5)2 member share ordinary parameter and
construction accounting, not mathematical implementations. The general A1
materializer is not capped by this public search window. All output remains
unverified until the common complete N/F/R verifier and identity have run.
"""

import hashlib
from types import MappingProxyType

from autotqft.completion import quantum_group as MATERIALIZER
from autotqft.evidence import exact_json as CI, reference as REFERENCE
from autotqft.verification import scalar_spec as SPEC

_PARAMETERS = {"p": 2, "r": 1, "kappa": 1, "lambda": 1}


_LABELS = ("1", "epsilon", "phi1", "phi2", "psi+", "psi-")


_EXPECTED_COVERAGE = {
    "fusion_nonzero_row_count": 58,
    "required_all_nonunit_F_key_count": 725,
    "emitted_all_nonunit_F_key_count": 725,
    "required_all_nonunit_R_key_count": 47,
    "emitted_all_nonunit_R_key_count": 47,
}


_EXPECTED_CHECKS = {
    "fusion_associativity_check_count": 1296,
    "exact_orthogonal_F_matrix_check_count": 315,
    "complete_allowed_nonunit_F_key_universe": True,
    "complete_allowed_nonunit_R_key_universe": True,
    "pentagon_or_hexagon_authority_claimed": False,
}


_FALSE_AUTHORITIES = MappingProxyType({
    "scientific_authority": False,
    "constructor_validity_authority": False,
    "family_exhaustion_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "equivalence_authority": False,
    "novelty_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
})


def _expected_fusion_rows():
    def product(left, right):
        if left == "1":
            return [right]
        if right == "1":
            return [left]
        if left == right == "epsilon":
            return ["1"]
        if left == "epsilon" or right == "epsilon":
            other = right if left == "epsilon" else left
            if other.startswith("phi"):
                return [other]
            return ["psi-" if other == "psi+" else "psi+"]
        if left.startswith("phi") and right.startswith("phi"):
            i, j = int(left[-1]), int(right[-1])
            g = lambda value: min(value % 5, 5 - value % 5)
            outputs = (
                ["1", "epsilon", "phi%d" % g(2*i)] if i == j else
                ["phi%d" % g(i-j), "phi%d" % g(i+j)])
            return sorted(set(outputs), key=_LABELS.index)
        if left.startswith("phi") or right.startswith("phi"):
            return ["psi+", "psi-"]
        return (
            ["1", "phi1", "phi2"] if left == right else
            ["epsilon", "phi1", "phi2"])
    return [
        [left, right, output, 1]
        for left in _LABELS for right in _LABELS
        for output in product(left, right)
    ]


class QuantumGroupConstructor:
    """The two explicit formula domains, not a plugin or family framework."""

    def __init__(self, key):
        if key not in ("a1-wzw", "odd-metaplectic-so5"):
            raise ValueError("unknown quantum-group formula domain")
        self.key = key
        self._prefix = "symmetry-" + key + "-"
        for kind in ("parameter", "stratum", "ruleset", "construction"):
            setattr(self, kind.upper() + "_SCHEMA", self._prefix + kind + "@v1-candidate")
        self.FAMILY = ("a1-wzw-positive-levels-1-through-4@v1" if key == "a1-wzw" else
                       "odd-metaplectic-so5-fixed-formula-feasibility@v1")
        self.CONSTRUCTOR_ROUTE = ("a1-wzw-q6j-fr-constructor@v1" if key == "a1-wzw" else
                                  "odd-metaplectic-so5-fixed-formula-constructor@v1")
        self.INPUT_KEYS = ("level",) if key == "a1-wzw" else ()

    def _document(self, kind, body):
        # The existing SO(5)2 parameter/stratum identities retain their bytes.
        # This identifies scientific input; it does not lock today's source.
        domain = ("autoTQFT\0symmetry-" + self.key + "@v1\0").encode()
        digest = hashlib.sha256(domain + kind.upper().encode() + b"\0" + CI.canonical_bytes(body)).hexdigest()
        return {"schema": getattr(self, kind.upper() + "_SCHEMA"),
                kind + "_id": self._prefix + kind + "-sha256-" + digest, "body": body}

    @staticmethod
    def _reference(document, kind):
        raw = CI.canonical_bytes(document)
        return REFERENCE.build(document[kind + "_id"], document["schema"], raw), raw

    def stratum_document(self):
        a1 = self.key == "a1-wzw"
        return self._document("stratum", {
            "authority": "one_fixed_formula_feasibility_member_no_family_verdict" if not a1 else
                         "four_selected_formula_members_no_family_verdict",
            "stratum_key": "a1-wzw-positive-levels-1-through-4@v1" if a1 else
                           "odd-metaplectic-so5-p2-r1-kappa1-lambda1@v1",
            "family": self.FAMILY,
            "parameter_points": ([{"ordinal": k, "level": k} for k in range(1, 5)] if a1 else
                                 [{"ordinal": 1, **_PARAMETERS}]),
            "parameter_count": 4 if a1 else 1,
            "selection_scope": "four-selected-positive-integral-levels-not-a-capability-cap" if a1 else
                               "one-preregistered-nonpointed-multiplicity-free-feasibility-member",
            "scientific_verdict": "NONE", "authorities": dict(_FALSE_AUTHORITIES),
        })

    def stratum_reference(self):
        return self._reference(self.stratum_document(), "stratum")

    def build_parameter(self, **coordinates):
        if self.key == "a1-wzw":
            if (set(coordinates) != {"level"} or type(coordinates["level"]) is not int or
                    coordinates["level"] not in range(1, 5)):
                raise ValueError("public A1 search selects integer levels 1 through 4")
            selected = {"level": coordinates["level"], "point_ordinal": coordinates["level"]}
        else:
            if coordinates:
                raise ValueError("SO(5)2 has one fixed parameter; no alternative coordinates")
            selected = _PARAMETERS
        return self._document("parameter", {
            "authority": "untrusted_symmetry_parameter_only_no_verdict_no_writer",
            "stratum_id": self.stratum_document()["stratum_id"], "family": self.FAMILY,
            **selected, "requested_output": "complete-exact-nfr-presentation@v1",
            "scientific_verdict": "NONE", "authorities": dict(_FALSE_AUTHORITIES),
        })

    def validate_parameter(self, document):
        try:
            selected = {k: document["body"][k] for k in self.INPUT_KEYS}
            expected = self.build_parameter(**selected)
            if CI.canonical_bytes(document) != CI.canonical_bytes(expected):
                raise ValueError("quantum-group parameter differs from its exact declared domain")
        except (KeyError, TypeError) as exc:
            raise ValueError("invalid quantum-group parameter") from exc
        return expected

    def parameter_reference(self, document):
        return self._reference(self.validate_parameter(document), "parameter")

    def all_parameters(self):
        return tuple(self.build_parameter(**{k: row[k] for k in self.INPUT_KEYS})
                     for row in self.stratum_document()["body"]["parameter_points"])

    def ruleset_document(self):
        a1 = self.key == "a1-wzw"
        body = {
            "authority": "fixed_exact_formula_materializer_no_validity_or_writer",
            "constructor_route": self.CONSTRUCTOR_ROUTE, "family": self.FAMILY,
            "parameter_schema": self.PARAMETER_SCHEMA,
            "formula_source": "Bonderson_SU2k_q6j_FR@caltech_thesis_2007" if a1 else
                              "Ardonne_Finch_Titsworth_metaplectic_FR@arxiv_1608_03762v2",
            "formula_locator": "section-5.4-pages-81-82" if a1 else "sections-4.1-through-4.3",
            "output_profile": "complete-exact-nfr-presentation@v1",
            "scientific_verdict": "NONE", "authorities": dict(_FALSE_AUTHORITIES),
        }
        if a1:
            body["formula_contract"] = dict(MATERIALIZER.FORMULA_CONTRACT)
        return self._document("ruleset", body)

    def ruleset_reference(self):
        return self._reference(self.ruleset_document(), "ruleset")

    def construct_from_primary(self, parameter, primary):
        parameter = self.validate_parameter(parameter)
        if self.key == "a1-wzw":
            output = MATERIALIZER.validate_primary_output(primary, parameter["body"]["level"])
            checks = {**output["coverage"], **output["producer_checks"],
                      "level": output["level"], "standard_zeta": output["standard_zeta"],
                      "qfactorial_index_max": output["qfactorial_index_max"]}
        else:
            output = primary
            if (type(output) is not dict or
                    set(output) != {"schema", "parameters", "spec", "coverage", "producer_checks"} or
                    output["schema"] != "odd-metaplectic-so5-primary-output@v1" or
                    output["parameters"] != _PARAMETERS or
                    output["coverage"] != _EXPECTED_COVERAGE or
                    output["producer_checks"] != _EXPECTED_CHECKS):
                raise ValueError("SO(5)2 primary output changed its declared parameter/accounting")
            spec = SPEC.validate_complete(output["spec"])
            if (spec["ring"] != "odd-metaplectic-so5-fusion-ring" or
                    spec["cat"] != "odd-metaplectic-so5-p2-r1-kappa1-lambda1" or
                    spec["labels"] != list(_LABELS) or spec["unit"] != "1" or
                    spec["N"] != _expected_fusion_rows()):
                raise ValueError("SO(5)2 complete fusion input changed")
            checks = {**_EXPECTED_COVERAGE, **_EXPECTED_CHECKS}
        return self._document("construction", {
            "authority": "deterministic_complete_coordinate_materialization_no_verdict",
            "parameter": self.parameter_reference(parameter)[0],
            "stratum": self.stratum_reference()[0], "ruleset": self.ruleset_reference()[0],
            "constructor_route": self.CONSTRUCTOR_ROUTE,
            "structural_checks": {**checks, "solver_invoked": False, "verifier_invoked": False},
            "spec": output["spec"], "coordinate_closure": "complete-exact-nfr-materialized-unverified",
            "scientific_verdict": "NONE", "authorities": dict(_FALSE_AUTHORITIES),
        })

    def construct(self, parameter):
        parameter = self.validate_parameter(parameter)
        primary = (MATERIALIZER.generate_primary(parameter["body"]["level"]) if self.key == "a1-wzw" else
                   MATERIALIZER.metaplectic_primary())
        return self.construct_from_primary(parameter, primary)


A1 = QuantumGroupConstructor("a1-wzw")
SO5 = QuantumGroupConstructor("odd-metaplectic-so5")
