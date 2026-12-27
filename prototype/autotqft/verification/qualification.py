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


def check_torus_counts(torus, rank, *, selected=False):
    """Check the denominator and the information supplied by the chosen spin data."""
    if (not isinstance(torus, dict) or torus.get("genus") != 1 or
            not isinstance(torus.get("sectors"), dict) or set(torus["sectors"]) != set(TORUS_STRUCTURES)
            or type(rank) is not int or rank <= 0):
        raise ValueError("Expected four spin structures on the torus and a positive number of fermion orbits.")
    for key, sector in torus["sectors"].items():
        counts = sector.get("dimensions") if isinstance(sector, dict) else None
        if (not isinstance(counts, dict) or any(type(n) is not int or n < 0 for n in counts.values())
                or counts.get("total") != rank):
            raise ValueError("Each spin structure must have one state per fermion orbit in total.")
        if key == "11" and not selected:
            if set(counts) != {"total"}:
                raise ValueError("The intrinsic theory alone does not select the R-R parity split.")
        elif (set(counts) != {"even", "odd", "total"} or counts["even"] + counts["odd"] != rank
              or (key != "11" and counts["odd"] != 0)):
            raise ValueError("The parity dimensions disagree with the spin structure or the total dimension.")


def check_spin_report(report, parent_labels=None):
    """An evaluated torus refinement must agree with its extension qualification."""
    # Earlier successful reports stored the selected maps alone. Never invent
    # a witness for those reports or ignore a recorded contrary verdict.
    if any(key in report for key in ("extension_unitarizable", "extension_modular_status", "extension_checks")):
        decision = report.get("extension_unitarizable")
        checks = report.get("extension_checks", {})
        if (not isinstance(decision, dict) or decision.get("value") is not True
                or not decision.get("reason") or report.get("extension_modular_status") != "PROVED"
                or not isinstance(checks, dict) or checks.get("pseudo_unitary") is not True):
            raise ValueError("A selected spin refinement requires a unitary modular extension.")
    check_spin_data(report["data"], parent_labels)


def check_spin_data(data, parent_labels=None):
    """Tie selected torus dimensions to the fermion centralizer and its vortices."""
    labels = data.get("centralizer_labels") if isinstance(data, dict) else None
    if (not isinstance(labels, list) or not all(isinstance(a, str) for a in labels)
            or len(labels) != len(set(labels)) or len(labels) % 2 or data.get("fermion") not in labels
            or (parent_labels is not None and set(labels) != set(parent_labels))
            or not isinstance(data.get("checks"), dict)
            or any(data["checks"].get(key) is not True for key in (
                "fermion_involution", "parent_is_full_centralizer", "minimal_extension_dimension"))):
        raise ValueError("Expected the selected fermion and the full embedded centralizer.")
    check_torus_counts(data, len(labels) // 2, selected=True)
    rr = data["sectors"]["11"]["dimensions"]
    for key, parity in (("vortex_pairs", "even"), ("fixed_vortices", "odd")):
        if not isinstance(data.get(key), list) or len(data[key]) != rr[parity]:
            raise ValueError("The R-R parity dimensions disagree with the selected extension.")
    for sector, row in data["sectors"].items():
        if row.get("spin_structure") != [int(d) for d in sector]:
            raise ValueError("Inconsistent torus spin-structure labels.")
        for parity in ("even", "odd"):
            basis = row.get(parity + "_basis")
            if not isinstance(basis, list) or len(basis) != row["dimensions"][parity]:
                raise ValueError("The spin-sector basis disagrees with its parity dimension.")
    _check_spin_maps(data)


def _check_spin_maps(data):
    """Rows refer to the target spin structure, columns to the source."""
    complete = True
    maps = data.get("maps")
    if not isinstance(maps, dict) or set(maps) != {"S", "T"}:
        raise ValueError("Expected S and T sector maps.")
    for operation, rows in maps.items():
        if not isinstance(rows, dict) or set(rows) != set(TORUS_STRUCTURES):
            raise ValueError("Expected a map status for every spin structure.")
        for source, row in rows.items():
            a, b = map(int, source)
            target = source[::-1] if operation == "S" else f"{a}{(a+b+1)%2}"
            if (not isinstance(row, dict) or row.get("source_sector") != source
                    or row.get("target_sector") != target or row.get("parity_preserved") is not True):
                raise ValueError("A modular map has inconsistent spin sectors or parity.")
            for parity in ("even", "odd"):
                block = row.get(parity)
                if not isinstance(block, dict) or block.get("status") not in ("PROVED", "UNRESOLVED"):
                    raise ValueError("Missing spin map decision.")
                matrix = block.get("matrix")
                if block["status"] == "UNRESOLVED":
                    complete = False
                    if matrix is not None:
                        raise ValueError("An unresolved sector cannot supply a matrix.")
                    continue
                nr = data["sectors"][target]["dimensions"][parity]
                nc = data["sectors"][source]["dimensions"][parity]
                if (not isinstance(matrix, list) or len(matrix) != nr
                        or any(not isinstance(line, list) or len(line) != nc for line in matrix)):
                    raise ValueError("The spin map dimensions disagree with the indicated bases.")
    if data.get("mapping_class_actions_complete") is not complete:
        raise ValueError("Inconsistent aggregate status for the spin-sector maps.")


def modular_block(data, basis):
    """The physical matrix block in the producer's basis, never the singular parent S."""
    if basis == "fermion_orbits":
        return data.get("reduced"), "twist_squares", "topological_T_squared"
    if basis == "simple_objects":
        return data, "twists", "topological_T"
    raise ValueError("Unknown modular basis.")


def checked_modular_rank(data, basis):
    """Read a producer's exact checks and shape. This does not re-prove modularity."""
    if not isinstance(data, dict):
        raise ValueError("Missing modular data.")
    block, diagonal, _ = modular_block(data, basis)
    if (not isinstance(block, dict) or not isinstance(block.get("checks"), dict)
            or block["checks"].get("S_unitarity") is not True
            or block["checks"].get("positive_dimensions") is False):
        raise ValueError("The exact unitary modular data for this branch are incomplete.")
    matrix, entries = block.get("normalized_S"), block.get(diagonal)
    if (not isinstance(entries, list) or not entries or not isinstance(matrix, list)
            or len(matrix) != len(entries)
            or any(not isinstance(line, list) or len(line) != len(entries) for line in matrix)):
        raise ValueError("Expected equally sized S and twist data in the selected basis.")
    rank = len(entries)
    if basis == "fermion_orbits" and "torus_ground_space" in data:
        check_torus_counts(data["torus_ground_space"], rank)
    return rank


def ribbon_s_convention(basis):
    """Orientation used by Verify.ribbon_S_matrix for the given braiding."""
    orientation = ("Forward S uses the normalized quantum trace of the double braiding "
                   "of dual(a) with b, with a the row label and b the column label. "
                   "Inverse means the inverse of this S.")
    if basis == "fermion_orbits":
        return (orientation + " The unitary orbit S is sqrt(2) times the representative "
                "block of the normalized premodular S.")
    return orientation


def _proved_fermionic_charge(data):
    """Check the optional residue against the exact phase of the congruence calculation."""
    from fractions import Fraction
    from autotqft.backends import exact_algebraic

    check = data["reduced"]["checks"].get("central_charge")
    if not isinstance(check, dict) or check.get("outcome") != "PROVED" or check.get("common_exponent") != 24:
        return False
    try:
        value = data["chiral_central_charge_mod_half"]
        exact_algebraic.validate_literal(value)
        residue = Fraction(*value["rat"])
        if not 0 <= residue < Fraction(1, 2):
            return False
        phase = exact_algebraic.root_of_unity_data(exact_algebraic.decode(check["exp_minus_4pi_i_c"]))
        return phase is not None and phase[1] == (-2 * residue) % 1
    except (KeyError, TypeError, ValueError, ArithmeticError, exact_algebraic.ProductExactAlgebraicOperationalUnavailable):
        return False


def physical_bulk_data(data, basis):
    """Project the independently proved observables without changing the original report."""
    result = dict(data)
    if "absolute_chiral_central_charge" in result:
        result["absolute_chiral_central_charge"] = None
    if basis == "fermion_orbits":
        result.pop("chiral_central_charge_mod_8", None)
        if "chiral_central_charge_mod_half" in result and not _proved_fermionic_charge(result):
            result.pop("chiral_central_charge_mod_half")
    else:
        result.pop("chiral_central_charge_mod_half", None)
    return result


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


def check_direct_predictions(report, presentation=None):
    """Check the general producer's recorded premises and coordinates, without rerunning Julia."""
    scope, data, checks = (report.get(k) for k in ("physical_scope", "derived_data", "checks"))
    if (not all(isinstance(x, dict) for x in (scope, data, checks))
            or (scope.get("type"), scope.get("basis")) not in DIRECT_BRANCHES.values()
            or scope.get("subject") != "given_braiding" or scope.get("spacetime_dimension") != "2+1"):
        raise ValueError("Missing or inconsistent physical scope for the supplied braiding.")
    conventions = [ribbon_s_convention(scope["basis"])]
    if scope["basis"] == "fermion_orbits":
        conventions.append("Unitary S in the fermion-orbit basis. Full premodular S separately retained.")
    if "S" in scope and scope["S"] not in conventions:
        raise ValueError("Unexpected orientation for the supplied S matrix.")
    # Older direct reports omit this independent decision but include the branch's exact checks.
    if "unitarizable" in report and (not isinstance(report["unitarizable"], dict)
                                     or report["unitarizable"].get("value") is not True):
        raise ValueError("A direct physical prediction contradicts the recorded unitarity decision.")
    check_bulk_data(data, scope["basis"], checks, presentation, expanded=True)
    return physical_bulk_data(data, scope["basis"])


def check_bulk_data(data, basis, checks, presentation=None, *, expanded=False):
    """Common consistency checks on the producer's exact data and its physical projection."""
    rank = checked_modular_rank(data, basis)
    if (not isinstance(checks, dict) or not isinstance(checks.get("ribbon"), dict)
            or checks["ribbon"].get("outcome") != "PROVED" or checks.get("pseudo_unitary") is not True):
        raise ValueError("Missing checked ribbon data for the supplied unitary braiding.")
    labels, unit = data.get("labels"), data.get("unit")
    if (not isinstance(labels, list) or not all(isinstance(a, str) for a in labels)
            or len(labels) != len(set(labels)) or unit not in labels or
            (presentation is not None and (presentation.get("labels") != labels or
             presentation.get("unit", unit) != unit))):
        raise ValueError("The physical basis differs from the selected category.")
    block, diagonal, matrix = modular_block(data, basis)
    center, coordinates = [unit], labels
    if basis == "fermion_orbits":
        pairs = data.get("fermion_pairs")
        center.append(data.get("local_fermion"))
        coordinates = block.get("representatives")
        if (not isinstance(pairs, list) or not pairs or
                any(not isinstance(pair, list) or len(pair) != 2 for pair in pairs)
                or not all(isinstance(a, str) for pair in pairs for a in pair)
                or sorted(a for pair in pairs for a in pair) != sorted(labels)
                or pairs[0] != center or [pair[0] for pair in pairs] != coordinates
                or data.get("spin_TQFT") != "not_selected"
                or not isinstance(checks.get("fermion_orbits"), dict)
                or checks["fermion_orbits"].get("outcome") != "PROVED"):
            raise ValueError("Inconsistent local fermion or orbit basis.")
    else:
        counts = data.get("closed_surface_dimensions")
        if (not isinstance(data.get("T_convention"), str) or not isinstance(counts, list)
                or counts[:2] != [{"rat": [1, 1]}, {"rat": [rank, 1]}]):
            raise ValueError("Expected a twist convention and the sphere and torus dimensions.")
        if ("closed_surface_ground_space" in data and
                data["closed_surface_ground_space"] != closed_surface_predictions(data)):
            raise ValueError("The closed-surface dimensions disagree with the exact predictions.")
    transparent = checks.get("transparent_simple_objects")
    vacuum_required = expanded or basis == "fermion_orbits"
    if (not isinstance(transparent, list) or not all(isinstance(a, str) for a in transparent)
            or sorted(transparent) != sorted(center) or transparent != data.get("transparent_simple_objects")
            or len(coordinates) != rank or (vacuum_required and block.get("vacuum_index") != coordinates.index(unit))
            or block["checks"].get("positive_dimensions") is not True):
        raise ValueError("The transparent sector or modular coordinates disagree with the direct scope.")
    if matrix in block:
        rows = block[matrix]
        if (not isinstance(rows, list) or len(rows) != rank or
                any(not isinstance(row, list) or len(row) != rank or any(
                    v != (block[diagonal][i] if i == j else {"rat": [0, 1]}) for j, v in enumerate(row))
                    for i, row in enumerate(rows))):
            raise ValueError("The twist matrix disagrees with its exact diagonal.")
    entropy = data.get("topological_entanglement_entropy")
    if entropy is not None and (not isinstance(entropy, dict) or entropy.get("gamma_nats") !=
                                {"log_base": "e", "argument": block.get("total_quantum_dimension")}):
        raise ValueError("The vacuum-disk entropy must use the physical total quantum dimension.")
    return rank


def direct_interpretation(report):
    """Navigation metadata for the same physical selection used by the interpreter."""
    decision, _ = direct_selection(report)
    return decision


def direct_selection(report):
    """Identify the physical data of the supplied braiding in a producer report.

    Mathematical modularity, a state sum on the centre and an independently
    selected spin extension each answer a different question.
    """
    def unavailable(status, reason):
        return {"status": status, "reason": reason}, None

    if report.get("scope") != "fixed_NF_and_given_braiding":
        return unavailable("unsupported", "Direct anyon data require a complete N/F/R presentation.")
    if report.get("status") != "evaluated":
        return unavailable("unresolved", report.get("reason") or "Qualification did not complete.")
    unitarizable = report.get("unitarizable", {})
    if not isinstance(unitarizable, dict):
        return unavailable("unresolved", "Incomplete unitarity decision.")
    if unitarizable.get("value") is False:
        return unavailable("inapplicable", unitarizable.get("reason") or
                           "The category admits no unitary structure.")
    branches = report["interpretations"]
    positive = [name for name in DIRECT_BRANCHES if branches[name]["status"] == "PROVED"]
    if all(branches[name]["status"] == "DISPROVED" for name in DIRECT_BRANCHES):
        return unavailable("inapplicable", "The transparent sector is neither trivial nor sVec.")
    if len(positive) != 1:
        return unavailable("unresolved", "No unique direct modular or super-modular interpretation was established.")
    name, = positive
    row = branches[name]
    if row.get("unitary") is not True:
        return unavailable("inapplicable" if row.get("unitary") is False else "unresolved",
                           unitarizable.get("reason") or "A compatible positive metric was not established.")
    if row.get("subject") != "given_braiding" or unitarizable.get("value") is not True:
        return unavailable("unresolved", "The unitary conclusion for the supplied braiding is incomplete.")
    theory, basis = DIRECT_BRANCHES[name]
    data = row.get("data")
    try:
        rank = check_bulk_data(data, basis, report.get("checks"))
    except ValueError as error:
        return unavailable("unresolved", str(error))
    data = physical_bulk_data(data, basis)
    observables = observable_index(data, ["interpretations", name, "data"], basis=basis,
                                   s_convention=ribbon_s_convention(basis))
    return {"status": "interpreted", "branch": name,
            "type": theory,
            "basis": basis, "observables": observables,
            "matrix_dimension": rank, "S_path": observables["S"]["path"],
            "T_squared_diagonal_path" if basis == "fermion_orbits" else "T_diagonal_path": observables["twists"]["path"]}, data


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
        return {"status": "unresolved", "reason": reason, "scope": scope, **proposal,
                **({"data":None} if spin_selection is not None else {"interpretations":{}})}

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
            if result["status"] == "evaluated":
                check_spin_report(result, spin_selection["parent_labels"])
        elif (result.get("status") != "evaluated" or
                set(result.get("interpretations", {})) != {"state_sum", "bosonic_modular", "fermionic_anyon"}):
            raise ValueError("unusable qualification result")
        return {**result, **proposal}
    except (TimeoutError, subprocess.TimeoutExpired):
        logging.getLogger(__name__).debug("Julia qualification timeout", exc_info=True)
        return unresolved("Julia qualification timed out.")
    except (OSError, ValueError, RuntimeError) as error:
        logging.getLogger(__name__).debug("Julia qualification failure", exc_info=True)
        return unresolved(f"Julia qualification did not complete ({type(error).__name__}).")
