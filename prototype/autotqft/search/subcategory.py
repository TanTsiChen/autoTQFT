"""Research proposals selecting a full fusion subcategory of a parent."""

from autotqft.completion import subcategory as MATH
from autotqft.evidence import exact_json as CI
from autotqft.search.candidate import ParameterRejected, parameter_body

class _Subcategory:
    """One restriction algorithm with NF/NFR profiles for either indexing."""

    def __init__(self, *, braided):
        self.braided = braided
        name = "braided" if braided else "fusion"
        self.FAMILY = "full-fusion-subcategory-of-%s-presentation@v1" % name
        self.CONSTRUCTOR_ROUTE = name + "-full-fusion-subcategory-constructor@v1"
        self.PRESENTATION_PROFILE = "complete-exact-%s-presentation@v1" % ("nfr" if braided else "nf")
        for kind in ("parameter", "stratum", "construction"):
            setattr(self, kind.upper() + "_SCHEMA", "symmetry-" + name + "-subcategory-" + kind + "@v1-candidate")

    def _document(self, kind, body):
        return {"schema": getattr(self, kind.upper() + "_SCHEMA"), "body": body,
                **({"stratum_id": self.FAMILY} if kind == "stratum" else {})}

    def stratum_document(self):
        return self._document("stratum", {
            "family": self.FAMILY, "constructor_route": self.CONSTRUCTOR_ROUTE,
            "parameter_rule": ("complete scalar or matrix " + ("braided" if self.braided else "fusion") +
                               " parent and a unit/dual/tensor-closed set of its simples"),
            "finite": False, "scientific_verdict": "NONE",
            "scope": "one complete full fusion subcategory; no ambient or global search coverage",
        })

    def build_parameter(self, parent_id, parent, simple_labels, *, representation_data=None):
        if type(parent_id) is not str or not parent_id or len(parent_id) > 256:
            raise ValueError("subcategory parent needs a retained provenance identifier")
        labels = MATH.validate_selection(parent, simple_labels, braided=self.braided)
        body = {
            "family": self.FAMILY,
            "parent": {"retained_root_id": parent_id, "spec": CI.copy_exact(parent)},
            "simple_labels": labels, "requested_output": self.PRESENTATION_PROFILE,
        }
        if representation_data is not None:
            # Retain the whole optional witness as proposal data. Its narrower
            # restriction checks belong to construction enrichment, not the
            # independent complete N/F(/R) parameter's admissibility.
            body["parent"]["representation_data"] = CI.copy_exact(representation_data)
        return self._document("parameter", body)

    def _body(self, document):
        body = parameter_body(document, self.PARAMETER_SCHEMA, self.FAMILY, self.PRESENTATION_PROFILE)
        try:
            parent = body["parent"]
            if not isinstance(parent["retained_root_id"], str) or not parent["retained_root_id"]:
                raise ValueError("subcategory parent needs a provenance identifier")
            parent["spec"], body["simple_labels"]
        except (KeyError, TypeError, ValueError) as exc:
            raise ParameterRejected("invalid full-subcategory parameter") from exc
        return body

    def validate_parameter(self, document):
        body = self._body(document)
        try:
            labels = MATH.validate_selection(body["parent"]["spec"], body["simple_labels"], braided=self.braided)
        except MATH.SubcategoryInputRejected as exc:
            raise ParameterRejected("invalid full-subcategory parameter") from exc
        # Selection is a set; construction inherits the parent's simple order.
        # Keep the original proposal unchanged for its recorded provenance.
        return {**document, "body": {**body, "simple_labels": labels}}

    def construct(self, parameter):
        parameter_body = self._body(parameter)
        parent = parameter_body["parent"]["spec"]
        try:
            spec = MATH.restrict_spec(parent, parameter_body["simple_labels"], braided=self.braided)
        except MATH.SubcategoryInputRejected as exc:
            raise ParameterRejected("invalid full-subcategory parameter") from exc
        selected = spec["labels"]
        body = {
            "constructor_route": self.CONSTRUCTOR_ROUTE,
            "structural_checks": {"parent_rank": len(parent["labels"]), "child_rank": len(selected),
                                  "complete_spec_validated": True},
            "spec": spec,
        }
        data = parameter_body["parent"].get("representation_data")
        if data is not None:
            try:
                body["representation_data"] = MATH.restrict_representation(parent, selected, data)
            except ValueError as exc:
                body["representation_data_unavailable"] = {
                    "reason": str(exc),
                    "scope": "Supplied parent metadata cannot support a restricted module/basis view. Original data remains in the parameter; complete child N/F(/R) still requires its own verification."}
        return self._document("construction", body)


FUSION = _Subcategory(braided=False)
BRAIDED = _Subcategory(braided=True)
