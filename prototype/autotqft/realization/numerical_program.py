"""A restricted numerical role over the existing finite dense reference.

The agent receives only an anonymous physical model, numeric resource policy,
its own plans and computed results. No arbitrary files or supplied code are
accessible. This tool boundary is not an operating-system sandbox.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
import hashlib
import io
import json
import math
from pathlib import Path
import re

import jsonschema
import numpy as np

from autotqft.lattice.expressions import load
from autotqft.lattice.model import interpret
from autotqft.lattice.render import render
from autotqft.realization import dense_reference, first_round
from autotqft.realization.numerical_input import prepare_numerical_input


TEXT = {"type": "string", "minLength": 1, "pattern": r"\S"}
POSITIVE_INT = {"type": "integer", "minimum": 1}
# Keep even JSON-escaped pages below the pinned host's 50,000-byte spill limit.
# The full resource is retained; next_offset exposes the continuation.
PAGE_CHARACTERS = 8000
POLICY = {"type": "object", "additionalProperties": False,
          "required": ["max_dimension", "max_cells", "max_runs", "quality_tolerance"],
          "properties": {"max_dimension": POSITIVE_INT, "max_cells": POSITIVE_INT,
                         "max_runs": POSITIVE_INT,
                         "quality_tolerance": {"type": "number", "exclusiveMinimum": 0},
                         "first_round": first_round.SCHEMA}}


def binding(raw):
    return {"sha256": hashlib.sha256(raw).hexdigest(), "byte_count": len(raw)}


def encoded(value):
    return (json.dumps(value, indent=2, allow_nan=False) + "\n").encode("utf-8")


def validate_policy(policy):
    jsonschema.Draft202012Validator(POLICY).validate(policy)
    if not math.isfinite(policy["quality_tolerance"]):
        raise ValueError("Quality tolerance must be finite.")
    if "first_round" in policy and not math.isfinite(policy["first_round"]["multiplet_ratio_max"]):
        raise ValueError("First-round allocation ratio must be finite.")


def validate_history(history, document):
    """Check a closed catalogue exported from frozen blind numerical studies.

    The trusted handoff must reopen the original studies before supplying this
    input. Structural checks and hashes cannot retrospectively prove that their
    agents were blind or that their interpretations were scientifically sound.
    """
    if (not isinstance(history, dict) or set(history) != {"model_binding", "studies"} or
            history["model_binding"] != binding(encoded(document)) or
            not isinstance(history["studies"], list) or not history["studies"]):
        raise ValueError("Numerical history must bind this physical model and complete prior studies.")
    kinds = {"files", "raw_arrays", "ledger_binding", "input_bindings", "plans",
             "analysis", "runs", "attempts", "request_errors"}
    seen = set()
    for ordinal, study in enumerate(history["studies"]):
        if (not isinstance(study, dict) or set(study) - {"source_computation"} != kinds or
                not isinstance(study["files"], dict)):
            raise ValueError("Numerical history has unexpected fields.")
        digest = json.dumps(study["ledger_binding"], sort_keys=True)
        if digest in seen:
            raise ValueError("Numerical history repeats a study.")
        seen.add(digest)
        files = study["files"]
        for name, text in files.items():
            if (not isinstance(text, str) or not re.fullmatch(
                    r"(?:inputs/(?:model\.(?:json|md)|policy\.json|first-round\.json)|"
                    r"plans/p[0-9]+/(?:model|request)\.json|"
                    r"runs/p[0-9]+/(?:record|spectrum|prefixes|first-round)\.json|"
                    r"analysis\.json|first-round\.json|computation\.json|source-computation\.json)", name)):
                raise ValueError("Numerical history contains a resource outside the numerical catalogue.")
        used = set()

        def read(ref):
            name = ref["resource"]
            if name not in files or binding(files[name].encode()) != {k: ref[k] for k in ("sha256", "byte_count")}:
                raise ValueError("Numerical history has a missing or changed resource.")
            used.add(name)
            return json.loads(files[name])

        inputs = study["input_bindings"]
        if (not {"model.json", "policy.json"} <= set(inputs) or
                set(inputs) - {"model.json", "policy.json", "first-round.json", "history.json"}):
            raise ValueError("Numerical history has non-numerical inputs.")
        for name, ref in inputs.items():
            if name == "history.json":
                prefix = {"model_binding": history["model_binding"], "studies": history["studies"][:ordinal]}
                if not ordinal or ref != binding(encoded(prefix)):
                    raise ValueError("Numerical history dropped or changed its earlier studies.")
            else:
                read({"resource": "inputs/" + name, **ref})
        if ordinal and "history.json" not in inputs:
            raise ValueError("A numerical continuation must bind its prior history.")
        if json.loads(files["inputs/model.json"]) != document:
            raise ValueError("Numerical history belongs to a different physical model.")
        analysis = read(study["analysis"])
        if (analysis["role"] != "numerical_initial_analysis" or
                analysis["input_bindings"] != inputs or analysis["runs"] != study["runs"]):
            raise ValueError("Numerical history must retain the original frozen analysis and all attempts.")
        if analysis.get("first_round"):
            read(analysis["first_round"])
        if study.get("source_computation"):
            provenance = read(study["source_computation"])
            if set(provenance) != {"ledger_binding", "completion_binding", "execution_result_binding"}:
                raise ValueError("Unexpected numerical computation provenance.")
            computation = read(provenance["completion_binding"])
            if (computation["role"] != "numerical_computation" or
                    computation["input_bindings"] != inputs or computation["runs"] != study["runs"]):
                raise ValueError("The history changed its original computation.")
        for ref in study["plans"]:
            request = read(ref)
            read(request["model"])
        attempts, arrays = [], []
        for ref in study["runs"]:
            record = read(ref)
            attempts.append({"plan": record["plan"], "status": record["status"]})
            if record.get("arrays") is not None:
                arrays.append(record["arrays"])
            for field in ("summary", "prefixes", "first_round"):
                if record.get(field) is not None:
                    read(record[field])
        if not attempts or attempts != study["attempts"] or arrays != study["raw_arrays"]:
            raise ValueError("Numerical history must preserve failed attempts and raw-array references.")
        if set(files) - used - {"inputs/model.md"}:
            raise ValueError("Numerical history contains unbound additional resources.")


def prepare_task(model_path, output, policy, *, history=None):
    """Trusted-side preparation; source names/errors never enter the agent."""
    validate_policy(policy)
    document = prepare_numerical_input(load(model_path))
    if "first_round" in policy:
        first_round.size_plan(document, policy)
    if history is not None:
        validate_history(history, document)
    root = Path(output)
    if root.resolve() == Path(model_path).resolve().parent:
        raise ValueError("Prepare a fresh directory, separate from the source.")
    root.mkdir(parents=True, exist_ok=False)
    files = {"model.json": encoded(document), "policy.json": encoded(policy)}
    if history is not None:
        files["history.json"] = encoded(history)
    for name, raw in files.items():
        (root / name).write_bytes(raw)
    return {name: binding(raw) for name, raw in files.items()}


def verb(properties=None, required=()):
    def decorate(function):
        schema = {"type": "object", "properties": properties or {},
                  "required": list(required), "additionalProperties": False}

        def call(params, worker, program):
            from autotqft.dshworker import AUTHORITY, WorkerRefused
            if not jsonschema.Draft202012Validator(schema).is_valid(params):
                raise WorkerRefused("invalid_request", "Invalid numerical tool arguments.")
            try:
                return {"authority": AUTHORITY, **function(params, worker.numerical_session)}
            except (ValueError, KeyError) as exc:
                # Do not echo caller paths or arbitrary exception data.
                raise WorkerRefused("invalid_request", "Numerical request refused: " + str(exc)) from exc
            except OSError as exc:
                raise WorkerRefused("implementation_failure", "Numerical artifact operation failed.") from exc
        call.__doc__ = function.__doc__
        call.parameters = schema
        return call
    return decorate


def task_inputs(task_root):
    """Read the closed, physical-only numerical input boundary."""
    task = Path(task_root)
    names = {"model.json", "policy.json"}
    if (task / "history.json").exists() or (task / "history.json").is_symlink():
        names.add("history.json")
    if task.is_symlink() or {p.name for p in task.iterdir()} != names:
        raise ValueError("Numerical inputs must contain only model.json, policy.json and optional history.json.")
    files = {}
    for name in sorted(names):
        path = task / name
        if path.is_symlink() or not path.is_file() or path.stat().st_nlink != 1:
            raise ValueError("Numerical inputs must be private regular files.")
        files[name] = path.read_bytes()
    document = load(task / "model.json")
    if prepare_numerical_input(document) != document:
        raise ValueError("Numerical input must already be the physical-only view.")
    policy = json.loads(files["policy.json"])
    validate_policy(policy)
    if "history.json" in files:
        validate_history(json.loads(files["history.json"]), document)
    if "first_round" in policy:
        first_round.size_plan(document, policy)
    return files


class Session:
    """Fresh, finite resource catalogue; outputs are append-only until freezing."""

    def __init__(self, run_root, task_root, execution=None):
        if not run_root or not task_root:
            raise ValueError("A fresh numerical run and prepared input are required.")
        inputs = task_inputs(task_root)
        self.document = load(Path(task_root) / "model.json")
        self.policy = json.loads(inputs["policy.json"])
        self.history = json.loads(inputs["history.json"]) if "history.json" in inputs else None
        self.root = Path(run_root) / "numerical"
        self.root.mkdir(exist_ok=False)
        self.resources = {}
        self.plans = {}
        self.runs = {}
        self.frozen = False
        self.ledger = {"input_bindings": {}, "plans": [], "runs": [], "analysis": None}
        self.execution = None
        if execution is not None:
            from autotqft.realization.numerical_jobs import StudyJob
            self.execution = StudyJob(execution, inputs)
            self.ledger["execution"] = self.execution.ledger
        for name, raw in inputs.items():
            self.store("inputs/" + name, raw)
            self.ledger["input_bindings"][name] = binding(raw)
        if self.history:
            # These read-only views come from the bound history input. They are
            # not new numerical outputs and do not follow upstream paths.
            for ordinal, study in enumerate(self.history["studies"], 1):
                for name, text in study["files"].items():
                    self.resources["history/s%04d/" % ordinal + name] = text.encode()
        if self.execution is None:
            self.store("inputs/model.md", render(interpret(self.document), resolved=True).encode("utf-8"))
        if "first_round" in self.policy and self.execution is None:
            rules = first_round.definition(self.policy["first_round"])
            self.first_round_schedule = first_round.instance_schedule(self.document, self.policy)
            rules["instance_schedule"] = self.first_round_schedule
            rules["implementation"] = {name: binding((Path(__file__).parent / name).read_bytes())
                                       for name in ("first_round.py", "first_round_observables.py")}
            ref = self.store("inputs/first-round.json", encoded(rules))
            self.ledger["input_bindings"]["first-round.json"] = {k: ref[k] for k in ("sha256", "byte_count")}

    def store(self, key, raw):
        path = self.root / key
        path.parent.mkdir(parents=True, exist_ok=True)
        # Model tools cannot create links. This also refuses a replaced output
        # directory; deployment permissions still protect against host writers.
        if any(p.is_symlink() for p in (self.root, path.parent, path)):
            raise ValueError("Numerical artifact path is not private.")
        with path.open("xb") as stream:
            stream.write(raw)
        self.resources[key] = bytes(raw)
        return {"resource": key, **binding(raw)}

    def mutable(self):
        if self.frozen:
            raise ValueError("Analysis is frozen; further studies require a fresh session.")


@verb()
def describe(params, session):
    """List physical inputs, numeric policy, plans, results and the only solver capability."""
    return {"role": "numerical", "policy": deepcopy(session.policy),
            "resources": [{"resource": key, **binding(raw)} for key, raw in session.resources.items()],
            "capability": {"method": "complete_dense_reference", "local_spaces": "finite",
                           "basis": "full unreduced product basis", "symmetry_reduction": False,
                           "quality": "exact Hermiticity, full eigenbasis, residuals and conversion diagnostics",
                           "limits": "No projection for infinite spaces; no sparse solver, supplied-code execution or phase classifier"},
            "first_round": "Use guide for the next deterministic command." if "first_round" in session.policy else None,
            "history": [{"study": "s%04d" % ordinal,
                         "analysis_resource": "history/s%04d/" % ordinal + study["analysis"]["resource"],
                         "attempts": deepcopy(study["attempts"])}
                        for ordinal, study in enumerate(session.history["studies"] if session.history else [], 1)],
            "execution": deepcopy(session.execution.ledger) if session.execution else None,
            "analysis_frozen": session.frozen}


@verb()
def guide(params, session):
    """Interpret the first-round rules and return the next allowed command, without an LLM decision."""
    if session.execution and not session.execution.collected:
        return session.execution.guide()
    return first_round.guide(session)


def execution_job(session):
    if session.execution is None:
        raise ValueError("No persistent numerical job was prepared for this session.")
    return session.execution


@verb()
def submit(params, session):
    """Submit or reconcile the one prepared numerical job; never create a replacement."""
    return execution_job(session).submit()


@verb()
def inspect(params, session):
    """Read job progress and control outcomes; observation failure does not stop computation."""
    return execution_job(session).inspect()


@verb({"action": {"type": "string", "enum": ["stop", "cancel"]},
       "observed_at": {"type": "number"}}, ("action", "observed_at"))
def control(params, session):
    """Request whole-stage stop or cancellation, bound to the motivating observation.

    Repeating the same action and observed_at reconciles the same intervention.
    Neither control claims convergence or solver checkpoint support.
    """
    return execution_job(session).control(params["action"], params["observed_at"])


@verb()
def collect(params, session):
    """Reopen the complete original computation for separate blind analysis; no recomputation."""
    return execution_job(session).collect(session)


@verb({"resource": TEXT, "offset": {"type": "integer", "minimum": 0},
       "characters": POSITIVE_INT}, ("resource",))
def read(params, session):
    """Read a catalogue text resource with pagination; paths and indirect links are never followed."""
    key = params["resource"]
    if key not in session.resources or key.endswith(".npz"):
        raise ValueError("Unknown or non-text resource; use describe.")
    text = session.resources[key].decode("utf-8")
    start = params.get("offset", 0)
    if start > len(text):
        raise ValueError("Offset exceeds resource length.")
    end = min(len(text), start + min(params.get("characters", PAGE_CHARACTERS), PAGE_CHARACTERS))
    return {"resource": key, **binding(session.resources[key]), "text": text[start:end],
            "offset": start, "total_characters": len(text),
            "next_offset": end if end < len(text) else None}


@verb({"shape": {"type": "array", "minItems": 1, "items": POSITIVE_INT},
       "periodic": {"type": "array", "minItems": 1, "items": {"type": "boolean"}},
       "parameters": {"type": "object", "additionalProperties": True},
       "reason": TEXT}, ("reason",))
def plan(params, session):
    """Freeze a physical instance and numerical rationale before running the finite dense consumer."""
    session.mutable()
    if session.execution:
        raise ValueError("The submitted compute-side study owns instance planning; use guide.")
    if "first_round" in session.policy:
        action = first_round.guide(session)["next"]
        if action is None or action["verb"] != "plan":
            raise ValueError("First-round order requires the command returned by guide.")
        expected_shape = action["arguments"]["shape"]
        if (params.get("shape", expected_shape) != expected_shape or params.get("parameters") or
                params.get("periodic", session.document["instance"]["periodic"]) != session.document["instance"]["periodic"]):
            raise ValueError("First-round instances have fixed couplings/boundaries and a declared size plan.")
        params = {**params, "shape": expected_shape}
    document = deepcopy(session.document)
    for key in ("shape", "periodic"):
        if key in params:
            document["instance"][key] = params[key]
    if "parameters" in params:
        known = set(document["instance"].get("parameters", {}))
        if not set(params["parameters"]) <= known:
            raise ValueError("Only declared physical parameters may be changed.")
        document["instance"].setdefault("parameters", {}).update(params["parameters"])
    if math.prod(document["instance"]["shape"]) > session.policy["max_cells"]:
        raise ValueError("Instance exceeds the numerical cell budget before expansion.")
    # Normalization keeps parameters exact and disallows metadata in a plan.
    document = prepare_numerical_input(document)
    model = interpret(document)
    dimension = model.dimension
    availability = ("infinite_local_space_requires_projection" if dimension is None else
                    "dimension_budget_exceeded" if dimension > session.policy["max_dimension"] else "ready")
    key = "p%04d" % (len(session.plans) + 1)
    model_ref = session.store("plans/" + key + "/model.json", encoded(document))
    record = {"plan": key, "model": model_ref, "instance": document["instance"],
              "dimension": dimension, "method": "complete_dense_reference",
              "availability": availability, "reason": params["reason"],
              "policy_binding": session.ledger["input_bindings"]["policy.json"]}
    if "first_round" in session.policy:
        record["size_role"] = next(row["size_role"] for row in session.first_round_schedule
                                   if row["instance"]["shape"] == document["instance"]["shape"])
    ref = session.store("plans/" + key + "/request.json", encoded(record))
    session.plans[key] = (document, record)
    session.ledger["plans"].append(ref)
    return {**record, **ref}


@verb({"plan": TEXT}, ("plan",))
def run(params, session):
    """Execute one frozen plan, retaining the full arrays, every spectral prefix and quality diagnostics."""
    session.mutable()
    if session.execution:
        raise ValueError("The compute-side job owns numerical execution; use guide.")
    if "first_round" in session.policy:
        action = first_round.guide(session)["next"]
        if action is None or action != {"verb": "run", "arguments": params}:
            raise ValueError("First-round order requires the command returned by guide.")
    key = params["plan"]
    if key not in session.plans or key in session.runs:
        raise ValueError("Unknown or already executed plan.")
    if len(session.runs) >= session.policy["max_runs"]:
        raise ValueError("The session's numerical run budget is exhausted.")
    document, request = session.plans[key]
    prefix = "runs/" + key + "/"
    record = {"plan": key, "model": request["model"], "arrays": None}
    print("numerical " + key + ": starting finite reference", flush=True)
    if request["availability"] != "ready":
        record.update(status="unavailable", reason=request["availability"])
    else:
        try:
            result = dense_reference.solve(document, max_dimension=session.policy["max_dimension"],
                                           tolerance=session.policy["quality_tolerance"])
            stream = io.BytesIO()
            np.savez(stream, hamiltonian=result.matrix, energies=result.energies, states=result.states)
            record["arrays"] = session.store(prefix + "arrays.npz", stream.getvalue())
            summary = result.summary()
            record.update(status="computed", summary=session.store(prefix + "spectrum.json", encoded(summary)),
                          prefixes=session.store(prefix + "prefixes.json", encoded(dense_reference.spectral_prefixes(summary))),
                          dimension=summary["dimension"], quality=summary["quality"]["status"], costs=summary["costs"])
            if "first_round" in session.policy:
                print("numerical " + key + ": first-round spectral/local/entanglement diagnostics", flush=True)
                try:
                    observations = first_round.observe(result, session.policy["first_round"])
                except Exception:
                    observations = {"spectrum": None, "status": "implementation_failure",
                                    "reason": "First-round analysis failed; the qualified eigensystem is retained."}
                record["first_round"] = session.store(prefix + "first-round.json", encoded(observations))
        except dense_reference.ReferenceUnavailable as exc:
            record.update(status="unavailable", reason=str(exc))
        except dense_reference.PhysicalCheckFailed as exc:
            record.update(status="physical_check_failed", reason=str(exc))
        except dense_reference.NumericalQualityFailed as exc:
            record.update(status="quality_failed", reason=str(exc))
        except Exception:
            # Preserve the admitted attempt, but never return arbitrary backend
            # diagnostics or paths to the model as physical counterevidence.
            record.update(status="implementation_failure", reason="Finite reference execution failed.")
    print("numerical " + key + ": " + record["status"], flush=True)
    ref = session.store(prefix + "record.json", encoded(record))
    session.runs[key] = {**record, **ref}
    session.ledger["runs"].append(session.runs[key])
    return session.runs[key]


@verb({"observations": TEXT, "limitations": TEXT, "next_questions": TEXT},
      ("observations", "limitations", "next_questions"))
def analyze(params, session):
    """Freeze the numerical agent's initial analysis with every attempted run, including failures."""
    session.mutable()
    if session.execution and not session.execution.collected:
        raise ValueError("Collect and reopen the computation before freezing an analysis.")
    if not session.runs:
        raise ValueError("At least one attempted numerical run is required.")
    round_ref = None
    if "first_round" in session.policy:
        report = first_round.guide(session)
        if report["next"] is None or report["next"]["verb"] != "analyze":
            raise ValueError("Complete the first-round commands returned by guide before freezing.")
        round_ref = session.store("first-round.json", encoded(report))
    record = {"role": "numerical_initial_analysis", "input_bindings": session.ledger["input_bindings"],
              "runs": [{"resource": r["resource"], "sha256": r["sha256"], "byte_count": r["byte_count"]}
                       for r in session.runs.values()], **params,
              "authority": "agent_interpretation_of_frozen_results_not_a_phase_verdict"}
    if round_ref:
        record.update(first_round=round_ref,
                      authority="initial_analysis_with_deterministic_first_round_not_a_phase_verdict")
    ref = session.store("analysis.json", encoded(record))
    session.ledger["analysis"] = ref
    session.frozen = True
    return {**ref, "status": "frozen", "run_count": len(session.runs)}


def main():
    parser = argparse.ArgumentParser(description="Prepare the physical-only inputs for a separate numerical session.")
    parser.add_argument("--model", required=True)
    parser.add_argument("--output", required=True)
    for name in ("max-dimension", "max-cells", "max-runs"):
        parser.add_argument("--" + name, type=int, required=True)
    parser.add_argument("--quality-tolerance", type=float, required=True)
    parser.add_argument("--first-round", action="store_true", help="Select the deterministic initial measurement order.")
    parser.add_argument("--size-plan", help="Numerical-policy JSON array of explicit shape/role entries; roles are smoke or spectrum.")
    parser.add_argument("--multiplet-ratio-max", type=float, default=first_round.DEFAULT["multiplet_ratio_max"],
                        help="Probe-allocation ratio only; used with --first-round.")
    parser.add_argument("--max-probe-elements", type=int, default=first_round.DEFAULT["max_probe_elements"],
                        help="First-round dense-work/output allocation proxy; not a dimension or production limit.")
    args = parser.parse_args()
    if args.size_plan and not args.first_round:
        parser.error("--size-plan requires --first-round")
    policy = {name: getattr(args, name) for name in POLICY["required"]}
    if args.first_round:
        policy["first_round"] = {**first_round.DEFAULT, "multiplet_ratio_max": args.multiplet_ratio_max,
                                 "max_probe_elements": args.max_probe_elements}
        if args.size_plan:
            policy["first_round"]["size_plan"] = json.loads(Path(args.size_plan).read_bytes())
    print(json.dumps(prepare_task(args.model, args.output, policy), indent=2))


if __name__ == "__main__":
    main()
