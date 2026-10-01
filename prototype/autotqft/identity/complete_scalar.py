"""Exact identities and refinements of complete scalar categories.

The caller must already hold an ordinary exact PROVED verdict for the same
frozen complete N/F or N/F/R bytes for an identity operation. This owner validates
shape and binding, then computes the scalar SP2 orbit without re-proving
coherence. The refinement operation additionally verifies its parent and all
children. Neither operation grants census, novelty, admission, release, writer
or product authority.
"""

from __future__ import annotations

from fractions import Fraction
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from autotqft.evidence import exact_json as CI
from autotqft.identity import lattice as GAUGE_LATTICE
from autotqft.identity import spine as SPINE
from autotqft.verification import environment as VERIFY_ENVIRONMENT
from autotqft.verification import scalar_spec as SPEC
from autotqft.backends import exact_algebraic as EXACT
from autotqft.backends import scalar_alphabets as ALPHABETS
from autotqft.backends import julia_process as PROCESS


KERNEL_SCHEMA = "causal-survivor-scalar-identity-kernel@v2-candidate"
_PROTOTYPE = Path(__file__).resolve().parents[2]
_REPO = _PROTOTYPE.parent
JULIA_DRIVER = os.fspath(
    _PROTOTYPE / "jl" / "scalar_identity_driver.jl")
class CompleteScalarIdentityRejected(ValueError):
    """The complete scalar input or identity is malformed."""


class CompleteScalarIdentityUnavailable(RuntimeError):
    """The configured exact identity computation is unavailable."""


class CompleteScalarIdentityDisagreement(RuntimeError):
    """Independent exact identity components disagree."""


def _observe_kernel_phase(progress, phase, state):
    if progress is None:
        return
    try:
        progress(phase, state)
    except Exception:
        return


def _same_identity(
        expected, actual, label, *, error_type=CompleteScalarIdentityRejected):
    """Require all exact bytes of an identity already minted/checked here.

    Equality includes the complete envelope and digest, not merely its ID.
    Rehashing both values cannot strengthen equality to the checked value.
    """
    try:
        equal = CI.canonical_bytes(expected) == CI.canonical_bytes(actual)
    except (KeyError, TypeError, ValueError) as exc:
        raise error_type(
            label + " is not a complete exact identity") from exc
    if not equal:
        raise error_type(label + " changed")


# Exact scalar orbit classification includes simultaneous F/R gauge action.
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
def _python_kernel(spec, *, fusion_only=False, single_input=False):
    """Full SP2 with exact phase or support-stratified field coordinates.

    Pointed rank <=9/nonzero 24th roots retain the phase algorithm. Rational
    scalar rank <=8 and selected Q(zeta_16)/Q(zeta_24) alphabets use every zero-support
    stratum and every automorphism. Other inputs and explicit deadlines retain native execution;
    these are backend-selection bounds, never equation or category caps.
    A single nonrational field input may use rank nine; the measured native
    grouped path remains faster for the corresponding batch consumer.
    """
    labels, unit, rows = spec["labels"], spec["unit"], spec["N"]
    if len(labels) > 9:
        return None
    selected_levels = ("F",) if fusion_only else ("F", "R")
    pointed = (len(rows) == len(labels) ** 2 and all(row[3] == 1 for row in rows)
               and len({tuple(row[:2]) for row in rows}) == len(rows))
    phases = None
    if pointed:
        literals = [literal for literal, _value in ALPHABETS.phase_values_24()]
        lookup = {literal: exponent for exponent, literal in enumerate(literals)}
        proposed = {level: {tuple(key.split("|")): lookup.get(CI.canonical_json(value))
                           for key, value in spec[level].items()} for level in selected_levels}
        if all(value is not None for entries in proposed.values() for value in entries.values()):
            phases = proposed
    field = None
    serialized_values = {}
    powers = {}
    monomials = {}
    if phases is None:
        if all(set(value) == {"rat"}
                for level in selected_levels for value in spec[level].values()):
            if len(labels) > 8:
                return None  # The measured rational rank-nine cutover was slower.
            coordinates = {level: {tuple(key.split("|")): Fraction(*value["rat"])
                                   for key, value in spec[level].items()} for level in selected_levels}
        else:
            if len(labels) > 8 and not single_input:
                return None
            decoded = ALPHABETS.scalar_field_values(
                value for level in selected_levels for value in spec[level].values())
            if decoded is None:
                return None
            field = EXACT.Field(decoded.values())
            values = {key: field(value) for key, value in decoded.items()}
            coordinates = {level: {tuple(key.split("|")): values[CI.canonical_json(value)]
                                   for key, value in spec[level].items()} for level in selected_levels}
        # Intern exact values once. Character evaluation then groups cheap
        # integer symbols, not algebraic objects at every matrix entry.
        alphabet = [Fraction(0), Fraction(1)] if field is None else [field.zero, field.one]
        symbols = {value: i for i, value in enumerate(alphabet)}
        for table in coordinates.values():
            for key, value in table.items():
                if value not in symbols:
                    symbols[value] = len(alphabet)
                    alphabet.append(value)
                table[key] = symbols[value]
    try:
        context = SPINE.canonical_based_ring_context(labels, unit, rows)
    except (ImportError, MemoryError) as exc:
        raise CompleteScalarIdentityUnavailable(
            "exact based-ring identity runtime is unavailable") from exc
    ring = SPINE.mint_based_ring_identity(labels, unit, rows)
    fkeys, rkeys, vertices, fmatrix, joint = canonical_ring_character_matrices(ring)
    source = context["canonical_to_source"]
    relabelings = [dict(zip(context["payload"]["labels"], sigma))
                  for sigma in context["canonical_automorphisms"]]
    signatures, ranks = [], []
    problems = [(fkeys, fmatrix, ["F"] * len(fkeys))]
    if not fusion_only:
        problems.append((fkeys + rkeys, joint, ["F"] * len(fkeys) + ["R"] * len(rkeys)))
    for keys, matrix, levels in problems:
        if phases is not None:
            basis = GAUGE_LATTICE.canonical_saturated_left_kernel(matrix)
            sparse = [[(i, value) for i, value in enumerate(row) if value] for row in basis]
            best, best_exponents = None, None
            for sigma in relabelings:
                values = [phases[level][tuple(source[sigma[label]] for label in key)]
                          for key, level in zip(keys, levels)]
                exponents = [sum(power * values[index] for index, power in row) % 24 for row in sparse]
                encoded = tuple(literals[exponent] for exponent in exponents)
                # All entries are nonzero, so support and canonical HNF are fixed.
                # Only the complete invariant vector varies in the serialized orbit.
                if best is None or encoded < best:
                    best, best_exponents = encoded, exponents
            signature = {
                "schema": "scalar-gauge-orbit-signature@v2",
                "lattice_canonicalization": "autotqft-saturated-row-hnf@v1",
                "support_pattern": [1] * len(keys), "saturated_kernel_basis": basis,
                "invariant_vector": [CI.loads_exact_json(literals[i]) for i in best_exponents],
            }
            signatures.append(CI.canonical_json(signature))
            ranks.append(len(basis))
        else:
            best, best_rank = None, None
            kernels = {}
            basis_encodings = {}
            for sigma in relabelings:
                values = [coordinates[level][tuple(source[sigma[label]] for label in key)]
                          for key, level in zip(keys, levels)]
                support = tuple(i for i, value in enumerate(values) if value)
                if support not in kernels:
                    basis = GAUGE_LATTICE.canonical_saturated_left_kernel([matrix[i] for i in support])
                    kernels[support] = (basis, [[(support[i], power) for i, power in enumerate(row) if power]
                                               for row in basis])
                basis, sparse = kernels[support]
                invariants = []
                for row in sparse:
                    # A character is a monomial over a commutative exact
                    # field. Equal nonzero coordinates can combine their
                    # integer exponents before any arithmetic (including
                    # cancellation). No coordinate or support stratum is cut.
                    exponents = {}
                    for i, power in row:
                        factor = values[i]
                        if factor != 1:
                            exponents[factor] = exponents.get(factor, 0) + power
                    # The alphabet is immutable throughout this operation.
                    # Equal Laurent monomials have equal exact values across
                    # characters, relabelings and F/joint problems. Reuse their
                    # encodings, not results from another input or proof.
                    monomial = tuple(sorted((factor, power) for factor, power in exponents.items() if power))
                    if monomial not in monomials:
                        value = alphabet[1]
                        for factor, power in monomial:
                            key = factor, power
                            if key not in powers:
                                powers[key] = alphabet[factor] ** power
                            value *= powers[key]
                        if field is None:
                            encoded = {"rat": [value.numerator, value.denominator]}
                        else:
                            if value not in serialized_values:
                                # Keep reduced coordinates, without expanding
                                # and rediscovering the minimal polynomial.
                                serialized_values[value] = EXACT.serialize(field.K.to_alg_num(value))
                            encoded = serialized_values[value]
                        monomials[monomial] = encoded
                    invariants.append(monomials[monomial])
                signature = {
                    "schema": "scalar-gauge-orbit-signature@v2",
                    "lattice_canonicalization": "autotqft-saturated-row-hnf@v1",
                    "support_pattern": [int(bool(value)) for value in values],
                    "saturated_kernel_basis": basis, "invariant_vector": invariants}
                # These are the three variable fields in canonical JSON key
                # order; schema and lattice convention are fixed. Compare the
                # whole lists exactly, encoding each potentially large HNF only
                # once per support, and serialize the complete winning object once.
                if support not in basis_encodings:
                    basis_encodings[support] = CI.canonical_json(basis)
                comparison = (CI.canonical_json(invariants), basis_encodings[support],
                              CI.canonical_json(signature["support_pattern"]))
                if best is None or comparison < best:
                    best, best_rank, best_signature = comparison, len(basis), signature
            signatures.append(CI.canonical_json(best_signature))
            ranks.append(best_rank)
    fusion = SPINE.mint_spine_identity(
        "F", labels, unit, rows, canonical_f_orbit_signature=signatures[0])
    if fusion_only:
        return fusion
    braided = SPINE.mint_spine_identity(
        "R", labels, unit, rows, canonical_f_orbit_signature=signatures[0],
        canonical_joint_fr_orbit_signature=signatures[1])
    return {
        "schema": KERNEL_SCHEMA, "profile_outcome": "PROVED",
        "gauge_signature_schema": "scalar-gauge-orbit-signature@v2",
        "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
        "fusion_parent_equivalence_ruleset": "equivalence@v1",
        "canonicalization": "canonical-based-ring-aut-n-saturated-joint-character-lattice@v1",
        "complete_f_coordinate_universe": True, "complete_r_coordinate_universe": True,
        "complete_joint_coordinate_universe": True,
        "scalar_f_coordinate_count": len(fkeys), "scalar_r_coordinate_count": len(rkeys),
        "joint_coordinate_count": len(fkeys) + len(rkeys),
        "scalar_gauge_vertex_count": len(vertices),
        "f_character_lattice_rank": ranks[0], "joint_character_lattice_rank": ranks[1],
        "based_ring_automorphism_order": len(relabelings),
        "fusion_semantic_parent": fusion, "semantic_subject": braided,
        **{key: False for key in (
            "local_category_algebra_recomputed", "unknown_coordinates_selected", "solver_invoked",
            "reference_catalogue_loaded", "pairwise_reference_comparison_computed",
            "admission_authority", "released_authority", "writer_authority", "product_authority",
            "solution_family_exhaustion_computed", "solution_set_orbit_partition_computed",
            "global_braiding_enumeration_computed")},
        "semantic_orbit_identity_computed": True,
    }


def _run_kernel(spec_raw, environment, *, fusion_only=False, spec):
    environment = dict(os.environ if environment is None else environment)
    budget = wall_budget_seconds(environment)
    # An explicit interruptible deadline uses the existing process executor.
    # Do not introduce a Python supervisor or silently ignore its wall budget.
    if budget is None:
        kernel = _python_kernel(spec, fusion_only=fusion_only, single_input=True)
        if kernel is not None:
            return kernel
    return _run_single_native(spec_raw, environment,
        profile="fusion_category" if fusion_only else "braided_fusion_category", budget=budget)


def _run_single_native(spec_raw, environment, *, profile, budget):
    with tempfile.TemporaryDirectory(
            prefix="autotqft-causal-survivor-identity-") as temporary:
        path = os.path.join(temporary, "survivor.spec.json")
        with open(path, "xb") as handle:
            handle.write(spec_raw)
        return _run_native(
            [path, profile], environment,
            budget=budget)


def _run_native(arguments, environment, *, budget):
    """One deadline for canonical N preparation and the native exact kernel.

The Python child replaces itself with Julia, preserving its process group
and the existing parent's deadline; there is no second supervisor or callback.
"""
    deadline = None if budget is None else time.monotonic() + budget
    try:
        command = PROCESS.configured_julia_command(
            environment, JULIA_DRIVER, *arguments, repo=_REPO, deadline=deadline)
        command = [sys.executable, "-B", "-m", "autotqft.identity.complete_scalar",
                   "--prepare-native", CI.canonical_json({
                       "arguments": arguments, "command": command})]
        completed = PROCESS.capture_process(
            command, repo=_PROTOTYPE, environment=environment, deadline=deadline,
            text=True, stderr=None)
    except (TypeError, ValueError) as exc:
        raise CompleteScalarIdentityUnavailable(
            "the pinned Julia identity runtime is unavailable") from exc
    except (subprocess.TimeoutExpired, TimeoutError) as exc:
        raise CompleteScalarIdentityUnavailable(
            "the exact survivor identity process exceeded the declared wall "
            "budget AUTOTQFT_IDENTITY_WALL_SECONDS; no identity follows") from exc
    except OSError as exc:
        raise CompleteScalarIdentityUnavailable(
            "the exact survivor identity process could not start") from exc
    if completed.returncode != 0:
        raise CompleteScalarIdentityUnavailable(
            "the exact survivor identity process did not close; no identity "
            "follows")
    try:
        kernel = CI.loads_exact_json(completed.stdout)
    except (TypeError, ValueError) as exc:
        raise CompleteScalarIdentityDisagreement(
            "the exact survivor identity process emitted invalid JSON") from exc
    return kernel


def _prepare_native(arguments, command):
    """Private transport: prepare layouts from the staged specs, then exec Julia.

No caller-supplied canonical context is accepted by the public identity API.
The parent owns input validation, temporary files and process cancellation.
"""
    batched = arguments[0] == "--batch"

    def context(path, index=1, total=1, unit_id="subject"):
        def observe(state):
            try:
                event = dict(schema="scientific-operational-progress-event@v1-candidate",
                    lane="sp2_identity_batch" if batched else "scalar_identity",
                    context="BATCH_KERNEL" if batched else "ONE_COMPLETE_CATEGORY",
                    phase="CANONICAL_ORBIT_CONTEXT", state=state,
                    unit_kind="EXACT_N_GROUP", unit_id=unit_id,
                    unit_ordinal=index, unit_count=total,
                    scientific_authority=False, execution_authority=False,
                    resume_authority=False, standalone_authority=False)
                print("AUTOTQFT_PROGRESS " + CI.canonical_json(event), file=sys.stderr, flush=True)
            except Exception:
                pass
        observe("STARTED")
        try:
            spec = CI.loads_exact_json(Path(path).read_text(encoding="utf-8"))
            result = SPINE.canonical_based_ring_context(
                spec["labels"], spec["unit"], [row for row in spec["N"] if row[3]])
        except BaseException:
            observe("FAILED")
            raise
        observe("RETURNED")
        return result

    if batched:
        path = Path(arguments[1])
        request = CI.loads_exact_json(path.read_text(encoding="utf-8"))
        groups = request["n_groups"]
        for index, group in enumerate(groups, 1):
            group["layout"] = context(group["items"][0]["spec_path"],
                                      index, len(groups), group["n_identity_id"])
        prepared = path.with_name("prepared-request.json")
        with prepared.open("xb") as stream:
            stream.write(CI.canonical_bytes(request))
        command = [os.fspath(prepared) if value == os.fspath(path) else value for value in command]
    else:
        path = Path(arguments[0]).with_name("canonical-layout.json")
        with path.open("xb") as stream:
            stream.write(CI.canonical_bytes(context(arguments[0])))
        command = command + ["--canonical-layout", os.fspath(path)]
    # -m starts at this owner's prototype root, independently of PYTHONPATH.
    # Preserve the configured native command's original repository cwd.
    os.chdir(_REPO)
    os.execvpe(command[0], command, os.environ)


def _labelled_n(spec):
    # Source labels and their order matter to coordinate transport. Canonical
    # isomorphism IDs alone must never merge differently labelled inputs.
    return (tuple(spec["labels"]), spec["unit"],
            tuple(sorted(tuple(row) for row in spec["N"] if row[3])))


def _run_native_batch(prepared, environment, *, budget, fusion_only=False):
    """Preserve every input; share a native orbit context only for equal N."""
    groups = {}
    ids = [str(index) for index, _raw, _spec in prepared]
    with tempfile.TemporaryDirectory(prefix="autotqft-scalar-identity-batch-") as temporary:
        root = Path(temporary).resolve()
        for index, raw, spec in prepared:
            path = root / (str(index) + ".spec.json")
            with path.open("xb") as stream:
                stream.write(raw)
            groups.setdefault(_labelled_n(spec), []).append(
                {"occurrence_id": str(index), "spec_path": os.fspath(path)})
        request = {
            "schema": "causal-survivor-scalar-identity-batch-request@v1-candidate",
            "occurrence_ids": ids,
            "n_groups": [{"n_identity_id": "exact-n-%d" % i, "items": items}
                         for i, items in enumerate(groups.values())]}
        path = root / "request.json"
        with path.open("xb") as stream:
            stream.write(CI.canonical_bytes(request))
        document = _run_native(["--batch", os.fspath(path), os.fspath(root)] +
                               (["fusion_category"] if fusion_only else []),
                               environment, budget=budget)
    diagnostics = {
        "n_domain_count": len(groups), "orbit_context_construction_count": len(groups),
        "categorical_profile": "fusion_category" if fusion_only else "braided_fusion_category",
        "identity_evaluation_count": len(ids),
        "one_process_for_complete_batch": True, "n_context_reused_within_group": True,
        "local_category_algebra_recomputed": False, "pairwise_comparison_computed": False,
        "catalogue_loaded": False}
    if (type(document) is not dict or set(document) != {
            "schema", "occurrence_ids", "occurrence_count", "result_count", "results", "diagnostics"}
            or document["schema"] != "causal-survivor-scalar-identity-batch-kernel@v1-candidate"
            or document["occurrence_ids"] != ids
            or type(document["occurrence_count"]) is not int or document["occurrence_count"] != len(ids)
            or type(document["result_count"]) is not int or document["result_count"] != len(ids)
            or type(document["results"]) is not list or len(document["results"]) != len(ids)
            or type(document["diagnostics"]) is not dict or document["diagnostics"] != diagnostics
            or any(type(document["diagnostics"][key]) is not type(value)
                   for key, value in diagnostics.items())):
        raise CompleteScalarIdentityDisagreement("native batch lost complete order, multiplicity or topology")
    kernels = []
    for expected, row in zip(ids, document["results"]):
        if (type(row) is not dict or set(row) != {"occurrence_id", "kernel"}
                or row["occurrence_id"] != expected
                or type(row["kernel"]) is not dict):
            raise CompleteScalarIdentityDisagreement("native batch result binding changed")
        kernels.append(row["kernel"])
    return kernels


def compute_complete_scalar_identity_batch(
        spec_raws, environment=None, *, fusion_only=False, progress=None):
    """Return every upstream-verified complete input's kernel, in input order.

    Qualified Python domains execute directly; all other inputs share one
    native process grouped by exact labelled N. No occurrence is deduplicated.
    Explicit wall budgets select the interruptible native path for the entire
    batch. Fusion-only inputs require an explicit empty R table and return F
    identities; braided inputs return the complete F/R kernels. There is no
    partial return, proof cache or transient authority envelope.
    """
    if type(spec_raws) is not list or any(type(raw) is not bytes for raw in spec_raws):
        raise CompleteScalarIdentityDisagreement("scalar identity batch requires an ordered byte list")
    if type(fusion_only) is not bool:
        raise CompleteScalarIdentityDisagreement("scalar identity profile must be explicit")
    if not spec_raws:
        return []
    clean = _identity_environment(environment)
    budget = wall_budget_seconds(clean)
    specs = [_validated_complete_spec(raw, fusion_only=fusion_only) for raw in spec_raws]
    kernels, pending = [], []
    for index, (raw, spec) in enumerate(zip(spec_raws, specs)):
        observer = None if progress is None else lambda phase, state, i=index: progress(i, phase, state)
        _observe_kernel_phase(observer, "IDENTITY_KERNEL", "STARTED")
        try:
            kernel = _python_kernel(spec, fusion_only=fusion_only) if budget is None else None
        except Exception:
            _observe_kernel_phase(observer, "IDENTITY_KERNEL", "FAILED")
            raise
        kernels.append(kernel)
        if kernel is None:
            pending.append((index, raw, spec))
        else:
            _observe_kernel_phase(observer, "IDENTITY_KERNEL", "RETURNED")
    if pending:
        try:
            native = _run_native_batch(pending, clean, budget=budget, fusion_only=fusion_only)
        except Exception:
            for index, _raw, _spec in pending:
                observer = None if progress is None else lambda phase, state, i=index: progress(i, phase, state)
                _observe_kernel_phase(observer, "IDENTITY_KERNEL", "FAILED")
            raise
        for (index, _raw, _spec), kernel in zip(pending, native):
            kernels[index] = kernel
            observer = None if progress is None else lambda phase, state, i=index: progress(i, phase, state)
            _observe_kernel_phase(observer, "IDENTITY_KERNEL", "RETURNED")
    for index, (spec, kernel) in enumerate(zip(specs, kernels)):
        observer = None if progress is None else lambda phase, state, i=index: progress(i, phase, state)
        if fusion_only:
            _validate_fusion_subject(spec, kernel)
        else:
            validate_braided_kernel(kernel, spec["labels"], spec["unit"], spec["N"], progress=observer)
    return kernels



def wall_budget_seconds(environment):
    """A declared operational stop, never a verdict: ``AUTOTQFT_IDENTITY_WALL_SECONDS``.

    Unset or empty means no limit.  A malformed value is a configuration
    error and is refused before any computation starts.
    """
    raw = environment.get("AUTOTQFT_IDENTITY_WALL_SECONDS", "") if isinstance(environment, dict) else ""
    if raw is None or str(raw).strip() == "":
        return None
    try:
        seconds = float(raw)
    except (TypeError, ValueError) as exc:
        raise CompleteScalarIdentityUnavailable(
            "AUTOTQFT_IDENTITY_WALL_SECONDS is not a number") from exc
    if not math.isfinite(seconds) or seconds <= 0:
        raise CompleteScalarIdentityUnavailable(
            "AUTOTQFT_IDENTITY_WALL_SECONDS must be positive and finite")
    return seconds

KERNEL_FIELDS = {
    "schema", "profile_outcome", "equivalence_ruleset",
    "fusion_parent_equivalence_ruleset", "canonicalization",
    "gauge_signature_schema", "complete_f_coordinate_universe",
    "complete_r_coordinate_universe", "complete_joint_coordinate_universe",
    "scalar_f_coordinate_count", "scalar_r_coordinate_count",
    "joint_coordinate_count", "scalar_gauge_vertex_count",
    "f_character_lattice_rank", "joint_character_lattice_rank",
    "based_ring_automorphism_order", "fusion_semantic_parent",
    "semantic_subject", "semantic_orbit_identity_computed",
    "solution_family_exhaustion_computed",
    "solution_set_orbit_partition_computed",
    "global_braiding_enumeration_computed",
    "local_category_algebra_recomputed", "unknown_coordinates_selected",
    "solver_invoked", "reference_catalogue_loaded",
    "pairwise_reference_comparison_computed", "admission_authority",
    "released_authority", "writer_authority", "product_authority",
}


def canonical_ring_character_matrices(based_ring_identity):
    """Reconstruct the complete scalar F/R gauge-character matrices."""
    SPINE.validate_based_ring_identity(based_ring_identity)
    payload = based_ring_identity["payload"]
    labels = payload["labels"]
    unit = payload["unit"]
    multiplicities = {
        (row[0], row[1], row[2]): row[3]
        for row in payload["N"]
    }

    support = {}
    for (a, b, c), value in multiplicities.items():
        if value > 0:
            support.setdefault((a, b), set()).add(c)
    positions = {label: index for index, label in enumerate(labels)}
    nonunit = [label for label in labels if label != unit]
    # Join exactly the four nonzero supports, then restore the declared
    # (a,b,c,d,e,f) coordinate order. This also applies to noncommutative N;
    # it does not assume associativity or discard a zero F coordinate.
    fkeys = [
        (a, b, c, d, e, f)
        for a in nonunit for b in nonunit for c in nonunit
        for e in support.get((a, b), ()) for f in support.get((b, c), ())
        for d in support.get((e, c), set()) & support.get((a, f), set())
    ]
    fkeys.sort(key=lambda key: tuple(positions[label] for label in key))
    rkeys = [
        (a, b, c)
        for a in nonunit for b in nonunit for c in labels
        if c in support.get((a, b), ())
    ]
    vertices = list(rkeys)
    vertex_index = {vertex: index for index, vertex in enumerate(vertices)}
    gauge_dimension = max(len(vertices), 1)
    f_matrix = []
    for a, b, c, d, e, f in fkeys:
        row = [0] * gauge_dimension
        for vertex, sign in (
                ((a, b, e), 1), ((e, c, d), 1),
                ((b, c, f), -1), ((a, f, d), -1)):
            if vertex[0] != unit and vertex[1] != unit:
                index = vertex_index.get(vertex)
                if index is not None:
                    row[index] += sign
        f_matrix.append(row)
    r_matrix = []
    for a, b, c in rkeys:
        row = [0] * gauge_dimension
        direct = vertex_index.get((a, b, c))
        reverse = vertex_index.get((b, a, c))
        if direct is not None:
            row[direct] += 1
        if reverse is not None:
            row[reverse] -= 1
        r_matrix.append(row)
    return fkeys, rkeys, vertices, f_matrix, f_matrix + r_matrix


def validate_lattice_signature(
        signature, coordinate_count, exponent_matrix):
    """Check a complete scalar support/signature against its exact characters.

    This proves the supplied canonical saturated lattice, not the category's
    coherence or the exact values of its gauge invariants.
    """
    if (
            not isinstance(coordinate_count, int) or isinstance(coordinate_count, bool) or
            coordinate_count < 0 or not isinstance(exponent_matrix, list) or
            len(exponent_matrix) != coordinate_count):
        raise CompleteScalarIdentityDisagreement(
            "identity character matrix changed its coordinate denominator")
    if not isinstance(signature, str):
        raise CompleteScalarIdentityDisagreement(
            "identity lacks a canonical gauge signature")
    try:
        document = CI.loads_exact_json(signature)
    except (TypeError, ValueError) as exc:
        raise CompleteScalarIdentityDisagreement(
            "identity gauge signature is not exact JSON") from exc
    required = {
        "schema", "lattice_canonicalization", "support_pattern",
        "saturated_kernel_basis", "invariant_vector",
    }
    if (
            CI.canonical_json(document) != signature or
            not isinstance(document, dict) or set(document) != required or
            document["schema"] != "scalar-gauge-orbit-signature@v2" or
            document["lattice_canonicalization"] !=
                "autotqft-saturated-row-hnf@v1" or
            not isinstance(document["support_pattern"], list) or
            len(document["support_pattern"]) != coordinate_count or
            any(
                not isinstance(value, int) or isinstance(value, bool) or
                value not in (0, 1)
                for value in document["support_pattern"]) or
            not isinstance(document["saturated_kernel_basis"], list) or
            not isinstance(document["invariant_vector"], list) or
            len(document["saturated_kernel_basis"]) !=
                len(document["invariant_vector"])):
        raise CompleteScalarIdentityDisagreement(
            "identity gauge signature shape changed")
    for value in document["invariant_vector"]:
        try:
            EXACT.validate_literal(value)
        except EXACT.ProductExactAlgebraicRejected as exc:
            raise CompleteScalarIdentityDisagreement(
                "identity invariant is not a canonical exact value") from exc
    support_matrix = [
        row for row, present in zip(
            exponent_matrix, document["support_pattern"])
        if present == 1
    ]
    try:
        GAUGE_LATTICE.validate_canonical_saturated_left_kernel(
            support_matrix, document["saturated_kernel_basis"])
    except ValueError as exc:
        raise CompleteScalarIdentityDisagreement(
            "Python and Julia gauge-character lattices disagree") from exc
    return document


def validate_braided_kernel(kernel, labels, unit, fusion_rows, *, progress=None):
    """Check SP2 scope, exact N binding and complete character lattices.

    The caller owns complete input/receipt accounting. This shared check does
    not re-prove coherence or independently evaluate the supplied invariant
    values; fresh computation must use the qualified exact identity kernel.
    """
    if (
            not isinstance(kernel, dict) or set(kernel) != KERNEL_FIELDS or
            kernel["schema"] != KERNEL_SCHEMA or
            kernel["profile_outcome"] != "PROVED" or
            kernel["equivalence_ruleset"] !=
                "equivalence@v1-joint-fr-gauge@2" or
            kernel["fusion_parent_equivalence_ruleset"] != "equivalence@v1" or
            kernel["canonicalization"] !=
                "canonical-based-ring-aut-n-saturated-joint-character-lattice@v1" or
            kernel["gauge_signature_schema"] !=
                "scalar-gauge-orbit-signature@v2" or
            any(kernel[field] is not True for field in (
                "complete_f_coordinate_universe",
                "complete_r_coordinate_universe",
                "complete_joint_coordinate_universe",
                "semantic_orbit_identity_computed")) or
            any(kernel[field] is not False for field in (
                "solution_family_exhaustion_computed",
                "solution_set_orbit_partition_computed",
                "global_braiding_enumeration_computed",
                "local_category_algebra_recomputed",
                "unknown_coordinates_selected", "solver_invoked",
                "reference_catalogue_loaded",
                "pairwise_reference_comparison_computed",
                "admission_authority", "released_authority",
                "writer_authority", "product_authority"))):
        raise CompleteScalarIdentityDisagreement(
            "survivor identity kernel crossed its exact scope")
    for field, minimum in (
            ("scalar_f_coordinate_count", 0),
            ("scalar_r_coordinate_count", 0),
            ("joint_coordinate_count", 0),
            ("scalar_gauge_vertex_count", 0),
            ("f_character_lattice_rank", 0),
            ("joint_character_lattice_rank", 0),
            ("based_ring_automorphism_order", 1)):
        value = kernel[field]
        if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
            raise CompleteScalarIdentityDisagreement(
                "survivor identity kernel emitted an invalid exact count")

    fusion_parent = kernel["fusion_semantic_parent"]
    subject = kernel["semantic_subject"]
    _observe_kernel_phase(progress, "BASED_RING_IDENTITY", "STARTED")
    expected_based_ring = SPINE.mint_based_ring_identity(labels, unit, fusion_rows)
    try:
        # The public projection validates the entire R envelope, its based
        # ring and both canonical signatures once, then constructs its F
        # parent. Exact equality with that projection also validates the
        # supplied F parent; separate F/R revalidation repeats the same work.
        expected_parent = SPINE.expected_f_parent_identity(subject)
    except (KeyError, TypeError, ValueError) as exc:
        raise CompleteScalarIdentityDisagreement(
            "survivor identity kernel emitted an invalid SP2 envelope") from exc
    _same_identity(
        expected_parent, fusion_parent,
        "survivor SP2 fusion parent",
        error_type=CompleteScalarIdentityDisagreement)
    based_ring = fusion_parent["payload"]["based_ring_identity"]
    if kernel["based_ring_automorphism_order"] != based_ring[
            "payload"]["automorphism_order"]:
        raise CompleteScalarIdentityDisagreement(
            "survivor identity changed the based-ring automorphism census")
    _observe_kernel_phase(progress, "BASED_RING_IDENTITY", "RETURNED")

    _observe_kernel_phase(progress, "CHARACTER_MATRICES", "STARTED")
    fkeys, rkeys, vertices, f_matrix, joint_matrix = (
        canonical_ring_character_matrices(expected_based_ring))
    expected_f_count, expected_r_count = len(fkeys), len(rkeys)
    if (
            kernel["scalar_f_coordinate_count"] != expected_f_count or
            kernel["scalar_r_coordinate_count"] != expected_r_count or
            kernel["joint_coordinate_count"] != expected_f_count + expected_r_count or
            len(vertices) != kernel["scalar_gauge_vertex_count"]):
        raise CompleteScalarIdentityDisagreement(
            "Python and Julia survivor coordinate universes disagree")
    _observe_kernel_phase(progress, "CHARACTER_MATRICES", "RETURNED")
    f_signature = fusion_parent["payload"]["canonical_f_orbit_signature"]
    joint_signature = subject["payload"][
        "canonical_joint_fr_orbit_signature"]
    _observe_kernel_phase(progress, "F_CHARACTER_LATTICE", "STARTED")
    f_document = validate_lattice_signature(
        f_signature, expected_f_count, f_matrix)
    _observe_kernel_phase(progress, "F_CHARACTER_LATTICE", "RETURNED")
    _observe_kernel_phase(progress, "JOINT_CHARACTER_LATTICE", "STARTED")
    joint_document = validate_lattice_signature(
        joint_signature, expected_f_count + expected_r_count, joint_matrix)
    _observe_kernel_phase(progress, "JOINT_CHARACTER_LATTICE", "RETURNED")
    if (
            len(f_document["saturated_kernel_basis"]) !=
                kernel["f_character_lattice_rank"] or
            len(joint_document["saturated_kernel_basis"]) !=
                kernel["joint_character_lattice_rank"]):
        raise CompleteScalarIdentityDisagreement(
            "survivor identity changed its character-lattice rank")
    _observe_kernel_phase(progress, "BRAIDED_SPINE_IDENTITY", "STARTED")
    # The registered R envelope and its exact F projection are established
    # above, and both full lattices were checked. The remaining condition is
    # equality with the input's based ring, not reminting the same R envelope.
    _same_identity(
        expected_based_ring, based_ring, "survivor braided SP2 based ring",
        error_type=CompleteScalarIdentityDisagreement)
    _observe_kernel_phase(progress, "BRAIDED_SPINE_IDENTITY", "RETURNED")
    return kernel

def _validated_complete_spec(spec_raw, *, fusion_only=False):
    """Parse one canonical complete scalar spec without re-proving validity."""
    try:
        spec = CI.loads_exact_json(spec_raw.decode("utf-8"))
        (SPEC.validate_complete_fusion if fusion_only else SPEC.validate_complete)(spec)
    except (TypeError, UnicodeError, ValueError) as exc:
        raise CompleteScalarIdentityDisagreement(
            "complete scalar identity input is not an exact spec@v3") from exc
    if (
            CI.canonical_bytes(spec) != spec_raw or
            spec["indexing"] != "scalar@v1" or
            spec["multiplicity_free"] is not True or
            spec["unrecognised"] != []):
        raise CompleteScalarIdentityDisagreement(
            "complete scalar identity input is not canonical and complete")
    # SP2 uses positive sparse N, while complete spec@v3 also permits explicit
    # zero rows. Normalize only this parsed mathematical view after checking
    # the original canonical bytes; never rewrite the supplied subject.
    return dict(spec, N=[row for row in spec["N"] if row[3] != 0])


def _identity_environment(environment):
    if any(
            os.environ.get(name, "").strip()
            for name in (
                VERIFY_ENVIRONMENT.EXTERNAL_SOURCE_ENVIRONMENT |
                VERIFY_ENVIRONMENT.PRIOR_PRODUCT_ENVIRONMENT)):
        raise CompleteScalarIdentityUnavailable(
            "ambient source-firewall controls must be absent for identity")
    try:
        clean = VERIFY_ENVIRONMENT.scrub_source_blind(environment)
    except (OSError, TypeError, ValueError) as exc:
        raise CompleteScalarIdentityUnavailable(
            "theory control firewall registry is unavailable") from exc
    for name in ("JULIA_BIN", "JULIA_VERIFY_PROJECT"):
        if clean.get(name, "").strip() != os.environ.get(name, "").strip():
            raise CompleteScalarIdentityUnavailable(
                "identity runtime must match the source-blind ambient "
                "runtime")
    return clean


def _validate_fusion_subject(spec, subject):
    expected_ring = SPINE.mint_based_ring_identity(
        spec["labels"], spec["unit"], spec["N"])
    fkeys, _rkeys, _vertices, f_matrix, _joint_matrix = (
        canonical_ring_character_matrices(expected_ring))
    try:
        SPINE.validate_spine_identity(subject, expected_level="F")
    except (KeyError, TypeError, ValueError) as exc:
        raise CompleteScalarIdentityDisagreement(
            "F-only kernel emitted an invalid exact identity") from exc
    _same_identity(expected_ring, subject["payload"]["based_ring_identity"],
                   "F-only based ring", error_type=CompleteScalarIdentityDisagreement)
    signature = subject["payload"]["canonical_f_orbit_signature"]
    validate_lattice_signature(signature, len(fkeys), f_matrix)
    # The validated F envelope binds this complete signature and the exact
    # expected based ring. Re-minting it would only repeat those checks.
    return subject


def validate_complete_scalar_fusion_identity(spec_raw, subject):
    """Check F-only shape, exact lattice and envelope for verified complete N/F.

    This does not independently evaluate the supplied invariant values. Fresh
    computation uses the qualified exact kernel; retained claims must bind that
    execution and its complete input, not merely this structural validation.
    """
    spec = _validated_complete_spec(spec_raw, fusion_only=True)
    return _validate_fusion_subject(spec, subject)


def compute_complete_scalar_fusion_identity(spec_raw, environment=None):
    """Compute F-only identity after ordinary exact verification of these bytes."""
    clean = _identity_environment(environment)
    spec = _validated_complete_spec(spec_raw, fusion_only=True)
    subject = _run_kernel(spec_raw, clean, fusion_only=True, spec=spec)
    return _validate_fusion_subject(spec, subject)


def compute_scalar_refinements(spec_raw, environment=None):
    """Verify a complete scalar N/F/R parent and compute both finite child sets.

Python owns complete canonical N preparation; native exact mathematics owns
the parent checks, pivotal/balanced solutions, quotients and lineage. The
returned ordinary exact data are not a category receipt or a database write.
No caller-provided canonical layout or context is accepted.
"""
    clean = _identity_environment(environment)
    budget = wall_budget_seconds(clean)
    _validated_complete_spec(spec_raw)
    return _run_single_native(spec_raw, clean, profile="scalar_refinements", budget=budget)


def validate_complete_scalar_braided_identity_kernel(spec_raw, kernel):
    """Validate one stored SP2 kernel for an upstream-verified exact spec."""
    spec = _validated_complete_spec(spec_raw)
    validate_braided_kernel(kernel, spec["labels"], spec["unit"], spec["N"])
    return kernel


def compute_complete_scalar_braided_identity_kernel(
        spec_raw, environment=None, *, stage_observer=None):
    """Compute the SP2 kernel for an upstream-verified exact scalar spec."""
    clean = _identity_environment(environment)
    spec = _validated_complete_spec(spec_raw)
    if stage_observer is not None:
        stage_observer("IDENTITY_KERNEL_INVOKED")
    kernel = _run_kernel(spec_raw, clean, spec=spec)
    validate_braided_kernel(kernel, spec["labels"], spec["unit"], spec["N"])
    return kernel


def compute_complete_scalar_braided_identity(
        spec_raw, environment=None, *, stage_observer=None):
    """Return the SP2 subject for an upstream-verified exact scalar spec."""
    kernel = compute_complete_scalar_braided_identity_kernel(
        spec_raw, environment, stage_observer=stage_observer)
    return kernel["semantic_subject"]


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "--prepare-native":
        raise SystemExit("internal identity transport; use the public Python identity functions")
    _request = CI.loads_exact_json(sys.argv[2])
    _prepare_native(_request["arguments"], _request["command"])
