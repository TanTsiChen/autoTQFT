"""Mechanical lattice definitions; scientific assessment belongs to consumers."""

from .geometry import Geometry, expand_domain, resolve_domains
from .operators import LocalSpace
from .couplings import resolve_fields, resolve_terms
from .model import FORMAT, interpret, resolve_spaces
from .expressions import DefinitionError, load

__all__ = ["Geometry", "expand_domain", "resolve_domains", "LocalSpace",
           "resolve_spaces", "resolve_fields", "resolve_terms", "interpret",
           "FORMAT", "DefinitionError", "load"]
