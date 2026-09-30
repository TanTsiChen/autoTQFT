"""Two bounded quantum-group proposal domains using existing exact formulas.

A1 levels 1--4 and the fixed SO(5)2 member share ordinary parameter and
construction accounting, not mathematical implementations. The general A1
materializer is not capped by this public search window. All output remains
unverified until the common complete N/F/R verifier and identity have run.
"""

from autotqft.completion import quantum_group as MATERIALIZER
from autotqft.search.candidate import ParameterRejected, parameter_body

_PARAMETERS = {"p": 2, "r": 1, "kappa": 1, "lambda": 1}


class QuantumGroupConstructor:
    """The two explicit formula domains, not a plugin or family framework."""

    def __init__(self, key):
        if key not in ("a1-wzw", "odd-metaplectic-so5"):
            raise ValueError("unknown quantum-group formula domain")
        self.key = key
        self._prefix = "symmetry-" + key + "-"
        for kind in ("parameter", "stratum", "construction"):
            setattr(self, kind.upper() + "_SCHEMA", self._prefix + kind + "@v1-candidate")
        self.FAMILY = ("a1-wzw-positive-levels-1-through-4@v1" if key == "a1-wzw" else
                       "odd-metaplectic-so5-fixed-formula-feasibility@v1")
        self.CONSTRUCTOR_ROUTE = ("a1-wzw-q6j-fr-constructor@v1" if key == "a1-wzw" else
                                  "odd-metaplectic-so5-fixed-formula-constructor@v1")
        self.INPUT_KEYS = ("level",) if key == "a1-wzw" else ()

    def _document(self, kind, body):
        return {"schema": getattr(self, kind.upper() + "_SCHEMA"), "body": body,
                **({"stratum_id": self.FAMILY} if kind == "stratum" else {})}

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
        })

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
            "family": self.FAMILY,
            **selected, "requested_output": "complete-exact-nfr-presentation@v1",
        })

    def validate_parameter(self, document):
        body = parameter_body(document, self.PARAMETER_SCHEMA, self.FAMILY)
        try:
            expected = self.build_parameter(**{k: body[k] for k in self.INPUT_KEYS})["body"]
            if any(type(body.get(k)) is not type(v) or body[k] != v for k, v in expected.items()):
                raise ValueError("quantum-group parameter differs from its mathematical domain")
        except (KeyError, TypeError, ValueError) as exc:
            raise ParameterRejected("invalid quantum-group parameter") from exc
        return document

    def all_parameters(self):
        return tuple(self.build_parameter(**{k: row[k] for k in self.INPUT_KEYS})
                     for row in self.stratum_document()["body"]["parameter_points"])

    def construct(self, parameter):
        parameter = self.validate_parameter(parameter)
        spec = (MATERIALIZER.generate_a1(parameter["body"]["level"]) if self.key == "a1-wzw" else
                MATERIALIZER.generate_so5())
        return self._document("construction", {
            "constructor_route": self.CONSTRUCTOR_ROUTE,
            "spec": spec,
        })


A1 = QuantumGroupConstructor("a1-wzw")
SO5 = QuantumGroupConstructor("odd-metaplectic-so5")
