"""Reviewable proposal/assembly inputs; physical definitions stay in lattice v2."""

from __future__ import annotations

import hashlib
from copy import deepcopy
from pathlib import Path

from autotqft.lattice.expressions import load
from autotqft.lattice.model import interpret
from autotqft.lattice.render import render
from autotqft.realization.category_input import export_category_input


def file_binding(path):
    """Bind supplied bytes without assigning scientific authority to a hash."""
    raw = Path(path).read_bytes()
    return {"sha256": hashlib.sha256(raw).hexdigest(), "byte_count": len(raw)}


def prepare_proposal(model_file, source_file, *, method, assembly_notes,
                     category_root=None, construction_relation=None):
    """Preserve one explicit proposal and its normalization for later checking.

    Source prose, construction relations and assembly notes are declarations.
    The physical interpreter checks the structured definition; it cannot
    establish fidelity to an arbitrary source formula or its proposed phase.
    No reader may treat the source text as additional Hamiltonian semantics.
    """
    if not isinstance(method, str) or not method.strip():
        raise ValueError("A proposal method is required.")
    if (not isinstance(assembly_notes, list) or not assembly_notes or
            any(not isinstance(note, str) or not note.strip() for note in assembly_notes)):
        raise ValueError("Record how the source was normalized, including unresolved choices.")
    source = Path(source_file).read_text(encoding="utf-8")
    if not source.strip():
        raise ValueError("A proposal source formula and definitions are required.")
    model = interpret(load(model_file))
    return {
        "status": "development_hamiltonian_proposal_not_a_realization_claim",
        "method": method,
        "category_input": None if category_root is None else export_category_input(category_root),
        "source": {"binding": file_binding(source_file), "text": source},
        "model": {"binding": file_binding(model_file), "format": model.document["format"],
                  "readable_definition": render(model)},
        "assembly": {"notes": list(assembly_notes), "structured_definition": "interpreted",
                     "source_fidelity": "requires_separate_conformance_or_review"},
        "construction_relation": {
            "status": "unverified_proposal_declaration",
            "declaration": deepcopy(construction_relation),
        },
        "instance": {"shape": list(model.geometry.shape),
                     "factor_count": len(model.assignment), "full_dimension": model.dimension},
        "next_checks": ["source-to-model fidelity", "selected physical constraints",
                        "numerical implementation conformance and quality",
                        "low-energy observations and separately bound target comparison"],
    }
