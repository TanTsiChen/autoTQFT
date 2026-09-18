"""Regression test for the Python<->Julia data contracts.

Locks legacy spec@v1/v2 compatibility, exact-root spec@v3, verdicts, and
ring-result contracts.  Valid documents pass and every off-contract mutation
is REJECTED (never silently accepted) -- so a boundary corruption is a clean error, not a mis-read.
The producer-side Python validator and the exact Julia checker both enforce the contract; neither
may rely on the other to make an off-contract object safe.  Run: python3 db_schema_test.py
"""
from copy import deepcopy
import json
import os
import subprocess
import sys
from unittest.mock import patch

import jsonschema

import db_schema as DBS


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def _julia_routing_export(relative_script):
    """Read one Julia implementation's live contract through JSON output."""
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise RuntimeError(
            "cross-language routing test requires JULIA_BIN and "
            "JULIA_VERIFY_PROJECT from .autotqft/env.local")
    run = subprocess.run(
        [
            julia,
            "--startup-file=no",
            "--history-file=no",
            "--project=" + project,
            os.path.join(REPO, *relative_script.split("/")),
            "--export-routing-contract-json",
        ],
        cwd=REPO,
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(run.stdout)


def cross_language_routing_gate():
    """Require exact ID/set equality across the two surviving result readers."""
    expected = {
        "schema": "braided-terminal-routing-contract-export@v1",
        "contract_id": "ring-result-v2-braided-terminal-routing@v1",
        "current_braided_terminal_verdicts": [
            "MTC_pseudounitary",
            "degenerate_braided_nonunitary",
            "nondegenerate_braided_nonunitary",
            "premodular",
            "symmetric",
            "symmetric_nonunitary",
        ],
    }
    python_contract = DBS.braided_terminal_routing_contract()
    assert python_contract == expected
    assert _julia_routing_export(
        "prototype/jl/braided_result_replay.jl") == python_contract
    print(
        "db_schema_cross_language_routing_test: PASS exact version/set "
        "equality across Python and independent Julia replay")


def _spec():
    return {"schema": "spec@v1", "ring": "FR_x", "cat": "cat_1", "labels": ["1", "2"], "unit": "1",
            "N": [["1", "1", "1", 1], ["2", "2", "1", 1]], "F": {"1|1|1|1|1|1": {"rat": [-1, -1]}},
            "R": {"1|1|1": {"coeffs": [1, 0, 1], "re": 0.0, "im": 1.0}},   # minpoly x^2+1, the root i
            "unrecognised": [], "multiplicity_free": True}


def _spec_v2():
    # a genuine multiplicity-2 channel: N(2,2,2) = 2; F/R entries address it with indices
    return {"schema": "spec@v2", "ring": "FR_m", "cat": "cat_1", "labels": ["1", "2"], "unit": "1",
            "N": [["1", "1", "1", 1], ["1", "2", "2", 1], ["2", "1", "2", 1],
                  ["2", "2", "1", 1], ["2", "2", "2", 2]],
            "F": {"2|2|2|2|1|2|1|1|2|2": {"rat": [1, 2]}},
            "R": {"2|2|2|1|2": {"coeffs": [1, 0, 1], "re": 0.0, "im": 1.0}},
            "unrecognised": [], "multiplicity_free": False}


def _spec_v3_scalar():
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "FR_exact",
        "cat": "cat_1",
        "labels": ["1", "x"],
        "unit": "1",
        "N": [["1", "1", "1", 1]],
        "F": {
            "x|x|x|x|x|x": {
                "coeffs": [1, 0, 1],
                "root_order": "real_imag_lex_exact@v1",
                "root_index": 2,
            },
        },
        "R": {"1|1|1": {"rat": [1, 2]}},
        "unrecognised": [],
        "multiplicity_free": True,
    }


def _spec_v3_matrix():
    out = _spec_v2()
    out["schema"] = "spec@v3"
    out["indexing"] = "multiplicity@v2"
    out["R"]["2|2|2|1|2"] = {
        "coeffs": [1, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 2,
    }
    return out


def _verdicts():
    return {"schema": "verdicts@v1", "results": {
        "FR_x__cat_1.json": {
            "verdict": "MTC_pseudounitary",
            "detail": "rank=2; full unitarizability unresolved", "time": 0.5,
            "rank": 2,
            "twist_h": [0.0, 0.25],
            "twist_h_exact": ["0", "1/4"],
            "twist_h_by_label_exact": {"1": "0", "2": "1/4"},
            "gauss": [0.0, 1.0],
            "gauss_phase_exact": "1/4",
            "central_charge_mod_8_exact": "2",
            "pseudo_unitary": True, "unitarizability": "UNRESOLVED",
            "spherical_structure": "PROVED",
            "spherical_structure_origin": "canonical_from_pseudounitarity",
            "ribbon_structure": "PROVED",
            "ribbon_structure_origin": "canonical_spherical_structure_plus_braiding",
            "muger_center_kind": "trivial",
            "muger_center_simple_labels": ["1"],
            "global_dimension": "2", "fp_global_dimension": "2"},
        "FR_y__cat_1.json": {"verdict": "fusion", "detail": "no braiding data", "time": 0.1}}}


def _ring_result_empty():
    replay = {"replayed": True, "checks": {
        "binding_gens_sha256": True, "binding_n_gens": True,
        "binding_bub": True, "cofactor_identity_bub_s": True}}
    w = {"file": "nocat/slice_empty.json", "kind": "empty", "sha256": "a" * 64}
    return {
        "schema": "ring_result@v2", "ring": "R4_999",
        "object": {"rank": 4, "labels": ["1", "a", "b", "c"], "unit": "1", "N": []},
        "gate": {"outcome": "PROVED", "detail": "based ring"},
        "pipeline_status": "EMPTY",
        "pentagon": {
            "status": "PROVED_EMPTY", "n_solutions": 0, "seconds": 1.0,
            "proof": {
                "scope": "all_categorifications", "route": "gauge_slice_plus_strata",
                "replayed": True, "candidate": {"engine": "Singular", "dim": -1},
                "slice": {"witness": w, "replay": replay},
                "strata": {
                    "certified": True, "pivots": 1, "m1_pivots": 1,
                    "strata_pivots": 0, "m1": ["a|a|a|a|a|a"], "strata": []
                }
            }
        },
        "f_classes": [], "braidings": [], "timings": {"total_seconds": 1.0}
    }


def _toric_replay():
    return {"replayed": True, "checks": {
        "binding_schema": True,
        "binding_claim_kind": True,
        "binding_system": True,
        "binding_localization_scope": True,
        "binding_determinant_scope": True,
        "binding_toric_policy": True,
        "binding_gauge_scope": True,
        "binding_original_nvars": True,
        "binding_trace_sha256": True,
        "binding_trace_encoding": True,
        "binding_trace_shape": True,
        "binding_kept_indices": True,
        "binding_m1_units": True,
        "binding_trace_denominators": True,
        "trace_exact": True,
        "binding_m1_conditions": True,
        "determinant_trace_exact": True,
        "determinant_count": 1,
        "binding_analysis": True,
        "branch_partition_exhaustive": True,
        "binding_branch_closure_policy": True,
        "binding_branch_membership_partition": True,
        "all_surviving_branches_membership_closed": True,
        "all_branches_closed": True,
    }}


def _ring_result_toric_empty():
    out = _ring_result_empty()
    out["pentagon"]["proof"]["candidate"] = {
        "engine": "exact_toric_proposer",
        "method": "full_associator_determinant_branch_cover",
        "determinant_blocks": 1,
        "branches_closed": 1,
    }
    out["pentagon"]["proof"]["slice"]["replay"] = _toric_replay()
    return out


def _ring_result_toric_global_empty():
    out = _ring_result_toric_empty()
    out["pentagon"]["proof"]["candidate"]["method"] = (
        "full_associator_determinant_global_membership")
    checks = out["pentagon"]["proof"]["slice"]["replay"]["checks"]
    checks["branch_partition_exhaustive"] = False
    checks["binding_global_membership_scope"] = True
    checks["global_localized_ideal_closed"] = True
    checks["global_membership_replay"] = {
        "replayed": True,
        "checks": {
            "binding_gens_sha256": True,
            "binding_n_gens": True,
            "binding_bub": True,
            "cofactor_identity_bub_s": True,
        },
    }
    return out


def _ring_result_counterexample():
    return {
        "schema": "ring_result@v2", "ring": "R7_999",
        "object": {"rank": 2, "labels": ["1", "x"], "unit": "1", "N": []},
        "gate": {"outcome": "PROVED", "detail": "based ring"},
        "pipeline_status": "COUNTEREXAMPLE",
        "pentagon": {
            "status": "COUNTEREXAMPLE",
            "n_solutions": 256,
            "n_checked": 1,
            "n_certified": 1,
            "seconds": 1.0,
            "solver_evidence": {"engine": "Singular"},
            "counterexample_spec": "solved_R7_999_1.json",
        },
        "f_classes": [{
            "k": 1,
            "spec": "solved_R7_999_1.json",
            "verdict": "PROVED",
            "detail": "all pentagon equations hold",
        }],
        "braidings": [],
        "timings": {"total_seconds": 1.1},
    }


def _vdim_replay(n=1):
    return {"replayed": True, "checks": {
        "binding_gens_hash_encoding": True,
        "binding_gens_sha256": True,
        "binding_n_gens": True,
        "cofactor_identities": True,
        "membership_reductions": True,
        "buchberger": True,
        "claim_vdim": True,
        "standard_monomials": n,
    }}


def _trace_vdim_replay(vdim, distinct):
    replay = _vdim_replay(vdim)
    replay["checks"].update({
        "binding_point_count_method": True,
        "trace_form_rank": distinct,
        "claim_distinct_points": True,
    })
    return replay


def _hex_vdim_replay(n=1):
    replay = _vdim_replay(n)
    replay["checks"]["binding_coefficient_field"] = True
    return replay


def _hex_trace_vdim_replay(vdim, distinct):
    replay = _trace_vdim_replay(vdim, distinct)
    replay["checks"]["binding_coefficient_field"] = True
    return replay


def _toric_hex_replay(n=2, route="smith_lattice_index"):
    checks = {
        "binding_schema": True,
        "binding_system": True,
        "binding_nvars": True,
        "binding_gens_hash_encoding": True,
        "binding_gens_sha256": True,
        "binding_n_gens": True,
        "binding_coefficient_field": True,
        "all_variables_units": True,
        "binding_analysis_model": True,
        "binding_character_lattice": True,
        "toric_route": route,
        "exact_laurent_character_claim": True,
        "binding_claim_kind": True,
        "binding_point_count_method": True,
        "toric_point_count": n,
        "claim_vdim": True,
        "claim_distinct_points": True,
    }
    if route == "smith_lattice_index":
        checks.update({
            "all_generators_laurent_binomial": True,
            "complete_integer_relation_basis": True,
            "all_character_relations_trivial": True,
            "duplicate_character_constants_consistent": True,
            "binding_relation_consistency": True,
            "binding_dimension": True,
            "smith_invariants_exact": True,
            "lattice_point_count_exact": True,
        })
    elif route == "character_relation_contradiction":
        checks.update({
            "all_generators_laurent_binomial": True,
            "contradiction_character_relation": True,
            "contradiction_constant_nontrivial": True,
            "binding_contradiction_constant": True,
            "binding_relation_consistency": True,
            "binding_analysis_claim": True,
        })
    else:
        raise AssertionError("test helper received an unsupported toric route")
    return {"replayed": True, "checks": checks}


def _hex_completeness_row():
    return {
        "f_k": 1, "dim": 0, "vdim": 2, "extracted": 2,
        "certified": True, "trust": "witnessed",
        "method": "vdim == extracted",
        "witness": {
            "file": "hex_completeness/hex_1.json",
            "kind": "vdim", "sha256": "c" * 64,
        },
        "replay": _hex_vdim_replay(2),
    }


def _hex_empty_completeness_row():
    return {
        "f_k": 1, "dim": -1, "vdim": 0, "extracted": 0,
        "certified": True, "trust": "witnessed",
        "method": "inconsistent (no braidings)",
        "witness": {
            "file": "hex_completeness/hex_1.json",
            "kind": "empty", "sha256": "e" * 64,
        },
        "replay": {"replayed": True, "checks": {
            "binding_bub": True,
            "binding_coefficient_field": True,
            "binding_gens_hash_encoding": True,
            "binding_gens_sha256": True,
            "binding_n_gens": True,
            "binding_nvars": True,
            "cofactor_identity_bub_s": True,
        }},
    }


def _toric_hex_completeness_row(n=2, route="smith_lattice_index"):
    contradiction = route != "smith_lattice_index"
    return {
        "f_k": 1,
        "dim": -1 if contradiction else 0,
        "vdim": n,
        "extracted": n,
        "certified": True,
        "trust": "witnessed",
        "method": "exact replayed Laurent-character result",
        "witness": {
            "file": "hex_completeness/hex_1_toric.json",
            "kind": "vdim",
            "sha256": "d" * 64,
        },
        "replay": _toric_hex_replay(n, route),
    }


def _ring_result_solved(coverage_complete=False, quotient_complete=False):
    coverage_complete = coverage_complete or quotient_complete
    out = {
        "schema": "ring_result@v2", "ring": "R2_999",
        "object": {"rank": 2, "labels": ["1", "x"], "unit": "1", "N": []},
        "gate": {"outcome": "PROVED", "detail": "based ring"},
        "pipeline_status": "OK",
        "pentagon": {
            "status": "SOLVED", "n_solutions": 1, "n_certified": 1,
            "seconds": 1.0, "solver_evidence": {"engine": "Singular"}
        },
        "f_classes": [{"k": 1, "spec": "solved.json", "verdict": "PROVED"}],
        "r4": {
            "scope": "main_gauge_slice", "dim": 0, "vdim": 1, "extracted": 1,
            "certified": True, "method": "vdim == extracted", "trust": "engine",
            "seconds": 0.5,
        },
        "f_completeness": {
            "scope": "all_catalogue_entries_under_equivalence_v1", "certified": False,
            "reason": "global gauge-orbit coverage is incomplete",
            "coverage": {
                "scope": "all_nondegenerate_gauge_orbits", "certified": False,
                "route": "main_slice_only",
                "reason": "pivot-zero strata have not been certified or enumerated",
            },
            "quotient": {
                "scope": "catalogue_entries",
                "equivalence": "equivalence@v1:Aut(N)_semidirect_Gauge",
                "certified": False, "route": "pending",
                "reason": "the exact equivalence quotient is not attached",
            },
            "terminal_verifier": {"total": 1, "proved": 1, "disproved": 0, "unresolved": 0},
        },
        "braidings": [], "timings": {"total_seconds": 1.0}
    }
    if coverage_complete:
        witness = {"file": "f_completeness/slice_vdim.json", "kind": "vdim",
                   "sha256": "b" * 64}
        replay = _vdim_replay()
        out["r4"].update({"trust": "witnessed", "witness": witness, "replay": replay})
        out["f_completeness"] = {
            "scope": "all_catalogue_entries_under_equivalence_v1", "certified": False,
            "reason": "gauge-orbit coverage is complete but quotient completeness is pending",
            "coverage": {
                "scope": "all_nondegenerate_gauge_orbits", "certified": True,
                "route": "main_slice_plus_empty_pivot_strata",
                "reason": "the witnessed main slice covers every nondegenerate gauge orbit",
                "slice": {
                    "scope": "main_gauge_slice", "extracted": 1,
                    "witness": witness, "replay": replay,
                },
                "strata": {
                    "certified": True, "pivots": 1, "m1_pivots": 1,
                    "strata_pivots": 0, "m1": ["x|x|x|x|x|x"], "strata": [],
                },
            },
            "quotient": {
                "scope": "catalogue_entries",
                "equivalence": "equivalence@v1:Aut(N)_semidirect_Gauge",
                "certified": False, "route": "pending",
                "reason": "the exact equivalence quotient is not attached",
            },
            "terminal_verifier": {"total": 1, "proved": 1, "disproved": 0, "unresolved": 0},
        }
    if quotient_complete:
        out["f_completeness"]["certified"] = True
        out["f_completeness"]["reason"] = (
            "global coverage and the equivalence@v1 quotient are certified")
        out["f_completeness"]["quotient"] = {
            "scope": "catalogue_entries",
            "equivalence": "equivalence@v1:Aut(N)_semidirect_Gauge",
            "certified": True, "route": "exact_aut_gauge_orbits",
            "reason": "exact gauge signatures and exhaustive Aut(N) partition all tables",
            "trust": "exact_checker", "n_gauge_classes": 1, "n_orbits": 1,
            "gauge_classes": [[1]], "orbits": [[1]],
            "automorphisms": [["1", "x"]],
            "membership_witnesses": [{
                "source_class": 1,
                "source": 1,
                "automorphism": 1,
                "target_class": 1,
                "target": 1,
            }],
            "membership_replay": {
                "replayed": True,
                "checks": {
                    "complete_f_key_universe": True,
                    "binding_gauge_classes": True,
                    "binding_edge_cardinality": True,
                    "edge_partition_exhaustive": True,
                    "all_memberships_exact": True,
                    "binding_orbits": True,
                },
            },
        }
    return out


def _ring_result_trivial_complete():
    """Rank-one theorem route: the complete Pentagon coordinate set is empty."""
    out = _ring_result_solved(quotient_complete=True)
    out["ring"] = "R1_trivial"
    out["object"] = {
        "rank": 1,
        "labels": ["1"],
        "unit": "1",
        "N": [["1", "1", "1", 1]],
    }
    out["r4"] = {
        "scope": "main_gauge_slice",
        "dim": 0,
        "vdim": 1,
        "extracted": 1,
        "certified": True,
        "method": "the unique empty-coordinate table",
        "trust": "theorem",
        "seconds": 0.0,
    }
    out["f_completeness"]["coverage"] = {
        "scope": "all_nondegenerate_gauge_orbits",
        "certified": True,
        "route": "trivial",
        "reason": "the unique trivial associator covers the unique gauge orbit",
    }
    out["f_completeness"]["quotient"].update({
        "route": "trivial",
        "reason": "the unique table is the unique equivalence orbit",
        "trust": "theorem",
        "automorphisms": [["1"]],
    })
    out["env"] = {
        "global_f_coverage_requested": True,
        "global_f_completeness_requested": True,
        "f_coverage_route": "full_ideal_atlas",
    }
    return out


def _ring_result_child_atlas():
    """Two exact tables on different support charts, exchanged by Aut(N)."""
    def leaf(leaf_id, kind, fixed, zeros, decisions, dim, extracted, sha):
        return {
            "leaf_id": leaf_id,
            "kind": kind,
            "fixed_indices": fixed,
            "zero_indices": zeros,
            "decision_path": [
                {"pivot_index": pivot, "nonzero": nonzero}
                for pivot, nonzero in decisions
            ],
            "dimension": dim,
            "vdim": extracted,
            "distinct_points": extracted,
            "point_count_method": "scheme_length_equals_extracted@v1",
            "extracted": extracted,
            "witness": {
                "file": "f_completeness/%s_vdim.json" % leaf_id,
                "kind": "vdim",
                "sha256": sha * 64,
            },
            "replay": _vdim_replay(extracted),
        }

    origins = [
        {"k": 1, "leaf_id": "leaf-000001"},
        {"k": 2, "leaf_id": "leaf-000002"},
    ]
    leaves = [
        leaf("leaf-000001", "full_rank", [1], [], [(1, True)], 0, 1, "1"),
        leaf("leaf-000002", "full_rank", [2], [1],
             [(1, False), (2, True)], 0, 1, "2"),
        leaf("leaf-000003", "rank_deficient", [], [1, 2],
             [(1, False), (2, False)], -1, 0, "3"),
    ]
    atlas = {
        "tree_version": "support_rank_atlas@v1",
        "nondegeneracy_model":
            "all_associator_block_determinants_rabinowitsch@v1",
        "point_count_model":
            "scheme_length_plus_trace_form_distinct_points_char0@v1",
        "algebra_certified": True,
        "preferred_complement_indices": [1],
        "candidate_order": [1, 2],
        "full_gauge_rank": 1,
        "m1_gauge_rank": 0,
        "n_leaves": 3,
        "n_full_rank_charts": 2,
        "n_rank_deficient_residuals": 1,
        "raw_extracted": 2,
        "distinct_extracted": 2,
        "leaves": leaves,
        "replay": {
            "replayed": True,
            "checks": {
                "binding_tree_version": True,
                "binding_nondegeneracy_model": True,
                "binding_point_count_model": True,
                "binding_tree_ranks": True,
                "binding_leaf_cardinality": True,
                "binding_leaf_metadata": True,
                "all_leaf_witnesses": True,
                "binding_raw_count": True,
            },
        },
        "solution_origins": origins,
    }
    memberships = [
        {"source_class": 1, "source": 1, "automorphism": 1,
         "target_class": 1, "target": 1},
        {"source_class": 1, "source": 1, "automorphism": 2,
         "target_class": 2, "target": 2},
        {"source_class": 2, "source": 2, "automorphism": 1,
         "target_class": 2, "target": 2},
        {"source_class": 2, "source": 2, "automorphism": 2,
         "target_class": 1, "target": 1},
    ]
    membership_replay = {
        "replayed": True,
        "checks": {
            "complete_f_key_universe": True,
            "binding_gauge_classes": True,
            "binding_edge_cardinality": True,
            "edge_partition_exhaustive": True,
            "all_memberships_exact": True,
            "binding_orbits": True,
        },
    }
    return {
        "schema": "ring_result@v2",
        "ring": "R3_atlas",
        "object": {
            "rank": 3,
            "labels": ["1", "x", "y"],
            "unit": "1",
            "N": [],
        },
        "gate": {"outcome": "PROVED", "detail": "based ring"},
        "pipeline_status": "OK",
        "pentagon": {
            "status": "SOLVED",
            "n_solutions": 2,
            "n_certified": 2,
            "seconds": 1.0,
            "solver_evidence": {"engine": "full_ideal_child_chart_atlas"},
        },
        "f_classes": [
            {"k": 1, "spec": "atlas_1.json", "verdict": "PROVED",
             "chart_leaf": "leaf-000001"},
            {"k": 2, "spec": "atlas_2.json", "verdict": "PROVED",
             "chart_leaf": "leaf-000002"},
        ],
        "r4": {
            "scope": "main_gauge_slice",
            "route": DBS.FULL_IDEAL_ATLAS_R4_ROUTE,
            "atlas_leaf_id": "leaf-000001",
            "dim": 0,
            "vdim": 1,
            "extracted": 1,
            "certified": True,
            "method": DBS.FULL_IDEAL_ATLAS_R4_METHOD,
            "trust": "witnessed",
            "witness": json.loads(json.dumps(leaves[0]["witness"])),
            "replay": json.loads(json.dumps(leaves[0]["replay"])),
        },
        "f_completeness": {
            "scope": "all_catalogue_entries_under_equivalence_v1",
            "certified": True,
            "reason": "global coverage and the equivalence@v1 quotient are certified",
            "coverage": {
                "scope": "all_nondegenerate_gauge_orbits",
                "certified": True,
                "route": "full_ideal_child_chart_atlas",
                "reason": "the replayed full-ideal chart tree covers every orbit",
                "atlas": atlas,
            },
            "quotient": {
                "scope": "catalogue_entries",
                "equivalence": "equivalence@v1:Aut(N)_semidirect_Gauge",
                "certified": True,
                "route": "exact_aut_gauge_orbits",
                "reason": "exact shared quotient",
                "trust": "exact_checker",
                "n_gauge_classes": 2,
                "n_orbits": 1,
                "gauge_classes": [[1], [2]],
                "orbits": [[1, 2]],
                "automorphisms": [["1", "x", "y"], ["1", "y", "x"]],
                "chart_origins": origins,
                "cross_chart_orbits": [{
                    "members": [1, 2],
                    "leaf_ids": ["leaf-000001", "leaf-000002"],
                }],
                "membership_witnesses": memberships,
                "membership_replay": membership_replay,
                "cross_chart_memberships": [memberships[1], memberships[3]],
            },
            "terminal_verifier": {
                "total": 2, "proved": 2, "disproved": 0, "unresolved": 0,
            },
        },
        "braidings": [],
        "timings": {"total_seconds": 1.0},
    }


def _ring_result_braided_complete():
    """A one-pair N-only result with every braided completeness obligation closed."""
    out = _ring_result_solved(quotient_complete=True)
    out["env"] = {"global_braided_completeness_requested": True}
    out["braidings"] = [{
        "f_k": 1,
        "k": 1,
        "spec": "solved_R1.json",
        "verdict": "MTC_pseudounitary",
        "detail": "exact pseudo-unitary modular classification",
        "seconds": 0.1,
        "rank": 2,
        "pseudo_unitary": True,
        "unitarizability": "UNRESOLVED",
        "spherical_structure": "PROVED",
        "spherical_structure_origin": "canonical_from_pseudounitarity",
        "ribbon_structure": "PROVED",
        "ribbon_structure_origin":
            "canonical_spherical_structure_plus_braiding",
        "muger_center_kind": "trivial",
        "muger_center_simple_labels": ["1"],
        "global_dimension": "2",
        "fp_global_dimension": "2",
        "twist_h": [0.0, 0.0],
        "twist_h_exact": ["0", "0"],
        "twist_h_by_label_exact": {"1": "0", "x": "0"},
        "gauss": [1.0, 0.0],
        "gauss_phase_exact": "0",
        "central_charge_mod_8_exact": "0",
        "braided_gauge_class": 1,
        "braided_equivalence_orbit": 1,
    }]
    hex_row = _hex_completeness_row()
    hex_row.update({
        "vdim": 1,
        "extracted": 1,
        "replay": _hex_vdim_replay(1),
    })
    out["hex_completeness"] = [hex_row]
    out["braided_completeness"] = {
        "scope": "all_braided_catalogue_entries_under_equivalence_v1",
        "certified": True,
        "reason": "all parent F tables, raw R solutions, verifier rows, and joint orbits close",
        "parent_f_completeness": True,
        "solution_coverage": {
            "scope": "all_raw_hexagon_solutions_per_certified_f_table",
            "certified": True,
            "reason": "the witnessed hexagon count equals the retained raw R manifest",
            "parent_f_indices": [1],
            "covered_f_indices": [1],
        },
        "quotient": {
            "scope": "catalogue_entries",
            "equivalence": "equivalence@v1:Aut(N)_semidirect_Gauge_on_F_and_R",
            "gauge_action_ruleset": "equivalence@v1-joint-fr-gauge@2",
            "certified": True,
            "route": "exact_joint_aut_gauge_orbits",
            "reason": "exact joint gauge signatures and exhaustive Aut(N) close the quotient",
            "trust": "exact_checker",
            "n_gauge_classes": 1,
            "n_orbits": 1,
            "gauge_classes": [[1]],
            "orbits": [[1]],
            "automorphisms": [["1", "x"]],
            "membership_witnesses": [{
                "source_class": 1,
                "source": 1,
                "automorphism": 1,
                "target_class": 1,
                "target": 1,
            }],
            "membership_replay": {
                "replayed": True,
                "checks": {
                    "complete_joint_key_universe": True,
                    "binding_gauge_classes": True,
                    "binding_edge_cardinality": True,
                    "edge_partition_exhaustive": True,
                    "all_memberships_exact": True,
                    "binding_orbits": True,
                },
            },
            "pairs": [{"pair": 1, "f_k": 1, "r_k": 1}],
            "seconds": 0.1,
        },
        "terminal_verifier": {
            "total": 1, "classified": 1, "rejected": 0, "unresolved": 0,
        },
    }
    return out


def _ring_result_full_data():
    """A supplied exact N/F/R presentation with one positive classifier row."""
    out = _ring_result_solved()
    out["pentagon"] = {"status": "FULL_DATA", "seconds": 0.0}
    out["f_classes"] = []
    out.pop("r4")
    out.pop("f_completeness")
    out["braidings"] = [json.loads(json.dumps(
        _ring_result_braided_complete()["braidings"][0]))]
    return out


def _nocat_grade():
    w = {"file": "nocat/slice_empty.json", "kind": "empty",
         "sha256": "a" * 64, "replayed": True}
    return {
        "scope": "all_categorifications", "route": "gauge_slice_plus_strata",
        "replayed": True, "pivots": 1, "m1_pivots": 1, "strata_pivots": 0,
        "m1": ["a|a|a|a|a|a"], "strata": [],
        "slice_witness": w, "strata_witnesses": [],
    }


def _rejects(doc, validate, why):
    try:
        validate(doc)
    except jsonschema.ValidationError:
        return
    raise AssertionError("off-contract document was ACCEPTED: " + why)


def _schema_definition_reuse():
    """Reuse definition checking, not instance verdicts or semantic checks."""
    def outcome(validate, document):
        try:
            validate(document)
        except jsonschema.ValidationError as exc:
            return (type(exc), exc.message, list(exc.absolute_path),
                    list(exc.absolute_schema_path))
        return None

    documents = [None, {}, [], _spec(), _spec_v2(), _spec_v3_scalar(),
                 _spec_v3_matrix(), _verdicts(), _ring_result_empty()]
    DBS._schema_validator.cache_clear()
    for filename in (
            "spec.schema.json", "spec_v2.schema.json", "spec_v3.schema.json",
            "verdicts.schema.json", "ring_result.schema.json",
            "ring_result_v2.schema.json", "fusion_category_realization.schema.json"):
        definition = DBS.schema(filename)
        expected = [outcome(lambda doc: jsonschema.validate(doc, definition), doc)
                    for doc in documents]
        validator = jsonschema.validators.validator_for(definition)
        with patch.object(validator, "check_schema", wraps=validator.check_schema) as checked:
            for _ in range(2):
                actual = [outcome(lambda doc: DBS._validate_schema(doc, filename), doc)
                          for doc in documents]
                assert actual == expected, filename
            assert checked.call_count == 1, filename

    changed = _spec_v3_scalar()
    DBS.validate_spec_v3(changed)
    changed["unit"] = "not-a-label"
    _rejects(changed, DBS.validate_spec_v3, "mutated input after schema reuse")
    print("db_schema_definition_reuse: all seven drafts/errors preserved; inputs rechecked")


def _quotient_consistency():
    """Full-record consistency controls, not synthetic mathematical proofs."""
    fusion = _ring_result_child_atlas()
    braided = _ring_result_braided_complete()
    braided["braidings"].append(deepcopy(braided["braidings"][0]))
    braided["braidings"][1].update(
        k=2, spec="solved_R2.json", braided_gauge_class=2, braided_equivalence_orbit=2)
    braided["hex_completeness"][0].update(vdim=2, extracted=2, replay=_hex_vdim_replay(2))
    braided["braided_completeness"]["terminal_verifier"].update(total=2, classified=2)
    braided["braided_completeness"]["quotient"].update(
        n_gauge_classes=2, n_orbits=2, gauge_classes=[[1], [2]], orbits=[[1], [2]],
        pairs=[{"pair": i, "f_k": 1, "r_k": i} for i in (1, 2)],
        membership_witnesses=[
            {"source_class": i, "source": i, "automorphism": 1,
             "target_class": i, "target": i} for i in (1, 2)])
    rejected = 0
    for base, section in ((fusion, "f_completeness"), (braided, "braided_completeness")):
        DBS.validate_ring_result(base)
        mutations = [
            lambda q: q["membership_witnesses"].pop(),
            lambda q: q["membership_witnesses"].__setitem__(0, q["membership_witnesses"][1]),
        ] + [lambda q, key=key, value=value:
             q["membership_witnesses"][0].__setitem__(key, value)
             for key in base[section]["quotient"]["membership_witnesses"][0]
             for value in (False, 1.0, 0, 999)]
        for mutate in mutations:
            bad = deepcopy(base)
            mutate(bad[section]["quotient"])
            _rejects(bad, DBS.validate_ring_result, "non-exhaustive or malformed quotient edge")
            rejected += 1

    for base, section in ((fusion, "f_completeness"), (braided, "braided_completeness")):
        bad = deepcopy(base)
        quotient = bad[section]["quotient"]
        for edge in quotient["membership_witnesses"]:
            # Disconnect the merged F orbit, or connect the separated F/R orbits.
            target = edge["source_class"] if section == "f_completeness" else 3 - edge["source_class"]
            edge.update(target_class=target, target=target)
        if section == "f_completeness":
            quotient["cross_chart_memberships"] = []
        _rejects(bad, DBS.validate_ring_result, "declared orbit differs from membership components")
        rejected += 1

    # An empty, completely accounted R locus remains a valid empty quotient.
    empty = deepcopy(braided)
    empty["braidings"] = []
    empty["hex_completeness"] = [_hex_empty_completeness_row()]
    empty["braided_completeness"]["terminal_verifier"].update(total=0, classified=0)
    empty["braided_completeness"]["quotient"].update(
        n_gauge_classes=0, n_orbits=0, gauge_classes=[], orbits=[], pairs=[], membership_witnesses=[])
    DBS.validate_ring_result(empty)
    print("db_schema_quotient_consistency: F/F-R positives and empty R pass; %d negatives rejected" % rejected)


def main():
    _schema_definition_reuse()
    _quotient_consistency()
    DBS.validate_spec(_spec())                                     # positive
    counterexample = os.path.join(
        os.path.dirname(__file__), "fixtures", "fusion_category",
        "r6_013_toric_counterexample.json")
    exact_positive = DBS.validate_spec(json.load(open(counterexample)))
    assert exact_positive["ring"] == "R6_013"
    assert len(exact_positive["F"]) == 501
    constructive_path = os.path.join(
        os.path.dirname(__file__), "fixtures", "fusion_category",
        "r6_015_ds3_subcategory.json")
    constructive = DBS.validate_fusion_realization(
        json.load(open(constructive_path)))
    assert constructive["ring"] == "R6_015"
    assert len(constructive["N"]) == 56
    DBS.validate_verdicts(_verdicts())
    legacy_verdicts = _verdicts()
    legacy = legacy_verdicts["results"]["FR_x__cat_1.json"]
    legacy["verdict"] = "UMTC"
    legacy.pop("pseudo_unitary")
    legacy.pop("unitarizability")
    for field in ("spherical_structure", "spherical_structure_origin",
                  "ribbon_structure", "ribbon_structure_origin",
                  "muger_center_kind", "muger_center_simple_labels",
                  "global_dimension", "fp_global_dimension"):
        legacy.pop(field)
    # Historical UMTC is readable for migration, but carries no current
    # full-unitarizability certificate.
    DBS.validate_verdicts(legacy_verdicts)
    nonpseudo_verdicts = _verdicts()
    nonpseudo = nonpseudo_verdicts["results"]["FR_x__cat_1.json"]
    nonpseudo.update({
        "verdict": "nondegenerate_braided_nonunitary",
        "detail": "braided with trivial center; no ribbon witness",
        "pseudo_unitary": False,
        "unitarizability": "DISPROVED_BY_NON_PSEUDOUNITARITY",
        "spherical_structure": "NOT_SUPPLIED",
        "spherical_structure_origin": "none",
        "ribbon_structure": "NOT_SUPPLIED",
        "ribbon_structure_origin": "none",
        "muger_center_kind": "trivial",
        "muger_center_simple_labels": ["1"],
        "global_dimension": "1", "fp_global_dimension": "2",
    })
    for field in ("twist_h", "twist_h_exact", "twist_h_by_label_exact",
                  "gauss", "gauss_phase_exact",
                  "central_charge_mod_8_exact"):
        nonpseudo.pop(field)
    DBS.validate_verdicts(nonpseudo_verdicts)
    nonpseudo_with_twist = json.loads(json.dumps(nonpseudo_verdicts))
    nonpseudo_with_twist["results"]["FR_x__cat_1.json"]["twist_h"] = [0.0, 0.5]
    _rejects(nonpseudo_with_twist, DBS.validate_verdicts,
             "non-pseudo-unitary bare N/F/R row carries derived twist data")
    nonpseudo_no_center = json.loads(json.dumps(nonpseudo_verdicts))
    nonpseudo_no_center["results"]["FR_x__cat_1.json"].pop("muger_center_kind")
    _rejects(nonpseudo_no_center, DBS.validate_verdicts,
             "non-pseudo-unitary braided tag lacks structured center evidence")
    DBS.validate_ring_result(_ring_result_empty())
    DBS.validate_ring_result(_ring_result_toric_empty())
    DBS.validate_ring_result(_ring_result_toric_global_empty())
    DBS.validate_ring_result(_ring_result_counterexample())
    DBS.validate_ring_result(_ring_result_solved())
    DBS.validate_ring_result(_ring_result_solved(coverage_complete=True))
    DBS.validate_ring_result(_ring_result_solved(quotient_complete=True))
    DBS.validate_ring_result(_ring_result_child_atlas())
    legacy_atlas_r4 = _ring_result_child_atlas()
    legacy_atlas_r4["r4"] = {
        "scope": "main_gauge_slice",
        "dim": 0,
        "vdim": 1,
        "extracted": 1,
        "certified": True,
        "method": "legacy independently computed local main-slice count",
        "trust": "engine",
        "seconds": 0.1,
    }
    DBS.validate_ring_result(legacy_atlas_r4)
    nonradical_atlas = _ring_result_child_atlas()
    nonradical_leaf = nonradical_atlas[
        "f_completeness"]["coverage"]["atlas"]["leaves"][0]
    nonradical_leaf.update({
        "vdim": 2,
        "distinct_points": 1,
        "point_count_method": "trace_form_rank_char0",
        "replay": _trace_vdim_replay(2, 1),
    })
    nonradical_atlas["r4"].update({
        "vdim": 2,
        "vdim_radical": 1,
        "witness": json.loads(json.dumps(nonradical_leaf["witness"])),
        "replay": json.loads(json.dumps(nonradical_leaf["replay"])),
    })
    DBS.validate_ring_result(nonradical_atlas)
    DBS.validate_ring_result(_ring_result_braided_complete())
    hex_witnessed = _ring_result_solved()
    hex_witnessed["hex_completeness"] = [_hex_completeness_row()]
    DBS.validate_ring_result(hex_witnessed)
    hex_empty_witnessed = _ring_result_solved()
    hex_empty_witnessed["hex_completeness"] = [
        _hex_empty_completeness_row()]
    DBS.validate_ring_result(hex_empty_witnessed)
    hex_trace_witnessed = _ring_result_solved()
    trace_hex_row = _hex_completeness_row()
    trace_hex_row.update({
        "vdim": 4,
        "vdim_radical": 1,
        "extracted": 1,
        "method": "exact characteristic-zero trace-form rank",
        "replay": _hex_trace_vdim_replay(4, 1),
    })
    hex_trace_witnessed["hex_completeness"] = [trace_hex_row]
    DBS.validate_ring_result(hex_trace_witnessed)
    hex_toric_witnessed = _ring_result_solved()
    hex_toric_witnessed["hex_completeness"] = [
        _toric_hex_completeness_row()]
    DBS.validate_ring_result(hex_toric_witnessed)
    hex_toric_empty = _ring_result_solved()
    hex_toric_empty["hex_completeness"] = [
        _toric_hex_completeness_row(
            0, "character_relation_contradiction")]
    DBS.validate_ring_result(hex_toric_empty)
    r4_trace_witnessed = _ring_result_solved(coverage_complete=True)
    r4_trace_witnessed["r4"].update({
        "vdim": 4,
        "vdim_radical": 1,
        "method": "exact characteristic-zero trace-form rank",
        "replay": _trace_vdim_replay(4, 1),
    })
    r4_trace_witnessed["f_completeness"]["coverage"]["slice"]["replay"] = (
        r4_trace_witnessed["r4"]["replay"])
    DBS.validate_ring_result(r4_trace_witnessed)
    localized = _ring_result_solved()
    localized["r4"]["localization"] = {
        "scope": "all_m1_1x1_nonzero",
        "model": "rabinowitsch_factors@v1",
        "original_nvars": 5,
        "reduced_nvars": 2,
        "factor_count": 1,
        "zero_dimensional_anchor": False,
        "presolve_finished": True,
    }
    DBS.validate_ring_result(localized)
    DBS.validate_nocat_grade(_nocat_grade())

    spec_negatives = [
        (lambda d: d.pop("F"), "spec missing F"),
        (lambda d: d.__setitem__("schema", "spec@v2"), "spec wrong version"),
        (lambda d: d.__setitem__("N", [["1", "1", "1"]]), "N row is a 3-tuple not [a,b,c,mult]"),
        (lambda d: d.__setitem__("multiplicity_free", "yes"), "multiplicity_free not a bool"),
        (lambda d: d.__setitem__("labels", []), "labels empty"),
        (lambda d: d.__setitem__("labels", ["1", "1"]), "duplicate basis labels"),
        (lambda d: d.__setitem__("labels", ["1", "bad|label"]), "label contains key delimiter"),
        (lambda d: d["N"].append(["1", "1", "1", 2]), "duplicate N key is not aggregated"),
        (lambda d: d["N"].append(["1", "9", "1", 1]), "N key uses an unknown label"),
        (lambda d: d["N"].append(["1", "2", "2", -1]), "negative fusion coefficient"),
        (lambda d: d["N"].append(["1", "2", "2", 2]),
         "multiplicity_free=true with a multiplicity-two channel"),
        (lambda d: d["F"].__setitem__("1|1", {"rat": [1, 1]}), "malformed F key"),
        (lambda d: d["F"].__setitem__("1|1|1|1|1|9", {"rat": [1, 1]}),
         "F key uses an unknown label"),
        (lambda d: d["F"].__setitem__("1|1|1|1|1|1", {"rat": [1, 0]}),
         "zero rational denominator"),
        (lambda d: d["R"].__setitem__(
            "1|1|1", {"coeffs": [1, 0], "re": 0.0, "im": 1.0}),
         "zero polynomial leading coefficient"),
        (lambda d: d["R"].__setitem__(
            "1|1|1", {"coeffs": [1, 0, 1], "re": float("nan"), "im": 1.0}),
         "non-finite root selector"),
        (lambda d: d["F"].__setitem__("k", {"rat": [1]}), "rat not a [p,q] pair"),
        (lambda d: d["F"].__setitem__("k", {"coeffs": [1, 2], "re": 0.0}), "algnum coeffs form missing im"),
        (lambda d: d.__setitem__("extra", 1), "unknown top-level field (v1 is frozen)"),
    ]
    for mut, why in spec_negatives:
        s = _spec(); mut(s); _rejects(s, DBS.validate_spec, why)

    DBS.validate_spec_v2(_spec_v2())                               # v2 positive
    v2 = DBS.spec_to_v2(_spec())                                   # v1 -> v2 embedding
    assert set(v2["F"]) == {"1|1|1|1|1|1|1|1|1|1"} and set(v2["R"]) == {"1|1|1|1|1"}, v2
    assert v2["schema"] == "spec@v2"
    DBS.validate_spec_v2(DBS.spec_to_v2(_spec_v2()))               # v2 passes through
    # R rows are source-basis indices and columns are target-basis indices.
    # This asymmetric shape control is not a based ring; it exists only to
    # make the cross-field schema convention observable before the based-ring
    # gate rejects the scientific proposal.
    oriented_r = _spec_v2()
    next(row for row in oriented_r["N"]
         if row[:3] == ["2", "1", "2"])[3] = 2
    oriented_r["R"]["1|2|2|1|2"] = {"rat": [1, 1]}
    DBS.validate_spec_v2(oriented_r)
    bad_oriented_r = json.loads(json.dumps(oriented_r))
    bad_oriented_r["R"]["1|2|2|2|1"] = {"rat": [1, 1]}
    _rejects(
        bad_oriented_r, DBS.validate_spec_v2,
        "R source-row index is incorrectly bounded by the target space")

    spec_v2_negatives = [
        (lambda d: d.__setitem__("schema", "spec@v1"), "v2 wrong version const"),
        (lambda d: d["F"].__setitem__("2|2|2|2|1|2", {"rat": [1, 2]}),
         "v1-shaped 6-part F key in a v2 doc (embedding is the reader's job)"),
        (lambda d: d["F"].__setitem__("2|2|2|2|1|2|1|1|3|2", {"rat": [1, 2]}),
         "gamma index 3 exceeds N(2,2,2)=2"),
        (lambda d: d["F"].__setitem__("2|2|2|2|1|2|0|1|2|2", {"rat": [1, 2]}),
         "multiplicity index 0 (indices are 1-based)"),
        (lambda d: d["F"].__setitem__("2|2|2|2|1|2|01|1|2|2", {"rat": [1, 2]}),
         "non-canonical index spelling cannot alias a logical matrix entry"),
        (lambda d: d["F"].__setitem__("2|2|9|2|1|2|1|1|2|2", {"rat": [1, 2]}),
         "unknown label in an F key"),
        (lambda d: d["R"].__setitem__("2|2|2|1|x", {"rat": [1, 2]}),
         "non-integer multiplicity index"),
        (lambda d: d["R"].__setitem__("2|2|1|1|2", {"rat": [1, 2]}),
         "R beta index 2 exceeds N(2,2,1)=1"),
    ]
    for mut, why in spec_v2_negatives:
        s = _spec_v2(); mut(s); _rejects(s, DBS.validate_spec_v2, why)

    DBS.validate_spec_v3(_spec_v3_scalar())
    DBS.validate_spec_v3(_spec_v3_matrix())
    DBS.validate_spec_document(_spec())
    DBS.validate_spec_document(_spec_v2())
    DBS.validate_spec_document(_spec_v3_scalar())
    DBS.validate_scalar_spec(_spec())
    DBS.validate_scalar_spec(_spec_v3_scalar())
    _rejects(
        _spec_v2(), DBS.validate_scalar_spec,
        "matrix-indexed legacy v2 is admitted to the scalar checker")
    _rejects(
        _spec_v3_matrix(), DBS.validate_scalar_spec,
        "matrix-indexed v3 is admitted to the scalar checker")
    _rejects(
        {"schema": "spec@v99"}, DBS.validate_spec_document,
        "unknown specification version is admitted")
    duplicate_spec_documents = [
        (
            '{"schema":"spec@v3","schema":"spec@v3"}',
            "top-level duplicate spec member is silently collapsed"),
        (
            '{"schema":"spec@v3","indexing":"scalar@v1",'
            '"ring":"x","cat":"","labels":["1"],"unit":"1",'
            '"N":[["1","1","1",1]],'
            '"F":{"1|1|1|1|1|1":{"rat":[1,1],"rat":[1,1]}},'
            '"R":{},"unrecognised":[],"multiplicity_free":true}',
            "nested duplicate exact-value member is silently collapsed"),
    ]
    for raw, why in duplicate_spec_documents:
        try:
            DBS.loads_spec_document(raw)
        except jsonschema.ValidationError:
            pass
        else:
            raise AssertionError(why)
    spec_v3_scalar_negatives = [
        (lambda d: d.__setitem__("schema", "spec@v1"),
         "v3 exact-root document is mislabeled as a legacy contract"),
        (lambda d: d["F"].__setitem__(
            "x|x|x|x|x|x",
            {"coeffs": [1, 0, 1], "re": 0.0, "im": 1.0}),
         "v3 accepts a finite-decimal root selector"),
        (lambda d: d["F"]["x|x|x|x|x|x"].__setitem__(
            "root_order", "library_iteration_order"),
         "v3 root order is not the exact public order"),
        (lambda d: d["F"]["x|x|x|x|x|x"].__setitem__(
            "root_index", 3),
         "v3 root index exceeds the polynomial degree"),
        (lambda d: d["F"]["x|x|x|x|x|x"].__setitem__(
            "root_index", 2.0),
         "v3 root index is a floating value despite its integral value"),
        (lambda d: d["N"][0].__setitem__(3, 1.0),
         "v3 fusion multiplicity is floating rather than exact integer data"),
        (lambda d: d["F"]["x|x|x|x|x|x"].__setitem__(
            "coeffs", [2, 0, 2]),
         "v3 indexed polynomial is not primitive"),
        (lambda d: d["F"]["x|x|x|x|x|x"].__setitem__(
            "coeffs", [-1, 0, -1]),
         "v3 indexed polynomial has negative leading coefficient"),
        (lambda d: d["F"]["x|x|x|x|x|x"].__setitem__(
            "coeffs", [-1, 0, 1]),
         "v3 indexed polynomial is reducible"),
        (lambda d: d["R"].__setitem__("1|1|1", {"rat": [2, 4]}),
         "v3 rational is not reduced"),
        (lambda d: d["R"].__setitem__("1|1|1", {"rat": [-1, -2]}),
         "v3 rational denominator is not positive"),
        (lambda d: d.__setitem__("indexing", "multiplicity@v2"),
         "v3 indexing declaration disagrees with scalar keys"),
        (lambda d: d["N"].append(["x", "x", "x", 2]),
         "v3 scalar indexing carries multiplicity greater than one"),
    ]
    for mut, why in spec_v3_scalar_negatives:
        s = _spec_v3_scalar()
        mut(s)
        _rejects(s, DBS.validate_spec_v3, why)
    matrix_bad = _spec_v3_matrix()
    matrix_bad["F"]["2|2|2|2|1|2|1|1|3|2"] = {"rat": [1, 2]}
    _rejects(
        matrix_bad, DBS.validate_spec_v3,
        "v3 multiplicity index exceeds its fusion coefficient")

    # Both indexing branches must check every supplied F and R value, even
    # though common object shape and branch-specific coordinates are separate.
    invalid_values = (
        None, True, 1, "1", [], {}, {"rat": [1]}, {"rat": [1, 0]},
        {"rat": [True, 1]}, {"rat": [1.0, 1]}, {"rat": [2, 4]},
        {"rat": [1, 1], "extra": 0},
        {"coeffs": [1, 0, 1], "re": 0.0, "im": 1.0},
        {"coeffs": [1, 0, 1], "root_order": "real_imag_lex_exact@v1",
         "root_index": 3},
    )
    for make_spec in (_spec_v3_scalar, _spec_v3_matrix):
        for table in ("F", "R"):
            for value in invalid_values:
                document = make_spec()
                document[table][next(iter(document[table]))] = value
                _rejects(document, DBS.validate_spec_v3,
                         "invalid exact value accepted by " + table)

    verdict_negatives = [
        (lambda d: d.__setitem__("schema", "verdicts@v2"), "verdicts wrong version"),
        (lambda d: d.pop("results"), "verdicts missing results"),
        (lambda d: d["results"]["FR_x__cat_1.json"].pop("verdict"), "record missing verdict"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__("twist_h", "0.0,0.25"),
         "twist_h a scraped string not an array"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__("gauss", [0.7]), "gauss not a [re,im] pair"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__("pseudo_unitary", False),
         "pseudo-unitary MTC tag contradicts its explicit predicate"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__(
            "unitarizability", "DISPROVED_BY_NON_PSEUDOUNITARITY"),
         "pseudo-unitary MTC carries a non-pseudo-unitarity obstruction"),
        (lambda d: d["results"]["FR_x__cat_1.json"].pop("gauss_phase_exact"),
         "pseudo-unitary MTC omits exact Gauss-phase data"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__(
            "twist_h_exact", ["0", "2/8"]),
         "exact twist uses non-canonical rational syntax"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__(
            "twist_h_exact", ["1/4", "0"]),
         "exact twist fingerprint is not sorted"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__(
            "central_charge_mod_8_exact", "3"),
         "exact central charge disagrees with the Gauss phase"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__(
            "muger_center_kind", "nontrivial"),
         "pseudo-unitary MTC claims a nontrivial center"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__(
            "ribbon_structure", "NOT_SUPPLIED"),
         "pseudo-unitary MTC lacks ribbon structure"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__(
            "muger_center_simple_labels", ["1", "1"]),
         "Muger-center list contains duplicates"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__("time", float("nan")),
         "verdict runtime is non-finite"),
    ]
    for mut, why in verdict_negatives:
        v = _verdicts(); mut(v); _rejects(v, DBS.validate_verdicts, why)

    ring_result_negatives = [
        (lambda d: d["pentagon"].pop("proof"),
         "EMPTY without a proof-admitted no-categorification certificate"),
        (lambda d: d["pentagon"].__setitem__("status", "EMPTY_CANDIDATE"),
         "engine empty candidate promoted to pipeline EMPTY"),
        (lambda d: d["pentagon"]["proof"]["slice"]["replay"].__setitem__("replayed", False),
         "EMPTY whose independent replay failed"),
        (lambda d: d["pentagon"]["proof"]["strata"].__setitem__("pivots", 2),
         "non-exhaustive pivot partition"),
        (lambda d: d["pentagon"]["proof"]["strata"].__setitem__("m1", []),
         "M1 pivot count disagrees with its manifest"),
        (lambda d: d["pentagon"]["proof"]["slice"]["replay"]["checks"].__setitem__(
            "binding_gens_sha256", False),
         "replay=true artifact carries a failed essential check"),
        (lambda d: d["pentagon"]["proof"]["slice"]["witness"].__setitem__(
            "file", "../outside.json"),
         "witness path escapes the run artifact"),
    ]
    for mut, why in ring_result_negatives:
        r = _ring_result_empty(); mut(r); _rejects(r, DBS.validate_ring_result, why)

    toric_result_negatives = [
        (lambda d: d["pentagon"]["proof"]["slice"]["replay"]["checks"].pop(
            "binding_determinant_scope"),
         "toric EMPTY omits the full associator-determinant scope binding"),
        (lambda d: d["pentagon"]["proof"]["slice"]["replay"]["checks"].__setitem__(
            "all_branches_closed", False),
         "toric EMPTY retains a surviving exact branch"),
        (lambda d: d["pentagon"]["proof"]["slice"]["replay"]["checks"].__setitem__(
            "all_surviving_branches_membership_closed", False),
         "toric EMPTY has an unverified surviving-branch membership closure"),
        (lambda d: d["pentagon"]["proof"]["slice"]["replay"]["checks"].__setitem__(
            "branch_partition_exhaustive", False),
         "branch toric EMPTY drops exhaustiveness without a global identity"),
        (lambda d: d["pentagon"]["proof"]["slice"]["replay"]["checks"].update({
            "binding_gens_sha256": True,
            "binding_n_gens": True,
            "binding_bub": True,
            "cofactor_identity_bub_s": True,
        }),
         "toric EMPTY ambiguously matches two replay contracts"),
    ]
    for mut, why in toric_result_negatives:
        r = _ring_result_toric_empty(); mut(r)
        _rejects(r, DBS.validate_ring_result, why)

    toric_global_result_negatives = [
        (lambda d: d["pentagon"]["proof"]["slice"]["replay"]["checks"].pop(
            "binding_global_membership_scope"),
         "global toric EMPTY omits its complete-localization scope binding"),
        (lambda d: d["pentagon"]["proof"]["slice"]["replay"]["checks"].__setitem__(
            "global_localized_ideal_closed", False),
         "global toric EMPTY does not close its complete localized ideal"),
        (lambda d: d["pentagon"]["proof"]["slice"]["replay"]["checks"][
            "global_membership_replay"].__setitem__("replayed", False),
         "global toric EMPTY carries a failed nested cofactor replay"),
        (lambda d: d["pentagon"]["proof"]["slice"]["replay"]["checks"].__setitem__(
            "branch_partition_exhaustive", True),
         "global toric EMPTY also claims an unmaterialized branch partition"),
    ]
    for mut, why in toric_global_result_negatives:
        r = _ring_result_toric_global_empty(); mut(r)
        _rejects(r, DBS.validate_ring_result, why)

    counterexample_negatives = [
        (lambda d: d["gate"].__setitem__("outcome", "DISPROVED"),
         "NOCAT counterexample without a proved based-ring gate"),
        (lambda d: d["pentagon"].__setitem__("n_checked", 257),
         "counterexample verifier count exceeds extracted points"),
        (lambda d: d["pentagon"].__setitem__("n_certified", 2),
         "counterexample certified count exceeds checked points"),
        (lambda d: d["f_classes"].append({
            "k": 2, "spec": "solved_R7_999_2.json", "verdict": "DISPROVED"}),
         "counterexample checked count disagrees with its F-table manifest"),
        (lambda d: d["f_classes"][0].__setitem__("verdict", "UNRESOLVED"),
         "counterexample table lacks a positive exact-checker verdict"),
        (lambda d: d["pentagon"].__setitem__(
            "counterexample_spec", "../solved_R7_999_1.json"),
         "counterexample points outside its run artifact"),
        (lambda d: d.__setitem__("r4", _ring_result_solved()["r4"]),
         "counterexample incorrectly claims a later completeness stage"),
        (lambda d: d.__setitem__("pipeline_status", "UNRESOLVED"),
         "exact NOCAT counterexample is collapsed into an operational status"),
    ]
    for mut, why in counterexample_negatives:
        r = _ring_result_counterexample(); mut(r)
        _rejects(r, DBS.validate_ring_result, why)

    solved_negatives = [
        (lambda d: d.__setitem__(
            "output_authority", "refinement_children"),
         "ring result claims refinement-child authority under the parent-only schema"),
        (lambda d: d["r4"].update({
            "route": DBS.FULL_IDEAL_ATLAS_R4_ROUTE,
            "atlas_leaf_id": "leaf-000001",
        }),
         "a non-atlas result claims an atlas-projected R4 certificate"),
        (lambda d: d["r4"].__setitem__("scope", "all_categorifications"),
         "main-slice R4 relabelled as a global certificate"),
        (lambda d: d["r4"].__setitem__("extracted", 2),
         "R4 slice count disagrees with the extracted manifest"),
        (lambda d: d["f_completeness"].__setitem__("certified", True),
         "overall F completeness asserted without coverage and quotient evidence"),
        (lambda d: d["f_completeness"]["terminal_verifier"].__setitem__("proved", 0),
         "global F verifier accounting disagrees with exact checker rows"),
        (lambda d: d["f_completeness"]["coverage"].__setitem__("route", "chart_cover"),
         "unimplemented chart-cover artifact route"),
    ]
    for mut, why in solved_negatives:
        r = _ring_result_solved(); mut(r); _rejects(r, DBS.validate_ring_result, why)

    hex_negatives = [
        (lambda d: d["hex_completeness"][0].pop("trust"),
         "hexagon completeness omits its trust type"),
        (lambda d: d["hex_completeness"][0]["replay"]["checks"].pop(
            "binding_coefficient_field"),
         "hexagon witness omits its exact coefficient-field binding"),
        (lambda d: d["hex_completeness"][0]["replay"].__setitem__("replayed", False),
         "witnessed hexagon completeness lacks a successful replay"),
        (lambda d: d["hex_completeness"][0].__setitem__("extracted", 3),
         "hexagon completeness count disagrees with extraction"),
    ]
    for mut, why in hex_negatives:
        r = _ring_result_solved()
        r["hex_completeness"] = [_hex_completeness_row()]
        mut(r)
        _rejects(r, DBS.validate_ring_result, why)

    empty_hex_negatives = [
        (lambda d: d["hex_completeness"][0]["replay"]["checks"].pop(
            "binding_gens_hash_encoding"),
         "empty hexagon witness omits its generator-hash encoding"),
        (lambda d: d["hex_completeness"][0]["replay"]["checks"].pop(
            "binding_nvars"),
         "empty hexagon witness omits its variable-count binding"),
        (lambda d: d["hex_completeness"][0]["replay"]["checks"].pop(
            "binding_coefficient_field"),
         "empty hexagon witness omits its exact coefficient field"),
        (lambda d: d["hex_completeness"][0]["replay"]["checks"].pop(
            "binding_bub"),
         "empty hexagon witness omits its independently rebuilt bubble"),
        (lambda d: d["hex_completeness"][0].__setitem__("dim", 0),
         "empty hexagon witness is mislabeled zero-dimensional"),
        (lambda d: d["hex_completeness"][0]["witness"].__setitem__(
            "kind", "vdim"),
         "empty hexagon cofactor replay is paired with a vdim witness"),
        (lambda d: d["hex_completeness"][0]["replay"]["checks"].update({
            "buchberger": True,
            "claim_vdim": True,
            "cofactor_identities": True,
            "membership_reductions": True,
            "standard_monomials": 0,
        }),
         "empty hexagon replay ambiguously matches the vdim contract"),
    ]
    for mut, why in empty_hex_negatives:
        r = _ring_result_solved()
        r["hex_completeness"] = [_hex_empty_completeness_row()]
        mut(r)
        _rejects(r, DBS.validate_ring_result, why)

    trace_hex_negatives = [
        (lambda d: d["hex_completeness"][0]["replay"]["checks"].__setitem__(
            "trace_form_rank", 2),
         "hexagon trace-form rank disagrees with extraction"),
        (lambda d: d["hex_completeness"][0]["replay"]["checks"].pop(
            "binding_point_count_method"),
         "hexagon trace-form count lacks its method binding"),
        (lambda d: d["hex_completeness"][0]["replay"]["checks"].__setitem__(
            "standard_monomials", 3),
         "hexagon replay vdim disagrees with its declared multiplicity count"),
    ]
    for mut, why in trace_hex_negatives:
        r = _ring_result_solved()
        row = _hex_completeness_row()
        row.update({
            "vdim": 4,
            "vdim_radical": 1,
            "extracted": 1,
            "replay": _hex_trace_vdim_replay(4, 1),
        })
        r["hex_completeness"] = [row]
        mut(r)
        _rejects(r, DBS.validate_ring_result, why)

    toric_hex_negatives = [
        (lambda d: d["hex_completeness"][0]["replay"]["checks"].__setitem__(
            "toric_point_count", 3),
         "hexagon Laurent-character count disagrees with extraction"),
        (lambda d: d["hex_completeness"][0]["replay"]["checks"].__setitem__(
            "exact_laurent_character_claim", False),
         "hexagon Laurent-character replay lacks an exact claim"),
        (lambda d: d["hex_completeness"][0]["replay"]["checks"].pop(
            "complete_integer_relation_basis"),
         "hexagon Smith route omits the complete integer relation basis"),
        (lambda d: d["hex_completeness"][0].__setitem__("dim", -1),
         "positive Smith count is mislabeled as an empty variety"),
    ]
    for mut, why in toric_hex_negatives:
        r = _ring_result_solved()
        r["hex_completeness"] = [
            _toric_hex_completeness_row()]
        mut(r)
        _rejects(r, DBS.validate_ring_result, why)

    toric_contradiction_bad = _ring_result_solved()
    toric_contradiction_bad["hex_completeness"] = [
        _toric_hex_completeness_row(
            0, "character_relation_contradiction")]
    toric_contradiction_bad["hex_completeness"][0]["replay"]["checks"].pop(
        "contradiction_constant_nontrivial")
    _rejects(
        toric_contradiction_bad,
        DBS.validate_ring_result,
        "hexagon contradiction route omits its nontrivial constant check")

    localized_negatives = [
        (lambda d: d["r4"]["localization"].__setitem__("scope", "some_units_nonzero"),
         "localized R4 weakens the mathematical all-M1-unit scope"),
        (lambda d: d["r4"]["localization"].__setitem__("reduced_nvars", 6),
         "localized R4 claims more variables after presolve"),
        (lambda d: d["r4"]["localization"].__setitem__("zero_dimensional_anchor", True),
         "localized R4 adds an unjustified zero-dimensional anchor"),
    ]
    for mut, why in localized_negatives:
        r = _ring_result_solved()
        r["r4"]["localization"] = {
            "scope": "all_m1_1x1_nonzero",
            "model": "rabinowitsch_factors@v1",
            "original_nvars": 5,
            "reduced_nvars": 2,
            "factor_count": 1,
            "zero_dimensional_anchor": False,
            "presolve_finished": True,
        }
        mut(r)
        _rejects(r, DBS.validate_ring_result, why)

    global_negatives = [
        (lambda d: d["r4"].__setitem__("trust", "engine"),
         "global F coverage rests on an unreplayed slice count"),
        (lambda d: d["f_completeness"]["coverage"]["slice"]["replay"]["checks"].__setitem__(
            "standard_monomials", 2),
         "global F coverage replay count disagrees with extraction"),
        (lambda d: d["f_completeness"]["coverage"]["strata"].__setitem__("pivots", 2),
         "global F coverage gauge-stratum partition is not exhaustive"),
        (lambda d: d["f_completeness"]["quotient"].update(
            {"certified": True, "route": "trivial"}),
         "nontrivial equivalence quotient mislabeled as trivial"),
    ]
    for mut, why in global_negatives:
        r = _ring_result_solved(coverage_complete=True)
        mut(r)
        _rejects(r, DBS.validate_ring_result, why)

    quotient_negatives = [
        (lambda d: d["f_completeness"]["quotient"].__setitem__(
            "gauge_classes", [[1], [1]]),
         "equivalence quotient repeats one certified table"),
        (lambda d: d["f_completeness"]["quotient"].__setitem__(
            "automorphisms", [["x", "1"]]),
         "equivalence quotient carries a non-unit-fixing permutation"),
        (lambda d: d["f_completeness"]["quotient"].pop(
            "membership_witnesses"),
         "equivalence quotient omits its exhaustive Aut(N) membership witnesses"),
        (lambda d: d["f_completeness"]["quotient"]["membership_witnesses"][0].__setitem__(
            "target_class", 2),
         "equivalence quotient membership names an absent target class"),
        (lambda d: d["f_completeness"]["quotient"]["membership_replay"][
            "checks"].pop("complete_f_key_universe"),
         "equivalence quotient replay omits complete F-coordinate coverage"),
        (lambda d: d["f_completeness"]["quotient"][
            "membership_replay"].__setitem__("replayed", False),
         "equivalence quotient membership replay fails"),
        (lambda d: d["f_completeness"].__setitem__("certified", False),
         "coverage and quotient are certified but overall completeness is false"),
    ]
    for mut, why in quotient_negatives:
        r = _ring_result_solved(quotient_complete=True)
        mut(r)
        _rejects(r, DBS.validate_ring_result, why)

    child_atlas_negatives = [
        (lambda d: d["r4"].pop("atlas_leaf_id"),
         "full-atlas R4 route is detached from its preferred leaf"),
        (lambda d: d["r4"].__setitem__(
            "atlas_leaf_id", "leaf-000002"),
         "full-atlas R4 projection names a nonpreferred chart"),
        (lambda d: d["r4"].__setitem__(
            "method", "generic local count"),
         "full-atlas R4 projection loses its exact route semantics"),
        (lambda d: d["r4"]["witness"].__setitem__(
            "sha256", "f" * 64),
         "full-atlas R4 projection is rebound to another witness"),
        (lambda d: d["r4"]["replay"]["checks"].__setitem__(
            "standard_monomials", 2),
         "full-atlas R4 projection changes its replayed chart count"),
        (lambda d: d["f_completeness"]["coverage"]["atlas"].__setitem__(
            "raw_extracted", 1),
         "child atlas raw count omits one exact table"),
        (lambda d: d["f_completeness"]["coverage"]["atlas"]["leaves"][2].update(
            {"kind": "rank_deficient", "dimension": 0, "extracted": 1,
             "replay": _vdim_replay(1)}),
         "child atlas admits a nonempty rank-deficient residual"),
        (lambda d: d["f_completeness"]["coverage"]["atlas"][
            "solution_origins"][1].__setitem__("leaf_id", "leaf-000001"),
         "child atlas origin count disagrees with its leaf counts"),
        (lambda d: d["f_completeness"]["quotient"].__setitem__(
            "cross_chart_orbits", []),
         "child atlas quotient omits a cross-chart Aut(N) orbit"),
        (lambda d: d["f_completeness"]["quotient"].__setitem__(
            "cross_chart_memberships", []),
         "child atlas quotient omits explicit cross-chart membership edges"),
        (lambda d: d["f_completeness"]["quotient"]["membership_witnesses"][1].__setitem__(
            "target", 1),
         "child atlas membership edge names the wrong target representative"),
        (lambda d: d["f_completeness"]["coverage"]["atlas"]["leaves"][0][
            "replay"]["checks"].__setitem__("standard_monomials", 2),
         "child atlas leaf replay scheme length disagrees with vdim"),
        (lambda d: d["f_completeness"]["coverage"]["atlas"]["leaves"][0].update({
            "vdim": 2,
            "point_count_method": "trace_form_rank_char0",
            "replay": _trace_vdim_replay(2, 2),
        }),
         "child atlas trace-form count disagrees with extracted distinct points"),
        (lambda d: d["f_completeness"]["coverage"]["atlas"].__setitem__(
            "point_count_model", "scheme_length_is_point_count"),
         "child atlas point-count theorem binding is changed"),
    ]
    for mut, why in child_atlas_negatives:
        r = _ring_result_child_atlas()
        mut(r)
        _rejects(r, DBS.validate_ring_result, why)

    braided_negatives = [
        (lambda d: d["braidings"][0].__setitem__(
            "verdict", "future_or_malformed_type"),
         "an unregistered classifier string is counted as a terminal braided type"),
        (lambda d: d["braidings"].append({
            "f_k": 1, "status": "UNRESOLVED",
        }),
         "strict braided closure ignores a non-pair operational residual"),
        (lambda d: d["braidings"][0].__setitem__("k", True),
         "a Boolean is accepted as a raw R-table index"),
        (lambda d: d["braidings"][0].pop("spec"),
         "a terminal raw F/R pair lacks its exact-spec reference"),
        (lambda d: d["braidings"][0].__setitem__("spec", "../outside.json"),
         "a terminal raw F/R pair escapes its artifact directory"),
        (lambda d: d["braidings"][0].pop("pseudo_unitary"),
         "a terminal braided type omits its profile-axis evidence"),
        (lambda d: d["braidings"][0].pop("spherical_structure_origin"),
         "a strict terminal pair omits canonical structure provenance"),
        (lambda d: d["braidings"][0].__setitem__(
            "ribbon_structure_origin", "none"),
         "a strict pseudo-unitary pair contradicts canonical ribbon provenance"),
        (lambda d: d["braidings"][0].__setitem__(
            "verdict", "premodular"),
         "a terminal braided type contradicts its Muger-center evidence"),
        (lambda d: d["braided_completeness"]["solution_coverage"].__setitem__(
            "covered_f_indices", []),
         "braided raw-solution coverage omits a certified parent F table"),
        (lambda d: d["braided_completeness"]["terminal_verifier"].update(
            {"classified": 0, "unresolved": 1}),
         "braided terminal accounting invents an unresolved raw pair"),
        (lambda d: d["braided_completeness"]["quotient"]["pairs"][0].__setitem__(
            "r_k", 2),
         "joint quotient pair manifest is not bound to the raw R index"),
        (lambda d: d["braided_completeness"]["quotient"].__setitem__(
            "gauge_classes", [[1], [1]]),
         "joint quotient repeats a raw F/R pair"),
        (lambda d: d["braidings"][0].__setitem__("braided_gauge_class", 2),
         "raw braiding row names the wrong joint gauge class"),
        (lambda d: d["braided_completeness"]["quotient"].__setitem__(
            "automorphisms", [["x", "1"]]),
         "joint quotient carries a non-unit-fixing permutation"),
        (lambda d: d["braided_completeness"]["quotient"].__setitem__(
            "membership_witnesses", []),
         "joint quotient omits an Aut(N) membership edge"),
        (lambda d: d["braided_completeness"]["quotient"][
            "membership_replay"]["checks"].pop(
                "complete_joint_key_universe"),
         "joint quotient replay omits complete F/R-coordinate coverage"),
        (lambda d: d["braided_completeness"]["quotient"][
            "membership_replay"].__setitem__("replayed", False),
         "joint quotient membership replay fails"),
        (lambda d: d["braided_completeness"].__setitem__(
            "parent_f_completeness", False),
         "braided completeness is detached from its global F parent"),
        (lambda d: d["braided_completeness"].__setitem__("certified", False),
         "all braided obligations are closed but the conjunction is false"),
    ]
    for mut, why in braided_negatives:
        r = _ring_result_braided_complete()
        mut(r)
        _rejects(r, DBS.validate_ring_result, why)

    # Positive and materialized pair rows have the same fail-closed v2 contract
    # in ordinary SOLVED/F_PRESENT lanes as they do under the stronger global
    # braided-completeness request.
    ordinary_positive = _ring_result_solved()
    ordinary_positive["braidings"] = [json.loads(json.dumps(
        _ring_result_braided_complete()["braidings"][0]))]
    DBS.validate_ring_result(ordinary_positive)
    supplied_f_positive = json.loads(json.dumps(ordinary_positive))
    supplied_f_positive["pentagon"] = {
        "status": "F_PRESENT", "n_certified": 1, "seconds": 0.0,
    }
    supplied_f_positive.pop("r4")
    supplied_f_positive.pop("f_completeness")
    DBS.validate_ring_result(supplied_f_positive)
    ordinary_future = _ring_result_solved()
    ordinary_future["braidings"] = [{
        "f_k": 1,
        "k": 1,
        "spec": "future_R1.json",
        "verdict": "future_scientific_tag",
        "detail": "not admitted by ring_result@v2",
        "seconds": 0.1,
    }]
    # An ordinary OK may retain this nonterminal R attempt because its proved F
    # parent remains valid; the row has no category-admission authority.
    DBS.validate_ring_result(ordinary_future)
    unconditional_braided_negatives = [
        (lambda d: d["braidings"][0].pop("pseudo_unitary"),
         "ordinary positive row bypasses current profile validation"),
        (lambda d: d["braidings"][0].pop("detail"),
         "ordinary positive row lacks its exact classifier detail"),
        (lambda d: d["braidings"][0].__setitem__("k", True),
         "ordinary materialized pair uses a Boolean child index"),
        (lambda d: d["braidings"][0].__setitem__("f_k", 2),
         "ordinary pair is detached from its proved F parent"),
        (lambda d: d["braidings"][0].__setitem__(
            "spec", "../outside.json"),
         "ordinary materialized pair escapes its artifact directory"),
        (lambda d: d["braidings"].append(json.loads(json.dumps(
            d["braidings"][0]))),
         "ordinary materialized pairs repeat one F/R coordinate"),
    ]
    for mut, why in unconditional_braided_negatives:
        r = json.loads(json.dumps(ordinary_positive))
        mut(r)
        _rejects(r, DBS.validate_ring_result, why)

    full_positive = _ring_result_full_data()
    DBS.validate_ring_result(full_positive)
    full_data_negatives = [
        (lambda d: d.__setitem__("braidings", []),
         "FULL_DATA/OK has no terminal classifier row"),
        (lambda d: d["braidings"].append(dict(
            d["braidings"][0], k=2, spec="verified_second.json")),
         "FULL_DATA/OK has more than one positive classifier row"),
        (lambda d: d["braidings"][0].pop("muger_center_kind"),
         "FULL_DATA positive row bypasses current profile validation"),
    ]
    for mut, why in full_data_negatives:
        r = _ring_result_full_data()
        mut(r)
        _rejects(r, DBS.validate_ring_result, why)
    for tag in (
            "DISPROVED", "INPUT_INCOMPLETE", "INPUT_INVALID", "GATE_FAILED",
            "UNRESOLVED", "UNSUPPORTED", "ERROR", "future_scientific_tag"):
        r = _ring_result_full_data()
        r["braidings"][0]["verdict"] = tag
        _rejects(
            r, DBS.validate_ring_result,
            "FULL_DATA/OK admits nonpositive classifier tag %s" % tag)

    requested_without_braided = _ring_result_solved(quotient_complete=True)
    requested_without_braided["env"] = {
        "global_braided_completeness_requested": True,
    }
    _rejects(
        requested_without_braided, DBS.validate_ring_result,
        "global braided-completeness mode returns OK without a joint certificate")

    requested_without_f_coverage = _ring_result_solved()
    requested_without_f_coverage["env"] = {
        "global_f_coverage_requested": True,
    }
    _rejects(
        requested_without_f_coverage, DBS.validate_ring_result,
        "global F-coverage mode returns OK without a global certificate")
    malformed_request_type = _ring_result_solved()
    malformed_request_type["env"] = {
        "global_f_coverage_requested": "1",
    }
    _rejects(
        malformed_request_type, DBS.validate_ring_result,
        "scientific request is serialized as an advisory string")

    requested_without_f_quotient = _ring_result_solved(
        coverage_complete=True)
    requested_without_f_quotient["env"] = {
        "global_f_completeness_requested": True,
    }
    _rejects(
        requested_without_f_quotient, DBS.validate_ring_result,
        "global F-completeness mode returns OK without a certified quotient")

    requested_wrong_coverage_route = _ring_result_solved(
        quotient_complete=True)
    requested_wrong_coverage_route["env"] = {
        "global_f_coverage_requested": True,
        "global_f_completeness_requested": True,
        "f_coverage_route": "full_ideal_atlas",
    }
    _rejects(
        requested_wrong_coverage_route, DBS.validate_ring_result,
        "full-ideal-atlas request returns OK with a different coverage route")

    requested_complete = _ring_result_child_atlas()
    requested_complete["env"] = {
        "global_f_coverage_requested": True,
        "global_f_completeness_requested": True,
        "f_coverage_route": "full_ideal_atlas",
    }
    DBS.validate_ring_result(requested_complete)
    DBS.validate_ring_result(_ring_result_trivial_complete())
    malformed_trivial_request = _ring_result_trivial_complete()
    malformed_trivial_request.pop("env")
    malformed_trivial_request["object"]["N"] = []
    _rejects(
        malformed_trivial_request, DBS.validate_ring_result,
        "certified trivial coverage lacks the tensor-unit fusion tensor")

    grade_negatives = [
        (lambda d: d.__setitem__("m1", []), "KB NOCAT grade loses its M1 manifest"),
        (lambda d: d["slice_witness"].__setitem__("replayed", False),
         "KB NOCAT grade carries an unreplayed witness"),
        (lambda d: d["slice_witness"].__setitem__("file", "../outside.json"),
         "KB NOCAT grade witness escapes its artifact"),
    ]
    for mut, why in grade_negatives:
        g = _nocat_grade(); mut(g); _rejects(g, DBS.validate_nocat_grade, why)

    solved_negatives = [
        (lambda d: d["pentagon"].__setitem__("n_certified", 0),
         "OK with zero checker-certified F-tables"),
        (lambda d: d["f_classes"][0].__setitem__("verdict", "DISPROVED"),
         "n_certified disagrees with checker verdict manifest"),
    ]
    for mut, why in solved_negatives:
        r = _ring_result_solved(); mut(r); _rejects(r, DBS.validate_ring_result, why)

    n = (len(spec_negatives) + len(spec_v2_negatives) + 1 +
         len(duplicate_spec_documents) +
         len(spec_v3_scalar_negatives) + 1 + 4 * len(invalid_values) +
         len(verdict_negatives) +
         len(ring_result_negatives) + len(toric_result_negatives) +
         len(counterexample_negatives) +
         len(grade_negatives) + len(solved_negatives) +
         len(hex_negatives) + len(empty_hex_negatives) +
         len(trace_hex_negatives) +
         len(braided_negatives) +
         len(unconditional_braided_negatives) +
         len(full_data_negatives) + 8 +
         len(child_atlas_negatives) + 7)
    print("db_schema_test: all contract assertions pass "
          "(legacy v1/v2 plus exact-root v3 positives valid, "
          "%d off-contract rejected)" % n)


if __name__ == "__main__":
    if sys.argv[1:] == ["--cross-language-routing"]:
        cross_language_routing_gate()
    elif sys.argv[1:]:
        raise SystemExit(
            "usage: db_schema_test.py [--cross-language-routing]")
    else:
        main()
