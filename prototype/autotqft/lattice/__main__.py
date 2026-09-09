"""Inspect the independent components or a complete lattice definition."""

import argparse
import json
import sys

from .expressions import DefinitionError, constant, load
from .geometry import Geometry, expand_domain
from .model import FORMAT, interpret, resolve_spaces
from .render import render


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=FORMAT)
    parser.add_argument("component", choices=("validate", "geometry", "local", "couplings", "model"))
    parser.add_argument("input")
    parser.add_argument("--render", action="store_true", help="render a complete model as Markdown")
    parser.add_argument("--resolved", action="store_true", help="include every retained support, winding and operator contribution in the rendered view")
    args = parser.parse_args(argv)
    if args.render and args.component != "model":
        parser.error("--render requires the model component")
    if args.resolved and not args.render:
        parser.error("--resolved requires model --render")
    try:
        document = load(args.input)
        if args.component == "geometry":
            geometry = Geometry(document["lattice"], document["instance"], document.get("reference_order"))
            parameters = {k: constant(v) for k, v in document["instance"].get("parameters", {}).items()}
            domains = {k: expand_domain(geometry, v, parameters) for k, v in document["domains"].items()}
            result = {"factors": len(geometry.factors), "domains": {
                k: {"retained": len(v[0]), "omitted": len(v[1])} for k, v in domains.items()}}
        elif args.component == "local":
            result = {name: {"dimension": space.dimension, "operators": list(space.definitions)}
                      for name, space in resolve_spaces(document).items()}
        else:
            model = interpret(document)
            if args.render and args.component == "model":
                print(render(model, resolved=args.resolved), end="")
                return 0
            if args.component == "couplings":
                # This is an inspection view. Exact scalar objects remain
                # available through resolve_terms/interpret, not these strings.
                result = [{"source": term.source, "coefficient_display": str(term.coefficient),
                           "operators": [{"factor": model.geometry.factors[p.factor],
                                          "space": p.space, "operator": p.operator,
                                          "winding": p.winding, "adjoint": p.adjoint}
                                         for p in term.operators],
                           "generated_adjoint": term.generated_adjoint} for term in model.terms]
            else:
                result = model.summary()
        print(json.dumps(result, indent=2))
        return 0
    except (DefinitionError, KeyError, TypeError, IndexError, ValueError, OSError) as error:
        print(f"definition error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
