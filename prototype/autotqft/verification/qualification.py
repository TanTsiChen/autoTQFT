"""Decide supported topological interpretations of an already verified NF/NFR.

No caller-selected profile or proposed Gram/twist is required. The mathematical
operation assumes complete category coherence; the retained-category entry owns
that original proof. It does not decide all braidings on an NF or a microscopic
realization. Each conclusion names its subject and its remaining uncertainty.
"""

import logging
import math
from pathlib import Path
import subprocess
import time

from autotqft.backends import julia_process
from autotqft.evidence import category_contract as CONTRACT, exact_json as JSON
from autotqft.verification.environment import scrub_source_blind


GENERAL_PROFILE = "unitary-braided@v1"
DIRECT_BRANCHES = {
    "bosonic_modular": ("bosonic_unitary_modular", "simple_objects"),
    "fermionic_anyon": ("fermionic_super_modular", "fermion_orbits"),
}
TORUS_STRUCTURES = ("00", "01", "10", "11")


def modular_block(data, basis):
    """The physical matrix block in the producer's basis, never the singular parent S."""
    if basis == "fermion_orbits":
        return data.get("reduced"), "twist_squares", "topological_T_squared"
    if basis == "simple_objects":
        return data, "twists", "topological_T"
    raise ValueError("Unknown modular basis.")


def ribbon_s_convention(basis):
    """Orientation used by Verify.ribbon_S_matrix for the given braiding."""
    orientation = ("Forward S uses the normalized quantum trace of the double braiding "
                   "of dual(a) with b, with a the row label and b the column label. "
                   "Inverse means the inverse of this S.")
    if basis == "fermion_orbits":
        return (orientation + " The unitary orbit S is sqrt(2) times the representative "
                "block of the normalized premodular S.")
    return orientation


def observable_index(data, base, *, basis, s_convention=None):
    """Paths to available predictions in an original, interpreted report."""
    out = {}

    def point(name, source, path, key, **convention):
        if source.get(key) is not None:
            out[name] = {"path": path + [key], **convention}

    if basis == "spin_sectors":
        point("closed_surface_dimension", data, base, "sectors", genus=1, spin_surface_required=True)
        point("spin_mapping_class", data, base, "maps")
    else:
        fermionic = basis == "fermion_orbits"
        block = data.get("reduced") if fermionic else data
        path = base + (["reduced"] if fermionic else [])
        if isinstance(block, dict):
            point("S", block, path, "normalized_S", basis=basis)
            if "S" in out and s_convention:
                out["S"]["convention"] = s_convention
            point("twists", block, path, "twist_squares" if fermionic else "twists", power=2 if fermionic else 1)
            point("topological_spins", block, path, "topological_spins_mod_half" if fermionic
                  else "topological_spins_mod_1", period=0.5 if fermionic else 1)
            for name in ("quantum_dimensions", "total_quantum_dimension"):
                point(name, block, path, name, basis=basis)
            if fermionic:
                point("orbit_fusion", block, path, "N")
        if fermionic:
            point("closed_surface_dimension", data, base, "torus_ground_space", genus=1, spin_surface_required=True)
        else:
            key = "closed_surface_ground_space" if "closed_surface_ground_space" in data else "closed_surface_dimensions"
            point("closed_surface_dimension", data, base, key)
    point("tee_gamma", data, base, "topological_entanglement_entropy")
    if basis == "fermion_orbits":
        point("chiral_central_charge", data, base, "chiral_central_charge_mod_half", meaning="congruence_mod_half")
    else:
        point("chiral_central_charge", data, base, "chiral_central_charge_mod_8", meaning="congruence_mod_8")
    return out


def closed_surface_predictions(data):
    """Expose only exact positive integer dimensions indexed by genus."""
    examples = []
    for genus, value in enumerate(data.get("closed_surface_dimensions", [])):
        if (isinstance(value, dict) and set(value) == {"rat"} and
                isinstance(value["rat"], list) and len(value["rat"]) == 2 and
                type(value["rat"][0]) is int and value["rat"][0] > 0 and value["rat"][1] == 1):
            examples.append({"genus": genus, "dimension": value["rat"][0]})
    return {"examples": examples,
            "assumptions": "A gapped topological regime on a closed connected oriented vacuum surface without punctures, boundaries or defects; not exact finite-lattice degeneracy."}


def direct_interpretation(report):
    """Read the producer's decision; never classify a serialized report again."""
    return report.get("physical", {"status": "unsupported",
        "reason": "This saved qualification predates deterministic physical selection; recompute from its original category."})


def direct_selection(report):
    """Read the selected producer data without changing its scientific meaning."""
    decision = direct_interpretation(report)
    data = report["interpretations"][decision["branch"]]["data"] if decision["status"] == "interpreted" else None
    return decision, data


def _retain_charge(data, *, fermionic):
    """Publish a central-charge congruence only with its own exact phase."""
    from fractions import Fraction
    from autotqft.backends import exact_algebraic

    key = "chiral_central_charge_mod_half" if fermionic else "chiral_central_charge_mod_8"
    if key not in data:
        return
    try:
        value = data[key]
        exact_algebraic.validate_literal(value)
        charge = Fraction(*value["rat"])
        if fermionic:
            check = data["reduced"]["checks"]["central_charge"]
            phase = check["exp_minus_4pi_i_c"]
            proved = check["outcome"] == "PROVED" and check["common_exponent"] == 24
            period, turns = Fraction(1, 2), (-2 * charge) % 1
        else:
            phase = data["multiplicative_central_charge"]
            proved = True
            period, turns = 8, charge / 8
        if proved and 0 <= charge < period:
            root = exact_algebraic.root_of_unity_data(exact_algebraic.decode(phase))
            if root is not None and root[1] == turns:
                return
    except (KeyError, TypeError, ValueError, ArithmeticError,
            exact_algebraic.ProductExactAlgebraicOperationalUnavailable):
        pass
    del data[key]
    data["central_charge_unavailable"] = "The exact phase did not establish the proposed residue."


def physical_decision(report):
    """Finish the deterministic calculation using its own exact qualification results."""
    def unavailable(status, reason):
        return {"status": status, "reason": reason}

    if report["scope"] != "fixed_NF_and_given_braiding":
        return unavailable("unsupported", "Direct anyon data require a complete N/F/R presentation.")
    if report["status"] != "evaluated":
        return unavailable("unresolved", report["reason"])
    unitary = report["unitarizable"]
    if unitary["value"] is False:
        return unavailable("inapplicable", unitary["reason"])
    branches = report["interpretations"]
    if all(branches[name]["status"] == "DISPROVED" for name in DIRECT_BRANCHES):
        return unavailable("inapplicable", "The transparent sector is neither trivial nor sVec.")
    positive = [name for name in DIRECT_BRANCHES if branches[name]["status"] == "PROVED"]
    if len(positive) != 1 or unitary["value"] is not True:
        return unavailable("unresolved", unitary["reason"])
    name, = positive
    if name == "fermionic_anyon":
        orbits = report["checks"]["fermion_orbits"]
        if orbits["outcome"] != "PROVED":
            return unavailable("unresolved", orbits["reason"])
    theory, basis = DIRECT_BRANCHES[name]
    data = branches[name]["data"]
    _retain_charge(data, fermionic=name == "fermionic_anyon")
    block, diagonal, _ = modular_block(data, basis)
    rank = len(block[diagonal])
    if basis == "simple_objects":
        block["vacuum_index"] = data["labels"].index(data["unit"])
        data["closed_surface_ground_space"] = closed_surface_predictions(data)
    observables = observable_index(data, ["interpretations", name, "data"], basis=basis,
                                   s_convention=ribbon_s_convention(basis))
    return {"status": "interpreted", "branch": name, "type": theory, "basis": basis,
            "observables": observables, "matrix_dimension": rank, "S_path": observables["S"]["path"],
            "T_squared_diagonal_path" if basis == "fermion_orbits" else "T_diagonal_path":
                observables["twists"]["path"]}


def check_spin_embedding(parent, extension, embedding):
    """Check a supplied same-fusion-basis embedding of two complete N/F/R inputs.

    Object order, annotations, scalar/matrix one-channel encodings, explicit
    zeros in N, implicit unit entries and exact field encodings are immaterial.
    Nontrivial gauge transport must be supplied in the input coordinates; this
    operation neither searches for nor disproves another possible embedding.
    The native spin operation separately checks the full fermion centralizer.
    """
    if (type(embedding) is not dict or set(embedding) != set(parent["labels"]) or
            any(type(a) is not str for a in embedding.values()) or
            len(set(embedding.values())) != len(embedding) or
            not set(embedding.values()) <= set(extension["labels"]) or
            embedding[parent["unit"]] != extension["unit"]):
        raise ValueError("spin refinement needs an injective unit-preserving map of every parent simple")
    selected = set(embedding.values())
    fusion = CONTRACT.fusion_coefficients
    if {tuple(embedding[a] for a in k):v for k,v in fusion(parent["labels"],parent["N"]).items()} != {
            k:v for k,v in fusion(extension["labels"],extension["N"]).items() if k[0] in selected and k[1] in selected}:
        raise ValueError("supplied spin embedding does not preserve the full fusion products")
    for table,arity,width in (("F",6,4),("R",3,2)):
        views = []
        for spec,transport in ((parent,embedding),(extension,{a:a for a in extension["labels"]})):
            rows = {}
            for key,value in CONTRACT.iter_symbol_coordinates(spec,table):
                parts = key.split("|")
                labels = [transport[a] for a in parts[:arity]]
                if not set(labels) <= selected:
                    continue
                indices = parts[arity:] if spec["indexing"] == "multiplicity@v2" else ["1"]*width
                rows["|".join(labels+indices)] = value
            views.append(dict(spec,unit=extension["unit"],indexing="multiplicity@v2",**{table:rows}))
        if not CONTRACT.same_symbol_coordinates(*views,table):
            raise ValueError("supplied same-basis spin embedding does not preserve " + table)
    return [embedding[a] for a in parent["labels"]]


def qualify(spec, *, braided, metric_check=None, gram=None, seconds=None, progress=None):
    """Qualify the fixed category by existing exact structural mathematics.

The optional allowance bounds this operation, not category validity. Negative
metric trials never imply non-unitarizability. A state-sum interpretation names
the center as its bulk subject, not a silent substitution for the supplied R.
Like the assumed coherence proof, an optional positive metric_check must already
have been checked on this exact presentation and scope. The public evidence
entry owns that association; this conditional mathematical call does not retain
or authenticate evidence. A raw gram is instead checked in this operation.
"""
    return _qualify(spec, braided=braided, metric_check=metric_check, gram=gram,
                    seconds=seconds, progress=progress)


def qualify_spin(extension, *, fermion, parent_labels, metric_check=None, gram=None, seconds=None, progress=None):
    """Torus spin data conditional on a complete extension and parent embedding.

    The selected labels must be the fermion's entire centralizer. The public
    original-proof entry checks their same-basis N/F/R association; this call
    qualifies the extension and computes sectors, never searches for one.
    """
    if type(fermion) is not str or fermion not in extension["labels"]:
        raise ValueError("selected fermion must be an extension simple label")
    if (type(parent_labels) is not list or not parent_labels or
            any(type(a) is not str for a in parent_labels) or
            len(set(parent_labels)) != len(parent_labels) or
            not set(parent_labels) <= set(extension["labels"])):
        raise ValueError("parent embedding needs distinct extension simple labels")
    return _qualify(extension, braided=True, metric_check=metric_check, gram=gram,
                    seconds=seconds, progress=progress,
                    spin_selection={"fermion":fermion,"parent_labels":parent_labels})


def _native_failure(completed):
    """Keep machine diagnostics local. Only known mathematical messages can travel."""
    logging.getLogger(__name__).debug("Julia qualification stderr: %r", completed.stderr)
    status = julia_process.process_failure_detail(completed.returncode)
    # Keep complete, static input diagnostics. Arbitrary Julia exception text
    # may contain the staged input path, the command or a backtrace.
    diagnostics = (
        "exact rational denominator must be positive",
        "exact rational value must be reduced",
        "rational numerator and denominator must be integers (not booleans)",
        "algebraic root index must be an integer (not a boolean)",
        "selected object does not have fermionic twist and dimension",
        "supplied parent is not the full fermion centralizer",
        "extension is not minimal",
    )
    for line in (completed.stderr or b"").splitlines():
        if line.startswith(b"ERROR: "):
            message = line.removeprefix(b"ERROR: ").removeprefix(b"LoadError: ").decode("utf-8", "replace")
            if message in diagnostics:
                return f"Julia qualification failed ({status}). {message[0].upper() + message[1:]}."
            break
    return f"Julia qualification failed ({status})."


def _qualify(spec, *, braided, metric_check, gram, seconds, progress, spin_selection=None):
    if type(braided) is not bool:
        raise TypeError("qualification requires an explicit complete NF/NFR scope")
    if seconds is not None and (type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds <= 0):
        raise ValueError("qualification seconds must be positive and finite or omitted")
    # Validate the presentation in memory. The exact encoder rejects float
    # literals and non-string keys without building a second decoded F/R table.
    CONTRACT.validate_complete_spec_v3(spec, braided=braided)
    inputs = {"spec.json": JSON.canonical_bytes(spec)}
    options = {}
    if gram is not None:
        if metric_check is not None or type(gram) is not dict:
            raise ValueError("Supply either exact Gram blocks or an already checked metric.")
        gram = JSON.loads_source_json(JSON.source_bytes(gram))
        sizes = {"|".join((a,b,c)): m for a,b,c,m in spec["N"] if m}
        if set(gram) != set(sizes) or any(
                type(rows) is not list or len(rows) != sizes[key] or
                any(type(row) is not list or len(row) != sizes[key] for row in rows)
                for key, rows in gram.items()):
            raise ValueError("Supply a square Gram block for every allowed fusion channel, including the unit.")
        options["gram"] = gram
    if metric_check is not None:
        if (type(metric_check) is not dict or metric_check.get("outcome") != "PROVED"
                or type(metric_check.get("data")) is not dict
                or metric_check["data"].get("compatible_unitarity") is not True):
            raise ValueError("reuse requires a proved compatible-metric predicate")
        options["metric_check"] = metric_check
    if spin_selection is not None:
        options["spin_selection"] = spin_selection
    if options:
        inputs["options.json"] = JSON.source_bytes(options)
    scope = "selected_spin_torus" if spin_selection is not None else (
        "fixed_NF_and_given_braiding" if braided else "fixed_NF")
    deadline = None if seconds is None else time.monotonic() + seconds
    repo = Path(__file__).resolve().parents[3]

    def observe(raw):
        if progress is not None:
            try:
                progress(JSON.loads_source_json(raw, allow_float=True))
            except Exception:
                pass

    proposal = {} if gram is None else {
        "supplied_gram" if spin_selection is None else "supplied_extension_gram": gram}
    if spin_selection is not None:
        proposal["requested_fermion"] = spin_selection["fermion"]

    def unresolved(reason):
        result = {"status": "unresolved", "reason": reason, "scope": scope, **proposal,
                  **({"data": None} if spin_selection is not None else {"interpretations": {}})}
        if spin_selection is None:
            result["physical"] = physical_decision(result)
        return result

    try:
        environment = scrub_source_blind()
        with julia_process.staged_julia_inputs(inputs, prefix="autotqft-qualification-") as directory:
            command = julia_process.configured_julia_command(environment,
                repo / "prototype/jl/tqft_qualification.jl", Path(directory) / "spec.json",
                "NFR" if braided else "NF",
                *([Path(directory) / "options.json"] if options else []),
                repo=repo, deadline=deadline)
            completed = julia_process.capture_process(command, repo=repo, environment=environment,
                deadline=deadline, observe_stderr_line=observe, new_session=False)
        if completed.returncode:
            return unresolved(_native_failure(completed))
        result = JSON.loads_source_json(completed.stdout)
        if type(result) is not dict or result.get("scope") != scope:
            raise ValueError("unusable qualification result")
        if spin_selection is not None:
            if (result.get("status") not in {"evaluated","unresolved"} or
                    (result["status"] == "evaluated" and
                     (type(result.get("data")) is not dict or
                      result["data"].get("fermion") != proposal["requested_fermion"]))):
                raise ValueError("unusable spin qualification result")
        elif (result.get("status") != "evaluated" or
                set(result.get("interpretations", {})) != {"state_sum", "bosonic_modular", "fermionic_anyon"}):
            raise ValueError("unusable qualification result")
        result.update(proposal)
        if spin_selection is None:
            result["physical"] = physical_decision(result)
        return result
    except (TimeoutError, subprocess.TimeoutExpired):
        logging.getLogger(__name__).debug("Julia qualification timeout", exc_info=True)
        return unresolved("Julia qualification timed out.")
    except (OSError, ValueError, RuntimeError) as error:
        logging.getLogger(__name__).debug("Julia qualification failure", exc_info=True)
        return unresolved(f"Julia qualification did not complete ({type(error).__name__}).")
