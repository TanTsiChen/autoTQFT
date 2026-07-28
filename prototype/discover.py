"""End-to-end generative discovery loop L0 -> L1 -> L2 (ADR 0008 §3).

Given a rank (and multiplicity bound), run the legacy Python object pipeline and
emit a checker-verified candidate cover.  A global classification claim requires
both exhaustive L0/L1/L2 enumeration and a complete equivalence quotient:

  L0  enumerate every fusion ring of the rank             (`fusion_rings`, exhaustive)
  L1  propose and verify F-tables; close count/strata/quotient when possible
  L2  propose and verify R-tables; close the distinct count when possible

Each step is an untrusted proposer whose tables the exact checkers certify.  A
zero-dimensional ideal is not by itself an exhaustive enumeration certificate,
and equality of modular data is not a complete equivalence decision.  Consequently
this module reports COMPLETE only when every ring count and the final quotient are
certified.  Otherwise it retains the verified candidates and reports the missing
obligation explicitly.  The Julia exact-core pipeline is the production authority.

Honesty: a ring whose pentagon/hexagon ideal the tooling cannot yet certify
0-dimensional (or cannot solve/enumerate) is reported UNRESOLVED and counted
separately -- never silently dropped or reported as "no modular object". The rank is fully
classified (`complete`) only when every ring enumeration and the final equivalence
quotient resolve.

Historical validation (rank 2): 2 fusion rings -> 4 pseudo-unitary modular rank-2 candidates (semion c=1,
anti-semion c=-1, Fibonacci c=14/5, Fibonacci-conjugate c=-14/5), reproducing the
Rowell-Stong-Wang candidate set. This early Python driver treats non-unitary Yang-Lee
outside its terminal modular filter; the current project profile classifies non-unitary
objects and uses the Julia exact core.
"""
import multiprocessing as mp
import queue

import fusion_rings as L0
import completeness as L1
import braid_completeness as L2
import identity as ID
import characterize as R5
import verify_fusion_category as FC
import verify_braided as BR


def _fusion_key(spec):
    """A short, relabel-invariant fingerprint of the fusion ring (for display)."""
    return ID.canonical_form(spec)[1]


def _enumeration_closed(result, complete_outcome, none_outcome):
    """A layer closes only with a terminal theorem and a certified count."""
    return (result["outcome"] in (complete_outcome, none_outcome) and
            bool(result.get("count_certified", False)))


def _resolve_ring(ring):
    """Run L1 then L2 for one ring and retain every verified modular witness.

    The returned entry separately records whether each enumeration count closed;
    candidate production continues even when the global completeness claim remains
    unresolved.  A child process lets an operational budget stop a frontier case
    without turning that stop into a scientific verdict.
    """
    cat = L1.enumerate_categorifications(ring)
    cat_closed = _enumeration_closed(cat, L1.COMPLETE, L1.NONE)
    cat_count_certified = bool(cat.get("count_certified", False))
    entry = {"fusion": _fusion_key(ring), "categorify": cat["outcome"],
             "categorify_rung": cat.get("rung"), "braidings": [],
             "n_categorifications": cat.get("n_categorifications", 0),
             "modular_gauss_phases": [], "unresolved": not cat_closed,
             "categorification_enumeration_complete": cat_closed,
             "enumeration_complete": cat_closed,
             "count_certified": cat_count_certified}
    modular_presentations = []
    for f in cat.get("witnesses", []):
        fc = FC.as_fusion_spec(ring)
        fc["f_symbols"] = f
        br = L2.enumerate_braidings(fc)
        br_closed = _enumeration_closed(br, L2.COMPLETE, L2.NONE)
        br_count_certified = bool(br.get("count_certified", False))
        entry["braidings"].append({"outcome": br["outcome"], "rung": br.get("rung"),
                                   "n_braidings": br.get("n_braidings", 0),
                                   "n_modular": br.get("n_modular", 0),
                                   "enumeration_complete": br_closed,
                                   "count_certified": br_count_certified})
        if not br_closed:
            entry["unresolved"] = True
        # Keep the logical obligations separate: a distinct-count theorem can
        # remain true while a stratum or quotient obligation is unresolved.
        entry["enumeration_complete"] = entry["enumeration_complete"] and br_closed
        entry["count_certified"] = (
            entry["count_certified"] and br_count_certified)
        for w in br.get("witnesses", []):
            if not w["modular"]:
                continue
            spec = BR.as_braided_spec(fc)
            spec["r_symbols"] = w["r_symbols"]
            modular_presentations.append(
                (entry["fusion"], w["gauss_phase"], spec))
            entry["modular_gauss_phases"].append(w["gauss_phase"])
    return entry, modular_presentations


def _resolve_ring_child(ring, q):
    q.put(_resolve_ring(ring))


def discover(rank, fusion_multiplicity_upper_bound=1, time_budget=0):
    """Build a verified candidate cover at `rank`. Each ring gets up to `time_budget` seconds of a
    child process; a ring that exceeds it (a genuine Groebner frontier) is reported
    UNRESOLVED and counted separately -- never silently dropped, never a hang. Set
    `time_budget=0` to disable the operational limit while retaining child
    isolation; `None` runs in-process for focused debugging."""
    if time_budget is not None and time_budget < 0:
        raise ValueError("time_budget must be nonnegative or None")
    rings = L0.enumerate_fusion_rings(
        rank, fusion_multiplicity_upper_bound)["rings"]
    entries = []
    modular_presentations = []             # (fusion_key, Gauss phase, spec) per pseudo-unitary MTC
    n_unresolved = 0
    n_uncertified = 0                                    # resolved but count not independently certified
    ctx = mp.get_context("fork")
    for ring in rings:
        if time_budget is None:
            entry, ring_modular = _resolve_ring(ring)
        else:
            q = ctx.Queue()
            p = ctx.Process(target=_resolve_ring_child, args=(ring, q))
            p.start()
            p.join(None if time_budget == 0 else time_budget)
            if p.is_alive():                   # operational watchdog: mark UNRESOLVED
                p.terminate()
                p.join()
                entry = {"fusion": _fusion_key(ring), "categorify": "UNRESOLVED (time budget)",
                         "categorify_rung": None, "braidings": [], "n_categorifications": 0,
                         "modular_gauss_phases": [], "unresolved": True,
                         "categorification_enumeration_complete": False,
                         "enumeration_complete": False, "count_certified": False}
                ring_modular = []
            else:
                try:
                    entry, ring_modular = q.get(timeout=1)
                except queue.Empty:
                    entry = {"fusion": _fusion_key(ring),
                             "categorify": "UNRESOLVED (worker exited without result)",
                             "categorify_rung": None, "braidings": [],
                             "n_categorifications": 0, "modular_gauss_phases": [],
                             "unresolved": True,
                             "categorification_enumeration_complete": False,
                             "enumeration_complete": False, "count_certified": False}
                    ring_modular = []
        modular_presentations.extend(ring_modular)
        if entry["unresolved"]:
            n_unresolved += 1
        if not entry["count_certified"]:
            n_uncertified += 1
        entries.append(entry)

    # Quotient only by an explicit, exactly checked gauge witness.  Equal modular
    # data is necessary but not sufficient for equivalence (Mignard-Schauenburg);
    # an indeterminate collision is retained as a separate representative and marks
    # the quotient incomplete.  This produces a cover without silently merging a
    # potentially distinct object.
    distinct = []
    quotient_certified = True
    quotient_ambiguities = []
    for fkey, c, spec in modular_presentations:
        merged = False
        for fk, rep in distinct:
            if fkey != fk:
                continue
            modular = ID.modular_equivalent(spec, rep)
            if modular["outcome"] == ID.DISTINCT:
                continue
            gauge = ID.gauge_equivalent(spec, rep)
            if gauge["outcome"] == ID.EQUIVALENT:
                merged = True
                break
            quotient_certified = False
            quotient_ambiguities.append({
                "fusion": fkey,
                "reason": "same or undecided modular data without a complete gauge-equivalence verdict",
            })
        if not merged:
            distinct.append((fkey, spec))

    # R5: characterize each distinct pseudo-unitary MTC (invariants + type flags + relations).
    catalog = []
    for fkey, spec in distinct:
        ch = R5.characterize(spec)
        rel = ch.get("relations") or {}
        galois = rel.get("twist_galois_signature", {})
        catalog.append({"fusion": fkey,
                        "central_charge_mod_8": ch["invariants"]["central_charge_mod_8"],
                        "gauss_phase": ch["invariants"]["gauss_phase"],
                        "named_family": rel.get("named_family"),
                        "prime": rel.get("factorization", {}).get("prime"),
                        "twist_galois_orbit_size": galois.get("twist_orbit_size")})

    presentation_complete = n_unresolved == 0 and n_uncertified == 0
    classification_complete = presentation_complete and quotient_certified
    return {"rank": rank,
            "fusion_multiplicity_upper_bound":
                fusion_multiplicity_upper_bound,
            "catalog": catalog,
            "operational_time_limit_seconds": time_budget,
            "n_fusion_rings": len(rings), "n_rings_unresolved": n_unresolved,
            "n_rings_count_uncertified": n_uncertified,
            "presentation_enumeration_complete": presentation_complete,
            "classification_quotient_certified": quotient_certified,
            "classification_quotient_ambiguities": quotient_ambiguities,
            "complete": classification_complete,
            "fully_certified": classification_complete,
            "n_modular_presentations_found": len(modular_presentations),
            "n_modular_candidate_classes": len(distinct),
            "distinct_dedup": "only exact gauge witnesses merge candidates; unresolved "
                              "same-modular-data collisions remain separate",
            "entries": entries}


if __name__ == "__main__":
    import sys

    for rank in (int(a) for a in (sys.argv[1:] or ["2"])):
        cat = discover(rank)
        if not cat["presentation_enumeration_complete"]:
            status = "%d ring(s) UNRESOLVED" % cat["n_rings_unresolved"]
        elif not cat["classification_quotient_certified"]:
            status = "UNRESOLVED (equivalence quotient not certified)"
        elif cat["fully_certified"]:
            status = "COMPLETE (E3 cross-confirmed)"
        else:
            status = "UNRESOLVED"
        print("rank %d: %d fusion rings -> %d pseudo-unitary MTC presentations found "
              "(%d candidate classes)  [%s]"
              % (rank, cat["n_fusion_rings"], cat["n_modular_presentations_found"],
                 cat["n_modular_candidate_classes"], status))
        for e in cat["entries"]:
            if e["unresolved"]:
                tag = "UNRESOLVED"
            else:
                tag = "%s (%d cat%s)" % (e["categorify"], e["n_categorifications"],
                                         "" if e["count_certified"] else ", E2")
            print("    fusion %-10s %-24s MTC_pseudounitary gauss=%s"
                  % (e["fusion"][:10], tag,
                     [str(c)[:16] for c in e["modular_gauss_phases"]]))
